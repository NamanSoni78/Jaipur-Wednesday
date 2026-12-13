//! Periodic channels for the renderer's volume density. The same bytes are
//! generated in one call on native/WASM targets, with no random browser state.

const N: usize = 256;

fn value(field: &[f32], x: f64, z: f64, cells: usize, layer: usize) -> f64 {
    let u = x * cells as f64;
    let v = z * cells as f64;
    let (i, j) = (u as usize, v as usize);
    let (a, b) = (u - i as f64, v - j as f64);
    let s = a * a * (3. - 2. * a);
    let t = b * b * (3. - 2. * b);
    let at = |dx, dz| {
        let k = (layer + ((j + dz) & (cells - 1))) * N + ((i + dx) & (cells - 1));
        f64::from(field[k])
    };
    (1. - t) * ((1. - s) * at(0usize, 0usize) + s * at(1, 0))
        + t * ((1. - s) * at(0, 1) + s * at(1, 1))
}

fn billow(field: &[f32], x: f64, z: f64) -> f64 {
    let u = x * 32.;
    let v = z * 32.;
    let mut nearest = 1.0_f64;
    for j in (v as i32 - 1)..=(v as i32 + 1) {
        for i in (u as i32 - 1)..=(u as i32 + 1) {
            let k = (j & 31) as usize * N + (i & 31) as usize + 160;
            let dx = u - f64::from(i) - f64::from(field[k]);
            let dz = v - f64::from(j) - f64::from(field[k + 32]);
            nearest = nearest.min(dx * dx + dz * dz);
        }
    }
    1. - nearest.sqrt()
}

pub fn cloud_field(mut seed: u32) -> Vec<u8> {
    let mut field = vec![0.0_f32; N * N];
    for v in &mut field {
        seed = seed.wrapping_mul(1664525).wrapping_add(1013904223);
        *v = seed as f32 * (1. / 4294967296.);
    }
    let mut rgba = vec![0; N * N * 4];
    for (i, pixel) in rgba.as_chunks_mut::<4>().0.iter_mut().enumerate() {
        let x = ((i % N) as f64 + 0.5) / N as f64;
        let z = ((i / N) as f64 + 0.5) / N as f64;
        let a = value(&field, x, z, 8, 0);
        let b = value(&field, x, z, 16, 8);
        let c = value(&field, x, z, 32, 24);
        let d = value(&field, x, z, 64, 56);
        let e = value(&field, x, z, 128, 120);
        let byte = |x: f64| (255. * x + 0.5) as u8;
        pixel[0] = byte(0.54 * a + 0.24 * b + 0.13 * c + 0.065 * d + 0.025 * e);
        pixel[1] = byte(billow(&field, x, z));
        pixel[2] = byte(0.49 * c + 0.34 * d + 0.17 * e);
        pixel[3] = byte(0.54 * b + 0.28 * c + 0.18 * e);
    }
    rgba
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn weather_is_periodic_and_has_contrast() {
        let field = cloud_field(0x4a57);
        assert_eq!(field.len(), N * N * 4);
        let mut peak = 0;
        for row in field.as_chunks::<{ N * 4 }>().0 {
            let delta = row[0].abs_diff(row[N * 4 - 4]);
            peak = peak.max(delta);
        }
        assert!(peak < 30);
        let cover = field
            .as_chunks::<4>()
            .0
            .iter()
            .filter(|p| p[0] > 150)
            .count();
        assert!((5000..31000).contains(&cover));
    }
}
