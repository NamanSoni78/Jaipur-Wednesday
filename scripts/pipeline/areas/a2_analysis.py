#!/usr/bin/env python3
"""a2_analysis.py — W2 area deep-dive (fleet/reports/w2-analysis.md source).

Maps for area a2 (Jaigarh, Kanak Vrindavan & Man Sagar North):
  1. hero (hx) records: Jaigarh ring walls vs ridge-connector walls, towers
  2. Man Sagar water polygons + north shore (the ghat work site)
  3. zones (parks near Kanak Vrindavan), trees by kind/chunk
  4. building clusters -> NE village map (i18-19, j0-4)
  5. DEM: Jaigarh >505 m blob peak (Jaivana site), garden terraces,
     north-shore slope profile
  6. roads, named buildings, landmark heights

Writes research/qa/areas/a2-analysis.json and prints a summary.
"""
from __future__ import annotations

import json
import math
import os
from collections import Counter, defaultdict

import a2_common as C

OUT = os.path.join(C.ROOT, "research", "qa", "areas", "a2-analysis.json")

A2 = C.area_chunks("a2")
CHUNK_IDS = sorted(A2["chunks"])
ABS_MIN = 386.03  # manifest heightmap.hMinAbsM — abs = rel/100 + ABS_MIN


def abs_m(rel_m):
    return rel_m + ABS_MIN


