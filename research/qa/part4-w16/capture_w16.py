#!/usr/bin/env python3
"""
capture_w16.py — Fast, RAM-disciplined, verified headless /objectlab QA capture harness for Part 4 W16.
Auto-starts Next.js dev server if port 3000 is not listening, uses <=16-asset batches,
and verifies every asset's JSON + WebGL frame is loaded before screenshotting.
"""
import argparse
import json
import os
import signal
import subprocess
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_URL = "http://localhost:3000"
CATALOG_DIR = Path("public/assets/objects/catalog/signage")


def ensure_server():
    """Start Next.js dev server if localhost:3000/objectlab isn't responding. Returns Popen or None."""
    try:
        with urllib.request.urlopen(f"{BASE_URL}/objectlab", timeout=2) as r:
            if r.status == 200:
                return None
    except Exception:
        pass

    env = os.environ.copy()
    node20 = str(Path.home() / "node20" / "bin")
    env["PATH"] = f"{node20}:{env.get('PATH', '')}"
    log = open("/tmp/next_dev_w16.log", "ab")
    proc = subprocess.Popen(
        ["npm", "run", "dev", "--", "--port", "3000"],
        env=env,
        stdout=log,
        stderr=log,
        preexec_fn=os.setsid,
    )
    for _ in range(45):
        try:
            with urllib.request.urlopen(f"{BASE_URL}/objectlab", timeout=2) as r:
                if r.status == 200:
                    return proc
        except Exception:
            pass
        time.sleep(1)
    raise RuntimeError("Next.js dev server failed to start on port 3000")


def stop_server(proc):
    if proc is None:
        return
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
    except Exception:
        try:
            proc.terminate()
        except Exception:
            pass


def load_signage_ids(family=None):
    files = sorted(CATALOG_DIR.glob("*.json"))
    ids = []
    for f in files:
        oid = f.stem
        if family:
            parts = oid.split(".")
            if len(parts) < 2 or parts[1] != family:
                continue
        ids.append(oid)
    return ids


def is_emissive_recipe(oid):
    p = CATALOG_DIR / f"{oid}.json"
    if not p.exists():
        return False
    d = json.loads(p.read_text())
    return any(m.get("emissive") for m in d.get("materials", []))


def click_btn(page, label):
    page.evaluate(
        """(lbl) => {
            const btns = Array.from(document.querySelectorAll('button'));
            const b = btns.find(x => x.textContent && x.textContent.trim() === lbl);
            if (b) b.click();
        }""",
        label,
    )


def set_refcube(page, want_on):
    page.evaluate(
        """(want) => {
            const btns = Array.from(document.querySelectorAll('button'));
            const b = btns.find(x => x.textContent && x.textContent.trim() === '1M');
            if (!b) return;
            const isOn = b.classList.contains('active');
            if (isOn !== want) b.click();
        }""",
        want_on,
    )


def wait_frames(page, n=3):
    page.evaluate(
        f"""() => new Promise(resolve => {{
            let c = 0;
            function step() {{
                c++;
                if (c >= {n}) resolve(true);
                else requestAnimationFrame(step);
            }}
            requestAnimationFrame(step);
        }})"""
    )


