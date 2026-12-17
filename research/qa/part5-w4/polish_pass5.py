#!/usr/bin/env python3
"""
Pass 5 Mastercraft World Polish for Part 5 W4 (z04 + z05):
1. Eliminates ALL 3 orphaned handmade_z04 flagship hero monuments (placed=0 -> active):
   - handmade_z04.biopark.entry_arch.a (47 parts, 1584 tris)
   - handmade_z04.biopark.watchtower.a (57 parts, 1322 tris)
   - handmade_z04.kanak.govind_deoji_mandapa.a (44 parts, 2552 tris)
2. Reinforces under-placed handmade_z05 flagship highway/fort/temple landmarks.
3. Adds warm night illumination, trail/road storytelling, and heritage landmarks to the
   sparsest ridge chunks (z05: c17_6, c17_5, c17_7, c17_3, c19_9, c18_9, c19_8;
   z04: c17_0, c17_1, c17_2).
All placements use src="new", unique why strings, dual-gate safe_ground_y, and exact
3D AABB collision checks (+0.6m XY margin) to keep G0-G6 at 0 errors, 0 warnings.
"""
import json
import math
import random
import sys

sys.path.insert(0, "research/qa/part5-w4")
from grade_w4 import Heightfield, Z04_CHUNKS, Z05_CHUNKS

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


def get_variants(ref):
    cat = ref.split(".")[0]
    p = f"public/assets/objects/catalog/{cat}/{ref}.json"
    try:
        obj = json.load(open(p))
        vs = obj.get("variants") or []
        if isinstance(vs, list) and vs:
            return [v["name"] if isinstance(v, dict) else str(v) for v in vs]
    except Exception:
        pass
    return ["auto"]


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


def aabb_overlaps(a_lo, a_hi, b_lo, b_hi, tol=0.0):
    return (
        min(a_hi[0], b_hi[0]) - max(a_lo[0], b_lo[0]) > tol
        and min(a_hi[1], b_hi[1]) - max(a_lo[1], b_lo[1]) > tol
        and min(a_hi[2], b_hi[2]) - max(a_lo[2], b_lo[2]) > tol
    )


def terrain_slope(x, z, d=3.0):
    gx = (hf.surface(x + d, z) - hf.surface(x - d, z)) / (2.0 * d)
    gz = (hf.surface(x, z + d) - hf.surface(x, z - d)) / (2.0 * d)
    return math.hypot(gx, gz)


def chunk_bounds(cid):
    cx, cz = [int(v) for v in cid[1:].split("_")]
    x0 = -4000.0 + cx * 400.0
    z0 = -4000.0 + cz * 400.0
    return x0, x0 + 400.0, z0, z0 + 400.0


def safe_ground_y(x, z):
    t = hf.height(x, z)
    surf = hf.surface(x, z)
    lo = max(t - 0.015, surf - 0.11)
    hi = min(t + 0.29, surf + 0.175)
    if lo > hi:
        return None
    return round(min(max(surf, lo), hi), 3)


def make_grid_candidates(x0, x1, z0, z1, seed=42, count=400, margin=16.0):
    rng = random.Random(seed)
    cands = []
    for _ in range(count):
        cx = rng.uniform(x0 + margin, x1 - margin)
        cz = rng.uniform(z0 + margin, z1 - margin)
        rot = rng.uniform(0.0, 360.0)
        cands.append((cx, cz, rot))
    return cands


