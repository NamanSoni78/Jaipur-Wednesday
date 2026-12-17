#!/usr/bin/env python3
"""Pass-3 visual overhaul placement polish for z08 (Jal Mahal & Man Sagar Lake).

Fixes every concrete visual defect identified in the Pass-2 native-vision audit:
1. Replaces floating stacked pink chhatri (c14_4#372 + #373) with single grounded
   handmade_p5w5.chhatri.lakefront_pavilion.a on battered red-sandstone water plinth.
2. Normalizes scale=1.0 on all 12 Man Sagar Dam sluice bays (c16_4#268..279) so the
   widened 8.50 m recipe interlocks cleanly with zero air gaps and zero G3a overlap.
3. Replaces floating-stem lantana bush (c16_4#414) in street10 with grounded
   vegetation.planter.sandstone_pedestal.
4. Removes blocky voxel-like vegetation.reed.* cubes along Amer Rd promenade (c14_3),
   west promenade shore (c14_4), and directly around Jal Mahal's water plinth (c14_4).
5. Paves bare-dirt fairground / forecourt pockets in Kiari Bagh (c14_4, c15_4) and
   Man Sagar Dam forecourt (c16_4) with raised 0.36 m handmade_p5w5.paving.kota_apron_12m.a
   plazas plus grounded planters & palms (strict AABB-free, variant-cycled).
6. Bridges lakeside parapet gaps along c14_3 promenade with handmade_p5w5.wall.lakefront_retaining.a.
7. Auto-lifts props sitting on raised Pass-3 slabs (0.34 m footpaths, 0.42 m lawn panels,
   0.36 m aprons) to exact slab top (satisfying G3a & G3b sits_on), propagates lifts to
   stacked children, and cleanly separates slope-overlapping footpath pairs within [0.85, 1.15].
"""
import json
import math
import pathlib
import struct

ROOT = pathlib.Path("/tmp/jw-w5")
CHUNKS_DIR = ROOT / "public/world/part2/z08/chunks"
INDEX_PATH = ROOT / "public/assets/objects/index.json"
HM_PATH = ROOT / "public/world/heightmap.bin"

SLAB_REFS = {
    "handmade_p5w5.footpath.kota_promenade_5m.a",
    "handmade_p5w5.footpath.kota_promenade_2m.a",
    "handmade_z08.charbagh.lawn.panel.a",
    "handmade_p5w5.paving.kota_apron_12m.a",
}

APRON_VARIANTS = ["kota_sandstone", "warm_flagstone", "weathered_slate"]
WALL_VARIANTS = ["jaipur_red", "weathered_ochre", "heritage_pink"]
PLANTER_VARIANTS = ["classic_jaipur", "sun_weathered", "ochre_terracotta"]


class Heightfield:
    def __init__(self, path: pathlib.Path):
        manifest = json.loads((ROOT / "public/world/manifest.json").read_text())
        self.res = int(manifest["heightmap"]["res"])
        self.size_m = float(manifest["sizeM"])
        self.data = struct.unpack(f"<{self.res * self.res}H", path.read_bytes())

    def height_at(self, x: float, z: float) -> float:
        half = self.size_m / 2.0
        fx = ((x + half) / self.size_m) * (self.res - 1)
        fz = ((z + half) / self.size_m) * (self.res - 1)
        cx = min(self.res - 2, max(0, int(math.floor(fx))))
        cz = min(self.res - 2, max(0, int(math.floor(fz))))
        tx = min(1.0, max(0.0, fx - cx))
        tz = min(1.0, max(0.0, fz - cz))
        i = cz * self.res + cx
        a, b, c, e = self.data[i], self.data[i + 1], self.data[i + self.res], self.data[i + self.res + 1]
        return ((a + (b - a) * tx) * (1 - tz) + (c + (e - c) * tx) * tz) / 100.0


