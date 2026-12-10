#!/usr/bin/env python3
"""a8_deep_analysis.py — W8 deep inventory of area a8 (Man Sagar South, Brahmapuri East & Jhotwara East).

Chunk layout (i = west->east, j = north->south; world X0=-4000+400i, Z0=-4000+400j):
  c12_5..c16_7  (i12-16 x j5-7)  +  c15_8..c16_12 (i15-16 x j8-12)
  -> i12..16 covers X in [800, 2800]; j5..12 covers Z in [-2000, 1200]

Key world coords:
  Jal Mahal (1974.9, -2305.1) — just NORTH of a8 (in a7 area c14_5? no, j index: z=-2305 -> j = (z+4000)/400 = 4.23 -> chunk c14_5 covers z in [-2000,-1600)
  Man Sagar Lake centroid (2224.6, -2675.8) — in a7 (i14, j3) area
  Causeway: the north-south road from south shore to Jal Mahal.
  Astrological Museum (1717.3, -1156.9) -> i=(1717+4000)/400=14.3, j=(-1157+4000)/400=7.1 -> c14_7
  Bangali Baba Temple (2694.3, -1576.1) -> i=16.7, j=6.06 -> c16_7
  Karbala Masjid (1939.7, -1578.1) -> i=14.8, j=6.06 -> c14_7
"""
import gzip, json, math, os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
CS = 400.0
WORLD = 8000.0

A8 = ["c%d_%d" % (i, j) for i in range(12, 17) for j in range(5, 8)] + \
     ["c%d_%d" % (i, j) for i in (15, 16) for j in range(8, 13)]


def load(cid):
    with gzip.open(os.path.join(CHUNKS, cid + ".json.gz"), "rt") as fh:
        return json.load(fh)


def origin(cid):
    i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
    return i * CS - WORLD / 2, j * CS - WORLD / 2


def centroid(b, x0, z0):
    n = len(b["p"]) // 2
    return (x0 + sum(b["p"][0::2]) / n / 100.0, z0 + sum(b["p"][1::2]) / n / 100.0)


