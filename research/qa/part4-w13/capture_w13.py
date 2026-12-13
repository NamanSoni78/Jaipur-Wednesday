#!/usr/bin/env python3
"""
capture_w13.py — Fast, RAM-safe Playwright + SwiftShader QA capture tool for Part 4 W13 (micro_details).

Uses single-page SPA navigation inside /objectlab via direct DOM evaluation within each
batch of <=16 assets, closing and recreating the browser context between batches.
"""

import argparse
import base64
import glob
import json
import os
import time
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

REPO = Path("/tmp/w13/Jaipur-Wednesday")
CATALOG_DIR = REPO / "public/assets/objects/catalog/micro_details"


def load_recipe_meta(rid: str) -> dict:
    p = CATALOG_DIR / f"{rid}.json"
    if not p.exists():
        return {"id": rid, "emissive": False}
    d = json.loads(p.read_text())
    has_em = any(
        (m.get("emissive") or m.get("emissiveIntensity", 0) > 0)
        for m in d.get("materials", [])
    )
    return {
        "id": rid,
        "label": d.get("label", rid),
        "bbox": d.get("bbox", []),
        "emissive": has_em,
    }


def get_family_ids(family: str) -> list[str]:
    files = sorted(glob.glob(str(CATALOG_DIR / f"micro_details.{family}.*.json")))
    return [Path(f).stem for f in files]


def make_contact_sheets(frame_entries: list[tuple[str, str]], out_dir: Path, prefix: str):
    """Build 4x2 contact sheets (1600x640) from (label, filepath) pairs."""
    cols, rows = 4, 2
    per_sheet = cols * rows
    cw, ch = 400, 320
    sheet_paths = []
    for s_idx in range(0, len(frame_entries), per_sheet):
        chunk = frame_entries[s_idx : s_idx + per_sheet]
        sheet = Image.new("RGB", (cols * cw, rows * ch), (18, 20, 24))
        draw = ImageDraw.Draw(sheet)
        for i, (label, fpath) in enumerate(chunk):
            r, c = divmod(i, cols)
            x0, y0 = c * cw, r * ch
            if os.path.exists(fpath):
                im = Image.open(fpath).convert("RGB")
                w, h = im.size
                crop = im.crop((300, 0, w - 235, h - 36))
                crop = crop.resize((cw - 4, ch - 22), Image.LANCZOS)
                sheet.paste(crop, (x0 + 2, y0 + 2))
            draw.rectangle([x0, y0 + ch - 20, x0 + cw, y0 + ch], fill=(12, 14, 18))
            draw.text((x0 + 6, y0 + ch - 16), label[:52], fill=(240, 240, 240))
        sp = out_dir / f"{prefix}_sheet_{s_idx // per_sheet + 1:02d}.png"
        sheet.save(sp, optimize=True)
        sheet_paths.append(str(sp))
    return sheet_paths


def js_click_btn(page, text: str, only_if_active=None):
    page.evaluate(
        """([txt, want]) => {
            const btns = Array.from(document.querySelectorAll('button.lab-btn'));
            const b = btns.find(el => el.textContent.trim() === txt);
            if (!b) return false;
            const isActive = b.classList.contains('active');
            if (want === null || isActive !== want) b.click();
            return true;
        }""",
        [text, only_if_active],
    )


def js_select_object(page, rid: str, set_batch16: bool = False):
    page.evaluate(
        """(rid) => {
            const inp = document.querySelector('input.lab-search');
            if (inp) {
                const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
                setter.call(inp, rid);
                inp.dispatchEvent(new Event('input', { bubbles: true }));
            }
        }""",
        rid,
    )
    page.wait_for_function(
        """(rid) => Boolean(document.querySelector(`button.lab-obj[title^="${rid} —"]`))""",
        arg=rid,
        timeout=20000,
    )
    page.evaluate(
        """(rid) => {
            const b = document.querySelector(`button.lab-obj[title^="${rid} —"]`);
            if (b) b.click();
        }""",
        rid,
    )
    try:
        page.wait_for_function(
            """(rid) => (document.querySelector('.lab-stat-object')?.textContent || '').includes(rid)""",
            arg=rid,
            timeout=15000,
        )
    except Exception:
        pass
    if set_batch16:
        page.wait_for_timeout(150)
        page.evaluate(
            """() => {
                const s = document.querySelector('input.lab-slider');
                if (s) {
                    const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
                    setter.call(s, '16');
                    s.dispatchEvent(new Event('input', { bubbles: true }));
                    s.dispatchEvent(new Event('change', { bubbles: true }));
                }
            }"""
        )


def grab_shot(cdp, out_path: Path, fmt: str = "jpeg"):
    if fmt == "png":
        data = cdp.send("Page.captureScreenshot", {"format": "png"})["data"]
    else:
        data = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 86})["data"]
    out_path.write_bytes(base64.b64decode(data))


