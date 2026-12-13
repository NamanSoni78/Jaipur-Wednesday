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
    let mut r = Reader::new(payload);
    let total = r.count(MAX_INSTANCES)?;
    let layers = r.count(16)?;
    if total > payload.len() / 44 {
        return Err(invalid("short chunk"));
    }
    let mut out = Vec::with_capacity(payload.len() + 32 * total);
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
        for i in 0..bytes.len() {
            assert!(expand(&bytes[..i]).is_err());
        }
        bytes.push(0);
        assert!(expand(&bytes).is_err());
    }
}
