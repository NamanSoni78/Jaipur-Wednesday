#!/usr/bin/env python3
"""
Fast single-session Playwright WebGL capture harness for Part 5 W25 (z30).
Uses preserveDrawingBuffer + canvas.toDataURL('image/png') + window.__jwSky
so chunks stay warm in memory and day/golden/night switches take ~1s.
"""
import argparse
import base64
import json
import os
import struct
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path("/dev/shm/jw/Jaipur-Wednesday")
CAMERAS_FILE = ROOT / "research/qa/part5-w25/cameras.json"
HEIGHTMAP_FILE = ROOT / "public/world/heightmap.bin"
OUT_BASE = ROOT / "research/qa/part5-w25"

BEFORE_PAIRS = [
    ("lm01_statue_circle_hero", "night", 21.5),
    ("lm04_central_park_fountain", "golden", 17.5),
    ("gd01_central_park_west", "day", 10.0),
    ("st01_bhagwandas_north", "day", 10.0),
    ("st06_tonk_road_north", "night", 21.5),
    ("lm06_surya_hospital", "day", 10.0),
    ("ix02_vivekanand_roundabout", "golden", 17.5),
    ("cu16_worst_burial_spot", "day", 10.0),
    ("st09_bapu_nagar_lanes", "golden", 17.5),
    ("st12_adarsh_nagar_marg", "day", 10.0),
]

TOD_MAP = [
    ("golden", 17.5),
    ("night", 21.5),
    ("day", 10.0),
]

INIT_SCRIPT = """
(() => {
  const orig = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function(type, attrs) {
    if (type === 'webgl' || type === 'webgl2' || type === 'experimental-webgl') {
      attrs = Object.assign({}, attrs || {}, { preserveDrawingBuffer: true });
    }
    return orig.call(this, type, attrs);
  };
})();
"""