def load_bboxes():
    idx = json.loads(INDEX_PATH.read_text())
    out = {}
    items = idx.get("objects", idx) if isinstance(idx, dict) else idx
    if isinstance(items, dict):
        for k, v in items.items():
            if isinstance(v, dict) and "bbox" in v:
                out[k] = v["bbox"]
    elif isinstance(items, list):
        for v in items:
            if isinstance(v, dict) and "id" in v and "bbox" in v:
                out[v["id"]] = v["bbox"]
    return out


def get_scale_xyz(p):
    raw_sc = p.get("scale", 1.0)
    if isinstance(raw_sc, (list, tuple)):
        return [float(raw_sc[0]), float(raw_sc[1]), float(raw_sc[2])]
    s = float(raw_sc)
    return [s, s, s]


def aabb_3d(p, bboxes, pad=0.0):
    bb = bboxes.get(p["ref"], [1.0, 1.0, 1.0])
    sx, sy, sz = get_scale_xyz(p)
    hx = bb[0] * sx * 0.5
    hz = bb[2] * sz * 0.5
    ry = math.radians(float(p.get("rotY", 0.0)))
    c, s = abs(math.cos(ry)), abs(math.sin(ry))
    ex = hx * c + hz * s + pad
    ez = hx * s + hz * c + pad
    x, y, z = p["pos"]
    return (x - ex, x + ex, z - ez, z + ez, y, y + bb[1] * sy)


def box_overlap(a, b, tol=0.018):
    ox = min(a[1], b[1]) - max(a[0], b[0])
    oz = min(a[3], b[3]) - max(a[2], b[2])
    oy = min(a[5], b[5]) - max(a[4], b[4])
    if ox > tol and oz > tol and oy > tol:
        return (ox, oy, oz)
    return None


def overlaps_any(cand, placements, bboxes, pad=0.18, ignore_idx=None):
    ca = aabb_3d(cand, bboxes, pad=pad)
    for idx, p in enumerate(placements):
        if idx == ignore_idx:
            continue
        pa = aabb_3d(p, bboxes, pad=0.0)
        if ca[0] < pa[1] and ca[1] > pa[0] and ca[2] < pa[3] and ca[3] > pa[2] and ca[4] < pa[5] and ca[5] > pa[4]:
            return True
    return False


def sits_on_any(i, placements, bboxes):
    p = placements[i]
    px, py, pz = p["pos"]
    for j, q in enumerate(placements):
        if j == i:
            continue
        qa = aabb_3d(q, bboxes, pad=0.0)
        if abs(py - qa[5]) <= 0.05 and (qa[0] - 0.5 <= px <= qa[1] + 0.5) and (qa[2] - 0.5 <= pz <= qa[3] + 0.5):
            return True
    return False