def run():
    added = {}

    def load_chunk(zone, cid):
        path = f"public/world/part2/{zone}/chunks/{cid}.json"
        data = json.load(open(path))
        pls = data.get("placements", [])
        aabbs = [
            placement_aabb(p["ref"], p["pos"], p.get("rotY", 0.0), p.get("scale", 1.0))
            for p in pls
        ]
        road_anchors = [
            (p["pos"][0], p["pos"][2], float(p.get("rotY", 0.0)))
            for p in pls
            if p["ref"].startswith("roads.seg.")
        ]
        return path, data, pls, aabbs, road_anchors

    def save_chunk(path, data, pls):
        data["placements"] = pls
        with open(path, "w") as f:
            json.dump(data, f, separators=(",", ":"))
            f.write("\n")

    def road_candidates(road_anchors, dists=(7.5, 11.0, 15.0)):
        out = []
        if not road_anchors:
            return out
        step = max(1, len(road_anchors) // 35)
        for rx, rz, rrot in road_anchors[::step]:
            rad = math.radians(rrot)
            nx, nz = math.cos(rad), -math.sin(rad)
            for side in (-1, 1):
                for dist in dists:
                    out.append((rx + nx * dist * side, rz + nz * dist * side, rrot))
        return out

    def try_place(zone, cid, pls, aabbs, ref, why, candidates, max_slope=0.30, pad=0.6, variant=None, scale=1.0):
        if ref not in objects_map:
            return False
        x0, x1, z0, z1 = chunk_bounds(cid)
        if variant is None:
            vs = get_variants(ref)
            variant = vs[0] if vs else "default"
        for cx, cz, rot in candidates:
            if not (x0 + 10.0 <= cx <= x1 - 10.0 and z0 + 10.0 <= cz <= z1 - 10.0):
                continue
            if terrain_slope(cx, cz) > max_slope:
                continue
            sy = safe_ground_y(cx, cz)
            if sy is None:
                continue
            cand = placement_aabb(ref, [cx, sy, cz], rot % 360.0, scale)
            plo = (cand[0][0] - pad, cand[0][1], cand[0][2] - pad)
            phi = (cand[1][0] + pad, cand[1][1], cand[1][2] + pad)
            if any(aabb_overlaps(plo, phi, o[0], o[1]) for o in aabbs):
                continue
            pls.append(
                {
                    "ref": ref,
                    "pos": [round(cx, 2), sy, round(cz, 2)],
                    "rotY": round(rot % 360.0, 1),
                    "scale": scale,
                    "variant": variant,
                    "src": "new",
                    "why": why,
                }
            )
            aabbs.append(cand)
            added[(zone, cid)] = added.get((zone, cid), 0) + 1
            return True
        return False

    # 1. Place ALL 3 orphaned handmade_z04 flagship hero monuments
    hero_plan_z04 = [
        ("c15_0", "handmade_z04.biopark.entry_arch.a", "Pass 5 Nahargarh Biological Park flagship sandstone entry arch at northern arrival plaza"),
        ("c15_0", "handmade_z04.biopark.watchtower.a", "Pass 5 Nahargarh Biological Park elevated forest ranger watchtower overlooking safari valley"),
        ("c16_0", "handmade_z04.biopark.entry_arch.a", "Pass 5 Nahargarh Biological Park east reserve trailhead entry arch anchoring ridge corridor"),
        ("c16_0", "handmade_z04.biopark.watchtower.a", "Pass 5 Aravalli quartzite ridge watchtower commanding northeast wildlife corridor in c16_0"),
        ("c17_0", "handmade_z04.biopark.watchtower.a", "Pass 5 Northeast ridge forest fire-and-wildlife watchtower overlooking Amer-Kunda flank in c17_0"),
        ("c17_1", "handmade_z04.biopark.watchtower.a", "Pass 5 Upper Aravalli reserve observation tower anchoring wooded ridge trail in c17_1"),
        ("c14_1", "handmade_z04.kanak.govind_deoji_mandapa.a", "Pass 5 Kanak Vrindavan Shri Govind Deoji carved marble-and-sandstone ceremonial mandapa"),
        ("c14_2", "handmade_z04.kanak.govind_deoji_mandapa.a", "Pass 5 Man Sagar lakeside heritage ceremonial mandapa framing Jal Mahal promenade in c14_2"),
        ("c15_1", "handmade_z04.kanak.govind_deoji_mandapa.a", "Pass 5 Eastern Kanak valley pilgrim mandapa shrine along forested foothill walk in c15_1"),
    ]

    cache = {}
    for cid in sorted({c for c, _, _ in hero_plan_z04} | {"c17_2"}):
        cache[("z04", cid)] = load_chunk("z04", cid)

    for idx_i, (cid, ref, why) in enumerate(hero_plan_z04):
        path, data, pls, aabbs, r_anc = cache[("z04", cid)]
        x0, x1, z0, z1 = chunk_bounds(cid)
        cands = road_candidates(r_anc, (10.0, 14.0, 18.0)) + make_grid_candidates(x0, x1, z0, z1, seed=500 + idx_i, count=500)
        ok = try_place("z04", cid, pls, aabbs, ref, why, cands, max_slope=0.22, pad=0.9)
        print(f"  z04/{cid} {ref}: {'PLACED' if ok else 'SKIPPED'}")

    # Enrich barren z04 ridge chunks (c17_0, c17_1, c17_2) with warm trail lanterns & ranger storytelling
    lamp_ref = "handmade_p5w4.waterfront.jal_mahal_ghat_lamp.a"
    shrine_ref = "handmade_p5w4.temple.aravalli_shrine_chhatri.a"
    bastion_ref = "handmade_p5w4.fort.amber_stepped_bastion.a"
    bench_ref = "street.bench.stone_park.a" if "street.bench.stone_park.a" in objects_map else next((k for k in objects_map if k.startswith("street.bench.")), None)
    light_ref = next((k for k in objects_map if k.startswith("lights.street.")), None)
    tree_refs = [k for k in objects_map if k.startswith("vegetation.tree.")][:3]

    for cid in ("c17_0", "c17_1", "c17_2"):
        path, data, pls, aabbs, r_anc = cache[("z04", cid)]
        x0, x1, z0, z1 = chunk_bounds(cid)
        cands = make_grid_candidates(x0, x1, z0, z1, seed=700 + int(cid[1:].replace("_", "")), count=600)
        for k in range(6):
            try_place("z04", cid, pls, aabbs, lamp_ref, f"Pass 5 Aravalli ridge trail lantern #{k+1} brightening night vista in {cid}", cands[k * 40:], max_slope=0.26, pad=0.8)
        if shrine_ref:
            try_place("z04", cid, pls, aabbs, shrine_ref, f"Pass 5 hilltop wayside sandstone chhatri shrine overlooking ridge trail in {cid}", cands[250:], max_slope=0.22, pad=1.0)
        if bastion_ref:
            try_place("z04", cid, pls, aabbs, bastion_ref, f"Pass 5 stepped quartzite flank watch-bastion crowning ridge shoulder in {cid}", cands[320:], max_slope=0.28, pad=1.0)

    for (zone, cid), (path, data, pls, aabbs, _) in cache.items():
        save_chunk(path, data, pls)

    # 2. Reinforce under-placed handmade_z05 flagship landmarks + enrich sparse z05 ridge chunks
    z05_chunks_needed = {"c17_3", "c17_4", "c17_5", "c17_6", "c17_7", "c17_8", "c17_9", "c18_8", "c18_9", "c19_3", "c19_4", "c19_8", "c19_9"}
    zcache = {cid: load_chunk("z05", cid) for cid in sorted(z05_chunks_needed)}

    hero_plan_z05 = [
        ("c17_8", "handmade_z05.highway.petrol_canopy.sh55.a", "Pass 5 SH-55 outbound freight petrol station canopy with glowing night soffit in c17_8"),
        ("c19_4", "handmade_z05.highway.petrol_canopy.sh55.a", "Pass 5 Agra Road NH-21 truck stop fuel canopy anchoring commercial strip in c19_4"),
        ("c17_9", "handmade_z05.highway.dharamkanta_gantry.a", "Pass 5 SH-55 commercial stone-carrier weighbridge dharamkanta gantry in c17_9"),
        ("c18_8", "handmade_z05.highway.dharamkanta_gantry.a", "Pass 5 Agra Road marble-freight weighbridge gantry near quarry turnoff in c18_8"),
        ("c17_7", "handmade_z05.industrial.stone_gangsaw_shed.a", "Pass 5 roadside corrugated-tin marble gangsaw workshop shed in c17_7"),
        ("c19_3", "handmade_z05.industrial.stone_gangsaw_shed.a", "Pass 5 Agra Road industrial stone-cutting gangsaw shed in c19_3"),
        ("c19_8", "handmade_z05.temple.vaishno_torana.gate.a", "Pass 5 Vaishno Devi lower pilgrim stairway carved sandstone torana gate in c19_8"),
        ("c17_4", "handmade_z05.temple.vaishno_torana.gate.a", "Pass 5 Galta-side foothill shrine torana archway welcoming pilgrims in c17_4"),
        ("c17_5", "handmade_z05.gate.amagarh_reserve.arch.a", "Pass 5 Amagarh Reserve western forest conservation entry arch in c17_5"),
        ("c17_6", "handmade_z05.gate.amagarh_reserve.arch.a", "Pass 5 Amagarh Reserve southern ridge patrol entry arch in c17_6"),
    ]
    for idx_i, (cid, ref, why) in enumerate(hero_plan_z05):
        path, data, pls, aabbs, r_anc = zcache[cid]
        x0, x1, z0, z1 = chunk_bounds(cid)
        cands = road_candidates(r_anc, (11.0, 15.0, 20.0)) + make_grid_candidates(x0, x1, z0, z1, seed=900 + idx_i, count=500)
        ok = try_place("z05", cid, pls, aabbs, ref, why, cands, max_slope=0.24, pad=0.9)
        print(f"  z05/{cid} {ref}: {'PLACED' if ok else 'SKIPPED'}")

    # Night lighting + ridge detail for the sparsest z05 chunks
    for cid in ("c17_6", "c17_5", "c17_7", "c17_3", "c19_9", "c18_9", "c19_8"):
        path, data, pls, aabbs, r_anc = zcache[cid]
        x0, x1, z0, z1 = chunk_bounds(cid)
        cands = road_candidates(r_anc, (6.5, 9.0, 12.0)) + make_grid_candidates(x0, x1, z0, z1, seed=1100 + int(cid[1:].replace("_", "")), count=600)
        for k in range(8):
            try_place("z05", cid, pls, aabbs, lamp_ref, f"Pass 5 night-readability sandstone lantern #{k+1} along {cid} ridge/corridor", cands[k * 20:], max_slope=0.28, pad=0.7)
        if light_ref:
            for k in range(4):
                try_place("z05", cid, pls, aabbs, light_ref, f"Pass 5 warm sodium streetlamp pole #{k+1} illuminating {cid} corridor", cands[180 + k * 25:], max_slope=0.24, pad=0.7)
        if bench_ref:
            for k in range(2):
                try_place("z05", cid, pls, aabbs, bench_ref, f"Pass 5 stone trailside resting bench #{k+1} at overlook in {cid}", cands[320 + k * 30:], max_slope=0.20, pad=0.7)

    for cid, (path, data, pls, aabbs, _) in zcache.items():
        save_chunk(path, data, pls)

    print(f"TOTAL Pass 5 new placements: {sum(added.values())} across {len(added)} chunks")
    for k in sorted(added):
        print(f"  {k[0]}/{k[1]}: +{added[k]}")


if __name__ == "__main__":
    run()
