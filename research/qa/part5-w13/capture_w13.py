#!/usr/bin/env python3
"""
Playwright WebGL screenshot harness for Part 5 W13 (Zone z18).
Modes:
  --set before       : 18 baseline shots (day/golden/night + F4) into research/qa/part5-w13/before/
  --set after-pairs  : Same 18 cameras into research/qa/part5-w13/after/
  --set after-grid   : Full 56-camera x 3-time (168 frames) grid into research/qa/part5-w13/after/
"""
import argparse
import os
import time
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import json
from grade_z18 import Heightfield

BASE_URL = "http://localhost:3013/"
OUT_DIR = Path("/tmp/jw_w13/research/qa/part5-w13")

# 18 baseline / before-after pair cameras: (id, x, z, alt, heading, pitch, hour, f4)
BEFORE_CAMS = [
    ("hero_science_park_day", -2060, 765, 6.0, 42, -8, 10, False),
    ("hero_science_park_golden", -2060, 765, 6.0, 42, -8, 17.5, False),
    ("hero_science_park_night", -2060, 765, 6.0, 42, -8, 21, False),
    ("hero_nwr_yard_aerial_day", -3060, 640, 38.0, 20, -24, 10, False),
    ("hero_nwr_yard_night", -3020, 620, 12.0, 10, -10, 21, False),
    ("hero_goods_shed_day", -3040, 616, 4.5, 330, -6, 10, False),
    ("hero_loco_shed_day", -2945, 565, 4.5, 45, -6, 10, False),
    ("hero_bird_park_cafe_day", -3042, 1525, 4.5, 40, -6, 10, False),
    ("hero_elwood_school_day", -2935, 1375, 5.0, 50, -6, 10, False),
    ("c4_13_slope_road_day_f4", -2313, 1482, 5.5, 76, -12, 10, True),
    ("c4_13_float_road_day_f4", -2253, 1498, 5.5, 74, -12, 10, True),
    ("c2_12_rail_track_day", -3014, 930, 4.0, 0, -8, 10, False),
    ("st_c4_11_ambabari_day", -2180, 710, 4.5, 90, -5, 10, False),
    ("st_c3_12_sikar_rd_day", -2773, 949, 4.5, 51, -5, 10, False),
    ("st_c3_12_sikar_rd_night", -2773, 949, 4.5, 51, -5, 21, False),
    ("st_c1_12_west_yard_day", -3450, 920, 6.0, 85, -8, 10, False),
    ("sky_north_looking_south_day", -2800, 320, 65.0, 180, -18, 10, False),
    ("sky_east_looking_west_golden", -1910, 900, 65.0, 270, -18, 17.5, False),
]

