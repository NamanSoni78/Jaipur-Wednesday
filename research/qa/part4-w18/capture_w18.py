#!/usr/bin/env python3
"""
capture_w18.py — Fast, RAM-disciplined Headless WebGL QA screenshot harness
for Part 4 Work Order 18 (power_infra + lights).

Uses in-page ObjectLab switching within each batch of <=16 assets (1 page load
per batch of 16, closing browser between batches for RAM discipline).
Also supports --mode batch16 and --mode insitu.
"""

import argparse
import glob
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_URL = os.environ.get("OBJECTLAB_URL", "http://localhost:3018")
RAW_DIR = Path(os.environ.get("W18_RAW_DIR", "/dev/shm/w18_raw"))
CATALOG_DIR = Path("/tmp/jw/public/assets/objects/catalog")

CHROMIUM_ARGS = [
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--disable-gpu-sandbox",
    "--no-sandbox",
    "--disable-dev-shm-usage",
]


def is_emissive_recipe(recipe_path: Path) -> bool:
    try:
        data = json.loads(recipe_path.read_text())
        for m in data.get("materials", []):
            if m.get("emissive") or (m.get("emissiveIntensity") or 0) > 0:
                return True
        if data.get("anchors", {}).get("lightEmit"):
            return True
    except Exception:
        pass
    return False


def find_recipe_path(obj_id: str) -> Path | None:
    cat = obj_id.split(".")[0]
    p = CATALOG_DIR / cat / f"{obj_id}.json"
    if p.exists():
        return p
    matches = list(CATALOG_DIR.glob(f"**/{obj_id}.json"))
    return matches[0] if matches else None


def capture_asset_batch(asset_jobs: list[dict], out_dir: Path, wait_ms: int = 500) -> list[dict]:
    """
    asset_jobs: list of <=16 dicts: {"asset": id, "shots": ["day","night"|...], "phase": "base"}
    Opens ONE ObjectLab page per batch of <=16 assets, switches objects in-page,
    captures every requested shot, then closes browser cleanly.
    """
    results = []
    out_dir.mkdir(parents=True, exist_ok=True)
    if not asset_jobs:
        return results

    first_id = asset_jobs[0]["asset"]
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=CHROMIUM_ARGS)
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()

        init_url = f"{BASE_URL}/objectlab?object={first_id}&light=day&lod=0&refcube=1"
        page.goto(init_url, wait_until="domcontentloaded", timeout=90000)
        try:
            page.wait_for_function(
                "() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)",
                timeout=30000,
            )
        except Exception:
            pass
        page.wait_for_timeout(900)

        search_input = page.locator("input.lab-search").first

        def click_ctrl(label: str):
            page.evaluate(
                """(lbl) => {
                    const btns = document.querySelectorAll('button.lab-btn');
                    for (const b of btns) {
                        if (b.textContent && b.textContent.trim() === lbl) { b.click(); return true; }
                    }
                    return false;
                }""",
                label,
            )

        def set_toggle(label: str, want_on: bool):
            page.evaluate(
                """([lbl, want]) => {
                    const btns = document.querySelectorAll('button.lab-btn');
                    for (const b of btns) {
                        if (b.textContent && b.textContent.trim() === lbl) {
                            const isOn = b.className.includes('active') || b.getAttribute('aria-pressed') === 'true';
                            if (isOn !== want) b.click();
                            return true;
                        }
                    }
                    return false;
                }""",
                [label, want_on],
            )

        for idx, aj in enumerate(asset_jobs):
            obj_id = aj["asset"]
            phase = aj["phase"]
            shots = aj["shots"]

            if idx > 0:
                try:
                    search_input.fill(obj_id)
                    page.wait_for_timeout(120)
                    clicked = page.evaluate(
                        """(id) => {
                            const btns = document.querySelectorAll('button.lab-obj');
                            for (const b of btns) {
                                const idEl = b.querySelector('.lab-obj-id');
                                if (idEl && idEl.textContent.trim() === id) { b.click(); return true; }
                            }
                            if (btns.length === 1) { btns[0].click(); return true; }
                            return false;
                        }""",
                        obj_id,
                    )
                    if not clicked:
                        raise RuntimeError("sidebar item not found: " + obj_id)
                    page.wait_for_timeout(wait_ms)
                except Exception:
                    page.goto(
                        f"{BASE_URL}/objectlab?object={obj_id}&light=day&lod=0&refcube=1",
                        wait_until="domcontentloaded",
                        timeout=60000,
                    )
                    page.wait_for_timeout(1200)

            for s in shots:
                fname = f"{phase}__{obj_id}__{s}.png"
                out_file = out_dir / fname
                t0 = time.time()
                try:
                    if s == "day":
                        click_ctrl("DAY")
                        click_ctrl("LOD0")
                        set_toggle("1M", True)
                        set_toggle("BBOX", False)
                    elif s == "golden":
                        click_ctrl("GOLDEN")
                        click_ctrl("LOD0")
                        set_toggle("1M", False)
                        set_toggle("BBOX", False)
                    elif s == "night":
                        click_ctrl("NIGHT")
                        click_ctrl("LOD0")
                        set_toggle("1M", False)
                        set_toggle("BBOX", False)
                    elif s == "lod2":
                        click_ctrl("DAY")
                        click_ctrl("LOD2")
                        set_toggle("1M", False)
                        set_toggle("BBOX", False)
                    elif s == "bbox":
                        click_ctrl("DAY")
                        click_ctrl("LOD0")
                        set_toggle("1M", True)
                        set_toggle("BBOX", True)
                    page.wait_for_timeout(300)
                    stats = page.evaluate("() => window.__OBJECTLAB__?.stats || null")
                    page.screenshot(path=str(out_file))
                    results.append({
                        "filename": fname,
                        "asset": obj_id,
                        "shot": s,
                        "ok": True,
                        "sec": round(time.time() - t0, 2),
                        "stats": stats,
                    })
                except Exception as e:
                    results.append({
                        "filename": fname,
                        "asset": obj_id,
                        "shot": s,
                        "ok": False,
                        "error": str(e)[:200],
                    })

        page.close()
        context.close()
        browser.close()
    return results


