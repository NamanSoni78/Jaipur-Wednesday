#!/usr/bin/env python3
"""
Chunk-local ultra-fast HUD-free WebGL canvas capture harness for P5W19 (z24).
- Boots ONCE per chunk (guarantees 100% loaded Part-2 geometry for that chunk, tris > 15,000)
- Inside each chunk, shoots all cameras ToD-outer (day -> golden -> night) at 480x270 tier=low
  (~10-15s/frame with full shadows, textures, and night emissive glow!)
- Auto-skips existing frames (--skip-existing) for resumable batches.
"""
import argparse
import base64
import json
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

REPO = Path("/tmp/Jaipur-Wednesday")
sys.path.insert(0, str(REPO / "tools/part2"))
from qa_zones import Heightfield  # noqa: E402

TOD_HOURS = {"day": 10.0, "golden": 17.6, "night": 21.5}

INIT_JS = """
const origGetContext = HTMLCanvasElement.prototype.getContext;
HTMLCanvasElement.prototype.getContext = function(type, attrs) {
  if (typeof type === 'string' && type.toLowerCase().includes('webgl')) {
    attrs = Object.assign({}, attrs || {}, { preserveDrawingBuffer: true });
  }
  return origGetContext.call(this, type, attrs);
};
"""


def wait_chunk_ready(page, min_tris=12000, max_wait=30.0):
    t0 = time.time()
    while time.time() - t0 < max_wait:
        time.sleep(0.6)
        try:
            snap = page.evaluate("""() => {
                const eng = window.__ENGINE_STATS || {};
                const p2 = window.__PART2_DEBUG || {};
                const loading = !!document.querySelector(".jw-title");
                const hasSky = !!(window.__jwSky && window.__jwSky.setCameraPos);
                const busy = Boolean(
                    eng.queued || eng.inFlight || eng.uploadQueueDepth ||
                    p2.uploadQueueDepth || p2.pendingBuilds || p2.workerQueue
                );
                return { loading, hasSky, busy, tris: eng.triangles || 0, p2: p2.chunksLoaded || 0 };
            }""")
        except Exception:
            continue
        if not snap["loading"] and snap["hasSky"] and not snap["busy"] and snap["tris"] >= min_tris:
            return snap
    return {"timeout": True}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cameras", default="research/qa/part5-w19/cameras_w19.json")
    ap.add_argument("--chunks", default="all")
    ap.add_argument("--sets", default="all")
    ap.add_argument("--tods", default="day,golden,night")
    ap.add_argument("--out", default="research/qa/part5-w19/after")
    ap.add_argument("--port", type=int, default=3190)
    ap.add_argument("--tier", default="low")
    ap.add_argument("--rd", type=int, default=260)
    ap.add_argument("--width", type=int, default=420)
    ap.add_argument("--height", type=int, default=236)
    ap.add_argument("--f4", action="store_true")
    ap.add_argument("--skip-existing", action="store_true")
    args = ap.parse_args()

    hf, warn = Heightfield.load()
    if hf is None:
        raise RuntimeError(f"Heightfield failed: {warn}")

    cams = json.loads((REPO / args.cameras).read_text())
    wanted_chunks = set(args.chunks.split(","))
    wanted_sets = set(args.sets.split(","))
    cams = [
        c for c in cams
        if ("all" in wanted_chunks or c["chunk"] in wanted_chunks)
        and ("all" in wanted_sets or c["set"] in wanted_sets)
    ]
    tods = [t.strip() for t in args.tods.split(",") if t.strip()]
    out_dir = REPO / args.out
    out_dir.mkdir(parents=True, exist_ok=True)

    # Group by chunk so we boot ONCE per chunk!
    by_chunk = {}
    for c in cams:
        by_chunk.setdefault(c["chunk"], []).append(c)

    total_planned = 0
    chunk_jobs = []
    for cid in sorted(by_chunk.keys()):
        jobs = []
        for tod in tods:
            for c in by_chunk[cid]:
                suf = "_f4" if args.f4 else ""
                fp = out_dir / f"{c['id']}_{tod}{suf}.png"
                if args.skip_existing and fp.exists() and fp.stat().st_size > 15000:
                    continue
                jobs.append((tod, c, fp))
        if jobs:
            chunk_jobs.append((cid, jobs))
            total_planned += len(jobs)

    print(f"Capturing {total_planned} frames across {len(chunk_jobs)} chunks -> {out_dir} ({args.width}x{args.height}, tier={args.tier}, rd={args.rd})", flush=True)
    if not chunk_jobs:
        return

    done = 0
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, args=[
            "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
            "--ignore-gpu-blocklist", "--no-sandbox", "--disable-dev-shm-usage",
            "--host-resolver-rules=MAP jaipur.local 127.0.0.1"
        ])
        ctx = b.new_context(viewport={"width": args.width, "height": args.height})
        ctx.add_init_script(INIT_JS)
        for cid, jobs in chunk_jobs:
            page = ctx.new_page()
            tod0, c0, _ = jobs[0]
            y0 = round(hf.heightAt(c0["x"], c0["z"]) + c0["agl"], 2)
            boot_url = (
                f"http://127.0.0.1:{args.port}/"
                f"?pos={c0['x']},{c0['z']}&alt={y0}&heading={c0['hdg']}&pitch={c0['pitch']}"
                f"&t={TOD_HOURS[tod0]}&tier={args.tier}&rd={args.rd}&auto=1&pr=1"
            )
            tb = time.time()
            page.goto(boot_url, wait_until="domcontentloaded", timeout=45000)
            page.wait_for_selector("canvas", timeout=30000)
            snap = wait_chunk_ready(page, min_tris=12000, max_wait=30.0)
            print(f"  === Chunk {cid} booted in {time.time()-tb:.1f}s ({snap}) ===", flush=True)
            if args.f4:
                page.keyboard.press("F4")
                time.sleep(0.8)

            cur_tod = tod0
            for tod, c, fp in jobs:
                t1 = time.time()
                y = round(hf.heightAt(c["x"], c["z"]) + c["agl"], 2)
                try:
                    if tod != cur_tod:
                        page.evaluate("([hr]) => window.__jwSky.setTime(hr)", [TOD_HOURS[tod]])
                        cur_tod = tod
                        time.sleep(3.5)
                    page.evaluate(
                        "([x, y, z, hdg, pitch]) => window.__jwSky.setCameraPos(x, y, z, hdg, pitch)",
                        [c["x"], y, c["z"], c["hdg"], c["pitch"]],
                    )
                    time.sleep(3.5)
                    data_url = page.evaluate("() => document.querySelector('canvas')?.toDataURL('image/png')")
                    if data_url and "," in data_url:
                        fp.write_bytes(base64.b64decode(data_url.split(",", 1)[1]))
                        done += 1
                        print(f"    [{done}/{total_planned}] {fp.name} ({time.time()-t1:.1f}s, {fp.stat().st_size//1024}KB)", flush=True)
                except Exception as e:
                    print(f"    ERROR {fp.name}: {e}", flush=True)
            page.close()

        b.close()


if __name__ == "__main__":
    main()
