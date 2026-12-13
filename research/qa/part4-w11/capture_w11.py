#!/usr/bin/env python3
"""
capture_w11.py — Fast, RAM-disciplined Playwright + SwiftShader + CDP capture harness for Part 4 W11 (street).
Intercepts /assets/objects/index.json to serve only `street` for fast sidebar switching,
uses CDP Page.captureScreenshot (zero hang), and recycles pages every <=16 assets.
"""
import argparse
import base64
import json
import os
import sys
import time
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

BASE_URL = os.environ.get("OBJECTLAB_URL", "http://localhost:3111")
CAPTURE_DIR = Path("/dev/shm/w11_captures")
SHEET_DIR = Path("/dev/shm/w11_sheets")
COUNTER_FILE = Path("/tmp/w11/frame_counter.txt")
REPO_ROOT = Path(__file__).resolve().parents[3]


def load_street_index_bytes() -> bytes:
    idx = json.loads((REPO_ROOT / "public/assets/objects/index.json").read_text())
    street_objs = {k: v for k, v in idx["objects"].items() if v.get("category") == "street"}
    slim = {
        "version": idx.get("version", 1),
        "generatedAt": idx.get("generatedAt", ""),
        "categories": {"street": idx["categories"]["street"]},
        "objects": street_objs,
    }
    return json.dumps(slim).encode("utf-8")


def next_frame_num() -> int:
    if COUNTER_FILE.exists():
        n = int(COUNTER_FILE.read_text().strip()) + 1
    else:
        n = 1
    COUNTER_FILE.write_text(str(n))
    return n


def cdp_screenshot(cdp, out_path: Path):
    res = cdp.send("Page.captureScreenshot", {"format": "png"})
    out_path.write_bytes(base64.b64decode(res["data"]))


def build_contact_sheets(records, sheet_prefix, cols=3, rows=2, tile_w=640, tile_h=440):
    SHEET_DIR.mkdir(parents=True, exist_ok=True)
    per_sheet = cols * rows
    sheets = []
    for s_idx in range(0, len(records), per_sheet):
        chunk = records[s_idx : s_idx + per_sheet]
        sheet = Image.new("RGB", (cols * tile_w, rows * tile_h), (18, 20, 24))
        draw = ImageDraw.Draw(sheet)
        for i, rec in enumerate(chunk):
            r, c = divmod(i, cols)
            im = Image.open(rec["path"]).convert("RGB")
            if im.size == (1280, 800):
                im = im.crop((230, 0, 1280, 800))
            im = im.resize((tile_w, tile_h - 22), Image.LANCZOS)
            x0, y0 = c * tile_w, r * tile_h
            draw.rectangle([x0, y0, x0 + tile_w, y0 + 22], fill=(12, 14, 18))
            label = f"{rec['frame']} | {rec['asset']} | {rec['shot'].upper()}"
            draw.text((x0 + 6, y0 + 4), label, fill=(255, 224, 120))
            sheet.paste(im, (x0, y0 + 22))
        out_path = SHEET_DIR / f"{sheet_prefix}_{s_idx // per_sheet + 1:02d}.png"
        sheet.save(out_path, optimize=True)
        sheets.append(str(out_path))
    return sheets


def set_light(page, mode: str):
    btn_text = mode.upper()
    btn = page.locator("button.lab-btn", has_text=btn_text).first
    btn.dispatch_event("click", timeout=120000)
    page.locator("button.lab-btn.active", has_text=btn_text).first.wait_for(state="visible", timeout=10000)
    page.wait_for_timeout(180)


def set_lod(page, lod: int):
    btn_text = f"LOD{lod}"
    btn = page.locator("button.lab-btn", has_text=btn_text).first
    btn.dispatch_event("click", timeout=120000)
    page.locator("button.lab-btn.active", has_text=btn_text).first.wait_for(state="visible", timeout=10000)
    page.wait_for_timeout(180)


