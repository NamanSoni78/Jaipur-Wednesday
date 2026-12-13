use super::{Heightfield, LIFT};
use jw_fmt::invalid;
use std::io::Result;

/// Signed curb distance in metres, normalized to R8 over [-4, +4].
/// A four metre gradient covers both the gravel shoulder and the transition
/// back to native soil. Adjacent chunks accept the same world coordinates.
/// No coverage is baked into the original ground or placement data.
pub fn road_mask(x0: f64, z0: f64, edge: usize, boxes: &[f64]) -> Result<Vec<u8>> {
    let (slabs, tail) = boxes.as_chunks::<6>();
    if !tail.is_empty() || !(1..=2048).contains(&edge) || !x0.is_finite() || !z0.is_finite() {
        return Err(invalid("invalid road distance tile"));
    }
    let mut pixels = vec![0u8; edge * edge];
    let step = 400. / edge as f64;
    let bound = |a: f64| (a / step).floor().clamp(0., edge as f64) as usize;
    for &[x, z, cos, sin, w, d] in slabs {
        if w <= 0. || d <= 0. || ![x, z, cos, sin, w, d].into_iter().all(f64::is_finite) {
            return Err(invalid("invalid road footprint"));
        }
        // A small extension under authored joints closes the sub-metre gaps
        // between carriageway units. It does not widen lanes or move props.
        let a = w * 0.5;
        let b = d * 0.5 + 0.46;
        let rx = (a + 4.) * cos.abs() + (b + 4.) * sin.abs();
        let rz = (a + 4.) * sin.abs() + (b + 4.) * cos.abs();
        let x_start = bound(x - x0 - rx);
        let x_end = bound(x - x0 + rx + step);
        for j in bound(z - z0 - rz)..bound(z - z0 + rz + step) {
            let dz = z0 + (j as f64 + 0.5) * step - z;
            let row = &mut pixels[j * edge..(j + 1) * edge];
            for (i, byte) in row[x_start..x_end].iter_mut().enumerate() {
                let dx = x0 + ((x_start + i) as f64 + 0.5) * step - x;
                let u = (dx * cos - dz * sin).abs() - a;
                let v = (dx * sin + dz * cos).abs() - b;
                let outside = if u > 0. && v > 0. {
                    (u * u + v * v).sqrt()
                } else {
                    u.max(v)
                };
                *byte = (*byte).max((128.5 - 32. * outside) as u8);
            }
        }
    }
    Ok(pixels)
}

impl Heightfield {
    /// Shared R32F vertex elevations. The outer rings take every other
    /// vertex and retain the same diagonal, exactly as the terrain worker.
    pub fn lattice(&self, intervals: usize) -> Result<Vec<f32>> {
        if !(1..=2048).contains(&intervals) {
            return Err(invalid("invalid terrain grid dimensions"));
        }
        let step = self.side / intervals as f64;
        let mut vertices = Vec::with_capacity((intervals + 1).pow(2));
        for j in 0..=intervals {
            let z = j as f64 * step - self.side * 0.5;
            for i in 0..=intervals {
                let x = i as f64 * step - self.side * 0.5;
                vertices.push((self.height(x, z) + LIFT) as f32);
            }
        }
        Ok(vertices)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn roads_bridge_short_joints_without_shifting_kerbs() {
        let spans = [100., 99., 1., 0., 7., 4.8, 100., 104.4, 1., 0., 7., 4.8];
        let m = road_mask(0., 0., 400, &spans).unwrap();
        assert!(m[101 * 400 + 100] >= 128);
        assert_eq!(m[99 * 400 + 103], 128);
        assert_eq!(m[99 * 400 + 104], 96);
        assert_eq!(m[99 * 400 + 107], 0);
    }

    #[test]
    fn rotated_boundary_and_order_independence() {
        let b = [400., 6., 0., 1., 6., 11.];
        let left = road_mask(0., 0., 400, &b).unwrap();
        let right = road_mask(400., 0., 400, &b).unwrap();
        for j in 0..16 {
            assert_eq!(left[400 * j + 399], right[400 * j]);
        }
        let c = [396., 5., 1., 0., 4., 10.];
        assert_eq!(
            road_mask(0., 0., 64, &[b, c].concat()).unwrap(),
            road_mask(0., 0., 64, &[c, b].concat()).unwrap()
        );
        assert!(road_mask(0., 0., 1024, &[0.]).is_err());
    }

    #[test]
    fn mesh_vertices_match_ground_with_lift() {
        let h = Heightfield::new(&[0, 0, 14, 3, 7, 0, 0, 4], 2, 400.).unwrap();
        let data = h.lattice(50).unwrap();
        assert_eq!(data.len(), 51 * 51);
        for j in 0..=50 {
            for i in 0..=50 {
                let expected = h.ground(8. * i as f64 - 200., 8. * j as f64 - 200.);
                assert!((expected - data[j * 51 + i] as f64).abs() < 1e-5);
            }
        }
        assert!(h.lattice(0).is_err());
    }
}
