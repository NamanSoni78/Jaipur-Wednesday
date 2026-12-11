#!/usr/bin/env python3
"""Headless /objectlab QA screenshot capture for Part-1 W5 (street) using Playwright + SwiftShader."""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
OUT = Path(__file__).resolve().parent

SHOTS = [
    ("01-busstop-heritage-day-lod0", "?object=street.shelter.busstop.b&light=day&lod=0&bbox=1&refcube=1"),
    ("02-busstop-heritage-golden-lod0", "?object=street.shelter.busstop.b&light=golden&lod=0"),
    ("03-busstop-heritage-lod2", "?object=street.shelter.busstop.b&light=day&lod=2"),
    ("04-signal-night-lod0", "?object=street.traffic.signal.b&light=night&lod=0"),
    ("05-shrine-night-lod0", "?object=street.misc.shrine.a&light=night&lod=0"),
    ("06-shrine-golden-lod0", "?object=street.misc.shrine.a&light=golden&lod=0"),
    ("07-handpump-day-lod0", "?object=street.utility.handpump.a&light=day&lod=0&bbox=1"),
    ("08-pyau-golden-lod0", "?object=street.utility.pyau.c&light=golden&lod=0"),
    ("09-pco-night-lod0", "?object=street.utility.pco.a&light=night&lod=0"),
    ("10-postbox-day-lod0", "?object=street.utility.postbox.a&light=day&lod=0&bbox=1"),
    ("11-bench-castiron-golden-lod0", "?object=street.bench.castiron.garden.a&light=golden&lod=0"),
    ("12-drum-burnt-day-lod0", "?object=street.waste.drum.a&light=day&lod=0"),
    ("13-police-barricade-day-lod0", "?object=street.barrier.police.a&light=day&lod=0"),
    ("14-milestone-day-lod0", "?object=street.road.milestone.a&light=day&lod=0"),
    ("15-generator-golden-lod0", "?object=street.misc.generator.a&light=golden&lod=0"),
    ("16-batch16-bench-day-lod1", "?object=street.bench.stone.slab.a&light=day&lod=1&batch=16"),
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
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        errors = []
        page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)[:200]))

        for name, query in SHOTS:
            url = f"{BASE}/objectlab{query}"
            print(f"== {name}: {url}", flush=True)
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            try:
                page.wait_for_function(
                    "() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)",
                    timeout=30000,
                )
            except Exception:
                print("  WARN: ready flag timed out — capturing anyway", flush=True)
            page.wait_for_timeout(1800)
            stats = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
            out_path = OUT / f"{name}.png"
            page.screenshot(path=str(out_path))
            if stats:
                print(
                    f"  -> {out_path.name} tris={stats.get('tris')} calls={stats.get('drawCalls')} inst={stats.get('instances')}",
                    flush=True,
                )
            else:
                print(f"  -> {out_path.name} stats=n/a", flush=True)
            summary.append({"name": name, "url": url, "stats": stats})

        browser.close()
        (OUT / "capture-stats.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        print(f"Done: {len(summary)} screenshots captured, {len(errors)} console/page errors.")
        if errors:
            for e in errors[:5]:
                print("  ERR:", e)

if __name__ == "__main__":
    main()
