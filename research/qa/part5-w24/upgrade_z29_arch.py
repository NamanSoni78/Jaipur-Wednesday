#!/usr/bin/env python3
"""
Pass 6 Architectural Upgrade for handmade_z29 building recipes.
Enriches under-detailed buildings with 3D Jaipur craft details on all 4 facades:
  - Corner sandstone pilasters & mid-floor cornice string courses
  - Projecting chhajja sunshades, window sills, and warm night-emissive panes
  - Bazaar shop awnings, fascia boards, and recessed shutter pilasters
  - Rooftop parapet crenellations, corner finials, mumty stairheads & water tanks
  - Industrial godown/mill structural pilasters, loading canopies & clerestory glow
Strictly stays inside each recipe's bbox and PART1-OBJECT-SPEC triangle budgets.
"""
import json
import os
import glob

CAT_DIR = "public/assets/objects/catalog/handmade_z29"

BUDGETS = {
    "default": (350, 140, 60),
    "detail": (1200, 450, 180),
    "hero": (3000, 1000, 350),
}

def tri_count(parts):
    t = 0
    for p in parts:
        op = p.get("op", "box")
        if op == "box":
            t += 12
        elif op in ("cyl", "cone"):
            segs = p.get("segs", 8)
            t += segs * 4 if op == "cyl" else segs * 2
        elif op == "sphere":
            segs = p.get("segs", 8)
            t += segs * segs * 2
        else:
            t += 12
    return t

def get_class(d):
    for t in d.get("tags", []):
        if t.startswith("class:"):
            return t.split(":")[1]
    return "default"

def clamp_box(size, pos, bbox, mat):
    bx, by, bz = bbox
    hx, hz = bx / 2.0 - 0.02, bz / 2.0 - 0.02
    sx, sy, sz = size
    px, py, pz = pos
    # Clamp extents inside bbox
    x0 = max(-hx, px - sx / 2.0)
    x1 = min(hx, px + sx / 2.0)
    y0 = max(0.0, py - sy / 2.0)
    y1 = min(by - 0.02, py + sy / 2.0)
    z0 = max(-hz, pz - sz / 2.0)
    z1 = min(hz, pz + sz / 2.0)
    if x1 - x0 < 0.04 or y1 - y0 < 0.04 or z1 - z0 < 0.04:
        return None
    return {
        "op": "box",
        "size": [round(x1 - x0, 3), round(y1 - y0, 3), round(z1 - z0, 3)],
        "pos": [round((x0 + x1) / 2.0, 3), round((y0 + y1) / 2.0, 3), round((z0 + z1) / 2.0, 3)],
        "mat": mat,
    }

def find_main_body(parts):
    """Find the largest box (the primary building mass) to anchor facade reliefs."""
    best = None
    best_vol = 0
    for p in parts:
        if p.get("op") == "box" and "size" in p and "pos" in p:
            sx, sy, sz = p["size"]
            vol = sx * sy * sz
            if vol > best_vol and sy > 1.8:
                best_vol = vol
                best = p
    return best

