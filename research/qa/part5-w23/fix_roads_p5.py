#!/usr/bin/env python3
"""Pass 5 Road Seam & Intersection Surgery for z28 (Jaipur Junction South & Bhankrota).

Clean, zero-overlap-spam edition:
1. Replaces crossing/overlapping raised-kerb roads.seg.* segments (angle diff >= 25 deg)
   across all 15 z28 chunks with matching kerb-free flush asphalt slabs
   (handmade_p5w23.road.flush_*), eliminating raised concrete kerb bars cutting across intersections.
2. Upgrades 5m-long road segments (1l_5m_plain, 2l_7m_5m_dashed, 4l_14m_5m_median) IN PLACE
   to their exact Part-1 10m counterparts (1l_10m_plain, 2l_7m_10m_dashed, 4l_14m_10m_median)
   when they sit on the ~10m center-to-center road grid (no collinear neighbor closer than 7.5m,
   and at least one collinear neighbor at 7.5m..12.8m). Closes the 2.5m-5.0m empty asphalt gaps
   with ZERO extra placements and ZERO G3a overlap spam.
3. Enforces valid schema (string variant, exact Heightfield y >= heightAt(x,z)).
"""
import array
import glob
import json
import math
import os
from collections import Counter

CHUNKS_GLOB = "public/world/part2/z28/chunks/c*.json"
HEIGHTMAP_PATH = "public/world/heightmap.bin"
MANIFEST_PATH = "public/world/manifest.json"

VALID_VARIANT_NAMES = {
    "fresh_blacktop",
    "dusty_dry",
    "monsoon_wet",
    "sun_bleached",
    "worn_mid",
}

UPGRADE_5M_TO_10M = {
    "roads.seg.1l_5m_plain": "roads.seg.1l_10m_plain",
    "roads.seg.2l_7m_5m_dashed": "roads.seg.2l_7m_10m_dashed",
    "roads.seg.4l_14m_5m_median": "roads.seg.4l_14m_10m_median",
}


class Heightfield:
    def __init__(self):
        res, sizeM = 1024, 8000.0
        if os.path.isfile(MANIFEST_PATH):
            man = json.load(open(MANIFEST_PATH, encoding="utf-8"))
            res = int(man.get("heightmap", {}).get("res", res))
            sizeM = float(man.get("sizeM", sizeM))
        a = array.array("H")
        with open(HEIGHTMAP_PATH, "rb") as f:
            a.frombytes(f.read(res * res * 2))
        self.data = list(a)
        self.res = res
        self.sizeM = sizeM

    def heightAt(self, x, z):
        res, half = self.res, self.sizeM / 2.0
        fx = ((x + half) / self.sizeM) * (res - 1)
        fz = ((z + half) / self.sizeM) * (res - 1)
        cx = min(res - 2, max(0, math.floor(fx)))
        cz = min(res - 2, max(0, math.floor(fz)))
        tx = min(1.0, max(0.0, fx - cx))
        tz = min(1.0, max(0.0, fz - cz))
        d = self.data
        i = cz * res + cx
        top = d[i] + (d[i + 1] - d[i]) * tx
        bot = d[i + res] + (d[i + res + 1] - d[i + res]) * tx
        return (top + (bot - top) * tz) / 100.0


def ang_diff(a, b):
    d = abs((a - b) % 180.0)
    return min(d, 180.0 - d)


def seg_dims(ref):
    if "4l_14m" in ref or "flush_4l" in ref:
        w = 15.0
    elif "2l_7m" in ref or "flush_2l" in ref:
        w = 7.0
    else:
        w = 3.5
    l = 10.0 if "10m" in ref else 5.0
    return w, l


def flush_ref_for(ref):
    if "4l_14m" in ref:
        return "handmade_p5w23.road.flush_4l_5m"
    if "2l_7m" in ref:
        return "handmade_p5w23.road.flush_2l_10m" if "10m" in ref else "handmade_p5w23.road.flush_2l_5m"
    return "handmade_p5w23.road.flush_1l_10m" if "10m" in ref else "handmade_p5w23.road.flush_1l_5m"


def normalize_variant(v):
    if isinstance(v, str) and v in VALID_VARIANT_NAMES:
        return v
    return "worn_mid"


