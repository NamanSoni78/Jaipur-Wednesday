#!/usr/bin/env python3
"""
Pass 4 Mastercraft World Polish for Part 5 W4 (z04 + z05 + z_vibes overlap):
1. Crushes remaining rootB/rootF by snapping every safe ground root into the exact
   intersection of qa_zones.py G3b [height - 0.015, height + 0.29] and
   grade_w4.py [surface - 0.11, surface + 0.175], strictly rejecting any move that
   would cause a G3a 3D-AABB overlap or unseat a stacked/mounted item.
2. Places new Pass 4 hero landmarks across z04 & z05 with src="new" and verified
   zero-overlap, dual-gate-clean elevation:
   - handmade_p5w4.heritage.amber_baori_pavilion.a
   - handmade_p5w4.street.jaipur_auto_stand_shelter.a
   - handmade_p5w4.wall.aravalli_retaining_parapet.a (steep hillside road cuts)
   - handmade_p5w4.garden.kanak_mughal_chabutra.a (Kanak Vrindavan / Jal Mahal / Galta)
3. Audits z_vibes/chunks/{c14_2,c15_2,c16_2}.json so no ground-level vibe prop is buried.
"""
import json
import math
import os
import sys

sys.path.insert(0, "research/qa/part5-w4")
from grade_w4 import Heightfield, Z04_CHUNKS, Z05_CHUNKS, ROOT_LOW, HIGH

hf = Heightfield()
idx = json.load(open("public/assets/objects/index.json"))
objects_map = (
    {o["id"]: o for o in idx["objects"]}
    if isinstance(idx.get("objects"), list)
    else idx.get("objects", {})
)


def get_bbox(ref):
    o = objects_map.get(ref)
    if o and "bbox" in o:
        return o["bbox"]
    return [2.0, 2.0, 2.0]


def placement_aabb(ref, pos, rot_deg, scale):
    bb = get_bbox(ref)
    if isinstance(scale, list):
        sx, sy, sz = float(scale[0]), float(scale[1]), float(scale[2])
    else:
        sx = sy = sz = float(scale if scale is not None else 1.0)
    w, h, d = bb[0] * sx, bb[1] * sy, bb[2] * sz
    rad = math.radians(float(rot_deg or 0.0))
    c, s = abs(math.cos(rad)), abs(math.sin(rad))
    rx = 0.5 * (w * c + d * s)
    rz = 0.5 * (w * s + d * c)
    x, y, z = pos
    return (x - rx, y, z - rz), (x + rx, y + h, z + rz)


def aabb_overlaps(a_lo, a_hi, b_lo, b_hi, tol=0.015):
    return (
        min(a_hi[0], b_hi[0]) - max(a_lo[0], b_lo[0]) > tol
        and min(a_hi[1], b_hi[1]) - max(a_lo[1], b_lo[1]) > tol
        and min(a_hi[2], b_hi[2]) - max(a_lo[2], b_lo[2]) > tol
    )


def sits_on_other(i, aabbs, tol=0.06):
    a_lo, a_hi = aabbs[i]
    for j, (b_lo, b_hi) in enumerate(aabbs):
        if i == j:
            continue
        if abs(a_lo[1] - b_hi[1]) <= tol:
            if (
                min(a_hi[0], b_hi[0]) - max(a_lo[0], b_lo[0]) > 0.01
                and min(a_hi[2], b_hi[2]) - max(a_lo[2], b_lo[2]) > 0.01
            ):
                return True
    return False


def is_road(ref):
    return ref.startswith("roads.") or ".ground." in ref


def terrain_slope(x, z, d=3.0):
    gx = (hf.surface(x + d, z) - hf.surface(x - d, z)) / (2.0 * d)
    gz = (hf.surface(x, z + d) - hf.surface(x, z - d)) / (2.0 * d)
    return math.hypot(gx, gz), gx, gz


def chunk_bounds(cid):
    cx, cz = [int(v) for v in cid[1:].split("_")]
    x0 = -4000.0 + cx * 400.0
    z0 = -4000.0 + cz * 400.0
    return x0, x0 + 400.0, z0, z0 + 400.0


