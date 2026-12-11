#!/usr/bin/env python3
"""Capture 16 /objectlab QA screenshots for kitchen_bath (DAY/GOLDEN/NIGHT x LOD0/LOD2 + batch-16)."""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
OUT = Path(__file__).resolve().parent

SHOTS = [
    ("01-gas-stove-cyl-day", "?object=kitchen_bath.gas.set_stove_cyl_corner.a&light=day&lod=0&bbox=1"),
    ("02-gas-stove-cyl-golden", "?object=kitchen_bath.gas.set_stove_cyl_corner.a&light=golden&lod=0"),
    ("03-gas-stove-cyl-lod2", "?object=kitchen_bath.gas.set_stove_cyl_corner.a&light=day&lod=2"),
    ("04-gas-chulha-night", "?object=kitchen_bath.gas.chulha_mud_single.a&light=night&lod=0"),
    ("05-gas-induction-night", "?object=kitchen_bath.gas.induction.a&light=night&lod=0"),
    ("06-cookware-cooker-day", "?object=kitchen_bath.cookware.cooker_5l.a&light=day&lod=0&bbox=1"),
    ("07-cookware-thali-golden", "?object=kitchen_bath.cookware.thali_served_set.a&light=golden&lod=0"),
    ("08-cookware-kettle-day", "?object=kitchen_bath.cookware.kettle_chai_tapri.a&light=day&lod=0"),
    ("09-storage-masala-dabba-day", "?object=kitchen_bath.storage.masala_dabba_open.a&light=day&lod=0"),
    ("10-storage-matka-golden", "?object=kitchen_bath.storage.matka_set_stand_ladle.a&light=golden&lod=0&bbox=1"),
    ("11-storage-matka-lod2", "?object=kitchen_bath.storage.matka_set_stand_ladle.a&light=day&lod=2"),
    ("12-furn-sink-counter-day", "?object=kitchen_bath.furn.sink_steel_single.a&light=day&lod=0&bbox=1"),
    ("13-furn-ro-night", "?object=kitchen_bath.furn.ro_unit_wall_std.a&light=night&lod=0"),
    ("14-bath-triad-day", "?object=kitchen_bath.bath.triad_squat_fresh.a&light=day&lod=0&bbox=1"),
    ("15-util-mug-chain-drum-golden", "?object=kitchen_bath.util.mug_chain_drum.a&light=golden&lod=0"),
    ("16-batch16-buckets", "?object=kitchen_bath.bath.bucket_20l.a&light=day&lod=1&batch=16"),
]

def main():
    OUT.mkdir(parents=True, exist_ok=True)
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
        page = browser.new_page(viewport={"width": 1024, "height": 640})
        page.on("console", lambda m: print(f"  [console.error] {m.text[:160]}") if m.type == "error" else None)
        page.on("pageerror", lambda e: print(f"  [pageerror] {str(e)[:160]}"))

        for name, query in SHOTS:
            url = f"{BASE}/objectlab{query}"
            print(f"== {name}: {url}", flush=True)
            page.goto(url, wait_until="domcontentloaded")
            try:
                page.wait_for_function("() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)", timeout=25000)
            except Exception:
                print("  WARN: ready flag timeout — capturing anyway", flush=True)
            page.wait_for_timeout(1500)
            stats = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
            out_file = OUT / f"{name}.png"
            page.screenshot(path=str(out_file))
            # Optimize PNG size to stay well under 200KB
            from PIL import Image
            im = Image.open(out_file).convert("RGB")
            im = im.resize((720, 450), Image.LANCZOS)
            im.save(out_file, optimize=True)
            kb = out_file.stat().st_size / 1024
            print(f"  -> {out_file.name} ({kb:.1f} KB) stats={stats}", flush=True)
            summary.append({"name": name, "url": url, "kb": round(kb, 1), "stats": stats})

        browser.close()

    (OUT / "capture-stats.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Done — {len(summary)} screenshots saved.")

if __name__ == "__main__":
    main()
