#!/usr/bin/env python3
"""Headless /objectlab QA screenshot capture for Work Order 2 (doors)."""
import json
import sys
import time
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
OUT = Path(__file__).resolve().parent

SHOTS = [
    ("01_day_haveli_portal_lod0", "?object=doors.panel.carved.haveli_double_portal&light=day&lod=0&bbox=1&refcube=1"),
    ("02_golden_haveli_portal_lod0", "?object=doors.panel.carved.haveli_double_portal&light=golden&lod=0&bbox=1"),
    ("03_night_haveli_portal_lod0", "?object=doors.panel.carved.haveli_double_portal&light=night&lod=0&bbox=1"),
    ("04_lod2_haveli_portal", "?object=doors.panel.carved.haveli_double_portal&light=day&lod=2"),
    ("05_day_flush_painted_worn", "?object=doors.flush.painted.jaipur_worn&light=day&lod=0&bbox=1"),
    ("06_golden_special_collapsible", "?object=doors.special.collapsible.johari_heavy&light=golden&lod=0"),
    ("07_day_special_jaali_mughal", "?object=doors.special.jaali.mughal_double&light=day&lod=0"),
    ("08_day_special_fire_exit", "?object=doors.special.fire.single_panic&light=day&lod=0"),
    ("09_golden_frame_sandstone", "?object=doors.frame.stone.haveli_bracket&light=golden&lod=0"),
    ("10_day_hw_knocker_lion", "?object=doors.hw.knocker.lion_brass&light=day&lod=0&bbox=1"),
    ("11_day_hw_aldrop_brass", "?object=doors.hw.lock.aldrop_brass&light=day&lod=0&bbox=1"),
    ("12_golden_indian_toran_marigold", "?object=doors.indian.toran.marigold&light=golden&lod=0"),
    ("13_night_indian_nameplate_led", "?object=doors.indian.nameplate.led_villa&light=night&lod=0"),
    ("14_batch16_flush_golden", "?object=doors.flush.painted.jaipur_worn&light=golden&lod=1&batch=16"),
]


def compress_under_200kb(path: Path) -> int:
    """Keep PNG under 200KB (git repo limit) while staying crisp."""
    sz = path.stat().st_size
    if sz < 190_000:
        return sz
    img = Image.open(path).convert("RGB")
    q = img.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    q.save(path, optimize=True)
    sz = path.stat().st_size
    if sz >= 190_000:
        w, h = img.size
        img = img.resize((int(w * 0.8), int(h * 0.8)), Image.Resampling.LANCZOS)
        q = img.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
        q.save(path, optimize=True)
        sz = path.stat().st_size
    return sz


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
        page.on("console", lambda m: print("  [console.error]", m.text[:200]) if m.type == "error" else None)
        page.on("pageerror", lambda e: print("  [pageerror]", str(e)[:200]))

        for name, query in SHOTS:
            url = f"{BASE}/objectlab{query}"
            print(f"== {name}: {url}", flush=True)
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            try:
                page.wait_for_function(
                    "() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)",
                    timeout=25000,
                )
            except Exception:
                print("  WARN: ready flag not set — capturing anyway", flush=True)
            page.wait_for_timeout(1800)
            stats = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
            out_file = OUT / f"{name}.png"
            page.screenshot(path=str(out_file))
            kb = compress_under_200kb(out_file) / 1024.0
            print(f"  -> {out_file.name} ({kb:.1f} KB) stats={stats}", flush=True)
            summary.append({"name": name, "url": url, "kb": round(kb, 1), "stats": stats})

        browser.close()

    (OUT / "capture-stats.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Done: {len(summary)} screenshots captured cleanly.")


if __name__ == "__main__":
    main()
