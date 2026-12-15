#!/usr/bin/env python3
"""Fixed-camera headless WebGL capture harness for Zone z29 (Part 5 W24).
RAM-disciplined: launches a fresh browser page per camera position, waits for
Part-2 BatchedMesh streaming to settle via window.__PART2_DEBUG, captures
Day/Golden/Night via window.__jwSky.setTime(), then closes the browser.
"""
import argparse, base64, json, os, re, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent
CAM_FILE = ROOT / "cameras.json"
TOD_NAME = {10.0: "day", 17.5: "golden", 21.5: "night"}

def frame_filename(cam_id: str, tod: float) -> str:
    return f"{cam_id}_{TOD_NAME.get(tod, str(tod))}.png"

def capture_camera(p, cam, out_dir: Path, base_url: str, width: int, height: int, tier: str, force: bool, wait_s: int):
    tods_needed = []
    for tod in cam["tods"]:
        fname = out_dir / frame_filename(cam["id"], tod)
        if force or not fname.exists() or fname.stat().st_size < 5000:
            tods_needed.append(tod)
    if not tods_needed:
        return 0, 0

    t0 = time.time()
    browser = p.chromium.launch(
        headless=True,
        args=[
            "--enable-webgl",
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
            "--disable-background-timer-throttling",
        ],
    )
    saved = 0
    errs = 0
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
        first_tod = tods_needed[0]
        url = (
            f"{base_url}/?pos={cam['x']},{cam['z']}&alt={cam['alt']}"
            f"&heading={cam['heading']}&pitch={cam['pitch']}"
            f"&t={first_tod}&rd={cam['rd']}&pr=1&tier={tier}&auto=1"
        )
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        page.add_style_tag(
            content=".jw-root>:not(canvas):not(.jw-grade):not(.jw-perf),nextjs-portal{visibility:hidden!important}"
        )

        # Poll until Part-2 streaming and BatchedMeshes have settled
        settled = False
        unchanged = 0
        last_key = ""
        deadline = time.time() + wait_s
        while time.time() < deadline:
            page.wait_for_timeout(1000)
            st = page.evaluate("""() => {
                const e = window.__ENGINE_STATS || {};
                const p = window.__PART2_DEBUG || {};
                return {
                    tris: e.triangles || 0,
                    draws: e.drawCalls || 0,
                    q: e.queued ?? 1,
                    uqd: e.uploadQueueDepth ?? 1,
                    inF: e.inFlight ?? 1,
                    r1: e.chunksR1 || 0,
                    r2: e.chunksR2 || 0,
                    r3: e.chunksR3 || 0,
                    pChunks: p.chunksLoaded || 0,
                    pBatches: p.activeBatchedMeshes || 0,
                    pUqd: p.uploadQueueDepth ?? 1,
                    pPend: p.pendingBuilds ?? 0,
                    pPl: p.placements || 0,
                    hasSky: !!window.__jwSky
                };
            }""")
            key = f"{st['pChunks']},{st['pBatches']},{st['pUqd']},{st['pPend']},{st['uqd']}"
            if key == last_key:
                unchanged += 1
            else:
                last_key = key
                unchanged = 0
            ready = (
                st["tris"] >= 15000
                and st["pBatches"] > 0
                and st["pUqd"] == 0
                and st["pPend"] == 0
                and st["q"] == 0
                and st["uqd"] == 0
                and st["inF"] == 0
                and st["hasSky"]
            )
            if ready and unchanged >= 2:
                settled = True
                break
        if not settled:
            print(f"  WARN {cam['id']} timed out ({time.time()-t0:.1f}s) tris={st['tris']} batches={st['pBatches']} pUqd={st['pUqd']}", flush=True)

        for idx, tod in enumerate(tods_needed):
            if idx > 0:
                page.evaluate("(h) => window.__jwSky && window.__jwSky.setTime(h)", tod)
                page.wait_for_timeout(1200)
            data_url = page.evaluate("""() => new Promise(resolve => {
                requestAnimationFrame(() => {
                    requestAnimationFrame(() => {
                        requestAnimationFrame(() => {
                            const c = document.querySelector('canvas');
                            resolve(c ? c.toDataURL('image/png') : '');
                        });
                    });
                });
            })""")
            if data_url and data_url.startswith("data:image/png;base64,"):
                raw = base64.b64decode(data_url.split(",", 1)[1])
                fname = out_dir / frame_filename(cam["id"], tod)
                with open(fname, "wb") as f:
                    f.write(raw)
                saved += 1
            else:
                errs += 1
                print(f"  ERR {cam['id']} tod={tod}: empty canvas", flush=True)
        print(
            f"  OK {cam['id']} ({saved}/{len(tods_needed)} shots) in {time.time()-t0:.1f}s "
            f"[tris={st['tris']} batches={st['pBatches']} pl={st['pPl']}]",
            flush=True,
        )
    except Exception as ex:
        errs += 1
        print(f"  FAIL {cam['id']}: {ex}", flush=True)
    finally:
        browser.close()
    return saved, errs

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["before", "after", "iter1"], default="after")
    ap.add_argument("--base", default=os.environ.get("BASE", "http://localhost:3124"))
    ap.add_argument("--pick", default=".")
    ap.add_argument("--width", type=int, default=640)
    ap.add_argument("--height", type=int, default=400)
    ap.add_argument("--tier", default="low")
    ap.add_argument("--wait", type=int, default=150)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    cams = json.load(open(CAM_FILE))
    if args.mode == "before":
        cams = [c for c in cams if c.get("before_pair")]
    rx = re.compile(args.pick)
    cams = [c for c in cams if rx.search(c["id"])]
    if args.limit > 0:
        cams = cams[: args.limit]

    out_dir = ROOT / args.mode
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"Capturing mode={args.mode} ({len(cams)} cameras) -> {out_dir} from {args.base}", flush=True)

    tot_saved = 0
    tot_errs = 0
    with sync_playwright() as p:
        for i, cam in enumerate(cams, 1):
            print(f"[{i}/{len(cams)}] {cam['id']} ({cam['desc']})", flush=True)
            s, e = capture_camera(p, cam, out_dir, args.base, args.width, args.height, args.tier, args.force, args.wait)
            tot_saved += s
            tot_errs += e
    print(f"DONE mode={args.mode}: saved={tot_saved}, errors={tot_errs}", flush=True)

if __name__ == "__main__":
    main()
