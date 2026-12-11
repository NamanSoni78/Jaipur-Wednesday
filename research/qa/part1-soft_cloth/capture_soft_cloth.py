#!/usr/bin/env python3
"""
capture_soft_cloth.py — headless QA screenshots for /objectlab (Part 1 W21 soft_cloth).
Uses system Chromium with SwiftShader WebGL via Python Playwright.
Also ensures every PNG is <= 190 KB for clean git commits.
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
    ("01-saree-triple-day-lod0", "?object=soft_cloth.clothesline.saree_triple.a&light=day&lod=0&bbox=1&refcube=1"),
    ("02-saree-triple-golden-lod0", "?object=soft_cloth.clothesline.saree_triple.a&light=golden&lod=0&bbox=1"),
    ("03-saree-triple-day-lod2", "?object=soft_cloth.clothesline.saree_triple.a&light=day&lod=2"),
    ("04-saree-triple-batch16", "?object=soft_cloth.clothesline.saree_triple.a&light=day&lod=1&batch=16"),
    ("05-diwan-set-golden-lod0", "?object=soft_cloth.cushion.diwan_set.a&light=golden&lod=0&bbox=1"),
    ("06-curtain-bagru-day-lod0", "?object=soft_cloth.curtain.blockprint_bagru.a&light=day&lod=0&bbox=1"),
    ("07-shamiana-grand-day-lod0", "?object=soft_cloth.tent.shamiana_grand.a&light=day&lod=0&bbox=1"),
    ("08-shamiana-grand-day-lod2", "?object=soft_cloth.tent.shamiana_grand.a&light=day&lod=2"),
    ("09-scooter-cover-day-lod0", "?object=soft_cloth.cover.scooter_activa.a&light=day&lod=0&bbox=1"),
    ("10-wedding-gate-golden-lod0", "?object=soft_cloth.wedding.gate_arch_grand.a&light=golden&lod=0&bbox=1"),
    ("11-wedding-gate-night-lod0", "?object=soft_cloth.wedding.gate_arch_grand.a&light=night&lod=0"),
    ("12-mandap-night-lod0", "?object=soft_cloth.wedding.mandap_stage_drape.a&light=night&lod=0"),
    ("13-fairy-bunting-night-lod0", "?object=soft_cloth.bunting.fairy_light_cloth.a&light=night&lod=0"),
    ("14-patang-bundle-day-lod0", "?object=soft_cloth.kite.patang_bundle_10.a&light=day&lod=0&bbox=1"),
    ("15-toran-haveli-golden-lod0", "?object=soft_cloth.toran.wide_haveli.a&light=golden&lod=0&bbox=1"),
]


def compress_under_200kb(path: Path, max_bytes: int = 190_000):
    if path.stat().st_size <= max_bytes:
        return
    im = Image.open(path).convert("RGB")
    # Try quantized palette PNG first (very crisp for UI + 3D)
    q = im.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    q.save(path, format="PNG", optimize=True)
    if path.stat().st_size <= max_bytes:
        return
    # Resize slightly if still above limit
    for scale in (0.85, 0.75, 0.65):
        w, h = int(im.width * scale), int(im.height * scale)
        r = im.resize((w, h), Image.Resampling.LANCZOS).quantize(colors=256, method=Image.Quantize.MEDIANCUT)
        r.save(path, format="PNG", optimize=True)
        if path.stat().st_size <= max_bytes:
            return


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
            ],
        )
        page = browser.new_page(viewport={"width": 1024, "height": 640})
        page.on("console", lambda msg: print("  [console.error]", msg.text[:200]) if msg.type == "error" else None)
        page.on("pageerror", lambda err: print("  [pageerror]", str(err)[:200]))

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
            compress_under_200kb(out_file)
            kb = out_file.stat().st_size / 1024.0
            print(
                f"  -> {out_file.name} ({kb:.1f} KB) stats: "
                + (
                    f"fps={stats.get('fps')} tris={stats.get('tris')} calls={stats.get('drawCalls')} "
                    f"geom={stats.get('geometries')} tex={stats.get('textures')} inst={stats.get('instances')}"
                    if stats
                    else "n/a"
                ),
                flush=True,
            )
            summary.append({"name": name, "url": url, "kb": round(kb, 1), "stats": stats})

        browser.close()

    (OUT / "capture-stats.json").write_text(json.dumps(summary, indent=2) + "\n")
    print("done — stats written to capture-stats.json", flush=True)


if __name__ == "__main__":
    main()