# Full 56-camera grid across all 15 chunks + 10 debt closeups + 4 external skylines
GRID_CAMS = [
    # 1. Science Park & c4_11 (4)
    ("g_c4_11_science_gate", -2062, 768, 4.5, 42, -6),
    ("g_c4_11_planetarium", -2018, 755, 5.5, 325, -8),
    ("g_c4_11_exhibit_plaza", -2042, 712, 4.0, 145, -5),
    ("g_c4_11_ambabari_st", -2180, 710, 4.5, 90, -5),
    # 2. NWR Yards c2_11, c3_11 (8)
    ("g_c2_11_goods_shed", -3040, 616, 4.5, 330, -6),
    ("g_c2_11_loco_shed", -2945, 565, 4.5, 45, -6),
    ("g_c2_11_yard_aerial", -3060, 640, 34.0, 20, -22),
    ("g_c2_11_wdm_loco", -3013, 582, 4.0, 0, -5),
    ("g_c3_11_goods_east", -2722, 618, 4.5, 330, -6),
    ("g_c3_11_goods_540", -2522, 618, 4.5, 330, -6),
    ("g_c3_11_loco_east", -2622, 564, 4.5, 320, -6),
    ("g_c3_11_yard_mast", -2665, 595, 7.0, 30, -8),
    # 3. Bird Park & Elwood c2_13 (5)
    ("g_c2_13_ecocafe", -3042, 1525, 4.5, 40, -6),
    ("g_c2_13_watchtower", -3050, 1545, 5.0, 15, -8),
    ("g_c2_13_elwood_gate", -2935, 1375, 5.0, 50, -6),
    ("g_c2_13_elwood_court", -2898, 1358, 4.5, 220, -6),
    ("g_c2_13_dravyavati", -3120, 1510, 7.0, 95, -10),
    # 4. Rail Corridor c0_11..c4_12 (8)
    ("g_c0_11_rail_west", -3820, 600, 6.0, 90, -10),
    ("g_c1_11_rail_mid", -3420, 600, 6.0, 90, -10),
    ("g_c0_12_rail_sw", -3850, 920, 6.0, 85, -8),
    ("g_c1_12_west_yard", -3450, 920, 6.0, 85, -8),
    ("g_c2_12_rail_track", -3014, 930, 4.0, 0, -8),
    ("g_c3_12_sikar_rd", -2773, 949, 4.5, 51, -5),
    ("g_c3_12_sikar_gantry", -2745, 972, 5.0, 51, -6),
    ("g_c4_12_shastri_st", -2220, 960, 4.5, 45, -5),
    # 5. Southern & Western Neighborhoods c0_13, c1_13, c3_13, c4_13, c4_12 (10)
    ("g_c0_13_wetland_w", -3750, 1420, 7.0, 90, -10),
    ("g_c1_13_wetland_m", -3380, 1460, 7.0, 80, -10),
    ("g_c3_13_indra_colony", -2620, 1380, 4.5, 45, -5),
    ("g_c3_13_subhash_rd", -2540, 1490, 4.5, 80, -5),
    ("g_c4_13_slope_road", -2313, 1482, 5.5, 76, -12),
    ("g_c4_13_float_road", -2253, 1498, 5.5, 74, -12),
    ("g_c4_13_retaining", -2190, 1515, 5.5, 255, -10),
    ("g_c4_11_rpa_road", -2120, 620, 4.5, 180, -5),
    ("g_c4_12_meera_marg", -2140, 1050, 4.5, 0, -5),
    ("g_c1_11_riico_sheds", -3320, 680, 6.0, 120, -8),
    # 6. Overhead Chunk Grids (7)
    ("g_ov_c0_11", -3800, 600, 90.0, 135, -35),
    ("g_ov_c1_12", -3400, 1000, 90.0, 135, -35),
    ("g_ov_c2_11", -3000, 600, 90.0, 135, -35),
    ("g_ov_c2_13", -3000, 1400, 90.0, 45, -35),
    ("g_ov_c3_12", -2600, 1000, 90.0, 135, -35),
    ("g_ov_c4_11", -2200, 600, 90.0, 225, -35),
    ("g_ov_c4_13", -2200, 1400, 90.0, 315, -35),
    # 7. 10 Part-4 Debt Closeups (market, micro_details, kitchen_bath)
    ("debt_01_market_science", -2056, 754, 2.2, 45, -10),
    ("debt_02_market_sikar", -2766, 956, 2.2, 51, -10),
    ("debt_03_market_elwood", -2926, 1370, 2.2, 50, -10),
    ("debt_04_market_ambabari", -2174, 714, 2.2, 90, -10),
    ("debt_05_micro_science", -2050, 742, 2.0, 20, -12),
    ("debt_06_micro_goodsshed", -3048, 610, 2.2, 340, -10),
    ("debt_07_micro_elwood", -2910, 1362, 2.2, 10, -12),
    ("debt_08_kitchen_ecocafe", -3036, 1515, 2.0, 30, -12),
    ("debt_09_kitchen_dhaba", -2760, 962, 2.0, 60, -12),
    ("debt_10_kitchen_yard_canteen", -3034, 604, 2.0, 350, -12),
    # 8. 4 External Skylines (>=3 required)
    ("sky_north_looking_south", -2800, 320, 65.0, 180, -18),
    ("sky_east_looking_west", -1910, 900, 65.0, 270, -18),
    ("sky_south_looking_north", -2800, 1690, 65.0, 0, -18),
    ("sky_west_looking_east", -4090, 900, 65.0, 90, -18),
]


def wait_settled(page, timeout_s=35.0):
    t0 = time.time()
    page.wait_for_selector("canvas", timeout=15000)
    stable = 0
    while time.time() - t0 < timeout_s:
        time.sleep(0.8)
        try:
            st = page.evaluate("""() => {
                const s = window.__ENGINE_STATS;
                const p = s?.parts || {};
                const titleEl = document.querySelector('.jw-title');
                const titleVisible = !!(titleEl && getComputedStyle(titleEl).opacity !== '0' && getComputedStyle(titleEl).display !== 'none');
                const body = document.body.innerText || '';
                const streamingText = body.includes('STREAMING WORLD');
                return {
                    ok: !!s,
                    tris: s?.triangles ?? 0,
                    queued: s?.queued ?? 99,
                    inFlight: s?.inFlight ?? 99,
                    up: s?.uploadQueueDepth ?? 99,
                    pUp: p?.uploadQueueDepth ?? 0,
                    pBuilds: p?.pendingBuilds ?? 0,
                    titleVisible: titleVisible || streamingText,
                };
            }""")
        except Exception:
            st = {"ok": False}
        if (
            st.get("ok")
            and not st.get("titleVisible")
            and st.get("tris", 0) >= 8000
            and st.get("queued", 99) == 0
            and st.get("inFlight", 99) == 0
            and st.get("up", 99) == 0
            and st.get("pUp", 0) == 0
            and st.get("pBuilds", 0) == 0
        ):
            stable += 1
        else:
            stable = 0
        if stable >= 2:
            return
    # Extra beat before screenshot even on timeout
    time.sleep(1.0)


