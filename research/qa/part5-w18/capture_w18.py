#!/usr/bin/env python3
"""Playwright SwiftShader WebGL capture runner for Part 5 W18 (z23).
Uses CDP Page.captureScreenshot (no Playwright font/animation stall), hides HUD
DOM overlays for unobstructed 3D frames, verifies camera position & chunk settle,
and recycles browser pages every 10 poses to keep SwiftShader fast."""
import argparse
import base64
import io
import json
import os
import sys
import time
from PIL import Image
from playwright.sync_api import sync_playwright

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, os.path.dirname(__file__))
from grade_z23 import Heightfield

BASE_URL = "http://127.0.0.1:3018/"

# 10 BEFORE/AFTER matched pairs (same camera, V0.21 baseline vs rebuilt)
BEFORE_AFTER_POSES = [
    {"id": "p01_albert_hall", "cat": "landmark", "x": 1195.0, "z": 2962.0, "agl": 2.4, "heading": 195, "pitch": -4, "tods": [10.0, 17.5, 21.5], "note": "Albert Hall Museum front plaza"},
    {"id": "p02_sanganeri_gate", "cat": "landmark", "x": 1496.1, "z": 2402.0, "agl": 2.2, "heading": 0, "pitch": -3, "tods": [10.0, 17.5, 21.5], "note": "Sanganeri Gate south approach"},
    {"id": "p03_ajmeri_gate", "cat": "landmark", "x": 712.9, "z": 2552.0, "agl": 2.2, "heading": 0, "pitch": -3, "tods": [10.0, 17.5, 21.5], "note": "Ajmeri Gate south approach"},
    {"id": "p04_johari_bazaar", "cat": "street", "x": 1344.7, "z": 2212.0, "agl": 1.8, "heading": 0, "pitch": -2, "tods": [10.0, 17.5, 21.5], "note": "Johari Bazaar Pink City spine"},
    {"id": "p05_bapu_bazaar", "cat": "street", "x": 920.0, "z": 2192.0, "agl": 1.8, "heading": 90, "pitch": -2, "tods": [10.0, 17.5, 21.5], "note": "Bapu Bazaar textile corridor"},
    {"id": "p06_chaura_rasta", "cat": "street", "x": 674.9, "z": 2075.0, "agl": 1.8, "heading": 0, "pitch": -2, "tods": [10.0, 17.5, 21.5], "note": "Chaura Rasta approaching New Gate"},
    {"id": "p07_kishanpole", "cat": "street", "x": 282.5, "z": 2210.0, "agl": 1.8, "heading": 0, "pitch": -2, "tods": [10.0, 17.5, 21.5], "note": "Kishanpole Bazaar spine"},
    {"id": "p08_mi_road", "cat": "street", "x": 462.0, "z": 3019.2, "agl": 2.0, "heading": 90, "pitch": -3, "tods": [10.0, 17.5, 21.5], "note": "MI Road commercial boulevard"},
    {"id": "p09_worst_buried_c12_18", "cat": "ground", "x": 1084.8, "z": 3538.0, "agl": 2.4, "heading": 180, "pitch": -14, "tods": [10.0, 17.5, 21.5], "note": "c12_18 deepest buried road slab fix"},
    {"id": "p10_worst_float_c11_16", "cat": "ground", "x": 433.7, "z": 2400.0, "agl": 2.4, "heading": 180, "pitch": -14, "tods": [10.0, 17.5, 21.5], "note": "c11_16 highest floating road slab fix"},
]

