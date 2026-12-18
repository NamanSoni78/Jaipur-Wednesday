#!/usr/bin/env python3
"""Fast Python Playwright V2 capture harness for z21 (Part 5 W16)."""
import base64
import json
import os
import re
import struct
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path("/tmp/jw-w16")
BASE = os.environ.get("BASE", "http://127.0.0.1:3167")
OUT = Path(os.environ.get("OUT", str(ROOT / "research/qa/part5-w16/after")))
WIDTH = int(os.environ.get("WIDTH", "800"))
HEIGHT = int(os.environ.get("HEIGHT", "500"))
TIER = os.environ.get("TIER", "low")
RD = int(os.environ.get("RD", "420"))
WAIT_S = int(os.environ.get("WAIT", "55"))
PICK = re.compile(os.environ["PICK"]) if os.environ.get("PICK") else None
FORCE = os.environ.get("FORCE", "0") == "1"

# Use exact Heightfield from rebuild_z21.py
sys.path.insert(0, str(ROOT / "research/qa/part5-w16"))
from rebuild_z21 import Heightfield
_hf = Heightfield(ROOT / "public/world/heightmap.bin")
def elev(x, z):
    return _hf.ground(x, z)

# Load camera table directly from capture_w16.mjs
cap_src = (ROOT / "research/qa/part5-w16/capture_w16.mjs").read_text()
CAMS = []
for m in re.finditer(r'\["([a-z0-9_]+)",\s*([0-9.]+),\s*([0-9.]+),\s*([0-9.]+),\s*([0-9.-]+),\s*([0-9.-]+),\s*([0-9.]+),\s*"([^"]+)"\]', cap_src):
    CAMS.append((m.group(1), float(m.group(2)), float(m.group(3)), float(m.group(4)), float(m.group(5)), float(m.group(6)), int(float(m.group(7))), m.group(8)))

HOURS = {"day": 10, "golden": 17.5, "night": 21.5}
TODS = [t.strip() for t in os.environ.get("TODS", "day,golden,night").split(",") if t.strip()]

groups = []
for c in CAMS:
    alt = round(elev(c[1], c[2]) + c[3], 2)
    tods = []
    for tod in TODS:
        sid = f"{c[0]}_{tod}"
        if PICK and not PICK.search(sid):
            continue
        if not FORCE and (OUT / f"{sid}.png").exists():
            print(f"[skip] {sid}")
            continue
        tods.append((sid, tod, HOURS[tod]))
    if tods:
        groups.append((c[0], c[1], c[2], alt, c[4], c[5], min(c[6], RD), c[7], tods))

OUT.mkdir(parents=True, exist_ok=True)
total = sum(len(g[8]) for g in groups)
print(f"V2 Capture: {len(groups)} cams, {total} shots @ {WIDTH}x{HEIGHT} tier={TIER} rd={RD} -> {OUT}", flush=True)
if total == 0:
    sys.exit(0)

CHROMIUM_ARGS = [
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--ignore-gpu-blocklist",
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--disable-gpu-sandbox",
]
EXEC_PATH = "/home/spark/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell"

GL_PROFILE_JS = (ROOT / "tools/qa/v021/gl-profile.mjs").read_text().replace("export function profile()", "function profile()") + "\nprofile();"

def wait_settle(page, max_wait=65, min_frames=2):
    deadline = time.time() + max_wait
    last_key = ""
    unchanged = 0
    seen = False
    while time.time() < deadline:
        page.wait_for_timeout(700)
        try:
            state = page.evaluate("() => window.__QA_SAMPLE ? window.__QA_SAMPLE() : null")
        except Exception:
            continue
        if not state or not state.get("st"):
            continue
        s, p, t = state["st"], state.get("p"), state.get("title")
        cnt = (s.get("chunksR1") or 0) + (s.get("chunksR2") or 0) + (s.get("chunksR3") or 0)
        if not seen and s.get("chunksR1") and p and p.get("activeBatchedMeshes"):
            seen = True
        key = f"{cnt},{p.get('chunksLoaded') if p else 0},{p.get('activeBatchedMeshes') if p else 0},{p.get('uploadQueueDepth') if p else 0},{s.get('uploadQueueDepth')}"
        if key != last_key:
            unchanged = len(state.get("frames") or [])
            last_key = key
        if t or not seen or (s.get("triangles") or 0) < 10000 or s.get("queued") or (p and ((p.get("uploadQueueDepth") or 0) > 0 or (p.get("chunksLoaded") or 0) < cnt or (p.get("pendingBuilds") or 0) > 0)):
            continue
        if len(state.get("frames") or []) - unchanged >= min_frames and not s.get("inFlight") and not s.get("uploadQueueDepth"):
            return "settled", s, p
    return "timeout", None, None

def wait_raf(page, n=2):
    page.evaluate("""(n) => new Promise(res => {
        let left = n;
        const t = setTimeout(res, 15000);
        function step() { if (--left <= 0) { clearTimeout(t); res(); } else requestAnimationFrame(step); }
        requestAnimationFrame(step);
    })""", n)

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, executable_path=EXEC_PATH, args=CHROMIUM_ARGS)
    ctx = browser.new_context(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
    page = ctx.new_page()
    page.add_init_script(GL_PROFILE_JS)
    page.add_init_script("""(function() {
        const orig = HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext = function(type, attrs) {
            if (type === 'webgl2' || type === 'webgl') attrs = Object.assign({}, attrs || {}, { preserveDrawingBuffer: true });
            return orig.call(this, type, attrs);
        };
    })();""")
    bootstrapped = False
    done = 0
    for cam, x, z, alt, heading, pitch, rd, cat, tods in groups:
        if not bootstrapped:
            url = f"{BASE}/?auto=1&pos={x},{z}&alt={alt}&heading={heading}&pitch={pitch}&tier={TIER}&t={tods[0][2]}&pr=1&rd={rd}&doy=80&lunar=0.5"
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            page.add_style_tag(content=".jw-root>:not(canvas),nextjs-portal{visibility:hidden!important}")
            bootstrapped = True
            status, s, p = wait_settle(page, WAIT_S, 2)
        else:
            page.evaluate("([x,a,z,h,p,hr]) => { window.__jwSky.setCameraPos(x,a,z,h,p); window.__jwSky.setTime(hr); }", [x, alt, z, heading, pitch, tods[0][2]])
            status, s, p = wait_settle(page, min(WAIT_S, 45), 2)

        for ti, (sid, tod, hr) in enumerate(tods):
            t0 = time.time()
            if ti > 0:
                page.evaluate("(h) => window.__jwSky.setTime(h)", hr)
            wait_raf(page, 2)
            png_bytes = b""
            for _attempt in range(3):
                wait_raf(page, 2)
                data_url = page.evaluate("() => { const c = document.querySelector('canvas'); return c ? c.toDataURL('image/png') : null; }")
                if data_url:
                    png_bytes = base64.b64decode(data_url.split(",", 1)[1])
                    if len(png_bytes) > 25000:
                        break
                page.wait_for_timeout(1500)
            (OUT / f"{sid}.png").write_bytes(png_bytes)
            meta = {"id": sid, "cam": cam, "tod": tod, "pos": [x, alt, z], "heading": heading, "pitch": pitch, "status": status, "elapsedS": round(time.time() - t0, 1)}
            (OUT / f"{sid}.json").write_text(json.dumps(meta, indent=2) + "\n")
            done += 1
            print(f"[{done}/{total}] {sid} {status} {len(png_bytes)//1024}KB", flush=True)
    browser.close()
print("ALL DONE!", flush=True)
