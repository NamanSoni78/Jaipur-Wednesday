//! Persistent sphere culling. Return changes only, so stationary cameras don't
//! rebuild BatchedMesh indirect indices or upload its ID texture every frame.
use jw_fmt::invalid;
use std::{collections::BTreeMap, io::Result};

struct Instance {
    centre: [f32; 3],
    radius: f32,
    range: f32,
    lod: u8,
}

#[derive(Default)]
pub struct Visibility {
    batches: BTreeMap<u32, Vec<Instance>>,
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
        let entries = rows
            .iter()
            .map(|&[x, y, z, radius, range]| Instance {
                centre: [x, y, z],
                radius,
                range,
                lod: 0,
            })
            .collect();
        self.count += rows.len();
        self.batches.insert(id, entries);
        Ok(())
    }
    pub fn remove(&mut self, id: u32) {
        if let Some(batch) = self.batches.remove(&id) {
            self.count -= batch.len();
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
        for (&id, items) in &mut self.batches {
            for (i, sphere) in items.iter_mut().enumerate() {
                let [x, y, z] = sphere.centre;
                let dx = x - view[24];
                let dy = y - view[25];
                let dz = z - view[26];
                let dist2 = dx * dx + dy * dy + dz * dz;
                let r = sphere.radius;
                let limit = sphere.range * view[27] * if sphere.lod < 3 { 1.08 } else { 1.0 } + r;
                let near = 42.0 + r;
                let show = dist2 < near * near
                    || (dist2 < limit * limit
                        && planes
                            .iter()
                            .all(|[a, b, c, d]| a * x + b * y + c * z + d >= -r - 10.0));
                // Hysteresis prevents a small change of view from flipping
                // an entire row of facades between detail levels.
                let lod = if !show {
                    3
                } else {
                    let size = (r - 1.).max(0.);
                    let a =
                        (size * 11.).max(47.) * view[27] * if sphere.lod == 0 { 1.1 } else { 1. };
                    let b =
                        (size * 32.).max(138.) * view[27] * if sphere.lod < 2 { 1.1 } else { 1. };
                    if dist2 < a * a {
                        0
                    } else if dist2 < b * b {
                        1
                    } else {
                        2
                    }
                };
                if lod != sphere.lod {
                    sphere.lod = lod;
                    self.changes
                        .push((u32::from(lod) << 30) | (id << 16) | i as u32);
                }
                visible += usize::from(show);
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
