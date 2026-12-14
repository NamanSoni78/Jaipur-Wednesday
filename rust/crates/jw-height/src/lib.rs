//! The centimetre DEM is the authority for heights. Ground intersection and
//! grade checks use the same triangle split and 2 cm lift as buildGround.
#![forbid(unsafe_code)]

mod terrain;
pub use terrain::road_mask;

use jw_fmt::{invalid, words, Reader};
use std::io::Result;

const LIFT: f64 = 0.02;
pub const ROAD_LOW: f64 = -0.01;
pub const ROOT_LOW: f64 = -0.12;
pub const HIGH: f64 = 0.18;

pub struct Heightfield {
    data: Vec<u16>,
    n: usize,
    side: f64,
}

#[derive(Debug)]
pub struct Grade {
    pub dem: f64,
    pub surface: f64,
    pub base_delta: f64,
    pub center: f64,
    pub low: f64,
    pub high: f64,
}

impl Grade {
    pub fn values(&self) -> [f64; 6] {
        [
            self.dem,
            self.surface,
            self.base_delta,
            self.center,
            self.low,
            self.high,
        ]
    }
}

impl Heightfield {
    pub fn new(bytes: &[u8], n: usize, side: f64) -> Result<Self> {
        if !(2..=8192).contains(&n) || bytes.len() != n * n * 2 || !side.is_finite() || side <= 0. {
            return Err(invalid("invalid height dimensions"));
        }
        let data = bytes
            .as_chunks::<2>()
            .0
            .iter()
            .map(|b| u16::from_le_bytes([b[0], b[1]]))
            .collect();
        Ok(Self { data, n, side })
    }
    pub fn encode(&self) -> Vec<u8> {
        let mut out = Vec::with_capacity(self.n * self.n * 2 + 12);
        words(&mut out, &[self.n as u32]);
        out.extend(self.side.to_le_bytes());
        for sample in &self.data {
            out.extend(sample.to_le_bytes());
        }
        out
    }
    pub fn decode(bytes: &[u8]) -> Result<Self> {
        let mut r = Reader::new(bytes);
        let n = r.count(8192)?;
        let side = f64::from_le_bytes(r.take(8)?.try_into().unwrap());
        let result = Self::new(r.take(n * n * 2)?, n, side)?;
        r.finish()?;
        Ok(result)
    }
    pub fn height(&self, x: f64, z: f64) -> f64 {
        let axis = |coord: f64| {
            let f = ((coord + self.side / 2.) / self.side) * (self.n - 1) as f64;
            let i = (f.floor() as usize).min(self.n - 2);
            (i, (f - i as f64).clamp(0., 1.))
        };
        let (ix, u) = axis(x);
        let (iz, v) = axis(z);
        let i = iz * self.n + ix;
        let [a, b, c, d] = [i, i + 1, i + self.n, i + self.n + 1].map(|k| self.data[k] as f64);
        let top = a + (b - a) * u;
        let bottom = c + (d - c) * u;
        (top + (bottom - top) * v) / 100.
    }
    pub fn surface(&self, x: f64, z: f64, chunk: f64, n: u32) -> f64 {
        if n < 2 || chunk <= 0. {
            return f64::NAN;
        }
        let half = self.side / 2.;
        let count = (self.side / chunk).round().max(1.);
        let step = chunk / (n - 1) as f64;
        let axis = |v: f64| {
            let index = ((v + half) / chunk).floor().clamp(0., count - 1.);
            let start = -half + index * chunk;
            let cell = ((v - start) / step).floor().clamp(0., (n - 2) as f64);
            let p = start + cell * step;
            (p, ((v - p) / step).clamp(0., 1.))
        };
        let (x0, u) = axis(x);
        let (z0, v) = axis(z);
        let b = self.height(x0 + step, z0) + LIFT;
        let c = self.height(x0, z0 + step) + LIFT;
        if u + v <= 1. {
            let a = self.height(x0, z0) + LIFT;
            a + u * (b - a) + v * (c - a)
        } else {
            let d = self.height(x0 + step, z0 + step) + LIFT;
            d + (1. - u) * (c - d) + (1. - v) * (b - d)
        }
    }
    pub fn ground(&self, x: f64, z: f64) -> f64 {
        self.surface(x, z, 400., 51)
    }

    /// Mean rendered height in a square footprint, using stratified cell centres.
    pub fn average(&self, x: f64, z: f64, width: f64, samples: u32) -> f64 {
        let n = samples.clamp(1, 33);
        let offset = |i: u32| width * ((i as f64 + 0.5) / n as f64 - 0.5);
        let mut total = 0.;
        for i in 0..n {
            for j in 0..n {
                total += self.ground(x + offset(i), z + offset(j));
            }
        }
        total / (n * n) as f64
    }

    pub fn normal(&self, x: f64, z: f64, radius: f64) -> [f64; 3] {
        let r = radius.max(0.01);
        let dx = self.ground(x - r, z) - self.ground(x + r, z);
        let dz = self.ground(x, z - r) - self.ground(x, z + r);
        let v = [dx, 2. * r, dz];
        let inv = (dx * dx + 4. * r * r + dz * dz).sqrt().recip();
        v.map(|a| a * inv)
    }

