#!/usr/bin/env python3
"""
capture_w17.py — Fast SPA-driven Headless Playwright + SwiftShader QA capture tool for Part4 W17 (soft_cloth).

Loads /objectlab ONCE per <=16-asset batch (closing page between batches for RAM discipline),
then switches objects, lighting (DAY/GOLDEN/NIGHT), LOD (0/1/2), and toggles (1M/BBOX) in-page
without reloading the 3.1MB index.json or WebGL context. ~1-2s per frame.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

EMISSIVE_IDS = {
    "soft_cloth.bunting.fairy_light_cloth.a",
    "soft_cloth.pandal.fairy_curtain.a",
    "soft_cloth.wedding.gate_arch_grand.a",
    "soft_cloth.wedding.mandap_stage_drape.a",
}


def make_contact_sheets(captured, sheet_prefix, cols=2, rows=2, tile_w=640, tile_h=400):
    per_sheet = cols * rows
    sheets = []
    for i in range(0, len(captured), per_sheet):
        chunk = captured[i : i + per_sheet]
        idx = i // per_sheet + 1
        canvas = Image.new("RGB", (cols * tile_w, rows * tile_h), (20, 20, 24))
        draw = ImageDraw.Draw(canvas)
        for j, rec in enumerate(chunk):
            r, c = divmod(j, cols)
            x0, y0 = c * tile_w, r * tile_h
            im = Image.open(rec["path"]).convert("RGB").resize((tile_w, tile_h), Image.LANCZOS)
            canvas.paste(im, (x0, y0))
            label = f'{rec["frame"]} | {rec["asset"].replace("soft_cloth.", "")} | {rec["shot"]}'
            draw.rectangle([x0, y0, x0 + tile_w, y0 + 22], fill=(0, 0, 0))
            draw.text((x0 + 6, y0 + 4), label, fill=(255, 240, 120))
        out_path = f"{sheet_prefix}_{idx:02d}.png"
        canvas.save(out_path, optimize=True)
        sheets.append(out_path)
    return sheets


def ensure_toggle(page, label_text, want_active):
    btn = page.locator(f'button.lab-btn:text-is("{label_text}")').first
    cls = btn.get_attribute("class") or ""
    is_active = "active" in cls.split()
    if is_active != want_active:
        btn.evaluate("el => el.click()")


def click_btn(page, label_text):
    page.locator(f'button.lab-btn:text-is("{label_text}")').first.evaluate("el => el.click()")


def set_batch(page, n):
    slider = page.locator("input.lab-slider").first
    slider.evaluate(
        """(el, val) => {
            const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
            setter.call(el, String(val));
            el.dispatchEvent(new Event('input', { bubbles: true }));
            el.dispatchEvent(new Event('change', { bubbles: true }));
        }""",
        n,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://localhost:3017")
    ap.add_argument("--out-dir", default="/dev/shm/w17-captures")
    ap.add_argument("--family", default="")
    ap.add_argument("--ids", default="")
    ap.add_argument("--shots", default="auto", help="auto (day+golden/night), or comma list e.g. day,golden,night,batch16,lod2")
    ap.add_argument("--start-num", type=int, default=1)
    ap.add_argument("--sheet-prefix", default="")
    ap.add_argument("--manifest", default="")
    ap.add_argument("--wait-ms", type=int, default=450)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--skip-existing", action="store_true")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.ids:
        ids = [x.strip() for x in args.ids.split(",") if x.strip()]
    elif args.family:
        cat_dir = Path("public/assets/objects/catalog/soft_cloth")
        fams = [x.strip() for x in args.family.split(",") if x.strip()]
        ids = []
        for p in sorted(cat_dir.glob("*.json")):
            stem = p.stem
            if stem.split(".")[1] in fams:
                ids.append(stem)
    else:
        print("Specify --family or --ids", file=sys.stderr)
        sys.exit(1)

    # Group tasks by asset
    asset_tasks = []
    num = args.start_num
    for oid in ids:
        if args.shots == "auto":
            shot_list = ["day", "night" if oid in EMISSIVE_IDS else "golden"]
        else:
            shot_list = [s.strip() for s in args.shots.split(",") if s.strip()]
        shots = []
        for shot in shot_list:
            frame = f"w17-{num:04d}.png"
            shots.append({"frame": frame, "asset": oid, "shot": shot, "path": str(out_dir / frame)})
            num += 1
        asset_tasks.append((oid, shots))

    total_frames = sum(len(s) for _, s in asset_tasks)
    print(f"Capturing {total_frames} frames for {len(ids)} assets -> {out_dir}")
    captured = []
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
            ],
        )
        for bi in range(0, len(asset_tasks), args.batch_size):
            chunk = asset_tasks[bi : bi + args.batch_size]
            first_id = chunk[0][0]
            context = browser.new_context(viewport={"width": 1280, "height": 800})
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)[:120]))

            # Load /objectlab once for this batch
            page.goto(
                f"{args.base_url}/objectlab?object={first_id}&light=day&lod=0&refcube=1",
                wait_until="domcontentloaded",
                timeout=60000,
            )
            page.wait_for_function(
                "() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)",
                timeout=60000,
            )
            page.wait_for_timeout(600)

            for idx_in_batch, (oid, shots) in enumerate(chunk):
                if args.skip_existing and all(os.path.exists(s["path"]) and os.path.getsize(s["path"]) > 5000 for s in shots):
                    for s in shots:
                        captured.append({"frame": s["frame"], "asset": s["asset"], "shot": s["shot"], "path": s["path"], "tris": None, "calls": None})
                    continue
                if idx_in_batch > 0:
                    page.fill(".lab-search", oid)
                    btn = page.locator("button.lab-obj", has=page.locator(f'.lab-obj-id:text-is("{oid}")')).first
                    btn.evaluate("el => el.click()")
                    page.wait_for_timeout(args.wait_ms)

                for s in shots:
                    shot = s["shot"]
                    if shot == "day":
                        click_btn(page, "LOD0")
                        click_btn(page, "DAY")
                        ensure_toggle(page, "1M", True)
                        ensure_toggle(page, "BBOX", False)
                    elif shot == "golden":
                        click_btn(page, "LOD0")
                        click_btn(page, "GOLDEN")
                        ensure_toggle(page, "1M", False)
                        ensure_toggle(page, "BBOX", False)
                    elif shot == "night":
                        click_btn(page, "LOD0")
                        click_btn(page, "NIGHT")
                        ensure_toggle(page, "1M", False)
                        ensure_toggle(page, "BBOX", False)
                    elif shot == "lod2":
                        click_btn(page, "LOD2")
                        click_btn(page, "DAY")
                        ensure_toggle(page, "1M", False)
                        ensure_toggle(page, "BBOX", False)
                    elif shot == "batch16":
                        click_btn(page, "LOD1")
                        click_btn(page, "DAY")
                        ensure_toggle(page, "1M", False)
                        ensure_toggle(page, "BBOX", False)
                        set_batch(page, 16)
                    elif shot == "batch16_golden":
                        click_btn(page, "LOD1")
                        click_btn(page, "GOLDEN")
                        ensure_toggle(page, "1M", False)
                        ensure_toggle(page, "BBOX", False)
                        set_batch(page, 16)
                    elif shot == "batch16_night":
                        click_btn(page, "LOD1")
                        click_btn(page, "NIGHT")
                        ensure_toggle(page, "1M", False)
                        ensure_toggle(page, "BBOX", False)
                        set_batch(page, 16)
                    elif shot == "detail":
                        click_btn(page, "LOD0")
                        click_btn(page, "DAY")
                        ensure_toggle(page, "1M", True)
                        ensure_toggle(page, "BBOX", True)

                    page.wait_for_timeout(args.wait_ms)
                    stats = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
                    page.screenshot(path=s["path"], timeout=60000)
                    captured.append({
                        "frame": s["frame"],
                        "asset": s["asset"],
                        "shot": s["shot"],
                        "path": s["path"],
                        "tris": stats.get("tris") if stats else None,
                        "calls": stats.get("drawCalls") if stats else None,
                    })

            context.close()
            if errors:
                print(f"  pageerrors: {errors[:2]}")
            print(f"  progress: {len(captured)}/{total_frames} ({time.time()-t0:.1f}s)", flush=True)
        browser.close()

    if args.manifest:
        Path(args.manifest).parent.mkdir(parents=True, exist_ok=True)
        with open(args.manifest, "w") as f:
            json.dump(captured, f, indent=2)

    if args.sheet_prefix:
        sheets = make_contact_sheets(captured, args.sheet_prefix)
        print(f"Contact sheets ({len(sheets)}): {sheets}")

    print(f"DONE: {len(captured)} frames in {time.time()-t0:.1f}s (next --start-num {num})")


if __name__ == "__main__":
    main()
