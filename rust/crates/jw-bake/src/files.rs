//! Versioned, reproducible exports. Authoring directories are always read-only.
use crc32fast::Hasher;
use flate2::{write::GzEncoder, Compression};
use jw_fmt::{invalid, pack, words, Kind};
use std::{
    fs,
    io::{Result, Write},
    path::{Path, PathBuf},
    time::SystemTime,
};

pub const SOURCE_LIMIT: usize = 16 * 1024 * 1024;

fn visit(root: &Path, items: &mut Vec<PathBuf>) -> Result<()> {
    for entry in fs::read_dir(root)? {
        let entry = entry?;
        let path = entry.path();
        let kind = entry.file_type()?;
        if kind.is_dir() {
            visit(&path, items)?;
        } else if kind.is_file()
            && matches!(
                path.extension().and_then(|s| s.to_str()),
                Some("json" | "png" | "bin" | "gz")
            )
        {
            items.push(path);
        }
    }
    Ok(())
}

pub fn inventory(catalog_only: bool) -> Result<Vec<PathBuf>> {
    let mut paths = Vec::new();
    visit(Path::new("public/assets/objects"), &mut paths)?;
    if !catalog_only {
        visit(Path::new("public/world"), &mut paths)?;
    }
    paths.sort();
    Ok(paths)
}

pub fn last_edit(paths: &[PathBuf]) -> Result<SystemTime> {
    let mut latest = SystemTime::UNIX_EPOCH;
    for path in paths {
        latest = latest.max(path.metadata()?.modified()?);
    }
    Ok(latest)
}

pub fn generation(paths: &[PathBuf]) -> Result<u32> {
    let mut hash = Hasher::new();
    hash.update(&jw_fmt::VERSION.to_le_bytes());
    hash.update(b"JWS1");
    for path in paths {
        hash.update(path.to_string_lossy().replace('\\', "/").as_bytes());
        hash.update(&crc32fast::hash(&fs::read(path)?).to_le_bytes());
    }
    Ok(hash.finalize())
}

pub fn write_pack(
    dir: &Path,
    name: &str,
    kind: Kind,
    generation: u32,
    item: u32,
    payload: &[u8],
) -> Result<()> {
    let bytes = pack(kind, generation, item, payload)?;
    let file = fs::File::create(dir.join(format!("{name}.jw.gz")))?;
    let mut encoder = GzEncoder::new(file, Compression::fast());
    encoder.write_all(&bytes)?;
    encoder.finish()?;
    Ok(())
}

/// The sidecar retains exact bytes, including unknown recipe fields and
/// placement provenance. These pages are never sent to the game client.
pub fn originals(dir: &Path, generation: u32, paths: &[PathBuf]) -> Result<u32> {
    let mut records = Vec::new();
    let mut page = 0;
    let flush = |records: &mut Vec<u8>, page: u32| -> Result<()> {
        write_pack(
            dir,
            &format!("source-{page}"),
            Kind::Sources,
            generation,
            page,
            records,
        )?;
        records.clear();
        Ok(())
    };
    for path in paths {
        let name = path.to_string_lossy().replace('\\', "/");
        let data = fs::read(path)?;
        if !records.is_empty() && records.len() + name.len() + data.len() + 8 > SOURCE_LIMIT {
            flush(&mut records, page)?;
            page += 1;
        }
        words(&mut records, &[name.len() as u32, data.len() as u32]);
        records.extend(name.as_bytes());
        records.extend(data);
    }
    if !records.is_empty() {
        flush(&mut records, page)?;
        page += 1;
    }
    Ok(page)
}

pub fn destination(catalog_only: bool) -> &'static Path {
    Path::new(if catalog_only {
        "rust/catalog-only"
    } else {
        "rust/baked"
    })
}

/// Publish only a complete generation. Never replace an arbitrary directory.
pub fn publish(staging: &Path, dest: &Path) -> Result<()> {
    let old = PathBuf::from(format!("rust/.bake-prev-{}", std::process::id()));
    let replace = dest.exists();
    if replace {
        if !dest.join(".jw-generated").is_file() {
            return Err(invalid("refusing to replace non-generated output"));
        }
        fs::rename(dest, &old)?;
    }
    if let Err(e) = fs::rename(staging, dest) {
        if replace {
            fs::rename(&old, dest)?;
        }
        return Err(e);
    }
    if replace {
        fs::remove_dir_all(old)?;
    }
    Ok(())
}