def seg_d(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    if l2 == 0:
        return math.hypot(px - ax, pz - az)
    t = max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


print("=" * 100)
print("A8 CHUNK-BY-CHUNK INVENTORY")
print("=" * 100)
print(f"{'chunk':>7} {'nB':>5} {'tr':>4} {'sl':>3} {'tk':>3} {'wa':>3} {'zns':>3} {'roads(km)':>9} {'nm examples / water / zones':<60}")
tot = Counter()
for cid in A8:
    ch = load(cid)
    x0, z0 = origin(cid)
    nb = len(ch.get("b", []))
    tr = len(ch.get("tr", []))
    sl = len(ch.get("sl", []))
    tk = len(ch.get("tk", []))
    wa = len(ch.get("wa", []))
    zn = len(ch.get("zn", []))
    roadkm = 0.0
    for rd in ch.get("rd", []):
        pts = rd["pts"]
        for k in range(0, len(pts) - 2, 2):
            roadkm += math.hypot((pts[k + 2] - pts[k]) / 100.0, (pts[k + 3] - pts[k + 1]) / 100.0)
    nms = [b["nm"] for b in ch.get("b", []) if b.get("nm")][:3]
    wainfo = ""
    for w in ch.get("wa", []):
        xs = [x0 + w["p"][k] / 100.0 for k in range(0, len(w["p"]), 2)]
        zs = [z0 + w["p"][k + 1] / 100.0 for k in range(0, len(w["p"]), 2)]
        wainfo = f"WATER lvl={w['lvl']/100.0:.1f}m bbox=[{min(xs):.0f},{min(zs):.0f}]-[{max(xs):.0f},{max(zs):.0f}]"
    print(f"{cid:>7} {nb:>5} {tr:>4} {sl:>3} {tk:>3} {wa:>3} {zn:>3} {roadkm:>9.2f} {(' | '.join(nms))[:70]:<70}")
    if wainfo:
        print(f"{'':>7} {wainfo}")
    tot["b"] += nb; tot["tr"] += tr; tot["sl"] += sl; tot["tk"] += tk
print("TOTAL  ", dict(tot))

# ---- water polygon hunt: which a8 chunks touch Man Sagar? (wa is only 1 poly total in a8)
print()
print("=" * 100)
print("MAN SAGAR LAKE — water polygons in a8 chunks (south shore band, j5-j7, i13-16)")
print("=" * 100)
for cid in A8:
    ch = load(cid)
    for w in ch.get("wa", []):
        pts = [(x0 + w["p"][k] / 100.0, z0 + w["p"][k + 1] / 100.0) for k in range(0, len(w["p"]), 2)] if False else None
        x0, z0 = origin(cid)
        poly = [(x0 + w["p"][k] / 100.0, z0 + w["p"][k + 1] / 100.0) for k in range(0, len(w["p"]), 2)]
        xs = [p[0] for p in poly]; zs = [p[1] for p in poly]
        print(f"  {cid}: water poly lvl={w['lvl']/100.0:.1f}m, {len(poly)} pts, bbox X[{min(xs):.0f},{max(xs):.0f}] Z[{min(zs):.0f},{max(zs):.0f}]")
        # south shore = points with maximal Z in this poly (Z points south)
        zs_sorted = sorted(poly, key=lambda p: p[1], reverse=True)[:12]
        print("     southmost pts:", [(round(p[0]), round(p[1])) for p in zs_sorted])

# the lake is likely in a7 chunks (north of j5). Also check the south-shore line: z of the
# northernmost a8 buildings vs water. Man Sagar lake's southern edge z?
print()
print("LAKE SOUTH EDGE: water polys in NEIGHBOR chunks that overlap a8 bbox band z in [-2000,-1600):")
for i in range(12, 17):
    for j in range(3, 6):
        cid = f"c{i}_{j}"
        if cid in A8: continue
        ch = load(cid)
        x0, z0 = origin(cid)
        for w in ch.get("wa", []):
            poly = [(x0 + w["p"][k] / 100.0, z0 + w["p"][k + 1] / 100.0) for k in range(0, len(w["p"]), 2)]
            zs = [p[1] for p in poly]; xs = [p[0] for p in poly]
            zmax = max(zs)
            if zmax > -2100:  # southern extent
                print(f"  {cid}: lvl={w['lvl']/100.0:.1f}m z-range[{min(zs):.0f},{zmax:.0f}] x[{min(xs):.0f},{max(xs):.0f}]")
                south = sorted(poly, key=lambda p: p[1], reverse=True)[:14]
                print("    southmost:", [(round(p[0]), round(p[1])) for p in south])

# ---- heightmap around the south shore
print()
print("=" * 100)
print("HEIGHTFIELD SAMPLES (heightfield sampling of heightmap.bin, world X/Z)")
print("=" * 100)
import struct
hm = struct.unpack
with open(os.path.join(ROOT, "public", "world", "heightmap.bin"), "rb") as fh:
    data = fh.read()
arr = memoryview(data)
N = 1024
def h_at(x, z):
    # row 0 = north edge (Z=-4000), col 0 = west (X=-4000)
    u = (x + 4000) / 8000 * (N - 1)
    v = (z + 4000) / 8000 * (N - 1)
    i0, j0 = int(u), int(v)
    i1, j1 = min(i0 + 1, N - 1), min(j0 + 1, N - 1)
    fu, fv = u - i0, v - j0
    def g(ii, jj):
        off = (jj * N + ii) * 2
        return (arr[off] | (arr[off + 1] << 8)) / 100.0
    return (g(i0, j0) * (1 - fu) + g(i1, j0) * fu) * (1 - fv) + (g(i0, j1) * (1 - fu) + g(i1, j1) * fu) * fv
for label, x, z in [
    ("Jal Mahal", 1974.9, -2305.1), ("Lake centre", 2224.6, -2675.8),
    ("South shore mid", 2000, -2100), ("South shore west", 1600, -2100), ("South shore east", 2500, -2100),
    ("Causeway drive pos", 1900, -2200), ("Causeway south end", 1900, -1600),
    ("Astro Museum", 1717.3, -1156.9), ("Bangali Baba", 2694.3, -1576.1), ("Karbala Masjid", 1939.7, -1578.1),
    ("Dense east centre (i15,j9)", 2300, -400), ("NE tail (i16,j5)", 2700, -1900),
    ("NE tail (i16,j7)", 2700, -1100), ("Brahmapuri E (i13,j6)", 1300, -1500),
]:
    print(f"  {label:<30} ({x:6.0f},{z:6.0f}) -> {h_at(x, z):7.2f} m")

# ---- landmark building hunt
print()
print("=" * 100)
print("LANDMARK BUILDINGS IN a8 (nm contains keywords or near known coords)")
print("=" * 100)
KEY = [("astro", None), ("bangali", None), ("karbala", None), ("masjid", None), ("mandir", None), ("temple", None), ("hospital", None), ("mall", None), ("school", None), ("garden", None), ("park", None), ("hotel", None), ("fort", None), ("mahal", None), ("palace", None)]
for cid in A8:
    ch = load(cid)
    x0, z0 = origin(cid)
    for bi, b in enumerate(ch.get("b", [])):
        nm = (b.get("nm") or "")
        lnl = nm.lower()
        if any(k in lnl for k, _ in KEY):
            cx, cz = centroid(b, x0, z0)
            print(f"  {cid}[{bi}] '{nm}' r={b.get('r')} h={b.get('h',0)/100.0:.1f}m f={b.get('f')} area~{b.get('a','?')} at ({cx:.0f},{cz:.0f})")

# near the 3 named landmarks
print()
print("BUILDINGS WITHIN 60 m OF KEY LANDMARKS (the future hero sites):")
LM = [("Astro Museum", 1717.3, -1156.9), ("Bangali Baba", 2694.3, -1576.1), ("Karbala Masjid", 1939.7, -1578.1), ("Jal Mahal area", 1974.9, -2305.1)]
for label, lx, lz in LM:
    near = []
    for cid in A8:
        ch = load(cid)
        x0, z0 = origin(cid)
        for bi, b in enumerate(ch.get("b", [])):
            cx, cz = centroid(b, x0, z0)
            if math.hypot(cx - lx, cz - lz) < 70:
                near.append((cid, bi, round(cx - lx, 1), round(cz - lz, 1), b.get("nm"), b.get("r"), b.get("h", 0) / 100.0))
    print(f"  {label}: {len(near)} within 70m")
    for n in near[:12]:
        print(f"    {n[0]}[{n[1]}] off=({n[2]},{n[3]}) '{n[4]}' r={n[5]} h={n[6]:.1f}m")

# ---- road structure: the causeway
print()
print("=" * 100)
print("ROADS: long N-S roads in a8 (potential causeway) — roads with |dz|>150m per chunk")
print("=" * 100)
for cid in A8:
    ch = load(cid)
    x0, z0 = origin(cid)
    for rd in ch.get("rd", []):
        pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0) for k in range(0, len(rd["pts"]), 2)]
        if len(pts) < 2: continue
        dz = pts[-1][1] - pts[0][1]
        dx = pts[-1][0] - pts[0][0]
        L = math.hypot(dx, dz)
        if L > 250:
            print(f"  {cid} cl={rd.get('cl')} w={rd.get('w',0)/100.0:.0f}m L={L:.0f}m  ({pts[0][0]:.0f},{pts[0][1]:.0f})->({pts[-1][0]:.0f},{pts[-1][1]:.0f}) '{rd.get('nm','')}'")

print()
print("NAMED ROADS (all, with class):")
seen = set()
for cid in A8:
    ch = load(cid)
    x0, z0 = origin(cid)
    for rd in ch.get("rd", []):
        nm = rd.get("nm")
        if not nm: continue
        pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0) for k in range(0, len(rd["pts"]), 2)]
        key = (nm, round(pts[0][0] / 50), round(pts[0][1] / 50))
        if key in seen: continue
        seen.add(key)
        print(f"  '{nm}' cl={rd.get('cl')} w={rd.get('w',0)/100.0:.1f}m ({pts[0][0]:.0f},{pts[0][1]:.0f})->({pts[-1][0]:.0f},{pts[-1][1]:.0f})")
