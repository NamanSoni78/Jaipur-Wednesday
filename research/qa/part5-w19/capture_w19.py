#!/usr/bin/env python3
"""
Persistent-Chromium Playwright capture harness for P5W19 (z24).
Supports --set (before_key, grid_a, grid_b, closeup, skyline, debt, extra, all),
--tods (day,golden,night), --out <dir>, --f4 (enable F4 burial/float overlay),
--port 3190, --rd 380.
"""
import argparse
import os
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

# 60 distinct cameras covering all 12 chunks of z24 (X in [1600,2800], Z in [2000,3600])
# plus 4 outside-rect skyline cameras.
# Format: (cam_id, set_tag, x, z, alt, heading, pitch, desc)
CAMERAS = [
    # --- 12 BEFORE/AFTER KEY CAMERAS (also part of grid_a) ---
    ("k01_gopalpura_tonk", "before_key", 1770, 2180, 12, 35, -12, "Gopalpura Bypass x Tonk Rd commercial corridor"),
    ("k02_gopalpura_coaching", "before_key", 1740, 2550, 11, 15, -10, "Gopalpura coaching hub 5F-6F street canyon"),
    ("k03_ridhi_sidhi", "before_key", 1780, 2960, 12, 40, -12, "Ridhi Sidhi / Tonk Rd South commercial junction"),
    ("k04_kali_mata_mandir", "before_key", 1840, 2580, 10, 70, -12, "Shri Kali Mata Mandir heritage zone c14_16"),
    ("k05_behlol_masjid", "before_key", 2140, 2180, 11, 110, -12, "Behlol Khan Masjid & courtyard quarter c15_15"),
    ("k06_jln_hospital", "before_key", 2180, 2240, 13, 180, -12, "JLN Marg North institutional/hospital boulevard"),
    ("k07_gt_wtp_mall", "before_key", 2160, 2650, 14, 150, -12, "Gaurav Tower / WTP glass mall corridor c15_16"),
    ("k08_malviya_sec3", "before_key", 2220, 3050, 11, 210, -12, "Malviya Nagar Sector 3-4 residential avenue c15_17"),
    ("k09_malviya_south", "before_key", 2180, 3420, 12, 320, -12, "Malviya Nagar South apartment blocks c15_18"),
    ("k10_malviya_east", "before_key", 2560, 2220, 11, 240, -12, "Malviya Nagar East residential kothis c16_15"),
    ("k11_industrial_n", "before_key", 2580, 2980, 12, 200, -12, "Malviya Industrial Area North workshops c16_17"),
    ("k12_industrial_s", "before_key", 2620, 3420, 12, 310, -12, "Malviya Industrial Area South sheds c16_18"),

    # --- 16 ADDITIONAL GRID CAMERAS (grid_b: total 28 grid cameras >= 25) ---
    ("g13_c14_15_nw", "grid_b", 1680, 2100, 10, 125, -10, "c14_15 NW bazaar shophouses"),
    ("g14_c14_15_se", "grid_b", 1920, 2320, 11, 300, -12, "c14_15 SE Gopalpura feeder lane"),
    ("g15_c14_16_w", "grid_b", 1660, 2620, 10, 85, -10, "c14_16 West coaching lane"),
    ("g16_c14_17_e", "grid_b", 1930, 3020, 11, 270, -12, "c14_17 East Malviya transition"),
    ("g17_c14_18_n", "grid_b", 1760, 3300, 12, 165, -12, "c14_18 Tonk Rd South arterial"),
    ("g18_c14_18_s", "grid_b", 1880, 3510, 11, 350, -10, "c14_18 Southern gateway"),
    ("g19_c15_15_w", "grid_b", 2060, 2120, 11, 130, -12, "c15_15 JLN West residential"),
    ("g20_c15_16_e", "grid_b", 2320, 2600, 12, 250, -12, "c15_16 Gaurav Tower east approach"),
    ("g21_c15_17_w", "grid_b", 2060, 2960, 11, 90, -12, "c15_17 Sector 4 commercial lane"),
    ("g22_c15_18_e", "grid_b", 2340, 3440, 11, 290, -12, "c15_18 Sector 6 apartments"),
    ("g23_c16_15_s", "grid_b", 2680, 2340, 11, 215, -12, "c16_15 East kothi enclave"),
    ("g24_c16_16_n", "grid_b", 2520, 2520, 12, 145, -12, "c16_16 Calgiri Rd north"),
    ("g25_c16_16_s", "grid_b", 2700, 2720, 11, 315, -12, "c16_16 Malviya East market"),
    ("g26_c16_17_w", "grid_b", 2480, 3080, 11, 75, -12, "c16_17 Industrial west road"),
    ("g27_c16_18_nw", "grid_b", 2480, 3320, 11, 135, -12, "c16_18 Industrial crossroads"),
    ("g28_central_over", "grid_b", 2180, 2780, 34, 20, -24, "Elevated overview of central z24"),

    # --- 10 STREET-LEVEL CLOSEUPS (closeup) ---
    ("cu01_tonk_shopfront", "closeup", 1775, 2220, 3.2, 70, -5, "Street-level shopfront awning & signage closeup"),
    ("cu02_coaching_facade", "closeup", 1755, 2580, 3.5, 95, -4, "Gopalpura coaching tower facade & balcony closeup"),
    ("cu03_wtp_plaza", "closeup", 2175, 2660, 3.5, 130, -5, "WTP / GT glass mall frontage closeup"),
    ("cu04_kothi_gate", "closeup", 2550, 2240, 3.0, 210, -6, "Malviya Nagar kothi compound & plinth closeup"),
    ("cu05_road_kerb", "closeup", 1785, 2920, 2.6, 10, -12, "Road slab terrain contact & kerb alignment closeup"),
    ("cu06_sector_balcony", "closeup", 2210, 3060, 3.4, 240, -4, "Sector 3 apartment balconies & chhajja closeup"),
    ("cu07_industrial_shed", "closeup", 2590, 3010, 3.6, 170, -6, "Industrial workshop GI roof & apron closeup"),
    ("cu08_temple_shrine", "closeup", 1845, 2590, 3.0, 50, -6, "Kali Mata Mandir quarter sandstone detail"),
    ("cu09_jln_boulevard", "closeup", 2190, 2300, 3.2, 180, -6, "JLN Marg trees, lights & carriageway closeup"),
    ("cu10_south_gateway", "closeup", 1800, 3420, 3.2, 15, -6, "Tonk Rd South bus shelter & streetlife closeup"),

    # --- 4 OUTSIDE-RECT SKYLINES (skyline) ---
    ("sky01_from_north", "skyline", 2180, 1860, 48, 180, -16, "Outside-rect skyline looking South into z24"),
    ("sky02_from_west", "skyline", 1460, 2750, 46, 90, -15, "Outside-rect skyline looking East across Gopalpura"),
    ("sky03_from_south", "skyline", 2200, 3740, 48, 0, -16, "Outside-rect skyline looking North across Malviya Nagar"),
    ("sky04_from_east", "skyline", 2940, 2750, 46, 270, -15, "Outside-rect skyline looking West from Industrial East"),

    # --- 12 IN-SITU PART-4 DEBT VERIFICATION CAMERAS (debt: kitchen_bath, market, micro_details) ---
    ("d01_market_c14_15", "debt", 1790, 2150, 3.0, 45, -10, "Part-4 debt: market carts & chai stalls c14_15"),
    ("d02_market_c14_16", "debt", 1770, 2610, 3.0, 120, -10, "Part-4 debt: Gopalpura market carts c14_16"),
    ("d03_market_c15_16", "debt", 2190, 2630, 3.0, 200, -10, "Part-4 debt: GT bazaar kiosks & stalls c15_16"),
    ("d04_market_c16_16", "debt", 2620, 2650, 3.0, 280, -10, "Part-4 debt: Malviya East bazaar c16_16"),
    ("d05_kitchen_c14_15", "debt", 1830, 2240, 2.8, 80, -12, "Part-4 debt: kitchen_bath dhaba/chai station c14_15"),
    ("d06_kitchen_c15_15", "debt", 2150, 2210, 2.8, 160, -12, "Part-4 debt: kitchen_bath matka & dispenser c15_15"),
    ("d07_kitchen_c15_17", "debt", 2240, 3020, 2.8, 220, -12, "Part-4 debt: kitchen_bath bhatti & kettle c15_17"),
    ("d08_kitchen_c16_17", "debt", 2560, 3040, 2.8, 300, -12, "Part-4 debt: kitchen_bath canteen station c16_17"),
    ("d09_micro_c14_17", "debt", 1790, 2980, 2.8, 35, -12, "Part-4 debt: micro_details utility & drain c14_17"),
    ("d10_micro_c15_18", "debt", 2190, 3400, 2.8, 140, -12, "Part-4 debt: micro_details meter bank & bollard c15_18"),
    ("d11_micro_c16_15", "debt", 2580, 2260, 2.8, 250, -12, "Part-4 debt: micro_details gali fixtures c16_15"),
    ("d12_micro_c16_18", "debt", 2600, 3440, 2.8, 330, -12, "Part-4 debt: micro_details manhole & conduit c16_18"),

    # --- 6 EXTRA ANGLES (extra) ---
    ("x01_high_nw", "extra", 1720, 2150, 38, 135, -24, "Aerial oblique Gopalpura NW"),
    ("x02_high_ne", "extra", 2650, 2180, 38, 225, -24, "Aerial oblique Malviya NE"),
    ("x03_high_sw", "extra", 1750, 3460, 38, 45, -24, "Aerial oblique Tonk Rd SW"),
    ("x04_high_se", "extra", 2660, 3460, 38, 315, -24, "Aerial oblique Industrial SE"),
    ("x05_jln_mid", "extra", 2180, 2700, 14, 0, -10, "JLN Marg looking North toward hospital"),
    ("x06_tonk_mid", "extra", 1780, 2780, 14, 180, -10, "Tonk Rd looking South toward Ridhi Sidhi"),
]

