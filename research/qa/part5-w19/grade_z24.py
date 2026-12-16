#!/usr/bin/env python3
"""
Exact Python mirror of `jw-bake --grade` for z24 (12 chunks: c14_15..c16_18).
Uses tools/part2/qa_zones.py Heightfield.load() so height sampling is bit-exact.
"""
import json
import math
import sys
from pathlib import Path

REPO = Path("/tmp/Jaipur-Wednesday")
sys.path.insert(0, str(REPO / "tools/part2"))
from qa_zones import Heightfield  # noqa: E402

CHUNKS = [f"c{cx}_{cz}" for cx in (14, 15, 16) for cz in (15, 16, 17, 18)]


def main():
    hf, warn = Heightfield.load()
    if hf is None:
        raise RuntimeError(f"Heightfield failed: {warn}")
    idx = json.loads((REPO / "public/assets/objects/index.json").read_text())
    bboxes = {}
    objs = idx.get("objects", {})
    if isinstance(objs, dict):
        for oid, item in objs.items():
            bboxes[oid] = item.get("bbox", [4, 2, 4])
    else:
        for item in objs:
            bboxes[item["id"]] = item.get("bbox", [4, 2, 4])

    total_p = 0
    slabs = 0
    bmid = bany = ball = fmid = fany = 0
    roots = root_b = root_f = 0
    deepest = (0.0, "")
    highest = (0.0, "")

    for cid in CHUNKS:
        p = REPO / f"public/world/part2/z24/chunks/{cid}.json"
        d = json.loads(p.read_text())
        for i, pl in enumerate(d.get("placements", [])):
            total_p += 1
            ref = pl["ref"]
            x, y, z = pl["pos"]
            rot = float(pl.get("rotY", 0.0))
            sc = pl.get("scale", [1, 1, 1])
            sx, sy, sz = (sc if isinstance(sc, list) else [sc, sc, sc])
            gy = hf.heightAt(x, z)
            dy = y - gy

            if ref.startswith("roads.seg.") or ref.startswith("roads.junc.") or ref.startswith("roads.curve."):
                slabs += 1
                bb = bboxes.get(ref, [7.0, 0.2, 5.0])
                hw, hd = bb[0] * sx * 0.5, bb[2] * sz * 0.5
                c, s = math.cos(rot), math.sin(rot)
                pts = [(x, z)]
                for lx in (-hw, hw):
                    for lz in (-hd, hd):
                        pts.append((x + lx * c + lz * s, z - lx * s + lz * c))
                dys = [y - hf.heightAt(px, pz) for px, pz in pts]
                mid_dy = dys[0]
                if mid_dy < -0.05:
                    bmid += 1
                if mid_dy > 0.10:
                    fmid += 1
                if any(v < -0.05 for v in dys):
                    bany += 1
                if all(v < -0.05 for v in dys):
                    ball += 1
                if any(v > 0.10 for v in dys):
                    fany += 1
                if mid_dy < deepest[0]:
                    deepest = (mid_dy, f"{cid}[{i}] {ref}")
                if mid_dy > highest[0]:
                    highest = (mid_dy, f"{cid}[{i}] {ref}")
            elif not ref.startswith("roads.") and pl.get("src", "").startswith("b"):
                roots += 1
                if dy < -0.05:
                    root_b += 1
                elif dy > 0.15:
                    root_f += 1

    print("z24 GRADE SUMMARY (12 chunks):")
    print(f"  total_placements = {total_p:,}")
    print(f"  road_slabs       = {slabs:,}")
    print(f"  Bmid = {bmid} ({100.0*bmid/max(1,slabs):.2f}%)  Bany = {bany} ({100.0*bany/max(1,slabs):.2f}%)  Ball = {ball}")
    print(f"  Fmid = {fmid} ({100.0*fmid/max(1,slabs):.2f}%)  Fany = {fany} ({100.0*fany/max(1,slabs):.2f}%)")
    print(f"  roots = {roots:,}  rootB = {root_b} ({100.0*root_b/max(1,roots):.2f}%)  rootF = {root_f} ({100.0*root_f/max(1,roots):.2f}%)")
    print(f"  deepest = {deepest[0]:+.4f}m ({deepest[1]})  highest = {highest[0]:+.4f}m ({highest[1]})")


if __name__ == "__main__":
    main()
