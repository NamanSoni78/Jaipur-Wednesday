#!/usr/bin/env python3
"""
capture_interior_arch.py — headless QA screenshots for /objectlab (W10 interior_arch).

Usage:
    python3 research/qa/part1-interior_arch/capture_interior_arch.py [baseURL]

WebGL runs on SwiftShader (software) via --use-angle=swiftshader.
Automatically optimizes any PNG exceeding 180 KB so every committed file stays < 200 KB.
"""

import json
import os
import sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
OUT = Path(__file__).resolve().parent

SHOTS = [
    # Group 1: Walls, Partitions & Arches
    ("01-arch-mughal-day", "?object=interior_arch.arch.mughal_cusped_3m.a&light=day&lod=0&bbox=1&refcube=1"),
    ("02-arch-mughal-golden", "?object=interior_arch.arch.mughal_cusped_3m.a&light=golden&lod=0&bbox=1"),
    ("03-arch-mughal-lod2", "?object=interior_arch.arch.mughal_cusped_3m.a&light=day&lod=2"),
    ("04-jaali-partition-golden", "?object=interior_arch.partition.jaali_mughal_2m.a&light=golden&lod=0&bbox=1"),
    ("05-glass-partition-day", "?object=interior_arch.partition.glass_full_2m.a&light=day&lod=0&bbox=1"),

    # Group 2: Floors (Chequered marble + Terrazzo mosaic + Batch-16 proof)
    ("06-floor-chequered-day", "?object=interior_arch.floor.marble_chequered_bw_3m.a&light=day&lod=0&bbox=1"),
    ("07-floor-chequered-batch16", "?object=interior_arch.floor.marble_chequered_bw_3m.a&light=day&lod=1&batch=16"),
    ("08-floor-mosaic-golden", "?object=interior_arch.floor.mosaic_bw_brass_3m.a&light=golden&lod=0&bbox=1"),

    # Group 3: Ceilings (POP cove lighting NIGHT + HERO Haveli coffered teak ceiling GOLDEN)
    ("09-ceiling-cove-night", "?object=interior_arch.ceiling.pop_tray_cove_3m.a&light=night&lod=0"),
    ("10-ceiling-haveli-golden", "?object=interior_arch.ceiling.haveli_coffered_3m.a&light=golden&lod=0&bbox=1"),

    # Group 4: Trims & Niches (Aala Mandir arched niche NIGHT)
    ("11-niche-aala-night", "?object=interior_arch.niche.aala_mandir_arched.a&light=night&lod=0"),

    # Group 5: Structural Interior (Carved sandstone haveli column GOLDEN + LOD2)
    ("12-column-sandstone-golden", "?object=interior_arch.column.sandstone_haveli_3m.a&light=golden&lod=0&bbox=1"),
    ("13-column-sandstone-lod2", "?object=interior_arch.column.sandstone_haveli_3m.a&light=day&lod=2"),

    # Group 6: Built-ins (HERO Kitchen platform DAY + HERO Grand Mandir NIGHT + TV panel NIGHT)
    ("14-kitchen-complete-day", "?object=interior_arch.builtin.kitchen_platform_complete_2_4m.a&light=day&lod=0&bbox=1"),
    ("15-mandir-grand-night", "?object=interior_arch.builtin.mandir_wall_unit_grand.a&light=night&lod=0"),
    ("16-tv-panel-night", "?object=interior_arch.builtin.tv_panel_wall_2_4m.a&light=night&lod=0"),

    # Group 7: Stairwell Structural Parts (8-step Kota flight DAY + LOD2)
    ("17-stair-kota-day", "?object=interior_arch.stair.flight_8step_kota.a&light=day&lod=0&bbox=1"),
    ("18-stair-kota-lod2", "?object=interior_arch.stair.flight_8step_kota.a&light=day&lod=2"),
]


def optimize_png(path: Path, max_bytes: int = 185_000) -> int:
    size = path.stat().st_size
    if size <= max_bytes:
        return size
    img = Image.open(path).convert("RGB")
    # First try palette quantization at full resolution
    q = img.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    q.save(path, format="PNG", optimize=True)
    size = path.stat().st_size
    if size <= max_bytes:
        return size
    # Otherwise gently downscale to 800x500 + quantize
    img_small = img.resize((800, 500), Image.Resampling.LANCZOS)
    q = img_small.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    q.save(path, format="PNG", optimize=True)
    return path.stat().st_size


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    errors = []
    summary = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--disable-gpu-sandbox",
                "--no-sandbox",
            ]
        )
        page = browser.new_page(viewport={"width": 960, "height": 600})
        page.on("console", lambda msg: errors.append(msg.text[:200]) if msg.type == "error" else None)
        page.on("pageerror", lambda err: errors.append(str(err)[:200]))

        for name, query in SHOTS:
            url = f"{BASE}/objectlab{query}"
            print(f"== {name}: {url}", flush=True)
            page.goto(url, wait_until="domcontentloaded")
            try:
                page.wait_for_function(
                    "() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)",
                    timeout=30000,
                )
            except Exception:
                print("  WARN: ready flag never set — capturing anyway", flush=True)
            page.wait_for_timeout(1800)
            stats = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
            out_file = OUT / f"{name}.png"
            page.screenshot(path=str(out_file))
            final_bytes = optimize_png(out_file)
            if stats:
                print(
                    f"  -> {out_file.name} ({final_bytes // 1024} KB) "
                    f"fps={stats.get('fps')} tris={stats.get('tris')} "
                    f"calls={stats.get('drawCalls')} geom={stats.get('geometries')} "
                    f"tex={stats.get('textures')} inst={stats.get('instances')}",
                    flush=True,
                )
            else:
                print(f"  -> {out_file.name} ({final_bytes // 1024} KB) stats=n/a", flush=True)
            summary.append({"name": name, "url": url, "bytes": final_bytes, "stats": stats})

        browser.close()

    (OUT / "capture-stats.json").write_text(
        json.dumps({"shots": summary, "errors": errors}, indent=2) + "\n"
    )
    print(f"done — {len(summary)} shots captured, {len(errors)} console/page errors", flush=True)


if __name__ == "__main__":
    main()
