#!/usr/bin/env python3
"""Headless Playwright /objectlab QA capture for Work Order 8 (`decor`)."""
import json
import sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3088"
OUT = Path(__file__).resolve().parent

SHOTS = [
    ("01-painting-pichwai-day", "?object=decor.painting.pichwai_lotus&light=day&lod=0&bbox=1"),
    ("02-clock-pendulum-golden", "?object=decor.clock.pendulum_gold&light=golden&lod=0&bbox=1"),
    ("03-fan-crompton-day", "?object=decor.fan.ceiling.crompton_std_1200&light=day&lod=0&bbox=1"),
    ("04-fan-crompton-lod2", "?object=decor.fan.ceiling.crompton_std_1200&light=day&lod=2"),
    ("05-lamp-brass-night", "?object=decor.lamp.table.brass_rajasthani&light=night&lod=0"),
    ("06-fairy-curtain-night", "?object=decor.lamp.wall.fairy_curtain&light=night&lod=0"),
    ("07-tv-crt21-golden", "?object=decor.tv.crt21.on&light=golden&lod=0&bbox=1"),
    ("08-cooler-desert-day", "?object=decor.cooling.desert_cooler_metal&light=day&lod=0&bbox=1"),
    ("09-curtain-sanganeri-golden", "?object=decor.curtain.sanganeri_floral&light=golden&lod=0&bbox=1"),
    ("10-rug-persian-day", "?object=decor.rug.persian_large&light=day&lod=0&bbox=1"),
    ("11-mandir-hero-night", "?object=decor.mandir.haveli_grand_hero&light=night&lod=0"),
    ("12-mandir-hero-lod2", "?object=decor.mandir.haveli_grand_hero&light=day&lod=2"),
    ("13-urli-pot-day", "?object=decor.potplant.brass_urli&light=day&lod=0&bbox=1"),
    ("14-batch16-fans", "?object=decor.fan.ceiling.crompton_std_1200&light=day&lod=1&batch=16"),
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
        page = browser.new_page(viewport={"width": 960, "height": 600})
        page.on("pageerror", lambda err: print("  [pageerror]", str(err)[:180]))
        for name, query in SHOTS:
            url = f"{BASE}/objectlab{query}"
            print(f"== {name}: {url}")
            page.goto(url, wait_until="domcontentloaded")
            try:
                page.wait_for_function(
                    "() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready && window.__OBJECTLAB__.stats && window.__OBJECTLAB__.stats.instances > 0 && window.__OBJECTLAB__.stats.tris > 2)",
                    timeout=30000,
                )
            except Exception:
                print("  WARN: object render timed out — capturing anyway")
            page.wait_for_timeout(1200)
            stats = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
            out_png = OUT / f"{name}.png"
            page.screenshot(path=str(out_png))
            # Ensure <= 190KB for repo size discipline
            if out_png.stat().st_size > 190_000:
                im = Image.open(out_png).convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT)
                im.save(out_png, optimize=True)
            kb = out_png.stat().st_size / 1024
            print(f"  -> {out_png.name} ({kb:.1f} KB) stats={stats}")
            summary.append({"name": name, "url": url, "kb": round(kb, 1), "stats": stats})
        browser.close()
    (OUT / "capture-stats.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Done — {len(summary)} screenshots captured.")


if __name__ == "__main__":
    main()
