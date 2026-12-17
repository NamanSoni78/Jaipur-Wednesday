#!/usr/bin/env python3
import json, os, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
QA = ROOT / "research/qa/part5-w23"
AFTER = QA / "after"
CAMS_FILE = sys.argv[1] if len(sys.argv) > 1 else "cameras_all.json"

def ensure_server():
    try:
        with urllib.request.urlopen("http://localhost:3023/", timeout=5) as r:
            if r.status == 200:
                return
    except Exception:
        pass
    slog = open("/tmp/w23_server.log", "a")
    subprocess.Popen(
        ["/home/spark/node22/bin/node", "node_modules/next/dist/bin/next", "start", "-p", "3023"],
        cwd=str(ROOT), stdout=slog, stderr=subprocess.STDOUT,
        stdin=subprocess.DEVNULL, start_new_session=True,
    )
    time.sleep(3)

cams = json.loads((QA / CAMS_FILE).read_text())
wanted = {f"{c['id']}_{t}.png" for c in cams for t in ("day", "golden", "night")}

for rnd in range(1, 15):
    done = len([x for x in AFTER.glob("*.png") if x.name in wanted and x.stat().st_size > 10000])
    print(f"[{CAMS_FILE} round {rnd}] done={done}/{len(wanted)}", flush=True)
    if done >= len(wanted):
        print(f"[{CAMS_FILE}] COMPLETE!", flush=True)
        break
    ensure_server()
    env = os.environ.copy()
    env.update({
        "BASE": "http://localhost:3023",
        "PHASE": "after",
        "CAMS_FILE": CAMS_FILE,
        "TODS": "day,golden,night",
        "TIER": "potato",
        "RD": "260",
        "WIDTH": "640",
        "HEIGHT": "360",
        "WAIT_INIT": "60",
        "WAIT_CAM": "12",
        "MAX_SHOTS": "48",
    })
    try:
        r = subprocess.run(["python3", str(QA / "capture_fast.py")], cwd=str(ROOT), env=env, timeout=600)
        print(f"[{CAMS_FILE} round {rnd}] exit={r.returncode}", flush=True)
    except subprocess.TimeoutExpired:
        print(f"[{CAMS_FILE} round {rnd}] batch timeout, recycling...", flush=True)
    time.sleep(1)
