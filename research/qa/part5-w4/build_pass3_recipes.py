#!/usr/bin/env python3
"""
Pass 3: Author 4 brand-new high-craft handmade_p5w4 hero recipes with
custom textures, multi-part Jaipur architectural geometry, 3 color variants,
and warm lightEmit anchors (100% PART1-OBJECT-SPEC v1.0 compliant):
  1. handmade_p5w4.bazaar.chai_tapri_kiosk.a
  2. handmade_p5w4.waterfront.jal_mahal_ghat_lamp.a
  3. handmade_p5w4.fort.amber_stepped_bastion.a
  4. handmade_p5w4.highway.agra_road_dhaba_sign.a
"""
import json
import os

OUT_DIR = "public/assets/objects/catalog/handmade_p5w4"
os.makedirs(OUT_DIR, exist_ok=True)


def box(pos, size, mat, rot=None):
    p = {
        "op": "box",
        "pos": [round(v, 3) for v in pos],
        "size": [round(v, 3) for v in size],
        "mat": mat,
    }
    if rot:
        p["rot"] = [round(v, 3) for v in rot]
    return p


def cyl(pos, r_top, r_bot, h, mat, seg=8, rot=None, capped=True):
    p = {
        "op": "cyl",
        "pos": [round(v, 3) for v in pos],
        "size": [round(r_top, 3), round(r_bot, 3), round(h, 3)],
        "seg": seg,
        "mat": mat,
    }
    if not capped:
        p["capped"] = False
    if rot:
        p["rot"] = [round(v, 3) for v in rot]
    return p


def cone(pos, r, h, mat, seg=8, rot=None):
    p = {
        "op": "cone",
        "pos": [round(v, 3) for v in pos],
        "size": [round(r, 3), round(h, 3)],
        "seg": seg,
        "mat": mat,
    }
    if rot:
        p["rot"] = [round(v, 3) for v in rot]
    return p


recipes = []

# ---------------------------------------------------------------------------
# 1. Jaipur Roadside Chai Tapri Kiosk (bazaar/street hero with brass samovar & bulb)
# ---------------------------------------------------------------------------
recipes.append({
    "id": "handmade_p5w4.bazaar.chai_tapri_kiosk.a",
    "label": "Jaipur Roadside Chai Tapri Kiosk",
    "category": "handmade_p5w4",
    "tags": ["bazaar", "chai", "kiosk", "z04", "z05", "emissive", "exterior"],
    "bbox": [3.2, 2.9, 2.4],
    "materials": [
        {"color": "#C96A55", "roughness": 0.84, "metalness": 0.0, "map": "tex/handmade_p5w4/amer_bazaar_awning.png"},  # 0 awning
        {"color": "#6E472B", "roughness": 0.80, "metalness": 0.0},                                                    # 1 weathered wood
        {"color": "#B8A892", "roughness": 0.88, "metalness": 0.0, "map": "tex/handmade_p5w4/kota_plaza_pavers.png"},  # 2 stone plinth
        {"color": "#D49B35", "roughness": 0.36, "metalness": 0.72},                                                   # 3 brass samovar/kettle
        {"color": "#A85636", "roughness": 0.82, "metalness": 0.0},                                                    # 4 terracotta kulhad rack
        {"color": "#FFF0B8", "roughness": 0.15, "metalness": 0.0, "emissive": "#FF9E2C", "emissiveIntensity": 2.6},   # 5 warm bulb
        {"color": "#3A3F47", "roughness": 0.55, "metalness": 0.45},                                                   # 6 iron frame
    ],
    "variants": [
        {"name": "terracotta_awning", "partColors": ["#C96A55", "#6E472B", "#B8A892", "#D49B35", "#A85636", None, "#3A3F47"]},
        {"name": "indigo_bazaar",     "partColors": ["#3E5B7A", "#684228", "#B2A48E", "#D49B35", "#B35D3A", None, "#353B42"]},
        {"name": "marigold_tin",      "partColors": ["#C98A3A", "#734B2D", "#BDB09A", "#DAA33A", "#A85636", None, "#3E434B"]},
    ],
    "parts": [
        # Stone base plinth
        box([0, 0.08, 0], [3.1, 0.16, 2.3], 2),
        # Wooden stall counter body + front top
        box([0, 0.58, -0.15], [2.4, 0.84, 1.0], 1),
        box([0, 1.03, -0.10], [2.56, 0.08, 1.12], 1),
        # Back shelving wall + kulhad clay cup trays
        box([0, 1.55, -0.62], [2.35, 1.15, 0.12], 1),
        box([-0.55, 1.55, -0.50], [0.95, 0.14, 0.22], 4),
        box([0.55, 1.55, -0.50], [0.95, 0.14, 0.22], 4),
        # 4 corner iron posts
        box([-1.22, 1.38, -0.66], [0.09, 2.45, 0.09], 6),
        box([1.22, 1.38, -0.66], [0.09, 2.45, 0.09], 6),
        box([-1.22, 1.28, 0.62], [0.09, 2.25, 0.09], 6),
        box([1.22, 1.28, 0.62], [0.09, 2.25, 0.09], 6),
        # Sloped striped tin/canvas awning + scalloped valence
        box([0, 2.58, 0.05], [3.08, 0.12, 2.22], 0, rot=[0.14, 0, 0]),
        box([0, 2.36, 1.08], [3.08, 0.26, 0.08], 0),
        # Brass chai samovar / boiling patila on counter
        cyl([-0.55, 1.28, 0.05], 0.20, 0.24, 0.42, 3, seg=8),
        cyl([0.35, 1.18, 0.08], 0.16, 0.18, 0.22, 3, seg=8),
        # Customer wooden bench in front
        box([0, 0.42, 0.88], [2.1, 0.08, 0.36], 1),
        box([-0.82, 0.22, 0.88], [0.10, 0.36, 0.30], 6),
        box([0.82, 0.22, 0.88], [0.10, 0.36, 0.30], 6),
        # Hanging warm incandescent bulb under awning
        box([0, 2.32, 0.22], [0.04, 0.26, 0.04], 6),
        cyl([0, 2.13, 0.22], 0.09, 0.11, 0.18, 5, seg=6),
    ],
    "anchors": {
        "lightEmit": [0.0, 2.12, 0.25]
    },
})

