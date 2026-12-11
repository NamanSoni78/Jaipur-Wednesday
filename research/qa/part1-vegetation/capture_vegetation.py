#!/usr/bin/env python3
"""Headless /objectlab QA screenshot capture for Part 1 W6 (vegetation)."""

import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
OUT = Path(__file__).resolve().parent

SHOTS = [
    ("01-gulmohar-day-lod0", "?object=vegetation.tree.gulmohar.boulevard_hero&light=day&lod=0&bbox=1"),
    ("02-gulmohar-golden-lod0", "?object=vegetation.tree.gulmohar.boulevard_hero&light=golden&lod=0"),
    ("03-gulmohar-lod2", "?object=vegetation.tree.gulmohar.boulevard_hero&light=day&lod=2"),
    ("04-peepal-sacred-day", "?object=vegetation.tree.peepal.sacred_hero&light=day&lod=0"),
    ("05-amaltas-golden", "?object=vegetation.tree.amaltas.boulevard&light=golden&lod=0"),
    ("06-date-palm-golden", "?object=vegetation.tree.date_palm.fruiting&light=golden&lod=0"),
    ("07-neem-whitewash-night", "?object=vegetation.tree.neem.whitewashed&light=night&lod=0"),
    ("08-bougainvillea-arch-day", "?object=vegetation.bougainvillea.arch_trellis&light=day&lod=0"),
    ("09-tulsi-vrindavan-golden", "?object=vegetation.tulsi.jaipur_sandstone_hero&light=golden&lod=0"),
    ("10-banana-grove-day", "?object=vegetation.banana.grove&light=day&lod=0"),
    ("11-treeguard-sandstone-day", "?object=vegetation.treeguard.sandstone_jaali&light=day&lod=0"),
    ("12-marigold-bed-golden", "?object=vegetation.flowerbed.marigold_2m&light=golden&lod=0"),
    ("13-boulder-aravalli-day", "?object=vegetation.rock.boulder_hillock&light=day&lod=0"),
    ("14-batch16-neem-lod1", "?object=vegetation.tree.neem.mature&light=day&lod=1&batch=16"),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    summary = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--disable-gpu-sandbox",
                "--no-sandbox",
            ]
        )
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.on("console", lambda m: print("  [console.error]", m.text[:200]) if m.type == "error" else None)
        page.on("pageerror", lambda e: print("  [pageerror]", str(e)[:200]))

        for name, query in SHOTS:
            url = f"{BASE}/objectlab{query}"
            print(f"== {name}: {url}", flush=True)
            page.goto(url, wait_until="domcontentloaded")
            try:
                page.wait_for_function("() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)", timeout=30000)
            except Exception:
                print("  WARN: ready flag timed out — capturing anyway", flush=True)
            page.wait_for_timeout(1800)
            stats = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
            out_file = OUT / f"{name}.png"
            page.screenshot(path=str(out_file))
            if stats:
                print(
                    f"  -> {out_file.name}: tris={stats.get('tris')} calls={stats.get('drawCalls')} "
                    f"geom={stats.get('geometries')} tex={stats.get('textures')} inst={stats.get('instances')}",
                    flush=True,
                )
            summary.append({"name": name, "url": url, "stats": stats})
        browser.close()

    (OUT / "capture-stats.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Done — {len(summary)} screenshots written to {OUT}")


if __name__ == "__main__":
    main()
