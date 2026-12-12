use crate::files::write_pack;
use jw_chunk::{
    bake::{linear, Meta},
    mesh::pack_page,
};
use jw_fmt::{invalid, words, Kind};
use jw_geo::{encode, evaluate, Recipe};
use serde_json::{json, Value};
use std::{
    collections::{BTreeSet, HashMap},
    fs,
    io::{Result, Write},
    path::Path,
    process::{Command, Stdio},
};

pub const PAGE: usize = 128;
pub const ROOT: &str = "public/assets/objects";

pub struct Entry {
    pub recipe: Recipe,
    pub info: Value,
    pub slab: Option<[f64; 3]>,
    styles: Vec<u32>,
}

pub struct Catalog {
    pub entries: Vec<Entry>,
    pub table: HashMap<String, Meta>,
}

fn tint(s: Option<&str>) -> Result<Option<[f32; 3]>> {
    s.filter(|v| !v.is_empty()).map(linear).transpose()
}

fn meta(index: u32, v: &Value) -> Result<Meta> {
    let layer = match v["category"].as_str() {
        Some("roads") => 1,
        Some("vegetation") => 2,
        Some("lights") => 3,
        _ => 0,
    };
    let mut colors = Vec::new();
    if let Some(vars) = v["variants"].as_array() {
        for variant in vars {
            let name = variant["name"]
                .as_str()
                .ok_or_else(|| invalid("variant needs a name"))?;
            let color = variant["partColors"]
                .as_array()
                .and_then(|arr| arr.iter().filter_map(Value::as_str).find(|c| !c.is_empty()));
            colors.push((name.to_owned(), tint(color)?));
        }
    }
    let base = tint(v["materials"][0]["color"].as_str())?.unwrap_or([1.; 3]);
    Ok(Meta {
        index,
        layer,
        base,
        colors,
    })
}

pub fn read() -> Result<Catalog> {
    let index: Value = serde_json::from_slice(&fs::read(format!("{ROOT}/index.json"))?)?;
    let items = index["objects"]
        .as_object()
        .ok_or_else(|| invalid("missing catalog"))?;
    let mut entries = Vec::with_capacity(items.len());
    let mut table = HashMap::new();
    let mut style = 1u32;
    // JS .sort() and byte order agree for the contract's ASCII recipe ids.
    let mut ids = items.keys().collect::<Vec<_>>();
    ids.sort_unstable();
    for id in ids {
        let category = items[id]["category"]
            .as_str()
            .ok_or_else(|| invalid("missing category"))?;
        if !crate::valid_id(id) || !crate::valid_id(category) {
            return Err(invalid("bad recipe id"));
        }
        let bytes = fs::read(format!("{ROOT}/catalog/{category}/{id}.json"))?;
        let recipe: Recipe =
            serde_json::from_slice(&bytes).map_err(|e| invalid(format!("{id}: {e}")))?;
        let v: Value = serde_json::from_slice(&bytes)?;
        if v["id"] != *id || v["category"] != category {
            return Err(invalid(format!("index inconsistency {id}")));
        }
        let materials = v["materials"]
            .as_array()
            .ok_or_else(|| invalid("missing materials"))?;
        let first = style;
        let mut styles = Vec::new();
        for m in materials {
            let bucket = if m["alphaTest"].as_f64().unwrap_or(0.) > 0. {
                1
            } else if m["transparent"] == true && m["opacity"].as_f64().unwrap_or(1.) < 0.99 {
                2
            } else {
                0
            };
            if style > u16::MAX as u32 {
                return Err(invalid("material table exceeds v1 capacity"));
            }
            styles.push(style | bucket << 24);
            style += 1;
        }
        let slab = if id.starts_with("roads.seg.") {
            recipe
                .parts
                .first()
                .filter(|p| p.op == "box" && p.size.len() >= 3)
                .map(|p| [p.size[0], p.pos[1] + p.size[1] * 0.5, p.size[2]])
        } else {
            None
        };
        let entry = meta(entries.len() as u32, &v).map_err(|e| invalid(format!("{id}: {e}")))?;
        let info = json!({"id":id,"category":category,"tags":v["tags"],"anchors":v["anchors"],"bbox":v["bbox"],
            "materials":materials,"styleBase":first,"hasVariants":!entry.colors.is_empty(),"slab":slab});
        entries.push(Entry {
            recipe,
            info,
            slab,
            styles,
        });
        table.insert(id.clone(), entry);
    }
    Ok(Catalog { entries, table })
}

