#!/usr/bin/env python3
"""
capture_w15.py — Rock-solid headless WebGL QA capture harness for Part 4 W15 (market).
Relaunches Chromium per small batch (RAM-disciplined) so SwiftShader never leaks memory,
and switches objects + lighting/LOD via /objectlab SPA UI.
"""

import argparse
import json
import math
import os
import time
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright


def build_contact_sheet(image_entries, out_path, cols=4, thumb_w=320, thumb_h=200):
    if not image_entries:
        return
    rows = math.ceil(len(image_entries) / cols)
    pad = 6
    label_h = 18
    sheet_w = cols * (thumb_w + pad) + pad
    sheet_h = rows * (thumb_h + label_h + pad) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 26, 30))
    draw = ImageDraw.Draw(sheet)

    for idx, entry in enumerate(image_entries):
        r, c = divmod(idx, cols)
        x = pad + c * (thumb_w + pad)
        y = pad + r * (thumb_h + label_h + pad)
        fp = entry["path"]
        if os.path.exists(fp):
            im = Image.open(fp).convert("RGB")
            w, h = im.size
            crop_box = (int(w * 0.22), int(h * 0.05), int(w * 0.99), int(h * 0.94))
            im = im.crop(crop_box).resize((thumb_w, thumb_h), Image.LANCZOS)
            sheet.paste(im, (x, y))
        else:
            draw.rectangle([x, y, x + thumb_w, y + thumb_h], fill=(60, 20, 20))
        label = str(entry.get("label", ""))
        draw.text((x + 2, y + thumb_h + 2), label[:46], fill=(235, 235, 240))

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    sheet.save(out_path, optimize=True)


def _click_ctrl(page, label, want_active=True):
    page.evaluate(
        """([label, want]) => {
            const btns = Array.from(document.querySelectorAll('.lab-controls button.lab-btn'));
            const b = btns.find(el => (el.textContent || '').trim() === label);
            if (!b) return;
            const active = b.classList.contains('active');
            if (active !== want) b.click();
        }""",
        [label, want_active],
    )


def set_light(page, light):
    label = {"day": "DAY", "golden": "GOLDEN", "night": "NIGHT"}[light]
    _click_ctrl(page, label, True)


def set_lod(page, lod):
    label = f"LOD{lod}" if lod in (0, 1, 2) else "AUTO"
    _click_ctrl(page, label, True)


def set_toggle(page, label, want):
    _click_ctrl(page, label, bool(want))


def capture_batch_in_fresh_browser(p, base, out_dir, batch_assets, by_asset, skip_existing):
    results = []
    browser = p.chromium.launch(
        headless=True,
        args=[
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
            "--disable-gpu-sandbox",
            "--no-sandbox",
        ],
    )
    try:
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        first_asset = batch_assets[0]
        first_job = by_asset[first_asset][0]
        init_url = (
            f"{base}/objectlab?object={first_asset}"
            f"&light={first_job.get('light','day')}&lod={first_job.get('lod',0)}"
            f"&refcube={1 if first_job.get('refcube') else 0}"
            f"&bbox={1 if first_job.get('bbox') else 0}"
            f"&batch={first_job.get('batch',1)}"
        )
        page.goto(init_url, wait_until="domcontentloaded", timeout=30000)
        try:
            page.wait_for_function("() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)", timeout=25000)
        except Exception:
            pass
        try:
            page.wait_for_selector("button.lab-obj", timeout=15000)
        except Exception:
            pass
        page.wait_for_timeout(450)

        current_asset = first_asset
        for a in batch_assets:
            ajobs = by_asset[a]
            if skip_existing and all(os.path.exists(os.path.join(out_dir, j["frame"])) for j in ajobs):
                for j in ajobs:
                    results.append({**j, "ok": True, "skipped": True})
                continue

            if a != current_asset:
                try:
                    search = page.locator("input.lab-search")
                    search.fill(a)
                    page.wait_for_timeout(100)
                    page.locator("button.lab-obj", has_text=a).first.click(timeout=6000)
                    page.wait_for_timeout(280)
                    current_asset = a
                except Exception:
                    page.goto(f"{base}/objectlab?object={a}&light=day&lod=0&refcube=1", wait_until="domcontentloaded", timeout=30000)
                    page.wait_for_timeout(900)
                    current_asset = a

            for j in ajobs:
                out_file = os.path.join(out_dir, j["frame"])
                if skip_existing and os.path.exists(out_file):
                    results.append({**j, "ok": True, "skipped": True})
                    continue
                try:
                    if j.get("batch", 1) != 1:
                        page.goto(
                            f"{base}/objectlab?object={a}&light={j.get('light','golden')}&lod={j.get('lod',0)}&batch={j['batch']}",
                            wait_until="domcontentloaded",
                            timeout=30000,
                        )
                        page.wait_for_function("() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)", timeout=20000)
                        page.wait_for_timeout(800)
                    else:
                        set_light(page, j.get("light", "day"))
                        set_lod(page, j.get("lod", 0))
                        set_toggle(page, "1M", bool(j.get("refcube", False)))
                        set_toggle(page, "BBOX", bool(j.get("bbox", False)))
                        page.wait_for_timeout(j.get("waitMs", 220))
                    stats = page.evaluate("() => window.__OBJECTLAB__ ? window.__OBJECTLAB__.stats : null")
                    page.screenshot(path=out_file, animations="disabled", timeout=20000)
                    results.append({**j, "ok": True, "stats": stats})
                except Exception as e:
                    print(f"  ERR {j['frame']}: {str(e)[:100]}", flush=True)
                    results.append({**j, "ok": False, "error": str(e)[:160]})
        page.close()
    except Exception as e:
        print(f"  BATCH ERR: {str(e)[:120]}", flush=True)
    finally:
        try:
            browser.close()
        except Exception:
            pass
    return results