EXTRA_GRID_POSES = [
    {"id": "p11_new_gate", "cat": "landmark", "x": 674.9, "z": 2046.0, "agl": 2.2, "heading": 0, "pitch": -3, "tods": [10.0, 17.5, 21.5], "note": "New Gate & Chaura Rasta entry"},
    {"id": "p12_ghat_gate", "cat": "landmark", "x": 812.6, "z": 2444.0, "agl": 2.2, "heading": 0, "pitch": -3, "tods": [10.0, 17.5, 21.5], "note": "Ghat Gate southern wall crossing"},
    {"id": "p13_johari_south", "cat": "street", "x": 1344.7, "z": 2295.0, "agl": 1.8, "heading": 0, "pitch": -2, "tods": [10.0, 17.5, 21.5], "note": "Johari Bazaar southern verandah"},
    {"id": "p14_bapu_mid", "cat": "street", "x": 968.0, "z": 2192.0, "agl": 1.8, "heading": 270, "pitch": -2, "tods": [10.0, 17.5, 21.5], "note": "Bapu Bazaar looking west"},
    {"id": "p15_mi_road_east", "cat": "street", "x": 510.0, "z": 3019.2, "agl": 2.0, "heading": 270, "pitch": -3, "tods": [10.0, 17.5, 21.5], "note": "MI Road looking west"},
    {"id": "p16_ram_niwas_gardens", "cat": "water_garden", "x": 1150.0, "z": 2920.0, "agl": 2.0, "heading": 150, "pitch": -4, "tods": [10.0, 17.5, 21.5], "note": "Ram Niwas Gardens approach to Albert Hall"},
    {"id": "p17_zoo_yard", "cat": "water_garden", "x": 1320.0, "z": 2880.0, "agl": 2.2, "heading": 230, "pitch": -5, "tods": [10.0, 17.5, 21.5], "note": "Jaipur Zoo & Ram Niwas east gardens"},
    {"id": "p18_sanganeri_chowk", "cat": "intersection", "x": 1465.0, "z": 2375.0, "agl": 2.5, "heading": 90, "pitch": -6, "tods": [10.0, 17.5, 21.5], "note": "Sanganeri Gate & MI Road intersection"},
    {"id": "p19_ajmeri_chowk", "cat": "intersection", "x": 745.0, "z": 2525.0, "agl": 2.5, "heading": 270, "pitch": -6, "tods": [10.0, 17.5, 21.5], "note": "Ajmeri Gate & MI Road intersection"},
    {"id": "p20_johari_bapu_jct", "cat": "intersection", "x": 1315.0, "z": 2192.0, "agl": 2.2, "heading": 65, "pitch": -5, "tods": [10.0, 17.5, 21.5], "note": "Johari-Bapu Bazaar junction"},
    {"id": "p21_rooftop_johari", "cat": "rooftop", "x": 1330.0, "z": 2230.0, "agl": 14.0, "heading": 15, "pitch": -16, "tods": [10.0, 17.5, 21.5], "note": "Rooftop terrace over Johari Bazaar"},
    {"id": "p22_rooftop_bapu", "cat": "rooftop", "x": 940.0, "z": 2170.0, "agl": 14.0, "heading": 135, "pitch": -16, "tods": [10.0, 17.5, 21.5], "note": "Rooftop terrace over Bapu Bazaar"},
    {"id": "p23_rooftop_albert", "cat": "rooftop", "x": 1220.0, "z": 2925.0, "agl": 18.0, "heading": 210, "pitch": -18, "tods": [10.0, 17.5, 21.5], "note": "Elevated terrace over Albert Hall & Ram Niwas"},
    {"id": "p24_ground_johari_kerb", "cat": "ground", "x": 1339.5, "z": 2180.0, "agl": 0.9, "heading": 12, "pitch": -18, "tods": [10.0, 17.5, 21.5], "note": "Ground-level kerb & arcade contact Johari"},
    {"id": "p25_ground_albert_plaza", "cat": "ground", "x": 1185.0, "z": 2975.0, "agl": 0.9, "heading": 185, "pitch": -16, "tods": [10.0, 17.5, 21.5], "note": "Ground-level Kota paving & plinth Albert Hall"},
    {"id": "p26_kishanpole_north", "cat": "street", "x": 282.5, "z": 2140.0, "agl": 1.8, "heading": 180, "pitch": -2, "tods": [10.0, 17.5, 21.5], "note": "Kishanpole Bazaar looking south"},
]

SKYLINE_POSES = [
    {"id": "s01_skyline_north", "cat": "skyline", "x": 950.0, "z": 1920.0, "agl": 32.0, "heading": 180, "pitch": -14, "tods": [10.0, 17.5, 21.5], "note": "Skyline from north of z23 looking south into bazaars"},
    {"id": "s02_skyline_east", "cat": "skyline", "x": 1680.0, "z": 2550.0, "agl": 34.0, "heading": 265, "pitch": -14, "tods": [10.0, 17.5, 21.5], "note": "Skyline from east of z23 looking west across Sanganeri & Albert Hall"},
    {"id": "s03_skyline_south", "cat": "skyline", "x": 1050.0, "z": 3680.0, "agl": 34.0, "heading": 0, "pitch": -14, "tods": [10.0, 17.5, 21.5], "note": "Skyline from south of z23 looking north across Ram Niwas"},
]

