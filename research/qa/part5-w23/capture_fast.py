#!/usr/bin/env python3
"""
Reliable single-session Python Playwright capture harness for Part 5 W23 (z28).
Uses WebGL canvas.toDataURL() inside requestAnimationFrame to avoid SwiftShader
compositor screenshot hangs, teleports via window.__jwSky.setCameraPos(), and
switches time-of-day via window.__jwSky.setTime().
"""
import base64, json, os, re, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[3]
QA_DIR = ROOT / "research/qa/part5-w23"
BASE = os.environ.get("BASE", "http://localhost:3023")
PHASE = os.environ.get("PHASE", "after")
OUT_DIR = QA_DIR / PHASE
OUT_DIR.mkdir(parents=True, exist_ok=True)

WIDTH = int(os.environ.get("WIDTH", "640"))
HEIGHT = int(os.environ.get("HEIGHT", "360"))
RD = int(os.environ.get("RD", "320"))
TIER = os.environ.get("TIER", "potato")
FORCE = bool(os.environ.get("FORCE", ""))
WAIT_INIT = int(os.environ.get("WAIT_INIT", "90"))
WAIT_CAM = int(os.environ.get("WAIT_CAM", "25"))
MAX_SHOTS = int(os.environ.get("MAX_SHOTS", "36"))
CAMS_FILE = os.environ.get("CAMS_FILE", "cameras.json")

TOD_MAP = {"day": 10.5, "golden": 17.5, "night": 21.5}
TODS = [s.strip() for s in os.environ.get("TODS", "day,golden,night").split(",") if s.strip()]
PICK = re.compile(os.environ.get("PICK", "."))

raw_cams = [c for c in json.loads((QA_DIR / CAMS_FILE).read_text()) if PICK.search(c["id"])]

cam_jobs = []
for cam in raw_cams:
    needed = []
    for tod in TODS:
        t = TOD_MAP.get(tod, float(tod) if tod.replace(".", "", 1).isdigit() else 10.5)
        name = f"{cam['id']}_{tod}"
        png_path = OUT_DIR / f"{name}.png"
        if not FORCE and png_path.exists() and png_path.stat().st_size > 10000:
            continue
        needed.append({"tod": tod, "t": t, "name": name, "png": png_path, "json": OUT_DIR / f"{name}.json"})
    if needed:
        cam_jobs.append({"cam": cam, "needed": needed})

