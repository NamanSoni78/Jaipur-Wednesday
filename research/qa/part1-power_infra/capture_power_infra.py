#!/usr/bin/env python3
"""Capture /objectlab visual QA screenshots for power_infra (Work Order 13)."""

import json
import os
import sys
import time
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

OUT_DIR = Path(__file__).resolve().parent
BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000/objectlab"

SHOTS = [
    ("01_hpole_dt_day_lod0.png", "power_infra.dt.substation.hpole_full.a", "day", 0, 1),
    ("02_hpole_dt_golden_lod0.png", "power_infra.dt.substation.hpole_full.a", "golden", 0, 1),
    ("03_hpole_dt_night_lod0.png", "power_infra.dt.substation.hpole_full.a", "night", 0, 1),
    ("04_hpole_dt_day_lod2.png", "power_infra.dt.substation.hpole_full.a", "day", 2, 1),
    ("05_tower_3leg_20m_day_lod0.png", "power_infra.telecom.tower.ground_3leg_20m.a", "day", 0, 1),
    ("06_tower_3leg_20m_night_lod0.png", "power_infra.telecom.tower.ground_3leg_20m.a", "night", 0, 1),
    ("07_tower_3leg_20m_day_lod2.png", "power_infra.telecom.tower.ground_3leg_20m.a", "day", 2, 1),
    ("08_bundle_bazaar_11kv_golden.png", "power_infra.bundle.bazaar_11kv_lt.a", "golden", 0, 1),
    ("09_wire_crossing_web_day.png", "power_infra.wire.crossing_web.12m.a", "day", 0, 1),
    ("10_pole_pcc_batch16_day.png", "power_infra.pole.pcc.9m.a", "day", 0, 16),
    ("11_substation_bay_day.png", "power_infra.ground.substation_bay_full.a", "day", 0, 1),
    ("12_feeder_pillar_golden.png", "power_infra.ground.feeder_pillar.4way.a", "golden", 0, 1),
    ("13_dg_set_125kva_golden.png", "power_infra.ground.dg_set.125kva.a", "golden", 0, 1),
    ("14_meter_bank4_day.png", "power_infra.wall.meter.box_bank4.a", "day", 0, 1),
]


def compress_under_200kb(path: Path) -> int:
    size = path.stat().st_size
    if size <= 195_000:
        return size
    im = Image.open(path).convert("RGB")
    # Try quantized 256-color PNG first (keeps 1280x800 crisp)
    q = im.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    q.save(path, format="PNG", optimize=True)
    size = path.stat().st_size
    if size <= 195_000:
        return size
    # If still >195KB, scale to 960x600 quantized
    im_small = im.resize((960, 600), Image.Resampling.LANCZOS)
    q2 = im_small.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    q2.save(path, format="PNG", optimize=True)
    return path.stat().st_size


def main() -> None:
    results = []
    errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--disable-gpu-sandbox",
                "--no-sandbox",
                "--ignore-gpu-blocklist",
            ],
        )
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()

        page.on("pageerror", lambda err: errors.append({"type": "pageerror", "msg": str(err)}))
        page.on(
            "console",
            lambda msg: errors.append({"type": "console.error", "msg": msg.text})
            if msg.type == "error"
            else None,
        )

        for fname, obj_id, light, lod, batch in SHOTS:
            url = f"{BASE_URL}?object={obj_id}&light={light}&lod={lod}&bbox=1"
            if batch > 1:
                url += f"&batch={batch}"
            print(f"Capturing {fname} -> {url}", flush=True)
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_function("() => window.__OBJECTLAB__?.ready === true", timeout=30000)
            time.sleep(1.8)
            stats = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
            out_path = OUT_DIR / fname
            page.screenshot(path=str(out_path))
            final_bytes = compress_under_200kb(out_path)
            results.append(
                {
                    "file": fname,
                    "object": obj_id,
                    "light": light,
                    "lod": lod,
                    "batch": batch,
                    "bytes": final_bytes,
                    "stats": stats,
                }
            )
            print(f"  saved {fname} ({final_bytes/1024:.1f} KB) stats={stats}", flush=True)

        browser.close()

    summary = {"shots": results, "errors": errors}
    (OUT_DIR / "capture-stats.json").write_text(json.dumps(summary, indent=2))
    print(f"\nDone: {len(results)} shots, {len(errors)} errors.")
    if errors:
        print("ERRORS:", errors)
        sys.exit(1)


if __name__ == "__main__":
    main()
