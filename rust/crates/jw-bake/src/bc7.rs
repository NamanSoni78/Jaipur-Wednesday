//! BC7 modes 1, 4, 5 and 6. All endpoints, weights, partition masks and
//! fix-up bits follow the BPTC block format. No external encoders required.
type Texel = [u8; 4];
type Block = [Texel; 16];
const W2: [i32; 4] = [0, 21, 43, 64];
const W3: [i32; 8] = [0, 9, 18, 27, 37, 46, 55, 64];
const W4: [i32; 16] = [0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64];
// Two-subset partitions with anchors 0 and 15. Bit i selects subset 1.
const SPLIT: [u16; 16] = [
    0xcccc, 0x8888, 0xeeee, 0xecc8, 0xc880, 0xfeec, 0xfec8, 0xec80, 0xc800, 0xffec, 0xfe80, 0xe800,
    0xffe8, 0xff00, 0xfff0, 0xf000,
];

#[derive(Default)]
struct Bits {
    data: u128,
    cursor: u32,
}
impl Bits {
    fn push(&mut self, v: u8, n: u32) {
        debug_assert!((v as u16) < 1u16 << n);
        self.data |= (v as u128) << self.cursor;
        self.cursor += n;
    }
    fn finish(self) -> [u8; 16] {
        debug_assert_eq!(self.cursor, 128);
        self.data.to_le_bytes()
    }
}

#[derive(Clone, Copy)]
struct Line {
    lo: Texel,
    hi: Texel,
    index: [u8; 16],
    error: i32,
}

fn distance<const N: usize>(a: Texel, b: Texel) -> i32 {
    (0..N)
        .map(|k| {
            let d = a[k] as i32 - b[k] as i32;
            d * d
        })
        .sum()
}
fn blend(a: u8, b: u8, w: i32) -> u8 {
    ((a as i32 * (64 - w) + b as i32 * w + 32) >> 6) as u8
}

fn quantize(v: Texel, bits: u32, shared: u8) -> Texel {
    match bits {
        // Mode 6 shares the endpoint's low bit across RGBA.
        8 => {
            let p = if v[3] == 255 {
                1
            } else {
                u8::from(v.iter().filter(|&&x| x & 1 != 0).count() >= 2)
            };
            v.map(|c| c & 254 | p)
        }
        // Mode 1 has a common P bit for the entire subset. Mode 5 has none.
        6 => v.map(|c| {
            let q = (c & 0xfc) | (shared << 1);
            q | (q >> 7)
        }),
        5 => v.map(|c| {
            let q = ((c as u32 * 31 + 127) / 255) as u8;
            q << 3 | q >> 2
        }),
        _ => v.map(|c| c & 254 | (c >> 7)),
    }
}

fn fit<const N: usize, const L: usize>(
    block: &Block,
    mask: u16,
    weights: &[i32; L],
    bits: u32,
    passes: usize,
) -> Line {
    let anchor = mask.trailing_zeros() as usize;
    let far = |p: Texel| {
        let mut at = anchor;
        let mut worst = 0;
        for (i, &v) in block.iter().enumerate() {
            if mask & (1 << i) == 0 {
                continue;
            }
            let error = distance::<N>(p, v);
            if error > worst {
                at = i;
                worst = error;
            }
        }
        block[at]
    };
    let mut a = far(block[anchor]);
    let mut b = far(a);
    let mut best = Line {
        lo: a,
        hi: b,
        index: [0; 16],
        error: i32::MAX,
    };
    for _ in 0..passes {
        let count = (0..3)
            .map(|i| ((a[i] >> 1) & 1) + ((b[i] >> 1) & 1))
            .sum::<u8>();
        let shared = u8::from(count >= 3);
        let lo = quantize(a, bits, shared);
        let hi = quantize(b, bits, shared);
        let palette = weights.map(|w| [0, 1, 2, 3].map(|k| blend(lo[k], hi[k], w)));
        let mut line = Line {
            lo,
            hi,
            index: [0; 16],
            error: 0,
        };
        let mut xx = 0f32;
        let mut xy = 0f32;
        let mut yy = 0f32;
        let mut cx = [0f32; 4];
        let mut cy = [0f32; 4];
        for (i, &p) in block.iter().enumerate() {
            if mask & (1 << i) == 0 {
                continue;
            }
            let mut opt = (i32::MAX, 0);
            for (j, &color) in palette.iter().enumerate() {
                // Preserve the same 0.45 alpha-test decision in colour and shadow passes.
                let crosses = N == 4 && (p[3] < 115) != (color[3] < 115);
                opt = opt.min((distance::<N>(p, color) + i32::from(crosses) * 10_000_000, j));
            }
            line.index[i] = opt.1 as u8;
            line.error += opt.0;
            let y = weights[opt.1] as f32 / 64.;
            let x = 1. - y;
            xx += x * x;
            xy += x * y;
            yy += y * y;
            for k in 0..N {
                cx[k] += x * p[k] as f32;
                cy[k] += y * p[k] as f32;
            }
        }
        if line.error >= best.error {
            break;
        }
        best = line;
        let det = xx * yy - xy * xy;
        if det <= 0.001 || best.error == 0 {
            break;
        }
        for k in 0..N {
            a[k] = ((yy * cx[k] - xy * cy[k]) / det).round() as u8;
            b[k] = ((xx * cy[k] - xy * cx[k]) / det).round() as u8;
        }
    }
    best
}