TOD_HOURS = {"day": "10", "golden": "17.5", "night": "21.5"}


def launch_browser(p):
    return p.chromium.launch(
        headless=True,
        args=[
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
            "--ignore-gpu-blocklist",
            "--host-resolver-rules=MAP jaipur.local 127.0.0.1",
        ],
    )


def wait_settled(page, min_wait=2.0, max_wait=26.0, require_no_title=True):
    t0 = time.time()
    stable_ticks = 0
    last_tris = -1
    while time.time() - t0 < max_wait:
        time.sleep(0.8)
        try:
            snap = page.evaluate("""() => {
                const p2 = window.__PART2_DEBUG || {};
                const eng = window.__ENGINE_STATS || {};
                const loading = !!document.querySelector(".jw-title");
                const hasSky = !!(window.__jwSky && window.__jwSky.setCameraPos);
                const busy = Boolean(
                    eng.queued || eng.inFlight || eng.uploadQueueDepth ||
                    p2.uploadQueueDepth || p2.pendingBuilds || p2.workerQueue
                );
                const tris = eng.triangles || 0;
                return { loading, hasSky, busy, tris };
            }""")
        except Exception:
            continue
        elapsed = time.time() - t0
        if require_no_title and snap["loading"]:
            stable_ticks = 0
            continue
        if not snap["hasSky"]:
            stable_ticks = 0
            continue
        if elapsed < min_wait:
            last_tris = snap["tris"]
            continue
        if not snap["busy"] and snap["tris"] > 2000 and abs(snap["tris"] - last_tris) < max(5000, last_tris * 0.04):
            stable_ticks += 1
            if stable_ticks >= 2:
                return snap
        else:
            stable_ticks = 0
        last_tris = snap["tris"]
    return {"timeout": True, "tris": last_tris}


