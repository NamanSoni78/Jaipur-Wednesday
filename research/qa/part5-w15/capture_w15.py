#!/usr/bin/env python3
"""Part 5 W15 Playwright capture harness — fast single-browser-per-chunk-group with
strict streaming settle (never captures empty unstreamed chunks), ToD-batched per camera,
and CDP Page.captureScreenshot."""
import base64, hashlib, json, math, os, re, struct, sys, time
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright

ROOT = Path("/tmp/jw15")
HM_RAW = (ROOT / "public/world/heightmap.bin").read_bytes()

def elev(x: float, z: float) -> float:
    fx = ((x + 4000.0) * 1023.0) / 8000.0
    fz = ((z + 4000.0) * 1023.0) / 8000.0
    i = max(0, min(1022, math.floor(fx)))
    j = max(0, min(1022, math.floor(fz)))
    u = max(0.0, min(1.0, fx - i))
    v = max(0.0, min(1.0, fz - j))
    def at(ii, jj):
        off = 2 * (1024 * jj + ii)
        return struct.unpack_from("<H", HM_RAW, off)[0] * 0.01
    return ((1 - u) * at(i, j) + u * at(i + 1, j)) * (1 - v) + ((1 - u) * at(i, j + 1) + u * at(i + 1, j + 1)) * v

