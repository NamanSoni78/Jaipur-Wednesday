#!/usr/bin/env python3
"""
build_lods.py — auto-generate lod1/lod2 for recipes that lack them.

Strategy (spec §4 notes; hand-polish after if the auto result looks wrong):
  LOD1  drop parts with volume <  8% of the largest part's volume,
        halve every `seg` (floor, min 4).
  LOD2  drop parts with volume < 25% of the largest part's volume,
        halve `seg` again (i.e. quarter of LOD0, min 4),
        drop caps (`capped:false`) on remaining small parts (< 50% of the
        largest remaining part's volume),
        keep `raw` parts only when the raw IS the largest part.
  BUDGET  never exceed the class budget (spec §4): if a generated lod is over,
        drop the smallest parts until under; if one part remains and it is
        still over, drop its `seg` to 3; if even that fails, keep it and WARN.

Writes the lod arrays back into the recipe JSON with indent=2 (stable key
order preserved; existing hand-tuned lods are REPLACED only with --force).

Idempotent: recipes that already have lod1 AND lod2 are skipped unless
--force. Exit code is always 0 unless a JSON file fails to parse.

Usage:
    npm run objects:lods                       # everything missing
    python3 tools/objects/build_lods.py --category doors
    python3 tools/objects/build_lods.py --force --category doors
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

REPO = Path(__file__).resolve().parents[2]
CATALOG = REPO / "public" / "assets" / "objects" / "catalog"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _geom  # noqa: E402

SEG_OPS = {"cyl", "cone", "sphere", "lathe", "tube"}


def _reject_constant(x: str):
    raise ValueError(f"NaN/Infinity literal: {x}")


def halve_seg(p: Dict[str, Any]) -> Dict[str, Any]:
    if p.get("op") in SEG_OPS and isinstance(p.get("seg"), (int, float)):
        p["seg"] = max(4, int(p["seg"]) // 2)
    return p


def make_lod(parts: List[Dict[str, Any]], level: int, budget: int) -> List[Dict[str, Any]]:
    if not parts:
        return []
    vols = [_geom.part_volume(p) for p in parts]
    maxv = max(vols) if vols else 0.0
    if maxv <= 0:
        maxv = 1.0  # degenerate: keep everything by volume rule

    if level == 1:
        keep_frac = 0.08
    else:
        keep_frac = 0.25

    kept: List[Dict[str, Any]] = []
    for i, p in enumerate(parts):
        if p.get("op") == "raw" and vols[i] < maxv:
            continue  # raw survives only when it is the largest part
        if vols[i] >= keep_frac * maxv or not kept:
            kept.append(copy.deepcopy(p))
    if not kept:  # safety: never emit an empty lod
        kept = [copy.deepcopy(parts[0])]

    # halve segments (once for lod1; twice for lod2 == quarter of LOD0)
    for _ in range(1 if level == 1 else 2):
        kept = [halve_seg(p) for p in kept]

    if level == 2:
        # drop caps on the remaining small parts
        kept_max = max(_geom.part_volume(p) for p in kept) or 1.0
        for p in kept:
            if _geom.part_volume(p) < 0.5 * kept_max and p.get("op") in ("cyl", "cone"):
                p["capped"] = False

    # budget enforcement: drop smallest parts until under
    def total(parts_list: List[Dict[str, Any]]) -> int:
        return sum(_geom.part_tri_count(p) for p in parts_list)

    while total(kept) > budget and len(kept) > 1:
        smallest = min(range(len(kept)), key=lambda i: _geom.part_volume(kept[i]))
        kept.pop(smallest)
    if total(kept) > budget:
        # single part still over: try minimum segs
        for p in kept:
            if p.get("op") in SEG_OPS:
                p["seg"] = 3
        if total(kept) > budget:
            print(
                f"    WARN: single part still {total(kept)} tris > budget {budget}; "
                "hand-author this lod",
                file=sys.stderr,
            )
    return kept


def rewrite_recipe(path: Path, recipe: Dict[str, Any], force: bool) -> bool:
    has1 = isinstance(recipe.get("lod1"), list) and recipe["lod1"]
    has2 = isinstance(recipe.get("lod2"), list) and recipe["lod2"]
    if (has1 and has2) and not force:
        return False

    klass = _geom.class_of(recipe)
    budgets = _geom.BUDGETS[klass]
    parts = recipe.get("parts", [])
    rel = path.relative_to(REPO).as_posix()

    if not has1 or force:
        lod1 = make_lod(parts, 1, budgets[1])
    else:
        lod1 = recipe["lod1"]
    if not has2 or force:
        lod2 = make_lod(parts, 2, budgets[2])
    else:
        lod2 = recipe["lod2"]

    # preserve key order; insert new lods right after "parts"
    out: Dict[str, Any] = {}
    inserted = False
    for key, value in recipe.items():
        if key in ("lod1", "lod2"):
            continue  # re-added after parts below
        out[key] = value
        if key == "parts":
            out["lod1"] = lod1
            out["lod2"] = lod2
            inserted = True
    if not inserted:
        out["lod1"] = lod1
        out["lod2"] = lod2

    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
        f.write("\n")
    t0 = _geom.parts_tri_count(parts)
    print(
        f"  {rel}: lod1 {len(lod1)} parts/{_geom.parts_tri_count(lod1)} tris, "
        f"lod2 {len(lod2)} parts/{_geom.parts_tri_count(lod2)} tris "
        f"(lod0 {t0} tris, class:{klass} budget {budgets[1]}/{budgets[2]})"
    )
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description="auto-generate lod1/lod2 for recipes")
    ap.add_argument("--category", help="only process catalog/<category>/")
    ap.add_argument("--force", action="store_true", help="regenerate even when lods exist")
    args = ap.parse_args()

    if not CATALOG.is_dir():
        print(f"ERROR: catalog folder not found: {CATALOG}", file=sys.stderr)
        return 1
    files = sorted((CATALOG / args.category).rglob("*.json")) if args.category else sorted(CATALOG.rglob("*.json"))
    if args.category and not files:
        print(f"ERROR: no recipes under {CATALOG / args.category}", file=sys.stderr)
        return 1

    changed = failed = 0
    for path in files:
        try:
            with open(path, "r", encoding="utf-8") as f:
                recipe = json.load(f, parse_constant=_reject_constant)
        except ValueError as e:
            print(f"  FAIL {path.relative_to(REPO)}: {e}", file=sys.stderr)
            failed += 1
            continue
        if not isinstance(recipe, dict) or not isinstance(recipe.get("parts"), list):
            print(f"  SKIP {path.relative_to(REPO)}: not a recipe (no parts)", file=sys.stderr)
            continue
        if rewrite_recipe(path, recipe, args.force):
            changed += 1
    print(f"build_lods: {changed} recipe(s) updated, {len(files) - changed - failed} already had lods, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