def main():
    hf = Heightfield()

    chunks = {}
    all_roads = []
    kerbed_segs = []
    for fn in sorted(glob.glob(CHUNKS_GLOB)):
        d = json.load(open(fn))
        ck = d["chunk"]
        chunks[ck] = (fn, d)
        for idx, pl in enumerate(d.get("placements", [])):
            r = pl.get("ref", "")
            if r.startswith("roads.seg.") or r.startswith("handmade_p5w23.road.flush_"):
                rec = (ck, idx, r, pl["pos"][0], pl["pos"][1], pl["pos"][2], float(pl.get("rotY", 0.0)))
                all_roads.append(rec)
                if r.startswith("roads.seg.") and "no_kerb" not in r:
                    kerbed_segs.append(rec)

    # Spatial hashes
    all_grid = {}
    for i, s in enumerate(all_roads):
        all_grid.setdefault((int(s[3] // 16), int(s[5] // 16)), []).append(i)

    kerb_grid = {}
    for i, s in enumerate(kerbed_segs):
        kerb_grid.setdefault((int(s[3] // 16), int(s[5] // 16)), []).append(i)

    # 1) Detect crossing/overlapping raised-kerb segments (angle diff >= 25 deg)
    swap_set = set()
    for i, a in enumerate(kerbed_segs):
        gx, gz = int(a[3] // 16), int(a[5] // 16)
        wa, la = seg_dims(a[2])
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for j in kerb_grid.get((gx + dx, gz + dz), []):
                    if j <= i:
                        continue
                    b = kerbed_segs[j]
                    if ang_diff(a[6], b[6]) < 25.0:
                        continue
                    wb, lb = seg_dims(b[2])
                    dist = math.hypot(a[3] - b[3], a[5] - b[5])
                    thresh = 0.5 * (max(wa, la) + max(wb, lb)) + 0.8
                    if dist <= thresh and abs(a[4] - b[4]) < 1.8:
                        swap_set.add(i)
                        swap_set.add(j)

    # 2) In-place 5m -> 10m upgrade for collinear segments on the ~10m grid
    #    Check against ALL road segments (including no_kerb) to avoid overlaps.
    upgrades_by_chunk = Counter()
    upgrade_keys = set()
    swapped_keys = set()
    for i in swap_set:
        ck, idx, *_ = kerbed_segs[i]
        swapped_keys.add((ck, idx))

    for i, a in enumerate(all_roads):
        ck, idx, ra, ax, ay, az, rya = a
        if ra not in UPGRADE_5M_TO_10M:
            continue
        if (ck, idx) in swapped_keys:
            continue
        rad = math.radians(rya)
        fx, fz = math.sin(rad), math.cos(rad)
        rx, rz = math.cos(rad), -math.sin(rad)
        gx, gz = int(ax // 16), int(az // 16)

        has_close_neighbor = False
        has_10m_neighbor = False
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for j in all_grid.get((gx + dx, gz + dz), []):
                    if j == i:
                        continue
                    b = all_roads[j]
                    if ang_diff(rya, b[6]) > 20.0:
                        continue
                    if abs(ay - b[4]) > 1.5:
                        continue
                    vx, vz = b[3] - ax, b[5] - az
                    along = abs(vx * fx + vz * fz)
                    lat = abs(vx * rx + vz * rz)
                    if lat > 2.2:
                        continue
                    if along < 7.5:
                        has_close_neighbor = True
                        break
                    if 7.5 <= along <= 12.8:
                        has_10m_neighbor = True
                if has_close_neighbor:
                    break
            if has_close_neighbor:
                break

        if not has_close_neighbor and has_10m_neighbor:
            upgrade_keys.add((ck, idx))

    # Apply swaps (preserving 10m length if a swapped 5m segment also qualifies)
    swaps_by_chunk = Counter()
    for i in swap_set:
        ck, idx, r, px, py, pz, ry = kerbed_segs[i]
        fn, d = chunks[ck]
        pl = d["placements"][idx]
        target_r = flush_ref_for(r)
        pl["ref"] = target_r
        pl["why"] = "p5w23 Pass 5: flush kerb-free intersection slab (removed raised kerb bar crossing)"
        pl["variant"] = normalize_variant(pl.get("variant"))
        ty = hf.heightAt(px, pz)
        if py < ty:
            pl["pos"][1] = round(ty, 3)
        swaps_by_chunk[ck] += 1

    # Apply in-place 5m -> 10m upgrades
    for ck, idx in upgrade_keys:
        fn, d = chunks[ck]
        pl = d["placements"][idx]
        old_r = pl["ref"]
        pl["ref"] = UPGRADE_5M_TO_10M[old_r]
        pl["why"] = f"p5w23 Pass 5: in-place 5m->10m road continuity upgrade (from {old_r}, closes ~10m step gaps)"
        px, py, pz = pl["pos"]
        ty = hf.heightAt(px, pz)
        if py < ty:
            pl["pos"][1] = round(ty, 3)
        upgrades_by_chunk[ck] += 1

    # Write modified chunks
    for ck, (fn, d) in chunks.items():
        if swaps_by_chunk[ck] > 0 or upgrades_by_chunk[ck] > 0:
            with open(fn, "w") as f:
                json.dump(d, f, separators=(",", ":"))

    print(f"Swapped {sum(swaps_by_chunk.values())} crossing road segments to kerb-free flush slabs: {dict(sorted(swaps_by_chunk.items()))}")
    print(f"Upgraded {sum(upgrades_by_chunk.values())} 5m road segments in-place to 10m (0 extra placements): {dict(sorted(upgrades_by_chunk.items()))}")


if __name__ == "__main__":
    main()
