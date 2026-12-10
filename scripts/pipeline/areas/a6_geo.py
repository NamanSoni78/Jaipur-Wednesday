#!/usr/bin/env python3
"""a6_geo.py — dump key polylines + geometry around the station, plus
lat/lon <-> world conversion for real-place verification."""
from __future__ import annotations

import gzip
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
AREAS = os.path.join(ROOT, "public", "world", "areas.json")
MANIFEST = os.path.join(ROOT, "public", "world", "manifest.json")
CS = 400.0
WORLD = 8000.0


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def world_to_latlon(x, z, rot_deg, clat, clon):
    th = math.radians(rot_deg)
    xe, yn = x, -z
    e = xe * math.cos(th) - yn * math.sin(th)
    n = xe * math.sin(th) + yn * math.cos(th)
    lat = clat + n / 111320.0
    lon = clon + e / (111320.0 * math.cos(math.radians(clat)))
    return lat, lon


def latlon_to_world(lat, lon, rot_deg, clat, clon):
    th = math.radians(rot_deg)
    de = (lon - clon) * 111320.0 * math.cos(math.radians(clat))
    dn = (lat - clat) * 111320.0
    # pipeline rotates offsets by -theta so square is axis aligned:
    # x_e = de*cos(-th) - dn*sin(-th); y_n = de*sin(-th)+dn*cos(-th)
    xe = de * math.cos(-th) - dn * math.sin(-th)
    yn = de * math.sin(-th) + dn * math.cos(-th)
    return xe, -yn


def main():
    man = json.load(open(MANIFEST))
    rot = man["rotationDeg"]
    clat, clon = man["centerLatLon"]
    print(f"manifest: rotationDeg={rot} center=({clat},{clon})")

    # sanity: station landmark
    for lat, lon, nm in [
        (26.9245, 75.7878, "Jaipur Junction (mapped 26.9245,75.7878)"),
        (26.9196, 75.7880, "Jaipur Junction alt (26.9196,75.7880)"),
        (26.9139, 75.7925, "Civil Lines (26.9139,75.7925)"),
        (26.9261, 75.7835, "Bani Park (26.9261,75.7835)"),
        (26.9239, 75.8267, "Hawa Mahal check"),
        (26.9058, 75.7712, "Durgapura station (26.9058,75.7712)"),
        (26.9114, 75.7990, "Gandhinagar Jp stn"),
        (26.9138, 75.7568, "Ajmer Rd x Sodala"),
        (26.9296, 75.7684, "Ajmer Rd far NW (Mansarovar side)"),
        (26.9038, 75.8047, "Sanganer / SE corner check"),
    ]:
        x, z = latlon_to_world(lat, lon, rot, clat, clon)
        print(f"  {nm:<44} -> x={x:8.1f} z={z:8.1f}")
    print(f"  station landmark (-3345.6, 2908.0) -> "
          f"{world_to_latlon(-3345.6, 2908.0, rot, clat, clon)}")
    print(f"  bird park   (-3030.8, 1507.3) -> "
          f"{world_to_latlon(-3030.8, 1507.3, rot, clat, clon)}")
    print(f"  St Andrews  (-547.7, 1883.0) -> "
          f"{world_to_latlon(-547.7, 1883.0, rot, clat, clon)}")
    print(f"  SSG Pareek  (-1191.3, 1969.2) -> "
          f"{world_to_latlon(-1191.3, 1969.2, rot, clat, clon)}")
    print(f"  Kanvar Kan. (-2487.9, 1902.1) -> "
          f"{world_to_latlon(-2487.9, 1902.1, rot, clat, clon)}")

    area = None
    for a in json.load(open(AREAS))["areas"]:
        if a["id"] == "a6":
            area = a

    # dump metro line points + all roads whose name mentions rail/metro
    print("\n=== METRO / RAIL-ISH POLYLINES (dedup by name+pt count) ===")
    seen = set()
    for cid in sorted(area["chunks"]):
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        for rd in ch.get("rd", []):
            nm = (rd.get("nm") or "")
            if not any(k in nm.lower() for k in ("metro", "rail", "orange")):
                continue
            pts = [(round(x0 + rd["pts"][k] / 100.0, 1),
                    round(z0 + rd["pts"][k + 1] / 100.0, 1))
                   for k in range(0, len(rd["pts"]), 2)]
            key = (nm, len(pts), tuple(pts[:3]))
            if key in seen:
                continue
            seen.add(key)
            print(f"  {cid} cl={rd.get('cl')} w={rd.get('w')} {nm[:40]}:")
            for p in pts:
                print(f"      {p}")
            print()

    # roads within 250 m of the station landmark
    print("\n=== ROADS NEAR STATION (-3345.6,2908.0) r<300 ===")
    sx, sz = -3345.6, 2908.0
    seen = set()
    for cid in sorted(area["chunks"]):
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        for rd in ch.get("rd", []):
            pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            if not any(math.hypot(px - sx, pz - sz) < 300 for px, pz in pts):
                continue
            nm = rd.get("nm") or f"(unnamed cl{rd.get('cl')})"
            key = (nm, round(pts[0][0]), round(pts[0][1]), len(pts))
            if key in seen:
                continue
            seen.add(key)
            segs = " ".join(f"({px:.0f},{pz:.0f})" for px, pz in pts[:8])
            print(f"  {nm:<36} cl={rd.get('cl')} w={rd.get('w')}: {segs}")


if __name__ == "__main__":
    main()
