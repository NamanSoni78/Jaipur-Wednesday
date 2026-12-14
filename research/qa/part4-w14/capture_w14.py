#!/usr/bin/env python3
"""Part 4 W14 headless ObjectLab capture harness (fast sidebar switching + SwiftShader)."""
import argparse, glob, json, os, sys, time
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

BASE_URL = os.environ.get("OBJECTLAB_URL", "http://localhost:3014/objectlab")

CHROMIUM_ARGS = [
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--disable-gpu-sandbox",
    "--no-sandbox",
    "--disable-dev-shm-usage",
]


def load_theme_ids(family: str | None = None) -> list[str]:
    files = sorted(glob.glob("public/assets/objects/catalog/theme/**/*.json", recursive=True))
    ids = []
    for p in files:
        with open(p) as f:
            d = json.load(f)
        rid = d["id"]
        if family is None or rid.startswith(f"theme.{family}."):
            ids.append(rid)
    return ids


def set_light(page, light: str):
    btn_label = light.upper()
    page.evaluate("""(lbl) => {
        const btns = Array.from(document.querySelectorAll('button'));
        const b = btns.find(x => (x.textContent || '').trim().toUpperCase() === lbl);
        if (b) b.click();
    }""", btn_label)
    page.wait_for_timeout(320)


def select_object_in_sidebar(page, rid: str) -> bool:
    inp = page.locator("input.lab-search")
    inp.fill(rid)
    page.wait_for_timeout(180)
    clicked = page.evaluate("""(targetId) => {
        const btns = Array.from(document.querySelectorAll('button.lab-obj'));
        const b = btns.find(x => {
            const idEl = x.querySelector('.lab-obj-id');
            return idEl && idEl.textContent.trim() === targetId;
        }) || btns[0];
        if (b) { b.click(); return true; }
        return false;
    }""", rid)
    if clicked:
        page.wait_for_timeout(500)
    return clicked


def make_contact_sheet(image_entries: list[tuple[str, str]], out_path: str, cols: int = 4, thumb_w: int = 320, thumb_h: int = 200):
    if not image_entries:
        return
    rows = (len(image_entries) + cols - 1) // cols
    pad_y = 18
    sheet = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + pad_y)), (20, 22, 26))
    draw = ImageDraw.Draw(sheet)
    for i, (label, p) in enumerate(image_entries):
        if not os.path.exists(p):
            continue
        r, c = divmod(i, cols)
        x0, y0 = c * thumb_w, r * (thumb_h + pad_y)
        im = Image.open(p).convert("RGB").crop((295, 25, 1020, 745)).resize((thumb_w, thumb_h), Image.LANCZOS)
        sheet.paste(im, (x0, y0))
        draw.rectangle([x0, y0 + thumb_h, x0 + thumb_w, y0 + thumb_h + pad_y], fill=(16, 18, 22))
        draw.text((x0 + 4, y0 + thumb_h + 3), label[:48], fill=(230, 234, 240))
    sheet.save(out_path, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", nargs="*", default=[])
    ap.add_argument("--family", default=None, help="wall|palette|floor|roof|overlay|showcase|all")
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--limit", type=int, default=999)
    ap.add_argument("--lights", nargs="+", default=["day", "auto"])
    ap.add_argument("--lod", type=int, default=0)
    ap.add_argument("--refcube", type=int, default=1)
    ap.add_argument("--bbox", type=int, default=0)
    ap.add_argument("--batch", type=int, default=0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sheet-prefix", default=None)
    ap.add_argument("--delete-raw", action="store_true")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=800)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    if args.ids:
        ids = args.ids
    else:
        fam = None if (args.family in (None, "all")) else args.family
        ids = load_theme_ids(fam)[args.offset : args.offset + args.limit]

    print(f"Capturing {len(ids)} assets x {args.lights} -> {args.out}")
    t0 = time.time()
    captured = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, args=CHROMIUM_ARGS)
        chunk_size = 16
        for start in range(0, len(ids), chunk_size):
            chunk = ids[start : start + chunk_size]
            ctx = browser.new_context(viewport={"width": args.width, "height": args.height})
            page = ctx.new_page()
            chunk_entries = []

            first_light = args.lights[0] if args.lights[0] != "auto" else "golden"
            params = f"object={chunk[0]}&light={first_light}&lod={args.lod}&refcube={args.refcube}&bbox={args.bbox}"
            if args.batch > 0:
                params += f"&batch={args.batch}"
            page.goto(f"{BASE_URL}?{params}", wait_until="domcontentloaded", timeout=45000)
            page.wait_for_selector("canvas", timeout=45000)
            page.wait_for_selector("button.lab-obj", timeout=45000)
            page.wait_for_timeout(1200 if args.batch > 0 else 800)

            for idx_c, rid in enumerate(chunk):
                if idx_c > 0:
                    ok = select_object_in_sidebar(page, rid)
                    if not ok:
                        page.goto(f"{BASE_URL}?object={rid}&light={first_light}&lod={args.lod}&refcube={args.refcube}&bbox={args.bbox}" + (f"&batch={args.batch}" if args.batch > 0 else ""), wait_until="domcontentloaded", timeout=45000)
                        page.wait_for_selector("canvas", timeout=45000)
                        page.wait_for_timeout(700)
                for light in args.lights:
                    actual_light = light
                    if light == "auto":
                        if any(k in rid for k in [".c37.", ".c38.", ".c39.", ".c40.", "pbr.calib"]):
                            actual_light = "night"
                        else:
                            actual_light = "golden"
                    set_light(page, actual_light)
                    fname = f"{rid}__{actual_light}_lod{args.lod}.png"
                    if args.batch > 0:
                        fname = f"batch{args.batch}__{rid}__{actual_light}.png"
                    fpath = os.path.join(args.out, fname)
                    try:
                        page.screenshot(path=fpath, type="png", timeout=60000, animations="disabled")
                    except Exception:
                        page.wait_for_timeout(800)
                        page.screenshot(path=fpath, type="png", timeout=60000, animations="disabled")
                    entry = (f"{rid} [{actual_light}]", fpath)
                    captured.append(entry)
                    chunk_entries.append(entry)
            ctx.close()

            if args.sheet_prefix:
                sheet_idx = start // chunk_size + 1
                for sub_i in range(0, len(chunk_entries), 16):
                    sub = chunk_entries[sub_i : sub_i + 16]
                    sp = os.path.join(args.out, f"{args.sheet_prefix}_{sheet_idx}_{sub_i // 16 + 1}.png")
                    make_contact_sheet(sub, sp, cols=4, thumb_w=320, thumb_h=200)
                    print(f"  Sheet saved: {sp} ({len(sub)} frames)")
                if args.delete_raw:
                    for _, p in chunk_entries:
                        if os.path.exists(p):
                            os.remove(p)
        browser.close()

    print(f"Done: {len(captured)} frames in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
