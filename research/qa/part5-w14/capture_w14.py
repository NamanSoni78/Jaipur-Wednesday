#!/usr/bin/env python3
"""
Fast clustered SwiftShader capture harness for Part 5 W14 (z19).
Groups cameras by chunk cluster so each cluster loads WebGL/WASM/textures ONCE,
then sweeps cameras & times-of-day via window.__jwSky.setCameraPos + setTime!
"""
from __future__ import annotations

import array
import base64
import hashlib
import json
import math
import os
import re
import sys
import time
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlencode

from PIL import Image
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[3]
HEIGHTMAP = REPO / "public" / "world" / "heightmap.bin"
HOURS = {"day": 10.5, "golden": 17.5, "night": 21.5, "dawn": 6.5}

_raw = HEIGHTMAP.read_bytes()
_hm = array.array("H")
_hm.frombytes(_raw[: 1024 * 1024 * 2])


def elev(x: float, z: float) -> float:
    fx = ((x + 4000.0) * 1023.0) / 8000.0
    fz = ((z + 4000.0) * 1023.0) / 8000.0
    i = min(1022, max(0, math.floor(fx)))
    j = min(1022, max(0, math.floor(fz)))
    u = min(1.0, max(0.0, fx - i))
    v = min(1.0, max(0.0, fz - j))
    p00 = _hm[1024 * j + i] * 0.01
    p10 = _hm[1024 * j + i + 1] * 0.01
    p01 = _hm[1024 * (j + 1) + i] * 0.01
    p11 = _hm[1024 * (j + 1) + i + 1] * 0.01
    return ((1.0 - u) * p00 + u * p10) * (1.0 - v) + ((1.0 - u) * p01 + u * p11) * v


def image_metrics(png_path: Path) -> dict:
    im = Image.open(png_path).convert("RGB")
    w, h = im.size
    data = im.tobytes()
    n = w * h
    hist = [0] * 256
    crushed = 0
    clipped = 0
    luma_sum = 0.0
    for idx in range(0, len(data), 3):
        r, g, b = data[idx], data[idx + 1], data[idx + 2]
        luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
        luma_sum += luma
        hist[int(luma + 0.5)] += 1
        if r < 12 and g < 12 and b < 12:
            crushed += 1
        if r >= 254 or g >= 254 or b >= 254:
            clipped += 1

    def quantile(q: float) -> int:
        acc = 0
        target = q * n
        for lv, c in enumerate(hist):
            acc += c
            if acc >= target:
                return lv
        return 255

    return {
        "width": w,
        "height": h,
        "mean": round(luma_sum / n, 2),
        "l10": quantile(0.10),
        "l50": quantile(0.50),
        "l90": quantile(0.90),
        "allBelow12": round(100.0 * crushed / n, 2),
        "anyClipped": round(100.0 * clipped / n, 2),
    }


INIT_JS = """
(() => {
  const _getCtx = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function(type, attrs) {
    if (type === 'webgl2' || type === 'webgl') {
      attrs = Object.assign({}, attrs || {}, { preserveDrawingBuffer: true });
    }
    return _getCtx.call(this, type, attrs);
  };
  let seed = 0x4a575021;
  Math.random = () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
  let frames = 0;
  function bump() { frames++; requestAnimationFrame(bump); }
  requestAnimationFrame(bump);
  window.__W14_SAMPLE = () => ({
    st: window.__ENGINE_STATS || null,
    p: window.__PART2_DEBUG || null,
    hasSky: !!window.__jwSky,
    frames,
  });
})();
"""

CAPTURE_JS = """
() => {
  const glCanvas = document.querySelector('.jw-root canvas:not(.jw-grade)') || document.querySelector('canvas');
  if (!glCanvas) return null;
  const gradeCanvas = document.querySelector('canvas.jw-grade');
  if (!gradeCanvas) return glCanvas.toDataURL('image/png');
  const out = document.createElement('canvas');
  out.width = glCanvas.width;
  out.height = glCanvas.height;
  const ctx = out.getContext('2d');
  ctx.drawImage(glCanvas, 0, 0);
  ctx.drawImage(gradeCanvas, 0, 0, out.width, out.height);
  return out.toDataURL('image/png');
}
"""