def run_spa_mode(args):
    os.makedirs(args.out, exist_ok=True)
    jobs = json.loads(Path(args.jobs).read_text())

    asset_order = []
    by_asset = {}
    for j in jobs:
        a = j["asset"]
        if a not in by_asset:
            asset_order.append(a)
            by_asset[a] = []
        by_asset[a].append(j)

    print(f"SPA Capturing {len(jobs)} frames across {len(asset_order)} assets -> {args.out}", flush=True)
    results = []

    with sync_playwright() as p:
        for bi in range(0, len(asset_order), args.batch_size):
            batch_assets = asset_order[bi : bi + args.batch_size]
            batch_jobs = [j for a in batch_assets for j in by_asset[a]]
            if args.skip_existing and all(os.path.exists(os.path.join(args.out, j["frame"])) for j in batch_jobs):
                for j in batch_jobs:
                    results.append({**j, "ok": True, "skipped": True})
                continue

            t0 = time.time()
            res = capture_batch_in_fresh_browser(p, args.base, args.out, batch_assets, by_asset, args.skip_existing)
            failed_assets = list(dict.fromkeys(r["asset"] for r in res if not r.get("ok")))
            if failed_assets:
                print(f"  Retrying {len(failed_assets)} failed assets...", flush=True)
                res2 = capture_batch_in_fresh_browser(p, args.base, args.out, failed_assets, by_asset, True)
                res_map = {r["frame"]: r for r in res}
                for r in res2:
                    if r.get("ok"):
                        res_map[r["frame"]] = r
                res = list(res_map.values())

            results.extend(res)
            dt = time.time() - t0
            bnum = bi // args.batch_size + 1
            btot = math.ceil(len(asset_order) / args.batch_size)
            ok_count = sum(1 for r in res if r.get("ok"))
            print(f"  Batch {bnum}/{btot} ({len(batch_assets)} assets): {ok_count}/{len(batch_jobs)} frames OK ({dt:.1f}s)", flush=True)

    res_path = os.path.join(args.out, "capture-results.json")
    Path(res_path).write_text(json.dumps(results, indent=2) + "\n")

    if args.sheet:
        entries = [
            {
                "path": os.path.join(args.out, j["frame"]),
                "label": f"{j['asset'].replace('market.', '')} [{j.get('shot', j.get('light', ''))}]",
            }
            for j in jobs
        ]
        build_contact_sheet(entries, args.sheet, cols=args.cols)
        print(f"Contact sheet saved -> {args.sheet}")

    print(f"Done: {sum(1 for r in results if r.get('ok'))}/{len(jobs)} captured.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--base", default="http://localhost:3025")
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--sheet", default=None)
    ap.add_argument("--cols", type=int, default=4)
    run_spa_mode(ap.parse_args())