DETAIL_CLOSEUPS = [
    {"id": "d01_wall_base_contact", "cat": "detail", "x": 1337.0, "z": 2195.0, "agl": 1.1, "heading": 75, "pitch": -15, "tods": [10.0], "note": "Wall-base contact on Johari arcade"},
    {"id": "d02_kerb_road_seam", "cat": "detail", "x": 1341.0, "z": 2170.0, "agl": 0.7, "heading": 15, "pitch": -22, "tods": [10.0], "note": "Kerb and road slab seam"},
    {"id": "d03_ground_material_kota", "cat": "detail", "x": 1188.0, "z": 2982.0, "agl": 1.1, "heading": 190, "pitch": -28, "tods": [17.5], "note": "Kota stone plaza paving material"},
    {"id": "d04_shopfront_signage", "cat": "detail", "x": 1342.0, "z": 2188.0, "agl": 2.2, "heading": 80, "pitch": 5, "tods": [10.0, 21.5], "note": "Bazaar shopfront signage fascia day & night"},
    {"id": "d05_night_window_wall", "cat": "detail", "x": 1340.0, "z": 2205.0, "agl": 3.5, "heading": 275, "pitch": 8, "tods": [21.5], "note": "Night glowing jharokha window wall"},
    {"id": "d06_street_light_pool", "cat": "detail", "x": 1344.7, "z": 2190.0, "agl": 2.4, "heading": 0, "pitch": -14, "tods": [21.5], "note": "Night heritage lamp & festoon light pool"},
    {"id": "d07_overhead_festoon_lines", "cat": "detail", "x": 935.0, "z": 2192.0, "agl": 2.8, "heading": 90, "pitch": 16, "tods": [17.5, 21.5], "note": "Overhead festoon lines across Bapu Bazaar"},
    {"id": "d08_market_goods_display", "cat": "detail", "x": 946.0, "z": 2188.0, "agl": 1.4, "heading": 165, "pitch": -12, "tods": [10.0, 17.5], "note": "Jeweller & textile stall goods closeup"},
    {"id": "d09_rooftop_life", "cat": "detail", "x": 1358.0, "z": 2185.0, "agl": 11.5, "heading": 260, "pitch": -14, "tods": [17.5], "note": "Rooftop parapet, tanks & chhatri life"},
    {"id": "d10_retaining_wall_slope", "cat": "detail", "x": 1086.0, "z": 3544.0, "agl": 1.6, "heading": 150, "pitch": -12, "tods": [10.0, 17.5], "note": "Stepped red-sandstone retaining wall on slope"},
    {"id": "d11_gate_plinth_closeup", "cat": "detail", "x": 1496.1, "z": 2388.0, "agl": 1.8, "heading": 0, "pitch": -8, "tods": [10.0, 21.5], "note": "Sanganeri Gate sandstone plinth & arch"},
    {"id": "d12_albert_hall_dome", "cat": "detail", "x": 1185.0, "z": 2972.0, "agl": 4.0, "heading": 185, "pitch": 12, "tods": [17.5, 21.5], "note": "Albert Hall central dome & colonnade closeup"},
]

