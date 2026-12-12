//! Geometry DSL. Evaluate in binary64, then narrow once at the same boundary
//! as Float32Array.from in the TypeScript interpreter. Input units are metres.
#![forbid(unsafe_code)]

mod shapes;

use jw_fmt::{floats, invalid, words};
use serde::Deserialize;
use std::{collections::BTreeMap, io::Result};

pub type V3 = [f64; 3];
type V2 = [f64; 2];
pub type Trig<'a> = &'a dyn Fn(f64) -> (f64, f64);

#[derive(Deserialize, Default, Debug)]
#[serde(default)]
pub struct Recipe {
    pub parts: Vec<Part>,
    pub lod1: Vec<Part>,
    pub lod2: Vec<Part>,
}

impl Recipe {
    pub fn selected(&self, lod: u8) -> &[Part] {
        if lod == 2 && !self.lod2.is_empty() {
            &self.lod2
        } else if lod >= 1 && !self.lod1.is_empty() {
            &self.lod1
        } else {
            &self.parts
        }
    }
}

#[derive(Deserialize, Debug, Default)]
#[serde(default)]
pub struct Uv {
    scale: Option<V2>,
    offset: V2,
}

#[derive(Deserialize, Debug, Default)]
#[serde(default)]
pub struct Part {
    pub op: String,
    pub mat: u32,
    pub size: Vec<f64>,
    pub pos: V3,
    pub rot: V3,
    pub seg: Option<f64>,
    smooth: Option<bool>,
    capped: Option<bool>,
    profile: Vec<V2>,
    shape: Vec<V2>,
    path: Vec<V3>,
    r: Option<f64>,
    depth: Option<f64>,
    bevel: bool,
    mirror: Option<String>,
    uv: Uv,
    positions: Vec<f64>,
    normals: Vec<f64>,
    uvs: Vec<f64>,
    indices: Vec<i64>,
}

impl Part {
    pub fn segments(&self) -> usize {
        self.seg
            .unwrap_or(if self.op == "tube" { 4. } else { 12. })
            .round()
            .max(3.) as usize
    }

    pub fn angles(&self, mut visit: impl FnMut(f64)) {
        for angle in self.rot {
            visit(angle.to_radians());
        }
        if !matches!(
            self.op.as_str(),
            "sphere" | "cone" | "cyl" | "lathe" | "tube"
        ) {
            return;
        }
        let n = self.segments().min(4096);
        for i in 0..=n {
            let t = shapes::angle(i, n);
            visit(t);
            if self.op == "sphere" {
                visit(t * 0.5);
            }
            if i < n {
                visit((t + shapes::angle(i + 1, n)) * 0.5);
            }
        }
    }
}

#[derive(Default)]
struct Local {
    vertices: Vec<(V3, V3, V2)>,
    indices: Vec<u32>,
}

#[derive(Default, Debug)]
pub struct Mesh {
    pub positions: Vec<f32>,
    pub normals: Vec<f32>,
    pub uv: Vec<f32>,
    pub indices: Vec<u32>,
}

pub type Geometry = BTreeMap<u32, Mesh>;

pub fn hypot3([x, y, z]: V3) -> f64 {
    let m = x.abs().max(y.abs()).max(z.abs());
    if m == 0. {
        return 0.;
    }
    let [a, b, c] = [x, y, z].map(|v| (v / m) * (v / m));
    // The rounding correction here matches V8's three-operand Math.hypot.
    let s = a + b;
    (s + (c + ((a - s) + b))).sqrt() * m
}

fn euler([x, y, z]: V3, trig: Trig) -> [V3; 3] {
    let (sx, cx) = trig(x.to_radians());
    let (sy, cy) = trig(y.to_radians());
    let (sz, cz) = trig(z.to_radians());
    [
        [cy * cz, -cy * sz, sy],
        [sx * sy * cz + cx * sz, -sx * sy * sz + cx * cz, -sx * cy],
        [-cx * sy * cz + sx * sz, cx * sy * sz + sx * cz, cx * cy],
    ]
}

pub fn evaluate(recipe: &Recipe, lod: u8, trig: Trig) -> Result<Geometry> {
    let mut result = Geometry::new();
    let mut local = Local::default();
    let mut total = 0usize;
    for p in recipe.selected(lod) {
        let n = p.segments();
        let rows = match p.op.as_str() {
            "sphere" => n.saturating_add(1),
            "lathe" => p.profile.len(),
            "tube" => p.path.len(),
            _ => 1,
        };
        if n > 4096
            || rows.saturating_mul(n + 1) > 1_000_000
            || p.shape.len() > 64_000
            || p.positions.len() > 3_000_000
        {
            return Err(invalid("recipe exceeds mesh limits"));
        }
        local.vertices.clear();
        local.indices.clear();
        local.generate(p, n, trig)?;
        let rot = euler(p.rot, trig);
        let pos = if p.op == "raw" { [0.; 3] } else { p.pos };
        let uv_scale = p.uv.scale.unwrap_or([1.; 2]);
        let apply = |[x, y, z]: V3| rot.map(|r| r[0] * x + r[1] * y + r[2] * z);
        let mesh = result.entry(p.mat).or_default();
        let axis = match p.mirror.as_deref() {
            Some("x") => Some(0),
            Some("z") => Some(2),
            _ => None,
        };
        for copy in 0..=usize::from(axis.is_some()) {
            total += local.vertices.len();
            if total > 2_000_000 {
                return Err(invalid("recipe vertex limit exceeded"));
            }
            let base = (mesh.positions.len() / 3) as u32;
            for &(point, normal, tex) in &local.vertices {
                let mut v = apply(point);
                let mut n = apply(normal);
                for i in 0..3 {
                    v[i] += pos[i];
                }
                if copy == 1 {
                    let i = axis.unwrap();
                    v[i] = -v[i];
                    n[i] = -n[i];
                }
                mesh.positions.extend(v.map(|x| x as f32));
                mesh.normals.extend(n.map(|x| x as f32));
                mesh.uv
                    .extend([0, 1].map(|i| (tex[i] * uv_scale[i] + p.uv.offset[i]) as f32));
            }
            for t in local.indices.as_chunks::<3>().0 {
                mesh.indices
                    .extend([base + t[0], base + t[1 + copy], base + t[2 - copy]]);
            }
        }
    }
    result.retain(|_, part| !part.indices.is_empty());
    Ok(result)
}

/// Material order, attribute layout and winding are part of the byte contract.
pub fn encode(geometry: &Geometry) -> Vec<u8> {
    let mut out = Vec::new();
    words(&mut out, &[geometry.len() as u32]);
    for (&mat, m) in geometry {
        words(
            &mut out,
            &[mat, (m.positions.len() / 3) as u32, m.indices.len() as u32],
        );
        floats(&mut out, &m.positions);
        floats(&mut out, &m.normals);
        floats(&mut out, &m.uv);
        words(&mut out, &m.indices);
    }
    out
}