# ---------------------------------------------------------------------------
# 2. Jal Mahal Paal Carved Sandstone Chhatri Ghat Lamp
# ---------------------------------------------------------------------------
recipes.append({
    "id": "handmade_p5w4.waterfront.jal_mahal_ghat_lamp.a",
    "label": "Jal Mahal Paal Sandstone Ghat Lamp Pillar",
    "category": "handmade_p5w4",
    "tags": ["waterfront", "lamp", "chhatri", "heritage", "z04", "emissive", "exterior"],
    "bbox": [1.5, 4.4, 1.5],
    "materials": [
        {"color": "#D6A87C", "roughness": 0.82, "metalness": 0.0, "map": "tex/handmade_p5w4/kanak_sandstone_jaali.png"},  # 0 carved sandstone
        {"color": "#C28466", "roughness": 0.85, "metalness": 0.0},                                                       # 1 terracotta plinth
        {"color": "#3E342E", "roughness": 0.50, "metalness": 0.55},                                                      # 2 wrought iron cage
        {"color": "#FFE7AA", "roughness": 0.14, "metalness": 0.0, "emissive": "#FFA230", "emissiveIntensity": 2.8},      # 3 warm lantern glass
        {"color": "#D9A441", "roughness": 0.34, "metalness": 0.78},                                                      # 4 brass kalasha finial
    ],
    "variants": [
        {"name": "jal_mahal_sandstone", "partColors": ["#D6A87C", "#C28466", "#3E342E", None, "#D9A441"]},
        {"name": "amber_buff",          "partColors": ["#D8BF92", "#C4A67A", "#3A332D", None, "#D9A441"]},
        {"name": "pink_city_terracotta","partColors": ["#CC8E74", "#B8725A", "#3E342E", None, "#DDA846"]},
    ],
    "parts": [
        # Stepped square sandstone plinth
        box([0, 0.18, 0], [1.44, 0.36, 1.44], 1),
        box([0, 0.48, 0], [1.14, 0.24, 1.14], 0),
        box([0, 0.72, 0], [0.88, 0.24, 0.88], 1),
        # Fluted central sandstone shaft
        cyl([0, 1.72, 0], 0.24, 0.30, 1.78, 0, seg=8, capped=False),
        # Carved capital corbel
        box([0, 2.70, 0], [0.82, 0.20, 0.82], 0),
        box([0, 2.86, 0], [0.96, 0.14, 0.96], 1),
        # 4 slender lantern corner mullions
        box([-0.26, 3.24, -0.26], [0.07, 0.64, 0.07], 2),
        box([0.26, 3.24, -0.26], [0.07, 0.64, 0.07], 2),
        box([-0.26, 3.24, 0.26], [0.07, 0.64, 0.07], 2),
        box([0.26, 3.24, 0.26], [0.07, 0.64, 0.07], 2),
        # Glowing lantern glass core
        cyl([0, 3.24, 0], 0.20, 0.20, 0.54, 3, seg=8),
        # Overhanging chhatri chhajja eave
        box([0, 3.62, 0], [1.16, 0.12, 1.16], 0),
        # Chhatri dome drum + conical cupola + brass kalasha finial
        cyl([0, 3.78, 0], 0.42, 0.46, 0.22, 0, seg=8),
        cone([0, 4.02, 0], 0.42, 0.32, 0, seg=8),
        cone([0, 4.28, 0], 0.10, 0.24, 4, seg=6),
    ],
    "anchors": {
        "lightEmit": [0.0, 3.24, 0.0]
    },
})