def wait_settled(page, wait_sec: float) -> tuple[str, dict]:
    t0 = time.time()
    seen = False
    unchanged = 0
    last_key = ""
    last_state = {}
    while time.time() - t0 < wait_sec:
        page.wait_for_timeout(250)
        state = page.evaluate("() => window.__W14_SAMPLE ? window.__W14_SAMPLE() : null")
        if not state or not state.get("st"):
            continue
        last_state = state
        st = state["st"]
        p = state.get("p") or {}
        frames = state.get("frames", 0)
        if not seen and st.get("chunksR1") and p.get("activeBatchedMeshes"):
            seen = True
        count = (st.get("chunksR1", 0) or 0) + (st.get("chunksR2", 0) or 0) + (st.get("chunksR3", 0) or 0)
        cur = f"{count},{p.get('chunksLoaded')},{p.get('activeBatchedMeshes')},{p.get('uploadQueueDepth')},{st.get('uploadQueueDepth')}"
        if cur != last_key:
            unchanged = frames
            last_key = cur
        if (
            not seen
            or (st.get("triangles", 0) or 0) < 5000
            or st.get("queued")
            or p.get("uploadQueueDepth")
            or (p.get("chunksLoaded", 0) or 0) < count
            or (p.get("pendingBuilds", 0) or 0) > 0
        ):
            continue
        if frames - unchanged >= 2 and not st.get("inFlight") and not st.get("uploadQueueDepth"):
            return "settled", state
    return "timeout", last_state


def cluster_key(cam: dict) -> str:
    ch = cam.get("chunk", "misc")
    if ch == "external":
        return cam["id"]
    return ch


