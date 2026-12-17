#!/usr/bin/env python3
"""
Part 5 Work Order 11 — Capture 150+ DISTINCT WebGL 3D frames of z16 (all 15 chunks,
day/golden/night, street/oblique/aerial) + 10 BEFORE/AFTER hero pairs, and stitch
contact sheets for full 1-to-1 native vision inspection.
"""

import http.server
import json
import math
import subprocess
import threading
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = Path("/dev/shm/jw-w11")
OUT_DIR = ROOT / "research/qa/part5-w11/captures"
BEFORE_DIR = ROOT / "research/qa/part5-w11/before_after"
SHEETS_DIR = ROOT / "research/qa/part5-w11/sheets"
BEFORE_CHUNKS_DIR = ROOT / "research/qa/part5-w11/_viewer/before_chunks"

CHUNKS = [f"c{cx}_{cz}" for cx in range(12, 17) for cz in range(9, 12)]
WORLD_MIN, CHUNK_SIZE = -4000.0, 400.0


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def log_message(self, format, *args):
        pass


def export_before_chunks():
    BEFORE_CHUNKS_DIR.mkdir(parents=True, exist_ok=True)
    for cid in CHUNKS:
        raw = subprocess.check_output(["git", "show", f"HEAD~1:public/world/part2/z16/chunks/{cid}.json"], cwd=str(ROOT))
        (BEFORE_CHUNKS_DIR / f"{cid}.json").write_bytes(raw)
    print(f"Exported {len(CHUNKS)} baseline BEFORE chunks from HEAD~1.")


