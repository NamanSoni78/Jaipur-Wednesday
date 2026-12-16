#!/usr/bin/env python3
import json, os, subprocess, time, urllib.request
from pathlib import Path

ROOT = Path("/dev/shm/p5w23/Jaipur-Wednesday")
QA = ROOT / "research/qa/part5-w23"
AFTER = QA / "after"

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

cams = json.loads((QA / "cameras_all.json").read_text())
target = len(cams) * 3

for rnd in range(1, 20):
    done = len([x for x in AFTER.glob("*.png") if x.stat().st_size > 10000])
    print(f"[sweep round {rnd}] done={done}/{target}", flush=True)
    if done >= target:
        print("SWEEP COMPLETE!", flush=True)
        break
    ensure_server()
    env = os.environ.copy()
    env.update({
        "BASE": "http://localhost:3023",
        "PHASE": "after",
        "CAMS_FILE": "cameras_all.json",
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
        print(f"[sweep round {rnd}] exit={r.returncode}", flush=True)
    except subprocess.TimeoutExpired:
        print(f"[sweep round {rnd}] batch timeout, recycling...", flush=True)
    time.sleep(1)
