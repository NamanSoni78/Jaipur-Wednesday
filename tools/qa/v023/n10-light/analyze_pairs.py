#!/usr/bin/env python3
"""Quantitative before/after region analyzer for Neon 10 acceptance pairs.
Measures identical wall-base, pavement/ground, and lamp-pool pixel regions across
Baseline (522b7284) and Final (Exp B) 1280x800 PNGs + telemetry JSONs.
"""
import json
import math
import shutil
from pathlib import Path
from PIL import Image

BASE_DIR = Path("/tmp/n10-cap/base_n10-light")
FINAL_DIR = Path("/tmp/n10-cap/expB_n10-light")
OUT_ROOT = Path("research/qa/part6-w7/n10-light")
FRAMES_OUT = OUT_ROOT / "frames"
(FRAMES_OUT / "base").mkdir(parents=True, exist_ok=True)
(FRAMES_OUT / "final").mkdir(parents=True, exist_ok=True)

# 22 matched acceptance pairs:
# - 12 day/golden 40-100m pairs (6 high + 6 potato)
# - 6 night lamp pairs (4 high + 2 potato)
# - 4 near-contact controls (2-5m)
# Each entry defines two matched normalized ROIs [x0, y0, x1, y1]:
#   roi_a: wall-base / shadow-receiving ground / lamp pool core
#   roi_b: adjacent sunlit pavement / outer ambient ground (for local contrast)
PAIRS = [
    # --- 12 Day/Golden 40-100m pairs (high + potato) ---
    ("day_golden_12", "high", "hillside__saddle__high__golden", [0.60, 0.42, 0.72, 0.56], [0.18, 0.74, 0.30, 0.88], "shadow-side slope base vs sunlit alley"),
    ("day_golden_12", "potato", "hillside__saddle__potato__golden", [0.60, 0.42, 0.72, 0.56], [0.18, 0.74, 0.30, 0.88], "shadow-side slope base vs sunlit alley (potato)"),
    ("day_golden_12", "high", "hillside__alley__high__day", [0.34, 0.62, 0.44, 0.78], [0.22, 0.72, 0.32, 0.86], "central wall-base shadow vs lit cobbles"),
    ("day_golden_12", "potato", "hillside__alley__potato__day", [0.34, 0.62, 0.44, 0.78], [0.22, 0.72, 0.32, 0.86], "central wall-base vs lit cobbles (potato)"),
    ("day_golden_12", "high", "tonk_road__median__high__golden", [0.44, 0.60, 0.56, 0.74], [0.16, 0.58, 0.28, 0.70], "median curb shadow vs sunlit shoulder"),
    ("day_golden_12", "potato", "tonk_road__median__potato__golden", [0.44, 0.60, 0.56, 0.74], [0.16, 0.58, 0.28, 0.70], "median curb base vs sunlit shoulder (potato)"),
    ("day_golden_12", "high", "tonk_road__pier__high__golden", [0.38, 0.58, 0.52, 0.72], [0.06, 0.36, 0.16, 0.52], "viaduct pier road shadow vs sunlit facade"),
    ("day_golden_12", "potato", "tonk_road__pier__potato__golden", [0.38, 0.58, 0.52, 0.72], [0.06, 0.36, 0.16, 0.52], "viaduct pier base vs sunlit facade (potato)"),
    ("day_golden_12", "high", "north_lots__ridge__high__day", [0.52, 0.42, 0.64, 0.54], [0.28, 0.64, 0.42, 0.78], "mid-distance street shadow vs lit roof"),
    ("day_golden_12", "potato", "north_lots__ridge__potato__day", [0.52, 0.42, 0.64, 0.54], [0.28, 0.64, 0.42, 0.78], "mid-distance street base vs lit roof (potato)"),
    ("day_golden_12", "high", "north_lots__facades__high__golden", [0.42, 0.62, 0.56, 0.76], [0.68, 0.56, 0.80, 0.70], "facade base shadow vs sunlit lane"),
    ("day_golden_12", "potato", "north_lots__facades__potato__golden", [0.42, 0.62, 0.56, 0.76], [0.68, 0.56, 0.80, 0.70], "facade base vs sunlit lane (potato)"),
    # --- 6 Night lamp pairs (4 high + 2 potato) ---
    ("night_lamp_6", "high", "ramganj__corner__high__night", [0.36, 0.68, 0.48, 0.80], [0.56, 0.68, 0.68, 0.78], "plaza lamp pool vs inter-pole cobbles"),
    ("night_lamp_6", "potato", "ramganj__corner__potato__night", [0.36, 0.68, 0.48, 0.80], [0.56, 0.68, 0.68, 0.78], "plaza lamp pool vs inter-pole cobbles (potato)"),
    ("night_lamp_6", "high", "tonk_road__pier__high__night", [0.70, 0.56, 0.82, 0.66], [0.36, 0.58, 0.48, 0.68], "sidewalk lamp pool vs unlit mid-road"),
    ("night_lamp_6", "potato", "tonk_road__pier__potato__night", [0.70, 0.56, 0.82, 0.66], [0.36, 0.58, 0.48, 0.68], "sidewalk lamp pool vs unlit mid-road (potato)"),
    ("night_lamp_6", "canonical", "hawa_mahal__establishing__high__night", [0.21, 0.70, 0.33, 0.78], [0.08, 0.62, 0.18, 0.70], "foreground lamp pool vs outer plaza dirt"),
    ("night_lamp_6", "high", "north_lots__ridge__high__night", [0.50, 0.42, 0.64, 0.54], [0.24, 0.66, 0.40, 0.80], "distant street lamp row vs dark roof"),
    # --- 4 Near-contact controls (2-5m) ---
    ("near_contact_4", "canonical", "tonk_road__contact_pier__high__golden", [0.22, 0.54, 0.36, 0.66], [0.36, 0.42, 0.48, 0.52], "2-5m pier plinth shadow vs lit asphalt"),
    ("near_contact_4", "canonical", "jal_mahal__contact_wall__high__golden", [0.46, 0.68, 0.58, 0.82], [0.22, 0.58, 0.34, 0.72], "2-5m lamp post base shadow vs sunlit shore"),
    ("near_contact_4", "canonical", "statue_circle__contact_plinth__high__golden", [0.36, 0.68, 0.54, 0.78], [0.72, 0.60, 0.84, 0.72], "2-5m plinth steps shadow vs sunlit curb"),
    ("near_contact_4", "canonical", "ramganj__shop_ne__high__night", [0.34, 0.48, 0.56, 0.58], [0.10, 0.52, 0.24, 0.62], "2-5m shopfront pool vs shaded side apron"),
    # --- 2 Landmark + 2 Holdout pairs ---
    ("landmark_holdout", "canonical", "hawa_mahal__establishing__high__golden", [0.60, 0.70, 0.78, 0.84], [0.36, 0.70, 0.48, 0.82], "Hawa Mahal plaza shadow vs sunlit plaza"),
    ("landmark_holdout", "canonical", "jal_mahal__establishing__high__golden", [0.38, 0.48, 0.58, 0.55], [0.26, 0.50, 0.36, 0.56], "Jal Mahal island ghat base vs sunlit spit"),
    ("landmark_holdout", "canonical", "nahargarh__establishing__high__golden", [0.24, 0.78, 0.42, 0.92], [0.06, 0.56, 0.20, 0.70], "Holdout 1: Nahargarh slope shadow vs lit grass"),
    ("landmark_holdout", "canonical", "statue_circle__establishing__high__golden", [0.56, 0.72, 0.72, 0.86], [0.32, 0.72, 0.46, 0.86], "Holdout 2: Statue Circle road shadow vs lit grass"),
]

