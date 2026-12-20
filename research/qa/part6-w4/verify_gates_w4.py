#!/usr/bin/env python3
"""Run all Part-6 W4 structural QA gates (qa_zones on 6 zones + qa_objects on 5 touched namespaces)."""
import subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
ZONES = ["z19", "z20", "z21", "z22", "z23", "z27"]
CATS = ["handmade_p5w14", "handmade_p5w15", "handmade_p5w16", "handmade_z22", "handmade_p5w18"]


def run(cmd):
    print(f"$ {' '.join(cmd)}", flush=True)
    r = subprocess.run(cmd, cwd=REPO, text=True, capture_output=True)
    for line in (r.stdout + r.stderr).splitlines():
        if any(k in line for k in ("PASS", "FAIL", "ERROR", "WARN", "recipes", "placements", "zone ", "TOTAL", "errors")):
            print("  " + line)
    if r.returncode != 0:
        print(f"  EXIT={r.returncode}")
        # print full output on failure
        print(r.stdout[-2000:])
        print(r.stderr[-2000:])
        return False
    return True


def main():
    ok = True
    print("=== QA_OBJECTS (5 touched categories) ===")
    for c in CATS:
        ok &= run([sys.executable, "tools/objects/qa_objects.py", "--category", c])
    print("\n=== QA_ZONES (6 owned zones) ===")
    for z in ZONES:
        ok &= run([sys.executable, "tools/part2/qa_zones.py", "--zone", z])
    print("\nALL STRUCTURAL GATES:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