def capture_direct_jobs(jobs: list[dict], out_dir: Path) -> list[dict]:
    results = []
    out_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=CHROMIUM_ARGS)
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()
        for job in jobs:
            url = f"{BASE_URL}{job['path']}"
            out_file = out_dir / job["filename"]
            t0 = time.time()
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                if job.get("insitu"):
                    page.wait_for_timeout(job.get("wait_ms", 12000))
                    stats = page.evaluate("() => window.__ENGINE_STATS || null")
                else:
                    try:
                        page.wait_for_function(
                            "() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)",
                            timeout=25000,
                        )
                    except Exception:
                        pass
                    page.wait_for_timeout(1200)
                    stats = page.evaluate("() => window.__OBJECTLAB__?.stats || null")
                page.screenshot(path=str(out_file))
                results.append({
                    "filename": job["filename"],
                    "asset": job["asset"],
                    "shot": job["shot"],
                    "ok": True,
                    "sec": round(time.time() - t0, 2),
                    "stats": stats,
                })
            except Exception as e:
                results.append({
                    "filename": job["filename"],
                    "asset": job["asset"],
                    "shot": job["shot"],
                    "ok": False,
                    "error": str(e)[:200],
                })
        page.close()
        context.close()
        browser.close()
    return results


def make_contact_sheets(results: list[dict], out_dir: Path, sheet_dir: Path, prefix: str):
    """Build 2x4 cropped-viewport contact sheets (4 assets x 2 shots per sheet)."""
    from PIL import Image, ImageDraw
    sheet_dir.mkdir(parents=True, exist_ok=True)
    by_asset = {}
    order = []
    for r in results:
        if not r["ok"]:
            continue
        a = r["asset"]
        if a not in by_asset:
            by_asset[a] = []
            order.append(a)
        by_asset[a].append(r)

    tile_w, tile_h = 480, 480
    sheets = []
    for si in range(0, len(order), 4):
        chunk = order[si:si+4]
        sheet = Image.new("RGB", (tile_w * 4, tile_h * 2), (18, 18, 22))
        draw = ImageDraw.Draw(sheet)
        for ci, asset_id in enumerate(chunk):
            row = ci // 2
            col_pair = (ci % 2) * 2
            shots = by_asset[asset_id][:2]
            for j, r in enumerate(shots):
                img_path = out_dir / r["filename"]
                if not img_path.exists():
                    continue
                im = Image.open(img_path)
                crop = im.crop((305, 20, 1025, 740)).resize((tile_w, tile_h - 24), Image.LANCZOS)
                x0 = (col_pair + j) * tile_w
                y0 = row * tile_h
                sheet.paste(crop, (x0, y0 + 24))
                draw.rectangle([x0, y0, x0 + tile_w - 1, y0 + 23], fill=(28, 30, 38))
                st = r.get("stats") or {}
                tris = st.get("tris", "?")
                lbl = f"{asset_id} [{r['shot'].upper()}] tris={tris}"
                draw.text((x0 + 6, y0 + 5), lbl[:62], fill=(255, 210, 130) if r["shot"] != "day" else (180, 230, 255))
        sname = f"{prefix}_sheet_{si//4 + 1:02d}.png"
        spath = sheet_dir / sname
        sheet.save(spath, optimize=True)
        sheets.append(str(spath))
    return sheets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["family", "ids", "batch16", "insitu"], required=True)
    ap.add_argument("--category", default="")
    ap.add_argument("--family", default="")
    ap.add_argument("--ids", default="")
    ap.add_argument("--phase", default="base")
    ap.add_argument("--shots", default="")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--wait-ms", type=int, default=500)
    ap.add_argument("--out-dir", default=str(RAW_DIR))
    ap.add_argument("--sheets", action="store_true")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    shots_override = [x.strip() for x in args.shots.split(",") if x.strip()] if args.shots else None

    if args.mode in ("family", "ids"):
        if args.mode == "family":
            pattern = str(CATALOG_DIR / args.category / f"{args.category}.{args.family}.*.json") if args.family else str(CATALOG_DIR / args.category / "*.json")
            ids = [Path(f).stem for f in sorted(glob.glob(pattern))]
        else:
            ids = [x.strip() for x in args.ids.split(",") if x.strip()]

        asset_jobs = []
        for obj_id in ids:
            rpath = find_recipe_path(obj_id)
            emissive = is_emissive_recipe(rpath) if rpath else obj_id.startswith("lights.")
            shots = shots_override if shots_override else ["day", "night" if emissive else "golden"]
            asset_jobs.append({"asset": obj_id, "phase": args.phase, "shots": shots})

        batches = [asset_jobs[i:i+16] for i in range(0, len(asset_jobs), 16)]
        print(f"Capturing {len(asset_jobs)} assets ({sum(len(a['shots']) for a in asset_jobs)} frames) in {len(batches)} batch(es)...")
        all_res = []
        if args.workers <= 1 or len(batches) == 1:
            for bi, b in enumerate(batches):
                res = capture_asset_batch(b, out_dir, args.wait_ms)
                all_res.extend(res)
                print(f"  batch {bi+1}/{len(batches)}: {sum(1 for r in res if r['ok'])}/{len(res)} ok")
        else:
            with ThreadPoolExecutor(max_workers=args.workers) as ex:
                futs = [ex.submit(capture_asset_batch, b, out_dir, args.wait_ms) for b in batches]
                for bi, f in enumerate(futs):
                    res = f.result()
                    all_res.extend(res)
                    print(f"  batch {bi+1}/{len(batches)}: {sum(1 for r in res if r['ok'])}/{len(res)} ok")

        if args.sheets:
            prefix = f"{args.phase}_{args.category}_{args.family or 'all'}"
            sheets = make_contact_sheets(all_res, out_dir, out_dir.parent / "w18_sheets", prefix)
            print(f"Sheets created: {len(sheets)}")
            for s in sheets:
                print(f"  {s}")

    elif args.mode == "batch16":
        ids = [x.strip() for x in args.ids.split(",") if x.strip()]
        jobs = []
        for obj_id in ids:
            rpath = find_recipe_path(obj_id)
            emissive = is_emissive_recipe(rpath) if rpath else obj_id.startswith("lights.")
            light = "night" if emissive else "day"
            jobs.append({
                "asset": obj_id,
                "shot": "batch",
                "path": f"/objectlab?object={obj_id}&light={light}&lod=1&batch=16",
                "filename": f"{args.phase}__{obj_id}__batch16.png",
            })
        all_res = capture_direct_jobs(jobs, out_dir)

    elif args.mode == "insitu":
        spots = [
            ("walled_city_johari", "1434,1802", 40, 184),
            ("bapu_bazaar_market", "1280,1650", 35, 90),
            ("mi_road_commercial", "420,2350", 42, 270),
            ("chandpole_alley", "450,1520", 30, 15),
            ("c_scheme_avenue", "180,3150", 40, 120),
            ("metro_ajmer_road", "-2600,2950", 55, 45),
            ("jal_mahal_promenade", "1975,-2300", 50, 10),
        ]
        times = [("day", "12.0"), ("golden", "17.3"), ("night", "20.5")]
        jobs = []
        for name, pos, alt, heading in spots:
            for tname, tval in times:
                jobs.append({
                    "asset": f"insitu.{name}",
                    "shot": tname,
                    "path": f"/?auto=1&t={tval}&pos={pos}&alt={alt}&heading={heading}&rd=850&pr=1",
                    "filename": f"insitu__{name}__{tname}.png",
                    "insitu": True,
                    "wait_ms": 11000,
                })
        batches = [jobs[i:i+7] for i in range(0, len(jobs), 7)]
        all_res = []
        for bi, b in enumerate(batches):
            res = capture_direct_jobs(b, out_dir)
            all_res.extend(res)
            print(f"  insitu batch {bi+1}/{len(batches)}: {sum(1 for r in res if r['ok'])}/{len(res)} ok")

    ok_total = sum(1 for r in all_res if r["ok"])
    print(f"TOTAL: {ok_total}/{len(all_res)} captured.")
    if ok_total < len(all_res):
        for r in all_res:
            if not r["ok"]:
                print("  ERR:", r["filename"], r.get("error"))
        sys.exit(1)


if __name__ == "__main__":
    main()
