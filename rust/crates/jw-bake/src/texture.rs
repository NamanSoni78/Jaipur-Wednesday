//! Small native BC7 encoder for the 64/128px recipe arrays.
//! Mips are filtered in linear light, weighting by alpha to avoid fringes
//! on cutout leaves and jalis. Blocks retain independent alpha when needed. Fallback PNGs are never modified.
use crate::{catalog::ROOT, files::write_pack};
use jw_fmt::{invalid, words, Kind};
use serde_json::{json, Value};
use std::{
    collections::BTreeMap,
    fs::File,
    io::{BufReader, Result},
    path::{Path, PathBuf},
};

type Pixel = [u8; 4];

fn decode(path: &Path, world: bool) -> Result<(usize, Vec<Pixel>)> {
    let mut decoder = png::Decoder::new(BufReader::new(File::open(path)?));
    decoder.set_transformations(png::Transformations::normalize_to_color8());
    let mut reader = decoder.read_info().map_err(|e| invalid(e.to_string()))?;
    let n = reader.info().width as usize;
    if reader.info().height as usize != n
        || !(if world {
            matches!(n, 512 | 2048)
        } else {
            matches!(n, 64 | 128)
        })
    {
        return Err(invalid(format!(
            "unexpected texture dimensions: {}",
            path.display()
        )));
    }
    let mut data = vec![0; reader.output_buffer_size()];
    let frame = reader
        .next_frame(&mut data)
        .map_err(|e| invalid(e.to_string()))?;
    let channels = frame.color_type.samples();
    let mut pixels = Vec::with_capacity(n * n);
    // Compressed blocks cannot be flipped by unpackFlipY. Store row 0 at the UV origin.
    for row in data[..frame.buffer_size()].chunks_exact(n * channels).rev() {
        for c in row.chunks_exact(channels) {
            pixels.push(match c {
                [r, g, b, a] => [*r, *g, *b, *a],
                [r, g, b] => [*r, *g, *b, 255],
                [v, a] => [*v, *v, *v, *a],
                [v] => [*v, *v, *v, 255],
                _ => return Err(invalid("invalid channels")),
            });
        }
    }
    Ok((n, pixels))
}

fn mipmap(pixels: &[Pixel], n: usize, linear: &[f32; 256]) -> Vec<Pixel> {
    let mut out = Vec::with_capacity(n * n / 4);
    for y in (0..n).step_by(2) {
        for x in (0..n).step_by(2) {
            let i = y * n + x;
            let mut sum = [0f32; 3];
            let mut alpha = 0.;
            for &j in &[i, i + 1, i + n, i + n + 1] {
                let p = pixels[j];
                let w = p[3] as f32;
                alpha += w;
                for k in 0..3 {
                    sum[k] += linear[p[k] as usize] * w;
                }
            }
            let mut dst = [0; 4];
            if alpha > 0. {
                for k in 0..3 {
                    let l = sum[k] / alpha;
                    let s = if l < 0.0031308 {
                        l * 12.92
                    } else {
                        1.055 * l.powf(1. / 2.4) - 0.055
                    };
                    dst[k] = (s * 255.).round() as u8;
                }
            }
            dst[3] = (alpha * 0.25).round() as u8;
            out.push(dst);
        }
    }
    out
}

fn compress(dst: &mut Vec<u8>, pixels: &[Pixel], n: usize) {
    for y in (0..n).step_by(4) {
        for x in (0..n).step_by(4) {
            let block = std::array::from_fn(|i| {
                pixels[(y + i / 4).min(n - 1) * n + (x + i % 4).min(n - 1)]
            });
            dst.extend(crate::bc7::encode(&block));
        }
    }
}

fn ktx(edge: u32, layers: u32, levels: &[Vec<u8>], srgb: bool) -> Vec<u8> {
    // KTX2 level offsets are 64 bit. Store the tail first and align every
    // image to the 16-byte block size. BC7, BT.709 primaries, straight alpha.
    let count = levels.len() as u32;
    let dfd = 80 + count * 24;
    let mut out = b"\xabKTX 20\xbb\r\n\x1a\n".to_vec();
    words(
        &mut out,
        &[
            if srgb { 146 } else { 145 },
            1,
            edge,
            edge,
            0,
            layers,
            1,
            count,
            0,
            dfd,
            44,
            0,
            0,
            0,
            0,
            0,
            0,
        ],
    );
    out.resize(dfd as usize, 0);
    words(
        &mut out,
        &[
            44,
            0,
            2 | (40 << 16),
            134 | (1 << 8) | ((if srgb { 2 } else { 1 }) << 16),
            0x0303,
            16,
            0,
            127 << 16,
            0,
            0,
            u32::MAX,
        ],
    );
    out.resize(out.len().next_multiple_of(16), 0);
    for (i, level) in levels.iter().enumerate().rev() {
        let offset = out.len() as u64;
        let length = level.len() as u64;
        let at = 80 + 24 * i;
        out[at..at + 8].copy_from_slice(&offset.to_le_bytes());
        out[at + 8..at + 16].copy_from_slice(&length.to_le_bytes());
        out[at + 16..at + 24].copy_from_slice(&length.to_le_bytes());
        out.extend(level);
    }
    out
}

fn linear_light() -> [f32; 256] {
    std::array::from_fn(|i| {
        let v = i as f32 / 255.;
        if v <= 0.04045 {
            v / 12.92
        } else {
            ((v + 0.055) / 1.055).powf(2.4)
        }
    })
}