def main() -> None:
    root = os.environ.get("BASE", "http://localhost:3114")
    out_dir = Path(os.environ.get("OUT", "research/qa/part5-w14/before"))
    cam_file = Path(os.environ.get("CAMS", "research/qa/part5-w14/cameras.json"))
    width = int(os.environ.get("WIDTH", "480"))
    height = int(os.environ.get("HEIGHT", "270"))
    periods = [p for p in os.environ.get("PERIODS", "day").split(",") if p]
    pick = re.compile(os.environ["PICK"]) if os.environ.get("PICK") else None
    grade_debug = os.environ.get("GRADE_DEBUG", "")
    tier = os.environ.get("TIER", "low")
    default_rd = int(os.environ.get("RD", "280"))
    wait_sec = float(os.environ.get("WAIT", "45"))
    move_wait = float(os.environ.get("MOVE_WAIT", "9"))
    force = bool(os.environ.get("FORCE"))
    inc_sky = bool(os.environ.get("SKYLINES"))
    inc_close = bool(os.environ.get("CLOSEUPS"))
    only_sky = bool(os.environ.get("ONLY_SKYLINES"))
    only_close = bool(os.environ.get("ONLY_CLOSEUPS"))

    spec = json.loads(cam_file.read_text(encoding="utf-8"))
    cams = []
    if not only_sky and not only_close:
        cams.extend(spec.get("grid", []))
    if inc_sky or only_sky:
        cams.extend(spec.get("skylines", []))
    if inc_close or only_close:
        cams.extend(spec.get("closeups", []))

    grouped: dict[str, list[tuple[dict, str, str]]] = defaultdict(list)
    total_jobs = 0
    for c in cams:
        ps = c.get("periods") or periods
        for period in ps:
            name = f"{c['id']}__{period}" + (f"_f4m{grade_debug}" if grade_debug else "")
            if pick and not pick.search(name):
                continue
            png_path = out_dir / f"{name}.png"
            json_path = out_dir / f"{name}.json"
            if not force and png_path.exists() and json_path.exists():
                continue
            grouped[cluster_key(c)].append((c, period, name))
            total_jobs += 1

    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"Capturing {total_jobs} shots across {len(grouped)} clusters -> {out_dir} ({width}x{height}, tier={tier}, rd={default_rd})", flush=True)
    if total_jobs == 0:
        return

    ok = 0
    fail = 0
    done = 0

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            headless=True,
            args=[
                "--disable-dev-shm-usage",
                "--enable-precise-memory-info",
                "--disable-background-timer-throttling",
                "--enable-webgl",
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--no-sandbox",
            ],
        )

        for cname, items in grouped.items():
            first_cam, first_period, _ = items[0]
            alt0 = round(elev(first_cam["x"], first_cam["z"]) + first_cam["dy"], 2)
            rd = max(c.get("rd", default_rd) for c, _, _ in items)
            params = {
                "auto": "1",
                "pos": f"{first_cam['x']},{first_cam['z']}",
                "alt": str(alt0),
                "heading": str(first_cam["heading"]),
                "pitch": str(first_cam["pitch"]),
                "tier": tier,
                "t": str(HOURS.get(first_period, 10.5)),
                "pr": "1",
                "rd": str(rd),
                "doy": "80",
                "lunar": "0.5",
            }
            if grade_debug:
                params["gradeDebug"] = grade_debug
            url = f"{root}/?{urlencode(params)}"

            ctx = browser.new_context(viewport={"width": width, "height": height})
            page = ctx.new_page()
            errors: list[str] = []

            try:
                page.add_init_script(INIT_JS)
                page.on("console", lambda m: errors.append(m.text[:300]) if m.type == "error" else None)
                page.on("pageerror", lambda e: errors.append(f"pageerror: {str(e)[:300]}"))

                t_load = time.time()
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                status0, sample0 = wait_settled(page, wait_sec)
                print(f"Cluster {cname}: loaded {status0} in {time.time()-t_load:.1f}s ({len(items)} shots, rd={rd})", flush=True)

                prev_xz = (first_cam["x"], first_cam["z"])
                for i_shot, (cam, period, name) in enumerate(items):
                    done += 1
                    t_shot = time.time()
                    alt = round(elev(cam["x"], cam["z"]) + cam["dy"], 2)
                    hour = HOURS.get(period, 10.5)
                    cur_xz = (cam["x"], cam["z"])
                    if i_shot > 0:
                        page.evaluate(
                            "([x,y,z,h,p,t]) => { window.__jwSky.setCameraPos(x,y,z,h,p); window.__jwSky.setTime(t); }",
                            [cam["x"], alt, cam["z"], cam["heading"], cam["pitch"], hour],
                        )
                        if cur_xz == prev_xz:
                            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                            status = status0
                            sample = page.evaluate("() => window.__W14_SAMPLE ? window.__W14_SAMPLE() : {}")
                        else:
                            status, sample = wait_settled(page, move_wait)
                    else:
                        page.wait_for_timeout(2500)
                        status = status0
                        sample = sample0 or page.evaluate("() => window.__W14_SAMPLE ? window.__W14_SAMPLE() : {}")
                    prev_xz = cur_xz

                    page.evaluate("() => new Promise(r => requestAnimationFrame(r))")
                    data_url = page.evaluate(CAPTURE_JS)
                    if not data_url:
                        raise RuntimeError("No canvas found")
                    raw = base64.b64decode(data_url.split(",", 1)[1])
                    png_path = out_dir / f"{name}.png"
                    json_path = out_dir / f"{name}.json"
                    png_path.write_bytes(raw)
                    metrics = image_metrics(png_path)
                    sha256 = hashlib.sha256(raw).hexdigest()
                    st = (sample or {}).get("st") or {}
                    p = (sample or {}).get("p") or {}
                    meta = {
                        "name": name,
                        "camera": cam,
                        "period": period,
                        "t": hour,
                        "tier": tier,
                        "alt": alt,
                        "status": status,
                        "elapsedSec": round(time.time() - t_shot, 1),
                        "sha256": sha256,
                        "metrics": metrics,
                        "triangles": st.get("triangles", 0),
                        "drawCalls": st.get("drawCalls", 0),
                        "chunksLoaded": p.get("chunksLoaded", 0),
                        "placements": p.get("placements", 0),
                        "backend": p.get("backend", "unknown"),
                        "errorCount": len(errors),
                        "errors": errors[:5],
                    }
                    json_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
                    print(
                        f"[{done}/{total_jobs}] {status.upper()} {name} ({meta['elapsedSec']}s) tris={meta['triangles']} L50={metrics['l50']} blk={metrics['allBelow12']}% errs={len(errors)}",
                        flush=True,
                    )
                    ok += 1
            except Exception as exc:
                print(f"Cluster {cname} FAIL: {exc}", flush=True)
                fail += len(items)
            finally:
                ctx.close()

        browser.close()

    print(f"Done: {ok} ok, {fail} failed", flush=True)
    sys.exit(1 if fail > 0 else 0)


if __name__ == "__main__":
    main()