MARKET_DEBT_POSES = [
    {"id": "m01_market_johari_jeweller", "cat": "debt_market", "x": 1339.0, "z": 2162.0, "agl": 1.4, "heading": 85, "pitch": -10, "tods": [10.0, 21.5], "note": "Market debt: Johari jeweller stall"},
    {"id": "m02_market_johari_chai", "cat": "debt_market", "x": 1349.0, "z": 2175.0, "agl": 1.4, "heading": 270, "pitch": -10, "tods": [10.0, 17.5], "note": "Market debt: Johari chai & sweet cart"},
    {"id": "m03_market_johari_textile", "cat": "debt_market", "x": 1339.0, "z": 2208.0, "agl": 1.4, "heading": 90, "pitch": -10, "tods": [10.0, 21.5], "note": "Market debt: Johari fabric stall"},
    {"id": "m04_market_bapu_bangle", "cat": "debt_market", "x": 928.0, "z": 2188.0, "agl": 1.4, "heading": 175, "pitch": -10, "tods": [10.0, 17.5], "note": "Market debt: Bapu bazaar bangle & stall cluster"},
    {"id": "m05_market_bapu_mojri", "cat": "debt_market", "x": 952.0, "z": 2196.0, "agl": 1.4, "heading": 5, "pitch": -10, "tods": [10.0, 21.5], "note": "Market debt: Bapu footwear & awning stall"},
    {"id": "m06_market_bapu_cart", "cat": "debt_market", "x": 965.0, "z": 2189.0, "agl": 1.4, "heading": 180, "pitch": -10, "tods": [17.5, 21.5], "note": "Market debt: Bapu street food handcart"},
    {"id": "m07_market_chaura_books", "cat": "debt_market", "x": 670.0, "z": 2055.0, "agl": 1.4, "heading": 90, "pitch": -10, "tods": [10.0, 17.5], "note": "Market debt: Chaura Rasta stall row"},
    {"id": "m08_market_kishanpole_craft", "cat": "debt_market", "x": 278.0, "z": 2185.0, "agl": 1.4, "heading": 90, "pitch": -10, "tods": [10.0, 21.5], "note": "Market debt: Kishanpole craft bazaar stall"},
]

PART4_DEBT_POSES = [
    {"id": "q01_p4_kitchen_bath_johari", "cat": "debt_part4", "x": 1353.0, "z": 2166.0, "agl": 1.5, "heading": 265, "pitch": -12, "tods": [10.0, 17.5], "note": "Part 4 debt: kitchen_bath courtyard fixtures Johari"},
    {"id": "q02_p4_kitchen_bath_bapu", "cat": "debt_part4", "x": 938.0, "z": 2184.0, "agl": 1.5, "heading": 180, "pitch": -12, "tods": [10.0, 17.5], "note": "Part 4 debt: kitchen_bath tea-stall wash & basin Bapu"},
    {"id": "q03_p4_micro_details_johari", "cat": "debt_part4", "x": 1341.0, "z": 2182.0, "agl": 1.3, "heading": 85, "pitch": -14, "tods": [10.0, 21.5], "note": "Part 4 debt: micro_details street clutter Johari"},
    {"id": "q04_p4_micro_details_bapu", "cat": "debt_part4", "x": 958.0, "z": 2195.0, "agl": 1.3, "heading": 5, "pitch": -14, "tods": [10.0, 17.5], "note": "Part 4 debt: micro_details bazaar props Bapu"},
    {"id": "q05_p4_micro_details_chaura", "cat": "debt_part4", "x": 679.0, "z": 2065.0, "agl": 1.3, "heading": 270, "pitch": -14, "tods": [17.5, 21.5], "note": "Part 4 debt: micro_details Chaura Rasta sidewalk"},
    {"id": "q06_p4_market_cluster_mi", "cat": "debt_part4", "x": 485.0, "z": 3014.0, "agl": 1.5, "heading": 180, "pitch": -10, "tods": [10.0, 21.5], "note": "Part 4 debt: MI Road market + micro_details cluster"},
    {"id": "q07_p4_kitchen_bath_kishan", "cat": "debt_part4", "x": 287.0, "z": 2195.0, "agl": 1.5, "heading": 270, "pitch": -12, "tods": [10.0, 17.5], "note": "Part 4 debt: kitchen_bath haveli yard Kishanpole"},
    {"id": "q08_p4_micro_details_albert", "cat": "debt_part4", "x": 1192.0, "z": 2980.0, "agl": 1.3, "heading": 195, "pitch": -14, "tods": [17.5, 21.5], "note": "Part 4 debt: micro_details Albert Hall plaza"},
]

