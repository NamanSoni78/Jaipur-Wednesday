//! Persistent sphere culling. Coherent blocks retain their previous state.
//! Hidden city blocks normally cost one bound test, without visiting props.
use jw_fmt::invalid;
use std::{collections::BTreeMap, io::Result};

#[derive(Clone, Copy)]
struct Instance {
    centre: [f32; 3],
    radius: f32,
    range: f32,
    index: u16,
    lod: u8,
}

impl Instance {
    fn detail(&self, view: &[f32; 28], planes: &[[f32; 4]]) -> u8 {
        let [x, y, z] = self.centre;
        let dx = x - view[24];
        let dy = y - view[25];
        let dz = z - view[26];
        let dist2 = dx * dx + dy * dy + dz * dz;
        let r = self.radius;
        let limit = self.range * view[27] * if self.lod < 3 { 1.08 } else { 1.0 } + r;
        let near = 42.0 + r;
        if dist2 >= near * near
            && (dist2 >= limit * limit
                || planes
                    .iter()
                    .any(|[a, b, c, d]| a * x + b * y + c * z + d < -r - 10.0))
        {
            return 3;
        }
        // Hysteresis prevents a small change of view from flipping an
        // entire row of facades between detail levels.
        let size = (r - 1.).max(0.);
        let a = (size * 11.).max(47.) * view[27] * if self.lod == 0 { 1.1 } else { 1. };
        let b = (size * 32.).max(138.) * view[27] * if self.lod < 2 { 1.1 } else { 1. };
        if dist2 < a * a {
            0
        } else if dist2 < b * b {
            1
        } else {
            2
        }
    }
}

struct Block {
    start: usize,
    end: usize,
    min: [f32; 3],
    max: [f32; 3],
    radius: f32,
    range: f32,
    shown: usize,
}

impl Block {
    fn new(items: &[Instance], start: usize, end: usize) -> Self {
        let mut min = [f32::INFINITY; 3];
        let mut max = [f32::NEG_INFINITY; 3];
        let (mut radius, mut range) = (0f32, 0f32);
        for s in &items[start..end] {
            for i in 0..3 {
                min[i] = min[i].min(s.centre[i]);
                max[i] = max[i].max(s.centre[i]);
            }
            radius = radius.max(s.radius);
            range = range.max(s.range);
        }
        Self {
            start,
            end,
            min,
            max,
            radius: radius + 0.02,
            range,
            shown: end - start,
        }
    }

    fn outside(&self, view: &[f32; 28], planes: &[[f32; 4]]) -> bool {
        let mut dist2 = 0.;
        for i in 0..3 {
            let v = view[24 + i];
            let d = (self.min[i] - v).max(v - self.max[i]).max(0.);
            dist2 += d * d;
        }
        let near = 42. + self.radius;
        if dist2 <= near * near {
            return false;
        }
        let limit = self.range * view[27] * 1.08 + self.radius;
        dist2 > limit * limit
            || planes.iter().any(|[a, b, c, d]| {
                let x = if *a > 0. { self.max[0] } else { self.min[0] };
                let y = if *b > 0. { self.max[1] } else { self.min[1] };
                let z = if *c > 0. { self.max[2] } else { self.min[2] };
                a * x + b * y + c * z + d < -self.radius - 10.
            })
    }
}

struct Batch {
    items: Vec<Instance>,
    blocks: Vec<Block>,
}

// A few distance classes keep long-range landmarks from waking every small
// object. Split crowded classes into ~100 m cells. Retain original instance
// IDs for the indirect list and never reorder the renderer’s matrices.
fn bin(x: f32, z: f32, range: f32, count: usize) -> usize {
    if count < 64 {
        return 0;
    }
    let band = if range < 160. {
        0
    } else if range < 340. {
        1
    } else if range < 650. {
        2
    } else if range < 1200. {
        3
    } else {
        4
    };
    if count < 512 {
        return band;
    }
    let i = ((x * 0.01).floor() as i32 & 3) as usize;
    let j = ((z * 0.01).floor() as i32 & 3) as usize;
    band * 16 + 4 * i + j
}

#[derive(Default)]
pub struct Visibility {
    batches: BTreeMap<u32, Batch>,
    changes: Vec<u32>,
    count: usize,
}