# [id, category, chunk, x, z, dy, heading, pitch, beforePair]
CAMERAS = [
    # 5 HERO LANDMARK VIEWS
    ("lm_chandpol_gate_west", "landmark", "c10_13", 312.0, 1554.5, 4.2, 90, 4, True),
    ("lm_chandpol_gate_east", "landmark", "c10_13", 362.0, 1555.0, 4.2, 270, 4, True),
    ("lm_choti_chaupar", "landmark", "c11_14", 545.0, 1690.0, 5.5, 90, -5, True),
    ("lm_iswari_lat", "landmark", "c11_14", 748.0, 1638.0, 6.0, 62, 16, True),
    ("lm_ishwar_chhatri", "landmark", "c11_12", 704.0, 1171.0, 4.0, 90, 3, True),

    # 10 STREET-LEVEL VIEWS (across all 8 chunks)
    ("st_chandpole_bazaar_w", "street", "c10_13", 385.0, 1565.0, 3.2, 100, -2, True),
    ("st_chandpole_bazaar_e", "street", "c11_14", 510.0, 1685.0, 3.2, 98, -2, False),
    ("st_purani_basti_lane", "street", "c10_12", 352.0, 1188.0, 2.8, 15, -2, True),
    ("st_gangauri_bazaar", "street", "c11_13", 696.0, 1245.0, 3.2, 178, -2, False),
    ("st_nahargarh_road", "street", "c10_13", 102.6, 1455.3, 3.2, 189, -2, False),
    ("st_topkhana_desh", "street", "c10_14", 190.0, 1645.0, 3.2, 187, -2, False),
    ("st_kishanpole_link", "street", "c11_14", 578.5, 1805.0, 3.5, 188, -3, False),
    ("st_brahmpuri_shrine", "street", "c11_11", 412.0, 695.0, 3.0, 325, -2, False),
    ("st_kachhi_basti_slope", "street", "c10_11", 165.0, 718.0, 3.5, 310, -4, True),
    ("st_jai_niwas_west_rd", "street", "c11_12", 620.0, 1060.0, 3.2, 130, -2, False),

    # 4 INTERSECTIONS
    ("ix_chandpol_chowk", "intersection", "c10_13", 318.0, 1522.0, 5.0, 155, -8, False),
    ("ix_choti_chaupar_4way", "intersection", "c11_14", 568.8, 1722.0, 6.5, 0, -10, False),
    ("ix_gangauri_choti", "intersection", "c11_13", 572.0, 1585.0, 4.5, 180, -6, False),
    ("ix_purani_basti_sq", "intersection", "c10_12", 260.0, 1080.0, 4.5, 95, -6, False),

    # 4 ROOFTOPS / TERRACES
    ("rf_chandpole_roofs", "rooftop", "c10_13", 345.0, 1585.0, 14.5, 75, -14, False),
    ("rf_purani_basti_haveli", "rooftop", "c10_12", 320.0, 1140.0, 14.0, 135, -12, False),
    ("rf_sargasuli_parapet", "rooftop", "c11_14", 760.0, 1615.0, 22.0, 240, -16, False),
    ("rf_jai_niwas_terrace", "rooftop", "c11_12", 680.0, 1150.0, 13.0, 110, -12, False),

    # 3 TERRITORY-EDGE SKYLINES LOOKING IN
    ("sk_edge_west_in", "skyline_in", "c10_13", 18.0, 1560.0, 22.0, 90, -10, True),
    ("sk_edge_north_foothill", "skyline_in", "c10_11", 220.0, 430.0, 32.0, 155, -14, False),
    ("sk_edge_south_in", "skyline_in", "c11_14", 560.0, 1985.0, 22.0, 0, -10, False),

    # 3 OUTSIDE-RECT SKYLINES LOOKING INTO Z20
    ("sk_out_west", "skyline_out", "outside_w", -55.0, 1555.0, 26.0, 90, -11, False),
    ("sk_out_south", "skyline_out", "outside_s", 568.0, 2065.0, 26.0, 0, -11, False),
    ("sk_out_east", "skyline_out", "outside_e", 855.0, 1620.0, 28.0, 270, -12, False),

    # 4 GROUND-LEVEL CLOSEUPS
    ("gr_worst_c10_14_75", "ground", "c10_14", 362.0, 1710.0, 1.8, 30, -22, True),
    ("gr_worst_c11_12_138", "ground", "c11_12", 554.0, 974.0, 1.8, 45, -22, False),
    ("gr_kerb_chandpole", "ground", "c10_13", 348.0, 1558.0, 1.5, 95, -24, False),
    ("gr_wall_base_seam", "ground", "c11_13", 468.0, 1332.0, 1.6, 260, -18, False),

    # 3 WATER / GARDEN / COURTYARD VIEWS
    ("wg_choti_fountain", "water_garden", "c11_14", 559.0, 1689.7, 2.8, 90, -14, False),
    ("wg_chhatri_garden", "water_garden", "c11_12", 735.0, 1171.3, 3.0, 270, -6, False),
    ("wg_jai_niwas_court", "water_garden", "c11_12", 710.0, 1145.0, 3.2, 165, -8, False),

    # 10 MICRO_DETAILS CLOSEUPS (w13 debt duty)
    ("md_01_bazaar_entrance", "micro_details", "c10_13", 342.0, 1548.0, 2.0, 0, -8, False),
    ("md_02_electric_meter", "micro_details", "c10_13", 374.0, 1560.0, 1.9, 180, -8, False),
    ("md_03_gali_utility", "micro_details", "c10_12", 350.0, 1182.0, 1.9, 90, -10, False),
    ("md_04_downpipe_base", "micro_details", "c11_13", 464.0, 1340.0, 1.6, 90, -16, False),
    ("md_05_pavement_drain", "micro_details", "c11_14", 555.0, 1705.0, 1.5, 110, -22, False),
    ("md_06_leaking_ac", "micro_details", "c10_14", 188.0, 1635.0, 2.2, 270, -5, False),
    ("md_07_damp_moss_wall", "micro_details", "c11_12", 715.0, 1165.0, 1.6, 90, -14, False),
    ("md_08_stairwell_wear", "micro_details", "c10_13", 322.0, 1562.0, 2.0, 180, -10, False),
    ("md_09_jugaad_electric", "micro_details", "c11_14", 580.0, 1680.0, 2.1, 270, -6, False),
    ("md_10_rooftop_clutter", "micro_details", "c11_13", 520.0, 1420.0, 10.5, 45, -14, False),

    # 4 MARKET & KITCHEN_BATH IN-SITU CLOSEUPS (w15 & w10 debt duties)
    ("mk_chandpole_veg_fruit", "market", "c10_13", 365.0, 1558.0, 2.2, 85, -10, False),
    ("mk_choti_chai_sweets", "market", "c11_14", 556.0, 1696.0, 2.2, 120, -10, False),
    ("kb_dhaba_basin_balti", "kitchen_bath", "c10_13", 358.0, 1546.0, 2.0, 355, -12, False),
    ("kb_purani_courtyard_tap", "kitchen_bath", "c10_12", 354.0, 1186.0, 1.9, 270, -12, False),

    # 4 LIGHTING / SIGNAGE / NIGHT LIFE CLOSEUPS
    ("lt_chandpole_signage", "lighting_signage", "c10_13", 355.0, 1554.0, 2.8, 160, 4, False),
    ("lt_choti_lamp_pool", "lighting_signage", "c11_14", 562.0, 1680.0, 3.2, 145, -10, False),
    ("lt_bazaar_window_wall", "lighting_signage", "c11_14", 535.0, 1690.0, 4.0, 10, 6, False),
    ("lt_gangauri_power_lines", "lighting_signage", "c11_13", 692.0, 1265.0, 5.2, 175, 8, False),
]