def cdp_shot(cdp, fpath):
    import base64
    res = cdp.send("Page.captureScreenshot", {"format": "png", "fromSurface": True})
    fpath.write_bytes(base64.b64decode(res["data"]))


def main():
    import sys
    sys.path.insert(0, str(Path("/tmp/Jaipur-Wednesday/tools/part2")))
    from qa_zones import Heightfield

    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="before_key")
    ap.add_argument("--tods", default="day")
    ap.add_argument("--out", default="research/qa/part5-w19/before")
    ap.add_argument("--port", type=int, default=3190)
    ap.add_argument("--rd", type=int, default=340)
    ap.add_argument("--wait", type=float, default=2.2)
    ap.add_argument("--f4", action="store_true")
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    hf, warn = Heightfield.load()
    if hf is None:
        raise RuntimeError(f"Heightfield failed: {warn}")

    wanted_sets = set(args.set.split(","))
    tods = [t.strip() for t in args.tods.split(",") if t.strip()]
    cams = [c for c in CAMERAS if "all" in wanted_sets or c[1] in wanted_sets]
    if args.offset:
        cams = cams[args.offset:]
    if args.limit:
        cams = cams[:args.limit]
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    jobs = []
    for c in cams:
        for tod in tods:
            suffix = "_f4" if args.f4 else ""
            fname = f"{c[0]}_{tod}{suffix}.png"
            fpath = out_dir / fname
            if args.skip_existing and fpath.exists() and fpath.stat().st_size > 15000:
                continue
            jobs.append((c, tod, fpath))

    print(f"Capturing {len(jobs)} frames -> {out_dir} (port={args.port}, rd={args.rd}, f4={args.f4})", flush=True)
    if not jobs:
        return

    with sync_playwright() as p:
        browser = launch_browser(p)
        page = browser.new_page(viewport={"width": 960, "height": 540})
        cdp = page.context.new_cdp_session(page)

        c0, tod0, _ = jobs[0]
        _, _, x0, z0, agl0, hdg0, pitch0, _ = c0
        y0 = round(hf.heightAt(x0, z0) + agl0, 2)
        hr0 = TOD_HOURS[tod0]
        boot_url = (
            f"http://jaipur.local:{args.port}/"
            f"?pos={x0},{z0}&alt={y0}&heading={hdg0}&pitch={pitch0}"
            f"&t={hr0}&tier=low&rd={args.rd}&auto=1&pr=1"
        )
        print(f"  Booting engine at {c0[0]} (y={y0}m)...", flush=True)
        page.goto(boot_url, wait_until="domcontentloaded", timeout=45000)
        page.wait_for_selector("canvas", timeout=30000)
        boot_snap = wait_settled(page, min_wait=4.0, max_wait=40.0, require_no_title=True)
        print(f"  Boot settled: {boot_snap}", flush=True)
        try:
            page.keyboard.press("h")
            time.sleep(0.5)
            if args.f4:
                page.keyboard.press("F4")
                time.sleep(1.2)
        except Exception:
            pass

        prev_cid = None
        for idx, (c, tod, fpath) in enumerate(jobs, 1):
            cid, stag, x, z, agl, hdg, pitch, desc = c
            y = round(hf.heightAt(x, z) + agl, 2)
            hr = TOD_HOURS[tod]
            t0 = time.time()
            try:
                page.evaluate(
                    "([x, y, z, hdg, pitch, hr]) => { "
                    "window.__jwSky.setTime(hr); "
                    "window.__jwSky.setCameraPos(x, y, z, hdg, pitch); }",
                    [x, y, z, hdg, pitch, hr],
                )
                same_cam = (cid == prev_cid)
                if same_cam:
                    time.sleep(1.8)
                    snap = {"same_cam": True}
                else:
                    snap = wait_settled(page, min_wait=args.wait, max_wait=20.0, require_no_title=True)
                    time.sleep(0.6)
                cdp_shot(cdp, fpath)
                dt = time.time() - t0
                print(f"  [{idx}/{len(jobs)}] {fpath.name} (y={y:.1f}m, {dt:.1f}s, {fpath.stat().st_size//1024}KB, tris={snap.get('tris', 'same')})", flush=True)
                prev_cid = cid
            except Exception as e:
                print(f"  [{idx}/{len(jobs)}] ERROR {fpath.name}: {e}", flush=True)

        browser.close()


if __name__ == "__main__":
    main()