def capture_jobs(jobs, sheet_prefix=None, batch_size=16, direct_url=False):
    CAPTURE_DIR.mkdir(parents=True, exist_ok=True)
    street_index_bytes = load_street_index_bytes()
    results = []
    t0 = time.time()

    with sync_playwright() as p:
        browser = p.chromium.launch(
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--disable-gpu-sandbox",
                "--no-sandbox",
                "--disable-dev-shm-usage",
            ]
        )
        for b_start in range(0, len(jobs), batch_size):
            batch = jobs[b_start : b_start + batch_size]
            page = browser.new_page(viewport={"width": 1280, "height": 800})
            page.route(
                "**/assets/objects/index.json",
                lambda route: route.fulfill(status=200, content_type="application/json", body=street_index_bytes),
            )
            cdp = page.context.new_cdp_session(page)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)[:120]))

            if direct_url or all(j.get("direct") for j in batch):
                for j in batch:
                    fname = j.get("filename") or f"w11-{next_frame_num():04d}.png"
                    out_path = CAPTURE_DIR / fname
                    url = f"{BASE_URL}/objectlab{j['query']}"
                    page.goto(url, wait_until="domcontentloaded", timeout=120000)
                    page.wait_for_function("() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)", timeout=120000)
                    page.wait_for_timeout(400)
                    stats = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
                    cdp_screenshot(cdp, out_path)
                    results.append({"frame": fname, "asset": j["asset"], "shot": j.get("shot", "batch"), "query": j["query"], "path": str(out_path), "stats": stats})
            else:
                first = batch[0]
                init_url = f"{BASE_URL}/objectlab?object={first['asset']}&light=day&lod={first.get('lod', 0)}&refcube=1"
                page.goto(init_url, wait_until="domcontentloaded", timeout=120000)
                page.wait_for_function("() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)", timeout=120000)
                search_input = page.locator('input[placeholder*="search"]').first
                search_input.wait_for(state="visible", timeout=20000)
                page.locator("button.lab-obj").first.wait_for(state="visible", timeout=20000)
                page.wait_for_timeout(300)

                for idx, j in enumerate(batch):
                    asset = j["asset"]
                    if idx > 0:
                        set_light(page, "day")
                        if j.get("lod", 0) != batch[idx - 1].get("lod", 0):
                            set_lod(page, j.get("lod", 0))
                        search_input.fill(asset)
                        page.wait_for_timeout(60)
                        count = page.locator("button.lab-obj").count()
                        clicked = False
                        for k in range(min(count, 10)):
                            cand = page.locator("button.lab-obj").nth(k)
                            if cand.locator(".lab-obj-id").inner_text().strip() == asset:
                                cand.dispatch_event("click")
                                clicked = True
                                break
                        if not clicked:
                            page.locator("button.lab-obj").first.dispatch_event("click")
                        page.wait_for_function(
                            "(id) => document.body.innerText.includes(id)",
                            arg=asset,
                            timeout=90000,
                        )
                        page.wait_for_timeout(280)
                    else:
                        set_light(page, j.get("shot", "day"))

                    fname = j.get("filename") or f"w11-{next_frame_num():04d}.png"
                    out_path = CAPTURE_DIR / fname
                    stats = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
                    cdp_screenshot(cdp, out_path)
                    results.append({"frame": fname, "asset": asset, "shot": j.get("shot", "day"), "path": str(out_path), "stats": stats})

                    sec = j.get("second_shot")
                    if sec:
                        fname2 = j.get("filename2") or f"w11-{next_frame_num():04d}.png"
                        out_path2 = CAPTURE_DIR / fname2
                        if sec in ("day", "golden", "night"):
                            set_light(page, sec)
                        elif sec == "lod2":
                            set_lod(page, 2)
                        stats2 = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
                        cdp_screenshot(cdp, out_path2)
                        results.append({"frame": fname2, "asset": asset, "shot": sec, "path": str(out_path2), "stats": stats2})
                        if sec == "lod2":
                            set_lod(page, 0)

            page.close()
            print(
                f"  Batch {b_start // batch_size + 1}: {len(results)} frames done "
                f"({time.time() - t0:.1f}s elapsed, errors={len(errors)})",
                flush=True,
            )
        browser.close()

    sheets = []
    if sheet_prefix and results:
        sheets = build_contact_sheets(results, sheet_prefix)
    return results, sheets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs-json", required=True)
    ap.add_argument("--sheet-prefix", default=None)
    ap.add_argument("--manifest-out", default=None)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--direct-url", action="store_true")
    args = ap.parse_args()

    jobs = json.loads(Path(args.jobs_json).read_text())
    results, sheets = capture_jobs(jobs, sheet_prefix=args.sheet_prefix, batch_size=args.batch_size, direct_url=args.direct_url)
    if args.manifest_out:
        Path(args.manifest_out).write_text(json.dumps({"results": results, "sheets": sheets}, indent=2))
    print(f"CAPTURED {len(results)} frames -> {len(sheets)} sheets")
    for s in sheets:
        print(f"  SHEET: {s}")


if __name__ == "__main__":
    main()