class Heightmap:
    def __init__(self, path: Path, side: float = 8000.0):
        import math
        raw = path.read_bytes()
        self.n = int(round(math.sqrt(len(raw) // 2)))
        self.side = side
        self.samples = struct.unpack(f"<{self.n * self.n}H", raw)

    def sample(self, x: float, z: float) -> float:
        import math
        def axis(coord):
            f = ((coord + self.side / 2.0) / self.side) * (self.n - 1)
            i = max(0, min(int(math.floor(f)), self.n - 2))
            u = max(0.0, min(1.0, f - i))
            return i, u
        ix, u = axis(x)
        iz, v = axis(z)
        i = iz * self.n + ix
        a = float(self.samples[i])
        b = float(self.samples[i + 1])
        c = float(self.samples[i + self.n])
        d = float(self.samples[i + self.n + 1])
        top = a + (b - a) * u
        bot = c + (d - c) * u
        return (top + (bot - top) * v) / 100.0


def build_url(base_url: str, cam: dict, t_hour: float, tier: str, rd: int) -> str:
    return (
        f"{base_url}/?pos={cam['x']:.1f},{cam['z']:.1f}"
        f"&alt={cam['alt']:.2f}"
        f"&heading={cam['heading']}"
        f"&pitch={cam['pitch']}"
        f"&t={t_hour}"
        f"&tier={tier}"
        f"&rd={rd}"
        f"&auto=1&pr=1"
    )


def wait_engine_ready(page, max_wait_s: float = 40.0):
    t0 = time.time()
    while time.time() - t0 < max_wait_s:
        try:
            ready = page.evaluate("""() => {
                const c = document.querySelector('canvas');
                const sky = window.__jwSky;
                return { ok: !!(c && c.width > 0 && sky && sky.setCameraPos && sky.setTime) };
            }""")
            if ready.get("ok"):
                return True
        except Exception:
            pass
        time.sleep(0.5)
    return False


def wait_frames_and_stream(page, wait_s: float = 3.5, raf_count: int = 3):
    if wait_s > 0:
        time.sleep(wait_s)
    page.evaluate(f"""() => new Promise(resolve => {{
        let n = {raf_count};
        function tick() {{
            if (--n <= 0) resolve();
            else requestAnimationFrame(tick);
        }}
        requestAnimationFrame(tick);
    }})""")


def grab_canvas_png(page, out_path: Path) -> int:
    data_url = page.evaluate("""() => {
        const c = document.querySelector('canvas');
        if (!c || c.width === 0 || c.height === 0) return '';
        return c.toDataURL('image/png');
    }""")
    if not data_url or not data_url.startswith("data:image/png;base64,"):
        raise RuntimeError("Empty canvas dataURL")
    raw = base64.b64decode(data_url.split(",", 1)[1])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        import io
        from PIL import Image
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        im = im.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
        im.save(out_path, format="PNG", optimize=True)
        return out_path.stat().st_size
    except Exception:
        out_path.write_bytes(raw)
        return len(raw)


def capture_batch(jobs, base_url, tier, rd, width, height, settle_s, restart_every=36, force=False):
    hm = Heightmap(HEIGHTMAP_FILE)
    ok = 0
    fail = 0
    with sync_playwright() as p:
        browser = None
        context = None
        page = None
        booted = False
        last_cam_name = None

        def open_browser(first_cam, first_t):
            nonlocal browser, context, page, booted, last_cam_name
            if browser:
                try:
                    browser.close()
                except Exception:
                    pass
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-dev-shm-usage",
                    "--use-gl=angle",
                    "--use-angle=swiftshader",
                    "--enable-webgl",
                    "--ignore-gpu-blocklist",
                    "--js-flags=--max-old-space-size=768",
                ],
            )
            context = browser.new_context(viewport={"width": width, "height": height})
            context.add_init_script(INIT_SCRIPT)
            page = context.new_page()
            url = build_url(base_url, first_cam, first_t, tier, rd)
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            if not wait_engine_ready(page, max_wait_s=45.0):
                raise RuntimeError("Engine did not become ready")
            # Extra settle on initial boot for WASM + initial chunks
            wait_frames_and_stream(page, wait_s=max(settle_s, 5.0), raf_count=4)
            booted = True
            last_cam_name = first_cam["name"]

        pending = []
        for cam, t_hour, out_path in jobs:
            if not force and out_path.exists() and out_path.stat().st_size > 12000:
                print(f"[SKIP] {out_path.name}", flush=True)
                ok += 1
            else:
                pending.append((cam, t_hour, out_path))

        if not pending:
            print(f"DONE: {ok} ok, 0 fail (all skipped)", flush=True)
            return True

        captured_since_restart = 0
        for idx, (cam, t_hour, out_path) in enumerate(pending):
            success = False
            for attempt in range(2):
                try:
                    if (not booted) or (captured_since_restart >= restart_every):
                        open_browser(cam, t_hour)
                        captured_since_restart = 0
                    else:
                        same_cam = (cam["name"] == last_cam_name)
                        y = cam["alt"]
                        page.evaluate(
                            """([x, y, z, h, p, t]) => {
                                window.__jwSky.setCameraPos(x, y, z, h, p);
                                window.__jwSky.setTime(t);
                            }""",
                            [cam["x"], y, cam["z"], cam["heading"], cam["pitch"], t_hour],
                        )
                        if same_cam:
                            wait_frames_and_stream(page, wait_s=0.6, raf_count=2)
                        else:
                            wait_frames_and_stream(page, wait_s=settle_s, raf_count=4)
                        last_cam_name = cam["name"]

                    sz = grab_canvas_png(page, out_path)
                    if sz < 5000:
                        raise RuntimeError(f"Suspiciously small PNG ({sz} bytes)")
                    print(f"[{idx+1}/{len(pending)}] OK {out_path.name} ({sz//1024} KB)", flush=True)
                    ok += 1
                    captured_since_restart += 1
                    success = True
                    break
                except Exception as e:
                    print(f"[{idx+1}/{len(pending)}] RETRY {out_path.name} attempt={attempt+1} err={str(e)[:120]}", flush=True)
                    booted = False
                    time.sleep(1.5)
            if not success:
                print(f"[{idx+1}/{len(pending)}] FAIL {out_path.name}", flush=True)
                fail += 1

        if browser:
            try:
                browser.close()
            except Exception:
                pass
    print(f"DONE: {ok} ok, {fail} fail (total {len(jobs)})", flush=True)
    return fail == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["before", "after_pairs", "full", "subset"], required=True)
    ap.add_argument("--port", type=int, default=3025)
    ap.add_argument("--tier", default="low")
    ap.add_argument("--rd", type=int, default=320)
    ap.add_argument("--width", type=int, default=768)
    ap.add_argument("--height", type=int, default=480)
    ap.add_argument("--settle", type=float, default=3.5)
    ap.add_argument("--restart-every", type=int, default=45)
    ap.add_argument("--tods", default="day,golden,night")
    ap.add_argument("--names", default="")
    ap.add_argument("--outdir", default="")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--limit", type=int, default=999)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    cams = json.load(open(CAMERAS_FILE))
    by_name = {c["name"]: c for c in cams}
    base_url = f"http://127.0.0.1:{args.port}"

    jobs = []
    if args.mode == "before":
        out_dir = Path(args.outdir) if args.outdir else (OUT_BASE / "before_after")
        for name, tod, t_h in BEFORE_PAIRS:
            jobs.append((by_name[name], t_h, out_dir / f"{name}_{tod}_BEFORE.png"))
    elif args.mode == "after_pairs":
        out_dir = Path(args.outdir) if args.outdir else (OUT_BASE / "before_after")
        for name, tod, t_h in BEFORE_PAIRS:
            jobs.append((by_name[name], t_h, out_dir / f"{name}_{tod}_AFTER.png"))
    elif args.mode == "full":
        out_dir = Path(args.outdir) if args.outdir else (OUT_BASE / "after_grid")
        tods = [t.strip() for t in args.tods.split(",") if t.strip()]
        # Group by camera so day->golden->night share loaded chunks!
        for cam in cams:
            for tod, t_h in TOD_MAP:
                if tod in tods:
                    jobs.append((cam, t_h, out_dir / f"{cam['name']}_{tod}.png"))
    elif args.mode == "subset":
        out_dir = Path(args.outdir) if args.outdir else (OUT_BASE / "iter_grid")
        tods = [t.strip() for t in args.tods.split(",") if t.strip()]
        names = [n.strip() for n in args.names.split(",") if n.strip()]
        for name in names:
            if name in by_name:
                for tod, t_h in TOD_MAP:
                    if tod in tods:
                        jobs.append((by_name[name], t_h, out_dir / f"{name}_{tod}.png"))

    jobs = jobs[args.start : args.start + args.limit]
    if not jobs:
        print("No jobs to run.")
        return
    ok = capture_batch(jobs, base_url, args.tier, args.rd, args.width, args.height, args.settle, args.restart_every, args.force)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