def main():
    R = {"area": "a2", "chunks": len(CHUNK_IDS)}

    # ---------- 1. hero records ----------
    heroes = {"ring_walls": [], "connector_walls": [], "towers": [],
              "other": []}
    for cid in CHUNK_IDS:
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        ch = C.load_chunk(cid)
        for b in ch.get("b", []):
            if not b.get("hx"):
                continue
            pts = C.rec_world(b, x0, z0)
            cx, cz = C.rec_centroid_m(b, x0, z0)
            ent = {
                "chunk": cid, "cx": round(cx, 1), "cz": round(cz, 1),
                "h": b.get("h", 0), "f": b.get("f", 0),
                "wall": bool(b.get("wall")), "areaM2": round(C.ring_area_m2(pts), 1),
                "terrainY": round(C.height_at(cx, cz), 1),
                "absY": round(abs_m(C.height_at(cx, cz)), 1),
            }
            # classify: ring walls h=650/w2.8; connector h=550/w2.2 (06_heroes.py)
            if b.get("wall"):
                if b.get("h") == 550:
                    heroes["connector_walls"].append(ent)
                else:
                    heroes["ring_walls"].append(ent)
            elif len(b.get("p", [])) == 16:
                heroes["towers"].append(ent)
            else:
                heroes["other"].append(ent)
    R["heroes"] = {
        "ringWalls": len(heroes["ring_walls"]),
        "connectorWalls": len(heroes["connector_walls"]),
        "towers": len(heroes["towers"]),
        "other": heroes["other"],
        "towerList": heroes["towers"],
        "ringChunks": sorted({w["chunk"] for w in heroes["ring_walls"]}),
        "connectorChunks": sorted({w["chunk"] for w in heroes["connector_walls"]}),
        "ringLenKm": round(sum(w["areaM2"] for w in heroes["ring_walls"]) / 2.8 / 1000, 2),
    }
    # wall length estimate: area/width
    ring_len = sum(w["areaM2"] for w in heroes["ring_walls"]) / 2.8
    conn_len = sum(w["areaM2"] for w in heroes["connector_walls"]) / 2.2
    R["heroes"]["ringLenKm"] = round(ring_len / 1000, 2)
    R["heroes"]["connectorLenKm"] = round(conn_len / 1000, 2)
    # ring wall heights (absolute) range
    ringY = [w["absY"] for w in heroes["ring_walls"]]
    R["heroes"]["ringTerrainAbsRange"] = [round(min(ringY), 1), round(max(ringY), 1)] if ringY else []

    # ---------- 2. water ----------
    water = []
    for cid in CHUNK_IDS:
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        ch = C.load_chunk(cid)
        for k, wa in enumerate(ch.get("wa", [])):
            poly = C.poly_world(wa, x0, z0)
            area = C.ring_area_m2(poly)
            xs = [p[0] for p in poly]
            zs = [p[1] for p in poly]
            water.append({
                "chunk": cid, "idx": k, "lvlM": wa.get("lvl", 0) / 100.0,
                "absLvl": abs_m(wa.get("lvl", 0) / 100.0),
                "areaM2": round(area), "npts": len(poly),
                "bbox": [round(min(xs)), round(max(xs)), round(min(zs)), round(max(zs))],
            })
    R["water"] = sorted(water, key=lambda w: -w["areaM2"])

    # Man Sagar = the big lake poly containing Jal Mahal (1974.9,-2305.1)
    lake = None
    for cid in CHUNK_IDS:
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        ch = C.load_chunk(cid)
        for wa in ch.get("wa", []):
            poly = C.poly_world(wa, x0, z0)
            if C.point_in_poly(1974.9, -2305.1, poly):
                lake = {"chunk": cid, "lvl": wa.get("lvl", 0) / 100.0,
                        "absLvl": abs_m(wa.get("lvl", 0) / 100.0), "poly": poly}
                break
        if lake:
            break
    if lake:
        poly = lake["poly"]
        # north shore = points of the lake poly with min z (north = -z)
        zs = sorted(p[1] for p in poly)
        north = [p for p in poly if p[1] <= zs[0] + 80.0]
        north.sort(key=lambda p: p[0])
        R["lake"] = {
            "chunk": lake["chunk"], "lvlM": lake["lvl"], "absLvlM": lake["absLvl"],
            "npts": len(poly), "areaM2": round(C.ring_area_m2(poly)),
            "bbox": [round(min(p[0] for p in poly)), round(max(p[0] for p in poly)),
                     round(min(p[1] for p in poly)), round(max(p[1] for p in poly))],
            "northShorePts": [[round(p[0], 1), round(p[1], 1)] for p in north],
        }
        # north shore span + shore-terrain profile (inland from shore midpoint)
        mid = north[len(north) // 2] if north else (0, 0)
        prof = []
        for d in (0, 6, 14, 26, 40, 60, 90, 130):
            y = C.height_at(mid[0], mid[1] + d)  # +z = inland (south = land)
            prof.append([d, round(y, 2), round(abs_m(y), 1)])
        R["lake"]["northShoreProfile"] = {"at": [round(mid[0], 1), round(mid[1], 1)],
                                          "d:y": prof}

    # ---------- 3. zones ----------
    zones = Counter()
    parks = []
    for cid in CHUNK_IDS:
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        ch = C.load_chunk(cid)
        for zn in ch.get("zn", []):
            t = zn.get("t", -1)
            zones[t] += 1
            poly = C.poly_world(zn, x0, z0)
            if t == 0:  # park
                xs = [p[0] for p in poly]
                zs = [p[1] for p in poly]
                parks.append({"chunk": cid, "areaM2": round(C.ring_area_m2(poly)),
                              "bbox": [round(min(xs)), round(max(xs)),
                                       round(min(zs)), round(max(zs))]})
    R["zones"] = {"byType": dict(sorted(zones.items())), "parks": parks}

    # ---------- 4. building clusters ----------
    per_chunk = {}
    named = []
    for cid in CHUNK_IDS:
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        ch = C.load_chunk(cid)
        bs = ch.get("b", [])
        non_hx = [b for b in bs if not b.get("hx") and not b.get("up")]
        ups = [b for b in bs if b.get("up")]
        ups_n = []
        for b in ups:
            cx, cz = C.rec_centroid_m(b, x0, z0)
            ups_n.append({"chunk": cid, "nm": b.get("nm", "?"), "x": round(cx), "z": round(cz),
                          "h": b.get("h"), "ch": b.get("ch"), "t": b.get("t")})
        per_chunk[cid] = {
            "b": len(bs), "gen": len(non_hx), "up": ups_n,
            "trees": len(ch.get("tr", [])),
            "treeKinds": dict(Counter(t[3] if len(t) > 3 else 0 for t in ch.get("tr", []))),
            "sl": len(ch.get("sl", [])), "tk": len(ch.get("tk", [])),
            "roads": len(ch.get("rd", [])),
            "roadCls": dict(Counter(rd.get("cl", 0) for rd in ch.get("rd", []))),
            "wa": len(ch.get("wa", [])),
            "zn": len(ch.get("zn", [])),
        }
        for b in non_hx:
            if b.get("nm"):
                cx, cz = C.rec_centroid_m(b, x0, z0)
                named.append({"nm": b["nm"], "chunk": cid, "x": round(cx), "z": round(cz),
                              "r": b.get("r", 0), "h": b.get("h")})
    R["perChunk"] = per_chunk
    R["named"] = named[:40]

    # NE village cluster density (i18-19 j0-4) vs rest
    ne = {k: v for k, v in per_chunk.items()
          if C.chunk_of(k)[0] >= 18 and C.chunk_of(k)[1] <= 4}
    R["neVillages"] = {
        "chunks": sorted(ne.keys()),
        "buildings": sum(v["gen"] for v in ne.values()),
        "trees": sum(v["trees"] for v in ne.values()),
        "heights": {},
    }
    hs = Counter()
    pal = Counter()
    for cid in ne:
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        ch = C.load_chunk(cid)
        for b in ch.get("b", []):
            if b.get("hx") or b.get("up"):
                continue
            hs[f"{int((b.get('h', 200)) / 100)}m"] += 1
            c = b.get("c") or [0, 0, 0]
            pal[f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}" if c else "none"] += 1
    R["neVillages"]["heights"] = dict(sorted(hs.items(), key=lambda kv: int(kv[0][:-1])))
    R["neVillages"]["wallColors"] = dict(pal.most_common(12))

    # ---------- 5. DEM key sites ----------
    dem = {}
    # Jaivana site: peak of the >505 m blob near (1087, -3995)
    # blob approx: rel > (505-386.03)*100 = 11897 cm; search window r<700 of
    # (1150,-3680) (06_heroes.py ring center), report argmax near (1087,-3995)
    best = None
    for gx in range(0, 1024, 4):
        for gz in range(0, 300, 4):  # north half rows only (z in [-4000,-1665])
            wx = gx * (8000 / 1023) - 4000
            wz = gz * (8000 / 1023) - 4000
            if (wx - 1150) ** 2 + (wz + 3680) ** 2 > 700 * 700:
                continue
            y = C.height_at(wx, wz)
            if abs_m(y) <= 505.0:
                continue
            if best is None or y > best[0]:
                best = (y, wx, wz)
    if best:
        dem["jaivanaPeak"] = {"x": round(best[1], 1), "z": round(best[2], 1),
                               "relY": round(best[0], 1), "absY": round(abs_m(best[0]), 1),
                               "chunk": f"c{int((best[1]+4000)//400)}_{int((best[2]+4000)//400)}"}
    # garden terraces: DEM profile through Kanak Vrindavan (1678.6,-3366.5)
    prof = []
    for d in range(-140, 220, 20):
        y = C.height_at(1678.6 + d * 0.55, -3366.5 + d * 0.83)  # NE-SW diagonal
        prof.append([d, round(y, 2), round(abs_m(y), 1)])
    dem["kanakProfile"] = prof
    dem["kanakY"] = round(C.height_at(1678.6, -3366.5), 2)
    dem["kanakAbsY"] = round(abs_m(C.height_at(1678.6, -3366.5)), 1)
    # Jaigarh fort ring terrain range + interior parade area
    dem["jaigarhLandmarkY"] = round(C.height_at(1087.1, -3995.0), 2)
    dem["jaigarhLandmarkAbsY"] = round(abs_m(C.height_at(1087.1, -3995.0)), 1)
    # Jal Mahal / lake level checks
    dem["jalMahalY"] = round(C.height_at(1974.9, -2305.1), 2)
    R["dem"] = dem

    # ---------- 6. landmarks in a2 ----------
    R["landmarks"] = A2["landmarks"]

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(R, fh, indent=1)
    print(json.dumps({k: v for k, v in R.items() if k != "perChunk"}, indent=1)[:6000])
    print(f"\nper-chunk table (gen buildings / trees / sl / tk):")
    for cid in CHUNK_IDS:
        v = per_chunk[cid]
        print(f"  {cid:>7}: b={v['b']:>3} gen={v['gen']:>3} tr={v['trees']:>4} "
              f"sl={v['sl']:>3} tk={v['tk']:>3} rd={v['roads']:>2} wa={v['wa']} zn={v['zn']}")
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
