#!/usr/bin/env python3
"""
Pass-7 Craft & Realism Overhaul for z13 (Sikar Road Bazaar):
1. Rebuild handmade_p5w9.street.sidewalk_neem_planter with REAL branching wood trunks
   (vegetation/bark_kikar_a) + 36 double-sided curved alpha-cutout leafy frond cards
   (vegetation/neem_leaves_cutout, alphaTest=0.42) and 3 Jaipur seasonal bloom variants
   (neem, gulmohar, amaltas).
2. Upgrade ALL 16 non-hero handmade_z13 buildings with:
   - Authentic Jaipur rooftop skyline: black Sintex water tank on brick piers,
     staircase mumty headroom, satellite DTH dish, and split-AC condenser box
   - Ground-floor dressed sandstone plinth course (0.44 m)
   - 3D side-wall projecting chajja sunshades (eliminating flat bare sides)
   All strictly clamped inside original W/D footprint (0 G3a overlaps) and <= 1200 tris.
3. Author 3 new neighborhood & plaza-filling recipes in handmade_p5w9:
   - handmade_p5w9.park.jaipur_garden_pavilion (10x5.4x10 m lush lawn + chhatri + benches)
   - handmade_p5w9.street.jaipur_temple_chabutra (4.2x5.2x4.2 m roadside shrine + saffron flag)
   - handmade_p5w9.street.parking_bay_shade (6.4x3.2x3.2 m shaded scooter/auto bay)
"""
import glob
import json
import math
import os
import random

REPO = "/working_dir/c_b311ba7dcaecc080/Jaipur-Wednesday"
P5_CAT = os.path.join(REPO, "public/assets/objects/catalog/handmade_p5w9")
Z13_CAT = os.path.join(REPO, "public/assets/objects/catalog/handmade_z13")


def add_material(recipe, mat_def):
    mats = recipe["materials"]
    idx = len(mats)
    mats.append(mat_def)
    for v in recipe.get("variants", []):
        pc = v.get("partColors")
        if isinstance(pc, list):
            while len(pc) < len(mats):
                pc.append(None)
    return idx


