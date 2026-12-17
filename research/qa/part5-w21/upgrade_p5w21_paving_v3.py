#!/usr/bin/env python3
"""V3 Paving Recipe Upgrade for handmade_p5w21:
- Gives asphalt_short_{5m,7m,14m}, sidewalk_paver_10m, and kota_plaza_12m a
  0.26m-0.48m solid downward skirt (top at +0.012m, bottom at -0.25m) so road
  and sidewalk slabs NEVER show floating air gaps on slopes.
- Adds .e/.f/.g/.h variants for asphalt_short_7m and asphalt_short_14m so all
  three road widths have 8 distinct catalog refs (zero G6a warnings with 0/180
  exact road alignment).
- Re-syncs public/assets/objects/index.json for the added handmade_p5w21 refs.
"""
import json
from pathlib import Path

REPO = Path("/tmp/p5w21")
CAT_DIR = REPO / "public/assets/objects/catalog/handmade_p5w21"
IDX_FILE = REPO / "public/assets/objects/index.json"


def make_asphalt_recipe(oid: str, width: float, length: float, lane_mode: str, var_letter: str) -> dict:
    # Top sits at +0.014m, bottom skirt extends down to -0.266m (thickness 0.48m)
    thick = 0.48
    top_y = 0.014
    box_cy = top_y - thick * 0.5  # -0.226
    parts = [
        {"op": "box", "mat": 0, "pos": [0.0, round(box_cy, 4), 0.0], "size": [width, thick, length]},
    ]
    if lane_mode == "4l":
        # Double yellow center divider + white edge lines
        parts.append({"op": "box", "mat": 2, "pos": [-0.14, top_y + 0.002, 0.0], "size": [0.10, 0.004, length]})
        parts.append({"op": "box", "mat": 2, "pos": [0.14, top_y + 0.002, 0.0], "size": [0.10, 0.004, length]})
        parts.append({"op": "box", "mat": 1, "pos": [-(width * 0.5 - 0.48), top_y + 0.002, 0.0], "size": [0.12, 0.004, length]})
        parts.append({"op": "box", "mat": 1, "pos": [(width * 0.5 - 0.48), top_y + 0.002, 0.0], "size": [0.12, 0.004, length]})
    elif lane_mode == "2l":
        # White center dash + subtle worn shoulder edge
        parts.append({"op": "box", "mat": 1, "pos": [0.0, top_y + 0.002, 0.0], "size": [0.12, 0.004, min(2.4, length * 0.45)]})
        parts.append({"op": "box", "mat": 1, "pos": [-(width * 0.5 - 0.22), top_y + 0.002, 0.0], "size": [0.09, 0.004, length]})
        parts.append({"op": "box", "mat": 1, "pos": [(width * 0.5 - 0.22), top_y + 0.002, 0.0], "size": [0.09, 0.004, length]})
    else:
        # 1-lane / service road: subtle center dash
        parts.append({"op": "box", "mat": 1, "pos": [0.0, top_y + 0.002, 0.0], "size": [0.10, 0.004, min(2.0, length * 0.4)]})

    lod2 = [{"op": "box", "mat": 0, "pos": [0.0, round(box_cy, 4), 0.0], "size": [width, thick, length]}]
    label_map = {
        "4l": f"Continuous Skirted Asphalt Deck 4-Lane ({var_letter.upper()})",
        "2l": f"Continuous Skirted Asphalt Deck 2-Lane ({var_letter.upper()})",
        "1l": f"Continuous Skirted Asphalt Deck 1-Lane ({var_letter.upper()})",
    }
    return {
        "v": 1,
        "id": oid,
        "category": "handmade_p5w21",
        "label": label_map[lane_mode],
        "bbox": [width, 0.019, length],
        "origin": "ground_center",
        "tags": ["class:default", "p5w21"],
        "materials": [
            {
                "name": "asphalt",
                "color": "#cfc9be",
                "roughness": 0.88,
                "metalness": 0.04,
                "tex": "roads/asphalt_jaipur_a",
                "uvScale": [round(width / 2.5, 2), round(length / 4.5, 2)],
            },
            {"name": "stripe_white", "color": "#e4e0d4", "roughness": 0.72, "metalness": 0.0},
            {"name": "stripe_yellow", "color": "#dfb038", "roughness": 0.72, "metalness": 0.0},
        ],
        "parts": parts,
        "lod1": parts,
        "lod2": lod2,
        "variants": [
            {"name": "fresh", "partColors": ["#9b9a9d", "#e8e4d8", "#e6b43a"]},
            {"name": "worn", "partColors": ["#c4beb4", "#cfc9bc", "#c8a044"]},
            {"name": "dusty", "partColors": ["#d6ccb8", "#c2baa9", "#bc984a"]},
        ],
    }


def add_skirt_to_paver(fp: Path, thick: float = 0.24, top_y: float = 0.016):
    rec = json.loads(fp.read_text())
    box_cy = round(top_y - thick * 0.5, 4)
    for key in ("parts", "lod1", "lod2"):
        plist = rec.get(key) or []
        if plist and plist[0].get("op") == "box":
            plist[0]["pos"][1] = box_cy
            plist[0]["size"][1] = thick
        for p in plist[1:]:
            if p.get("op") == "box":
                p["pos"][1] = round(top_y + 0.002, 4)
    rec["bbox"][1] = 0.019
    fp.write_text(json.dumps(rec, indent=2) + "\n")
    return rec


def main():
    idx = json.loads(IDX_FILE.read_text())
    objs = idx["objects"]
    updated = 0
    created = 0

    specs = [
        ("asphalt_short_5m", 5.2, 7.4, "1l"),
        ("asphalt_short_7m", 7.4, 7.4, "2l"),
        ("asphalt_short_14m", 13.6, 7.4, "4l"),
    ]
    for stem, w, l, mode in specs:
        for ch in "abcdefgh":
            oid = f"handmade_p5w21.paving.{stem}.{ch}"
            fp = CAT_DIR / f"{oid}.json"
            existed = fp.exists()
            rec = make_asphalt_recipe(oid, w, l, mode, ch)
            fp.write_text(json.dumps(rec, indent=2) + "\n")
            if existed:
                updated += 1
            else:
                created += 1
            objs[oid] = {
                "category": "handmade_p5w21",
                "label": rec["label"],
                "bbox": rec["bbox"],
                "tags": rec["tags"],
                "variants": [v["name"] for v in rec["variants"]],
            }

    for fp in sorted(CAT_DIR.glob("handmade_p5w21.paving.sidewalk_paver_10m.*.json")):
        rec = add_skirt_to_paver(fp, thick=0.24, top_y=0.016)
        objs[rec["id"]]["bbox"] = rec["bbox"]
        updated += 1

    for fp in sorted(CAT_DIR.glob("handmade_p5w21.paving.kota_plaza_12m.*.json")):
        rec = add_skirt_to_paver(fp, thick=0.24, top_y=0.016)
        objs[rec["id"]]["bbox"] = rec["bbox"]
        updated += 1

    for fp in sorted(CAT_DIR.glob("handmade_p5w21.paving.urban_apron_8m.*.json")):
        rec = add_skirt_to_paver(fp, thick=0.24, top_y=0.016)
        objs[rec["id"]]["bbox"] = rec["bbox"]
        updated += 1

    idx["count"] = len(objs)
    IDX_FILE.write_text(json.dumps(idx, separators=(",", ":")))
    print(f"V3 PAVING RECIPES DONE: updated={updated}, created={created}, total_index={idx['count']}")


if __name__ == "__main__":
    main()
