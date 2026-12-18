#!/usr/bin/env python3
"""Exact qa_zones-aligned cleanup for z25: 0 G3a/G3b/G3c errors + <=1% ground grade."""
import json
import math
import sys
from pathlib import Path

REPO = Path("/tmp/w20")
sys.path.insert(0, str(REPO / "tools" / "part2"))
sys.path.insert(0, str(REPO / "research" / "qa" / "part5-w20"))

import qa_zones as qz  # noqa: E402
import grade_z25 as gz  # noqa: E402

Z25_DIR = REPO / "public" / "world" / "part2" / "z25" / "chunks"


def norm_scale(s):
    if isinstance(s, (int, float)):
        v = float(s)
        return (v, v, v)
    if isinstance(s, (list, tuple)) and len(s) == 3:
        return (float(s[0]), float(s[1]), float(s[2]))
    return (1.0, 1.0, 1.0)


def clamp_scale(s):
    lo, hi = qz.SCALE_MIN, qz.SCALE_MAX
    if isinstance(s, (int, float)):
        return round(max(lo, min(hi, float(s))), 4)
    if isinstance(s, list) and len(s) == 3:
        return [round(max(lo, min(hi, float(v))), 4) for v in s]
    return 1.0


def priority(p: qz.Placement, raw: dict) -> int:
    fam = p.family
    src = raw.get("src", "")
    if src == "new":
        return 100
    if fam in ("handmade_p5w20", "handmade_z25", "heritage"):
        return 95
    if fam == "roads":
        return 90
    if fam in ("lights", "signage", "market", "micro_details", "kitchen_bath"):
        return 80
    if fam == "walls_gates":
        return 60
    if fam == "interior_arch":
        return 40
    if fam == "vegetation":
        return 35
    return 20


def build_placements(chunks_data, cat):
    all_p = []
    for cid, data in sorted(chunks_data.items()):
        for idx, raw in enumerate(data["placements"]):
            p = qz.Placement(cid, idx, raw)
            ref = p.ref
            bb = cat.bbox(ref) if isinstance(ref, str) else None
            if bb:
                sc = norm_scale(p.scale)
                p.aabb = qz.placement_aabb(p.pos, float(p.rotY), sc, bb)
            all_p.append((p, raw))
    return all_p


def find_overlaps(items):
    """Exact x-sweep matching qa_zones.py."""
    boxes = [(i, p, raw) for i, (p, raw) in enumerate(items) if p.aabb is not None]
    boxes.sort(key=lambda t: (t[1].aabb[0][0], t[1].chunk, t[1].idx))
    pairs = []
    n = len(boxes)
    for ii in range(n):
        idx_a, a, raw_a = boxes[ii]
        a_lo, a_hi = a.aabb
        for jj in range(ii + 1, n):
            idx_b, b, raw_b = boxes[jj]
            b_lo, b_hi = b.aabb
            if b_lo[0] > a_hi[0] - qz.TOL_OVERLAP:
                break
            ov = qz.overlaps(a_lo, a_hi, b_lo, b_hi)
            if ov is not None and not qz.is_declared_stack(a, b):
                pairs.append((idx_a, idx_b, ov))
    return pairs