def est_tris(parts):
    """Conservative triangle estimate matching objects_qa."""
    total = 0
    for p in parts:
        op = p.get("op")
        mult = 2 if p.get("mirror") else 1
        if op == "box":
            t = 12
        elif op == "cyl":
            s = int(p.get("segs", 12))
            t = 4 * s
        elif op == "cone":
            s = int(p.get("segs", 12))
            t = 2 * s
        elif op == "sphere":
            s = int(p.get("segs", 10))
            t = 2 * s * max(4, s // 2)
        elif op == "raw":
            t = len(p.get("indices", [])) // 3
        else:
            t = 24
        total += t * mult
    return total


def build_raw_foliage_cards(rng, center_y, radius_xz, height_y, count, mat_id, max_xz=1.24, min_y=1.8, max_y=5.32):
    """Build organic double-sided curved leaf frond cards (op: raw) clamped strictly inside bbox."""
    positions = []
    normals = []
    uvs = []
    indices = []
    v_off = 0

    for i in range(count):
        t = (i + 0.5) / count
        phi = math.acos(1.0 - 1.50 * t)
        theta = i * 2.3999632 + rng.uniform(-0.22, 0.22)
        r = radius_xz * (0.32 + 0.62 * math.sin(phi)) * rng.uniform(0.78, 0.96)
        cx = r * math.cos(theta)
        cz = r * math.sin(theta)
        cy = center_y + (math.cos(phi) * 0.45 + 0.20) * height_y + rng.uniform(-0.14, 0.14)

        cw = rng.uniform(0.72, 1.05)
        ch = rng.uniform(0.66, 0.96)

        yaw = theta + rng.uniform(-0.85, 0.85)
        pitch = rng.uniform(-0.50, 0.50)
        cyaw, syaw = math.cos(yaw), math.sin(yaw)
        cp, sp = math.cos(pitch), math.sin(pitch)

        ux, uy, uz = -syaw, 0.0, cyaw
        vx, vy, vz = cyaw * sp, cp, syaw * sp
        nx, ny, nz = cyaw * cp, -sp, syaw * cp

        hw, hh = cw * 0.5, ch * 0.5
        raw_quad = [
            (cx - hw * ux - hh * vx, cy - hw * uy - hh * vy, cz - hw * uz - hh * vz, 0.0, 0.0),
            (cx + hw * ux - hh * vx, cy + hw * uy - hh * vy, cz + hw * uz - hh * vz, 1.0, 0.0),
            (cx + hw * ux + hh * vx, cy + hw * uy + hh * vy, cz + hw * uz + hh * vz, 1.0, 1.0),
            (cx - hw * ux + hh * vx, cy - hw * uy + hh * vy, cz - hw * uz + hh * vz, 0.0, 1.0),
        ]
        quad = [
            (
                max(-max_xz, min(max_xz, px)),
                max(min_y, min(max_y, py)),
                max(-max_xz, min(max_xz, pz)),
                u,
                v,
            )
            for px, py, pz, u, v in raw_quad
        ]

        fnx, fny, fnz = nx * 0.55, max(0.45, ny * 0.55 + 0.65), nz * 0.55
        flen = math.sqrt(fnx * fnx + fny * fny + fnz * fnz) or 1.0
        fnx, fny, fnz = fnx / flen, fny / flen, fnz / flen

        for px, py, pz, u, v in quad:
            positions.extend([round(px, 4), round(py, 4), round(pz, 4)])
            normals.extend([round(fnx, 4), round(fny, 4), round(fnz, 4)])
            uvs.extend([u, v])
        indices.extend([v_off, v_off + 1, v_off + 2, v_off, v_off + 2, v_off + 3])
        v_off += 4

        for px, py, pz, u, v in quad:
            bx = max(-max_xz, min(max_xz, px + nx * 0.004))
            by = max(min_y, min(max_y, py + ny * 0.004))
            bz = max(-max_xz, min(max_xz, pz + nz * 0.004))
            positions.extend([round(bx, 4), round(by, 4), round(bz, 4)])
            normals.extend([round(-fnx, 4), round(max(0.35, fny), 4), round(-fnz, 4)])
            uvs.extend([u, v])
        indices.extend([v_off, v_off + 2, v_off + 1, v_off, v_off + 3, v_off + 2])
        v_off += 4

    return {
        "op": "raw",
        "mat": mat_id,
        "positions": positions,
        "normals": normals,
        "uvs": uvs,
        "indices": indices,
    }


def rebuild_organic_sidewalk_tree():
    """Replace cartoon-sphere sidewalk_neem_planter with photorealistic alpha-cutout leafy tree."""
    foliage_raw = build_raw_foliage_cards(random.Random(7009), center_y=3.20, radius_xz=0.96, height_y=1.65, count=36, mat_id=3)
    foliage_lod1 = build_raw_foliage_cards(random.Random(7010), center_y=3.25, radius_xz=0.94, height_y=1.60, count=14, mat_id=3)

    recipe = {
        "id": "handmade_p5w9.street.sidewalk_neem_planter",
        "label": "Jaipur Organic Sidewalk Shade Tree in Sandstone Planter",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "vegetation", "tree", "planter", "jaipur", "sidewalk", "z13", "class:detail"],
        "bbox": [2.6, 5.4, 2.6],
        "materials": [
            {"color": "#b85d4b", "roughness": 0.88, "metalness": 0.0, "tex": "handmade_p5w9/jaipur_plinth_stone_a"},
            {"color": "#4b3828", "roughness": 0.96, "metalness": 0.0},
            {"color": "#dfd2c2", "roughness": 0.92, "metalness": 0.0, "tex": "vegetation/bark_kikar_a"},
            {"color": "#e8ffe4", "roughness": 0.78, "metalness": 0.0, "tex": "vegetation/neem_leaves_cutout", "alphaTest": 0.42},
            {"color": "#efe2cf", "roughness": 0.82, "metalness": 0.0},
        ],
        "variants": [
            {"name": "neem", "partColors": [None, None, None, "#e6ffe0", None]},
            {"name": "gulmohar", "partColors": [None, None, None, "#ff7846", None]},
            {"name": "amaltas", "partColors": [None, None, None, "#ffe258", None]},
        ],
        "parts": [
            {"op": "cyl", "mat": 0, "pos": [0, 0.24, 0], "size": [0.82, 0.88, 0.48], "segs": 8},
            {"op": "cyl", "mat": 4, "pos": [0, 0.49, 0], "size": [0.86, 0.86, 0.06], "segs": 8},
            {"op": "cyl", "mat": 1, "pos": [0, 0.46, 0], "size": [0.74, 0.74, 0.05], "segs": 8},
            # Tapered bark trunk + upper bend
            {"op": "cyl", "mat": 2, "pos": [0, 1.25, 0], "size": [0.14, 0.21, 1.70], "segs": 7},
            {"op": "cyl", "mat": 2, "pos": [0.04, 2.35, -0.02], "size": [0.09, 0.14, 0.85], "segs": 6, "rot": [0.06, 0, -0.08]},
            # 4 diverging primary boughs
            {"op": "cyl", "mat": 2, "pos": [0.32, 2.95, 0.20], "size": [0.04, 0.08, 1.10], "segs": 5, "rot": [0.42, 0.4, -0.52]},
            {"op": "cyl", "mat": 2, "pos": [-0.30, 3.05, 0.24], "size": [0.04, 0.08, 1.05], "segs": 5, "rot": [0.46, -0.3, 0.48]},
            {"op": "cyl", "mat": 2, "pos": [-0.22, 2.98, -0.32], "size": [0.04, 0.075, 1.08], "segs": 5, "rot": [-0.48, 0.2, 0.40]},
            {"op": "cyl", "mat": 2, "pos": [0.26, 3.12, -0.26], "size": [0.04, 0.075, 1.02], "segs": 5, "rot": [-0.44, -0.3, -0.45]},
            # 36 double-sided alpha-cutout leafy frond cards
            foliage_raw,
        ],
        "lod1": [
            {"op": "cyl", "mat": 0, "pos": [0, 0.24, 0], "size": [0.82, 0.88, 0.48], "segs": 6},
            {"op": "cyl", "mat": 2, "pos": [0, 1.55, 0], "size": [0.11, 0.20, 2.30], "segs": 5},
            foliage_lod1,
        ],
        "lod2": [
            {"op": "cyl", "mat": 2, "pos": [0, 1.50, 0], "size": [0.12, 0.20, 2.40], "segs": 4},
            {"op": "box", "mat": 3, "pos": [0, 3.50, 0], "size": [2.0, 2.0, 2.0]},
        ],
        "notes": "Pass-7 photorealistic alpha-cutout organic Jaipur sidewalk shade tree in dressed sandstone planter.",
    }
    out = os.path.join(P5_CAT, "handmade_p5w9.street.sidewalk_neem_planter.json")
    with open(out, "w") as f:
        json.dump(recipe, f, separators=(",", ":"))
    print("Rebuilt handmade_p5w9.street.sidewalk_neem_planter (est LOD0 tris:", est_tris(recipe["parts"]), ")")


