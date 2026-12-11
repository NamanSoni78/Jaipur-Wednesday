#!/usr/bin/env python3
"""
qa_objects.py — THE HARD GATE for placeable recipes (PART1-OBJECT-SPEC v1.0).

Every authoring agent must pass this on their category before merge. Checks:

  schema      id == filename, category == folder, field types, materials ≥ 1,
              part mat indices valid, variants.partColors length == materials
              length, entries null or #rrggbb, NaN/Infinity anywhere (E)
  textures    every materials[i].tex exists under public/assets/objects/tex/
              (E) — never reference a texture that does not exist
  geometry    analytic per-part AABB (mirror of the interpreter, both mirror
              copies) must fit the declared bbox within +2 cm (E, reports the
              part index + overshoot). Round ops use exact support bounds.
  budgets     triangle counts per lod (exact interpreter mirror) vs the class
              budget table from spec §4 via the `class:*` tag (E)
  lods        lod1/lod2 present (W when missing, with a build_lods.py hint)
  raw arrays  positions/indices lengths % 3 == 0, uv length == 2/3 of
              positions, indices in vertex range (E)

Exit code 0 = no errors (warnings allowed); 1 = any error. CI gate material.

Usage:
    npm run objects:qa                        # whole catalog
    python3 tools/objects/qa_objects.py --category doors
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO = Path(__file__).resolve().parents[2]
CATALOG = REPO / "public" / "assets" / "objects" / "catalog"
TEX_ROOT = REPO / "public" / "assets" / "objects" / "tex"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _geom  # noqa: E402

TOL = 0.02  # +2 cm bbox tolerance (spec §2)
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
HEX_RE_LOOSE = re.compile(r"^#?[0-9a-fA-F]{6}$")
SEG_OPS = {"cyl", "cone", "sphere", "lathe", "tube"}


def _reject_constant(x: str):
    raise ValueError(f"NaN/Infinity literal: {x}")


def _num(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _num_list(v: Any, n: Optional[int] = None) -> bool:
    if not isinstance(v, list):
        return False
    if n is not None and len(v) != n:
        return False
    return all(_num(x) for x in v)


def _vec3(v: Any) -> bool:
    return _num_list(v, 3)


class Result:
    def __init__(self, rel: str) -> None:
        self.rel = rel
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.tris: Tuple[int, int, int] = (0, 0, 0)
        self.klass = "default"

    def e(self, msg: str) -> None:
        self.errors.append(msg)

    def w(self, msg: str) -> None:
        self.warnings.append(msg)


# --------------------------------------------------------------- materials

GLOW_WORDS = re.compile(r"\b(glow\w*|backlit|illuminat\w*|neon|led|laser|lit)\b")


def _looks_glowing(recipe: Dict[str, Any]) -> bool:
    """True when label/tags clearly promise a glowing sign/lamp."""
    hay = " ".join(str(recipe.get(k, "")).lower() for k in ("label", "id"))
    tags = recipe.get("tags")
    if isinstance(tags, list):
        hay += " " + " ".join(str(t).lower() for t in tags)
    if re.search(r"\b(weathered|cracked|dim)\b", hay):
        return False  # explicitly allowed to be dim
    return bool(GLOW_WORDS.search(hay))


def check_materials(recipe: Dict[str, Any], res: Result) -> None:
    mats = recipe.get("materials")
    if not isinstance(mats, list) or len(mats) < 1:
        res.e("materials must be a list with at least 1 entry")
        return
    for i, m in enumerate(mats):
        if not isinstance(m, dict):
            res.e(f"materials[{i}] must be an object")
            continue
        tag = f"materials[{i}]"
        if "tex" in m:
            if not isinstance(m["tex"], str) or "/" not in m["tex"]:
                res.e(f"{tag}.tex must be a \"{{category}}/{{name}}\" string")
            else:
                tex_path = TEX_ROOT / (m["tex"] + ".png")
                if not tex_path.is_file():
                    res.e(f"{tag}.tex not found: {m['tex']} -> {tex_path.relative_to(REPO)}")
        for field in ("color", "emissive"):
            if field in m and m[field] is not None:
                if not isinstance(m[field], str) or not HEX_RE_LOOSE.match(m[field]):
                    res.e(f"{tag}.{field} must be a #rrggbb hex string, got {m[field]!r}")
        for field in ("roughness", "metalness", "opacity", "alphaTest"):
            if field in m and m[field] is not None and not _num(m[field]):
                res.e(f"{tag}.{field} must be a number")
        if "roughness" in m and _num(m.get("roughness")) and not (0 <= m["roughness"] <= 1):
            res.e(f"{tag}.roughness must be in 0..1 (got {m['roughness']})")
        if "metalness" in m and _num(m.get("metalness")) and not (0 <= m["metalness"] <= 1):
            res.e(f"{tag}.metalness must be in 0..1 (got {m['metalness']})")
        if "opacity" in m and _num(m.get("opacity")) and not (0 <= m["opacity"] <= 1):
            res.e(f"{tag}.opacity must be in 0..1 (got {m['opacity']})")
        if "emissiveIntensity" in m and m["emissiveIntensity"] is not None:
            if not _num(m["emissiveIntensity"]) or not (0 <= m["emissiveIntensity"] <= 8):
                res.e(f"{tag}.emissiveIntensity must be a number in 0..8")
            elif m.get("emissive") and m["emissiveIntensity"] < 1.0 and _looks_glowing(recipe):
                # fine when a sibling material carries the real glow (soft face + bright LEDs)
                brightest = max(
                    (mm.get("emissiveIntensity", 0) or 0)
                    for mm in mats
                    if isinstance(mm, dict) and mm.get("emissive")
                )
                if brightest < 1.5:
                    res.w(
                        f"{tag}.emissiveIntensity {m['emissiveIntensity']} is dim for a "
                        f"glow/backlit-labelled object and no sibling material glows — spec §6 "
                        f"wants 1.5–4 (cracked/weathered glow-signs may stay dim: say so in notes)"
                    )
        if "transparent" in m and not isinstance(m.get("transparent"), bool):
            res.e(f"{tag}.transparent must be a boolean")
        if "side" in m and m["side"] not in ("front", "back", "double"):
            res.e(f"{tag}.side must be front|back|double")


def check_variants(recipe: Dict[str, Any], res: Result) -> None:
    variants = recipe.get("variants")
    if variants is None:
        return
    if not isinstance(variants, list):
        res.e("variants must be a list")
        return
    nmats = len(recipe.get("materials", []))
    for i, v in enumerate(variants):
        if not isinstance(v, dict):
            res.e(f"variants[{i}] must be an object")
            continue
        tag = f"variants[{i}]"
        if not isinstance(v.get("name"), str) or not v.get("name"):
            res.e(f"{tag}.name must be a non-empty string")
        pc = v.get("partColors")
        if not isinstance(pc, list):
            res.e(f"{tag}.partColors must be a list (one entry per material)")
            continue
        if len(pc) != nmats:
            res.e(f"{tag}.partColors has {len(pc)} entries but materials has {nmats} — must match")
            continue
        for j, c in enumerate(pc):
            if c is None:
                continue
            if not isinstance(c, str) or not HEX_RE_LOOSE.match(c):
                res.e(f"{tag}.partColors[{j}] must be null or a #rrggbb hex string, got {c!r}")
            elif not HEX_RE.match(c):
                res.w(f"{tag}.partColors[{j}] missing '#' prefix: {c}")


# ------------------------------------------------------------------- parts

def check_part(p: Any, idx: int, nmats: int, res: Result, where: str = "parts") -> bool:
    """Type/structure check of one part; returns False if fatally malformed."""
    tag = f"{where}[{idx}]"
    if not isinstance(p, dict):
        res.e(f"{tag} must be an object")
        return False
    op = p.get("op")
    if op not in _geom.OPS:
        res.e(f"{tag}.op must be one of {sorted(_geom.OPS)}, got {op!r}")
        return False
    size = p.get("size")

    expected_len = {"box": 3, "cyl": 3, "cone": 2, "sphere": 1}
    if op in expected_len and size is not None:
        n = expected_len[op]
        if not _num_list(size, n):
            res.e(f"{tag}.size must be {n} numbers for op {op} (got {size!r})")
            return False
    if op == "plane" and size is not None and not _num_list(size, 2):
        res.e(f"{tag}.size must be [w,h] numbers (got {size!r})")
        return False

    if "mat" in p:
        m = p["mat"]
        if not isinstance(m, int) or isinstance(m, bool):
            res.e(f"{tag}.mat must be an integer index")
        elif m < 0 or m >= nmats:
            res.e(f"{tag}.mat = {m} out of range (materials has {nmats})")
    if "pos" in p and not _vec3(p["pos"]):
        res.e(f"{tag}.pos must be [x,y,z] numbers")
        return False
    if "rot" in p and not _vec3(p["rot"]):
        res.e(f"{tag}.rot must be [rx,ry,rz] numbers")
        return False
    if "mirror" in p and p["mirror"] not in ("x", "z", None):
        res.e(f"{tag}.mirror must be \"x\" or \"z\"")
    if "seg" in p and p["seg"] is not None:
        if not _num(p["seg"]) or p["seg"] < 3:
            res.e(f"{tag}.seg must be a number >= 3")
    if "uv" in p and p["uv"] is not None:
        uvt = p["uv"]
        if not isinstance(uvt, dict):
            res.e(f"{tag}.uv must be an object {{scale, offset}}")
        else:
            if "scale" in uvt and not _num_list(uvt["scale"], 2):
                res.e(f"{tag}.uv.scale must be [su,sv] numbers")
            if "offset" in uvt and not _num_list(uvt["offset"], 2):
                res.e(f"{tag}.uv.offset must be [u0,v0] numbers")
    if op == "cyl":
        for f in ("smooth", "capped"):
            if f in p and p[f] is not None and not isinstance(p[f], bool):
                res.e(f"{tag}.{f} must be a boolean")
        if size is not None and (float(size[0]) < 0 or float(size[1]) < 0 or float(size[2]) < 0):
            res.e(f"{tag}.size radii/height must be >= 0")
    if op == "cone" and size is not None and (float(size[0]) < 0 or float(size[1]) < 0):
        res.e(f"{tag}.size radius/height must be >= 0")
    if op == "sphere" and size is not None and float(size[0]) < 0:
        res.e(f"{tag}.size radius must be >= 0")
    if op == "lathe":
        prof = p.get("profile")
        if not isinstance(prof, list) or len(prof) < 2:
            res.e(f"{tag}.profile must be [[r,y],...] with at least 2 points")
            return False
        asc = True
        for k, pt in enumerate(prof):
            if not isinstance(pt, list) or len(pt) != 2 or not _num_list(pt, 2):
                res.e(f"{tag}.profile[{k}] must be [r,y] numbers")
                return False
            if pt[0] < 0:
                res.e(f"{tag}.profile[{k}].r must be >= 0 (got {pt[0]})")
            if k > 0 and pt[1] <= prof[k - 1][1]:
                asc = False
        if not asc:
            res.w(f"{tag}.profile y values are not ascending (interpreter still renders it)")
    if op == "extrude":
        shape = p.get("shape")
        if not isinstance(shape, list) or len(shape) < 3:
            res.e(f"{tag}.shape must be a closed outline with >= 3 points")
            return False
        for k, pt in enumerate(shape):
            if not isinstance(pt, list) or len(pt) != 2 or not _num_list(pt, 2):
                res.e(f"{tag}.shape[{k}] must be [x,y] numbers")
                return False
        if "depth" not in p or not _num(p.get("depth")):
            res.e(f"{tag}.depth is required for extrude")
        if "bevel" in p and not isinstance(p.get("bevel"), bool):
            res.e(f"{tag}.bevel must be a boolean")
    if op == "tube":
        path = p.get("path")
        if not isinstance(path, list) or len(path) < 2:
            res.e(f"{tag}.path must be a polyline with >= 2 points")
            return False
        for k, pt in enumerate(path):
            if not _vec3(pt):
                res.e(f"{tag}.path[{k}] must be [x,y,z] numbers")
                return False
        if "r" not in p or not _num(p.get("r")) or p["r"] < 0:
            res.e(f"{tag}.r must be a number >= 0")
    if op == "raw":
        pos = p.get("positions")
        nrm = p.get("normals", [])
        uv = p.get("uvs", [])
        idx = p.get("indices")
        if not isinstance(pos, list) or len(pos) == 0 or len(pos) % 3 != 0:
            res.e(f"{tag}.positions must be a non-empty flat array with len % 3 == 0")
            return False
        if not _num_list(pos):
            res.e(f"{tag}.positions must be all numbers")
            return False
        if not isinstance(idx, list) or len(idx) == 0 or len(idx) % 3 != 0:
            res.e(f"{tag}.indices must be a non-empty flat array with len % 3 == 0")
            return False
        if not _num_list(idx):
            res.e(f"{tag}.indices must be all numbers")
            return False
        nverts = len(pos) // 3
        if any((not isinstance(i, int)) or i < 0 or i >= nverts for i in idx):
            res.e(f"{tag}.indices out of vertex range 0..{nverts - 1}")
        if len(uv) != nverts * 2:
            res.e(f"{tag}.uvs must have length 2/3 of positions ({nverts * 2}, got {len(uv)})")
        if nrm and len(nrm) != len(pos):
            res.e(f"{tag}.normals length must match positions ({len(pos)}, got {len(nrm)})")
    return True


def check_geometry_fit(recipe: Dict[str, Any], res: Result) -> None:
    """Every part's analytic AABB (both mirror copies) must fit bbox + TOL.

    Checked for LOD0 AND the lod1/lod2 arrays when present — the bbox is the
    object's declared size, every representation must fit inside it.
    """
    bbox = recipe["bbox"]
    lo = (-bbox[0] / 2, 0.0, -bbox[2] / 2)
    hi = (bbox[0] / 2, bbox[1], bbox[2] / 2)
    lod_arrays = [("parts", recipe.get("parts", []))]
    for extra in ("lod1", "lod2"):
        if isinstance(recipe.get(extra), list) and recipe[extra]:
            lod_arrays.append((extra, recipe[extra]))
    for lod_name, parts in lod_arrays:
        for i, p in enumerate(parts):
            if not isinstance(p, dict) or p.get("op") not in _geom.OPS:
                continue  # already reported by check_part
            aabb = _geom.part_aabb(p)
            tag = f"{lod_name}[{i}]"
            if aabb is None or not aabb.valid():
                res.e(f"{tag}: geometry AABB not computable (malformed op params)")
                continue
            copies = [aabb]
            if p.get("mirror") == "x":
                copies.append(aabb.mirror(0))
            elif p.get("mirror") == "z":
                copies.append(aabb.mirror(2))
            for ci, c in enumerate(copies):
                copy_sfx = " (mirror)" if ci > 0 else ""
                for k, axis in enumerate("xyz"):
                    over_lo = lo[k] - c.lo[k]
                    over_hi = c.hi[k] - hi[k]
                    if over_lo > TOL or over_hi > TOL:
                        side = "min" if over_lo > over_hi else "max"
                        over = max(over_lo, over_hi) * 100.0
                        res.e(
                            f"{tag}{copy_sfx} ({p.get('op')}) overshoots bbox on {axis} {side}: "
                            f"+{over:.1f} cm beyond tolerance {TOL * 100:.0f} cm "
                            f"(part {axis} range [{c.lo[k]:.3f}, {c.hi[k]:.3f}] vs bbox "
                            f"[{lo[k]:.3f}, {hi[k]:.3f}])"
                        )


def check_budgets(recipe: Dict[str, Any], res: Result) -> None:
    res.klass = _geom.class_of(recipe)
    budget = _geom.BUDGETS[res.klass]
    res.tris = _geom.recipe_tri_counts(recipe)
    lods = (("parts", res.tris[0], budget[0]), ("lod1", res.tris[1], budget[1]), ("lod2", res.tris[2], budget[2]))
    for name, tris, cap in lods:
        if name != "parts" and not recipe.get(name):
            res.w(f'{name} missing — run `npm run objects:lods` (build_lods.py) to auto-generate')
            continue
        if tris > cap:
            res.e(f"{name} has {tris} tris > budget {cap} for class:{res.klass}")


def check_anchors(recipe: Dict[str, Any], res: Result) -> None:
    anchors = recipe.get("anchors")
    if not anchors:
        return
    bbox = recipe["bbox"]
    lo = (-bbox[0] / 2, -0.0, -bbox[2] / 2)
    hi = (bbox[0] / 2, bbox[1], bbox[2] / 2)
    if not isinstance(anchors, dict):
        res.e("anchors must be an object of name -> [x,y,z]")
        return
    for name, a in anchors.items():
        if not _vec3(a):
            res.e(f"anchors.{name} must be [x,y,z] numbers")
            continue
        for k, axis in enumerate("xyz"):
            if a[k] < lo[k] - TOL or a[k] > hi[k] + TOL:
                res.e(
                    f"anchors.{name} outside bbox on {axis}: {a[k]:.3f} not in "
                    f"[{lo[k]:.3f}, {hi[k]:.3f}] (±{TOL * 100:.0f} cm)"
                )


# ------------------------------------------------------------------ driver

def check_recipe(path: Path) -> Result:
    rel = path.relative_to(REPO).as_posix()
    res = Result(rel)
    try:
        with open(path, "r", encoding="utf-8") as f:
            recipe = json.load(f, parse_constant=_reject_constant)
    except ValueError as e:  # includes JSONDecodeError + NaN rejection
        res.e(f"JSON parse failed: {e}")
        return res
    if not isinstance(recipe, dict):
        res.e("root is not an object")
        return res

    stem = path.stem
    folder = path.parent.name
    if recipe.get("id") != stem:
        res.e(f'id "{recipe.get("id")}" != filename "{stem}"')
    if recipe.get("category") != folder:
        res.e(f'category "{recipe.get("category")}" != folder "{folder}"')
    if not isinstance(recipe.get("label"), str) or not recipe.get("label"):
        res.e("label missing / not a string")
    if not isinstance(recipe.get("tags"), list) or not all(isinstance(t, str) for t in recipe.get("tags", [])):
        res.e("tags must be a list of strings")
    if not _num_list(recipe.get("bbox"), 3) or any(v <= 0 for v in recipe.get("bbox", [])):
        res.e("bbox must be [W,H,D] positive numbers")
        return res
    if not isinstance(recipe.get("parts"), list) or len(recipe.get("parts", [])) < 1:
        res.e("parts must be a non-empty list")
        return res

    check_materials(recipe, res)
    check_variants(recipe, res)

    nmats = len(recipe.get("materials", []))
    for lod_name in ("parts", "lod1", "lod2"):
        parts = recipe.get(lod_name)
        if parts is None:
            continue
        if not isinstance(parts, list):
            res.e(f"{lod_name} must be a list")
            continue
        for i, p in enumerate(parts):
            check_part(p, i, nmats, res, where=lod_name)
    check_geometry_fit(recipe, res)
    check_budgets(recipe, res)
    check_anchors(recipe, res)
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description="HARD GATE for placeable recipes")
    ap.add_argument("--category", help="only check public/assets/objects/catalog/<category>/")
    args = ap.parse_args()

    if not CATALOG.is_dir():
        print(f"ERROR: catalog folder not found: {CATALOG}", file=sys.stderr)
        return 1

    files: List[Path] = []
    if args.category:
        cat_dir = CATALOG / args.category
        if not cat_dir.is_dir():
            print(f"ERROR: unknown category folder: {cat_dir}", file=sys.stderr)
            return 1
        files = sorted(cat_dir.rglob("*.json"))
    else:
        files = sorted(CATALOG.rglob("*.json"))
    if not files:
        print("No recipes found — nothing to check (author some JSON first).")
        return 0

    per_cat: Dict[str, Dict[str, int]] = {}
    n_err = n_warn = 0
    lines: List[str] = []
    for path in files:
        res = check_recipe(path)
        cat = path.parent.name
        slot = per_cat.setdefault(cat, {"objects": 0, "errors": 0, "warnings": 0})
        slot["objects"] += 1
        status = "OK  "
        if res.warnings:
            status = "WARN"
            n_warn += len(res.warnings)
            slot["warnings"] += len(res.warnings)
        if res.errors:
            status = "FAIL"
            n_err += len(res.errors)
            slot["errors"] += len(res.errors)
        t = res.tris
        budget = _geom.BUDGETS[res.klass]
        lines.append(
            f"  {status} {res.rel}\n"
            f"       class:{res.klass}  tris {t[0]}/{t[1]}/{t[2]} "
            f"(budget {budget[0]}/{budget[1]}/{budget[2]})"
        )
        for msg in res.errors:
            lines.append(f"       E  {msg}")
        for msg in res.warnings:
            lines.append(f"       W  {msg}")

    print("=" * 78)
    print("OBJECT QA — placeable recipes (PART1-OBJECT-SPEC v1.0)")
    print("=" * 78)
    print("\n".join(lines))
    print("-" * 78)
    print(f"{'category':<18}{'objects':>8}{'errors':>8}{'warnings':>10}")
    for cat in sorted(per_cat):
        s = per_cat[cat]
        print(f"{cat:<18}{s['objects']:>8}{s['errors']:>8}{s['warnings']:>10}")
    print("-" * 78)
    verdict = "PASS (0 errors)" if n_err == 0 else f"FAIL ({n_err} error(s))"
    print(f"{len(files)} recipes — {verdict}, {n_warn} warning(s)")
    if n_err == 0 and n_warn > 0:
        print("warnings do not block, but fix them before requesting review.")
    return 1 if n_err > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
