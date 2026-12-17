#!/usr/bin/env python3
"""Fast, RAM-disciplined fixed-camera WebGL capture harness for Zone z29 (Part 5 W24).
Groups cameras spatially and reuses one Chromium page per batch using
window.__jwSky.setCameraPos(x, y, z, heading, pitch) + window.__jwSky.setTime(h)
so chunks and WASM stay warm across adjacent cameras.
"""
import argparse, base64, io, json, math, os, sys, time
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent
CAM_FILE = ROOT / "cameras.json"
TOD_NAME = {10.0: "day", 17.5: "golden", 21.5: "night"}


def frame_filename(cam_id: str, tod: float) -> str:
    return f"{cam_id}_{TOD_NAME.get(tod, str(tod))}.png"


def save_png(data_url: str, fname: Path) -> bool:
    if not data_url or not data_url.startswith("data:image/png;base64,"):
        return False
    raw = base64.b64decode(data_url.split(",", 1)[1])
    if len(raw) < 4000:
        return False
    try:
        im = Image.open(io.BytesIO(raw))
        im.save(fname, format="PNG", optimize=True, compress_level=9)
    except Exception:
        fname.write_bytes(raw)
    return True


def wait_settled(page, wait_s: int, min_tris: int = 8000):
    deadline = time.time() + wait_s
    unchanged = 0
    last_key = ""
    st = {}
    while time.time() < deadline:
        page.wait_for_timeout(1000)
        st = page.evaluate("""() => {
            const e = window.__ENGINE_STATS || {};
            const p = window.__PART2_DEBUG || {};
            return {
                tris: e.triangles || 0,
                q: e.queued ?? 1,
                uqd: e.uploadQueueDepth ?? 1,
                inF: e.inFlight ?? 1,
                pChunks: p.chunksLoaded || 0,
                pBatches: p.activeBatchedMeshes || 0,
                pUqd: p.uploadQueueDepth ?? 1,
                pPend: p.pendingBuilds ?? 0,
                pSettled: !!p.settled,
                r1: e.chunksR1 || 0,
                hasSky: !!(window.__jwSky && window.__jwSky.setCameraPos)
            };
        }""")
        key = f"{st['pChunks']},{st['pBatches']},{st['pUqd']},{st['pPend']},{st['uqd']}"
        if key == last_key:
            unchanged += 1
        else:
            last_key = key
            unchanged = 0
        ready = (
            st["tris"] >= min_tris
            and st["pChunks"] >= 1
            and st["pBatches"] > 0
            and st["pUqd"] == 0
            and st["pPend"] == 0
            and st["hasSky"]
        )
        if ready and unchanged >= 1:
            return True, st
    return False, st


def grab_canvas(page):
    return page.evaluate("""() => new Promise(resolve => {
        requestAnimationFrame(() => {
            const c = document.querySelector('canvas');
            resolve(c ? c.toDataURL('image/png') : '');
        });
    })""")


