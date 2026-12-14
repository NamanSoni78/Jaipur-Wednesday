use crate::{catalog::Catalog, files::write_pack};
use jw_chunk::bake::{build, Placement};
use jw_fmt::{invalid, Kind};
use jw_height::{Heightfield, HIGH, ROAD_LOW, ROOT_LOW};
use serde::{Deserialize, Serialize};
use std::{collections::BTreeMap, fs, io::Result, path::Path};

const WORLD: &str = "public/world/part2";
#[derive(Deserialize)]
struct Zones {
    zones: Vec<Zone>,
}
#[derive(Deserialize)]
struct Zone {
    id: String,
    #[serde(default)]
    chunks: Vec<String>,
    #[serde(default)]
    overlay: bool,
    #[serde(default, rename = "overlayChunks")]
    overlay_chunks: Vec<String>,
}
#[derive(Deserialize)]
struct Chunk {
    chunk: String,
    placements: Vec<Placement>,
}

fn sources() -> Result<BTreeMap<String, Vec<String>>> {
    let zones: Zones = serde_json::from_slice(&fs::read(format!("{WORLD}/zones.json"))?)?;
    let mut map = BTreeMap::<String, Vec<String>>::new();
    for is_overlay in [false, true] {
        for zone in &zones.zones {
            if is_overlay && !zone.overlay {
                continue;
            }
            let keys = if is_overlay {
                &zone.overlay_chunks
            } else {
                &zone.chunks
            };
            for key in keys {
                if !crate::valid_id(&zone.id) || !crate::valid_id(key) {
                    return Err(invalid("invalid zone or chunk"));
                }
                let row = map.entry(key.clone()).or_default();
                if is_overlay || row.is_empty() {
                    row.push(zone.id.clone());
                }
            }
        }
    }
    Ok(map)
}

fn read(zone: &str, key: &str) -> Result<Vec<Placement>> {
    let path = format!("{WORLD}/{zone}/chunks/{key}.json");
    let data = fs::read(&path)?;
    let value: Chunk =
        serde_json::from_slice(&data).map_err(|e| invalid(format!("{path}: {e}")))?;
    if value.chunk != key {
        return Err(invalid(format!("chunk id mismatch {path}")));
    }
    Ok(value.placements)
}
fn terrain() -> Result<Heightfield> {
    let manifest: serde_json::Value =
        serde_json::from_slice(&fs::read("public/world/manifest.json")?)?;
    let n = manifest["heightmap"]["res"].as_u64().unwrap_or(0) as usize;
    let side = manifest["sizeM"].as_f64().unwrap_or(0.);
    Heightfield::new(&fs::read("public/world/heightmap.bin")?, n, side)
}

pub fn write(catalog: &Catalog, dir: &Path, generation: u32) -> Result<(Vec<String>, usize)> {
    let h = terrain()?;
    write_pack(dir, "height", Kind::Height, generation, 0, &h.encode())?;
    let mut keys = Vec::new();
    let mut total = 0;
    for (key, zones) in sources()? {
        let mut placements = Vec::new();
        for zone in zones {
            placements.extend(read(&zone, &key)?);
        }
        let payload = build(&placements, &catalog.table)?;
        write_pack(
            dir,
            &key,
            Kind::Chunk,
            generation,
            keys.len() as u32,
            &payload,
        )?;
        total += placements.len();
        keys.push(key);
    }
    Ok((keys, total))
}

#[derive(Default, Serialize)]
#[serde(rename_all = "camelCase")]
struct Row {
    zone: String,
    roads: usize,
    center_buried: usize,
    any_buried: usize,
    all_buried: usize,
    center_float: usize,
    any_float: usize,
    pivot_over_10cm: usize,
    roots: usize,
    root_buried: usize,
    root_float: usize,
    deepest: Option<Example>,
    highest: Option<Example>,
}

#[derive(Serialize)]
struct Example {
    chunk: String,
    index: usize,
    id: String,
    xyz: [f64; 3],
    clearance: f64,
}

