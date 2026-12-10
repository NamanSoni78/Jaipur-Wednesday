#!/usr/bin/env python3
"""
w6_fit_bbox.py — recomputes each vegetation recipe's bbox from the TRUE geometry
union across parts+lod1+lod2 (recentering x/z so the pivot stays at bbox-bottom
center), then rounds up to whole cm. Run after any recipe change; then re-run QA.

The bbox is a promise to Part-2 agents: it must exactly contain the geometry.
Taking the union over ALL lods (not just parts) is required because QA checks
lod1/lod2 against the same bbox.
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


def main():
    fixed = 0
    for f in sorted(CAT.glob("*.json")):
        d = json.loads(f.read_text())
        dirty = False
        lo, hi = union_all(d)
        # lift parts so the lowest geometry point sits at y=0 (pivot = bbox bottom)
        if lo[1] < -0.001:
            lift = -lo[1]
            for lod_name in ("parts", "lod1", "lod2"):
                for pp in d.get(lod_name) or []:
                    if pp.get("op") == "raw":
                        pp["positions"] = [pp["positions"][i] + lift if (i % 3 == 1) else pp["positions"][i]
                                           for i in range(len(pp["positions"]))]
                        dirty = True
                    elif "pos" in pp:
                        pp["pos"][1] = round(pp["pos"][1] + lift, 4)
                        dirty = True
            if "anchors" in d and d["anchors"]:
                for k, v in d["anchors"].items():
                    v[1] = round(v[1] + lift, 4)
                    dirty = True
            lo, hi = union_all(d)
        cx = (lo[0] + hi[0]) / 2
        cz = (lo[2] + hi[2]) / 2
        if abs(cx) > 0.005 or abs(cz) > 0.005:
            for lod_name in ("parts", "lod1", "lod2"):
                for p in d.get(lod_name) or []:
                    if p.get("op") != "raw" and "pos" in p:
                        p["pos"][0] = round(p["pos"][0] - cx, 4)
                        p["pos"][2] = round(p["pos"][2] - cz, 4)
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
