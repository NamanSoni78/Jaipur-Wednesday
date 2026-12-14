//! The reference order is insertion order for layers and recipe groups,
//! numeric quadrant order for layers containing over 3,000 placements.
use jw_fmt::{floats, invalid, words};
use jw_geo::{hypot3, V3};
use serde::Deserialize;
use std::{collections::HashMap, io::Result};

#[derive(Deserialize, Debug)]
#[serde(untagged)]
pub enum Scale {
    One(f64),
    Axes(V3),
}
#[derive(Deserialize, Debug)]
#[serde(untagged)]
pub enum Variant {
    Index(f64),
    Name(String),
}

#[derive(Deserialize, Debug)]
pub struct Placement {
    #[serde(rename = "ref")]
    pub id: String,
    pub src: Option<String>,
    pub pos: V3,
    #[serde(default, rename = "rotY")]
    pub rotation: f64,
    pub scale: Option<Scale>,
    pub variant: Option<Variant>,
}

impl Placement {
    pub fn scale(&self) -> V3 {
        match self.scale {
            Some(Scale::One(s)) => [s; 3],
            Some(Scale::Axes(a)) => a.map(|v| if v != 0. { v } else { 1. }),
            None => [1.; 3],
        }
    }
    /// Zero means no known parent. Authoring labels remain unchanged in
    /// the lossless archive, including unknown and future provenance types.
    fn parent(&self) -> u32 {
        let Some(src) = self.src.as_deref() else {
            return 0;
        };
        let (prefix, n) = match (src.strip_prefix("b"), src.strip_prefix("rd")) {
            (Some(n), _) => (0, n),
            (_, Some(n)) => (0x8000_0000, n),
            _ => return 0,
        };
        n.parse::<u32>()
            .ok()
            .filter(|v| *v < 0x7fff_ffff && n.as_bytes()[0].is_ascii_digit())
            .map_or(0, |v| prefix | (v + 1))
    }

    fn transform(&self) -> [f32; 8] {
        let (s, c) = self.rotation.to_radians().sin_cos();
        let [x, y, z] = self.pos;
        let [a, b, d] = self.scale();
        [c * a, -s * a, b, s * d, c * d, x, y, z].map(|v| v as f32)
    }
}

pub struct Meta {
    pub index: u32,
    pub layer: usize,
    pub colors: Vec<(String, Option<[f32; 3]>)>,
    pub base: [f32; 3],
}

pub fn linear(hex: &str) -> Result<[f32; 3]> {
    let digits = hex
        .strip_prefix('#')
        .ok_or_else(|| invalid("expected #RRGGBB"))?;
    if digits.len() != 6 {
        return Err(invalid(format!("unsupported colour {hex}")));
    }
    let rgb = u32::from_str_radix(digits, 16).map_err(|_| invalid("invalid hex"))?;
    Ok([16, 8, 0].map(|shift| {
        let x = ((rgb >> shift) & 255u32) as f64 / 255.;
        (if x < 0.04045 {
            x * 0.0773993808
        } else {
            (x * 0.9478672986 + 0.0521327014).powf(2.4)
        }) as f32
    }))
}
impl Meta {
    fn color(&self, p: &Placement) -> [f32; 3] {
        if self.colors.is_empty() {
            return [1.; 3];
        }
        let n = self.colors.len() as f64;
        let i = match &p.variant {
            Some(Variant::Index(k)) if *k >= 0. && *k < n => Some(*k as usize),
            Some(Variant::Name(name)) if name == "auto" => {
                let hash = ((p.pos[0] * 12.9898 + p.pos[2] * 78.233).sin() * 43_758.545_3)
                    .abs()
                    .fract();
                Some((hash * n).floor() as usize)
            }
            Some(Variant::Name(name)) => self.colors.iter().position(|(v, _)| v == name),
            _ => None,
        };
        i.and_then(|k| self.colors.get(k))
            .and_then(|v| v.1)
            .unwrap_or(self.base)
    }
}

type Entry<'a> = (&'a Placement, &'a Meta);
fn sphere(list: &[Entry]) -> V3Bounds {
    let mut lo = [f64::INFINITY; 3];
    let mut hi = [f64::NEG_INFINITY; 3];
    for (p, _) in list {
        for i in 0..3 {
            lo[i] = lo[i].min(p.pos[i]);
            hi[i] = hi[i].max(p.pos[i]);
        }
    }
    let center = [0, 1, 2].map(|i| (lo[i] + hi[i]) * 0.5);
    let radius = hypot3([0, 1, 2].map(|i| hi[i] - lo[i])) * 0.5 + 32.;
    V3Bounds { center, radius }
}
struct V3Bounds {
    center: V3,
    radius: f64,
}
fn partition(out: &mut Vec<u8>, parents: &mut Vec<u32>, list: &[Entry], q: u32) {
    let mut by_id = HashMap::new();
    let mut groups = Vec::<Vec<Entry>>::new();
    for &(p, meta) in list {
        let index = *by_id.entry(meta.index).or_insert_with(|| {
            groups.push(Vec::new());
            groups.len() - 1
        });
        groups[index].push((p, meta));
    }
    let V3Bounds {
        center: [x, y, z],
        radius,
    } = sphere(list);
    words(out, &[list[0].1.layer as u32, q, groups.len() as u32]);
    floats(out, &[x, y, z, radius].map(|a| a as f32));
    for group in groups {
        let meta = group[0].1;
        words(out, &[meta.index, group.len() as u32]);
        for (p, _) in &group {
            floats(out, &p.transform());
            parents.push(p.parent());
        }
        for (p, _) in &group {
            floats(out, &meta.color(p));
        }
    }
}

pub fn build(placements: &[Placement], table: &HashMap<String, Meta>) -> Result<Vec<u8>> {
    if placements.len() > super::MAX_INSTANCES {
        return Err(invalid("too many instances"));
    }
    let mut layers: [Vec<Entry>; 4] = Default::default();
    let mut order = Vec::new();
    for p in placements {
        let meta = table
            .get(&p.id)
            .ok_or_else(|| invalid(format!("unknown recipe {}", p.id)))?;
        let group = layers
            .get_mut(meta.layer)
            .ok_or_else(|| invalid("unknown layer"))?;
        if group.is_empty() {
            order.push(meta.layer);
        }
        group.push((p, meta));
    }
    let mut out = Vec::with_capacity(8 + placements.len() * 48);
    words(&mut out, &[placements.len() as u32, 0]);
    let mut parents = Vec::with_capacity(placements.len());
    let mut written = 0u32;
    for index in order {
        let layer = &layers[index];
        if layer.len() <= 3000 {
            partition(&mut out, &mut parents, layer, u32::MAX);
            written += 1;
        } else {
            let [x, _, z] = sphere(layer).center;
            let mut quads: [Vec<Entry>; 4] = Default::default();
            for &(p, m) in layer {
                let i = usize::from(p.pos[0] >= x) + 2 * usize::from(p.pos[2] >= z);
                quads[i].push((p, m));
            }
            for (q, list) in quads.iter().enumerate() {
                if !list.is_empty() {
                    partition(&mut out, &mut parents, list, q as u32);
                    written += 1;
                }
            }
        }
    }
    out[4..8].copy_from_slice(&written.to_le_bytes());
    out.extend(b"JWS1");
    words(&mut out, &parents);
    Ok(out)
}