def capture_batch(p, batch, out_dir: Path, base_url: str, width: int, height: int, tier: str, max_rd: int, wait_s: int):
    saved_total = 0
    err_total = 0
    browser = p.chromium.launch(
        headless=True,
        args=[
            "--enable-webgl",
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
            "--disable-background-timer-throttling",
            "--disable-dev-shm-usage",
            "--disable-gpu-shader-disk-cache",
            "--js-flags=--max-old-space-size=512",
        ],
    )
    try:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.add_init_script("""() => {
            const orig = HTMLCanvasElement.prototype.getContext;
            HTMLCanvasElement.prototype.getContext = function(type, opts) {
                if (type && type.includes('webgl')) {
                    opts = Object.assign({}, opts || {}, { preserveDrawingBuffer: true });
                }
                return orig.call(this, type, opts);
            };
        }""")
        first = batch[0]
        first_tod = first["_tods_needed"][0]
        rd0 = min(int(first.get("rd", 240)), 240) if first.get("category") in ("skyline", "rooftop") else min(int(first.get("rd", 220)), max_rd)
        url = (
            f"{base_url}/?pos={first['x']},{first['z']}&alt={first['alt']}"
            f"&heading={first['heading']}&pitch={first['pitch']}"
            f"&t={first_tod}&rd={rd0}&pr=1&tier={tier}&auto=1"
        )
        page.goto(url, wait_until="domcontentloaded", timeout=120000)
        page.add_style_tag(
            content=".jw-root>:not(canvas):not(.jw-grade):not(.jw-perf),nextjs-portal{visibility:hidden!important}"
        )

        prev_cam = None
        for ci, cam in enumerate(batch):
            t0 = time.time()
            tods = cam["_tods_needed"]
            rd_c = min(int(cam.get("rd", 240)), 240) if cam.get("category") in ("skyline", "rooftop") else min(int(cam.get("rd", 220)), max_rd)
            if ci > 0:
                dist = math.hypot(float(cam["x"]) - float(prev_cam["x"]), float(cam["z"]) - float(prev_cam["z"]))
                has_sky = page.evaluate("() => !!(window.__jwSky && window.__jwSky.setCameraPos)")
                if dist > 1400.0 or not has_sky:
                    url_c = (
                        f"{base_url}/?pos={cam['x']},{cam['z']}&alt={cam['alt']}"
                        f"&heading={cam['heading']}&pitch={cam['pitch']}"
                        f"&t={tods[0]}&rd={rd_c}&pr=1&tier={tier}&auto=1"
                    )
                    page.goto(url_c, wait_until="domcontentloaded", timeout=120000)
                    page.add_style_tag(
                        content=".jw-root>:not(canvas):not(.jw-grade):not(.jw-perf),nextjs-portal{visibility:hidden!important}"
                    )
                    settled, st = wait_settled(page, wait_s, min_tris=15000)
                else:
                    wy = float(cam["alt"])
                    page.evaluate(
                        "([x,y,z,h,p,t]) => { window.__jwSky.setTime(t); window.__jwSky.setCameraPos(x,y,z,h,p); }",
                        [float(cam["x"]), wy, float(cam["z"]), float(cam["heading"]), float(cam["pitch"]), float(tods[0])],
                    )
                    page.wait_for_timeout(1200)
                    settled, st = wait_settled(page, min(wait_s, 35), min_tris=15000)
            else:
                settled, st = wait_settled(page, wait_s, min_tris=15000)
            prev_cam = cam

            if st.get("tris", 0) < 15000:
                print(f"  SKIP {cam['id']} (tris={st.get('tris',0)} < 15000, settled={settled}) — will retry", flush=True)
                err_total += len(tods)
                continue
            cam_saved = 0
            for ti, tod in enumerate(tods):
                if ti > 0:
                    page.evaluate("(h) => window.__jwSky && window.__jwSky.setTime(h)", float(tod))
                    page.wait_for_timeout(300)
                data_url = grab_canvas(page)
                fname = out_dir / frame_filename(cam["id"], tod)
                if save_png(data_url, fname):
                    cam_saved += 1
                    saved_total += 1
                else:
                    err_total += 1
            print(
                f"  OK {cam['id']} ({cam_saved}/{len(tods)}, {time.time()-t0:.1f}s, settled={settled}, tris={st.get('tris',0)})",
                flush=True,
            )
    except Exception as e:
        print(f"  BATCH ERROR: {e}", flush=True)
        err_total += 1
    finally:
        try:
            browser.close()
        except Exception:
            pass
    return saved_total, err_total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["before", "after", "iter1"], default="after")
    ap.add_argument("--base", default="http://127.0.0.1:3124")
    ap.add_argument("--pick", default="", help="Comma-separated camera IDs or 'before_pairs'")
    ap.add_argument("--width", type=int, default=640)
    ap.add_argument("--height", type=int, default=400)
    ap.add_argument("--tier", default="low")
    ap.add_argument("--max-rd", type=int, default=240)
    ap.add_argument("--wait", type=int, default=25)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--shard", default="", help="i/N shard index")
    args = ap.parse_args()

    cams = json.loads(CAM_FILE.read_text())
    if args.pick == "before_pairs" or args.mode == "before":
        cams = [c for c in cams if c.get("before_pair")]
    elif args.pick:
        wanted = set(args.pick.split(","))
        cams = [c for c in cams if c["id"] in wanted]

    out_dir = ROOT / args.mode
    out_dir.mkdir(parents=True, exist_ok=True)

    todo = []
    for c in cams:
        tods_needed = []
        for tod in c["tods"]:
            fn = out_dir / frame_filename(c["id"], tod)
            if args.force or not fn.exists() or fn.stat().st_size < 4000:
                tods_needed.append(tod)
        if tods_needed:
            c2 = dict(c)
            c2["_tods_needed"] = tods_needed
            todo.append(c2)

    todo.sort(key=lambda c: (round(c["x"] / 400), round(c["z"] / 400), c["id"]))
    if args.shard and "/" in args.shard:
        si, sn = map(int, args.shard.split("/"))
        # Contiguous spatial chunking so each worker stays in its own chunks!
        n = len(todo)
        a = (n * si) // sn
        b = (n * (si + 1)) // sn
        todo = todo[a:b]
    if args.limit > 0:
        todo = todo[: args.limit]

    print(f"Capturing mode={args.mode}: {len(todo)} cameras pending -> {out_dir}", flush=True)
    if not todo:
        print("Nothing to capture (all PNGs present).", flush=True)
        return

    if args.force:
        for c in todo:
            for tod in c["_tods_needed"]:
                fn = out_dir / frame_filename(c["id"], tod)
                if fn.exists():
                    fn.unlink()

    tot_s = tot_e = 0
    with sync_playwright() as p:
        for i in range(0, len(todo), args.batch_size):
            batch = todo[i : i + args.batch_size]
            for attempt in range(1, 4):
                rem = []
                for c in batch:
                    tn = [
                        tod for tod in c["tods"]
                        if not (out_dir / frame_filename(c["id"], tod)).exists() or (out_dir / frame_filename(c["id"], tod)).stat().st_size < 4000
                    ]
                    if tn:
                        c2 = dict(c)
                        c2["_tods_needed"] = tn
                        rem.append(c2)
                if not rem:
                    break
                print(f"--- Batch {i//args.batch_size + 1} attempt {attempt} ({len(rem)} cameras) ---", flush=True)
                s, e = capture_batch(p, rem, out_dir, args.base, args.width, args.height, args.tier, args.max_rd, args.wait)
                tot_s += s
                tot_e += e
                if e == 0:
                    break
                time.sleep(5)
    print(f"DONE mode={args.mode}: saved={tot_s} errors={tot_e}", flush=True)


if __name__ == "__main__":
    main()
