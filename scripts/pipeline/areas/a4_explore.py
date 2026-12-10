#!/usr/bin/env python3
"""a4_explore.py — deep exploration of area a4 for W4 analysis.
Read-only. Outputs: road inventory with names, Gaitor tomb records, temple
records, chunk-level building density, highway corridor geometry."""
import gzip, json, math, os
from collections import Counter, defaultdict

ROOT = "/home/z/my-project/Jaipur-Wednesday"
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
AREA = json.load(open(os.path.join(ROOT, "public", "world", "areas.json")))
a4 = [a for a in AREA["areas"] if a["id"] == "a4"][0]
CS, WORLD = 400.0, 8000.0

def load(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)

def centroid(b, x0, z0):
    n = len(b["p"]) // 2
    return (x0 + sum(b["p"][0::2]) / n / 100.0, z0 + sum(b["p"][1::2]) / n / 100.0)

print("=" * 70)
print("ROADS with names (class, km, name, chunk sample)")
roads = defaultdict(float)
road_names = defaultdict(set)
for cid in a4["chunks"]:
    ch = load(cid)
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
    for rd in ch.get("rd", []):
        pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
               for k in range(0, len(rd["pts"]), 2)]
        L = sum(math.hypot(pts[k+1][0]-pts[k][0], pts[k+1][1]-pts[k][1]) for k in range(len(pts)-1))
        key = (rd.get("cl", 0), rd.get("nm", "") or "(unnamed)")
        roads[key] += L
        road_names[key].add(cid)
for (cl, nm), L in sorted(roads.items(), key=lambda kv: -kv[1]):
    if L > 100:
        print(f"  cl={cl} {L/1000:5.2f} km  {nm[:60]:<60} chunks={sorted(road_names[(cl,nm)])[:4]}")

print("=" * 70)
print("NAMED BUILDINGS (name, chunk, world xy, h, f, r, flags)")
for cid in a4["chunks"]:
    ch = load(cid)
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
    for bi, b in enumerate(ch.get("b", [])):
        if b.get("nm"):
            cx, cz = centroid(b, x0, z0)
            flags = "".join(k for k in ("hx", "up", "ov", "t", "g", "ch", "cr", "rf") if b.get(k) is not None and b.get(k) != 0)
            print(f"  {cid} idx={bi:4d} ({cx:7.1f},{cz:7.1f}) h={b.get('h',0)/100:.1f}m f={b.get('f')} "
                  f"r={b.get('r')} area~{'' if not b.get('p') else ''} [{flags}] {b['nm'][:44]}")

print("=" * 70)
print("PER-CHUNK density + props")
for cid in a4["chunks"]:
    ch = load(cid)
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
    nb = len(ch.get("b", []))
    nt = len(ch.get("tr", []))
    ns = len(ch.get("sl", []))
    nk = len(ch.get("tk", []))
    zn = Counter(z.get("t", -1) for z in ch.get("zn", []))
    wa = len(ch.get("wa", []))
    # world center of chunk
    print(f"  {cid}: b={nb:4d} tr={nt:3d} sl={ns:3d} tk={nk:3d} wa={wa} zn={dict(zn)} "
          f"center=({x0+200:.0f},{z0+200:.0f})")

print("=" * 70)
print("ZONES detail (park polygons > 5000 m2)")
for cid in a4["chunks"]:
    ch = load(cid)
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
    for zi, z in enumerate(ch.get("zn", [])):
        if z.get("t") == 0:  # park
            p = z["p"]
            pts = [(x0 + p[k] / 100.0, z0 + p[k + 1] / 100.0) for k in range(0, len(p), 2)]
            a = 0.0
            for k in range(len(pts)):
                m = (k + 1) % len(pts)
                a += pts[k][0] * pts[m][1] - pts[m][0] * pts[k][1]
            a = abs(a) / 2
            cxx = sum(p[0] for p in pts) / len(pts)
            czz = sum(p[1] for p in pts) / len(pts)
            print(f"  {cid} zn{zi}: {a:8.0f} m2 center=({cxx:.0f},{czz:.0f}) pts={len(pts)}")

print("=" * 70)
print("WATER polys")
for cid in a4["chunks"]:
    ch = load(cid)
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
    for wi, w in enumerate(ch.get("wa", [])):
        p = w["p"]
        pts = [(x0 + p[k] / 100.0, z0 + p[k + 1] / 100.0) for k in range(0, len(p), 2)]
        cxx = sum(p[0] for p in pts) / len(pts)
        czz = sum(p[1] for p in pts) / len(pts)
        print(f"  {cid} wa{wi}: lvl={w.get('lvl')} center=({cxx:.0f},{czz:.0f}) pts={len(pts)}")