def main():
    cat = qz.Catalog()
    cat.load()
    assert len(cat.objects) > 1000, f'Catalog failed to load: {cat.load_error}'
    hm = gz.Heightfield()
    chunks_data = {}
    for fp in sorted(Z25_DIR.glob("c*.json")):
        chunks_data[fp.stem] = json.loads(fp.read_text())

    # 1. Clamp all scales to [0.85, 1.15] (G3c = 0)
    clamped = 0
    for cid, data in chunks_data.items():
        for raw in data["placements"]:
            old = raw.get("scale", 1.0)
            new = clamp_scale(old)
            if new != old:
                raw["scale"] = new
                clamped += 1
    print(f"Step 1: clamped {clamped} scales to [{qz.SCALE_MIN}, {qz.SCALE_MAX}]")

    # 2. Tighten road Fmid where possible without violating G3b SNAP_LO (-0.02)
    fmid_tightened = 0
    for cid, data in chunks_data.items():
        for raw in data["placements"]:
            ref = raw.get("ref", "")
            bb = cat.bbox(ref) if ref.startswith("roads.") else None
            if not bb:
                continue
            x, y, z = float(raw["pos"][0]), float(raw["pos"][1]), float(raw["pos"][2])
            sc = norm_scale(raw.get("scale", 1.0))
            slab_h = bb[1] * sc[1]
            surf_y = hm.surface(x, z)
            dem_y = hm.height(x, z)
            clr = (y + slab_h) - surf_y
            if clr > 0.175:
                target_y = max(dem_y - 0.019, surf_y + 0.17 - slab_h)
                if target_y < y - 0.001:
                    raw["pos"][1] = round(target_y, 4)
                    fmid_tightened += 1
    print(f"Step 2: tightened {fmid_tightened} floating roads")

    # 3. Lift ceiling/floor slabs slightly above tallest overlapping wall (<= 0.18m Y overlap)
    items = build_placements(chunks_data, cat)
    pairs = find_overlaps(items)
    slab_lift = {}
    for ia, ib, ov in pairs:
        pa, rawa = items[ia]
        pb, rawb = items[ib]
        # Check if one is interior_arch ceiling/floor and the other is walls_gates
        for slab_i, slab_p, wall_p in ((ia, pa, pb), (ib, pb, pa)):
            if slab_p.ref.startswith(("interior_arch.ceiling.", "interior_arch.floor.")) and wall_p.family == "walls_gates":
                if ov[1] <= 0.20:
                    w_top = wall_p.aabb[1][1]
                    if slab_i not in slab_lift or w_top > slab_lift[slab_i]:
                        slab_lift[slab_i] = w_top
    lifted = 0
    for slab_i, w_top in slab_lift.items():
        p, raw = items[slab_i]
        new_y = round(w_top + 0.002, 4)
        if new_y > raw["pos"][1]:
            raw["pos"][1] = new_y
            lifted += 1
    print(f"Step 3: lifted {lifted} ceiling/floor slabs cleanly above wall tops")

    # 4 & 5. Iterative G3a overlap + G3b sits_on fixed-point cleanup
    total_dropped_g3a = 0
    total_dropped_g3b = 0
    total_lifted_g3b = 0
    for rnd in range(1, 8):
        items = build_placements(chunks_data, cat)
        pairs = find_overlaps(items)
        if not pairs:
            print(f"Round {rnd}: 0 G3a overlaps!")
        else:
            # Build conflict counts & drop lower priority item greedily
            drop_set = set()
            # Sort pairs so higher priority difference is resolved first
            for ia, ib, ov in pairs:
                if ia in drop_set or ib in drop_set:
                    continue
                pa, rawa = items[ia]
                pb, rawb = items[ib]
                pri_a = priority(pa, rawa)
                pri_b = priority(pb, rawb)
                if pri_a > pri_b:
                    drop_set.add(ib)
                elif pri_b > pri_a:
                    drop_set.add(ia)
                else:
                    # Same priority: if both roads, drop the one with smaller bbox volume
                    va = (pa.aabb[1][0] - pa.aabb[0][0]) * (pa.aabb[1][2] - pa.aabb[0][2])
                    vb = (pb.aabb[1][0] - pb.aabb[0][0]) * (pb.aabb[1][2] - pb.aabb[0][2])
                    drop_set.add(ib if va >= vb else ia)
            # Remove from chunks_data
            to_drop_by_chunk = {}
            for idx in drop_set:
                p, _ = items[idx]
                to_drop_by_chunk.setdefault(p.chunk, set()).add(p.idx)
            for cid, idxs in to_drop_by_chunk.items():
                chunks_data[cid]["placements"] = [
                    r for i, r in enumerate(chunks_data[cid]["placements"]) if i not in idxs
                ]
            total_dropped_g3a += len(drop_set)
            print(f"Round {rnd}: resolved {len(pairs)} overlap pairs by dropping {len(drop_set)} items")

        # G3b check (exact sits_on using spatial grid for speed)
        items = build_placements(chunks_data, cat)
        # Spatial hash for sits_on (cell = 12m)
        grid = {}
        for i, (p, _) in enumerate(items):
            if p.aabb is None:
                continue
            lo, hi = p.aabb
            x0 = int(math.floor((lo[0] - qz.SITS_ON_SLACK) / 12.0))
            x1 = int(math.floor((hi[0] + qz.SITS_ON_SLACK) / 12.0))
            z0 = int(math.floor((lo[2] - qz.SITS_ON_SLACK) / 12.0))
            z1 = int(math.floor((hi[2] + qz.SITS_ON_SLACK) / 12.0))
            for gx in range(x0, x1 + 1):
                for gz_c in range(z0, z1 + 1):
                    grid.setdefault((gx, gz_c), []).append(p)

        g3b_drop = set()
        g3b_lift = 0
        for i, (p, raw) in enumerate(items):
            x, y, z = float(p.pos[0]), float(p.pos[1]), float(p.pos[2])
            t = hm.height(x, z)
            if qz.SNAP_LO <= y - t <= qz.SNAP_HI:
                continue
            # Check sits_on
            cand = grid.get((int(math.floor(x / 12.0)), int(math.floor(z / 12.0))), [])
            if qz.sits_on(p, cand):
                continue
            if y - t < qz.SNAP_LO:
                raw["pos"][1] = round(t - 0.015, 4)
                g3b_lift += 1
            else:
                g3b_drop.add(i)

        if g3b_drop:
            to_drop_by_chunk = {}
            for idx in g3b_drop:
                p, _ = items[idx]
                to_drop_by_chunk.setdefault(p.chunk, set()).add(p.idx)
            for cid, idxs in to_drop_by_chunk.items():
                chunks_data[cid]["placements"] = [
                    r for i, r in enumerate(chunks_data[cid]["placements"]) if i not in idxs
                ]
        total_dropped_g3b += len(g3b_drop)
        total_lifted_g3b += g3b_lift
        print(f"Round {rnd}: G3b lifted={g3b_lift}, dropped_orphans={len(g3b_drop)}")
        if not pairs and not g3b_drop and g3b_lift == 0:
            break

    # Save all 21 chunks
    total_plcs = 0
    for cid, data in sorted(chunks_data.items()):
        total_plcs += len(data["placements"])
        (Z25_DIR / f"{cid}.json").write_text(json.dumps(data, separators=(",", ":")))
    print(f"DONE: wrote {total_plcs} placements across 21 chunks (dropped G3a={total_dropped_g3a}, G3b={total_dropped_g3b}, lifted G3b={total_lifted_g3b})")


if __name__ == "__main__":
    main()
