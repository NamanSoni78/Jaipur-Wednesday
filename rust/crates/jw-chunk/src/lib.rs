//! Worker data plane. Native baking reduces W31 affine transforms to eight
//! nonconstant lanes. WASM expands each layer into one transferable allocation.
#![forbid(unsafe_code)]

#[cfg(not(target_arch = "wasm32"))]
pub mod bake;
pub mod mesh;
pub mod visibility;
#[cfg(target_arch = "wasm32")]
mod wasm;
pub mod weather;

use jw_fmt::{invalid, words, Reader};
use std::io::Result;

const MAX_INSTANCES: usize = 500_000;
const LANES: [usize; 8] = [0, 2, 5, 8, 10, 12, 13, 14];

/// Matrices and colours are contiguous per group. No JS trigonometry, hash,
/// variant resolution, partitioning or per-instance allocations at runtime.
pub fn expand(payload: &[u8]) -> Result<Vec<u8>> {
    expand_for_ring(payload, None)
}

/// Maximum horizontal distance of the camera from the chunk centre at
/// which any member of a group could appear. Heights and frustum planes
/// only reject more objects. Include exit hysteresis, the 1 m caster pad,
/// and 0.25 m of float slack. No assumption about containment in a chunk.
fn reach(input: &[u8], bbox: &[f32; 3], centre: [f32; 2]) -> f32 {
    let mut max = 0f32;
    for packed in input.as_chunks::<32>().0 {
        let [a, b, sy, c, d, x, _, z] = packed
            .as_chunks::<4>()
            .0
            .first_chunk::<8>()
            .unwrap()
            .map(f32::from_le_bytes);
        let h = bbox[1] * sy;
        let r = 0.5
            * (bbox[0] * bbox[0] * (a * a + b * b) + h * h + bbox[2] * bbox[2] * (c * c + d * d))
                .sqrt();
        let dx = x - centre[0];
        let dz = z - centre[1];
        let far = (dx * dx + dz * dz).sqrt() + (95f32.max(190. * r)) * 1.08 + r + 1.25;
        if !far.is_finite() {
            return f32::INFINITY;
        }
        max = max.max(far);
    }
    max
}

// The optional float per group is transport scratch. The on-disk format
// and the canonical unfiltered decode used for parity do not change.
pub fn expand_for_ring(payload: &[u8], bounds: Option<(&[[f32; 3]], [f32; 2])>) -> Result<Vec<u8>> {
    let mut r = Reader::new(payload);
    let total = r.count(MAX_INSTANCES)?;
    let layers = r.count(16)?;
    if total > payload.len() / 44 {
        return Err(invalid("short chunk"));
    }
    let mut out =
        Vec::with_capacity(payload.len() + if bounds.is_some() { 36 } else { 32 } * total);
    words(&mut out, &[total as u32, layers as u32]);
    let mut remaining = total;
    for _ in 0..layers {
        let layer = r.count(3)?;
        let q = r.word()?;
        if q != u32::MAX && q > 3 {
            return Err(invalid("bad quadrant"));
        }
        let groups = r.count(remaining)?;
        words(&mut out, &[layer as u32, q, groups as u32]);
        out.extend(r.take(16)?);
        for _ in 0..groups {
            let id = r.word()?;
            let count = r.count(remaining)?;
            remaining -= count;
            words(&mut out, &[id, count as u32]);
            let input = r.take(count * 32)?;
            if let Some((sizes, centre)) = bounds {
                let bbox = sizes
                    .get(id as usize)
                    .ok_or_else(|| invalid("missing catalog bounds"))?;
                out.extend(reach(input, bbox, centre).to_le_bytes());
            }
            let start = out.len();
            out.resize(start + count * 64, 0);
            for (packed, m) in input
                .as_chunks::<32>()
                .0
                .iter()
                .zip(out[start..].as_chunks_mut::<64>().0)
            {
                for (&lane, v) in LANES.iter().zip(packed.as_chunks::<4>().0) {
                    m[lane * 4..lane * 4 + 4].copy_from_slice(v);
                }
                m[60..64].copy_from_slice(&1f32.to_le_bytes());
            }
            out.extend(r.take(count * 12)?);
        }
    }
    if remaining != 0 {
        return Err(invalid("missing instances"));
    }
    // Optional JWS1 table uses the same group/instance order. Keep the
    // canonical v1 decode byte-for-byte identical for existing consumers.
    if !r.is_empty() {
        if r.take(4)? != b"JWS1" {
            return Err(invalid("unknown chunk section"));
        }
        let parents = r.take(total * 4)?;
        if bounds.is_some() {
            out.extend(parents);
        }
    }
    r.finish()?;
    Ok(out)
}

#[cfg(test)]
mod tests {
    use super::*;
    use jw_fmt::floats;
    #[test]
    fn expand_layout_and_short_input() {
        let mut bytes = Vec::new();
        words(&mut bytes, &[1, 1, 0, u32::MAX, 1, 0, 0, 0, 0, 5, 1]);
        floats(
            &mut bytes,
            &[2., -0., 3., 0., 4., 5., 6., 7., 0.5, 0.4, 0.3],
        );
        let mut full = bytes[..44].to_vec();
        floats(
            &mut full,
            &[
                2., 0., -0., 0., 0., 3., 0., 0., 0., 0., 4., 0., 5., 6., 7., 1., 0.5, 0.4, 0.3,
            ],
        );
        assert_eq!(expand(&bytes).unwrap(), full);
        let expanded = expand_for_ring(&bytes, Some((&[[1., 1., 1.]; 6], [2., 3.]))).unwrap();
        let radius = 0.5 * (4f32 + 9. + 16.).sqrt();
        let limit = f32::from_le_bytes(expanded[44..48].try_into().unwrap());
        let expected = 5. + 190. * radius * 1.08 + radius + 1.;
        assert!((limit - expected - 0.25).abs() < 0.001);
        assert_eq!([&expanded[..44], &expanded[48..]].concat(), full);
        assert!(expand_for_ring(&bytes, Some((&[], [0.; 2]))).is_err());
        for i in 0..bytes.len() {
            assert!(expand(&bytes[..i]).is_err());
        }
        let mut section = bytes.clone();
        section.extend(b"JWS1");
        assert!(expand(&section).is_err());
        words(&mut section, &[0x8000000c]);
        assert_eq!(expand(&section).unwrap(), full);
        let tagged = expand_for_ring(&section, Some((&[[1., 1., 1.]; 6], [2., 3.]))).unwrap();
        assert_eq!(&tagged[expanded.len()..], &0x8000000cu32.to_le_bytes());
        bytes.push(0);
        assert!(expand(&bytes).is_err());
    }
}
