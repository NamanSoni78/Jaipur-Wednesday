#!/usr/bin/env python3
"""Headless SwiftShader WebGL QA screenshot capture for walls_gates in /objectlab."""
import json
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:3000"
OUT = Path(__file__).resolve().parent
OUT.mkdir(parents=True, exist_ok=True)

SHOTS = [
    ("01_wall_pink_weathered_day_lod0", "?object=walls_gates.wall.pink_weathered.h220_w3&light=day&lod=0&bbox=1"),
    ("02_wall_pink_weathered_golden_lod0", "?object=walls_gates.wall.pink_weathered.h220_w3&light=golden&lod=0&bbox=1"),
    ("03_wall_batch16_tiling", "?object=walls_gates.wall.pink_fresh.h220_w3&light=golden&lod=1&batch=16"),
    ("04_wall_broken_gap_day", "?object=walls_gates.wall.pink_peeling.broken_gap&light=day&lod=0&bbox=1"),
    ("05_coping_terracotta_budaperk_day", "?object=walls_gates.coping.terracotta_budaperk.2m&light=day&lod=0&bbox=1"),
    ("06_coping_bottle_glass_golden", "?object=walls_gates.coping.bottle_glass.dense_2m&light=golden&lod=0&bbox=1"),
    ("07_pillar_sandstone_lotus_golden", "?object=walls_gates.pillar.sandstone_carved.lotus_finial_250&light=golden&lod=0&bbox=1"),
    ("08_pillar_lamp_night", "?object=walls_gates.pillar.with_lamp.heritage_brass_260&light=night&lod=0"),
    ("09_gate_jaali_hero_golden_lod0", "?object=walls_gates.gate.steel_double_jaali.hero_haveli_420&light=golden&lod=0&bbox=1"),
    ("10_gate_jaali_hero_night_lod0", "?object=walls_gates.gate.steel_double_jaali.hero_haveli_420&light=night&lod=0"),
    ("11_gate_jaali_hero_day_lod2", "?object=walls_gates.gate.steel_double_jaali.hero_haveli_420&light=day&lod=2"),
    ("12_gate_sheet_bars_no_parking_day", "?object=walls_gates.gate.steel_double_sheet_bars.w360_no_parking&light=day&lod=0&bbox=1"),
    ("13_fence_concertina_day", "?object=walls_gates.fence.concertina_coil.double_tier_2m&light=day&lod=0&bbox=1"),
    ("14_site_bollard_reflective_day", "?object=walls_gates.site.bollard.plastic_reflective&light=day&lod=0&bbox=1"),
]


def main():
    summary = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
                        args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--disable-gpu-sandbox",
                "--no-sandbox",
            ],
        )
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)[:200]))

        for name, query in SHOTS:
            url = f"{BASE}/objectlab{query}"
            print(f"== {name}: {url}", flush=True)
            page.goto(url, wait_until="domcontentloaded", timeout=45000)
            try:
                page.wait_for_function(
                    "() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)",
                    timeout=30000,
                )
            except Exception:
                print("  WARN: ready flag timeout — capturing anyway", flush=True)
            time.sleep(1.8)
            stats = page.evaluate("() => (window.__OBJECTLAB__ && window.__OBJECTLAB__.stats) || null")
            out_png = OUT / f"{name}.png"
            page.screenshot(path=str(out_png))
            print(f"  -> {out_png.name} stats={stats}", flush=True)
            summary.append({"name": name, "url": url, "stats": stats})

        browser.close()

    (OUT / "capture-stats.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Captured {len(summary)} screenshots. Page errors: {len(errors)}")
    if errors:
        for e in errors[:5]:
            print("  PAGEERROR:", e)


if __name__ == "__main__":
    main()