HOURS = {"day": 10, "golden": 17.5, "night": 21.5}

def build_shot(cam, period, rd=420, tier="low"):
    cid, cat, chunk, x, z, dy, heading, pitch, bp = cam
    alt = round(elev(x, z) + dy, 2)
    t = HOURS[period]
    params = {
        "auto": 1, "pos": f"{x},{z}", "alt": alt, "heading": heading, "pitch": pitch,
        "tier": tier, "t": t, "pr": 1, "rd": rd, "doy": 80, "lunar": 0.5,
    }
    return {
        "name": f"{cid}_{period}", "id": cid, "category": cat, "chunk": chunk,
        "period": period, "beforePair": bp, "x": x, "z": z, "alt": alt,
        "heading": heading, "pitch": pitch, "t": t, "qs": "/?" + urlencode(params),
    }

def wait_settle(page, max_s=45):
    t0 = time.time()
    key = ""
    stable = 0
    last_st = {}
    while time.time() - t0 < max_s:
        page.wait_for_timeout(600)
        state = page.evaluate("""() => ({
            st: window.__ENGINE_STATS || null,
            p: window.__PART2_DEBUG || null,
            title: !!document.querySelector('.jw-title')
        })""")
        st = state.get("st")
        p = state.get("p") or {}
        if not st:
            continue
        last_st = {"st": st, "p": p}
        cnt = (st.get("chunksR1") or 0) + (st.get("chunksR2") or 0) + (st.get("chunksR3") or 0)
        cur = f"{cnt},{p.get('chunksLoaded')},{p.get('activeBatchedMeshes')},{p.get('uploadQueueDepth')},{st.get('uploadQueueDepth')}"
        if cur == key:
            stable += 1
        else:
            key = cur
            stable = 0
        if (not state.get("title")
            and (st.get("triangles") or 0) >= 15000
            and (p.get("activeBatchedMeshes") or 0) >= 6
            and not st.get("queued") and not p.get("uploadQueueDepth")
            and (p.get("chunksLoaded") or 0) >= max(1, cnt)
            and (p.get("pendingBuilds") or 0) == 0
            and stable >= 2 and not st.get("inFlight") and not st.get("uploadQueueDepth")):
            return "settled", last_st
    return "timeout", last_st

