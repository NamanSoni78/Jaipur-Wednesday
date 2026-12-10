#!/usr/bin/env python3
"""a9_analysis.py — W9 deep analysis of area a9 (Galtaji & the Eastern Edge).

Writes fleet/reports/w9-analysis-data.json with per-chunk stats:
building counts, densities, height profiles, road classes, tree counts,
zone mixes, distance-to-trunk-road (Agra road N-S), distance to east
border, and terrain elevation stats (sampled from heightmap.bin).

Usage: python3 scripts/pipeline/areas/a9_analysis.py
"""
import gzip
import json
import math
import os
import struct
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
AREAS = os.path.join(ROOT, "public", "world", "areas.json")
HM = os.path.join(ROOT, "public", "world", "heightmap.bin")
OUT = os.path.join(ROOT, "fleet", "reports", "w9-analysis-data.json")

CS = 400.0
WORLD = 8000.0
RES = 1024


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def centroid_m(b, x0, z0):
    n = len(b["p"]) // 2
    return (x0 + sum(b["p"][0::2]) / n / 100.0,
            z0 + sum(b["p"][1::2]) / n / 100.0)


def ring_area_m2(b, x0, z0):
    pts = [(x0 + b["p"][k] / 100.0, z0 + b["p"][k + 1] / 100.0)
           for k in range(0, len(b["p"]), 2)]
    n = len(pts)
    a = 0.0
    for i in range(n):
        j2 = (i + 1) % n
        a += pts[i][0] * pts[j2][1] - pts[j2][0] * pts[i][1]
    return abs(a) / 2.0