def build_shot_list():
    """150 distinct AFTER shots (10 per chunk x 15 chunks) + 10 BEFORE hero comparisons."""
    shots = []
    # Find rich anchor coordinates per chunk (prefer roads / landmarks / p5w11 additions)
    for cid in CHUNKS:
        cx, cz = (int(v) for v in cid[1:].split("_"))
        x0, z0 = WORLD_MIN + cx * CHUNK_SIZE, WORLD_MIN + cz * CHUNK_SIZE
        doc = json.loads((ROOT / f"public/world/part2/z16/chunks/{cid}.json").read_text())
        ps = doc["placements"]
        roads = [p for p in ps if p["ref"].startswith("roads.")]
        p5s = [p for p in ps if p["ref"].startswith("handmade_p5w11.")]

        # Pick 4 spatially spread street anchors in this chunk
        anchors = []
        if cid == "c12_11":
            anchors.append((848.0, 438.0, 235.0, "Pondrik Park & Baradari promenade"))
        elif cid == "c14_11":
            anchors.append((1642.0, 722.0, 315.0, "Subhash Chowk Circle & Kota plaza"))
        elif cid == "c13_10":
            anchors.append((1430.0, 155.0, 65.0, "Civil Lines Collectorate avenue"))
        elif cid == "c14_9":
            anchors.append((1695.0, -120.0, 180.0, "Vashisht Public School forecourt"))
        elif cid == "c15_10":
            anchors.append((2105.0, 175.0, 195.0, "Royal Oxford School & Moti Katla"))

        # Fill remaining anchors from spread road/p5w11 points
        pool = p5s if len(p5s) >= 20 else roads
        if pool:
            step = max(1, len(pool) // 8)
            for k in range(0, len(pool), step):
                p = pool[k]
                px, pz = p["pos"][0], p["pos"][2]
                if all(math.hypot(px - ax, pz - az) > 65.0 for ax, az, _, _ in anchors):
                    anchors.append((px, pz, (p.get("rotY", 0.0) + 15.0) % 360.0, f"{cid} corridor @ ({px:.0f},{pz:.0f})"))
                if len(anchors) >= 5:
                    break
        while len(anchors) < 5:
            i = len(anchors)
            anchors.append((x0 + 90 + i * 55, z0 + 90 + i * 55, (i * 70) % 360, f"{cid} sector {i+1}"))

        # 10 DISTINCT views per chunk:
        # 0-3: street-level day (alt=2.2m, pitch=-4) at 4 distinct points
        # 4-5: street-level golden hour (alt=2.4m, pitch=-5) at 2 points
        # 6-7: street-level night (alt=2.5m, pitch=-4) at 2 points (testing emissives & lamps!)
        # 8: elevated oblique day (alt=16m, pitch=-20)
        # 9: aerial overview golden (alt=38m, pitch=-32)
        specs = [
            (anchors[0][0], anchors[0][1], 2.2, anchors[0][2], -4, 10.5, "day_street_1", anchors[0][3]),
            (anchors[1][0], anchors[1][1], 2.2, anchors[1][2], -4, 10.5, "day_street_2", anchors[1][3]),
            (anchors[2][0], anchors[2][1], 2.2, (anchors[2][2] + 90) % 360, -5, 11.5, "day_street_3", anchors[2][3]),
            (anchors[3][0], anchors[3][1], 2.2, (anchors[3][2] + 180) % 360, -4, 13.0, "day_street_4", anchors[3][3]),
            (anchors[0][0] + 6, anchors[0][1] - 6, 2.4, (anchors[0][2] + 25) % 360, -5, 17.5, "golden_street_1", anchors[0][3]),
            (anchors[4][0], anchors[4][1], 2.4, anchors[4][2], -5, 17.5, "golden_street_2", anchors[4][3]),
            (anchors[0][0], anchors[0][1], 2.5, (anchors[0][2] + 12) % 360, -3, 21.5, "night_street_1", anchors[0][3]),
            (anchors[1][0], anchors[1][1], 2.5, (anchors[1][2] + 180) % 360, -3, 21.5, "night_street_2", anchors[1][3]),
            (anchors[0][0] - 18, anchors[0][1] - 18, 16.0, anchors[0][2], -20, 11.0, "oblique_day", f"{cid} oblique streetscape"),
            (x0 + 200, z0 + 200, 42.0, 45.0, -34, 17.5, "aerial_golden", f"{cid} aerial overview"),
        ]
        for idx_s, (sx, sz, alt, hdg, pit, tod, tag, desc) in enumerate(specs):
            shots.append({
                "id": f"{cid}_{idx_s:02d}_{tag}",
                "chunk": cid,
                "x": round(sx, 2), "z": round(sz, 2),
                "alt": alt, "heading": round(hdg, 1), "pitch": pit, "t": tod,
                "mode": "after", "desc": desc,
            })

    # 10 BEFORE/AFTER hero shots at key landmarks & ground-war hotspots
    heroes = [
        ("hero01_pondrik_park_day", "c12_11", 848.0, 438.0, 2.4, 235.0, -5, 10.5, "Pondrik Park & Baradari"),
        ("hero02_subhash_chowk_day", "c14_11", 1642.0, 722.0, 2.5, 315.0, -5, 10.5, "Subhash Chowk Circle & Plaza"),
        ("hero03_subhash_chowk_night", "c14_11", 1642.0, 722.0, 2.5, 315.0, -4, 21.5, "Subhash Chowk Night Lighting"),
        ("hero04_bani_park_bungalows", "c12_9", 960.0, -210.0, 2.4, 45.0, -5, 10.5, "Bani Park Colonial Compound Walls & Lawns"),
        ("hero05_civil_lines_golden", "c13_10", 1430.0, 155.0, 2.5, 65.0, -5, 17.5, "Civil Lines Collectorate Avenue"),
        ("hero06_moti_katla_bazaar", "c15_11", 2180.0, 580.0, 2.4, 120.0, -4, 17.5, "Moti Katla Bazaar Arcades & String Lights"),
        ("hero07_moti_katla_night", "c15_11", 2180.0, 580.0, 2.4, 120.0, -4, 21.5, "Moti Katla Bazaar Night Glow"),
        ("hero08_aravalli_retaining", "c16_10", 2620.0, 210.0, 3.0, 90.0, -8, 10.5, "Aravalli Foothill Retaining Walls & Ground Fix"),
        ("hero09_vashisht_school", "c14_9", 1695.0, -120.0, 2.5, 180.0, -5, 10.5, "Vashisht Public School Forecourt"),
        ("hero10_aravalli_ridge_c16_11", "c16_11", 2580.0, 620.0, 4.0, 135.0, -10, 17.5, "Aravalli Ridge Slope Stabilization"),
    ]
    before_shots = []
    for hid, cid, sx, sz, alt, hdg, pit, tod, desc in heroes:
        for mode in ("before", "after"):
            before_shots.append({
                "id": f"{hid}_{mode}", "pair_id": hid, "chunk": cid,
                "x": sx, "z": sz, "alt": alt, "heading": hdg, "pitch": pit, "t": tod,
                "mode": mode, "desc": desc,
            })
    return shots, before_shots


def make_contact_sheets(shots):
    SHEETS_DIR.mkdir(parents=True, exist_ok=True)
    # 15 chunks -> 15 contact sheets (each showing 2x5 = 10 shots of that chunk at 320x180 -> 1600x400)
    by_chunk = {}
    for s in shots:
        by_chunk.setdefault(s["chunk"], []).append(s)

    sheet_paths = []
    for cid in CHUNKS:
        cshots = by_chunk[cid]
        cols, rows = 5, 2
        tw, th = 320, 180
        sheet = Image.new("RGB", (cols * tw, rows * (th + 20)), (18, 20, 24))
        draw = ImageDraw.Draw(sheet)
        for i, s in enumerate(cshots[:10]):
            r, c = divmod(i, cols)
            img_p = OUT_DIR / f"{s['id']}.jpg"
            if img_p.exists():
                im = Image.open(img_p).resize((tw, th), Image.Resampling.LANCZOS)
                sheet.paste(im, (c * tw, r * (th + 20)))
            draw.text((c * tw + 6, r * (th + 20) + th + 3), f"{s['id']} (t={s['t']})", fill=(235, 235, 235))
        sp = SHEETS_DIR / f"sheet_{cid}.jpg"
        sheet.save(sp, quality=86)
        sheet_paths.append(str(sp))

    # Also stitch 2 BEFORE/AFTER comparison sheets (5 pairs per sheet = 10 pairs total)
    pair_ids = sorted({p.stem.rsplit("_", 1)[0] for p in BEFORE_DIR.glob("*_after.jpg")})
    for bidx in range(0, len(pair_ids), 5):
        batch = pair_ids[bidx:bidx + 5]
        tw, th = 480, 270
        sheet = Image.new("RGB", (2 * tw + 16, len(batch) * (th + 24)), (16, 18, 22))
        draw = ImageDraw.Draw(sheet)
        for ri, pid in enumerate(batch):
            bp = BEFORE_DIR / f"{pid}_before.jpg"
            ap = BEFORE_DIR / f"{pid}_after.jpg"
            y0 = ri * (th + 24)
            if bp.exists():
                sheet.paste(Image.open(bp).resize((tw, th), Image.Resampling.LANCZOS), (0, y0))
            if ap.exists():
                sheet.paste(Image.open(ap).resize((tw, th), Image.Resampling.LANCZOS), (tw + 16, y0))
            draw.text((8, y0 + th + 4), f"BEFORE: {pid}", fill=(255, 160, 140))
            draw.text((tw + 24, y0 + th + 4), f"AFTER: {pid}", fill=(150, 255, 170))
        sp = SHEETS_DIR / f"before_after_sheet_{bidx // 5 + 1}.jpg"
        sheet.save(sp, quality=88)
        sheet_paths.append(str(sp))
    print(f"Created {len(sheet_paths)} contact sheets in {SHEETS_DIR}")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    BEFORE_DIR.mkdir(parents=True, exist_ok=True)
    export_before_chunks()
    shots, before_shots = build_shot_list()

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 3111), QuietHandler)
    th = threading.Thread(target=server.serve_forever, daemon=True)
    th.start()
    print("Static WebGL capture server started on http://127.0.0.1:3111")

    meta_out = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"],
        )
        page = browser.new_page(viewport={"width": 640, "height": 360})
        page.goto("http://127.0.0.1:3111/research/qa/part5-w11/_viewer/viewer.html", wait_until="load")
        page.evaluate("window.initViewer()")

        for i, s in enumerate(shots):
            res = page.evaluate("cfg => window.renderShot(cfg)", s)
            out_p = OUT_DIR / f"{s['id']}.jpg"
            page.screenshot(path=str(out_p), type="jpeg", quality=84)
            s["rendered_count"] = res["rendered"]
            s["camY"] = res["camY"]
            s["groundY"] = res["groundY"]
            meta_out.append(s)
            if (i + 1) % 25 == 0 or i == len(shots) - 1:
                print(f"  Captured {i + 1}/{len(shots)} AFTER frames (last: {s['id']} -> {res['rendered']} objs)")

        for i, s in enumerate(before_shots):
            res = page.evaluate("cfg => window.renderShot(cfg)", s)
            out_p = BEFORE_DIR / f"{s['id']}.jpg"
            page.screenshot(path=str(out_p), type="jpeg", quality=86)
            if (i + 1) % 5 == 0 or i == len(before_shots) - 1:
                print(f"  Captured {i + 1}/{len(before_shots)} BEFORE/AFTER hero frames")

        browser.close()

    server.shutdown()
    (ROOT / "research/qa/part5-w11/shots_manifest.json").write_text(json.dumps({"after_shots": meta_out, "before_after_shots": before_shots}, indent=2) + "\n")
    make_contact_sheets(meta_out)
    print(f"DONE! Captured {len(meta_out)} distinct AFTER frames + {len(before_shots)} BEFORE/AFTER frames.")


if __name__ == "__main__":
    main()