def main():
    base = os.environ.get("BASE", "http://localhost:3015")
    out = Path(os.environ.get("OUT", "/dev/shm/jw15_captures/after"))
    mode = os.environ.get("SET", "full")
    pick = re.compile(os.environ["PICK"]) if os.environ.get("PICK") else None
    chunk_filter = os.environ.get("CHUNK")
    w = int(os.environ.get("WIDTH", "640"))
    h = int(os.environ.get("HEIGHT", "360"))
    wait_s = int(os.environ.get("WAIT", "50"))
    rd = int(os.environ.get("RD", "420"))
    tier = os.environ.get("TIER", "low")
    force = os.environ.get("FORCE") == "1"
    f4 = os.environ.get("F4") == "1"

    shots = []
    if mode == "before":
        pairs = [c for c in CAMERAS if c[8]]
        tods = ["day", "night", "golden", "day", "golden", "night", "day", "day", "golden", "day"]
        shots = [build_shot(c, tods[i % len(tods)], rd, tier) for i, c in enumerate(pairs)]
    elif mode in ("day", "golden", "night"):
        shots = [build_shot(c, mode, rd, tier) for c in CAMERAS]
    else:
        for p in ("day", "golden", "night"):
            for c in CAMERAS:
                shots.append(build_shot(c, p, rd, tier))
    if pick:
        shots = [s for s in shots if pick.search(s["name"])]
    if chunk_filter:
        shots = [s for s in shots if s["chunk"] == chunk_filter]

    out.mkdir(parents=True, exist_ok=True)
    todo = []
    cached = 0
    for s in shots:
        if not force and (out / f"{s['name']}.png").exists() and (out / f"{s['name']}.json").exists():
            cached += 1
        else:
            todo.append(s)

    groups = defaultdict(list)
    for s in todo:
        groups[s["chunk"]].append(s)
    for ck in groups:
        groups[ck].sort(key=lambda s: (s["id"], s["period"]))

    args = [
        "--disable-background-timer-throttling", "--disable-dev-shm-usage",
        "--disable-gpu-shader-disk-cache",
        "--enable-webgl", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
    ]
    ok = cached
    fail = 0
    done_n = cached
    total_n = len(shots)

    with sync_playwright() as pw:
        for ck, grp in sorted(groups.items()):
            first = grp[0]
            print(f"=== Chunk group {ck}: {len(grp)} shots (booting at {first['name']}) ===", flush=True)
            browser = pw.chromium.launch(headless=True, args=args)
            try:
                ctx = browser.new_context(viewport={"width": w, "height": h})
                page = ctx.new_page()
                errors = []
                page.add_init_script("""() => {
                    let seed = 0x4a575021;
                    Math.random = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
                }""")
                page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)[:300]))
                page.on("console", lambda m: errors.append(m.text[:300]) if m.type == "error" else None)
                page.goto(base + first["qs"], wait_until="domcontentloaded", timeout=45000)
                page.add_style_tag(content=".jw-root>:not(canvas):not(.jw-grade),nextjs-portal{visibility:hidden!important}")
                cdp = ctx.new_cdp_session(page)
                if f4:
                    page.keyboard.press("F4")

                prev_id = None
                for j, s in enumerate(grp):
                    t0 = time.time()
                    if j > 0:
                        page.evaluate(
                            "([x,y,z,h,p,t]) => { window.__jwSky?.setTime(t); window.__jwSky?.setCameraPos(x,y,z,h,p); }",
                            [s["x"], s["alt"], s["z"], s["heading"], s["pitch"], s["t"]],
                        )
                        if s["id"] == prev_id:
                            page.wait_for_timeout(350)
                            status, last_st = "settled", last_st_prev
                        else:
                            page.wait_for_timeout(500)
                            status, last_st = wait_settle(page, max_s=25)
                    else:
                        status, last_st = wait_settle(page, max_s=wait_s)
                    prev_id = s["id"]
                    last_st_prev = last_st
                    page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                    res = cdp.send("Page.captureScreenshot", {"format": "png"})
                    png = base64.b64decode(res["data"])
                    (out / f"{s['name']}.png").write_bytes(png)
                    sha = hashlib.sha256(png).hexdigest()
                    elapsed = round(time.time() - t0, 1)
                    st_now = last_st.get("st", {}) if last_st else {}
                    p_now = last_st.get("p", {}) if last_st else {}
                    meta = {
                        **s, "status": status, "elapsedSec": elapsed, "sha256": sha,
                        "triangles": st_now.get("triangles", 0),
                        "drawCalls": st_now.get("drawCalls", 0),
                        "placements": p_now.get("placements", 0),
                        "chunksLoaded": p_now.get("chunksLoaded", 0),
                        "errorCount": len(errors), "errors": errors[:5],
                    }
                    (out / f"{s['name']}.json").write_text(json.dumps(meta))
                    done_n += 1
                    print(f"[{done_n}/{total_n}] {s['name']} {status} {elapsed}s tris={meta['triangles']} errs={len(errors)}", flush=True)
                    if status == "settled" and len(errors) == 0:
                        ok += 1
                    else:
                        fail += 1
            except Exception as e:
                fail += len(grp)
                print(f"CRASH in group {ck}: {str(e)[:200]}", flush=True)
            finally:
                browser.close()
    print(f"DONE: total={total_n} ok={ok} fail={fail}", flush=True)

if __name__ == "__main__":
    main()
