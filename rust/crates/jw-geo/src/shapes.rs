use super::{hypot3, invalid, Local, Part, Result, Trig, V2, V3};
use std::f64::consts::{PI, TAU};

pub(super) fn angle(i: usize, n: usize) -> f64 {
    TAU * i as f64 / n as f64
}
fn ratio(i: usize, n: usize) -> f64 {
    i as f64 / n as f64
}

fn unit(v: V3) -> V3 {
    let l = hypot3(v);
    if l > 1e-12 {
        v.map(|c| c / l)
    } else {
        v
    }
}
fn sub(a: V3, b: V3) -> V3 {
    [0, 1, 2].map(|i| a[i] - b[i])
}
fn cross([x, y, z]: V3, [i, j, k]: V3) -> V3 {
    [y * k - z * j, z * i - x * k, x * j - y * i]
}
fn distance([a, b]: V2, [c, d]: V2) -> f64 {
    hypot3([a - c, b - d, 0.])
}
fn perpendicular([a, b]: V2, [c, d]: V2) -> V2 {
    let x = d - b;
    let y = -(c - a);
    let l = hypot3([x, y, 0.]);
    if l > 1e-12 {
        [x / l, y / l]
    } else {
        [x, y]
    }
}

impl Local {
    fn base(&self) -> u32 {
        self.vertices.len() as u32
    }
    fn vertex(&mut self, v: V3, n: V3, uv: V2) {
        self.vertices.push((v, n, uv));
    }
    fn quad(&mut self, a: u32, b: u32, c: u32, d: u32) {
        self.indices.extend([a, b, c, a, c, d]);
    }
    fn grid(&mut self, rows: usize, n: usize, reverse: bool) {
        let stride = (n + 1) as u32;
        for i in 0..rows as u32 {
            for j in 0..n as u32 {
                let a = i * stride + j;
                if reverse {
                    self.quad(a, a + stride, a + stride + 1, a + 1);
                } else {
                    self.quad(a, a + 1, a + stride + 1, a + stride);
                }
            }
        }
    }
    fn face(&mut self, normal: V3, points: [V3; 4]) {
        let a = self.base();
        for (v, uv) in points
            .into_iter()
            .zip([[0., 0.], [1., 0.], [1., 1.], [0., 1.]])
        {
            self.vertex(v, normal, uv);
        }
        self.quad(a, a + 1, a + 2, a + 3);
    }
    fn solid(&mut self, p: &Part) -> Result<()> {
        let [x, y, z] = if p.size.is_empty() {
            [0.5; 3]
        } else {
            match p.size.as_slice() {
                [w, h, d, ..] => [w / 2., h / 2., d / 2.],
                [w, h] if p.op == "plane" => [w / 2., h / 2., 0.],
                _ => return Err(invalid("box/plane size")),
            }
        };
        if p.op == "plane" {
            self.face(
                [0., 0., 1.],
                [[-x, -y, 0.], [x, -y, 0.], [x, y, 0.], [-x, y, 0.]],
            );
            return Ok(());
        }
        self.face(
            [1., 0., 0.],
            [[x, -y, z], [x, -y, -z], [x, y, -z], [x, y, z]],
        );
        self.face(
            [-1., 0., 0.],
            [[-x, -y, -z], [-x, -y, z], [-x, y, z], [-x, y, -z]],
        );
        self.face(
            [0., 1., 0.],
            [[-x, y, z], [x, y, z], [x, y, -z], [-x, y, -z]],
        );
        self.face(
            [0., -1., 0.],
            [[-x, -y, -z], [x, -y, -z], [x, -y, z], [-x, -y, z]],
        );
        self.face(
            [0., 0., 1.],
            [[-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z]],
        );
        self.face(
            [0., 0., -1.],
            [[x, -y, -z], [-x, -y, -z], [-x, y, -z], [x, y, -z]],
        );
        Ok(())
    }
    fn disk(&mut self, r: f64, y: f64, dir: f64, n: usize, trig: Trig) {
        let a = self.base();
        let normal = [0., dir, 0.];
        self.vertex([0., y, 0.], normal, [0.5; 2]);
        for i in 0..=n {
            let (s, c) = trig(angle(i, n));
            self.vertex([r * s, y, r * c], normal, [0.5 + 0.5 * s, 0.5 + 0.5 * c]);
        }
        for i in 0..n as u32 {
            let b = a + i + 1;
            self.indices.extend(if dir > 0. {
                [a, b, b + 1]
            } else {
                [a, b + 1, b]
            });
        }
    }
    fn cylinder(&mut self, p: &Part, n: usize, trig: Trig) -> Result<()> {
        let (rt, rb, h) = match p.size.as_slice() {
            [] => (0.5, 0.5, 1.),
            [a, b, h, ..] => (*a, *b, *h),
            _ => return Err(invalid("cylinder size")),
        };
        let top = h / 2.;
        let bottom = -h / 2.;
        let normal = |(s, c): (f64, f64)| unit([h * s, -(rt - rb), h * c]);
        if p.smooth != Some(false) {
            for (r, y, v) in [(rb, bottom, 0.), (rt, top, 1.)] {
                for j in 0..=n {
                    let (s, c) = trig(angle(j, n));
                    self.vertex([r * s, y, r * c], normal((s, c)), [ratio(j, n), v]);
                }
            }
            self.grid(1, n, false);
        } else {
            for j in 0..n {
                let a = self.base();
                let t = angle(j, n);
                let next = angle(j + 1, n);
                let v = normal(trig((t + next) / 2.));
                let (s, c) = trig(t);
                let (u, w) = trig(next);
                let i = ratio(j, n);
                let k = ratio(j + 1, n);
                self.vertex([rb * s, bottom, rb * c], v, [i, 0.]);
                self.vertex([rb * u, bottom, rb * w], v, [k, 0.]);
                self.vertex([rt * u, top, rt * w], v, [k, 1.]);
                self.vertex([rt * s, top, rt * c], v, [i, 1.]);
                self.quad(a, a + 1, a + 2, a + 3);
            }
        }
        if p.capped != Some(false) {
            if rt > 0. {
                self.disk(rt, top, 1., n, trig);
            }
            if rb > 0. {
                self.disk(rb, bottom, -1., n, trig);
            }
        }
        Ok(())
    }
    fn cone(&mut self, p: &Part, n: usize, trig: Trig) -> Result<()> {
        let (r, h) = match p.size.as_slice() {
            [] => (0.5, 1.),
            [r, h, ..] => (*r, *h),
            _ => return Err(invalid("cone size")),
        };
        let normal = |(s, c): (f64, f64)| unit([h * s, r, h * c]);
        for j in 0..n {
            let a = self.base();
            let t = angle(j, n);
            let next = angle(j + 1, n);
            let (s, c) = trig(t);
            let (u, w) = trig(next);
            let v = normal((s, c));
            self.vertex(
                [0., h / 2., 0.],
                normal(trig((t + next) / 2.)),
                [(j as f64 + 0.5) / n as f64, 1.],
            );
            self.vertex([r * s, -h / 2., r * c], v, [ratio(j, n), 0.]);
            self.vertex([r * u, -h / 2., r * w], v, [ratio(j + 1, n), 0.]);
            self.indices.extend([a, a + 1, a + 2]);
        }
        if p.capped != Some(false) && r > 0. {
            self.disk(r, -h / 2., -1., n, trig);
        }
        Ok(())
    }
    fn sphere(&mut self, r: f64, n: usize, trig: Trig) {
        for i in 0..=n {
            let (sp, cp) = trig(PI * i as f64 / n as f64);
            for j in 0..=n {
                let (s, c) = trig(angle(j, n));
                let v = [r * sp * s, r * cp, r * sp * c];
                self.vertex(v, v.map(|x| x / r), [ratio(j, n), ratio(i, n)]);
            }
        }
        self.grid(n, n, true);
    }
    fn lathe(&mut self, profile: &[V2], n: usize, trig: Trig) {
        if profile.len() < 2 {
            return;
        }
        let last = profile.len() - 1;
        let total: f64 = profile.windows(2).map(|w| distance(w[0], w[1])).sum();
        let mut arc = 0.;
        for (i, &[r, y]) in profile.iter().enumerate() {
            let a = profile[i.saturating_sub(1)];
            let b = profile[(i + 1).min(last)];
            let [x_normal, y_normal] = perpendicular(a, b);
            arc += distance(a, [r, y]);
            let v = if total > 0. { arc / total } else { 0. };
            for j in 0..=n {
                let (s, c) = trig(angle(j, n));
                self.vertex(
                    [r * s, y, r * c],
                    [x_normal * s, y_normal, x_normal * c],
                    [ratio(j, n), v],
                );
            }
        }
        self.grid(last, n, false);
    }
    fn tube(&mut self, path: &[V3], r: f64, n: usize, trig: Trig) {
        if path.len() < 2 || r <= 0. {
            return;
        }
        let last = path.len() - 1;
        let mut u = 0.;
        for (i, &point) in path.iter().enumerate() {
            let a = path[i.saturating_sub(1)];
            let b = path[(i + 1).min(last)];
            let tangent = unit(sub(b, a));
            let reference = if tangent[1].abs() < 0.9 {
                [0., 1., 0.]
            } else {
                [1., 0., 0.]
            };
            let normal = unit(cross(reference, tangent));
            let bin = cross(tangent, normal);
            u += hypot3(sub(point, a));
            for j in 0..=n {
                let (s, c) = trig(angle(j, n));
                let v = [0, 1, 2].map(|k| normal[k] * c + bin[k] * s);
                self.vertex([0, 1, 2].map(|k| point[k] + r * v[k]), v, [u, ratio(j, n)]);
            }
        }
        self.grid(last, n, false);
    }
    fn extrude(&mut self, shape: &[V2], depth: f64, bevel: bool) {
        let n = shape.len();
        if n < 3 {
            return;
        }
        fn bounds(points: &[V2]) -> [V2; 2] {
            let mut lo = [f64::INFINITY; 2];
            let mut hi = [f64::NEG_INFINITY; 2];
            for p in points {
                for k in 0..2 {
                    lo[k] = lo[k].min(p[k]);
                    hi[k] = hi[k].max(p[k]);
                }
            }
            [lo, [hi[0] - lo[0], hi[1] - lo[1]]]
        }
        let mut perim = vec![0.];
        for i in 0..n {
            perim.push(perim[i] + distance(shape[i], shape[(i + 1) % n]));
        }
        let inner;
        let mut bands = Vec::<(f64, &[V2])>::new();
        let cap = if bevel {
            let center = [0, 1].map(|i| shape.iter().map(|p| p[i]).sum::<f64>() / n as f64);
            let radius = shape
                .iter()
                .map(|&v| distance(v, center))
                .fold(1e-9, f64::max);
            let [_, [w, h]] = bounds(shape);
            let k = (0.05 * w.min(h) / radius).min(0.9);
            inner = shape
                .iter()
                .map(|v| [0, 1].map(|i| v[i] + (center[i] - v[i]) * k))
                .collect::<Vec<_>>();
            let b = (0.2 * depth).min(depth / 2.);
            let cap = inner.as_slice();
            bands.extend([(0., cap), (b, shape), (depth - b, shape), (depth, cap)]);
            cap
        } else {
            bands.extend([(0., shape), (depth, shape)]);
            shape
        };
        for pair in bands.windows(2) {
            let (z0, lo) = pair[0];
            let (z1, hi) = pair[1];
            for i in 0..n {
                let j = (i + 1) % n;
                let [nx, ny] = perpendicular(shape[i], shape[j]);
                let a = self.base();
                let u0 = perim[i] / perim[n];
                let u1 = perim[i + 1] / perim[n];
                for ([x, y], z, u) in [
                    (hi[i], z1, u0),
                    (lo[i], z0, u0),
                    (lo[j], z0, u1),
                    (hi[j], z1, u1),
                ] {
                    self.vertex([x, y, z], [nx, ny, 0.], [u, z / depth]);
                }
                self.quad(a, a + 1, a + 2, a + 3);
            }
        }
        let [[lx, ly], [w, h]] = bounds(cap);
        for (z, dir) in [(0., -1.), (depth, 1.)] {
            let a = self.base();
            for &[x, y] in cap {
                self.vertex(
                    [x, y, z],
                    [0., 0., dir],
                    [(x - lx) / w.max(1e-9), (y - ly) / h.max(1e-9)],
                );
            }
            for i in 1..(n - 1) as u32 {
                let b = a + i;
                self.indices.extend(if dir > 0. {
                    [a, b, b + 1]
                } else {
                    [a, b + 1, b]
                });
            }
        }
    }
    fn raw(&mut self, p: &Part) {
        for (i, v) in p.positions.as_chunks::<3>().0.iter().enumerate() {
            let n = p.normals.get(3 * i..3 * i + 3).unwrap_or(&[0., 1., 0.]);
            let uv = p.uvs.get(2 * i..2 * i + 2).unwrap_or(&[0., 0.]);
            self.vertex([v[0], v[1], v[2]], [n[0], n[1], n[2]], [uv[0], uv[1]]);
        }
        for t in p.indices.as_chunks::<3>().0 {
            if t.iter()
                .all(|&i| i >= 0 && (i as usize) < self.vertices.len())
            {
                self.indices.extend(t.iter().map(|&i| i as u32));
            }
        }
    }
    pub(super) fn generate(&mut self, p: &Part, n: usize, trig: Trig) -> Result<()> {
        match p.op.as_str() {
            "box" | "plane" => self.solid(p)?,
            "cyl" => self.cylinder(p, n, trig)?,
            "cone" => self.cone(p, n, trig)?,
            "sphere" => self.sphere(p.size.first().copied().unwrap_or(0.5), n, trig),
            "lathe" => self.lathe(&p.profile, n, trig),
            "tube" => self.tube(&p.path, p.r.unwrap_or(0.02), n, trig),
            "extrude" => self.extrude(&p.shape, p.depth.unwrap_or(0.1), p.bevel),
            "raw" => self.raw(p),
            _ => return Err(invalid(format!("unknown op {}", p.op))),
        }
        Ok(())
    }
}