fn orient(mut line: Line, anchor: usize, mask: u8) -> Line {
    if line.index[anchor] > mask / 2 {
        std::mem::swap(&mut line.lo, &mut line.hi);
        for v in &mut line.index {
            *v = mask - *v;
        }
    }
    line
}
fn mode6(line: Line) -> [u8; 16] {
    let line = orient(line, 0, 15);
    let mut out = Bits::default();
    out.push(64, 7);
    for i in 0..4 {
        out.push(line.lo[i] >> 1, 7);
        out.push(line.hi[i] >> 1, 7);
    }
    out.push(line.lo[0] & 1, 1);
    out.push(line.hi[0] & 1, 1);
    for (i, &v) in line.index.iter().enumerate() {
        out.push(v, if i == 0 { 3 } else { 4 });
    }
    out.finish()
}
fn split_alpha<const LEVELS: usize>(
    block: &Block,
    weights: &[i32; LEVELS],
    bits: u32,
) -> (i32, [u8; 16]) {
    let mode4 = LEVELS == 8;
    let color_bits = if mode4 { 5 } else { 7 };
    let line = orient(fit::<3, 4>(block, u16::MAX, &W2, color_bits, 3), 0, 3);
    let quant = |v: u8| {
        if mode4 {
            let q = ((v as u32 * 63 + 127) / 255) as u8;
            let q = if v < 115 { q.min(28) } else { q.max(29) };
            (q << 2) | (q >> 4)
        } else {
            v
        }
    };
    let mut lo = quant(block.iter().map(|p| p[3]).min().unwrap());
    let mut hi = quant(block.iter().map(|p| p[3]).max().unwrap());
    let palette = weights.map(|w| blend(lo, hi, w));
    let mut error = line.error;
    let mut alpha = [0u8; 16];
    for (i, p) in block.iter().enumerate() {
        let (diff, v) = palette
            .iter()
            .enumerate()
            .filter(|(_, a)| (p[3] < 115) == (**a < 115))
            .map(|(j, &a)| (p[3].abs_diff(a) as i32, j as u8))
            .min()
            .unwrap();
        error += diff * diff;
        alpha[i] = v;
    }
    if alpha[0] as usize >= LEVELS / 2 {
        std::mem::swap(&mut lo, &mut hi);
        alpha = alpha.map(|v| (LEVELS - 1) as u8 - v);
    }
    let mut out = Bits::default();
    // Rotation zero. Mode 4 uses two RGB index bits and three alpha bits.
    out.push(if mode4 { 16 } else { 32 }, 8);
    for i in 0..3 {
        out.push(line.lo[i] >> (8 - color_bits), color_bits);
        out.push(line.hi[i] >> (8 - color_bits), color_bits);
    }
    let a_bits = if mode4 { 6 } else { 8 };
    out.push(lo >> (8 - a_bits), a_bits);
    out.push(hi >> (8 - a_bits), a_bits);
    for (i, &v) in line.index.iter().enumerate() {
        out.push(v, if i == 0 { 1 } else { 2 });
    }
    for (i, &v) in alpha.iter().enumerate() {
        out.push(v, bits - u32::from(i == 0));
    }
    (error, out.finish())
}
fn mode1(partition: usize, first: Line, second: Line) -> [u8; 16] {
    let lines = [orient(first, 0, 7), orient(second, 15, 7)];
    let mut out = Bits::default();
    out.push(2, 2);
    out.push(partition as u8, 6);
    for k in 0..3 {
        for line in &lines {
            out.push(line.lo[k] >> 2, 6);
            out.push(line.hi[k] >> 2, 6);
        }
    }
    for line in &lines {
        out.push((line.lo[0] >> 1) & 1, 1);
    }
    for (i, (left, right)) in lines[0].index.into_iter().zip(lines[1].index).enumerate() {
        let set = ((SPLIT[partition] >> i) & 1) as usize;
        out.push([left, right][set], if i == 0 || i == 15 { 2 } else { 3 });
    }
    out.finish()
}
pub fn encode(block: &Block) -> [u8; 16] {
    let main = fit::<4, 16>(block, u16::MAX, &W4, 8, 3);
    let mut best = (main.error, mode6(main));
    if block.iter().all(|v| v[3] == 255) {
        if best.0 > 1000 {
            for (i, &mask) in SPLIT.iter().enumerate() {
                let first = fit::<3, 8>(block, !mask, &W3, 6, 1);
                if first.error >= best.0 {
                    continue;
                }
                let second = fit::<3, 8>(block, mask, &W3, 6, 1);
                let error = first.error + second.error;
                if error < best.0 {
                    best = (error, mode1(i, first, second));
                }
                if best.0 < 192 {
                    break;
                }
            }
        }
    } else {
        let split = split_alpha(block, &W2, 2).min(split_alpha(block, &W3, 3));
        if split.0 < best.0 {
            best = split;
        }
    }
    best.1
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn anchors_all_lengths() {
        assert_eq!(encode(&[[255; 4]; 16])[0] & 127, 64);
        let mut b = [[0; 4]; 16];
        for (i, c) in b.iter_mut().enumerate() {
            *c = [
                (i * 17) as u8,
                (i * 7) as u8,
                0,
                if i % 2 == 0 { 255 } else { 0 },
            ];
        }
        assert_eq!(split_alpha(&b, &W2, 2).1[0] & 63, 32);
        for (i, &mask) in SPLIT.iter().enumerate() {
            assert_eq!(mask & 0x8001, 0x8000);
            let a = fit::<3, 8>(&b, !mask, &W3, 6, 1);
            let c = fit::<3, 8>(&b, mask, &W3, 6, 1);
            assert_eq!(mode1(i, a, c)[0], (i as u8) << 2 | 2);
        }
    }
}