EXTRA_SHOWCASE_POSES = [
    {"id": "e01_johari_night_walk", "cat": "showcase", "x": 1344.7, "z": 2170.0, "agl": 1.8, "heading": 180, "pitch": -2, "tods": [17.5, 21.5], "note": "Johari Bazaar looking south golden & night"},
    {"id": "e02_bapu_night_walk", "cat": "showcase", "x": 945.0, "z": 2192.0, "agl": 1.8, "heading": 90, "pitch": -2, "tods": [17.5, 21.5], "note": "Bapu Bazaar festoon corridor golden & night"},
    {"id": "e03_albert_hall_east", "cat": "showcase", "x": 1222.0, "z": 2992.0, "agl": 2.6, "heading": 270, "pitch": -3, "tods": [10.0, 17.5, 21.5], "note": "Albert Hall east elevation"},
    {"id": "e04_albert_hall_west", "cat": "showcase", "x": 1146.0, "z": 2992.0, "agl": 2.6, "heading": 90, "pitch": -3, "tods": [10.0, 17.5, 21.5], "note": "Albert Hall west elevation"},
    {"id": "e05_sanganeri_north", "cat": "showcase", "x": 1496.1, "z": 2348.0, "agl": 2.2, "heading": 180, "pitch": -3, "tods": [17.5, 21.5], "note": "Sanganeri Gate from inside Walled City"},
    {"id": "e06_ajmeri_north", "cat": "showcase", "x": 712.9, "z": 2498.0, "agl": 2.2, "heading": 180, "pitch": -3, "tods": [17.5, 21.5], "note": "Ajmeri Gate from inside Walled City"},
    {"id": "e07_chaura_south", "cat": "showcase", "x": 674.9, "z": 2035.0, "agl": 1.8, "heading": 180, "pitch": -2, "tods": [17.5, 21.5], "note": "Chaura Rasta looking south golden & night"},
    {"id": "e08_mi_road_night_glow", "cat": "showcase", "x": 490.0, "z": 3019.2, "agl": 2.0, "heading": 90, "pitch": -3, "tods": [17.5, 21.5], "note": "MI Road evening & night signage glow"},
]


def tod_label(h):
    if h < 14.0:
        return "day"
    elif h < 19.5:
        return "golden"
    return "night"


def hide_hud(page):
    page.evaluate(
        """() => {
            const root = document.querySelector('.jw-root');
            if (!root) return;
            for (const el of root.children) {
                if (el.tagName !== 'CANVAS') el.style.display = 'none';
            }
        }"""
    )


def wait_settled(page, tx, tz, max_wait=30.0, min_wait=2.0):
    t0 = time.time()
    stable = 0
    while time.time() - t0 < max_wait:
        st = page.evaluate(
            """([tx, tz]) => {
                const txt = document.body.innerText || '';
                const title = txt.includes('CLICK TO ENTER') || txt.includes('STREAMING WORLD');
                const es = window.__ENGINE_STATS || {};
                const p2 = window.__PART2_STATS || es.part2 || {};
                const dx = (es.x ?? 99999) - tx;
                const dz = (es.z ?? 99999) - tz;
                return {
                    title,
                    dist: Math.hypot(dx, dz),
                    tris: es.triangles || 0,
                    queued: es.queued || 0,
                    inFlight: es.inFlight || 0,
                    upload: es.uploadQueueDepth || p2.uploadQueueDepth || 0,
                    pending: p2.pendingBuilds || 0,
                };
            }""",
            [tx, tz],
        )
        elapsed = time.time() - t0
        if (
            not st["title"]
            and st["dist"] < 15.0
            and st["tris"] > 10000
            and st["queued"] == 0
            and st["inFlight"] == 0
            and st["upload"] == 0
            and st["pending"] == 0
        ):
            stable += 1
            if stable >= 2 and elapsed >= min_wait:
                return st
        else:
            stable = 0
        time.sleep(0.5)
    return {"timeout": True}


def save_cdp_shot(cdp, page, out_path):
    last_err = None
    for attempt in range(3):
        try:
            res = cdp.send("Page.captureScreenshot", {"format": "png"})
            raw = base64.b64decode(res["data"])
            img = Image.open(io.BytesIO(raw)).convert("RGB")
            img.save(out_path, format="PNG", optimize=True)
            return
        except Exception as e:
            last_err = e
            time.sleep(1.5)
    raw = page.screenshot(timeout=45000)
    img = Image.open(io.BytesIO(raw)).convert("RGB")
    img.save(out_path, format="PNG", optimize=True)


