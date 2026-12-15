#!/usr/bin/env python3
"""Generate V2 quality upgrade recipes for handmade_p5w21:
- Short 5.6m slope-following asphalt decks (eliminates disconnected road squares on hills)
- Expanded sidewalk_paver_10m aliases (.d..f)
- Wide 6x8m urban forecourt/verge paver aprons (.a..f) (eliminates barren grey dirt beside highways)
- Illuminated civic plaza totem signboard
"""
import json
from pathlib import Path

REPO = Path("/tmp/p5w21")
CAT_DIR = REPO / "public/assets/objects/catalog/handmade_p5w21"
CAT_DIR.mkdir(parents=True, exist_ok=True)


def make_recipe(rid, label, bbox, materials, parts, variants=None, tags=None, lod1=None, lod2=None):
    rec = {
        "v": 1,
        "id": rid,
        "category": "handmade_p5w21",
        "label": label,
        "bbox": bbox,
        "origin": "ground_center",
        "tags": tags or ["class:default", "p5w21"],
        "materials": materials,
        "parts": parts,
        "lod1": lod1 if lod1 is not None else parts[: max(1, min(4, len(parts)))],
        "lod2": lod2 if lod2 is not None else parts[:1],
        "variants": variants or [
            {"name": "default", "partColors": [None] * len(materials)},
            {"name": "weathered", "partColors": [None] * len(materials)},
        ],
    }
    out = CAT_DIR / f"{rid}.json"
    with open(out, "w") as f:
        json.dump(rec, f, indent=2)
    return out