def region_stats(img: Image.Image, roi):
    w, h = img.size
    x0, y0 = int(roi[0] * w), int(roi[1] * h)
    x1, y1 = int(roi[2] * w), int(roi[3] * h)
    crop = img.crop((x0, y0, x1, y1)).convert("RGB")
    px = list(crop.getdata())
    lums = [0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in px]
    mean = sum(lums) / max(1, len(lums))
    clip_hi = 100.0 * sum(1 for r, g, b in px if max(r, g, b) >= 250) / max(1, len(px))
    clip_lo = 100.0 * sum(1 for l in lums if l <= 5.0) / max(1, len(lums))
    # Edge stability proxy: horizontal gradient standard deviation
    cw, ch = crop.size
    grads = []
    for y in range(ch):
        row = lums[y * cw : (y + 1) * cw]
        for x in range(1, cw):
            grads.append(abs(row[x] - row[x - 1]))
    edge_grad = sum(grads) / max(1, len(grads))
    return {"meanL": round(mean, 2), "clipHiPct": round(clip_hi, 2), "clipLoPct": round(clip_lo, 2), "edgeGrad": round(edge_grad, 2)}

rows = []
for group, subdir, name, roi_a, roi_b, label in PAIRS:
    bp = BASE_DIR / subdir / f"{name}.png"
    fp = FINAL_DIR / subdir / f"{name}.png"
    bj = BASE_DIR / subdir / f"{name}.json"
    fj = FINAL_DIR / subdir / f"{name}.json"
    assert bp.exists(), f"Missing baseline: {bp}"
    assert fp.exists(), f"Missing final: {fp}"

    b_img = Image.open(bp)
    f_img = Image.open(fp)
    ba, bb = region_stats(b_img, roi_a), region_stats(b_img, roi_b)
    fa, fb = region_stats(f_img, roi_a), region_stats(f_img, roi_b)

    b_meta = json.loads(bj.read_text()) if bj.exists() else {}
    f_meta = json.loads(fj.read_text()) if fj.exists() else {}

    # Local contrast ratio: (B - A) / max(1, B) for day/golden shadows; (A - B) / max(1, B) for night pools
    is_night = name.endswith("__night")
    if is_night:
        b_contrast = round((ba["meanL"] - bb["meanL"]) / max(1.0, bb["meanL"]), 3)
        f_contrast = round((fa["meanL"] - fb["meanL"]) / max(1.0, fb["meanL"]), 3)
    else:
        b_contrast = round((bb["meanL"] - ba["meanL"]) / max(1.0, bb["meanL"]), 3)
        f_contrast = round((fb["meanL"] - fa["meanL"]) / max(1.0, fb["meanL"]), 3)

    row = {
        "group": group,
        "id": name,
        "subdir": subdir,
        "label": label,
        "roi_a": roi_a,
        "roi_b": roi_b,
        "base": {"a": ba, "b": bb, "contrast": b_contrast, "draws": b_meta.get("draws"), "tris": b_meta.get("tris"), "ms": b_meta.get("msPerFrame")},
        "final": {"a": fa, "b": fb, "contrast": f_contrast, "draws": f_meta.get("draws"), "tris": f_meta.get("tris"), "ms": f_meta.get("msPerFrame")},
        "deltaContrast": round(f_contrast - b_contrast, 3),
        "deltaDraws": (f_meta.get("draws") or 0) - (b_meta.get("draws") or 0),
        "deltaTris": (f_meta.get("tris") or 0) - (b_meta.get("tris") or 0),
    }
    rows.append(row)

    # Copy curated key evidence pairs (14 representative pairs) into research/qa/part6-w7/n10-light/frames/
    CURATED = {
        "hillside__saddle__high__golden",
        "hillside__saddle__potato__golden",
        "hillside__alley__high__day",
        "tonk_road__pier__high__golden",
        "tonk_road__pier__potato__golden",
        "north_lots__ridge__potato__day",
        "ramganj__corner__high__night",
        "ramganj__corner__potato__night",
        "tonk_road__pier__high__night",
        "hawa_mahal__establishing__high__golden",
        "tonk_road__contact_pier__high__golden",
        "jal_mahal__contact_wall__high__golden",
        "nahargarh__establishing__high__golden",
        "statue_circle__establishing__high__golden",
    }
    if name in CURATED:
        shutil.copy2(bp, FRAMES_OUT / "base" / f"{name}.png")
        shutil.copy2(fp, FRAMES_OUT / "final" / f"{name}.png")

# Write ledger.jsonl
ledger_path = OUT_ROOT / "ledger.jsonl"
with ledger_path.open("w") as fh:
    for r in rows:
        fh.write(json.dumps(r) + "\n")

print(f"Wrote {len(rows)} pairs to {ledger_path}")
for r in rows:
    print(f"[{r['group']:16s}] {r['id']:44s} | baseC={r['base']['contrast']:+.3f} -> finalC={r['final']['contrast']:+.3f} (dC={r['deltaContrast']:+.3f}) | baseA={r['base']['a']['meanL']:5.1f} finalA={r['final']['a']['meanL']:5.1f} | dDraws={r['deltaDraws']:+d} dTris={r['deltaTris']:+d}")