def launch_browser(pw):
    return pw.chromium.launch(
        headless=True,
        args=[
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-webgl",
            "--ignore-gpu-blocklist",
            "--enable-unsafe-swiftshader",
            "--disable-dev-shm-usage",
            "--no-sandbox",
        ],
    )


def run_capture(shots, target_dir: Path):
    import base64
    target_dir.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(Path("/tmp/jw_w13/public/world/manifest.json").read_text())
    hm_info = manifest.get("heightmap") or manifest.get("terrain")
    hm = Heightfield("/tmp/jw_w13/public/world/heightmap.bin", hm_info["res"], manifest.get("sizeM", 8000))
    with sync_playwright() as pw:
        browser = launch_browser(pw)
        ctx = browser.new_context(viewport={"width": 1280, "height": 720})
        page = ctx.new_page()
        cdp = ctx.new_cdp_session(page)
        since_reset = 0
        for idx, (name, x, z, alt, hdg, pitch, hr, f4) in enumerate(shots, 1):
            out_file = target_dir / f"{name}.jpg"
            if out_file.exists() and out_file.stat().st_size > 8000:
                print(f"[{idx}/{len(shots)}] SKIP {name}.jpg (exists)", flush=True)
                continue
            if since_reset >= 6:
                try:
                    browser.close()
                except Exception:
                    pass
                browser = launch_browser(pw)
                ctx = browser.new_context(viewport={"width": 1280, "height": 720})
                page = ctx.new_page()
                cdp = ctx.new_cdp_session(page)
                since_reset = 0
            abs_y = round(hm.heightAt(x, z) + alt, 2)
            rd_val = 750 if (name.startswith("sky_") or name.startswith("g_ov_")) else 260
            fog_qs = "&fog=10" if (name.startswith("sky_") or name.startswith("g_ov_")) else ""
            url = (
                f"{BASE_URL}?pos={x},{z}&alt={abs_y}&heading={hdg}&pitch={pitch}"
                f"&t={hr}&tier=high&ao=0&shadows=0&rd={rd_val}{fog_qs}&auto=1&pr=0.75"
            )
            for attempt in range(2):
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=45000)
                    wait_settled(page, timeout_s=24.0)
                    if f4:
                        page.keyboard.press("F4")
                        time.sleep(1.5)
                    res = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 82})
                    out_file.write_bytes(base64.b64decode(res["data"]))
                    since_reset += 1
                    print(f"[{idx}/{len(shots)}] SAVED {out_file.name} ({out_file.stat().st_size // 1024} KB)", flush=True)
                    break
                except Exception as e:
                    print(f"[{idx}/{len(shots)}] RETRY {name} ({attempt+1}/2): {e}", flush=True)
                    try:
                        browser.close()
                    except Exception:
                        pass
                    browser = launch_browser(pw)
                    ctx = browser.new_context(viewport={"width": 1280, "height": 720})
                    page = ctx.new_page()
                    cdp = ctx.new_cdp_session(page)
                    since_reset = 0
        try:
            browser.close()
        except Exception:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=["before", "after-pairs", "after-grid"], required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=0)
    args = ap.parse_args()

    if args.set == "before":
        shots = BEFORE_CAMS
        target = OUT_DIR / "before"
    elif args.set == "after-pairs":
        shots = BEFORE_CAMS
        target = OUT_DIR / "after"
    else:
        shots = []
        for cid, x, z, alt, hdg, pitch in GRID_CAMS:
            for t_name, hr in (("day", 10), ("golden", 17.5), ("night", 21)):
                shots.append((f"{cid}_{t_name}", x, z, alt, hdg, pitch, hr, False))
        target = OUT_DIR / "after"

    if args.start > 0 or args.end > 0:
        shots = shots[args.start : (args.end if args.end > 0 else None)]
    if args.limit > 0:
        shots = shots[: args.limit]
    run_capture(shots, target)


if __name__ == "__main__":
    main()