def main():
    T = lambda name: f"handmade_p5w21/{name}"
    count = 0

    # 1. Extra sidewalk_paver_10m aliases (.d..f)
    for sfx in ("d", "e", "f"):
        make_recipe(
            f"handmade_p5w21.paving.sidewalk_paver_10m.{sfx}",
            f"Jaipur Interlocking Paver Footpath Apron 10m ({sfx.upper()})",
            [2.6, 0.019, 10.0],
            [
                {"name": "paver", "color": "#aba49a", "roughness": 0.86, "metalness": 0.02, "tex": T("paver_interlock_a"), "uvScale": [1.5, 5.0]},
                {"name": "kerb_band", "color": "#b86852", "roughness": 0.84, "metalness": 0.0},
            ],
            [
                {"op": "box", "mat": 0, "pos": [0, 0.0085, 0], "size": [2.6, 0.017, 10.0]},
                {"op": "box", "mat": 1, "pos": [-1.15, 0.0175, 0], "size": [0.28, 0.003, 10.0]},
            ],
            variants=[
                {"name": "grey_terracotta", "partColors": ["#aba49a", "#b86852"]},
                {"name": "warm_sand", "partColors": ["#bfb29e", "#c47a58"]},
            ],
        )
        count += 1

    # 2. Short 5.6m slope-following asphalt bridges (.a..h for 5m, .a..d for 7m & 14m)
    for width, tag_w, label in [
        (14.0, "14m", "4-lane Ajmer Road"),
        (7.0, "7m", "2-lane arterial"),
        (5.0, "5m", "1-lane service"),
    ]:
        mats = [
            {"name": "asphalt", "color": "#383b40", "roughness": 0.88, "metalness": 0.04, "tex": T("asphalt_jaipur_a"), "uvScale": [2.0, 1.2]},
            {"name": "stripe_white", "color": "#e4e0d4", "roughness": 0.72, "metalness": 0.0},
            {"name": "stripe_yellow", "color": "#dfb038", "roughness": 0.72, "metalness": 0.0},
        ]
        parts = [
            {"op": "box", "mat": 0, "pos": [0, 0.008, 0], "size": [width, 0.016, 5.6]},
        ]
        if width >= 7.0:
            parts.append({"op": "box", "mat": 1, "pos": [0, 0.0175, 0], "size": [0.16, 0.003, 2.6]})
            parts.append({"op": "box", "mat": 2, "pos": [-(width / 2 - 0.35), 0.0175, 0], "size": [0.14, 0.003, 5.4]})
            parts.append({"op": "box", "mat": 2, "pos": [(width / 2 - 0.35), 0.0175, 0], "size": [0.14, 0.003, 5.4]})
        else:
            parts.append({"op": "box", "mat": 1, "pos": [0, 0.0175, 0], "size": [0.12, 0.003, 2.2]})
        if width >= 14.0:
            parts.append({"op": "box", "mat": 1, "pos": [-3.5, 0.0175, 0], "size": [0.14, 0.003, 2.6]})
            parts.append({"op": "box", "mat": 1, "pos": [3.5, 0.0175, 0], "size": [0.14, 0.003, 2.6]})
        suffixes = ("a", "b", "c", "d", "e", "f", "g", "h") if tag_w == "5m" else ("a", "b", "c", "d")
        for sfx in suffixes:
            make_recipe(
                f"handmade_p5w21.paving.asphalt_short_{tag_w}.{sfx}",
                f"Short Slope-Following Asphalt Deck ({label} {sfx.upper()})",
                [width, 0.019, 5.6],
                mats,
                parts,
                variants=[
                    {"name": "fresh", "partColors": ["#34373c", "#e8e4d8", "#e6b43a"]},
                    {"name": "worn", "partColors": ["#44464a", "#c8c2b4", "#c49c42"]},
                    {"name": "dusty", "partColors": ["#524e48", "#c0b8a8", "#b8964a"]},
                ],
            )
            count += 1

    # 3. Wide 6x8m urban forecourt & highway verge paver apron (.a..f)
    for sfx in ("a", "b", "c", "d", "e", "f"):
        make_recipe(
            f"handmade_p5w21.paving.urban_apron_8m.{sfx}",
            f"Jaipur Interlocking Urban Forecourt Apron 6x8m ({sfx.upper()})",
            [6.0, 0.019, 8.0],
            [
                {"name": "paver", "color": "#aba49a", "roughness": 0.86, "metalness": 0.02, "tex": T("paver_interlock_a"), "uvScale": [3.0, 4.0]},
                {"name": "sandstone_trim", "color": "#c47e62", "roughness": 0.84, "metalness": 0.0, "tex": T("sandstone_jaipur_a"), "uvScale": [3.0, 0.5]},
            ],
            [
                {"op": "box", "mat": 0, "pos": [0, 0.0085, 0], "size": [6.0, 0.017, 8.0]},
                {"op": "box", "mat": 1, "pos": [-2.85, 0.0175, 0], "size": [0.3, 0.003, 8.0]},
                {"op": "box", "mat": 1, "pos": [2.85, 0.0175, 0], "size": [0.3, 0.003, 8.0]},
            ],
            variants=[
                {"name": "terracotta_paver", "partColors": ["#aba49a", "#c47e62"]},
                {"name": "warm_kota", "partColors": ["#9aa09a", "#c88668"]},
            ],
        )
        count += 1

    # 4. Illuminated Civic Plaza Totem Signboard
    make_recipe(
        "handmade_p5w21.light.plaza_totem_sign.a",
        "Jaipur Civic Plaza Illuminated Totem Signboard",
        [1.6, 3.2, 0.45],
        [
            {"name": "sandstone_base", "color": "#c88668", "roughness": 0.84, "metalness": 0.0, "tex": T("sandstone_jaipur_a"), "uvScale": [1.0, 1.0]},
            {"name": "steel_frame", "color": "#2f353d", "roughness": 0.45, "metalness": 0.78},
            {"name": "glow_panel", "color": "#fff2cc", "roughness": 0.25, "metalness": 0.05, "tex": T("shop_sign_glow_a"), "emissive": "#ffbe55", "emissiveIntensity": 2.4},
        ],
        [
            {"op": "box", "mat": 0, "pos": [0, 0.35, 0], "size": [1.6, 0.7, 0.45]},
            {"op": "box", "mat": 1, "pos": [0, 1.9, 0], "size": [1.45, 2.45, 0.26]},
            {"op": "box", "mat": 2, "pos": [0, 2.0, 0.14], "size": [1.28, 2.05, 0.04]},
            {"op": "box", "mat": 2, "pos": [0, 2.0, -0.14], "size": [1.28, 2.05, 0.04]},
            {"op": "box", "mat": 0, "pos": [0, 3.14, 0], "size": [1.56, 0.12, 0.38]},
        ],
        variants=[
            {"name": "science_park", "partColors": ["#c88668", "#2f353d", "#fff2cc"]},
            {"name": "park_heritage", "partColors": ["#b87458", "#2b3830", "#ffe6a8"]},
        ],
    )
    count += 1
    print(f"Generated {count} V2 handmade_p5w21 recipes.")


if __name__ == "__main__":
    main()
