#!/usr/bin/env python3
"""
w6_fit_bbox.py — recomputes each vegetation recipe's bbox from the TRUE geometry
union across parts+lod1+lod2 (lifting y so the lowest point sits at 0 and
recentering x/z so the pivot stays at bbox-bottom center), rounds up to whole cm,
and ITERATES until stable. Idempotent: a second run changes nothing.

The bbox is a promise to Part-2 agents: it must exactly contain the geometry.
Union over ALL lods is required because QA checks lod1/lod2 against the same bbox.

Per-op y/x/z placement handled:
  raw    -> positions (y at i%3==1, x i%3==0, z i%3==2)
  tube   -> path points (+ pos if present)
  lathe  -> profile y is baked geometry; lift/recenter profile unless pos[1]/pos[0z]
            already offsets it (then adjust pos instead — exactly one, never both)
  others -> pos
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, "/home/z/Jaipur-Wednesday/tools/objects")
import _geom

CAT = Path("/home/z/Jaipur-Wednesday/public/assets/objects/catalog/vegetation")


def union_all(d):
    lo = [math.inf] * 3
    hi = [-math.inf] * 3
    for lod_name in ("parts", "lod1", "lod2"):
        for p in d.get(lod_name) or []:
            aabb = _geom.part_aabb(p)
            if aabb is None:
                continue
            copies = [aabb]
            if p.get("mirror") == "x":
                copies.append(aabb.mirror(0))
            if p.get("mirror") == "z":
                copies.append(aabb.mirror(2))
            for c in copies:
                for k in range(3):
                    lo[k] = min(lo[k], c.lo[k])
                    hi[k] = max(hi[k], c.hi[k])
    return lo, hi


def shift_parts(d, dy, dx, dz):
    """Shift all geometry by (dx,dy,dz) handling every op's coordinate home."""
    for lod_name in ("parts", "lod1", "lod2"):
        for p in d.get(lod_name) or []:
            op = p.get("op")
            if op == "raw":
                pos = p.get("positions")
                if pos:
                    p["positions"] = [
                        pos[i] + (dx if i % 3 == 0 else dy if i % 3 == 1 else dz)
                        for i in range(len(pos))
                    ]
                continue
            if op == "tube" and "path" in p:
                p["path"] = [[round(q[0] + dx, 4), round(q[1] + dy, 4), round(q[2] + dz, 4)]
                             for q in p["path"]]
                if "pos" in p:
                    p["pos"][1] = round(p["pos"][1] + dy, 4)
                continue
            if op == "lathe" and "profile" in p:
                # y may live in the profile or in pos[1]; shift pos when it already
                # carries the y offset, else shift the profile. x/z go to pos.
                if "pos" in p and abs(p["pos"][1]) > 1e-6:
                    p["pos"][1] = round(p["pos"][1] + dy, 4)
                else:
                    p["profile"] = [[q[0], round(q[1] + dy, 4)] for q in p["profile"]]
                if "pos" in p:
                    p["pos"][0] = round(p["pos"][0] + dx, 4)
                    p["pos"][2] = round(p["pos"][2] + dz, 4)
                continue
            if "pos" in p:
                p["pos"][0] = round(p["pos"][0] + dx, 4)
                p["pos"][1] = round(p["pos"][1] + dy, 4)
                p["pos"][2] = round(p["pos"][2] + dz, 4)
    if d.get("anchors"):
        for v in d["anchors"].values():
            v[0] = round(v[0] + dx, 4)
            v[1] = round(v[1] + dy, 4)
            v[2] = round(v[2] + dz, 4)


def main():
    fixed = 0
    for f in sorted(CAT.glob("*.json")):
        d = json.loads(f.read_text())
        dirty = False
        for _ in range(6):  # iterate lift + recenter until stable
            lo, hi = union_all(d)
            dy = -lo[1] if abs(lo[1]) > 0.001 else 0.0
            cx = (lo[0] + hi[0]) / 2
            cz = (lo[2] + hi[2]) / 2
            dx = -cx if abs(cx) > 0.001 else 0.0
            dz = -cz if abs(cz) > 0.001 else 0.0
            if dy == 0.0 and dx == 0.0 and dz == 0.0:
                break
            shift_parts(d, dy, dx, dz)
            dirty = True
        lo, hi = union_all(d)
        W = math.ceil((hi[0] - lo[0]) * 100) / 100
        H = math.ceil((hi[1] - lo[1]) * 100) / 100
        D = math.ceil((hi[2] - lo[2]) * 100) / 100
        nb = [round(W, 2), round(H, 2), round(D, 2)]
        if nb != d["bbox"]:
            d["bbox"] = nb
            dirty = True
        if dirty:
            f.write_text(json.dumps(d, indent=2) + "\n")
            fixed += 1
    print(f"rebinned: {fixed}")


if __name__ == "__main__":
    main()