def main():
    areas = json.load(open(AREAS))
    area = next(a for a in areas["areas"] if a["id"] == "a9")

    # heightmap (uint16 cm, row0 = north = Z=-4000)
    with open(HM, "rb") as fh:
        raw = fh.read()
    hm = struct.unpack(f"<{RES*RES}H", raw)

    def h_at(x, z):
        # world meters -> pixel grid
        fx = (x + WORLD / 2) / WORLD * (RES - 1)
        fz = (z + WORLD / 2) / WORLD * (RES - 1)
        x0i, z0i = int(fx), int(fz)
        x1i, z1i = min(x0i + 1, RES - 1), min(z0i + 1, RES - 1)
        tx, tz = fx - x0i, fz - z0i
        a = hm[z0i * RES + x0i]
        b = hm[z0i * RES + x1i]
        c = hm[z1i * RES + x0i]
        d = hm[z1i * RES + x1i]
        return ((a * (1 - tx) + b * tx) * (1 - tz) +
                (c * (1 - tx) + d * tx) * tz) / 100.0

    per_chunk = {}
    trunk_segments = []  # class 1 road segments in world meters
    for cid in sorted(area["chunks"]):
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        n_b = len(ch.get("b", []))
        heights, areas_m2, floors_c = [], [], Counter()
        roles_c = Counter()
        hs = []
        for b in ch.get("b", []):
            cx, cz = centroid_m(b, x0, z0)
            hM = (b.get("h", 200)) / 100.0
            f = b.get("f") or max(1, round(hM / 3.2))
            heights.append(hM)
            areas_m2.append(ring_area_m2(b, x0, z0))
            floors_c[f] += 1
            roles_c[b.get("r", 0)] += 1
            hs.append((cx, cz, hM))
        # terrain samples on a 5x5 grid
        terr = [h_at(x0 + u * 100, z0 + v * 100) for u in range(5) for v in range(5)]
        # roads
        road_km = defaultdict(float)
        for rd in ch.get("rd", []):
            pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            for k in range(len(pts) - 1):
                road_km[rd.get("cl", 0)] += math.hypot(
                    pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])
            if rd.get("cl") == 1:
                for k in range(len(pts) - 1):
                    trunk_segments.append((pts[k], pts[k + 1]))
        zones_c = Counter(z.get("t", -1) for z in ch.get("zn", []))
        per_chunk[cid] = {
            "i": i, "j": j,
            "x0": x0, "z0": z0, "cx": x0 + 200, "cz": z0 + 200,
            "buildings": n_b,
            "densityPerHa": round(n_b / 16.0, 1),  # 400m x 400m = 16 ha
            "hMean": round(sum(heights) / len(heights), 2) if heights else 0,
            "hMin": round(min(heights), 2) if heights else 0,
            "hMax": round(max(heights), 2) if heights else 0,
            "areaMeanM2": round(sum(areas_m2) / len(areas_m2), 1) if areas_m2 else 0,
            "areaMinM2": round(min(areas_m2), 1) if areas_m2 else 0,
            "floors": dict(floors_c),
            "roles": dict(roles_c),
            "terrainMin": round(min(terr), 1), "terrainMax": round(max(terr), 1),
            "terrainMean": round(sum(terr) / len(terr), 1),
            "roadKm": {k: round(v / 1000, 2) for k, v in sorted(road_km.items())},
            "zones": dict(zones_c),
            "trees": len(ch.get("tr", [])),
            "treesByKind": dict(Counter(t[3] for t in ch.get("tr", []))),
            "streetlights": len(ch.get("sl", [])),
            "waterPolys": len(ch.get("wa", [])),
        }

    # classify chunks: rural (<20 buildings), village (20-100), sprawl (100-300), dense (>300)
    for cid, d in per_chunk.items():
        n = d["buildings"]
        d["class"] = ("rural" if n < 20 else
                      "village" if n <= 100 else
                      "sprawl" if n <= 300 else "dense")
        # distance from chunk center to east border (x=+4000)
        d["distEastBorder"] = round(4000 - d["cx"], 0)

    # nearest trunk-road distance per chunk center
    def seg_dist(px, pz, a, b):
        dx, dz = b[0] - a[0], b[1] - a[1]
        l2 = dx * dx + dz * dz
        t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - a[0]) * dx + (pz - a[1]) * dz) / l2))
        return math.hypot(px - (a[0] + t * dx), pz - (a[1] + t * dz))

    for cid, d in per_chunk.items():
        best = 1e9
        for a, b in trunk_segments:
            best = min(best, seg_dist(d["cx"], d["cz"], a, b))
        d["distTrunkM"] = round(best, 0) if best < 1e8 else None

    # named buildings across the area
    named = []
    for cid in sorted(area["chunks"]):
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        for b in ch.get("b", []):
            if b.get("nm"):
                cx, cz = centroid_m(b, x0, z0)
                named.append({"chunk": cid, "nm": b["nm"], "x": round(cx, 1),
                              "z": round(cz, 1), "hM": b.get("h", 0) / 100.0,
                              "r": b.get("r", 0), "f": b.get("f"),
                              "hx": b.get("hx", 0), "up": b.get("up", 0)})

    # landmark surroundings: buildings within 120 m of each landmark
    lms = []
    for lm in area["landmarks"]:
        lx, lz = lm["x"], lm["z"]
        near = []
        for cid in sorted(area["chunks"]):
            ch = load_chunk(cid)
            i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
            x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
            for b in ch.get("b", []):
                cx, cz = centroid_m(b, x0, z0)
                if (cx - lx) ** 2 + (cz - lz) ** 2 <= 120 ** 2:
                    near.append({
                        "x": round(cx - lx, 1), "z": round(cz - lz, 1),
                        "hM": (b.get("h", 200)) / 100.0, "f": b.get("f"),
                        "areaM2": round(ring_area_m2(b, x0, z0), 1),
                        "nm": b.get("nm"), "hx": b.get("hx", 0), "up": b.get("up", 0),
                    })
        lms.append({"name": lm["n"], "x": lx, "z": lz,
                    "terrainM": round(h_at(lx, lz), 1),
                    "nearby": len(near),
                    "near": sorted(near, key=lambda r: r["x"] ** 2 + r["z"] ** 2)[:25]})

    out = {"area": "a9", "perChunk": per_chunk, "named": named, "landmarks": lms}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=1)

    # console summary
    print(f"chunks analyzed: {len(per_chunk)}")
    cls = Counter(d["class"] for d in per_chunk.values())
    print(f"class counts: {dict(cls)}")
    print(f"named buildings: {len(named)}")
    for n in named:
        print("   ", n)
    print("\nper-chunk table (i j n class terrMean hMean distTrunk distEast trees)")
    for cid, d in sorted(per_chunk.items(), key=lambda kv: (kv[1]["j"], kv[1]["i"])):
        print(f"  {cid:8s} i={d['i']:2d} j={d['j']:2d} n={d['buildings']:4d} {d['class']:7s} "
              f"terr={d['terrainMean']:6.1f}({d['terrainMin']:.0f}-{d['terrainMax']:.0f}) "
              f"h={d['hMean']:5.1f} trunk={str(d['distTrunkM']):>6} east={d['distEastBorder']:4.0f} "
              f"trees={d['trees']:3d} zones={d['zones']}")
    print("\nlandmark terrain:")
    for lm in lms:
        print(f"  {lm['name']:<40} terr={lm['terrainM']}m nearby={lm['nearby']}")


if __name__ == "__main__":
    main()