def upgrade_z13_buildings_skyline_and_sides():
    """Add Jaipur rooftop skyline clutter (Sintex water tank, mumty, DTH dish, AC unit)
    + ground stone plinth + 3D side-wall chajjas to all 16 non-hero handmade_z13 buildings,
    strictly respecting <= 1200 tris and original W/D footprint."""
    upgraded = 0
    for path in sorted(glob.glob(os.path.join(Z13_CAT, "handmade_z13.*.json"))):
        fname = os.path.basename(path)
        if ".hero." in fname or ".street." in fname or ".bazaar.sign_" in fname:
            continue
        with open(path) as f:
            rec = json.load(f)
        if "bazaar." not in fname and "mohalla." not in fname:
            continue

        W, H, D = rec["bbox"]
        if H < 3.2 or W < 3.5 or D < 3.5:
            continue
        if "Pass-7 skyline" in rec.get("notes", ""):
            continue

        # Ensure class:detail is tagged so 1200-tri budget applies
        tags = rec.setdefault("tags", [])
        if "class:detail" not in tags and "class:hero" not in tags:
            tags.append("class:detail")

        m_tank = add_material(rec, {"color": "#1d2228", "roughness": 0.45, "metalness": 0.08})
        m_mumty = add_material(rec, {"color": "#eadac4", "roughness": 0.86, "metalness": 0.0})
        m_trim = add_material(rec, {"color": "#c96f58", "roughness": 0.84, "metalness": 0.0})
        m_metal = add_material(rec, {"color": "#d8dee4", "roughness": 0.42, "metalness": 0.35})
        m_plinth = add_material(rec, {"color": "#8e7b6a", "roughness": 0.90, "metalness": 0.0, "tex": "handmade_p5w9/jaipur_plinth_stone_a"})

        parts = rec["parts"]
        cur_tris = est_tris(parts)
        budget_left = 1140 - cur_tris

        roof_y = round(H - 0.10, 3)
        max_top = H

        # 1. Ground-floor dressed stone plinth base strip (12 tris)
        if budget_left >= 12:
            parts.append({"op": "box", "mat": m_plinth, "pos": [0, 0.22, 0], "size": [round(W - 0.04, 3), 0.44, round(D - 0.04, 3)]})
            budget_left -= 12

        # 2. Rooftop Sintex black water tank on brick pier (12 + 32 = 44 tris)
        if budget_left >= 44:
            tx = round(-W * 0.28, 3)
            tz = round(-D * 0.24, 3)
            parts.append({"op": "box", "mat": m_trim, "pos": [tx, round(roof_y + 0.15, 3), tz], "size": [0.95, 0.30, 0.95]})
            parts.append({"op": "cyl", "mat": m_tank, "pos": [tx, round(roof_y + 0.82, 3), tz], "size": [0.44, 0.46, 1.05], "segs": 8})
            budget_left -= 44
            max_top = max(max_top, roof_y + 1.38)

        # 3. Rooftop staircase mumty headroom (24 tris)
        if budget_left >= 24 and W >= 5.5 and D >= 5.0 and H >= 6.0:
            mx = round(W * 0.22, 3)
            mz = round(-D * 0.20, 3)
            mw = round(min(2.4, W * 0.28), 3)
            md = round(min(2.2, D * 0.28), 3)
            parts.append({"op": "box", "mat": m_mumty, "pos": [mx, round(roof_y + 0.95, 3), mz], "size": [mw, 1.90, md]})
            parts.append({"op": "box", "mat": m_trim, "pos": [mx, round(roof_y + 1.94, 3), mz], "size": [round(mw + 0.16, 3), 0.12, round(md + 0.16, 3)]})
            budget_left -= 24
            max_top = max(max_top, roof_y + 2.02)

        # 4. Rooftop DTH satellite dish + mast (12 + 24 = 36 tris)
        if budget_left >= 36:
            dx = round(W * 0.32, 3)
            dz = round(D * 0.28, 3)
            parts.append({"op": "box", "mat": m_metal, "pos": [dx, round(roof_y + 0.45, 3), dz], "size": [0.06, 0.90, 0.06]})
            parts.append({"op": "cyl", "mat": m_metal, "pos": [round(dx - 0.08, 3), round(roof_y + 0.88, 3), dz], "size": [0.36, 0.08, 0.16], "segs": 6, "rot": [0.55, 0.4, 0.7]})
            budget_left -= 36
            max_top = max(max_top, roof_y + 1.15)

        # 5. Split-AC outdoor condenser box on upper wall (12 tris)
        if budget_left >= 12:
            ac_y = round(min(H - 1.2, 4.1), 3)
            parts.append({"op": "box", "mat": m_metal, "pos": [round(W * 0.5 - 0.18, 3), ac_y, round(D * 0.20, 3)], "size": [0.30, 0.52, 0.72]})
            budget_left -= 12

        # 6. 3D projecting side-wall chajja sunshades (24 tris per floor)
        floors = max(1, int(H // 3.2))
        for fl in range(1, floors + 1):
            if budget_left < 24:
                break
            cy = round(fl * 3.15 - 0.45, 3)
            if cy > H - 0.65:
                continue
            for sx in (-1, 1):
                wx = round(sx * (W * 0.5 - 0.10), 3)
                parts.append({"op": "box", "mat": m_trim, "pos": [wx, cy, 0], "size": [0.18, 0.12, round(D * 0.78, 3)]})
            budget_left -= 24

        rec["bbox"] = [W, round(max(H, max_top + 0.06), 3), D]
        rec["notes"] = (rec.get("notes", "") + " | Pass-7 skyline (Sintex tank, mumty, DTH dish, AC, side chajjas, stone plinth).").strip(" |")
        with open(path, "w") as f:
            json.dump(rec, f, separators=(",", ":"))
        upgraded += 1

    print(f"Upgraded {upgraded} handmade_z13 building recipes with Jaipur rooftop skyline & 3D side-wall depth.")


def create_new_plaza_and_park_recipes():
    """Author 3 high-craft Jaipur neighborhood park, roadside temple & shaded parking bay recipes."""

    # 1. Jaipur Neighborhood Garden Pavilion (10 x 5.4 x 10 m)
    garden = {
        "id": "handmade_p5w9.park.jaipur_garden_pavilion",
        "label": "Vidyadhar Nagar Jaipur Garden Chhatri & Lush Lawn Bed",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "park", "garden", "chhatri", "plaza", "jaipur", "emissive", "z13", "class:detail"],
        "bbox": [10.0, 5.4, 10.0],
        "materials": [
            {"color": "#b85d4b", "roughness": 0.88, "metalness": 0.0, "tex": "handmade_p5w9/jaipur_plinth_stone_a"},
            {"color": "#3d7a36", "roughness": 0.94, "metalness": 0.0},
            {"color": "#ffffff", "roughness": 0.86, "metalness": 0.0, "tex": "handmade_p5w9/bougainvillea_hedge_a"},
            {"color": "#d47c64", "roughness": 0.82, "metalness": 0.0},
            {"color": "#f3eae0", "roughness": 0.55, "metalness": 0.02},
            {"color": "#6e4226", "roughness": 0.78, "metalness": 0.0},
            {"color": "#262a30", "roughness": 0.52, "metalness": 0.65},
            {"color": "#ffdd99", "roughness": 0.25, "metalness": 0.0, "emissive": "#ffaa44", "emissiveIntensity": 2.4},
        ],
        "variants": [
            {"name": "bougainvillea", "partColors": [None, "#3d7a36", None, "#d47c64", None, None, None, None]},
            {"name": "marigold_park", "partColors": [None, "#45843b", None, "#c96a52", None, None, None, None]},
        ],
        "parts": [
            {"op": "box", "mat": 0, "pos": [0, 0.16, 0], "size": [9.8, 0.32, 9.8]},
            {"op": "box", "mat": 1, "pos": [0, 0.34, 0], "size": [9.2, 0.08, 9.2]},
            # 4 corner flowering bougainvillea beds
            {"op": "box", "mat": 2, "pos": [-3.4, 0.65, -3.4], "size": [2.0, 0.62, 2.0]},
            {"op": "box", "mat": 2, "pos": [3.4, 0.65, -3.4], "size": [2.0, 0.62, 2.0]},
            {"op": "box", "mat": 2, "pos": [-3.4, 0.65, 3.4], "size": [2.0, 0.62, 2.0]},
            {"op": "box", "mat": 2, "pos": [3.4, 0.65, 3.4], "size": [2.0, 0.62, 2.0]},
            # Central octagonal Rajasthani garden chhatri plinth
            {"op": "cyl", "mat": 4, "pos": [0, 0.52, 0], "size": [2.35, 2.50, 0.36], "segs": 8},
            # 6 slender sandstone columns
            {"op": "cyl", "mat": 3, "pos": [1.85, 1.85, 0], "size": [0.11, 0.13, 2.30], "segs": 8},
            {"op": "cyl", "mat": 3, "pos": [-1.85, 1.85, 0], "size": [0.11, 0.13, 2.30], "segs": 8},
            {"op": "cyl", "mat": 3, "pos": [0.92, 1.85, 1.60], "size": [0.11, 0.13, 2.30], "segs": 8},
            {"op": "cyl", "mat": 3, "pos": [-0.92, 1.85, 1.60], "size": [0.11, 0.13, 2.30], "segs": 8},
            {"op": "cyl", "mat": 3, "pos": [0.92, 1.85, -1.60], "size": [0.11, 0.13, 2.30], "segs": 8},
            {"op": "cyl", "mat": 3, "pos": [-0.92, 1.85, -1.60], "size": [0.11, 0.13, 2.30], "segs": 8},
            # Chhatri chajja eave + drum + dome + kalash finial
            {"op": "cyl", "mat": 4, "pos": [0, 3.12, 0], "size": [2.25, 2.65, 0.26], "segs": 8},
            {"op": "cyl", "mat": 3, "pos": [0, 3.40, 0], "size": [1.85, 2.00, 0.34], "segs": 8},
            {"op": "sphere", "mat": 4, "pos": [0, 3.72, 0], "size": [1.45], "segs": 10},
            {"op": "cone", "mat": 7, "pos": [0, 5.18, 0], "size": [0.14, 0.34], "segs": 8},
            # Hanging warm glowing pavilion lantern
            {"op": "cyl", "mat": 7, "pos": [0, 2.75, 0], "size": [0.16, 0.12, 0.32], "segs": 6},
            # 2 teak-and-iron park benches along lawn edges
            {"op": "box", "mat": 5, "pos": [0, 0.78, 3.65], "size": [1.85, 0.09, 0.48]},
            {"op": "box", "mat": 5, "pos": [0, 1.12, 3.88], "size": [1.85, 0.36, 0.08]},
            {"op": "box", "mat": 6, "pos": [-0.75, 0.56, 3.65], "size": [0.08, 0.44, 0.46]},
            {"op": "box", "mat": 6, "pos": [0.75, 0.56, 3.65], "size": [0.08, 0.44, 0.46]},
            {"op": "box", "mat": 5, "pos": [0, 0.78, -3.65], "size": [1.85, 0.09, 0.48]},
            {"op": "box", "mat": 5, "pos": [0, 1.12, -3.88], "size": [1.85, 0.36, 0.08]},
            {"op": "box", "mat": 6, "pos": [-0.75, 0.56, -3.65], "size": [0.08, 0.44, 0.46]},
            {"op": "box", "mat": 6, "pos": [0.75, 0.56, -3.65], "size": [0.08, 0.44, 0.46]},
        ],
        "lod1": [
            {"op": "box", "mat": 0, "pos": [0, 0.16, 0], "size": [9.8, 0.32, 9.8]},
            {"op": "box", "mat": 1, "pos": [0, 0.34, 0], "size": [9.2, 0.08, 9.2]},
            {"op": "cyl", "mat": 3, "pos": [0, 1.80, 0], "size": [1.8, 2.0, 2.8], "segs": 6},
            {"op": "sphere", "mat": 4, "pos": [0, 3.72, 0], "size": [1.45], "segs": 8},
        ],
        "lod2": [
            {"op": "box", "mat": 1, "pos": [0, 0.25, 0], "size": [9.6, 0.5, 9.6]},
            {"op": "box", "mat": 4, "pos": [0, 2.4, 0], "size": [3.4, 4.2, 3.4]},
        ],
        "notes": "Pass-7 Jaipur neighborhood garden pavilion with lawn, flowering bougainvillea beds, chhatri gazebo, and park benches.",
    }
    with open(os.path.join(P5_CAT, "handmade_p5w9.park.jaipur_garden_pavilion.json"), "w") as f:
        json.dump(garden, f, separators=(",", ":"))

    # 2. Roadside Jaipur Temple Chabutra Shrine (4.2 x 5.2 x 4.2 m)
    shrine = {
        "id": "handmade_p5w9.street.jaipur_temple_chabutra",
        "label": "Jaipur Roadside Marble & Sandstone Temple Chabutra",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "temple", "shrine", "chabutra", "jaipur", "bazaar", "emissive", "z13", "class:detail"],
        "bbox": [4.2, 5.2, 4.2],
        "materials": [
            {"color": "#b85d4b", "roughness": 0.86, "metalness": 0.0, "tex": "handmade_p5w9/jaipur_plinth_stone_a"},
            {"color": "#f7f1e8", "roughness": 0.45, "metalness": 0.02},
            {"color": "#e07a52", "roughness": 0.72, "metalness": 0.05},
            {"color": "#ff6a14", "roughness": 0.65, "metalness": 0.0},
            {"color": "#e6b84c", "roughness": 0.30, "metalness": 0.85},
            {"color": "#ffcf6e", "roughness": 0.20, "metalness": 0.0, "emissive": "#ff8822", "emissiveIntensity": 2.8},
        ],
        "variants": [
            {"name": "hanuman_saffron", "partColors": [None, None, "#e07a52", "#ff6a14", None, None]},
            {"name": "shiva_marble", "partColors": [None, None, "#f3e7d8", "#ff4522", None, None]},
        ],
        "parts": [
            {"op": "box", "mat": 0, "pos": [0, 0.22, 0], "size": [4.0, 0.44, 4.0]},
            {"op": "box", "mat": 1, "pos": [0, 0.54, 0], "size": [3.2, 0.20, 3.2]},
            {"op": "box", "mat": 1, "pos": [0, 1.50, -0.78], "size": [2.1, 1.75, 0.24]},
            {"op": "box", "mat": 1, "pos": [-0.94, 1.50, 0], "size": [0.24, 1.75, 1.80]},
            {"op": "box", "mat": 1, "pos": [0.94, 1.50, 0], "size": [0.24, 1.75, 1.80]},
            {"op": "box", "mat": 5, "pos": [0, 1.15, -0.45], "size": [0.55, 0.65, 0.30]},
            {"op": "box", "mat": 2, "pos": [0, 2.52, 0], "size": [2.4, 0.28, 2.4]},
            {"op": "box", "mat": 2, "pos": [0, 2.95, 0], "size": [1.85, 0.62, 1.85]},
            {"op": "box", "mat": 2, "pos": [0, 3.50, 0], "size": [1.25, 0.52, 1.25]},
            {"op": "cyl", "mat": 2, "pos": [0, 4.02, 0], "size": [0.24, 0.58, 0.55], "segs": 8},
            {"op": "cone", "mat": 4, "pos": [0, 4.46, 0], "size": [0.14, 0.38], "segs": 8},
            {"op": "cyl", "mat": 4, "pos": [0.06, 4.78, 0], "size": [0.02, 0.02, 0.62], "segs": 6},
            {"op": "box", "mat": 3, "pos": [0.36, 4.92, 0], "size": [0.58, 0.28, 0.03]},
        ],
        "lod1": [
            {"op": "box", "mat": 0, "pos": [0, 0.25, 0], "size": [4.0, 0.5, 4.0]},
            {"op": "box", "mat": 1, "pos": [0, 1.45, 0], "size": [2.1, 1.9, 1.9]},
            {"op": "cyl", "mat": 2, "pos": [0, 3.35, 0], "size": [0.25, 1.1, 1.9], "segs": 6},
        ],
        "lod2": [
            {"op": "box", "mat": 1, "pos": [0, 1.8, 0], "size": [2.4, 3.6, 2.4]},
        ],
        "notes": "Pass-7 authentic Jaipur roadside temple chabutra shrine with stepped shikhara, brass kalash, saffron flag, and warm evening diya glow.",
    }
    with open(os.path.join(P5_CAT, "handmade_p5w9.street.jaipur_temple_chabutra.json"), "w") as f:
        json.dump(shrine, f, separators=(",", ":"))

    # 3. Shaded Bazaar Two-Wheeler / Auto Parking Bay (6.4 x 3.2 x 3.2 m)
    bay = {
        "id": "handmade_p5w9.street.parking_bay_shade",
        "label": "Sikar Road Shaded Auto & Scooter Stand Canopy",
        "category": "handmade_p5w9",
        "tags": ["handmade_p5w9", "street", "canopy", "parking", "bazaar", "jaipur", "emissive", "z13", "class:detail"],
        "bbox": [6.4, 3.2, 3.2],
        "materials": [
            {"color": "#2f3640", "roughness": 0.45, "metalness": 0.72},
            {"color": "#2b5c8a", "roughness": 0.58, "metalness": 0.35},
            {"color": "#ffffff", "roughness": 0.55, "metalness": 0.0, "tex": "handmade_p5w9/bazaar_sign_strip_a"},
            {"color": "#fff8e8", "roughness": 0.20, "metalness": 0.0, "emissive": "#ffeed2", "emissiveIntensity": 2.4},
            {"color": "#b85d4b", "roughness": 0.88, "metalness": 0.0, "tex": "handmade_p5w9/jaipur_plinth_stone_a"},
        ],
        "variants": [
            {"name": "blue_sheet", "partColors": [None, "#2b5c8a", None, None, None]},
            {"name": "emerald_sheet", "partColors": [None, "#266b4e", None, None, None]},
            {"name": "terracotta_sheet", "partColors": [None, "#a84434", None, None, None]},
        ],
        "parts": [
            {"op": "box", "mat": 4, "pos": [0, 0.12, -1.35], "size": [6.2, 0.24, 0.32]},
            {"op": "cyl", "mat": 0, "pos": [-2.9, 1.40, -1.25], "size": [0.06, 0.07, 2.80], "segs": 6},
            {"op": "cyl", "mat": 0, "pos": [0.0, 1.40, -1.25], "size": [0.06, 0.07, 2.80], "segs": 6},
            {"op": "cyl", "mat": 0, "pos": [2.9, 1.40, -1.25], "size": [0.06, 0.07, 2.80], "segs": 6},
            {"op": "cyl", "mat": 0, "pos": [-2.9, 1.48, 1.25], "size": [0.06, 0.07, 2.96], "segs": 6},
            {"op": "cyl", "mat": 0, "pos": [0.0, 1.48, 1.25], "size": [0.06, 0.07, 2.96], "segs": 6},
            {"op": "cyl", "mat": 0, "pos": [2.9, 1.48, 1.25], "size": [0.06, 0.07, 2.96], "segs": 6},
            {"op": "box", "mat": 1, "pos": [0, 2.94, 0], "size": [6.3, 0.12, 3.05], "rot": [-0.06, 0, 0]},
            {"op": "box", "mat": 2, "pos": [0, 3.02, 1.48], "size": [6.25, 0.34, 0.08]},
            {"op": "box", "mat": 3, "pos": [-1.4, 2.82, 0.45], "size": [1.5, 0.06, 0.08]},
            {"op": "box", "mat": 3, "pos": [1.4, 2.82, 0.45], "size": [1.5, 0.06, 0.08]},
        ],
        "lod1": [
            {"op": "box", "mat": 1, "pos": [0, 2.94, 0], "size": [6.3, 0.16, 3.05]},
            {"op": "box", "mat": 0, "pos": [-2.9, 1.45, 0], "size": [0.14, 2.9, 2.5]},
            {"op": "box", "mat": 0, "pos": [2.9, 1.45, 0], "size": [0.14, 2.9, 2.5]},
        ],
        "lod2": [
            {"op": "box", "mat": 1, "pos": [0, 2.9, 0], "size": [6.3, 0.3, 3.0]},
        ],
        "notes": "Pass-7 shaded bazaar auto & two-wheeler parking stand canopy with LED night tube lights.",
    }
    with open(os.path.join(P5_CAT, "handmade_p5w9.street.parking_bay_shade.json"), "w") as f:
        json.dump(bay, f, separators=(",", ":"))

    print("Created 3 new plaza/park/shrine recipes in handmade_p5w9.")


if __name__ == "__main__":
    rebuild_organic_sidewalk_tree()
    upgrade_z13_buildings_skyline_and_sides()
    create_new_plaza_and_park_recipes()
