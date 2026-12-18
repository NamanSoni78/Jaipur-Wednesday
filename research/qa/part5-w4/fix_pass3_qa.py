#!/usr/bin/env python3
"""
Surgical Pass 3 QA fixer using qa_zones's exact AABB / overlap / G3b / variant_names
checks combined with grade_w4's dual-heightfield settling.
"""
import json
import math
import os
import sys

sys.path.insert(0, "tools/part2")
sys.path.insert(0, "research/qa/part5-w4")
import qa_zones
from grade_w4 import Heightfield, Z04_CHUNKS, Z05_CHUNKS

ALL_CHUNKS = [("z04", c) for c in Z04_CHUNKS] + [("z05", c) for c in Z05_CHUNKS]


def dual_safe_y(hf, x, z):
    t = hf.height(x, z)
    g = hf.ground(x, z)
    lo = max(t - 0.015, g - 0.115)
    hi = min(t + 0.295, g + 0.175)
    if lo <= hi:
        return round(min(max(g + 0.01, lo), hi), 3)
    return None


def make_placement(ch, idx, raw, cat):
    p = qa_zones.Placement(ch, idx, raw)
    bb = cat.bbox(p.ref)
    sc = qa_zones.scale3(p.scale)
    if bb and sc:
        p.aabb = qa_zones.placement_aabb(p.pos, p.rotY, bb, sc)
    return p


def main():
    hf = Heightfield()
    cat = qa_zones.Catalog()
    cat.load()

    fixed_variants = 0
    fixed_g3b = 0
    fixed_g3a = 0
    removed_g3a = 0

    for zone, ch in ALL_CHUNKS:
        path = f"public/world/part2/{zone}/chunks/{ch}.json"
        data = json.load(open(path))
        raws = data["placements"]
        x0, z0 = qa_zones.chunk_origin(ch)

        # 1) Fix integer variants -> valid named variant string or "auto"
        for idx, r in enumerate(raws):
            v = r.get("variant")
            if isinstance(v, int):
                vnames = cat.variant_names(r["ref"])
                if vnames and len(vnames) > 0:
                    r["variant"] = vnames[v % len(vnames)]
                else:
                    r["variant"] = "auto"
                fixed_variants += 1

        # Build Placement objects
        pls = [make_placement(ch, i, r, cat) for i, r in enumerate(raws)]

        # 2) Fix any G3b floating placements that sit on nothing
        for i, p in enumerate(pls):
            if p.aabb is None:
                continue
            t = hf.height(p.pos[0], p.pos[2])
            if p.pos[1] > t + 0.29 and not qa_zones.sits_on(p, pls):
                ty = dual_safe_y(hf, p.pos[0], p.pos[2])
                if ty is None:
                    ty = round(t + 0.01, 3)
                raws[i]["pos"][1] = ty
                pls[i] = make_placement(ch, i, raws[i], cat)
                fixed_g3b += 1

        # 3) Iteratively resolve ALL G3a overlaps using qa_zones.overlaps & is_declared_stack
        def find_overlaps(pls_list):
            # Sweep-and-prune on X for speed
            indexed = [(i, p) for i, p in enumerate(pls_list) if p.aabb is not None]
            indexed.sort(key=lambda t: t[1].aabb[0][0])
            pairs = []
            for a_pos in range(len(indexed)):
                ia, pa = indexed[a_pos]
                ax1 = pa.aabb[1][0]
                for b_pos in range(a_pos + 1, len(indexed)):
                    ib, pb = indexed[b_pos]
                    if pb.aabb[0][0] > ax1:
                        break
                    if qa_zones.is_declared_stack(pa, pb):
                        continue
                    ov = qa_zones.overlaps(pa.aabb[0], pa.aabb[1], pb.aabb[0], pb.aabb[1])
                    if ov is not None:
                        pairs.append((ia, ib))
            return pairs

        def collides_any(cand_p, skip_idx):
            for j, other in enumerate(pls):
                if j == skip_idx or other.aabb is None:
                    continue
                if qa_zones.is_declared_stack(cand_p, other):
                    continue
                if qa_zones.overlaps(cand_p.aabb[0], cand_p.aabb[1], other.aabb[0], other.aabb[1]) is not None:
                    return True
            return False

        to_delete = set()
        for _pass in range(4):
            pairs = find_overlaps(pls)
            if not pairs:
                break
            for ia, ib in pairs:
                if ia in to_delete or ib in to_delete:
                    continue
                pa, pb = pls[ia], pls[ib]
                # Re-check in case an earlier nudge already cleared this pair
                if qa_zones.overlaps(pa.aabb[0], pa.aabb[1], pb.aabb[0], pb.aabb[1]) is None:
                    continue

                # Pick which one to move: prefer non-road, non-building, higher index (newer)
                def move_priority(idx, p):
                    is_rd = p.ref.startswith(("roads.seg.", "roads.curve.", "roads.junc."))
                    is_b = str(raws[idx].get("src", "")).startswith("b")
                    is_new = raws[idx].get("src") == "new"
                    return (0 if is_rd else 1, 0 if is_b else 1, 1 if is_new else 0, idx)

                if move_priority(ib, pb) >= move_priority(ia, pa):
                    mover_i, anchor_p = ib, pa
                else:
                    mover_i, anchor_p = ia, pb

                mr = raws[mover_i]
                mx, my, mz = float(mr["pos"][0]), float(mr["pos"][1]), float(mr["pos"][2])
                dx = mx - anchor_p.pos[0]
                dz = mz - anchor_p.pos[2]
                base_ang = math.atan2(dz, dx) if (abs(dx) + abs(dz)) > 1e-4 else 0.0

                moved = False
                for dist in (0.6, 1.2, 2.0, 3.0, 4.5, 6.5, 9.0, 12.0):
                    for k in range(12):
                        ang = base_ang + (k * math.tau / 12.0)
                        nx = mx + dist * math.cos(ang)
                        nz = mz + dist * math.sin(ang)
                        if not (x0 + 2.5 <= nx <= x0 + 397.5 and z0 + 2.5 <= nz <= z0 + 397.5):
                            continue
                        ty = dual_safe_y(hf, nx, nz)
                        if ty is None:
                            continue
                        cand_raw = dict(mr, pos=[round(nx, 3), ty, round(nz, 3)])
                        cand_p = make_placement(ch, mover_i, cand_raw, cat)
                        if not collides_any(cand_p, mover_i):
                            mr["pos"] = cand_raw["pos"]
                            pls[mover_i] = cand_p
                            fixed_g3a += 1
                            moved = True
                            break
                    if moved:
                        break

                if not moved and mr.get("src") == "new":
                    # Last resort for a newly added decorative prop that couldn't find space
                    to_delete.add(mover_i)
                    pls[mover_i].aabb = None
                    removed_g3a += 1

        if to_delete:
            data["placements"] = [r for idx, r in enumerate(raws) if idx not in to_delete]

        with open(path, "w") as f:
            json.dump(data, f, separators=(",", ":"))

    print(f"Done: fixed_variants={fixed_variants}, fixed_g3b={fixed_g3b}, fixed_g3a={fixed_g3a}, removed_g3a={removed_g3a}")


if __name__ == "__main__":
    main()