// V8 and system libm disagree by a last bit on some rotations. Resolve each
// distinct angle once, in one Node call. Never pass vertices or recipes to JS.
fn angles(entries: &[Entry]) -> Result<HashMap<u64, (f64, f64)>> {
    let mut unique = BTreeSet::new();
    for e in entries {
        let r = &e.recipe;
        for part in r.parts.iter().chain(&r.lod1).chain(&r.lod2) {
            part.angles(|x| {
                unique.insert(x.to_bits());
            });
        }
    }
    let mut child = Command::new("node")
        .args([
            "-e",
            r#"
        const fs=require("node:fs"), input=fs.readFileSync(0), out=Buffer.alloc(input.length*2);
        for(let i=0;i<input.length;i+=8){
          const a=input.readDoubleLE(i);
          out.writeDoubleLE(Math.sin(a),i*2);
          out.writeDoubleLE(Math.cos(a),i*2+8);
        }
        process.stdout.write(out);
    "#,
        ])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()?;
    let mut bytes = Vec::with_capacity(unique.len() * 8);
    for angle in &unique {
        bytes.extend(angle.to_le_bytes());
    }
    child.stdin.take().unwrap().write_all(&bytes)?;
    let output = child.wait_with_output()?;
    if !output.status.success() || output.stdout.len() != unique.len() * 16 {
        return Err(invalid("V8 angle table failed"));
    }
    let mut result = HashMap::with_capacity(unique.len());
    for (angle, b) in unique.into_iter().zip(output.stdout.as_chunks::<16>().0) {
        result.insert(
            angle,
            (
                f64::from_le_bytes(b[..8].try_into().unwrap()),
                f64::from_le_bytes(b[8..].try_into().unwrap()),
            ),
        );
    }
    Ok(result)
}

impl Catalog {
    pub fn write(&self, dir: &Path, generation: u32) -> Result<()> {
        let lookup = angles(&self.entries)?;
        let trig = |x: f64| {
            lookup
                .get(&x.to_bits())
                .copied()
                .unwrap_or_else(|| x.sin_cos())
        };
        let mut info = Vec::new();
        for entry in &self.entries {
            info.push(&entry.info);
        }
        write_pack(
            dir,
            "catalog",
            Kind::Catalog,
            generation,
            0,
            &serde_json::to_vec(&info)?,
        )?;
        for lod in 0..3 {
            for (index, page) in self.entries.chunks(PAGE).enumerate() {
                let mut records = Vec::with_capacity(page.len());
                for e in page {
                    let mut record = Vec::new();
                    words(&mut record, &[e.styles.len() as u32]);
                    words(&mut record, &e.styles);
                    let mesh = evaluate(&e.recipe, lod, &trig)?;
                    if mesh.keys().any(|&slot| slot as usize >= e.styles.len()) {
                        return Err(invalid(format!("unknown material {}", e.info["id"])));
                    }
                    record.extend(encode(&mesh));
                    records.push(record);
                }
                let item = (lod as u32) << 16 | index as u32;
                let data = pack_page((index * PAGE) as u32, &records);
                write_pack(
                    dir,
                    &format!("m{lod}_{index}"),
                    Kind::Mesh,
                    generation,
                    item,
                    &data,
                )?;
            }
        }
        Ok(())
    }
}