def select_and_verify(page, oid, wait_ms=500):
    """Select oid via sidebar search+click and verify its JSON loaded; fallback to direct goto."""
    # Check if URL already has exact oid
    switched = False
    try:
        with page.expect_response(lambda r: f"{oid}.json" in r.url and r.status == 200, timeout=4000):
            page.evaluate(
                """(oid) => {
                    const inp = document.querySelector('input[placeholder*="search" i], input[type="search"], aside input');
                    if (inp) {
                        const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
                        setter.call(inp, oid);
                        inp.dispatchEvent(new Event('input', { bubbles: true }));
                    }
                }""",
                oid,
            )
            page.wait_for_timeout(150)
            clicked = page.evaluate(
                """(oid) => {
                    const btns = Array.from(document.querySelectorAll('aside button, button'));
                    const exact = btns.find(el => {
                        const t = (el.textContent || '').trim();
                        return t === oid || t.startsWith(oid + ' ') || t.includes(oid);
                    });
                    if (exact) { exact.click(); return true; }
                    return false;
                }""",
                oid,
            )
            if not clicked:
                raise RuntimeError("Sidebar button not found")
        switched = True
    except Exception:
        switched = False

    if not switched:
        page.goto(f"{BASE_URL}/objectlab?object={oid}&light=day&lod=0&refcube=1", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_function("() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)", timeout=60000)

    # Wait for textures + WebGL frames to finish uploading
    page.wait_for_timeout(wait_ms)
    wait_frames(page, 4)


def capture_pair_fast(asset_ids, out_dir, prefix="", wait_ms=500, batch_size=16, skip_existing=False):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    plan = []
    for oid in asset_ids:
        em = is_emissive_recipe(oid)
        shot2 = "night" if em else "golden"
        f1 = f"{prefix}{oid}__day.png"
        f2 = f"{prefix}{oid}__{shot2}.png"
        need1 = not (skip_existing and (out_dir / f1).exists())
        need2 = not (skip_existing and (out_dir / f2).exists())
        if need1 or need2:
            plan.append((oid, shot2, f1, f2, need1, need2))

    print(f"Fast-capturing {len(plan)} assets ({sum(int(x[4])+int(x[5]) for x in plan)} frames) into {out_dir}...", flush=True)
    if not plan:
        return []

    results = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--disable-gpu-sandbox",
                "--no-sandbox",
                "--disable-dev-shm-usage",
            ]
        )
        for b_start in range(0, len(plan), batch_size):
            batch = plan[b_start : b_start + batch_size]
            context = browser.new_context(viewport={"width": 1280, "height": 800})
            page = context.new_page()
            first_id = batch[0][0]
            url = f"{BASE_URL}/objectlab?object={first_id}&light=day&lod=0&refcube=1"
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_function("() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)", timeout=60000)
            page.wait_for_timeout(600)
            wait_frames(page, 4)

            for idx_in_b, (oid, shot2, f1, f2, need1, need2) in enumerate(batch):
                t0 = time.time()
                if idx_in_b > 0:
                    select_and_verify(page, oid, wait_ms=wait_ms)

                if need1:
                    click_btn(page, "DAY")
                    set_refcube(page, True)
                    page.wait_for_timeout(wait_ms)
                    wait_frames(page, 3)
                    stats = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
                    page.screenshot(timeout=60000, path=str(out_dir / f1))
                    results.append({"file": f1, "asset": oid, "shot": "day", "stats": stats})

                if need2:
                    set_refcube(page, False)
                    click_btn(page, "NIGHT" if shot2 == "night" else "GOLDEN")
                    page.wait_for_timeout(wait_ms)
                    wait_frames(page, 3)
                    stats = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
                    page.screenshot(timeout=60000, path=str(out_dir / f2))
                    results.append({"file": f2, "asset": oid, "shot": shot2, "stats": stats})

                dt = time.time() - t0
                if (idx_in_b + 1) % 4 == 0 or idx_in_b == len(batch) - 1:
                    print(f"  [batch {b_start//batch_size + 1}] {idx_in_b+1}/{len(batch)} {oid} ({dt:.1f}s)", flush=True)

            page.close()
            context.close()
        browser.close()

    meta_path = out_dir / "capture_meta.json"
    prev = json.loads(meta_path.read_text()) if meta_path.exists() else []
    meta_path.write_text(json.dumps(prev + results, indent=2) + "\n")
    print(f"Done: {len(results)} frames captured.", flush=True)
    return results


def capture_direct(jobs, out_dir, wait_ms=700, batch_size=12):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--disable-gpu-sandbox",
                "--no-sandbox",
                "--disable-dev-shm-usage",
            ]
        )
        for b_start in range(0, len(jobs), batch_size):
            batch = jobs[b_start : b_start + batch_size]
            context = browser.new_context(viewport={"width": 1280, "height": 800})
            page = context.new_page()
            for j in batch:
                url = f"{BASE_URL}{j['url']}"
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_function("() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready)", timeout=60000)
                page.wait_for_timeout(wait_ms)
                wait_frames(page, 4)
                stats = page.evaluate("() => window.__OBJECTLAB__?.stats ?? null")
                page.screenshot(timeout=60000, path=str(out_dir / j["file"]))
                results.append({**j, "stats": stats})
                print(f"  captured {j['file']}", flush=True)
            page.close()
            context.close()
        browser.close()
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", help="Filter signage sub-family")
    ap.add_argument("--ids", help="Comma-separated exact asset ids")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=["pair", "batch16", "lod2", "custom"], default="pair")
    ap.add_argument("--prefix", default="")
    ap.add_argument("--wait-ms", type=int, default=500)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--jobs-json", help="Custom jobs JSON file for mode=custom")
    args = ap.parse_args()

    proc = ensure_server()
    try:
        if args.mode == "custom":
            jobs = json.loads(Path(args.jobs_json).read_text())
            capture_direct(jobs, args.out, wait_ms=args.wait_ms, batch_size=args.batch_size)
            return

        if args.ids:
            ids = [x.strip() for x in args.ids.split(",") if x.strip()]
        else:
            ids = load_signage_ids(args.family)

        if args.mode == "pair":
            capture_pair_fast(ids, args.out, prefix=args.prefix, wait_ms=args.wait_ms, batch_size=args.batch_size, skip_existing=args.skip_existing)
        elif args.mode == "batch16":
            jobs = []
            for oid in ids:
                em = is_emissive_recipe(oid)
                light = "night" if em else "golden"
                jobs.append({"file": f"{args.prefix}{oid}__batch16_day.png", "asset": oid, "shot": "batch", "url": f"/objectlab?object={oid}&light=day&lod=0&batch=16"})
                jobs.append({"file": f"{args.prefix}{oid}__batch16_{light}.png", "asset": oid, "shot": "batch", "url": f"/objectlab?object={oid}&light={light}&lod=0&batch=16"})
            capture_direct(jobs, args.out, wait_ms=args.wait_ms, batch_size=8)
        elif args.mode == "lod2":
            jobs = [{"file": f"{args.prefix}{oid}__lod2.png", "asset": oid, "shot": "lod2", "url": f"/objectlab?object={oid}&light=day&lod=2"} for oid in ids]
            capture_direct(jobs, args.out, wait_ms=args.wait_ms, batch_size=12)
    finally:
        stop_server(proc)


if __name__ == "__main__":
    main()