impl Row {
    fn sample(
        &mut self,
        h: &Heightfield,
        catalog: &Catalog,
        key: &str,
        p: &Placement,
        index: usize,
    ) -> Result<()> {
        let entry = &catalog.entries[catalog
            .table
            .get(&p.id)
            .ok_or_else(|| invalid(format!("unknown {}", p.id)))?
            .index as usize];
        if let Some(slab) = entry.slab {
            let scale = p.scale();
            let size = [0, 1, 2].map(|i| slab[i] * scale[i]);
            let g = h.grade(p.pos, p.rotation, size);
            self.roads += 1;
            self.center_buried += usize::from(g.center < ROAD_LOW);
            self.any_buried += usize::from(g.low < ROAD_LOW);
            self.all_buried += usize::from(g.high < ROAD_LOW);
            self.center_float += usize::from(g.center > HIGH);
            self.any_float += usize::from(g.high > HIGH);
            self.pivot_over_10cm += usize::from(g.base_delta.abs() > 0.1);
            let example = || Example {
                chunk: key.to_owned(),
                index,
                id: p.id.clone(),
                xyz: p.pos,
                clearance: g.center,
            };
            if g.center < ROAD_LOW && self.deepest.as_ref().is_none_or(|s| s.clearance > g.center) {
                self.deepest = Some(example());
            }
            if g.center > HIGH && self.highest.as_ref().is_none_or(|s| s.clearance < g.center) {
                self.highest = Some(example());
            }
        } else if matches!(
            entry.info["category"].as_str(),
            Some("vegetation" | "vehicles")
        ) || p.id.starts_with("lights.post.")
            || p.id.starts_with(&format!("handmade_{}.bldg.", self.zone))
        {
            let g = h.grade(p.pos, p.rotation, [0.; 3]);
            self.roots += 1;
            self.root_buried += usize::from(g.center < ROOT_LOW);
            self.root_float += usize::from(g.center > HIGH);
        }
        Ok(())
    }
}

pub fn grade(catalog: &Catalog, top: usize, json: bool) -> Result<()> {
    let h = terrain()?;
    let mut rows = BTreeMap::new();
    for (key, zones) in sources()? {
        for zone in zones {
            let row = rows.entry(zone.clone()).or_insert_with(|| Row {
                zone: zone.clone(),
                ..Row::default()
            });
            for (index, p) in read(&zone, &key)?.iter().enumerate() {
                row.sample(&h, catalog, &key, p, index)?;
            }
        }
    }
    let mut results = rows.into_values().collect::<Vec<_>>();
    if json {
        println!("{}", serde_json::to_string_pretty(&results)?);
        return Ok(());
    }
    println!("Road slab vs rendered grade, 5x5 footprint. B < -1 cm, F > +18 cm. Root flags < -12 cm or > +18 cm.");
    for floating in [false, true] {
        results.sort_by_key(|r| {
            std::cmp::Reverse(if floating {
                r.center_float
            } else {
                r.center_buried
            })
        });
        println!(
            "Top {top} by centre {}:",
            if floating { "float" } else { "burial" }
        );
        println!("zone    roads   Bmid    Bany   Ball   Fmid   Fany   roots   rootB  rootF   largest centre offset (zero-based placement)");
        for r in results.iter().take(top) {
            let case = if floating { &r.highest } else { &r.deepest };
            let point = case.as_ref().map_or(String::new(), |e| {
                format!(
                    "{}[{}] {:+.3}m at {:.1},{:.1}",
                    e.chunk, e.index, e.clearance, e.xyz[0], e.xyz[2]
                )
            });
            println!(
                "{:<7} {:5} {:6} {:7} {:6} {:6} {:6} {:7} {:7} {:6}   {}",
                r.zone,
                r.roads,
                r.center_buried,
                r.any_buried,
                r.all_buried,
                r.center_float,
                r.any_float,
                r.roots,
                r.root_buried,
                r.root_float,
                point
            );
        }
    }
    let sum = |f: fn(&Row) -> usize| results.iter().map(f).sum::<usize>();
    println!("Total roads {}, centre buried {}, any buried {}, all buried {}, centre float {}, any float {}, checked roots {}, root buried {}, root float {}",
        sum(|r|r.roads),sum(|r|r.center_buried),sum(|r|r.any_buried),sum(|r|r.all_buried),sum(|r|r.center_float),sum(|r|r.any_float),sum(|r|r.roots),sum(|r|r.root_buried),sum(|r|r.root_float));
    Ok(())
}