impl Visibility {
    /// Lanes per instance: world sphere xyz/r and the detail distance in metres.
    pub fn add(&mut self, id: u32, data: &[f32]) -> Result<()> {
        let (rows, tail) = data.as_chunks::<5>();
        if !tail.is_empty() || rows.len() > 65536 || id > 16383 || self.batches.contains_key(&id) {
            return Err(invalid("bad visibility batch"));
        }
        let mut ends = [0usize; 80];
        for &[x, y, z, r, range] in rows {
            if ![x, y, z, r, range].iter().all(|v| v.is_finite()) || r < 0. || range < 0. {
                return Err(invalid("invalid sphere"));
            }
            ends[bin(x, z, range, rows.len())] += 1;
        }
        let mut n = 0;
        for v in &mut ends {
            let count = *v;
            *v = n;
            n += count;
        }
        let mut items = vec![
            Instance {
                centre: [0.; 3],
                radius: 0.,
                range: 0.,
                index: 0,
                lod: 0
            };
            rows.len()
        ];
        for (index, &[x, y, z, radius, range]) in rows.iter().enumerate() {
            let k = bin(x, z, range, rows.len());
            items[ends[k]] = Instance {
                centre: [x, y, z],
                radius,
                range,
                index: index as u16,
                lod: 0,
            };
            ends[k] += 1;
        }
        let mut blocks = Vec::new();
        let mut start = 0;
        for end in ends {
            if end > start {
                blocks.push(Block::new(&items, start, end));
                start = end;
            }
        }
        self.count += rows.len();
        self.batches.insert(id, Batch { items, blocks });
        Ok(())
    }
    pub fn remove(&mut self, id: u32) {
        if let Some(batch) = self.batches.remove(&id) {
            self.count -= batch.items.len();
        }
    }
    pub fn len(&self) -> usize {
        self.count
    }
    pub fn is_empty(&self) -> bool {
        self.count == 0
    }
    /// Six normalized planes, camera xyz, detail multiplier. Pad planes to
    /// amortize camera motion and preserve off-axis casters near the viewer.
    pub fn update(&mut self, view: &[f32; 28]) -> usize {
        self.changes.clear();
        let planes = view[..24].as_chunks::<4>().0;
        let mut visible = 0;
        for (&id, batch) in &mut self.batches {
            for block in &mut batch.blocks {
                let skip = block.outside(view, planes);
                if skip && block.shown == 0 {
                    continue;
                }
                block.shown = 0;
                for sphere in &mut batch.items[block.start..block.end] {
                    let lod = if skip { 3 } else { sphere.detail(view, planes) };
                    if lod != sphere.lod {
                        sphere.lod = lod;
                        self.changes
                            .push((u32::from(lod) << 30) | (id << 16) | u32::from(sphere.index));
                    }
                    block.shown += usize::from(lod != 3);
                }
                visible += block.shown;
            }
        }
        visible
    }

    pub fn changes(&self) -> &[u32] {
        &self.changes
    }
}
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn blocks_preserve_ids_across_turns_teleports_and_bias_changes() {
        let mut cache = Visibility::default();
        let mut seed = 193u32;
        let mut random = || {
            seed = seed.wrapping_mul(1664525).wrapping_add(1013904223);
            (seed >> 8) as f32 / 16777216.
        };
        let mut input = Vec::new();
        let mut expected = Vec::new();
        for index in 0..4096 {
            let centre = [random() * 400. - 600., random() * 175., random() * 400.];
            let radius = 0.1 + random().powi(3) * 35.;
            let range = (radius * 190.).max(95.);
            input.extend(centre);
            input.extend([radius, range]);
            expected.push(Instance {
                centre,
                radius,
                range,
                index,
                lod: 0,
            });
        }
        cache.add(1, &input).unwrap();
        let mut actual = vec![0; expected.len()];
        for frame in 0..360 {
            let mut view = [0.; 28];
            let phase = frame as f32 * 0.057;
            let dist = if frame % 63 == 0 {
                5800.
            } else {
                (phase.sin() + 1.) * 800.
            };
            let x = -420. + phase.cos() * dist;
            let z = 190. + phase.sin() * dist;
            let bias = if frame % 20 < 10 { 1. } else { 0.75 };
            view[24..].copy_from_slice(&[x, 50., z, bias]);
            for (i, plane) in view[..24].as_chunks_mut::<4>().0.iter_mut().enumerate() {
                let (a, b) = (phase + i as f32 * 0.47).sin_cos();
                *plane = [a, 0., b, -a * x - b * z];
            }
            let planes = view[..24].as_chunks::<4>().0;
            for s in &mut expected {
                s.lod = s.detail(&view, planes);
            }
            assert_eq!(
                cache.update(&view),
                expected.iter().filter(|s| s.lod < 3).count()
            );
            for &v in cache.changes() {
                let id = (v & 65535) as usize;
                assert_ne!(actual[id], (v >> 30) as u8);
                actual[id] = (v >> 30) as u8;
            }
            assert!(expected.iter().zip(&actual).all(|(a, &b)| a.lod == b));
        }
    }

    #[test]
    fn lod_switches_without_visibility_churn() {
        let mut c = Visibility::default();
        c.add(1, &[0., 0., 0., 2., 600.]).unwrap();
        let mut view = [0.; 28];
        view[27] = 1.;
        for (distance, change) in [
            (30., None),
            (57., Some(1)),
            (49., None),
            (155., Some(2)),
            (142., None),
            (119., Some(1)),
            (10., Some(0)),
            (700., Some(3)),
        ] {
            view[24] = distance;
            c.update(&view);
            assert_eq!(c.changes().first().map(|v| v >> 30), change);
        }
    }

    #[test]
    fn visibility_deltas_survive_camera_motion_and_recycling() {
        let mut c = Visibility::default();
        assert!(c.add(3, &[0.; 4]).is_err());
        c.add(
            3,
            &[
                0., 0., 0., 1., 3., 110., 0., 0., 1., 100., -90., 0., 0., 1., 200.,
            ],
        )
        .unwrap();
        assert!(c.add(3, &[0.; 5]).is_err());
        let mut view = [0.; 28];
        view[0] = 1.;
        view[27] = 1.;
        assert_eq!(c.update(&view), 1);
        assert_eq!(c.changes(), [0xc0030001, 0xc0030002]);
        assert_eq!(c.update(&view), 1);
        assert!(c.changes().is_empty());
        view[24] = 12.;
        assert_eq!(c.update(&view), 2);
        assert_eq!(c.changes(), [0x40030001]);
        view[24] = 7.;
        assert_eq!(c.update(&view), 2); // hysteresis
        c.remove(3);
        assert!(c.is_empty());
        c.add(3, &[0.; 5]).unwrap();
        assert_eq!(c.len(), 1);
        assert_eq!(c.update(&view), 1);
        assert!(c.changes().is_empty());
    }
}
