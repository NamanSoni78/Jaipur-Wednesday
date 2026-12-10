"""
_geom.py — pure-python mirror of src/game/objects/interpreter.ts.

Single source of geometry truth for the three object tools (build_index.py,
qa_objects.py, build_lods.py). Mirrors, EXACTLY:
  * euler_xyz()        — the Euler-XYZ-in-degrees convention (Rx·Ry·Rz, the
                         three.js 'XYZ' matrix) used by the interpreter.
  * part_tri_count()   — exact per-part triangle counts (incl. mirror doubling).
  * part_aabb()        — analytic part AABB in OBJECT space (rot then pos,
                         both mirror copies unioned). Round ops (cyl, cone,
                         sphere, lathe) use EXACT support-function bounds;
                         box/plane/extrude rotate their actual points;
                         tube uses path-bounds ± r per the Task-B contract;
                         raw rotates its explicit vertices.
  * part_volume()      — approximate part volume, used by build_lods to decide
                         which parts to drop for LOD1/LOD2.

If you change interpreter.ts, change this file in the same commit.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

# Triangle budgets per class (mirror of types.ts BUDGETS).
BUDGETS: Dict[str, Tuple[int, int, int]] = {
    "default": (350, 140, 60),
    "detail": (1200, 450, 180),
    "hero": (3000, 1000, 350),
    "vegetation": (800, 300, 100),
}

# Valid geometry ops (mirror of PartRecipe["op"]).
OPS = {"box", "plane", "cyl", "cone", "sphere", "lathe", "extrude", "tube", "raw"}


def class_of(recipe: Dict[str, Any]) -> str:
    """class:detail / class:hero / class:vegetation tag -> budget key."""
    for t in recipe.get("tags", []):
        if isinstance(t, str) and t.startswith("class:"):
            key = t.split(":", 1)[1]
            if key in BUDGETS:
                return key
    return "default"


def js_round(x: float) -> int:
    """JavaScript Math.round (half up), unlike python's banker's rounding."""
    return int(math.floor(x + 0.5))


# ---------------------------------------------------------------- rotations

def euler_xyz(rx: float, ry: float, rz: float) -> List[float]:
    """Row-major 3x3 of Rx·Ry·Rz with angles in DEGREES (three.js 'XYZ').

    Identical closed form to interpreter.ts eulerXYZ().
    """
    x, y, z = math.radians(rx), math.radians(ry), math.radians(rz)
    cx, sx = math.cos(x), math.sin(x)
    cy, sy = math.cos(y), math.sin(y)
    cz, sz = math.cos(z), math.sin(z)
    return [
        cy * cz, -cy * sz, sy,
        sx * sy * cz + cx * sz, -sx * sy * sz + cx * cz, -sx * cy,
        -cx * sy * cz + sx * sz, cx * sy * sz + sx * cz, cx * cy,
    ]


def mat3_apply(m: Sequence[float], v: Sequence[float]) -> Tuple[float, float, float]:
    return (
        m[0] * v[0] + m[1] * v[1] + m[2] * v[2],
        m[3] * v[0] + m[4] * v[1] + m[5] * v[2],
        m[6] * v[0] + m[7] * v[1] + m[8] * v[2],
    )


def _part_transform(p: Dict[str, Any]):
    """(matrix, pos) of a part. `raw` ignores pos (types.ts contract)."""
    rot = p.get("rot", [0, 0, 0])
    pos = [0.0, 0.0, 0.0] if p.get("op") == "raw" else p.get("pos", [0, 0, 0])
    return euler_xyz(rot[0], rot[1], rot[2]), (float(pos[0]), float(pos[1]), float(pos[2]))


# ------------------------------------------------------------- tri counts

def part_tri_count(p: Dict[str, Any]) -> int:
    """EXACT triangle count of one part incl. mirror duplication.

    Mirrors interpreter.ts partTriCount():
      box 12 | plane 2 | cyl seg*2 (+seg per existing cap when capped)
      cone seg (+seg base when capped) | sphere 2*seg^2
      lathe (rows-1)*seg*2 | extrude bands*n*2 + 2*(n-2), bands=3 if bevel
      tube (n-1)*seg*2 (seg default 4) | raw len(idx)/3
    seg is clamped to >= 3 exactly like the interpreter (Math.max(3, round)).
    """
    op = p.get("op")
    seg = max(3, js_round(p.get("seg", 12)))
    size = p.get("size", [])
    if op == "box":
        t = 12
    elif op == "plane":
        t = 2
    elif op == "cyl":
        rt = float(size[0]) if len(size) > 0 else 0.5
        rb = float(size[1]) if len(size) > 1 else 0.5
        t = seg * 2
        if p.get("capped", True):
            if rt > 0:
                t += seg
            if rb > 0:
                t += seg
    elif op == "cone":
        r = float(size[0]) if len(size) > 0 else 0.5
        t = seg + (seg if (p.get("capped", True) and r > 0) else 0)
    elif op == "sphere":
        t = 2 * seg * seg
    elif op == "lathe":
        t = max(0, len(p.get("profile", [])) - 1) * seg * 2
    elif op == "extrude":
        n = len(p.get("shape", []))
        bands = 3 if p.get("bevel") else 1
        t = 0 if n < 3 else bands * n * 2 + 2 * (n - 2)
    elif op == "tube":
        t = max(0, len(p.get("path", [])) - 1) * max(3, js_round(p.get("seg", 4))) * 2
    elif op == "raw":
        t = len(p.get("indices", [])) // 3
    else:
        t = 0
    if p.get("mirror") in ("x", "z"):
        t *= 2
    return t


def parts_tri_count(parts: List[Dict[str, Any]]) -> int:
    return sum(part_tri_count(p) for p in parts)


def recipe_tri_counts(recipe: Dict[str, Any]) -> Tuple[int, int, int]:
    """[lod0, lod1, lod2]; missing lods count 0 (QA warns about those)."""
    return (
        parts_tri_count(recipe.get("parts", [])),
        parts_tri_count(recipe.get("lod1", [])),
        parts_tri_count(recipe.get("lod2", [])),
    )


# ------------------------------------------------------------------- AABBs

class Aabb:
    """Axis-aligned box; lo/hi are 3-lists (None-state = +inf/-inf)."""

    __slots__ = ("lo", "hi")

    def __init__(self) -> None:
        self.lo: List[float] = [math.inf] * 3
        self.hi: List[float] = [-math.inf] * 3

    def point(self, v: Sequence[float]) -> None:
        for k in range(3):
            if v[k] < self.lo[k]:
                self.lo[k] = v[k]
            if v[k] > self.hi[k]:
                self.hi[k] = v[k]

    def sphere(self, c: Sequence[float], r: float) -> None:
        for k in range(3):
            self.lo[k] = min(self.lo[k], c[k] - r)
            self.hi[k] = max(self.hi[k], c[k] + r)

    def add(self, other: "Aabb") -> None:
        for k in range(3):
            self.lo[k] = min(self.lo[k], other.lo[k])
            self.hi[k] = max(self.hi[k], other.hi[k])

    def mirror(self, axis: int) -> "Aabb":
        out = Aabb()
        for k in range(3):
            if k == axis:
                out.lo[k], out.hi[k] = -self.hi[k], -self.lo[k]
            else:
                out.lo[k], out.hi[k] = self.lo[k], self.hi[k]
        return out

    def valid(self) -> bool:
        return all(math.isfinite(x) for x in self.lo + self.hi)


def _disks_aabb(centers, radii, axis_u) -> Aabb:
    """Exact AABB of a set of parallel disks (centers, radii, plane normal).

    A disk's support along a unit axis d is d·c + r·sqrt(1-(d·u)^2); the
    union over the disks is exact for any solid of revolution whose profile
    circles are those disks (the surface's axis support is attained on them).
    """
    bb = Aabb()
    for k in range(3):
        du = axis_u[k]
        perp = math.sqrt(max(0.0, 1.0 - du * du))
        for c, r in zip(centers, radii):
            bb.hi[k] = max(bb.hi[k], c[k] + r * perp)
            bb.lo[k] = min(bb.lo[k], c[k] - r * perp)
    return bb


def part_aabb(p: Dict[str, Any]) -> Optional[Aabb]:
    """Analytic AABB of a part in OBJECT space, or None if not computable."""
    m, pos = _part_transform(p)
    op = p.get("op")
    size = p.get("size", [])

    if op == "box":
        if len(size) != 3:
            return None
        w, h, d = float(size[0]), float(size[1]), float(size[2])
        bb = Aabb()
        for x in (-w / 2, w / 2):
            for y in (-h / 2, h / 2):
                for z in (-d / 2, d / 2):
                    v = mat3_apply(m, (x, y, z))
                    bb.point((v[0] + pos[0], v[1] + pos[1], v[2] + pos[2]))
        return bb

    if op == "plane":
        if len(size) < 2:
            return None
        w, h = float(size[0]), float(size[1])
        bb = Aabb()
        for x in (-w / 2, w / 2):
            for y in (-h / 2, h / 2):
                v = mat3_apply(m, (x, y, 0.0))
                bb.point((v[0] + pos[0], v[1] + pos[1], v[2] + pos[2]))
        return bb

    if op in ("cyl", "cone", "lathe"):
        axis_u = mat3_apply(m, (0.0, 1.0, 0.0))
        if op == "cyl":
            if len(size) != 3:
                return None
            rt, rb, h = float(size[0]), float(size[1]), float(size[2])
            centers_local = [(0.0, h / 2, 0.0), (0.0, -h / 2, 0.0)]
            radii = [rt, rb]
        elif op == "cone":
            if len(size) != 2:
                return None
            r, h = float(size[0]), float(size[1])
            centers_local = [(0.0, -h / 2, 0.0)]
            radii = [r]
        else:
            prof = p.get("profile", [])
            if len(prof) < 2:
                return None
            centers_local = [(0.0, float(pt[1]), 0.0) for pt in prof]
            radii = [max(0.0, float(pt[0])) for pt in prof]
        centers = []
        for c in centers_local:
            v = mat3_apply(m, c)
            centers.append((v[0] + pos[0], v[1] + pos[1], v[2] + pos[2]))
        bb = _disks_aabb(centers, radii, axis_u)
        if op == "cone":
            # the apex point can dominate where the base disk does not
            av = mat3_apply(m, (0.0, float(size[1]) / 2.0, 0.0))
            bb.point((av[0] + pos[0], av[1] + pos[1], av[2] + pos[2]))
        return bb

    if op == "sphere":
        if len(size) < 1:
            return None
        bb = Aabb()
        bb.sphere(pos, float(size[0]))
        return bb

    if op == "extrude":
        shape = p.get("shape", [])
        if len(shape) < 3:
            return None
        depth = float(p.get("depth", 0.1))
        bb = Aabb()
        for pt in shape:
            for z in (0.0, depth):
                v = mat3_apply(m, (float(pt[0]), float(pt[1]), z))
                bb.point((v[0] + pos[0], v[1] + pos[1], v[2] + pos[2]))
        return bb

    if op == "tube":
        path = p.get("path", [])
        if len(path) < 2:
            return None
        r = float(p.get("r", 0.02))
        bb = Aabb()
        for pt in path:
            v = mat3_apply(m, (float(pt[0]), float(pt[1]), float(pt[2])))
            bb.sphere((v[0] + pos[0], v[1] + pos[1], v[2] + pos[2]), r)
        return bb

    if op == "raw":
        posns = p.get("positions", [])
        if len(posns) == 0 or len(posns) % 3 != 0:
            return None
        bb = Aabb()
        for i in range(0, len(posns), 3):
            v = mat3_apply(m, (float(posns[i]), float(posns[i + 1]), float(posns[i + 2])))
            bb.point(v)  # raw ignores pos
        return bb

    return None


def recipe_bounds(parts: List[Dict[str, Any]]) -> Aabb:
    """Union AABB of every part (incl. mirrored copies)."""
    bb = Aabb()
    for p in parts:
        part = part_aabb(p)
        if part is None or not part.valid():
            continue
        bb.add(part)
        if p.get("mirror") == "x":
            bb.add(part.mirror(0))
        elif p.get("mirror") == "z":
            bb.add(part.mirror(2))
    if not bb.valid():
        bb = Aabb()
        bb.lo = [0.0, 0.0, 0.0]
        bb.hi = [0.0, 0.0, 0.0]
    return bb


# ----------------------------------------------------------------- volumes

def part_volume(p: Dict[str, Any]) -> float:
    """Approximate solid volume — used ONLY by build_lods to rank parts."""
    op = p.get("op")
    size = p.get("size", [])
    try:
        if op == "box":
            return float(size[0]) * float(size[1]) * float(size[2])
        if op == "plane":
            return 0.001 * float(size[0]) * float(size[1])
        if op == "cyl":
            rt, rb, h = float(size[0]), float(size[1]), float(size[2])
            return math.pi * h / 3.0 * (rt * rt + rt * rb + rb * rb)
        if op == "cone":
            return math.pi * float(size[0]) ** 2 * float(size[1]) / 3.0
        if op == "sphere":
            return 4.0 / 3.0 * math.pi * float(size[0]) ** 3
        if op == "lathe":
            prof = p.get("profile", [])
            vol = 0.0
            for i in range(len(prof) - 1):
                r0, y0 = float(prof[i][0]), float(prof[i][1])
                r1, y1 = float(prof[i + 1][0]), float(prof[i + 1][1])
                dy = abs(y1 - y0)
                vol += math.pi * dy / 3.0 * (r0 * r0 + r0 * r1 + r1 * r1)
            return vol
        if op == "extrude":
            shape = p.get("shape", [])
            if len(shape) < 3:
                return 0.0
            area = 0.0
            n = len(shape)
            for i in range(n):
                x0, y0 = float(shape[i][0]), float(shape[i][1])
                x1, y1 = float(shape[(i + 1) % n][0]), float(shape[(i + 1) % n][1])
                area += x0 * y1 - x1 * y0
            return abs(area / 2.0) * float(p.get("depth", 0.1))
        if op == "tube":
            path = p.get("path", [])
            length = 0.0
            for i in range(len(path) - 1):
                length += math.dist(path[i], path[i + 1])
            return math.pi * float(p.get("r", 0.02)) ** 2 * length
        if op == "raw":
            posns = p.get("positions", [])
            if len(posns) < 9:
                return 0.0
            xs = posns[0::3]
            ys = posns[1::3]
            zs = posns[2::3]
            return (max(xs) - min(xs)) * (max(ys) - min(ys)) * (max(zs) - min(zs))
    except (IndexError, TypeError, ValueError):
        return 0.0
    return 0.0