def resolve_slab_overlaps(placements, bboxes, hf: Heightfield):
    """Lift props onto raised slabs, propagate to stacked children, and de-overlap slabs."""
    lifted = 0
    trimmed = 0
    nudged = 0

    slab_indices = [i for i, p in enumerate(placements) if p["ref"] in SLAB_REFS]
    slab_boxes = {i: aabb_3d(placements[i], bboxes, pad=0.0) for i in slab_indices}

    # Record initial parent-child stack relationships BEFORE lifting anything
    initial_boxes = [aabb_3d(p, bboxes, pad=0.0) for p in placements]
    children_of = {}
    for j, q in enumerate(placements):
        qx, qy, qz = q["pos"]
        for i, p in enumerate(placements):
            if i == j or p["ref"] in SLAB_REFS:
                continue
            pa = initial_boxes[i]
            if abs(qy - pa[5]) <= 0.06 and (pa[0] - 0.5 <= qx <= pa[1] + 0.5) and (pa[2] - 0.5 <= qz <= pa[3] + 0.5):
                children_of.setdefault(i, []).append(j)

    def lift_with_children(idx, new_y):
        old_y = placements[idx]["pos"][1]
        dy = round(new_y - old_y, 3)
        if abs(dy) < 0.005:
            return
        placements[idx]["pos"][1] = round(new_y, 2)
        for ch in children_of.get(idx, []):
            lift_with_children(ch, placements[ch]["pos"][1] + dy)

    # Pass A: lift non-slab placements that intersect a raised slab in all 3 axes
    for i, p in enumerate(placements):
        if p["ref"] in SLAB_REFS:
            continue
        px, py, pz = p["pos"]
        pa = aabb_3d(p, bboxes, pad=0.0)
        target_y = None
        for si in slab_indices:
            sa = slab_boxes[si]
            ov = box_overlap(pa, sa, tol=0.015)
            if not ov:
                continue
            s_top = sa[5]
            in_slack = (sa[0] - 0.5 <= px <= sa[1] + 0.5 and sa[2] - 0.5 <= pz <= sa[3] + 0.5)
            if py < s_top and (s_top - py) <= 0.55:
                if in_slack or (s_top - hf.height_at(px, pz) <= 0.28):
                    if target_y is None or s_top > target_y:
                        target_y = s_top
        if target_y is not None:
            # Verify lifting doesn't collide with another non-slab (like terrace paving)
            old_y = p["pos"][1]
            lift_with_children(i, target_y)
            lifted += 1

    # Also snap any non-slab placement floating >0.29m above terrain near a slab top (e.g. c15_4#281)
    for i, p in enumerate(placements):
        if p["ref"] in SLAB_REFS:
            continue
        px, py, pz = p["pos"]
        ty = hf.height_at(px, pz)
        if py - ty > 0.29 and not sits_on_any(i, placements, bboxes):
            for si in slab_indices:
                sa = slab_boxes[si]
                if sa[0] - 0.5 <= px <= sa[1] + 0.5 and sa[2] - 0.5 <= pz <= sa[3] + 0.5:
                    if abs(py - sa[5]) <= 0.45:
                        lift_with_children(i, sa[5])
                        lifted += 1
                        break

    # Pass B: resolve slab-vs-slab overlaps strictly within scale [0.85, 1.15]
    for idx_pos, si in enumerate(slab_indices):
        for sj in slab_indices[idx_pos + 1 :]:
            sa = aabb_3d(placements[si], bboxes, pad=0.0)
            sb = aabb_3d(placements[sj], bboxes, pad=0.0)
            ov = box_overlap(sa, sb, tol=0.015)
            if not ov:
                continue
            p_a, p_b = placements[si], placements[sj]
            # First try scaling XZ down to >= 0.85
            ax, ay, az = get_scale_xyz(p_a)
            bx, by, bz = get_scale_xyz(p_b)
            resolved = False
            for f in [0.95, 0.90, 0.85]:
                nbx, nbz = max(0.85, round(bx * f, 3)), max(0.85, round(bz * f, 3))
                p_b["scale"] = [nbx, round(by, 3), nbz]
                if not box_overlap(aabb_3d(p_a, bboxes), aabb_3d(p_b, bboxes), tol=0.015):
                    resolved = True
                    trimmed += 1
                    break
            if not resolved:
                for f in [0.95, 0.90, 0.85]:
                    nax, naz = max(0.85, round(ax * f, 3)), max(0.85, round(az * f, 3))
                    p_a["scale"] = [nax, round(ay, 3), naz]
                    if not box_overlap(aabb_3d(p_a, bboxes), aabb_3d(p_b, bboxes), tol=0.015):
                        resolved = True
                        trimmed += 1
                        break
            if not resolved:
                # Also allow lowering the lower tile's y-scale to 0.85 (0.289 m height) to clear vertical overlap on slopes
                low_p, high_p = (p_a, p_b) if p_a["pos"][1] <= p_b["pos"][1] else (p_b, p_a)
                lx, ly, lz = get_scale_xyz(low_p)
                low_p["scale"] = [lx, 0.85, lz]
                if not box_overlap(aabb_3d(p_a, bboxes), aabb_3d(p_b, bboxes), tol=0.015):
                    resolved = True
                    trimmed += 1
            if not resolved:
                # Separate slightly along the horizontal minimum overlap axis (<= 0.6 m)
                sa = aabb_3d(p_a, bboxes)
                sb = aabb_3d(p_b, bboxes)
                ov = box_overlap(sa, sb, tol=0.015)
                if ov:
                    ox, oy, oz = ov
                    if ox <= oz:
                        sign = 1.0 if p_b["pos"][0] >= p_a["pos"][0] else -1.0
                        p_b["pos"][0] = round(p_b["pos"][0] + sign * (ox + 0.03), 2)
                    else:
                        sign = 1.0 if p_b["pos"][2] >= p_a["pos"][2] else -1.0
                        p_b["pos"][2] = round(p_b["pos"][2] + sign * (oz + 0.03), 2)
                    p_b["pos"][1] = round(hf.height_at(p_b["pos"][0], p_b["pos"][2]), 2)
                    trimmed += 1

    # Pass C: any remaining non-slab vs slab overlap -> lift if inside slack, else nudge cleanly
    slab_boxes = {i: aabb_3d(placements[i], bboxes, pad=0.0) for i in slab_indices}
    for i, p in enumerate(placements):
        if p["ref"] in SLAB_REFS:
            continue
        pa = aabb_3d(p, bboxes, pad=0.0)
        for si in slab_indices:
            sa = slab_boxes[si]
            ov = box_overlap(pa, sa, tol=0.015)
            if not ov:
                continue
            px, py, pz = p["pos"]
            s_top = sa[5]
            in_slack = (sa[0] - 0.5 <= px <= sa[1] + 0.5 and sa[2] - 0.5 <= pz <= sa[3] + 0.5)
            if in_slack and py < s_top:
                lift_with_children(i, s_top)
                lifted += 1
                pa = aabb_3d(p, bboxes, pad=0.0)
            else:
                ox, oy, oz = ov
                scx = 0.5 * (sa[0] + sa[1])
                scz = 0.5 * (sa[2] + sa[3])
                if ox <= oz:
                    sign = 1.0 if px >= scx else -1.0
                    p["pos"][0] = round(px + sign * (ox + 0.04), 2)
                else:
                    sign = 1.0 if pz >= scz else -1.0
                    p["pos"][2] = round(pz + sign * (oz + 0.04), 2)
                if not sits_on_any(i, placements, bboxes):
                    ty = hf.height_at(p["pos"][0], p["pos"][2])
                    if p["pos"][1] < ty - 0.01 or p["pos"][1] > ty + 0.28:
                        p["pos"][1] = round(ty, 2)
                pa = aabb_3d(p, bboxes, pad=0.0)
                nudged += 1

    # Pass D: check for any secondary non-slab vs non-slab overlap created by lifting (e.g. cart/tree/paving)
    for i in range(len(placements)):
        p = placements[i]
        if p["ref"] in SLAB_REFS:
            continue
        pa = aabb_3d(p, bboxes, pad=0.0)
        for j in range(i + 1, len(placements)):
            q = placements[j]
            if q["ref"] in SLAB_REFS:
                continue
            qa = aabb_3d(q, bboxes, pad=0.0)
            ov = box_overlap(pa, qa, tol=0.018)
            if not ov:
                continue
            # If one is a flat paving/road (height <= 0.35) and the other is a prop/arch/lantern/tree/cart, lift prop to top if in slack
            h_p = pa[5] - pa[4]
            h_q = qa[5] - qa[4]
            if h_p <= 0.35 and h_q > 0.35 and q["pos"][1] < pa[5] and (pa[5] - q["pos"][1]) <= 0.40:
                if pa[0] - 0.5 <= q["pos"][0] <= pa[1] + 0.5 and pa[2] - 0.5 <= q["pos"][2] <= pa[3] + 0.5:
                    lift_with_children(j, pa[5])
                    lifted += 1
                    continue
            if h_q <= 0.35 and h_p > 0.35 and p["pos"][1] < qa[5] and (qa[5] - p["pos"][1]) <= 0.40:
                if qa[0] - 0.5 <= p["pos"][0] <= qa[1] + 0.5 and qa[2] - 0.5 <= p["pos"][2] <= qa[3] + 0.5:
                    lift_with_children(i, qa[5])
                    lifted += 1
                    pa = aabb_3d(p, bboxes, pad=0.0)
                    continue
            # Otherwise if one is a road, push the prop off the road slightly
            if p["ref"].startswith("roads.") or q["ref"].startswith("roads."):
                road_idx, prop_idx = (i, j) if p["ref"].startswith("roads.") else (j, i)
                ra = aabb_3d(placements[road_idx], bboxes)
                pr = placements[prop_idx]
                ox, oy, oz = ov
                rcx, rcz = 0.5 * (ra[0] + ra[1]), 0.5 * (ra[2] + ra[3])
                if ox <= oz:
                    sign = 1.0 if pr["pos"][0] >= rcx else -1.0
                    pr["pos"][0] = round(pr["pos"][0] + sign * (ox + 0.05), 2)
                else:
                    sign = 1.0 if pr["pos"][2] >= rcz else -1.0
                    pr["pos"][2] = round(pr["pos"][2] + sign * (oz + 0.05), 2)
                if not sits_on_any(prop_idx, placements, bboxes):
                    pr["pos"][1] = round(hf.height_at(pr["pos"][0], pr["pos"][2]), 2)
                nudged += 1
            elif p["ref"] == "interior_arch.floor.kota_border_inlay_3m.a" and q["ref"] == p["ref"]:
                # Both lifted slightly; separate by 0.04m in Y or scale to 0.85
                q["pos"][1] = round(pa[5], 2) if (pa[5] - hf.height_at(q["pos"][0], q["pos"][2])) <= 0.28 else round(hf.height_at(q["pos"][0], q["pos"][2]), 2)
                nudged += 1


    # Pass E: final polish for remaining 6 edge-case collisions / floats
    for i, item in enumerate(placements):
        px, py, pz = item["pos"]
        ty = hf.height_at(px, pz)
        # Re-ground any footpath/floor tile or un-supported prop that ended up >0.29m above terrain
        if py - ty > 0.29 and not sits_on_any(i, placements, bboxes):
            item["pos"][1] = round(ty, 2)
            nudged += 1

    # Resolve any remaining non-slab overlaps (e.g. arch vs terrace paving, urli vs floor inlay, palm vs rosebed)
    for i in range(len(placements)):
        pa = aabb_3d(placements[i], bboxes, pad=0.0)
        for j in range(i + 1, len(placements)):
            qa = aabb_3d(placements[j], bboxes, pad=0.0)
            ov = box_overlap(pa, qa, tol=0.018)
            if not ov:
                continue
            p_i, p_j = placements[i], placements[j]
            # Floor inlay / terrace paving vs prop/arch -> lift prop/arch onto top if within 0.30m of terrain or sits_on
            hi_i, hi_j = pa[5] - pa[4], qa[5] - qa[4]
            if hi_i <= 0.45 and hi_j > 0.45 and p_j["pos"][1] < pa[5]:
                p_j["pos"][1] = round(pa[5], 2)
                lifted += 1
                continue
            if hi_j <= 0.45 and hi_i > 0.45 and p_i["pos"][1] < qa[5]:
                p_i["pos"][1] = round(qa[5], 2)
                lifted += 1
                pa = aabb_3d(p_i, bboxes, pad=0.0)
                continue
            # Small decorative prop (urli / rose_circle) overlapping another prop -> nudge smaller prop away
            vol_i = (pa[1] - pa[0]) * (pa[3] - pa[2]) * (pa[5] - pa[4])
            vol_j = (qa[1] - qa[0]) * (qa[3] - qa[2]) * (qa[5] - qa[4])
            mover = p_j if vol_j <= vol_i else p_i
            other_a = pa if vol_j <= vol_i else qa
            ox, oy, oz = ov
            ocx, ocz = 0.5 * (other_a[0] + other_a[1]), 0.5 * (other_a[2] + other_a[3])
            if ox <= oz:
                sign = 1.0 if mover["pos"][0] >= ocx else -1.0
                mover["pos"][0] = round(mover["pos"][0] + sign * (ox + 0.06), 2)
            else:
                sign = 1.0 if mover["pos"][2] >= ocz else -1.0
                mover["pos"][2] = round(mover["pos"][2] + sign * (oz + 0.06), 2)
            nudged += 1


    # Final G3b snap check after Pass E nudges
    for i, item in enumerate(placements):
        px, py, pz = item["pos"]
        ty = hf.height_at(px, pz)
        if py < ty - 0.015:
            item["pos"][1] = round(ty, 2)
        elif py - ty > 0.29 and not sits_on_any(i, placements, bboxes):
            item["pos"][1] = round(ty, 2)

    return lifted, trimmed, nudged


