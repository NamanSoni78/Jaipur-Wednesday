#!/usr/bin/env python3
"""a4_explore2.py — terrain sampling around Gaitor, footprint search near
Govind Dev Ji / Subhash Chowk / Ishwar Singh Ji Chatri / museums / schools."""
import gzip, json, math, os, struct

ROOT = "/home/z/my-project/Jaipur-Wednesday"
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
HM = os.path.join(ROOT, "public", "world", "heightmap.bin")
CS, WORLD, RES = 400.0, 8000.0, 1024

hm = struct.unpack(f"<{RES*RES}H", open(HM, "rb").read())

def height_at(x, z):
    """bilinear sample, mirrors engine heightfield"""
    fx = (x + WORLD / 2) / WORLD * (RES - 1)
    fz = (z + WORLD / 2) / WORLD * (RES - 1)
    x0, z0 = int(fx), int(fz)
    x1, z1 = min(x0 + 1, RES - 1), min(z0 + 1, RES - 1)
    tx, tz = fx - x0, fz - z0
    h00 = hm[z0 * RES + x0]; h10 = hm[z0 * RES + x1]
    h01 = hm[z1 * RES + x0]; h11 = hm[z1 * RES + x1]
    return (h00 * (1 - tx) * (1 - tz) + h10 * tx * (1 - tz) +
            h01 * (1 - tx) * tz + h11 * tx * tz) / 100.0

print("TERRAIN around Gaitor (398.7,-431.2) — grid every 25 m, values in m")
for z in range(-560, -300, 25):
    row = []
    for x in range(280, 540, 25):
        row.append(f"{height_at(x, z):6.1f}")
    print(f"  z={z:5d}: " + " ".join(row))

print("\nTERRAIN around Govind Dev Ji (917.9,1061.9)")
for z in range(960, 1180, 25):
    row = []
    for x in range(820, 1030, 25):
        row.append(f"{height_at(x, z):6.1f}")
    print(f"  z={z:5d}: " + " ".join(row))

print("\nTERRAIN around Subhash Chowk (1617.5,750.4)")
for z in range(650, 860, 25):
    row = []
    for x in range(1520, 1730, 25):
        row.append(f"{height_at(x, z):6.1f}")
    print(f"  z={z:5d}: " + " ".join(row))

def load(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)

def centroid(b, x0, z0):
    n = len(b["p"]) // 2
    return (x0 + sum(b["p"][0::2]) / n / 100.0, z0 + sum(b["p"][1::2]) / n / 100.0)

def area_m2(b, x0, z0):
    pts = [(x0 + b["p"][k] / 100.0, z0 + b["p"][k + 1] / 100.0) for k in range(0, len(b["p"]), 2)]
    n = len(pts); a = 0.0
    for i in range(n):
        j = (i + 1) % n
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return abs(a) / 2.0

def scan_sites(sites, radius=60, maxn=14):
    for name, (sx, sz), cid in sites:
        ch = load(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        found = []
        for bi, b in enumerate(ch.get("b", [])):
            cx, cz = centroid(b, x0, z0)
            d = math.hypot(cx - sx, cz - sz)
            if d <= radius:
                found.append((d, bi, cx, cz, b.get("h", 0) / 100, b.get("f"), b.get("r"),
                              area_m2(b, x0, z0), b.get("nm", "")))
        found.sort()
        print(f"\n{name} @ ({sx},{sz}) chunk {cid}: {len(found)} buildings within {radius} m")
        for d, bi, cx, cz, h, f, r, a, nm in found[:maxn]:
            print(f"   d={d:5.1f} idx={bi:4d} ({cx:7.1f},{cz:7.1f}) h={h:5.1f} f={f} r={r} A={a:6.0f}m2 {nm[:30]}")

scan_sites([
    ("Govind Dev Ji Temple", (917.9, 1061.9), "c12_12"),
    ("Govind Dev Ji overflow", (917.9, 1061.9), "c12_11"),
    ("Ishwar Singh Ji Chatri", (721.8, 1171.3), "c11_12"),
    ("Subhash Chowk Circle", (1617.5, 750.4), "c14_11"),
    ("Pratap Wax Museum", (1683.4, -699.8), "c14_8"),
    ("Gemstone Ganesh Museum", (1344.4, 899.6), "c13_12"),
    ("Vashisht Public School", (1716.2, -125.2), "c14_9"),
    ("Pondrik Park", (817.4, 407.3), "c11_11"),
    ("Gaitor center", (398.7, -431.2), "c11_8"),
    ("Gaitor west", (398.7, -431.2), "c10_8"),
], radius=55)