# Spatial snake-order sort for maximal chunk cache reuse
cam_jobs.sort(key=lambda j: (
    int(j["cam"]["z"] // 400),
    j["cam"]["x"] if int(j["cam"]["z"] // 400) % 2 == 0 else -j["cam"]["x"]
))

total_shots = sum(len(j["needed"]) for j in cam_jobs)
print(f"FastCapturePy [{PHASE}]: {total_shots} shots across {len(cam_jobs)} cams ({WIDTH}x{HEIGHT}, rd={RD}, tier={TIER})", flush=True)
if total_shots == 0:
    sys.exit(0)

args = [
    "--disable-background-timer-throttling",
    "--enable-webgl",
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--disable-dev-shm-usage",
    "--disable-gpu-shader-disk-cache",
    "--disk-cache-size=1",
    "--media-cache-size=1",
    "--renderer-process-limit=1",
    "--js-flags=--max-old-space-size=384",
]

def wait_settle(page, max_sec, min_wait_ms=1000):
    page.wait_for_timeout(min_wait_ms)
    deadline = time.time() + max_sec
    unchanged = 0
    prev_key = ""
    last_stats = None
    status = "timeout"
    while time.time() < deadline:
        page.wait_for_timeout(500)
        state = page.evaluate("""() => {
            const st = window.__ENGINE_STATS;
            const p = window.__PART2_DEBUG?.getStats?.() || window.__PART2_DEBUG;
            const hasSky = Boolean(window.__jwSky?.setCameraPos);
            return { st, p, hasSky };
        }""")
        st, p, has_sky = state.get("st"), state.get("p"), state.get("hasSky")
        if not st or not has_sky:
            continue
        last_stats = {
            "tris": st.get("triangles", 0),
            "draws": st.get("drawCalls", 0),
            "r1": st.get("chunksR1", 0),
            "r2": st.get("chunksR2", 0),
            "r3": st.get("chunksR3", 0),
            "queued": st.get("queued", 0),
            "inFlight": st.get("inFlight", 0),
            "upQ": st.get("uploadQueueDepth", 0),
            "pLoaded": p.get("chunksLoaded", 0) if p else 0,
            "pBatches": p.get("activeBatchedMeshes", 0) if p else 0,
            "pUpQ": p.get("uploadQueueDepth", 0) if p else 0,
            "pPending": p.get("pendingBuilds", 0) if p else 0,
            "pPlacements": p.get("placements", 0) if p else 0,
        }
        count = last_stats["r1"] + last_stats["r2"] + last_stats["r3"]
        key = f"{count},{last_stats['pLoaded']},{last_stats['pBatches']},{last_stats['upQ']},{last_stats['tris']}"
        if key == prev_key:
            unchanged += 1
        else:
            unchanged = 0
            prev_key = key
        if (
            last_stats["tris"] >= 15000
            and not last_stats["queued"]
            and not last_stats["inFlight"]
            and not last_stats["upQ"]
            and last_stats["pUpQ"] <= 1
            and last_stats["pPending"] == 0
            and last_stats["pLoaded"] >= count
            and unchanged >= 2
        ):
            status = "settled"
            break
    return status, last_stats

def grab_canvas_png(page, png_path):
    data_url = page.evaluate("""() => new Promise(resolve => {
        requestAnimationFrame(() => {
            const c = document.querySelector('canvas');
            resolve(c ? c.toDataURL('image/png') : '');
        });
    })""")
    if not data_url.startswith("data:image/png;base64,"):
        raise RuntimeError("canvas.toDataURL returned empty/invalid data")
    raw = base64.b64decode(data_url.split(",", 1)[1])
    if len(raw) < 8000:
        raise RuntimeError(f"tiny PNG ({len(raw)} bytes)")
    png_path.write_bytes(raw)
    return len(raw)

done = 0
failed = 0

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, args=args)
    ctx = browser.new_context(viewport={"width": WIDTH, "height": HEIGHT})
    page = ctx.new_page()
    page.set_default_timeout(180000)
    errors = []
    page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)[:250]))
    page.on("console", lambda m: errors.append(m.text[:250]) if m.type == "error" else None)

    try:
        first = cam_jobs[0]["cam"]
        init_t = cam_jobs[0]["needed"][0]["t"]
        init_qs = f"/?pos={first['x']},{first['z']}&alt={first['alt']}&heading={first['heading']}&pitch={first['pitch']}&t={init_t}&tier={TIER}&rd={RD}&auto=1&pr=1"
        t0 = time.time()
        print(f"Booting engine once at {first['id']} (t={init_t})...", flush=True)
        page.goto(BASE + init_qs, wait_until="domcontentloaded", timeout=90000)
        st_init, stats_init = wait_settle(page, WAIT_INIT, 2500)
        if not page.evaluate("() => Boolean(window.__jwSky?.setCameraPos)"):
            raise RuntimeError("Engine did not expose __jwSky within WAIT_INIT")
        print(f"Engine booted in {time.time()-t0:.1f}s ({st_init}, tris={stats_init['tris'] if stats_init else 0}, err={len(errors)})", flush=True)

        for ji, job in enumerate(cam_jobs):
            if done >= MAX_SHOTS:
                break
            cam = job["cam"]
            if ji == 0:
                st_cam = st_init
            else:
                page.evaluate(
                    "({x,y,z,h,p}) => window.__jwSky.setCameraPos(x, y, z, h, p)",
                    {"x": cam["x"], "y": cam["alt"], "z": cam["z"], "h": cam["heading"], "p": cam["pitch"]},
                )
                st_cam, _ = wait_settle(page, WAIT_CAM, 1000)

            for ti, item in enumerate(job["needed"]):
                if done >= MAX_SHOTS:
                    break
                t_shot = time.time()
                try:
                    if not (ji == 0 and ti == 0):
                        page.evaluate("(h) => window.__jwSky.setTime(h)", item["t"])
                        # Give one rAF for sky/lighting uniforms to update before grab
                        page.evaluate("() => new Promise(r => requestAnimationFrame(r))")
                    st_now = page.evaluate("""() => {
                        const st = window.__ENGINE_STATS;
                        const p = window.__PART2_DEBUG?.getStats?.() || window.__PART2_DEBUG;
                        return {
                            tris: st?.triangles ?? 0,
                            draws: st?.drawCalls ?? 0,
                            pLoaded: p?.chunksLoaded ?? 0,
                            pBatches: p?.activeBatchedMeshes ?? 0,
                            pPlacements: p?.placements ?? 0,
                        };
                    }""")
                    if st_now["tris"] < 5000:
                        raise RuntimeError(f"low tris={st_now['tris']}")
                    nbytes = grab_canvas_png(page, item["png"])
                    item["json"].write_text(json.dumps({
                        "name": item["name"],
                        "phase": PHASE,
                        "tod": item["tod"],
                        "t": item["t"],
                        "cam": cam,
                        "status": st_cam,
                        "elapsedMs": int((time.time() - t_shot) * 1000),
                        "bytes": nbytes,
                        "stats": st_now,
                        "errors": errors[:5],
                    }, indent=2))
                    done += 1
                    print(f"[{done}/{min(total_shots, MAX_SHOTS)}] {item['name']} {st_cam} {time.time()-t_shot:.1f}s {nbytes//1024}KB tris={st_now['tris']} batches={st_now['pBatches']}", flush=True)
                except Exception as ex:
                    failed += 1
                    print(f"FAIL {item['name']}: {ex}", flush=True)
    finally:
        ctx.close()
        browser.close()

print(f"Done: {done} ok, {failed} failed", flush=True)
if failed > 0:
    sys.exit(1)