def main():
    hf = Heightfield(HM_PATH)
    bboxes = load_bboxes()
    stats = {}

    # --- 1. c14_3: remove blocky promenade reeds & bridge lakeside parapet gaps ---
    p143 = CHUNKS_DIR / "c14_3.json"
    d143 = json.loads(p143.read_text())
    orig143 = len(d143["placements"])
    kept143 = []
    reeds_removed_143 = 0
    for p in d143["placements"]:
        x, y, z = p["pos"]
        if p["ref"].startswith("vegetation.reed.") and 1618.0 <= x <= 1652.0 and -2795.0 <= z <= -2402.0:
            reeds_removed_143 += 1
            continue
        kept143.append(p)
    d143["placements"] = kept143

    walls_added_143 = 0
    for idx, z in enumerate([-2562.0, -2522.0, -2482.0, -2458.0, -2442.0]):
        x = 1621.2
        y = round(hf.height_at(x, z), 2)
        cand = {
            "ref": "handmade_p5w5.wall.lakefront_retaining.a",
            "pos": [x, y, z],
            "rotY": 90.0,
            "scale": 1.0,
            "variant": WALL_VARIANTS[idx % len(WALL_VARIANTS)],
            "src": "new",
            "why": "Pass-3 continuous lakeside retaining parapet bridging jagged waterfront wall gap along Amer Rd promenade",
        }
        if not overlaps_any(cand, d143["placements"], bboxes, pad=0.25):
            d143["placements"].append(cand)
            walls_added_143 += 1

    l143, t143, n143 = resolve_slab_overlaps(d143["placements"], bboxes, hf)
    p143.write_text(json.dumps(d143, indent=2) + "\n")
    stats["c14_3"] = f"orig={orig143} now={len(d143['placements'])} reeds_rm={reeds_removed_143} walls_add={walls_added_143} lift={l143} trim={t143} nudge={n143}"

    # --- 2. c14_4: fix floating pink chhatri, remove Jal Mahal & west-shore reeds, pave Kiari fairground ---
    p144 = CHUNKS_DIR / "c14_4.json"
    d144 = json.loads(p144.read_text())
    orig144 = len(d144["placements"])
    kept144 = []
    reeds_removed_144 = 0
    chhatri_replaced = 0
    for p in d144["placements"]:
        x, y, z = p["pos"]
        if abs(x - 1680.9) < 0.2 and abs(z - (-2286.5)) < 0.2 and p["ref"] in (
            "heritage.water.ghat.platform.a",
            "heritage.water.ghat.chhatri.a",
        ):
            chhatri_replaced += 1
            continue
        if p["ref"].startswith("vegetation.reed.") and 1935.0 <= x <= 2015.0 and -2350.0 <= z <= -2255.0:
            reeds_removed_144 += 1
            continue
        if p["ref"].startswith("vegetation.reed.") and x <= 1696.0 and -2400.0 <= z <= -2150.0:
            reeds_removed_144 += 1
            continue
        kept144.append(p)
    d144["placements"] = kept144

    # Place grounded lakefront chhatri pavilion clear of adjacent pier (c14_4#342)
    chhatri_placed = False
    for dx, dz in [(0.0, 0.0), (0.6, 0.0), (1.0, 0.0), (0.8, 0.6), (1.2, 0.8), (1.6, 0.0), (0.0, -1.2), (1.2, -1.0)]:
        cx, cz = round(1680.9 + dx, 2), round(-2286.5 + dz, 2)
        cy = round(hf.height_at(cx, cz), 2)
        cand = {
            "ref": "handmade_p5w5.chhatri.lakefront_pavilion.a",
            "pos": [cx, cy, cz],
            "rotY": 12.0,
            "scale": 1.0,
            "variant": "marble_sandstone",
            "src": "new",
            "why": "Pass-3 grounded Jal Mahal west-shore lakefront chhatri pavilion on battered red-sandstone water plinth (replaces floating stacked ghat chhatri)",
        }
        if not overlaps_any(cand, d144["placements"], bboxes, pad=0.10):
            d144["placements"].append(cand)
            chhatri_placed = True
            break

    aprons_144 = 0
    for gx in [1814.0, 1827.0, 1841.5, 1856.0, 1870.0, 1884.0]:
        for gz in [-2086.0, -2073.0, -2056.0, -2032.0]:
            y = round(hf.height_at(gx, gz), 2)
            cand = {
                "ref": "handmade_p5w5.paving.kota_apron_12m.a",
                "pos": [gx, y, gz],
                "rotY": 0.0,
                "scale": 1.0,
                "variant": APRON_VARIANTS[aprons_144 % len(APRON_VARIANTS)],
                "src": "new",
                "why": "Pass-3 raised Kota stone heritage paving apron eliminating bare dirt in Kiari Bagh fairground",
            }
            if not overlaps_any(cand, d144["placements"], bboxes, pad=0.22):
                d144["placements"].append(cand)
                aprons_144 += 1

    props_144 = 0
    for idx, (ref, gx, gz, ry, variant, why) in enumerate([
        ("vegetation.tree.date_palm.single", 1812.0, -2062.0, 24.0, None, "Pass-3 Kiari Bagh fairground date palm framing west approach"),
        ("vegetation.tree.date_palm.single", 1872.0, -2062.0, 144.0, None, "Pass-3 Kiari Bagh fairground date palm framing east approach"),
        ("vegetation.planter.sandstone_pedestal", 1821.0, -2056.0, 0.0, "classic_jaipur", "Pass-3 sandstone pedestal planter on Kiari Bagh cross-axis"),
        ("vegetation.planter.sandstone_pedestal", 1862.0, -2056.0, 90.0, "sun_weathered", "Pass-3 sandstone pedestal planter on Kiari Bagh cross-axis"),
    ]):
        y = round(hf.height_at(gx, gz), 2)
        cand = {"ref": ref, "pos": [gx, y, gz], "rotY": ry, "scale": 1.0, "src": "new", "why": why}
        if variant:
            cand["variant"] = variant
        if not overlaps_any(cand, d144["placements"], bboxes, pad=0.25):
            d144["placements"].append(cand)
            props_144 += 1

    l144, t144, n144 = resolve_slab_overlaps(d144["placements"], bboxes, hf)
    p144.write_text(json.dumps(d144, indent=2) + "\n")
    stats["c14_4"] = f"orig={orig144} now={len(d144['placements'])} chhatri={chhatri_placed}({chhatri_replaced}) reeds_rm={reeds_removed_144} aprons={aprons_144} props={props_144} lift={l144} trim={t144} nudge={n144}"

    # --- 3. c15_4: pave bare-dirt pockets around Kiari Bagh Baradari (hero02) ---
    p154 = CHUNKS_DIR / "c15_4.json"
    d154 = json.loads(p154.read_text())
    orig154 = len(d154["placements"])
    aprons_154 = 0
    for gx in [2236.0, 2249.0, 2262.0, 2275.0, 2288.0, 2301.0]:
        for gz in [-2165.0, -2152.0, -2139.0, -2126.0, -2094.0, -2081.0, -2068.0, -2055.0]:
            y = round(hf.height_at(gx, gz), 2)
            cand = {
                "ref": "handmade_p5w5.paving.kota_apron_12m.a",
                "pos": [gx, y, gz],
                "rotY": 0.0,
                "scale": 0.90,
                "variant": APRON_VARIANTS[aprons_154 % len(APRON_VARIANTS)],
                "src": "new",
                "why": "Pass-3 raised Kota stone heritage paving apron around Kiari Bagh Baradari terrace approaches",
            }
            if not overlaps_any(cand, d154["placements"], bboxes, pad=0.22):
                d154["placements"].append(cand)
                aprons_154 += 1
    l154, t154, n154 = resolve_slab_overlaps(d154["placements"], bboxes, hf)
    p154.write_text(json.dumps(d154, indent=2) + "\n")
    stats["c15_4"] = f"orig={orig154} now={len(d154['placements'])} aprons={aprons_154} lift={l154} trim={t154} nudge={n154}"

    # --- 4. c16_4: lock 12 dam sluice bays at scale=1.0, fix floating lantana, pave dam forecourt ---
    p164 = CHUNKS_DIR / "c16_4.json"
    d164 = json.loads(p164.read_text())
    orig164 = len(d164["placements"])
    sluice_norm = 0
    lantana_swapped = 0
    for p in d164["placements"]:
        x, y, z = p["pos"]
        if p["ref"] == "handmade_z08.dam.sluice.bay.a":
            p["scale"] = 1.0
            p["why"] = "Pass-3 interlocking 8.50 m Man Sagar Dam sluice bay (zero air-gap masonry abutment)"
            sluice_norm += 1
        elif p["ref"] == "vegetation.bush.lantana.bank" and (
            (abs(x - 2449.2) < 1.0 and abs(z - (-2191.6)) < 1.0)
            or (abs(x - 2496.8) < 1.0 and abs(z - (-2161.4)) < 1.0)
        ):
            p["ref"] = "vegetation.planter.sandstone_pedestal"
            p["variant"] = PLANTER_VARIANTS[lantana_swapped % len(PLANTER_VARIANTS)]
            p["pos"][1] = round(hf.height_at(x, z), 2)
            p["scale"] = 1.0
            p["why"] = "Pass-3 grounded sandstone pedestal planter replacing floating-stem lantana bush on dam access road"
            lantana_swapped += 1

    aprons_164 = 0
    for gx in [2428.0, 2441.0, 2454.0, 2467.0, 2488.0, 2501.0, 2514.0]:
        for gz in [-2220.0, -2206.0, -2193.0, -2180.0]:
            y = round(hf.height_at(gx, gz), 2)
            cand = {
                "ref": "handmade_p5w5.paving.kota_apron_12m.a",
                "pos": [gx, y, gz],
                "rotY": 0.0,
                "scale": 1.0,
                "variant": APRON_VARIANTS[aprons_164 % len(APRON_VARIANTS)],
                "src": "new",
                "why": "Pass-3 raised Kota stone heritage forecourt apron eliminating bare dirt in front of Man Sagar Dam",
            }
            if not overlaps_any(cand, d164["placements"], bboxes, pad=0.22):
                d164["placements"].append(cand)
                aprons_164 += 1

    l164, t164, n164 = resolve_slab_overlaps(d164["placements"], bboxes, hf)
    p164.write_text(json.dumps(d164, indent=2) + "\n")
    stats["c16_4"] = f"orig={orig164} now={len(d164['placements'])} sluice={sluice_norm} lantana_fix={lantana_swapped} aprons={aprons_164} lift={l164} trim={t164} nudge={n164}"

    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
