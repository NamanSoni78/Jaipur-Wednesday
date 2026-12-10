#!/usr/bin/env python3
"""a7_analysis.py — deep exploration of area a7 for W7's analysis report.

Dumps (stdout, JSON to research/qa/areas/a7-deep.json):
  - per-chunk building/tree/streetlight/zone counts
  - all named buildings with world coords
  - zone polygons with areas (park/forest focus around Central Park, Sagar Lake)
  - water polygons with areas + levels
  - roads by class with lengths
  - building height/floors/area distributions
  - tree kind distribution
"""
import gzip
import json
import math
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
AREAS = os.path.join(ROOT, "public", "world", "areas.json")

CS = 400.0
WORLD = 8000.0
ZT = ["park", "forest", "scrub", "farmland", "barren", "water", "urban"]
RC = ["motorway", "trunk", "primary", "secondary", "tertiary",
      "residential", "unclassified", "service", "track", "pedestrian"]


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def poly_area_m2(p, x0, z0):
    pts = [(x0 + p[k] / 100.0, z0 + p[k + 1] / 100.0) for k in range(0, len(p), 2)]
    n = len(pts)
    a = 0.0
    for i in range(n):
        j = (i + 1) % n
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return abs(a) / 2.0


def centroid_m(b, x0, z0):
    n = len(b["p"]) // 2
    return (x0 + sum(b["p"][0::2]) / n / 100.0,
            z0 + sum(b["p"][1::2]) / n / 100.0)


def main():
    areas = json.load(open(AREAS))
    area = [a for a in areas["areas"] if a["id"] == "a7"][0]
    out = {"chunks": {}, "named": [], "zones": [], "water": [], "roads": [],
           "treeKinds": Counter(), "heightHist": Counter(), "areaHist": Counter()}

    for cid in area["chunks"]:
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        bs = ch.get("b", [])
        entry = {
            "buildings": len(bs),
            "trees": len(ch.get("tr", [])),
            "streetlights": len(ch.get("sl", [])),
            "tanks": len(ch.get("tk", [])),
            "zones": len(ch.get("zn", [])),
            "water": len(ch.get("wa", [])),
            "roads": len(ch.get("rd", [])),
        }
        out["chunks"][cid] = entry

        for b in bs:
            cx, cz = centroid_m(b, x0, z0)
            hM = (b.get("h", 200)) / 100.0
            f = b.get("f") or max(1, round(hM / 3.2))
            aM2 = poly_area_m2(b["p"], x0, z0)
            out["heightHist"][f"{int(hM)}"] += 1
            bucket = ("<100" if aM2 < 100 else "<200" if aM2 < 200 else
                      "<400" if aM2 < 400 else "<800" if aM2 < 800 else "800+")
            out["areaHist"][bucket] += 1
            if b.get("nm"):
                out["named"].append({"chunk": cid, "nm": b["nm"], "x": round(cx, 1),
                                     "z": round(cz, 1), "h": hM, "f": f,
                                     "r": b.get("r", 0), "aM2": round(aM2)})
        for t in ch.get("tr", []):
            out["treeKinds"][t[3] if len(t) > 3 else 0] += 1
        for z in ch.get("zn", []):
            a = poly_area_m2(z["p"], x0, z0)
            pts = [(x0 + z["p"][k] / 100.0, z0 + z["p"][k + 1] / 100.0)
                   for k in range(0, len(z["p"]), 2)]
            cxs = sum(p[0] for p in pts) / len(pts)
            czs = sum(p[1] for p in pts) / len(pts)
            out["zones"].append({"chunk": cid, "t": z.get("t", -1),
                                  "tName": ZT[z["t"]] if 0 <= z.get("t", -1) < 7 else "?",
                                  "aM2": round(a), "cx": round(cxs, 1), "cz": round(czs, 1)})
        for w in ch.get("wa", []):
            a = poly_area_m2(w["p"], x0, z0)
            pts = [(x0 + w["p"][k] / 100.0, z0 + w["p"][k + 1] / 100.0)
                   for k in range(0, len(w["p"]), 2)]
            cxs = sum(p[0] for p in pts) / len(pts)
            czs = sum(p[1] for p in pts) / len(pts)
            out["water"].append({"chunk": cid, "aM2": round(a), "lvl": w.get("lvl"),
                                 "cx": round(cxs, 1), "cz": round(czs, 1)})
        for rd in ch.get("rd", []):
            pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            L = sum(math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])
                    for k in range(len(pts) - 1))
            if rd.get("nm") or rd.get("cl", 0) <= 3:
                out["roads"].append({"chunk": cid, "cl": rd.get("cl", 0),
                                     "clName": RC[rd.get("cl", 0)] if rd.get("cl", 0) < 10 else "?",
                                     "nm": rd.get("nm"), "m": round(L)})

    out["treeKinds"] = dict(out["treeKinds"])
    out["heightHist"] = dict(out["heightHist"])
    out["areaHist"] = dict(out["areaHist"])
    dst = os.path.join(ROOT, "research", "qa", "areas", "a7-deep.json")
    with open(dst, "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"wrote {dst}")

    # human summary
    print("\n== PER CHUNK (buildings / trees / streetlights / zones) ==")
    for cid in area["chunks"]:
        c = out["chunks"][cid]
        print(f"  {cid}: b={c['buildings']:>4} tr={c['trees']:>4} sl={c['streetlights']:>3} "
              f"zn={c['zones']:>2} wa={c['water']} tk={c['tanks']:>3} rd={c['roads']:>2}")
    print(f"\n== TREE KINDS (0 broadleaf, 1 palm, 2 scrub, 3 pine) == {out['treeKinds']}")
    print(f"== BUILDING AREA BUCKETS m2 == {dict(sorted(out['areaHist'].items()))}")
    print(f"== HEIGHTS m == {dict(sorted(out['heightHist'].items(), key=lambda kv: int(kv[0])))}")
    print(f"\n== NAMED BUILDINGS ({len(out['named'])}) ==")
    for n in sorted(out["named"], key=lambda n: -n["aM2"]):
        print(f"  {n['nm'][:44]:<46} x={n['x']:>7} z={n['z']:>7} h={n['h']:>5} f={n['f']} r={n['r']} a={n['aM2']}m2 {n['chunk']}")
    print(f"\n== PARK + FOREST ZONES (area sorted) ==")
    for z in sorted([z for z in out["zones"] if z["t"] in (0, 1)], key=lambda z: -z["aM2"]):
        print(f"  {z['tName']:<7} a={z['aM2']:>8}m2  c=({z['cx']:>7},{z['cz']:>7})  {z['chunk']}")
    print(f"\n== WATER POLYS ==")
    for w in out["water"]:
        print(f"  a={w['aM2']:>9}m2 lvl={w['lvl']} c=({w['cx']},{w['cz']}) {w['chunk']}")
    print(f"\n== MAJOR/NAMED ROADS (cl<=3 or named) ==")
    seen = set()
    for r in out["roads"]:
        key = (r["nm"], r["cl"])
        if key in seen:
            continue
        seen.add(key)
        print(f"  cl={r['cl']} {r['clName']:<12} {str(r['nm'])[:38]:<40} {r['m']}m")


if __name__ == "__main__":
    main()