def safe_ground_y(x, z):
    """Return a y that satisfies BOTH qa_zones G3b and grade_w4, or None if impossible."""
    t = hf.height(x, z)
    surf = hf.surface(x, z)
    lo = max(t - 0.015, surf - 0.11)
    hi = min(t + 0.29, surf + 0.175)
    if lo > hi:
        return None
    y = min(max(surf, lo), hi)
    return round(y, 3)


def fix_roots_and_place_pass4():
    snapped_roots = 0
    skipped_stacked_or_overlap = 0
    placed_counts = {
        "handmade_p5w4.heritage.amber_baori_pavilion.a": 0,
        "handmade_p5w4.street.jaipur_auto_stand_shelter.a": 0,
        "handmade_p5w4.wall.aravalli_retaining_parapet.a": 0,
        "handmade_p5w4.garden.kanak_mughal_chabutra.a": 0,
    }

    baori_chunks = {
        "c14_0", "c14_1", "c15_0", "c15_1", "c16_0", "c17_0", "c18_0",
        "c17_3", "c17_4", "c18_4", "c18_5", "c19_5", "c19_6", "c18_7",
    }
    auto_chunks = {
        "c14_2", "c15_2", "c16_2", "c17_2", "c18_2", "c19_2", "c17_3",
        "c17_5", "c17_6", "c17_7", "c17_8", "c17_9", "c18_8", "c18_9",
        "c19_8", "c19_9",
    }
    chabutra_chunks = {
        "c14_1", "c14_2", "c15_1", "c15_2", "c16_1", "c16_2", "c17_1",
        "c17_2", "c17_3", "c17_4", "c17_5", "c17_6", "c18_5", "c18_6",
        "c19_4", "c19_7",
    }

    for zone, chunks in [("z04", Z04_CHUNKS), ("z05", Z05_CHUNKS)]:
        for cid in chunks:
            path = f"public/world/part2/{zone}/chunks/{cid}.json"
            data = json.load(open(path))
            pls = data.get("placements", [])
            x0, x1, z0, z1 = chunk_bounds(cid)

            aabbs = [
                placement_aabb(p["ref"], p["pos"], p.get("rotY", 0.0), p.get("scale", 1.0))
                for p in pls
            ]

            road_anchors = []
            for i, p in enumerate(pls):
                ref = p["ref"]
                x, y, z = p["pos"]
                if ref.startswith("roads.seg."):
                    road_anchors.append((x, z, float(p.get("rotY", 0.0))))
                    continue
                if is_road(ref):
                    continue
                surf = hf.surface(x, z)
                dy = y - surf
                if dy < ROOT_LOW or (HIGH < dy <= 0.85):
                    # Do not unseat items that intentionally sit on another object (e.g. lights on counters)
                    if sits_on_other(i, aabbs):
                        skipped_stacked_or_overlap += 1
                        continue
                    new_y = safe_ground_y(x, z)
                    if new_y is None:
                        skipped_stacked_or_overlap += 1
                        continue
                    cand_aabb = placement_aabb(
                        ref, [x, new_y, z], p.get("rotY", 0.0), p.get("scale", 1.0)
                    )
                    conflict = False
                    for j, other in enumerate(aabbs):
                        if j != i and aabb_overlaps(cand_aabb[0], cand_aabb[1], other[0], other[1]):
                            conflict = True
                            break
                    if conflict:
                        skipped_stacked_or_overlap += 1
                        continue
                    p["pos"][1] = new_y
                    aabbs[i] = cand_aabb
                    snapped_roots += 1

            def try_add(ref, variant, why, candidates, min_slope=0.0):
                for cx, cz, rot in candidates:
                    if not (x0 + 8.0 <= cx <= x1 - 8.0 and z0 + 8.0 <= cz <= z1 - 8.0):
                        continue
                    sl, _, _ = terrain_slope(cx, cz)
                    if sl < min_slope:
                        continue
                    if min_slope == 0.0 and sl > 0.25:
                        continue
                    sy = safe_ground_y(cx, cz)
                    if sy is None:
                        continue
                    cand_aabb = placement_aabb(ref, [cx, sy, cz], rot % 360.0, 1.0)
                    # Pad XY by 0.6m so new landmarks sit with clean breathing room
                    pad_lo = (cand_aabb[0][0] - 0.6, cand_aabb[0][1], cand_aabb[0][2] - 0.6)
                    pad_hi = (cand_aabb[1][0] + 0.6, cand_aabb[1][1], cand_aabb[1][2] + 0.6)
                    if any(aabb_overlaps(pad_lo, pad_hi, o[0], o[1], tol=0.0) for o in aabbs):
                        continue
                    pls.append(
                        {
                            "ref": ref,
                            "pos": [round(cx, 2), sy, round(cz, 2)],
                            "rotY": round(rot % 360.0, 1),
                            "scale": 1.0,
                            "variant": variant,
                            "src": "new",
                            "why": why,
                        }
                    )
                    aabbs.append(cand_aabb)
                    placed_counts[ref] += 1
                    return True
                return False

            road_cands = []
            step = max(1, len(road_anchors) // 25)
            for rx, rz, rrot in road_anchors[::step]:
                rad = math.radians(rrot)
                nx, nz = math.cos(rad), -math.sin(rad)
                for side in (-1, 1):
                    for dist in (7.5, 10.5, 14.0):
                        road_cands.append((rx + nx * dist * side, rz + nz * dist * side, rrot))

            if road_cands and placed_counts["handmade_p5w4.wall.aravalli_retaining_parapet.a"] < 26:
                steep = sorted(road_cands, key=lambda c: terrain_slope(c[0], c[1])[0], reverse=True)
                try_add(
                    "handmade_p5w4.wall.aravalli_retaining_parapet.a",
                    "aravalli_quartzite" if zone == "z04" else "amber_sandstone",
                    f"Pass 4 quartzite retaining parapet stabilizing steep Aravalli road cut in {cid}",
                    steep[:25],
                    min_slope=0.07,
                )

            if cid in auto_chunks and road_cands:
                try_add(
                    "handmade_p5w4.street.jaipur_auto_stand_shelter.a",
                    "jaipur_auto_green" if int(cid.split("_")[1]) % 2 == 0 else "jctsl_blue",
                    f"Pass 4 Jaipur auto-rickshaw transit shelter along corridor in {cid}",
                    road_cands,
                )

            if cid in baori_chunks and road_cands:
                try_add(
                    "handmade_p5w4.heritage.amber_baori_pavilion.a",
                    "amber_sandstone" if zone == "z04" else "pink_jaipur",
                    f"Pass 4 Amber baori stepped chhatri pavilion anchoring heritage cluster in {cid}",
                    road_cands[3:] + road_cands[:3],
                )

            if cid in chabutra_chunks and road_cands:
                try_add(
                    "handmade_p5w4.garden.kanak_mughal_chabutra.a",
                    "makrana_pink" if zone == "z04" else "amber_sandstone",
                    f"Pass 4 Mughal garden chabutra with brass lantern in {cid}",
                    road_cands[6:] + road_cands[:6],
                )

            data["placements"] = pls
            with open(path, "w") as f:
                json.dump(data, f, separators=(",", ":"))
                f.write("\n")

    vibes_fixed = 0
    for cid in ("c14_2", "c15_2", "c16_2"):
        vp = f"public/world/part2/z_vibes/chunks/{cid}.json"
        if not os.path.exists(vp):
            continue
        vj = json.load(open(vp))
        changed = False
        for p in vj.get("placements", []):
            x, y, z = p["pos"]
            surf = hf.surface(x, z)
            if y < surf - 0.05:
                p["pos"][1] = round(surf + 0.02, 3)
                vibes_fixed += 1
                changed = True
        if changed:
            with open(vp, "w") as f:
                json.dump(vj, f, separators=(",", ":"))
                f.write("\n")

    print(f"Snapped remaining roots: {snapped_roots} (skipped stacked/overlap: {skipped_stacked_or_overlap})")
    print(f"z_vibes buried fixes: {vibes_fixed}")
    print("Pass 4 new hero placements:", placed_counts, "TOTAL:", sum(placed_counts.values()))


if __name__ == "__main__":
    fix_roots_and_place_pass4()
