import os
import subprocess

os.makedirs("/dev/shm/w21_cap_tmp", exist_ok=True)
os.makedirs("/dev/shm/w21_after", exist_ok=True)

env = os.environ.copy()
env["TMPDIR"] = "/dev/shm/w21_cap_tmp"

runner_code = """
import os, subprocess, time
env = os.environ.copy()
env["TMPDIR"] = "/dev/shm/w21_cap_tmp"
cmd = [
    "python3", "research/qa/part5-w21/capture_w21.py",
    "--port", "3121", "--phase", "after", "--skip-existing",
    "--width", "480", "--height", "270", "--rd", "140", "--tier", "potato",
    "--out-dir", "/dev/shm/w21_after",
]
for attempt in range(1, 31):
    print(f"=== ATTEMPT {attempt} ===", flush=True)
    rc = subprocess.call(cmd, cwd="/tmp/p5w21", env=env)
    print(f"=== ATTEMPT {attempt} EXIT {rc} ===", flush=True)
    if rc == 0:
        break
    time.sleep(4)
"""

log_f = open("/dev/shm/w21_cap.log", "w")
p = subprocess.Popen(
    ["python3", "-c", runner_code],
    cwd="/tmp/p5w21",
    env=env,
    stdin=subprocess.DEVNULL,
    stdout=log_f,
    stderr=subprocess.STDOUT,
    start_new_session=True,
)
print(f"Launched rd=140 tier=potato capture loop PID={p.pid} -> /dev/shm/w21_cap.log")