# ---------------------------------------------------------------------------
# 3. Amber & Amagarh Stepped Hilltop Watch-Bastion
# ---------------------------------------------------------------------------
recipes.append({
    "id": "handmade_p5w4.fort.amber_stepped_bastion.a",
    "label": "Amber & Amagarh Stepped Hilltop Bastion",
    "category": "handmade_p5w4",
    "tags": ["fort", "bastion", "aravalli", "z04", "z05", "emissive", "exterior"],
    "bbox": [6.4, 5.4, 6.4],
    "materials": [
        {"color": "#A37B58", "roughness": 0.92, "metalness": 0.0, "map": "tex/handmade_p5w4/aravalli_rubble_fort.png"},  # 0 quartzite rubble
        {"color": "#C99E72", "roughness": 0.85, "metalness": 0.0, "map": "tex/handmade_p5w4/buff_sandstone_shrine.png"}, # 1 dressed sandstone trim
        {"color": "#6E5643", "roughness": 0.90, "metalness": 0.0},                                                       # 2 dark recessed stone
        {"color": "#FFD88A", "roughness": 0.18, "metalness": 0.0, "emissive": "#FF8C24", "emissiveIntensity": 2.4},      # 3 warm torch sconce
    ],
    "variants": [
        {"name": "amber_quartzite",   "partColors": ["#A37B58", "#C99E72", "#6E5643", None]},
        {"name": "amagarh_weathered", "partColors": ["#8E6D52", "#B58D66", "#5E4A3A", None]},
        {"name": "jaigarh_ochre",     "partColors": ["#B4885E", "#D6AE80", "#765C47", None]},
    ],
    "parts": [
        # Heavy battered rubble foundation plinth (deep skirt for hilly ground)
        box([0, 0.55, 0], [6.2, 1.10, 6.2], 0),
        # Main battered cylindrical bastion drum
        cyl([0, 2.55, 0], 2.55, 2.95, 2.95, 0, seg=10),
        # Dressed sandstone stringcourse cornice
        cyl([0, 4.12, 0], 2.82, 2.70, 0.24, 1, seg=10),
        # Parapet ring wall
        cyl([0, 4.58, 0], 2.66, 2.66, 0.72, 0, seg=10),
        # 8 Kangura crenellated merlons around the rim
        box([0, 5.10, 2.48], [0.85, 0.44, 0.36], 1),
        box([0, 5.10, -2.48], [0.85, 0.44, 0.36], 1),
        box([2.48, 5.10, 0], [0.36, 0.44, 0.85], 1),
        box([-2.48, 5.10, 0], [0.36, 0.44, 0.85], 1),
        box([1.75, 5.10, 1.75], [0.68, 0.44, 0.36], 1, rot=[0, 0.785, 0]),
        box([-1.75, 5.10, 1.75], [0.68, 0.44, 0.36], 1, rot=[0, -0.785, 0]),
        box([1.75, 5.10, -1.75], [0.68, 0.44, 0.36], 1, rot=[0, -0.785, 0]),
        box([-1.75, 5.10, -1.75], [0.68, 0.44, 0.36], 1, rot=[0, 0.785, 0]),
        # Recessed arched doorway + arrow slits
        box([0, 1.65, 2.75], [1.10, 1.85, 0.28], 2),
        box([2.72, 2.85, 0], [0.22, 0.95, 0.24], 2),
        box([-2.72, 2.85, 0], [0.22, 0.95, 0.24], 2),
        # Twin warm fort torch sconces flanking entry
        box([-0.82, 2.25, 2.86], [0.18, 0.28, 0.18], 3),
        box([0.82, 2.25, 2.86], [0.18, 0.28, 0.18], 3),
    ],
    "anchors": {
        "lightEmit": [0.0, 2.35, 2.95]
    },
})

