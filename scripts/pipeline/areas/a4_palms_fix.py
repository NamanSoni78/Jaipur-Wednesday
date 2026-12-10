#!/usr/bin/env python3
"""a4_palms_fix.py — ensure palm pairs actually landed at the temple gates.

The generic a4_props.py candidates at Govind Dev Ji / Ishwar Singh Ji Chatri
were mostly blocked by ancillary buildings. This pass scans each site for
genuinely open spots (building-free, off pavement, in-chunk) and places a
symmetric palm pair flanking the gate axis. Idempotent via 6 m palm dedup.
"""
import gzip
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CH = os.path.join(ROOT, "public", "world", "chunks")

def load(cid):
    return json.load(gzip.open(os.path.join(CH, f"{cid}.json.gz"), "rt"))

def save(cid, data):
    with gzip.open(os.path.join(CH, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))

def origin(cid):
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    return i * 400 - 4000, j * 400 - 4000

def pip(px, pz, poly):
    n = len(poly); ins = False; j = n - 1
    for i in range(n):
        xi, zi = poly[i]; xj, zj = poly[j]
        if (zi > pz) != (zj > pz) and px < (xj - xi) * (pz - zi) / (zj - zi) + xi:
            ins = not ins
        j = i
    return ins

def segd(px, pz, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dz * dz
    t = 0 if l2 == 0 else max(0, min(1, ((px - a[0]) * dx + (pz - a[1]) * dz) / l2))
    return math.hypot(px - (a[0] + t * dx), pz - (a[1] + t * dz))

def clear(px, pz, polys, roads, rw, trees_w, margin_road=1.0):
    if any(pip(px, pz, p) for p in polys):
        return False
    if any(math.hypot(px - t[0], pz - t[1]) < 6.0 for t in trees_w):
        return False
    for pts, w in zip(roads, rw):
        for k in range(len(pts) - 1):
            if segd(px, pz, pts[k], pts[k + 1]) < w / 2 + margin_road:
                return False
    return True

# (chunk, gate axis point (gx,gz), gate direction unit (dx,dz), pair offset,
#  search distances along the axis)
SITES = [
    ("c12_12", (904.8, 1060.5), (1.0, 0.0), 6.5, [30.0, 36.0, 42.0, 48.0]),   # Govind Dev Ji east gate
    ("c11_12", (729.5, 1167.8), (0.0, 1.0), 5.5, [18.0, 24.0, 30.0]),          # Ishwar Singh Ji Chatri
    ("c11_11", (701.0, 461.3), (0.0, -1.0), 5.0, [16.0, 22.0]),                # Shiva Temple (add N palm if missing)
]

def main():
    rng = random.Random("a4-palms-fix")
    for cid, (gx, gz), (dx, dz), off, dists in SITES:
        ch = load(cid)
        ox, oz = origin(cid)
        polys = [[(ox + b["p"][k] / 100, oz + b["p"][k + 1] / 100)
                  for k in range(0, len(b["p"]), 2)] for b in ch.get("b", []) if len(b.get("p", [])) >= 6]
        roads = [[(ox + r["pts"][k] / 100, oz + r["pts"][k + 1] / 100)
                  for k in range(0, len(r["pts"]), 2)] for r in ch.get("rd", [])]
        rw = [r.get("w", 500) / 100 for r in ch.get("rd", [])]
        tr = ch.get("tr", [])
        trees_w = [(ox + t[0] / 100, oz + t[1] / 100) for t in tr]
        # SITE IDEMPOTENCY: any palm already within 55 m of the gate point
        # means this site was treated — skip entirely.
        palms_near = [t for t in trees_w
                      if math.hypot(t[0] - gx, t[1] - gz) < 55.0]
        # count only palms (kind 1) near gate
        palm_count = sum(1 for t in tr if t[3] == 1 and
                          math.hypot(ox + t[0] / 100 - gx, oz + t[1] / 100 - gz) < 55.0)
        if palm_count >= 2:
            print(f"  {cid}: gate palms already present ({palm_count}) — skip")
            continue
        placed = 0
        for d in dists:
            # pair flanking the axis at distance d
            ax, az = gx + dx * d, gz + dz * d
            pxn, pzn = ax - dz * off, az + dx * off   # normal offset
            pxs, pzs = ax + dz * off, az - dx * off
            for (px, pz) in (pxn, pzn), (pxs, pzs):
                if len(tr) >= 400:
                    break
                if not (0 <= px - ox < 400 and 0 <= pz - oz < 400):
                    continue
                if clear(px, pz, polys, roads, rw, trees_w):
                    tr.append([int(round((px - ox) * 100)), int(round((pz - oz) * 100)),
                               95 + int(rng.random() * 20), 1])
                    trees_w.append((px, pz))
                    placed += 1
            if placed >= 2:
                break
        ch["tr"] = tr
        save(cid, ch)
        palms = [(ox + t[0] / 100, oz + t[1] / 100) for t in tr if t[3] == 1]
        print(f"  {cid}: placed {placed} gate palms; total palms in chunk: {len(palms)}")

if __name__ == "__main__":
    main()
