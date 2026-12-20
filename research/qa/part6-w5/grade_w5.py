#!/usr/bin/env python3
"""
Phase-0 Ground-Grade & Streetlight-Clumping Audit for Plan 6 Work Order 5 (South & East Ring).
Mirrors src/engine heightmap.bin bilinear sampling (res=1024, sizeM=8000.0, uint16/100.0).
"""
import glob, json, math, os, struct, sys

ZONES = ["z24", "z25", "z26", "z28", "z29", "z30"]
HM_PATH = "public/world/heightmap.bin"
RES = 1024
SIZE_M = 8000.0
HALF = SIZE_M / 2.0

def load_heightmap(path=HM_PATH):
    with open(path, "rb") as f:
        data = f.read()
    vals = struct.unpack(f"<{RES * RES}H", data[: RES * RES * 2])
    return vals

def height_at(hm, x, z):
    u = (x + HALF) / SIZE_M * (RES - 1)
    v = (z + HALF) / SIZE_M * (RES - 1)
    u = max(0.0, min(RES - 1.0001, u))
    v = max(0.0, min(RES - 1.0001, v))
    ix, iz = int(u), int(v)
    fx, fz = u - ix, v - iz
    h00 = hm[iz * RES + ix] / 100.0
    h10 = hm[iz * RES + ix + 1] / 100.0
    h01 = hm[(iz + 1) * RES + ix] / 100.0
    h11 = hm[(iz + 1) * RES + ix + 1] / 100.0
    return (h00 * (1 - fx) + h10 * fx) * (1 - fz) + (h01 * (1 - fx) + h11 * fx) * fz

def is_ground_root(ref):
    # Exclude elevated / rooftop / wall-mounted / interior-upper props
    if any(k in ref for k in (
        "rooftop.", "windows.", "interior_arch.", "micro_details.",
        "signage.shop.", "signage.poster.", "signage.wallart.", "signage.biz.",
        "lights.wall.", "lights.shop.", "lights.head.", "lights.festive.fairy",
        "power_infra.wire.", "power_infra.wall.", "power_infra.crossarm.", "power_infra.insulator.",
        "power_infra.hardware.", "stairs_balconies.balconies.", "stairs_balconies.chajjas.",
        "stairs_balconies.jharokhas.", "stairs_balconies.railings.",
        "soft_cloth.awning.", "soft_cloth.bunting.", "soft_cloth.banner.", "soft_cloth.toran.",
        "soft_cloth.clothesline.", "soft_cloth.curtain.", "soft_cloth.blinds.",
        "metro_orange_viaduct", "highway_gantry", "surajpol_torana", "bazaar_arch",
        "gt_plaza_arch", "arch_trellis", "festoon_arch", "string_lights"
    )):
        return False
    return True

def audit_zone(hm, zone):
    chunks = sorted(glob.glob(f"public/world/part2/{zone}/chunks/c*.json"))
    total_pls = 0
    roads_total = 0
    roads_bad = 0
    roots_total = 0
    roots_bad = 0
    lights_clumped = 0

    for ch in chunks:
        d = json.load(open(ch))
        pls = d.get("placements", [])
        total_pls += len(pls)
        light_pts = []
        for p in pls:
            ref = p.get("ref", "")
            pos = p.get("pos", [0, 0, 0])
            x, y, z = pos[0], pos[1], pos[2]
            h = height_at(hm, x, z)
            dy = abs(y - h)
            if ref.startswith("roads.seg.") or ref.startswith("roads.junc.") or ref.startswith("roads.curve."):
                roads_total += 1
                if dy > 0.25:
                    roads_bad += 1
            elif is_ground_root(ref):
                roots_total += 1
                if dy > 0.35:
                    roots_bad += 1
            if ref.startswith("lights.post."):
                light_pts.append((x, z))
        # Count clumped lights (< 5.8m)
        for i in range(len(light_pts)):
            for j in range(i + 1, len(light_pts)):
                if math.hypot(light_pts[i][0] - light_pts[j][0], light_pts[i][1] - light_pts[j][1]) < 5.8:
                    lights_clumped += 1
                    break

    road_pct = (roads_bad / roads_total * 100.0) if roads_total else 0.0
    root_pct = (roots_bad / roots_total * 100.0) if roots_total else 0.0
    status = "PASS" if (road_pct <= 1.0 and root_pct <= 1.0) else "WARN"
    return {
        "zone": zone,
        "chunks": len(chunks),
        "placements": total_pls,
        "roads_total": roads_total,
        "roads_bad": roads_bad,
        "road_pct": road_pct,
        "roots_total": roots_total,
        "roots_bad": roots_bad,
        "root_pct": root_pct,
        "lights_clumped": lights_clumped,
        "status": status,
    }

def main():
    hm = load_heightmap()
    print(f"{'Zone':<5} {'Chunks':>6} {'Places':>8} {'RoadsBad':>12} {'Road%':>7} {'RootsBad':>12} {'Root%':>7} {'ClumpLt':>8} {'Status':>6}")
    print("-" * 79)
    all_pass = True
    for z in ZONES:
        r = audit_zone(hm, z)
        if r["status"] != "PASS":
            all_pass = False
        print(
            f"{r['zone']:<5} {r['chunks']:>6} {r['placements']:>8} "
            f"{r['roads_bad']:>5}/{r['roads_total']:<6} {r['road_pct']:>6.2f}% "
            f"{r['roots_bad']:>5}/{r['roots_total']:<6} {r['root_pct']:>6.2f}% "
            f"{r['lights_clumped']:>8} {r['status']:>6}"
        )
    sys.exit(0 if all_pass else 1)

if __name__ == "__main__":
    main()