def run_captures(poses, out_dir, only_first_tod=False, resume=True, batch_size=8):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(REPO, "public/world/manifest.json")) as f:
        man = json.load(f)
    hf = Heightfield(
        os.path.join(REPO, "public/world/heightmap.bin"),
        res=int(man["heightmap"]["res"]),
        side=float(man["sizeM"]),
    )

    work = []
    for pose in poses:
        tods = [pose["tods"][0]] if only_first_tod else pose["tods"]
        needed = []
        for h in tods:
            fname = f"{pose['id']}_{tod_label(h)}.png"
            fpath = os.path.join(out_dir, fname)
            if not (resume and os.path.exists(fpath) and os.path.getsize(fpath) > 5000):
                needed.append((h, fname, fpath))
        if needed:
            work.append((pose, needed))
        else:
            print(f"[SKIP] {pose['id']}")

    if not work:
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-webgl",
                "--ignore-gpu-blocklist",
                "--disable-dev-shm-usage",
            ],
        )

        # Process in chunks of batch_size poses per fresh page to keep SwiftShader clean & fast
        for bstart in range(0, len(work), batch_size):
            batch = work[bstart : bstart + batch_size]
            ctx = browser.new_context(viewport={"width": 640, "height": 360}, device_scale_factor=1)
            page = ctx.new_page()
            cdp = ctx.new_cdp_session(page)

            for idx_p, (pose, needed) in enumerate(batch):
                alt = round(hf.ground(pose["x"], pose["z"]) + pose["agl"], 2)
                if idx_p == 0:
                    url0 = (
                        f"{BASE_URL}?auto=1&t={needed[0][0]}&pos={pose['x']},{pose['z']}&alt={alt}"
                        f"&heading={pose['heading']}&pitch={pose['pitch']}&tier=low&rd=280&pr=0.8&ao=0"
                    )
                    page.goto(url0, wait_until="domcontentloaded", timeout=60000)
                    page.wait_for_selector("canvas", timeout=30000)
                    st = wait_settled(page, pose["x"], pose["z"], max_wait=45.0, min_wait=3.0)
                    hide_hud(page)
                    time.sleep(0.4)
                    print(f"[BOOT] {pose['id']} settled={st}", flush=True)
                else:
                    page.evaluate(
                        f"() => {{ window.__jwSky.setCameraPos({pose['x']}, {alt}, {pose['z']}, {pose['heading']}, {pose['pitch']}); window.__jwSky.setTime({needed[0][0]}); }}"
                    )
                    time.sleep(2.5)
                    st = wait_settled(page, pose["x"], pose["z"], max_wait=32.0, min_wait=4.5)
                    hide_hud(page)
                    time.sleep(0.3)

                for idx_t, (h, fname, fpath) in enumerate(needed):
                    if idx_t > 0:
                        page.evaluate(f"() => window.__jwSky.setTime({h})")
                        time.sleep(1.2)
                    save_cdp_shot(cdp, page, fpath)
                    sz_kb = os.path.getsize(fpath) / 1024.0
                    print(f"[OK] {fname} ({sz_kb:.1f} KB) alt={alt}", flush=True)

            ctx.close()

        browser.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["before", "after"], default="before")
    ap.add_argument("--subset", default="all", help="all|grid|skyline|detail|market|part4|showcase")
    ap.add_argument("--no-resume", action="store_true")
    ap.add_argument("--batch", type=int, default=6)
    ap.add_argument("--poses", default="", help="comma-separated pose IDs")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    if args.mode == "before":
        out = os.path.join(REPO, "research/qa/part5-w18/before")
        run_captures(BEFORE_AFTER_POSES, out, only_first_tod=True, resume=not args.no_resume, batch_size=args.batch)
    else:
        out = os.path.join(REPO, "research/qa/part5-w18/after")
        groups = {
            "grid": BEFORE_AFTER_POSES + EXTRA_GRID_POSES,
            "skyline": SKYLINE_POSES,
            "detail": DETAIL_CLOSEUPS,
            "market": MARKET_DEBT_POSES,
            "part4": PART4_DEBT_POSES,
            "showcase": EXTRA_SHOWCASE_POSES,
        }
        poses = []
        if args.subset == "all":
            for k in ["grid", "skyline", "detail", "market", "part4", "showcase"]:
                poses.extend(groups[k])
        else:
            poses = groups[args.subset]
        if args.poses:
            wanted = set(x.strip() for x in args.poses.split(",") if x.strip())
            poses = [po for po in poses if po["id"] in wanted]
        if args.start > 0:
            poses = poses[args.start:]
        if args.limit > 0:
            poses = poses[:args.limit]
        run_captures(poses, out, only_first_tod=False, resume=not args.no_resume, batch_size=args.batch)
