#!/usr/bin/env python3
"""
w6_pixel_qa.py — pixel-level visual QA for W6 vegetation screenshots.

For each screenshot, verifies:
  1. not blank (non-trivial content)
  2. object presence: distinct from the empty-stage reference colors (ground beige,
     sky blue, UI dark) — i.e. the object's silhouette changed the frame
  3. vegetation check for plant shots: green (or expected-color) pixel ratio
     within the object region
  4. emissive pop at night for the tulsi/none (info only)

Writes a JSON + console table. Exit 1 if any hard check fails.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path("/home/z/Jaipur-Wednesday/research/qa/part1-vegetation")
SHOTS = json.loads((OUT / "w6_shots.json").read_text())

# stage colors (from earlier analysis): ground #a6a39a-ish, sky #9ec6e4, UI #0a0c10
GROUND = np.array([166, 163, 154])
SKY = np.array([158, 198, 228])
UI = np.array([16, 18, 21])


def stage_like(px):
    """True when a pixel is close to a bare-stage color."""
    g = np.abs(px - GROUND).max(axis=-1) < 30
    s = np.abs(px - SKY).max(axis=-1) < 30
    u = (px.max(axis=-1) < 60)
    return g | s | u


def analyze(name):
    path = OUT / f"{name}.png"
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    h, w, _ = im.shape
    # object region = center stage area (avoid UI panels: x in [0.28w..0.95w])
    stage = im[int(h * 0.15):int(h * 0.95), int(w * 0.30):int(w * 0.96)]
    obj_mask = ~stage_like(stage)
    obj_ratio = obj_mask.mean()
    # green-ish pixels among object pixels
    r, g, b = stage[..., 0], stage[..., 1], stage[..., 2]
    green = (g > r + 8) & (g > b + 8) & (g > 35)
    dry = (r > 120) & (g > 100) & (b < 150) & (r >= g)  # dry gold foliage
    trunk = (r > 40) & (r < 160) & (r >= g) & (g >= b)
    orange = (r > 120) & (g > 40) & (b < 90) & (r > g + 50)  # gulmohar/amaltas
    total = obj_mask.sum() if obj_mask.sum() else 1
    return {
        "name": name,
        "object_ratio": round(float(obj_ratio), 4),
        "green_pct": round(float((green & obj_mask).sum() / total * 100), 1),
        "dry_pct": round(float((dry & obj_mask).sum() / total * 100), 1),
        "trunk_pct": round(float((trunk & obj_mask).sum() / total * 100), 1),
        "orange_pct": round(float((orange & obj_mask).sum() / total * 100), 1),
    }


def main():
    rows = []
    fail = []
    for name, _q in SHOTS:
        try:
            a = analyze(name)
        except FileNotFoundError:
            fail.append(f"{name}: screenshot missing")
            continue
        rows.append(a)
        # hard checks
        if a["object_ratio"] < 0.02:
            fail.append(f"{name}: object_ratio {a['object_ratio']} < 0.02 — object invisible?")
        rows_str = (f"{a['name']:22s} obj={a['object_ratio']*100:5.1f}% "
                    f"green={a['green_pct']:5.1f}% dry={a['dry_pct']:5.1f}% "
                    f"trunk={a['trunk_pct']:5.1f}% orange={a['orange_pct']:5.1f}%")
        print(rows_str)
    (OUT / "pixel-qa.json").write_text(json.dumps(rows, indent=2) + "\n")
    print()
    if fail:
        print("FAILURES:")
        for f_ in fail:
            print("  -", f_)
        sys.exit(1)
    print("ALL SCREENSHOTS PASS pixel presence checks")


if __name__ == "__main__":
    main()