def upgrade_recipe(path):
    with open(path) as f:
        d = json.load(f)
    rid = d["id"]
    cls = get_class(d)
    b0, b1, b2 = BUDGETS[cls]
    if cls == "hero":
        return False, 0

    cur_tris = tri_count(d["parts"])
    headroom_boxes = (b0 - 24 - cur_tris) // 12
    if headroom_boxes < 4:
        return False, 0

    body = find_main_body(d["parts"])
    if not body:
        return False, 0

    bbox = d["bbox"]
    bsx, bsy, bsz = body["size"]
    bpx, bpy, bpz = body["pos"]
    y_bot = bpy - bsy / 2.0
    y_top = bpy + bsy / 2.0
    x_min, x_max = bpx - bsx / 2.0, bpx + bsx / 2.0
    z_min, z_max = bpz - bsz / 2.0, bpz + bsz / 2.0

    mats = d.get("materials", [])
    n_mats = len(mats)
    # Identify trim mat (usually 1), plinth/stone mat (last or 5 or 1), emissive window mat
    trim_mat = 1 if n_mats > 1 else 0
    accent_mat = 2 if n_mats > 2 else trim_mat
    em_mat = None
    for i, m in enumerate(mats):
        if m.get("emissive"):
            em_mat = i
            break
    if em_mat is None:
        # Add a warm Jaipur interior window emissive material + extend variants
        em_mat = len(mats)
        mats.append({
            "color": "#ffd28a",
            "roughness": 0.35,
            "metalness": 0.1,
            "emissive": "#ffae42",
            "emissiveIntensity": 1.15,
        })
        for v in d.get("variants", []):
            if "partColors" in v:
                v["partColors"].append("#ffd28a")

    additions = []
    def add_box(size, pos, mat):
        b = clamp_box(size, pos, bbox, mat)
        if b is not None:
            additions.append(b)

    is_industrial = any(k in rid for k in ("godown", "paper_mill", "dye_vat", "workshop", "craft_room"))
    is_bazaar = any(k in rid for k in ("bazaar", "shop", "arcade", "emporium", "kiosk"))
    is_haveli_res = any(k in rid for k in ("haveli", "bungalow", "mohalla", "rowhouse", "townhouse"))

    # 1. Corner vertical sandstone pilasters (4 corners, full body height)
    pw = min(0.32, bsx * 0.08)
    for sx in (-1, 1):
        for sz in (-1, 1):
            px = bpx + sx * (bsx / 2.0 + 0.02)
            pz = bpz + sz * (bsz / 2.0 + 0.02)
            add_box([pw, bsy, pw], [px, bpy, pz], trim_mat)

    # 2. Mid-floor cornice bands & roofline chhajja drip ledge on all 4 sides
    if bsy > 5.5:
        mid_y = y_bot + bsy * 0.5
        add_box([bsx + 0.24, 0.20, 0.16], [bpx, mid_y, z_max + 0.06], trim_mat)
        add_box([bsx + 0.24, 0.20, 0.16], [bpx, mid_y, z_min - 0.06], trim_mat)
        add_box([0.16, 0.20, bsz + 0.24], [x_max + 0.06, mid_y, bpz], trim_mat)
        add_box([0.16, 0.20, bsz + 0.24], [x_min - 0.06, mid_y, bpz], trim_mat)

    # Roofline projecting chhajja overhang
    add_box([bsx + 0.36, 0.16, 0.28], [bpx, y_top - 0.12, z_max + 0.10], trim_mat)
    add_box([bsx + 0.36, 0.16, 0.28], [bpx, y_top - 0.12, z_min - 0.10], trim_mat)
    add_box([0.28, 0.16, bsz + 0.36], [x_max + 0.10, y_top - 0.12, bpz], trim_mat)
    add_box([0.28, 0.16, bsz + 0.36], [x_min - 0.10, y_top - 0.12, bpz], trim_mat)

    # 3. Side & rear facade windows + chhajja sunshades (eliminates blank side walls!)
    n_floors = max(1, min(3, int(round(bsy / 3.2))))
    for fl in range(n_floors):
        wy = y_bot + 1.65 + fl * (bsy / n_floors)
        if wy > y_top - 0.7:
            continue
        # Left & right side windows (2 per side if long enough, else 1)
        z_offsets = [-bsz * 0.24, bsz * 0.24] if bsz >= 6.5 else [0.0]
        for zo in z_offsets:
            for side in (-1, 1):
                wx = bpx + side * (bsx / 2.0 + 0.04)
                add_box([0.10, 1.05, 0.95], [wx, wy, bpz + zo], em_mat)
                # Chhajja sunshade above side window
                add_box([0.32, 0.10, 1.25], [wx + side * 0.08, wy + 0.62, bpz + zo], trim_mat)
                # Sill below
                add_box([0.18, 0.10, 1.10], [wx + side * 0.03, wy - 0.58, bpz + zo], trim_mat)

        # Back facade windows (z_min)
        x_offsets = [-bsx * 0.24, bsx * 0.24] if bsx >= 6.5 else [0.0]
        for xo in x_offsets:
            add_box([0.95, 1.05, 0.10], [bpx + xo, wy, z_min - 0.04], em_mat)
            add_box([1.20, 0.10, 0.28], [bpx + xo, wy + 0.62, z_min - 0.10], trim_mat)

    # 4. Typology-specific signature Jaipur details
    if is_bazaar:
        # Projecting ground-floor shop awning + fascia signboard beam on front (z_max)
        aw_y = min(y_bot + 3.05, y_top - 0.55)
        add_box([bsx * 0.88, 0.14, 0.85], [bpx, aw_y, z_max + 0.38], accent_mat)
        add_box([bsx * 0.82, 0.42, 0.14], [bpx, aw_y + 0.34, z_max + 0.08], trim_mat)
        # Warm glowing shopfront lintel strip under awning
        add_box([bsx * 0.68, 0.18, 0.12], [bpx, aw_y - 0.18, z_max + 0.06], em_mat)

    if is_haveli_res:
        # Central projecting jharokha / balcony on upper floor (front z_max)
        if bsy > 5.0:
            jy = y_bot + bsy * 0.68
            jw = min(2.4, bsx * 0.38)
            add_box([jw, 0.18, 0.65], [bpx, jy - 0.72, z_max + 0.28], trim_mat)
            add_box([jw + 0.2, 0.14, 0.72], [bpx, jy + 0.78, z_max + 0.30], trim_mat)
            # Twin jharokha flanking mullions + glowing center lattice
            add_box([0.16, 1.45, 0.45], [bpx - jw * 0.44, jy, z_max + 0.20], trim_mat)
            add_box([0.16, 1.45, 0.45], [bpx + jw * 0.44, jy, z_max + 0.20], trim_mat)
            add_box([jw * 0.68, 1.15, 0.12], [bpx, jy, z_max + 0.36], em_mat)
        # Rooftop parapet corner finials (4 decorative kangura piers)
        if y_top + 0.65 < bbox[1]:
            for sx in (-1, 1):
                for sz in (-1, 1):
                    add_box([0.38, 0.55, 0.38], [bpx + sx * (bsx * 0.46), y_top + 0.30, bpz + sz * (bsz * 0.46)], trim_mat)

    if is_industrial:
        # Industrial structural buttresses along long walls + clerestory night-glow band + loading canopy
        bay_n = 3 if bsx >= 8.0 else 2
        for bi in range(bay_n):
            bx_pos = x_min + (bi + 0.5) * (bsx / bay_n)
            add_box([0.28, bsy * 0.92, 0.26], [bx_pos, bpy, z_max + 0.10], trim_mat)
            add_box([0.28, bsy * 0.92, 0.26], [bx_pos, bpy, z_min - 0.10], trim_mat)
            # Clerestory warm night windows high up
            add_box([min(1.6, bsx / bay_n * 0.55), 0.52, 0.12], [bx_pos, y_top - 0.68, z_max + 0.05], em_mat)
            add_box([min(1.6, bsx / bay_n * 0.55), 0.52, 0.12], [bx_pos, y_top - 0.68, z_min - 0.05], em_mat)
        # Front loading bay canopy
        can_y = min(y_bot + 3.2, y_top - 0.6)
        add_box([bsx * 0.55, 0.16, 1.1], [bpx, can_y, z_max + 0.48], accent_mat)

    # Fit additions within exact triangle budget
    kept = []
    cur = cur_tris
    for b in additions:
        if cur + 12 <= b0 - 12:
            kept.append(b)
            cur += 12
    if not kept:
        return False, 0

    d["parts"].extend(kept)
    # Rebuild lod1 to preserve up to 94% of lod1 budget (including new pilasters, awnings & emissives!)
    l1_cap = int(b1 * 0.95)
    new_lod1 = []
    l1_tris = 0
    for p in d["parts"]:
        pt = tri_count([p])
        if l1_tris + pt <= l1_cap:
            new_lod1.append(p)
            l1_tris += pt
    d["lod1"] = new_lod1

    # Rebuild lod2 within 94% of lod2 budget
    l2_cap = int(b2 * 0.95)
    new_lod2 = []
    l2_tris = 0
    for p in d["parts"]:
        pt = tri_count([p])
        if l2_tris + pt <= l2_cap:
            new_lod2.append(p)
            l2_tris += pt
    d["lod2"] = new_lod2

    with open(path, "w") as f:
        json.dump(d, f, separators=(",", ":"))
    return True, len(kept)

def main():
    upgraded = 0
    total_added = 0
    for path in sorted(glob.glob(os.path.join(CAT_DIR, "*.json"))):
        ok, n = upgrade_recipe(path)
        if ok:
            upgraded += 1
            total_added += n
            print(f"  UPGRADED {os.path.basename(path)}: +{n} 3D architectural parts")
    print(f"\nTotal upgraded recipes: {upgraded}, total 3D parts added: {total_added}")

if __name__ == "__main__":
    main()