    /// First intersection of a finite ray with the 8 m near mesh. Intersect
    /// each linear piece between successive x, z and x+z grid crossings, so
    /// a grazing ray cannot jump a narrow ridge. Returns metres, not steps.
    pub fn ray(&self, [x, y, z]: [f64; 3], direction: [f64; 3], limit: f64) -> Option<f64> {
        let norm = direction.iter().map(|v| v * v).sum::<f64>().sqrt();
        if norm <= 1e-12 || !norm.is_finite() || !limit.is_finite() || limit < 0. {
            return None;
        }
        let [dx, dy, dz] = direction.map(|v| v / norm);
        let half = self.side / 2.;
        let (mut start, mut end) = (0f64, limit);
        for (p, d) in [(x, dx), (z, dz)] {
            if d == 0. {
                if p.abs() > half {
                    return None;
                }
            } else {
                let a = (-half - p) / d;
                let b = (half - p) / d;
                start = start.max(a.min(b));
                end = end.min(a.max(b));
            }
        }
        if start > end {
            return None;
        }
        let height_diff = |t: f64| y + dy * t - self.ground(x + dx * t, z + dz * t);
        let mut t = start;
        let mut delta = height_diff(t);
        if dx == 0. && dz == 0. {
            let distance = -delta / dy;
            return (distance >= 0. && distance <= limit).then_some(distance);
        }
        for _ in 0..(4. * self.side / 8.).ceil() as usize + 8 {
            if delta.abs() < 1e-9 {
                return Some(t);
            }
            if t >= end {
                break;
            }
            let mut next = end;
            for (p, d) in [(x + half, dx), (z + half, dz), (x + z + self.side, dx + dz)] {
                if d.abs() < 1e-12 {
                    continue;
                }
                let cell = (p + d * t) / 8.;
                let edge = if d > 0. {
                    (cell + 1e-10).floor() + 1.
                } else {
                    (cell - 1e-10).ceil() - 1.
                };
                next = next.min((edge * 8. - p) / d);
            }
            let new_delta = height_diff(next);
            if delta * new_delta < 0. {
                return Some(t + (next - t) * delta / (delta - new_delta));
            }
            t = next;
            delta = new_delta;
        }
        None
    }

    /// Authored Y is the placement pivot. slab = [width, top relative
    /// to pivot, length] after scale. A zero footprint checks the root only.
    pub fn grade(&self, [x, y, z]: [f64; 3], degrees: f64, [w, top, d]: [f64; 3]) -> Grade {
        let dem = self.height(x, z);
        let surface = self.ground(x, z);
        let center = y + top - surface;
        let (mut low, mut high) = (center, center);
        if w > 0. || d > 0. {
            let (s, c) = degrees.to_radians().sin_cos();
            for i in -2..=2 {
                for j in -2..=2 {
                    let u = i as f64 * w * 0.25;
                    let v = j as f64 * d * 0.25;
                    let delta = y + top - self.ground(x + c * u + s * v, z - s * u + c * v);
                    low = low.min(delta);
                    high = high.max(delta);
                }
            }
        }
        Grade {
            dem,
            surface,
            base_delta: y - dem,
            center,
            low,
            high,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn corners_triangles_and_ray() {
        let h = Heightfield::new(&[0, 0, 100, 0, 100, 0, 200, 0], 2, 400.).unwrap();
        let g = Heightfield::decode(&h.encode()).unwrap();
        assert_eq!(g.height(800., -500.), 1.);
        assert_eq!(g.height(0., 0.), 1.);
        assert_eq!(g.ground(0., 0.), 1.02);
        assert!((g.surface(100., 100., 400., 26) - 1.52).abs() < 1e-12);
        assert_eq!(g.average(0., 0., 1., 1), 1.02);
        assert!(g.normal(0., 0., 0.2)[1] > 0.99);
        assert_eq!(g.ray([0., 3., 0.], [0., -5., 0.], 3.), Some(1.98));
        assert!(g.ray([0., 3., 0.], [0., 1., 0.], 10.).is_none());
        assert!(g.ray([-400., 1.02, 0.], [1., 0., 0.], 399.).is_none());
        let t = g.ray([-400., 1.02, 0.], [1., 0., 0.], 401.).unwrap();
        assert!((t - 400.).abs() < 1e-9);
        let slab = g.grade([0., 1., 0.], 90., [16., 0.04, 8.]);
        assert!(slab.low < 0. && slab.center > 0. && slab.high > slab.center);
    }
    #[test]
    fn rejects_bad_dimensions() {
        assert!(Heightfield::new(&[0; 8], 1, 8000.).is_err());
        assert!(Heightfield::new(&[0; 9], 2, 8000.).is_err());
        assert!(Heightfield::decode(&[0; 8]).is_err());
    }
}