pub fn write(dir: &Path, generation: u32, paths: &[PathBuf]) -> Result<Vec<Value>> {
    let root = PathBuf::from(ROOT).join("tex");
    let mut arrays = BTreeMap::new();
    for path in paths
        .iter()
        .filter(|p| p.starts_with(&root) && p.extension().is_some_and(|s| s == "png"))
    {
        let key = path
            .strip_prefix(&root)
            .unwrap()
            .with_extension("")
            .to_string_lossy()
            .replace('\\', "/");
        let (edge, pixels) = decode(path, false)?;
        arrays
            .entry(edge)
            .or_insert_with(Vec::new)
            .push((key, pixels));
    }
    let linear = linear_light();
    let mut schedule = Vec::new();
    for (edge, mut textures) in arrays {
        textures.insert(0, (String::new(), vec![[255; 4]; edge * edge]));
        let mut levels = vec![Vec::new(); edge.ilog2() as usize + 1];
        let mut names = Vec::new();
        for (id, mut pixels) in textures {
            let mut n = edge;
            for level in &mut levels {
                compress(level, &pixels, n);
                if n > 1 {
                    pixels = mipmap(&pixels, n, &linear);
                    n /= 2;
                }
            }
            names.push(id);
        }
        let data = ktx(edge as u32, names.len() as u32, &levels, true);
        let bytes = levels.iter().map(Vec::len).sum::<usize>();
        println!(
            "BC7 sRGB {edge}px · {} PNGs + white · {} mips · {bytes} GPU bytes",
            names.len() - 1,
            levels.len()
        );
        write_pack(
            dir,
            &format!("a{edge}"),
            Kind::Atlas,
            generation,
            edge as u32,
            &data,
        )?;
        schedule.push(json!({"edge":edge,"names":names,"bytes":bytes,"mips":levels.iter().map(Vec::len).collect::<Vec<_>>()}));
    }
    Ok(schedule)
}

// Normal maps contain signed directions. Average the vectors and normalize,
// without applying a color transfer function on either side of the filter.
fn normal_mip(pixels: &[Pixel], n: usize) -> Vec<Pixel> {
    let mut out = Vec::with_capacity(n * n / 4);
    for y in (0..n).step_by(2) {
        for x in (0..n).step_by(2) {
            let i = y * n + x;
            let sum: [f32; 3] = std::array::from_fn(|k| {
                [i, i + 1, i + n, i + n + 1]
                    .iter()
                    .map(|&j| f32::from(pixels[j][k]) - 127.5)
                    .sum()
            });
            let len = sum.iter().map(|x| x * x).sum::<f32>().sqrt();
            let mut pixel = [128, 128, 255, 255];
            if len > 1e-5 {
                for k in 0..3 {
                    pixel[k] = (127.5 + sum[k] * (127.5 / len)).round() as u8;
                }
            }
            out.push(pixel);
        }
    }
    out
}

fn ground_images(name: &str, count: usize, start: usize) -> Result<Vec<Vec<Pixel>>> {
    let path = Path::new("public/world/atlas").join(name);
    let (edge, atlas) = decode(&path, true)?;
    let grid = edge / 512;
    if start + count > grid * grid {
        return Err(invalid("ground atlas extent"));
    }
    Ok((start..start + count)
        .map(|i| {
            let base = (i / grid * edge + i % grid) * 512;
            let mut tile = Vec::with_capacity(512 * 512);
            for row in 0..512 {
                let k = base + row * edge;
                tile.extend_from_slice(&atlas[k..k + 512]);
            }
            tile
        })
        .collect())
}

/// Only six of sixteen ground tiles contain art. Slicing before filtering
/// also prevents black seams at coarse mip levels. Normal and water maps
/// share a linear BC7 container but have independent texture samplers.
pub fn terrain(dir: &Path, generation: u32) -> Result<Value> {
    let image = ground_images("ground_atlas.png", 6, 0)?;
    let mut normals = ground_images("ground_normal.png", 1, 2)?;
    normals.extend(ground_images("water_normal.png", 1, 0)?);
    let linear = linear_light();
    let mut result = json!({});
    for (key, item, srgb, images) in [
        ("color", 512, true, image),
        ("normals", 513, false, normals),
    ] {
        let layers = images.len();
        let mut levels = vec![Vec::new(); 10];
        for mut pixels in images {
            let mut edge = 512;
            for level in &mut levels {
                compress(level, &pixels, edge);
                if edge > 1 {
                    pixels = if srgb {
                        mipmap(&pixels, edge, &linear)
                    } else {
                        normal_mip(&pixels, edge)
                    };
                    edge /= 2;
                }
            }
        }
        let bytes = levels.iter().map(Vec::len).sum::<usize>();
        let payload = ktx(512, layers as u32, &levels, srgb);
        write_pack(
            dir,
            &format!("a{item}"),
            Kind::Atlas,
            generation,
            item,
            &payload,
        )?;
        println!("BC7 terrain {key} · {layers} layers · {bytes} GPU bytes");
        result[key] = json!({"item":item,"edge":512,"layers":layers,"bytes":bytes,"mips":levels.iter().map(Vec::len).collect::<Vec<_>>()});
    }
    Ok(result)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn normal_tiles_use_linear_transfer() {
        assert_eq!(
            normal_mip(&[[128, 128, 255, 255]; 4], 2),
            [[128, 128, 255, 255]]
        );
        let file = ktx(1, 1, &[vec![0; 16]], false);
        assert_eq!(file[12], 145);
        assert_eq!(file[80 + 24 + 14], 1);
    }
    #[test]
    fn bc7_mip_tail() {
        let block = [[255, 255, 255, 255]; 16];
        let mut dst = Vec::new();
        compress(&mut dst, &block[..1], 1);
        assert_eq!(dst.len(), 16);
        let file = ktx(1, 1, &[dst], true);
        assert_eq!(file.len() % 16, 0);
        let offset = u64::from_le_bytes(file[80..88].try_into().unwrap()) as usize;
        assert_eq!(file.len() - offset, 16);
    }
}
