#!/usr/bin/env python3
"""
build_index.py — regenerate public/assets/objects/index.json from the catalog.

Walks public/assets/objects/catalog/**/*.json, validates each recipe LIGHTLY
(id == filename, category == folder, label/bbox/tags present and typed), and
writes public/assets/objects/index.json in the ObjectIndex shape of
src/game/objects/types.ts:

    {
      "version": 1,
      "generatedAt": "<ISO 8601>",
      "categories": { "<cat>": { "count": N, "ids": [...] } },
      "objects": { "<id>": { id, category, label, bbox, tags, variants, tris } }
    }

`tris` is [lod0, lod1, lod2] computed with the exact interpreter-mirror tri
counter (_geom.part_tri_count); missing lods count 0 (run build_lods.py to
fill them). Files that fail light validation are SKIPPED with a warning and a
non-zero exit code — fix them, then rerun (usually via `npm run objects:qa`).

Usage:
    npm run objects:index                     # whole catalog
    python3 tools/objects/build_index.py --min   # terse one-line summary
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

REPO = Path(__file__).resolve().parents[2]
CATALOG = REPO / "public" / "assets" / "objects" / "catalog"
INDEX_OUT = REPO / "public" / "assets" / "objects" / "index.json"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _geom  # noqa: E402


def _reject_constant(x: str):
    raise ValueError(f"NaN/Infinity not allowed in recipes: {x}")


def load_json(path: Path) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f, parse_constant=_reject_constant)


def light_validate(recipe: Dict[str, Any], stem: str, folder: str, rel: str) -> List[str]:
    """Cheap structural checks; anything failing here is excluded + reported."""
    problems: List[str] = []

    def err(msg: str) -> None:
        problems.append(msg)

    if not isinstance(recipe, dict):
        err("root is not an object")
        return problems
    if recipe.get("id") != stem:
        err(f'id "{recipe.get("id")}" != filename "{stem}"')
    if recipe.get("category") != folder:
        err(f'category "{recipe.get("category")}" != folder "{folder}"')
    if not isinstance(recipe.get("label"), str) or not recipe.get("label"):
        err("label missing / not a string")
    bbox = recipe.get("bbox")
    if not isinstance(bbox, list) or len(bbox) != 3 or not all(
        isinstance(v, (int, float)) and not isinstance(v, bool) for v in bbox
    ):
        err("bbox must be [W,H,D] numbers")
    tags = recipe.get("tags", [])
    if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
        err("tags must be a list of strings")
    mats = recipe.get("materials")
    if not isinstance(mats, list) or len(mats) < 1:
        err("materials must be a non-empty list")
    parts = recipe.get("parts")
    if not isinstance(parts, list) or len(parts) < 1:
        err("parts must be a non-empty list")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--min", action="store_true", help="print only a one-line summary")
    args = ap.parse_args()

    if not CATALOG.is_dir():
        print(f"ERROR: catalog folder not found: {CATALOG}", file=sys.stderr)
        return 1

    categories: Dict[str, Dict[str, Any]] = {}
    objects: Dict[str, Dict[str, Any]] = {}
    skipped = 0

    for path in sorted(CATALOG.rglob("*.json")):
        rel = path.relative_to(REPO).as_posix()
        stem = path.stem
        folder = path.parent.name
        try:
            recipe = load_json(path)
        except (ValueError, json.JSONDecodeError) as e:
            print(f"SKIP (invalid JSON) {rel}: {e}", file=sys.stderr)
            skipped += 1
            continue
        problems = light_validate(recipe, stem, folder, rel)
        if problems:
            for p in problems:
                print(f"SKIP {rel}: {p}", file=sys.stderr)
            skipped += 1
            continue
        if recipe["id"] in objects:
            print(f"SKIP (duplicate id) {rel}: {recipe['id']}", file=sys.stderr)
            skipped += 1
            continue

        tris = _geom.recipe_tri_counts(recipe)
        objects[recipe["id"]] = {
            "id": recipe["id"],
            "category": recipe["category"],
            "label": recipe["label"],
            "bbox": recipe["bbox"],
            "tags": recipe.get("tags", []),
            "variants": len(recipe.get("variants", [])),
            "tris": list(tris),
        }
        cat = recipe["category"]
        categories.setdefault(cat, {"count": 0, "ids": []})
        categories[cat]["count"] += 1
        categories[cat]["ids"].append(recipe["id"])

    index = {
        "version": 1,
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "categories": categories,
        "objects": objects,
    }
    INDEX_OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(INDEX_OUT, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
        f.write("\n")

    if args.min:
        print(
            f"index.json: {len(objects)} objects in {len(categories)} categories"
            f" ({skipped} skipped) -> {INDEX_OUT.relative_to(REPO)}"
        )
    else:
        print(f"object index -> {INDEX_OUT.relative_to(REPO)}")
        for cat in sorted(categories):
            c = categories[cat]
            print(f"  {cat:<16} {c['count']:>5} objects")
        if skipped:
            print(f"  {skipped} file(s) SKIPPED — run `npm run objects:qa` to see why")
        for oid in sorted(objects):
            o = objects[oid]
            t = o["tris"]
            print(f"  {oid:<44} tris {t[0]:>5}/{t[1]:>4}/{t[2]:>4}  {o['variants']} variants")
    return 1 if skipped else 0


if __name__ == "__main__":
    sys.exit(main())
