//! Optional export for production. Run from the repository root via npm run bake.
#![forbid(unsafe_code)]
mod bc7;
mod catalog;
mod files;
mod texture;
mod world;

use jw_fmt::{invalid, VERSION};
use serde_json::json;
use std::{
    env, fs,
    io::Result,
    path::{Path, PathBuf},
    process::Command,
    time::{Duration, Instant, SystemTime},
};

fn valid_id(s: &str) -> bool {
    !s.is_empty()
        && !s.starts_with('.')
        && s.bytes()
            .all(|b| b.is_ascii_alphanumeric() || b"_.-".contains(&b))
}

fn generate(catalog_only: bool, paths: &[PathBuf], staging: &Path) -> Result<()> {
    let t0 = Instant::now();
    let generation = files::generation(paths)?;
    let catalog = catalog::read()?;
    let recipes = catalog.entries.len();
    catalog.write(staging, generation)?;
    println!(
        "JWPK v{VERSION} generation {generation:08x} · {recipes} recipes · {} LOD meshes in {:.3}s",
        recipes * 3,
        t0.elapsed().as_secs_f64()
    );
    let schedule = texture::write(staging, generation, paths)?;
    println!("Catalog with atlas {:.3}s", t0.elapsed().as_secs_f64());
    let (chunks, total) = if catalog_only {
        (Vec::new(), 0)
    } else {
        let start = Instant::now();
        let (chunks, n) = world::write(&catalog, staging, generation)?;
        println!(
            "World {} chunks · {n} placements and height in {:.3}s",
            chunks.len(),
            start.elapsed().as_secs_f64()
        );
        (chunks, n)
    };
    let terrain = if catalog_only {
        None
    } else {
        Some(texture::terrain(staging, generation)?)
    };
    let pages = files::originals(staging, generation, paths)?;
    let manifest = json!({
        "version":VERSION,"sourceIds":1,"generation":generation,"pageSize":catalog::PAGE,"recipes":recipes,
        "chunks":chunks,"placements":total,"textures":schedule,"terrain":terrain,"sourcePages":pages,
        "sourceCount":paths.len(),"catalogOnly":catalog_only
    });
    fs::write(
        staging.join("manifest.json"),
        serde_json::to_vec(&manifest)?,
    )?;
    if paths != files::inventory(catalog_only)? || generation != files::generation(paths)? {
        return Err(invalid(
            "inputs changed during export, retry with a stable checkout",
        ));
    }
    println!(
        "Source archive {} files · {pages} pages · total {:.3}s",
        paths.len(),
        t0.elapsed().as_secs_f64()
    );
    Ok(())
}
fn export(catalog_only: bool, paths: &[PathBuf]) -> Result<()> {
    let staging = PathBuf::from(format!("rust/.bake-{}", std::process::id()));
    fs::create_dir(&staging)?;
    fs::write(staging.join(".jw-generated"), "JWPK\n")?;
    let result = generate(catalog_only, paths, &staging)
        .and_then(|()| files::publish(&staging, files::destination(catalog_only)));
    if result.is_err() && staging.join(".jw-generated").is_file() {
        fs::remove_dir_all(&staging)?;
    }
    result
}

fn check(catalog_only: bool, paths: &[PathBuf]) -> Result<()> {
    let dest = files::destination(catalog_only);
    if !dest.join("manifest.json").exists() {
        export(catalog_only, paths)?;
    }
    let manifest: serde_json::Value =
        serde_json::from_slice(&fs::read(dest.join("manifest.json"))?)?;
    if manifest["generation"] != files::generation(paths)? || manifest["version"] != VERSION {
        return Err(invalid("pack is stale, run npm run bake first"));
    }
    let status = Command::new("node")
        .arg("tools/qa/v021/parity.mjs")
        .arg(dest)
        .status()?;
    if status.success() {
        Ok(())
    } else {
        Err(invalid("parity failed"))
    }
}

fn main() -> Result<()> {
    let mut catalog_only = false;
    let mut verify = false;
    let mut watch = false;
    let mut grade = false;
    let mut json = false;
    let mut top = 5;
    let mut args = env::args().skip(1);
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "--catalog-only" => catalog_only = true,
            "--check" => verify = true,
            "--watch" => watch = true,
            "--grade" => grade = true,
            "--json" => json = true,
            "--top" => {
                top = args
                    .next()
                    .and_then(|s| s.parse().ok())
                    .filter(|n| *n > 0)
                    .ok_or_else(|| invalid("--top needs a positive integer"))?
            }
            "--help" => {
                println!(
                    "jw-bake [--catalog-only] [--check | --watch] or --grade [--top N | --json]"
                );
                return Ok(());
            }
            _ => return Err(invalid(format!("unknown option {arg}"))),
        }
    }
    if grade {
        return world::grade(&catalog::read()?, top, json);
    }
    if verify && watch {
        return Err(invalid("choose --check or --watch"));
    }
    let mut last = Some((0, SystemTime::UNIX_EPOCH));
    loop {
        let paths = files::inventory(catalog_only)?;
        if verify {
            return check(catalog_only, &paths);
        }
        let current = Some((paths.len(), files::last_edit(&paths)?));
        if last != current {
            let result = export(catalog_only, &paths);
            if !watch {
                return result;
            }
            if let Err(e) = result {
                eprintln!("Bake failed, keeping previous generation: {e}");
            }
            last = current;
        }
        std::thread::sleep(Duration::from_secs(2));
    }
}
