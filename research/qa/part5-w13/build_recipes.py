#!/usr/bin/env python3
"""Build handmade_p5w13 recipes and fix handmade_z18 Goods Shed & rail ballast."""
import json
from pathlib import Path

ROOT = Path("/tmp/jw_w13")
P5_DIR = ROOT / "public/assets/objects/catalog/handmade_p5w13"
Z18_DIR = ROOT / "public/assets/objects/catalog/handmade_z18"


def write_recipe(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def fix_z18_recipes():
    # 1. Fix Goods Shed floating roof gap (walls end at y=5.80, roof was at y=6.75 -> drop 0.95m)
    gs_path = Z18_DIR / "handmade_z18.rail.goods_shed_nwr.a.json"
    with open(gs_path) as f:
        gs = json.load(f)
    for part in gs.get("parts", []):
        y = part.get("pos", [0, 0, 0])[1]
        if y >= 6.4:
            part["pos"][1] = round(y - 0.95, 3)
    gs["bbox"] = [22.82, 6.86, 14.621]
    write_recipe(gs_path, gs)

    # 2. Upgrade track_ballast_10m.{a,b} to crushed granite ballast
    for suffix in ("a", "b"):
        tb_path = Z18_DIR / f"handmade_z18.rail.track_ballast_10m.{suffix}.json"
        with open(tb_path) as f:
            tb = json.load(f)
        for m in tb.get("materials", []):
            tex = m.get("tex", "")
            if "sand" in tex or "dirt" in tex or "gravel" in tex or "earth" in tex or "concrete" in tex:
                m["tex"] = "theme/stone_granite_grey_rough"
                m["color"] = "#8a857e"
                m["roughness"] = 0.94
        write_recipe(tb_path, tb)


def build_p5w13_recipes():
    P5_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Yard High-Mast Floodlight Tower (18m)
    write_recipe(P5_DIR / "handmade_p5w13.rail.floodlight_tower.a.json", {
        "id": "handmade_p5w13.rail.floodlight_tower.a",
        "label": "NWR Yard 18m High-Mast Floodlight Tower",
        "category": "handmade_p5w13",
        "tags": ["z18", "rail", "light", "tower", "industrial", "class:infra"],
        "bbox": [2.2, 18.4, 2.2],
        "materials": [
            {"tex": "theme/concrete_precast_weathered", "color": "#9a968e", "roughness": 0.90, "metalness": 0.04},
            {"tex": "theme/metal_ss_brushed_scratched", "color": "#aeb6be", "roughness": 0.45, "metalness": 0.72},
            {"tex": "theme/plaster_lime_white_fresh", "color": "#fff4d6", "roughness": 0.15, "metalness": 0.0, "emissive": "#ffd88a", "emissiveIntensity": 2.4}
        ],
        "variants": [{"name": "Galvanized Yard Mast", "partColors": [None, None, None]}],
        "parts": [
            {"op": "box", "size": [1.4, 0.9, 1.4], "pos": [0.0, 0.45, 0.0], "mat": 0},
            {"op": "cyl", "size": [0.22, 0.34, 9.0], "pos": [0.0, 5.4, 0.0], "mat": 1},
            {"op": "cyl", "size": [0.14, 0.22, 8.2], "pos": [0.0, 14.0, 0.0], "mat": 1},
            {"op": "box", "size": [2.2, 0.14, 0.45], "pos": [0.0, 18.0, 0.0], "mat": 1},
            {"op": "box", "size": [2.0, 0.28, 0.24], "pos": [0.0, 18.22, 0.12], "mat": 2},
            {"op": "box", "size": [2.0, 0.28, 0.24], "pos": [0.0, 18.22, -0.12], "mat": 2}
        ],
        "anchors": {
            "lightEmit": [0.0, 18.1, 0.0],
            "ground": [0.0, 0.0, 0.0]
        }
    })

    # 2. Precast RCC Railway Yard Boundary Wall (12m)
    write_recipe(P5_DIR / "handmade_p5w13.rail.yard_wall_12m.a.json", {
        "id": "handmade_p5w13.rail.yard_wall_12m.a",
        "label": "NWR Precast RCC Yard Boundary Wall 12m",
        "category": "handmade_p5w13",
        "tags": ["z18", "rail", "wall", "boundary", "class:wall"],
        "bbox": [12.0, 2.55, 0.45],
        "materials": [
            {"tex": "theme/concrete_precast_weathered", "color": "#b4aea4", "roughness": 0.92, "metalness": 0.03},
            {"tex": "theme/plaster_ochre_faded", "color": "#d8be8f", "roughness": 0.88, "metalness": 0.02}
        ],
        "variants": [{"name": "NWR Precast Concrete", "partColors": [None, None]}],
        "parts": [
            {"op": "box", "size": [12.0, 0.55, 0.45], "pos": [0.0, 0.275, 0.0], "mat": 0},
            {"op": "box", "size": [12.0, 1.80, 0.24], "pos": [0.0, 1.45, 0.0], "mat": 1},
            {"op": "box", "size": [0.42, 2.55, 0.42], "pos": [-5.8, 1.275, 0.0], "mat": 0},
            {"op": "box", "size": [0.42, 2.55, 0.42], "pos": [0.0, 1.275, 0.0], "mat": 0},
            {"op": "box", "size": [0.42, 2.55, 0.42], "pos": [5.8, 1.275, 0.0], "mat": 0}
        ],
        "anchors": {"ground": [0.0, 0.0, 0.0]}
    })

    # 3. Crushed-Granite Rail Ballast Pad (10m)
    write_recipe(P5_DIR / "handmade_p5w13.rail.ballast_pad_10m.a.json", {
        "id": "handmade_p5w13.rail.ballast_pad_10m.a",
        "label": "Crushed Granite Rail Ballast Pad 10m",
        "category": "handmade_p5w13",
        "tags": ["z18", "rail", "ground", "ballast", "class:ground"],
        "bbox": [4.8, 0.28, 10.0],
        "materials": [
            {"tex": "theme/stone_granite_grey_rough", "color": "#87827b", "roughness": 0.95, "metalness": 0.02},
            {"tex": "theme/concrete_precast_weathered", "color": "#9b968e", "roughness": 0.92, "metalness": 0.02}
        ],
        "variants": [{"name": "Crushed Granite", "partColors": [None, None]}],
        "parts": [
            {"op": "box", "size": [4.8, 0.16, 10.0], "pos": [0.0, 0.08, 0.0], "mat": 0},
            {"op": "box", "size": [3.6, 0.12, 10.0], "pos": [0.0, 0.22, 0.0], "mat": 1}
        ],
        "anchors": {"ground": [0.0, 0.0, 0.0]}
    })

    # 4. Science Park Entrance Arch
    write_recipe(P5_DIR / "handmade_p5w13.science.gate_arch.a.json", {
        "id": "handmade_p5w13.science.gate_arch.a",
        "label": "Regional Science Centre & Science Park Entrance Arch",
        "category": "handmade_p5w13",
        "tags": ["z18", "science", "gate", "arch", "hero", "class:hero"],
        "bbox": [11.6, 6.4, 2.2],
        "materials": [
            {"tex": "theme/stone_kota_green_polished", "color": "#7b827b", "roughness": 0.65, "metalness": 0.05},
            {"tex": "theme/plaster_jaipur_pink_fresh", "color": "#d58672", "roughness": 0.82, "metalness": 0.04},
            {"tex": "theme/metal_gi_corrugated_blue", "color": "#2f5f9e", "roughness": 0.42, "metalness": 0.55},
            {"tex": "theme/plaster_lime_white_fresh", "color": "#fff5dc", "roughness": 0.2, "metalness": 0.0, "emissive": "#ffcf73", "emissiveIntensity": 1.6}
        ],
        "variants": [{"name": "Science Park Pink-Blue Arch", "partColors": [None, None, None, None]}],
        "parts": [
            {"op": "box", "size": [2.0, 0.6, 2.2], "pos": [-4.8, 0.3, 0.0], "mat": 0},
            {"op": "box", "size": [2.0, 0.6, 2.2], "pos": [4.8, 0.3, 0.0], "mat": 0},
            {"op": "box", "size": [1.5, 5.2, 1.5], "pos": [-4.8, 3.2, 0.0], "mat": 1},
            {"op": "box", "size": [1.5, 5.2, 1.5], "pos": [4.8, 3.2, 0.0], "mat": 1},
            {"op": "box", "size": [11.6, 1.1, 1.8], "pos": [0.0, 5.85, 0.0], "mat": 2},
            {"op": "box", "size": [8.6, 0.55, 1.9], "pos": [0.0, 5.85, 0.0], "mat": 3}
        ],
        "anchors": {"lightEmit": [0.0, 5.8, 0.0], "ground": [0.0, 0.0, 0.0]}
    })

    # 5. Kota Stone Courtyard Plaza 10x10m
    write_recipe(P5_DIR / "handmade_p5w13.civic.kota_plaza_10x10.a.json", {
        "id": "handmade_p5w13.civic.kota_plaza_10x10.a",
        "label": "Kota Stone Courtyard & Campus Plaza 10x10m",
        "category": "handmade_p5w13",
        "tags": ["z18", "civic", "plaza", "ground", "kota", "class:ground"],
        "bbox": [10.0, 0.22, 10.0],
        "materials": [
            {"tex": "theme/stone_kota_green_polished", "color": "#7b847d", "roughness": 0.68, "metalness": 0.05},
            {"tex": "theme/stone_sandstone_red_raw", "color": "#b8745c", "roughness": 0.85, "metalness": 0.03}
        ],
        "variants": [{"name": "Kota Green-Grey & Sandstone Border", "partColors": [None, None]}],
        "parts": [
            {"op": "box", "size": [10.0, 0.14, 10.0], "pos": [0.0, 0.07, 0.0], "mat": 1},
            {"op": "box", "size": [9.2, 0.08, 9.2], "pos": [0.0, 0.18, 0.0], "mat": 0}
        ],
        "anchors": {"ground": [0.0, 0.0, 0.0]}
    })

    # 6. Interlocking Paver Street Apron 10x4m
    write_recipe(P5_DIR / "handmade_p5w13.street.paver_apron_10x4.a.json", {
        "id": "handmade_p5w13.street.paver_apron_10x4.a",
        "label": "Interlocking Concrete Paver Apron 10x4m",
        "category": "handmade_p5w13",
        "tags": ["z18", "street", "paver", "ground", "class:ground"],
        "bbox": [10.0, 0.18, 4.0],
        "materials": [
            {"tex": "theme/ground_paver_interlock", "color": "#a2958b", "roughness": 0.86, "metalness": 0.02},
            {"tex": "theme/concrete_precast_weathered", "color": "#bab4aa", "roughness": 0.90, "metalness": 0.02}
        ],
        "variants": [{"name": "Interlocking Paver", "partColors": [None, None]}],
        "parts": [
            {"op": "box", "size": [10.0, 0.10, 4.0], "pos": [0.0, 0.05, 0.0], "mat": 1},
            {"op": "box", "size": [9.8, 0.08, 3.8], "pos": [0.0, 0.14, 0.0], "mat": 0}
        ],
        "anchors": {"ground": [0.0, 0.0, 0.0]}
    })

    # 7. Sikar Road / Jhotwara Overhead Highway Sign Gantry
    write_recipe(P5w13_PATH := P5_DIR / "handmade_p5w13.street.sikar_sign_gantry.a.json", {
        "id": "handmade_p5w13.street.sikar_sign_gantry.a",
        "label": "Sikar Road / Jhotwara Overhead Highway Sign Gantry",
        "category": "handmade_p5w13",
        "tags": ["z18", "street", "gantry", "signage", "highway", "class:infra"],
        "bbox": [13.2, 6.8, 1.4],
        "materials": [
            {"tex": "theme/metal_ss_brushed_scratched", "color": "#aeb6be", "roughness": 0.45, "metalness": 0.70},
            {"tex": "theme/plaster_teal_fresh", "color": "#1a6b42", "roughness": 0.35, "metalness": 0.10},
            {"tex": "theme/plaster_lime_white_fresh", "color": "#f6f8f5", "roughness": 0.25, "metalness": 0.0, "emissive": "#d9ffe8", "emissiveIntensity": 0.75}
        ],
        "variants": [{"name": "NH Highway Green Gantry", "partColors": [None, None, None]}],
        "parts": [
            {"op": "cyl", "size": [0.22, 0.28, 6.4], "pos": [-6.2, 3.2, 0.0], "mat": 0},
            {"op": "cyl", "size": [0.22, 0.28, 6.4], "pos": [6.2, 3.2, 0.0], "mat": 0},
            {"op": "box", "size": [13.2, 0.36, 0.36], "pos": [0.0, 6.2, 0.0], "mat": 0},
            {"op": "box", "size": [8.4, 1.65, 0.14], "pos": [0.0, 5.95, 0.24], "mat": 1},
            {"op": "box", "size": [7.8, 1.25, 0.06], "pos": [0.0, 5.95, 0.33], "mat": 2}
        ],
        "anchors": {"lightEmit": [0.0, 6.0, 0.4], "ground": [0.0, 0.0, 0.0]}
    })

    # 8. Jaipur Pink-Sandstone Compound Wall (8m)
    write_recipe(P5_DIR / "handmade_p5w13.wall.compound_stone_8m.a.json", {
        "id": "handmade_p5w13.wall.compound_stone_8m.a",
        "label": "Jaipur Pink-Plaster & Sandstone Compound Wall 8m",
        "category": "handmade_p5w13",
        "tags": ["z18", "wall", "compound", "sandstone", "class:wall"],
        "bbox": [8.0, 2.25, 0.44],
        "materials": [
            {"tex": "theme/stone_sandstone_red_raw", "color": "#b46d58", "roughness": 0.86, "metalness": 0.04},
            {"tex": "theme/plaster_jaipur_pink_fresh", "color": "#d68d79", "roughness": 0.84, "metalness": 0.03},
            {"tex": "theme/stone_kota_green_polished", "color": "#7b827b", "roughness": 0.65, "metalness": 0.05}
        ],
        "variants": [
            {"name": "Jaipur Terracotta Pink", "partColors": [None, None, None]},
            {"name": "Civil Lines Cream", "partColors": [None, "#ead8b8", None]}
        ],
        "parts": [
            {"op": "box", "size": [8.0, 0.55, 0.44], "pos": [0.0, 0.275, 0.0], "mat": 0},
            {"op": "box", "size": [8.0, 1.45, 0.26], "pos": [0.0, 1.275, 0.0], "mat": 1},
            {"op": "box", "size": [8.0, 0.14, 0.34], "pos": [0.0, 2.07, 0.0], "mat": 2},
            {"op": "box", "size": [0.44, 2.25, 0.44], "pos": [-3.78, 1.125, 0.0], "mat": 0},
            {"op": "box", "size": [0.44, 2.25, 0.44], "pos": [3.78, 1.125, 0.0], "mat": 0}
        ],
        "anchors": {"ground": [0.0, 0.0, 0.0]}
    })


if __name__ == "__main__":
    fix_z18_recipes()
    build_p5w13_recipes()
    print("Recipes written successfully.")
