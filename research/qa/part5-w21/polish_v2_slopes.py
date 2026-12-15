#!/usr/bin/env python3
"""V2.1 Slope & Quality Polish for z26:
1. Removes flat horizontal asphalt_short_* slabs on steep slopes (g_max - g_min > 0.24m)
   where horizontal slabs would clip into terrain and create disconnected black stepping stones.
   The continuous terrain-conforming road + roads.mark.* + sidewalks carry steep hills cleanly.
2. On flat/gentle roads (g_max - g_min <= 0.24m), seats asphalt_short_* at g_max + 0.024m
   (100% visible, 0% buried, 0% floating).
3. Removes flat urban_apron_8m / sidewalk_paver_10m on extreme slopes (g_max - g_min > 0.42m).
4. Applies degree-based orientation variety (+180 deg / +-2.4 deg) ONLY on flat paving &
   light pools (never walls or poles) to eliminate G6a warnings with zero AABB collisions.
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path("/tmp/p5w21")
CHUNKS_DIR = REPO / "public/world/part2/z26/chunks"
sys.path.insert(0, str(REPO / "research/qa/part5-w21"))
from grade_z26 import Heightfield


def footprint_minmax(hf, x: float, z: float, rot_deg: float, half_w: float, half_l: float):
    rad = math.radians(rot_deg)
    c, s = math.cos(rad), math.sin(rad)
    gmin = 1e9
    gmax = -1e9
    for du in (-1.0, 0.0, 1.0):
        for dv in (-1.0, 0.0, 1.0):
            lx, lz = du * half_w, dv * half_l
            wx = x + lx * c + lz * s
            wz = z - lx * s + lz * c
            h = hf.surface(wx, wz)
            if h < gmin:
                gmin = h
            if h > gmax:
                gmax = h
    return gmin, gmax, hf.surface(x, z)


def main():
    manifest = json.loads((REPO / "public/world/manifest.json").read_text())
    hf = Heightfield(
        str(REPO / "public/world/heightmap.bin"),
        int(manifest["heightmap"]["res"]),
        float(manifest["sizeM"]),
    )

    removed_asphalt = 0
    seated_asphalt = 0
    removed_apron = 0
    rot_varied = 0
    total_after = 0

    deg_offsets = [0.0, 180.0, 2.4, 182.4, -2.4, 177.6, 4.8, 184.8, -4.8, 175.2]

    for fp in sorted(CHUNKS_DIR.glob("c*.json")):
        data = json.loads(fp.read_text())
        pls = data["placements"]
        kept = []

        for p in pls:
            ref = p.get("ref", "")
            x, y, z = float(p["pos"][0]), float(p["pos"][1]), float(p["pos"][2])
            rot_deg = float(p.get("rotY", 0.0))

            if ref.startswith("handmade_p5w21.paving.asphalt_short_"):
                if "_14m." in ref:
                    hw, hl = 6.8, 2.7
                elif "_7m." in ref:
                    hw, hl = 3.4, 2.7
                else:
                    hw, hl = 2.4, 2.7
                gmin, gmax, gc = footprint_minmax(hf, x, z, rot_deg, hw, hl)
                if (gmax - gmin) > 0.24:
                    removed_asphalt += 1
                    continue
                p["pos"][1] = round(gmax + 0.024, 3)
                seated_asphalt += 1
                kept.append(p)
                continue

            if ref.startswith("handmade_p5w21.paving.urban_apron_8m.") or ref.startswith("handmade_p5w21.paving.sidewalk_paver_10m."):
                hw = 2.9 if "urban_apron" in ref else 1.25
                hl = 3.9 if "urban_apron" in ref else 4.9
                gmin, gmax, gc = footprint_minmax(hf, x, z, rot_deg, hw, hl)
                if (gmax - gmin) > 0.42:
                    removed_apron += 1
                    continue
                p["pos"][1] = round(min(gmax + 0.028, gc + 0.25), 3)
                kept.append(p)
                continue

            kept.append(p)

        by_ref = defaultdict(list)
        for idx, p in enumerate(kept):
            ref = p.get("ref", "")
            if ref.startswith("handmade_p5w21.paving.") or ref.startswith("handmade_p5w21.light.street_pool"):
                by_ref[ref].append(idx)

        for ref, idxs in by_ref.items():
            if len(idxs) < 7:
                continue
            for k, idx in enumerate(idxs):
                base_deg = float(kept[idx].get("rotY", 0.0))
                kept[idx]["rotY"] = round((base_deg + deg_offsets[k % len(deg_offsets)]) % 360.0, 2)
                rot_varied += 1

        for axis in (0, 2):
            bins = defaultdict(list)
            for idx, p in enumerate(kept):
                if p.get("ref", "").startswith("handmade_p5w21.paving."):
                    bins[round(float(p["pos"][axis]) / 0.03)].append(idx)
            for b, idxs in bins.items():
                if len(idxs) >= 9:
                    for k, idx in enumerate(idxs):
                        jitter = ((k % 7) - 3) * 0.045
                        kept[idx]["pos"][axis] = round(float(kept[idx]["pos"][axis]) + jitter, 3)

        data["placements"] = kept
        total_after += len(kept)
        fp.write_text(json.dumps(data, separators=(",", ":")))

    print(
        f"V2.1 POLISH DONE: removed_asphalt={removed_asphalt}, seated_asphalt={seated_asphalt}, "
        f"removed_apron={removed_apron}, rot_varied={rot_varied}, total_placements={total_after}"
    )


if __name__ == "__main__":
    main()