def capture_assets(
    ids: list[str],
    base_url: str,
    out_dir: Path,
    mode: str = "pair",
    fmt: str = "jpeg",
    batch_size: int = 16,
    settle_ms: int = 350,
):
    out_dir.mkdir(parents=True, exist_ok=True)
    ext = "png" if fmt == "png" else "jpg"
    results = []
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
        for b_start in range(0, len(ids), batch_size):
            batch_ids = ids[b_start : b_start + batch_size]
            context = browser.new_context(viewport={"width": 1280, "height": 800})
            page = context.new_page()
            cdp = context.new_cdp_session(page)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)[:160]))

            first_id = batch_ids[0]
            init_lod = "2" if mode == "lod2" else ("1" if mode == "batch16" else "0")
            init_light = "golden" if mode == "batch16" else ("day" if mode in ("pair", "day", "lod2", "bbox") else mode)
            init_extra = "&batch=16" if mode == "batch16" else ("&refcube=1" if init_light == "day" else "")
            if mode == "bbox":
                init_extra += "&bbox=1"

            url = f"{base_url}/objectlab?object={first_id}&light={init_light}&lod={init_lod}{init_extra}"
            page.goto(url, wait_until="domcontentloaded")
            try:
                page.wait_for_function(
                    "() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)",
                    timeout=60000,
                )
            except Exception:
                pass
            page.wait_for_function(
                "() => Boolean(document.querySelector('input.lab-search')) && document.querySelectorAll('button.lab-obj').length > 10",
                timeout=60000,
            )

            for idx_in_batch, rid in enumerate(batch_ids):
                meta = load_recipe_meta(rid)
                short = rid.replace("micro_details.", "")
                t0 = time.time()

                if idx_in_batch > 0:
                    js_select_object(page, rid, set_batch16=(mode == "batch16"))
                    page.wait_for_timeout(settle_ms)
                else:
                    page.wait_for_timeout(settle_ms)

                if mode == "pair":
                    js_click_btn(page, "DAY", True)
                    js_click_btn(page, "1M", True)
                    page.wait_for_timeout(settle_ms)
                    f1 = out_dir / f"{short}__day.{ext}"
                    grab_shot(cdp, f1, fmt)
                    st1 = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
                    results.append({"asset": rid, "shot": "day", "file": str(f1), "stats": st1})

                    second = "night" if meta["emissive"] else "golden"
                    js_click_btn(page, second.upper(), True)
                    js_click_btn(page, "1M", False)
                    page.wait_for_timeout(settle_ms)
                    f2 = out_dir / f"{short}__{second}.{ext}"
                    grab_shot(cdp, f2, fmt)
                    st2 = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
                    results.append({"asset": rid, "shot": second, "file": str(f2), "stats": st2})
                    dt = time.time() - t0
                    print(
                        f"  [{b_start + idx_in_batch + 1}/{len(ids)}] {short} (day+{second}, {dt:.1f}s) "
                        f"tris={st1.get('tris') if st1 else 'n/a'}",
                        flush=True,
                    )
                else:
                    shot_tag = "batch" if mode == "batch16" else ("detail" if mode == "bbox" else mode)
                    f1 = out_dir / f"{short}__{mode}.{ext}"
                    grab_shot(cdp, f1, fmt)
                    st1 = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
                    results.append({"asset": rid, "shot": shot_tag, "file": str(f1), "stats": st1})
                    dt = time.time() - t0
                    print(
                        f"  [{b_start + idx_in_batch + 1}/{len(ids)}] {short} ({mode}, {dt:.1f}s) "
                        f"tris={st1.get('tris') if st1 else 'n/a'}",
                        flush=True,
                    )

            if errors:
                print(f"  WARN pageerrors in batch: {errors[:3]}", flush=True)
            context.close()
        browser.close()
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:3013")
    ap.add_argument("--family", help="Sub-family name (e.g. wear, plumbing)")
    ap.add_argument("--ids", help="Comma-separated list of object IDs")
    ap.add_argument("--out", required=True, help="Output directory for frames & sheets")
    ap.add_argument("--mode", choices=["pair", "day", "golden", "night", "lod2", "batch16", "bbox"], default="pair")
    ap.add_argument("--fmt", choices=["jpeg", "png"], default="jpeg")
    ap.add_argument("--sheet-prefix", default="review")
    ap.add_argument("--settle", type=int, default=350)
    ap.add_argument("--keep-raw", action="store_true", help="Keep individual raw frames after building sheets")
    args = ap.parse_args()

    if args.ids:
        ids = [x.strip() for x in args.ids.split(",") if x.strip()]
    elif args.family:
        ids = get_family_ids(args.family)
    else:
        ap.error("Provide --family or --ids")

    out_dir = Path(args.out)
    print(f"Capturing {len(ids)} asset(s) mode={args.mode} fmt={args.fmt} -> {out_dir}", flush=True)
    res = capture_assets(ids, args.base, out_dir, mode=args.mode, fmt=args.fmt, batch_size=16, settle_ms=args.settle)
    entries = [(f"{r['asset'].replace('micro_details.','')} [{r['shot']}]", r["file"]) for r in res]
    sheets = make_contact_sheets(entries, out_dir, args.sheet_prefix)
    print(f"Generated {len(sheets)} contact sheet(s): {sheets}", flush=True)
    (out_dir / f"{args.sheet_prefix}_stats.json").write_text(json.dumps(res, indent=2) + "\n")
    if not args.keep_raw:
        for r in res:
            try:
                os.remove(r["file"])
            except OSError:
                pass


if __name__ == "__main__":
    main()