# ---------------------------------------------------------------------------
# 4. Agra Road & SH-55 Illuminated Dhaba Highway Gantry Sign
# ---------------------------------------------------------------------------
recipes.append({
    "id": "handmade_p5w4.highway.agra_road_dhaba_sign.a",
    "label": "Agra Road & SH-55 Illuminated Dhaba Sign",
    "category": "handmade_p5w4",
    "tags": ["highway", "dhaba", "signage", "z04", "z05", "emissive", "exterior"],
    "bbox": [4.2, 5.6, 2.0],
    "materials": [
        {"color": "#264B3A", "roughness": 0.45, "metalness": 0.20, "map": "tex/handmade_p5w4/sh55_highway_sign.png"},  # 0 sign board
        {"color": "#C96A55", "roughness": 0.80, "metalness": 0.0},                                                    # 1 terracotta border
        {"color": "#454A52", "roughness": 0.48, "metalness": 0.65},                                                   # 2 steel posts
        {"color": "#B8A892", "roughness": 0.88, "metalness": 0.0, "map": "tex/handmade_p5w4/kota_plaza_pavers.png"},  # 3 concrete footing
        {"color": "#FFF2C2", "roughness": 0.14, "metalness": 0.0, "emissive": "#FFB338", "emissiveIntensity": 2.8},   # 4 warm floodlights
        {"color": "#E6A82E", "roughness": 0.38, "metalness": 0.55},                                                   # 5 decorative marigold trim
    ],
    "variants": [
        {"name": "highway_green",   "partColors": ["#264B3A", "#C96A55", "#454A52", "#B8A892", None, "#E6A82E"]},
        {"name": "royal_blue_dhaba","partColors": ["#24426B", "#C96A55", "#454A52", "#B8A892", None, "#E6A82E"]},
        {"name": "saffron_bhojnalay","partColors": ["#B86228", "#8F3B26", "#454A52", "#B8A892", None, "#E6A82E"]},
    ],
    "parts": [
        # Twin concrete footings
        box([-1.55, 0.22, 0], [0.85, 0.44, 0.85], 3),
        box([1.55, 0.22, 0], [0.85, 0.44, 0.85], 3),
        # Twin vertical steel H-columns
        cyl([-1.55, 2.65, 0], 0.13, 0.15, 4.55, 2, seg=8, capped=False),
        cyl([1.55, 2.65, 0], 0.13, 0.15, 4.55, 2, seg=8, capped=False),
        # Cross truss bars
        box([0, 3.15, 0], [3.35, 0.12, 0.16], 2),
        box([0, 4.95, 0], [3.35, 0.12, 0.16], 2),
        # Main highway dhaba signboard + terracotta Rajasthani frame
        box([0, 4.15, 0], [3.85, 1.55, 0.18], 0),
        box([0, 5.02, 0], [4.08, 0.20, 0.26], 1),
        box([0, 3.28, 0], [4.08, 0.20, 0.26], 1),
        box([-1.98, 4.15, 0], [0.16, 1.68, 0.24], 5),
        box([1.98, 4.15, 0], [0.16, 1.68, 0.24], 5),
        # Top decorative Rajasthani crest arch
        box([0, 5.30, 0], [1.65, 0.34, 0.20], 1),
        box([0, 5.50, 0], [0.85, 0.18, 0.18], 5),
        # Twin cantilevered warm night floodlight arms & fixtures (front)
        box([-1.05, 5.10, 0.45], [0.07, 0.07, 0.72], 2),
        box([1.05, 5.10, 0.45], [0.07, 0.07, 0.72], 2),
        box([-1.05, 5.02, 0.82], [0.36, 0.18, 0.24], 4),
        box([1.05, 5.02, 0.82], [0.36, 0.18, 0.24], 4),
    ],
    "anchors": {
        "lightEmit": [0.0, 4.92, 0.84]
    },
})

for rec in recipes:
    path = os.path.join(OUT_DIR, f"{rec['id']}.json")
    with open(path, "w") as f:
        json.dump(rec, f, indent=2)
    print(f"Wrote {path} ({len(rec['parts'])} parts)")
