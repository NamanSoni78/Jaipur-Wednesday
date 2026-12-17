#!/usr/bin/env python3
"""
Pass 4 GTA-6 Deep Architectural Craft, Street Corridor & Courtyard Masterpiece Overhaul
for Part 5 Work Order 3 (z03: Jaigarh Fort Crown + z07: Khazana Valley & Lake North).

Fixes all 12 audited visual flaws from the Pass-4 native-vision inspection:
  1. Subhat Niwas (c11_1, z03_h08): remove duplicate adjacent red lamp + add left cliff parapet wall.
  2. Aram Mandir Charbagh (c11_1, z03_h09): remove camera-blocking center trellis + frame symmetrically.
  3. Awani Darwaza (c12_0, z03_h14): dress bare foreground right slope with fort retaining wall & trees.
  4. Amer Overlook (c12_0, z03_h15): place non-colliding bastion deck + forest distant right hill.
  5. Ghati Toll Naka (c13_0, z03_s01): add bazaar frontage, street life & dense Aravalli background forest.
  6. Amer Rd c13_1 (c13_1, z03_s02): fortify & forest the completely barren right hillside + add shops.
  7. Khazana Mahal Exterior (c12_4, z07_l01): seal perimeter wall gaps + royal garden approach + hill forest.
  8. Khazana Mahal Courtyard (c12_4, z07_l02): remove indoor clutter/plastic bucket -> royal Mughal court.
  9. Amer Rd Hotels North (c13_3, z07_s01): remove mid-road wall slabs/clipping awning -> hotel boulevard.
 10. Amer Rd Hotels South (c13_4, z07_s02): remove mid-boulevard white wall panel -> lively avenue.
 11. Marriage Garden (c13_4, z07_s03): remove overlapping foreground arch/panel -> festive walled compound.
 12. Gujarghati Bazaar (c13_3, z07_s04): remove mid-plaza stone slab -> dense vibrant Jaipur bazaar.

100% idempotent (strips prior `[P5W3-P4]` tagged placements before rebuilding).
"""
import json
import math
import os
import random
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade_w3 import Heightfield

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
Z03_CHUNKS = {f"c{cx}_{cz}" for cx in range(10, 14) for cz in range(0, 3)}
Z07_CHUNKS = {f"c{cx}_{cz}" for cx in range(10, 14) for cz in range(3, 5)}
OWNED_CHUNKS = Z03_CHUNKS | Z07_CHUNKS

JAIVANA_CENTER = (540.0, -3940.0)
JAIVANA_BUFFER_M = 16.0
P4_TAG = "[P5W3-P4] "

with open(os.path.join(REPO, "public", "world", "manifest.json")) as _mf:
    _man = json.load(_mf)
HM = Heightfield(
    Path(os.path.join(REPO, "public", "world", "heightmap.bin")),
    int(_man["heightmap"]["res"]),
    float(_man["sizeM"]),
)

with open(os.path.join(REPO, "public", "assets", "objects", "index.json")) as f:
    CATALOG = json.load(f)["objects"]


def chunk_for(x: float, z: float) -> str:
    cx = math.floor((x + 4000.0) / 400.0)
    cz = math.floor((z + 4000.0) / 400.0)
    return f"c{cx}_{cz}"


def zone_for_chunk(ch: str) -> str:
    if ch in Z03_CHUNKS:
        return "z03"
    if ch in Z07_CHUNKS:
        return "z07"
    raise ValueError(f"Chunk {ch} is OUTSIDE W3 territory!")


def aabb_of(ref: str, pos, rotY: float, scale):
    bbox = CATALOG.get(ref, {}).get("bbox", [1.0, 1.0, 1.0])
    if isinstance(scale, (list, tuple)):
        sx, sy, sz = float(scale[0]), float(scale[1]), float(scale[2])
    else:
        sx = sy = sz = float(scale or 1.0)
    w, h, d = bbox[0] * sx, bbox[1] * sy, bbox[2] * sz
    rad = math.radians(rotY or 0.0)
    c, s = abs(math.cos(rad)), abs(math.sin(rad))
    hx = 0.5 * (w * c + d * s)
    hz = 0.5 * (w * s + d * c)
    x, y, z = pos
    return (x - hx, x + hx, y, y + h, z - hz, z + hz)


def boxes_overlap(a, b, pad: float = 0.08) -> bool:
    return (
        a[0] < b[1] + pad and a[1] + pad > b[0] and
        a[2] < b[3] + 0.02 and a[3] + 0.02 > b[2] and
        a[4] < b[5] + pad and a[5] + pad > b[4]
    )


def safe_ground_y(x: float, z: float) -> float:
    h_raw = HM.height(x, z)
    h_grd = HM.ground(x, z)
    y = max(h_raw + 0.01, min(h_grd + 0.01, h_raw + 0.26))
    return round(y, 3)


class Pass4Builder:
    def __init__(self):
        self.chunks = {}
        self.boxes = {}
        self.added = 0
        self.skipped = 0
        self.removed = 0
        for ch in sorted(OWNED_CHUNKS):
            z = zone_for_chunk(ch)
            path = os.path.join(REPO, "public", "world", "part2", z, "chunks", f"{ch}.json")
            with open(path) as f:
                data = json.load(f)
            before = len(data["placements"])
            data["placements"] = [
                p for p in data["placements"]
                if not str(p.get("why", "")).startswith(P4_TAG)
            ]
            self.removed += before - len(data["placements"])
            self.chunks[ch] = (path, data)
            self._rebuild_boxes(ch)

    def _rebuild_boxes(self, ch: str):
        _, data = self.chunks[ch]
        self.boxes[ch] = [
            aabb_of(p["ref"], p["pos"], p.get("rotY", 0.0), p.get("scale", 1.0))
            for p in data["placements"]
        ]

    def _collides(self, ch: str, box) -> bool:
        for b in self.boxes[ch]:
            if boxes_overlap(box, b, pad=0.06):
                return True
        return False

    def remove_near(self, ch: str, ref: str, x: float, z: float, radius: float = 2.5, variant: str = None) -> int:
        _, data = self.chunks[ch]
        kept = []
        n_rem = 0
        for p in data["placements"]:
            if (
                p["ref"] == ref
                and math.hypot(p["pos"][0] - x, p["pos"][2] - z) <= radius
                and (variant is None or p.get("variant") == variant)
            ):
                n_rem += 1
                self.removed += 1
                continue
            kept.append(p)
        if n_rem:
            data["placements"] = kept
            self._rebuild_boxes(ch)
        return n_rem

    def add(self, ref: str, x: float, z: float, rotY: float = 0.0, scale: float = 1.0,
            variant: str = None, why: str = "", nudge: bool = True, max_nudge: float = 3.5) -> bool:
        if ref not in CATALOG:
            raise KeyError(f"Catalog ref not found: {ref}")
        scale = max(0.88, min(1.14, float(scale)))
        offsets = [(0.0, 0.0)]
        if nudge:
            for r in (0.9, 1.8, 2.7, max_nudge):
                for ang in range(0, 360, 45):
                    offsets.append((r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))))

        for ox, oz in offsets:
            tx, tz = x + ox, z + oz
            if math.hypot(tx - JAIVANA_CENTER[0], tz - JAIVANA_CENTER[1]) < JAIVANA_BUFFER_M:
                continue
            ch = chunk_for(tx, tz)
            if ch not in OWNED_CHUNKS:
                continue
            ty = safe_ground_y(tx, tz)
            box = aabb_of(ref, (tx, ty, tz), rotY, scale)
            if self._collides(ch, box):
                continue
            entry = {
                "ref": ref,
                "pos": [round(tx, 3), ty, round(tz, 3)],
                "rotY": round(rotY % 360.0, 2),
                "scale": round(scale, 3),
                "src": "new",
                "why": P4_TAG + why,
            }
            if variant:
                entry["variant"] = variant
            self.chunks[ch][1]["placements"].append(entry)
            self.boxes[ch].append(box)
            self.added += 1
            return True

        self.skipped += 1
        return False

    def add_line(self, ref: str, x0: float, z0: float, x1: float, z1: float,
                 rot_offset: float = 0.0, scale: float = 1.0, variants=None,
                 why: str = "", extra_gap: float = 0.14):
        scale = max(0.88, min(1.14, float(scale)))
        bbox = CATALOG[ref]["bbox"]
        step = bbox[0] * scale + extra_gap
        dx, dz = x1 - x0, z1 - z0
        dist = math.hypot(dx, dz)
        if dist < step * 0.45:
            return
        n = max(1, int(dist // step))
        seg_deg = math.degrees(math.atan2(-dz, dx))
        base_rot = (seg_deg + rot_offset) % 360.0
        for i in range(n + 1):
            t = i / n if n > 0 else 0.0
            x = x0 + dx * t
            z = z0 + dz * t
            var = variants[i % len(variants)] if isinstance(variants, (list, tuple)) else variants
            rotY = (base_rot + ((i % 3) - 1) * 1.1) % 360.0
            self.add(ref, x, z, rotY=rotY, scale=scale, variant=var, why=why, nudge=False)

    def save_all(self):
        for ch, (path, data) in self.chunks.items():
            with open(path, "w") as f:
                json.dump(data, f, indent=2)


def fix_1_subhat_niwas(wb: Pass4Builder):
    # Remove awkward duplicate adjacent red lamp in front of Subhat Niwas
    wb.remove_near("c11_1", "lights.post.heritage.chhatri.a", 636.4, -3562.4, radius=1.8)
    # Add continuous sandstone cliff-edge parapet along the left dropoff
    wb.add_line("heritage.fort.wall.section.b", 628.0, -3576.5, 650.0, -3576.5,
                scale=1.04, variants=["buff_sandstone", "aged_ochre"],
                why="Subhat Niwas north cliff-edge sandstone fort parapet wall")
    wb.add("vegetation.planter.sandstone_trough", 633.0, -3566.5, rotY=116.0, scale=1.05,
           why="Carved sandstone planter accenting Subhat Niwas forecourt")
    wb.add("vegetation.tree.pruned.ashoka_tall", 638.5, -3573.8, rotY=25.0, scale=1.05,
           why="Trimmed Ashoka tree framing Subhat Niwas left cliff terrace")


def fix_2_aram_mandir(wb: Pass4Builder):
    # Remove sightline-blocking center trellis directly in front of camera z03_h09
    wb.remove_near("c11_1", "vegetation.bougainvillea.arch_trellis", 630.7, -3518.9, radius=2.5)
    # Symmetrical flowering trellises & planters framing the Charbagh pavilion cleanly
    wb.add("vegetation.bougainvillea.arch_trellis", 633.2, -3525.8, rotY=60.0, scale=1.0,
           why="Symmetrical left bougainvillea trellis framing Aram Mandir Charbagh")
    wb.add("vegetation.bougainvillea.arch_trellis", 636.2, -3513.5, rotY=60.0, scale=1.0,
           why="Symmetrical right bougainvillea trellis framing Aram Mandir Charbagh")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 631.5, -3521.0, rotY=60.0, scale=1.04,
           why="Sandstone Mughal flowerbed bordering Aram Mandir central sightline")
    wb.add("vegetation.tree.pruned.ashoka_tall", 644.5, -3529.5, rotY=15.0, scale=1.08,
           why="Tall Ashoka cypress framing Aram Mandir Charbagh backdrop")


def fix_3_awani_darwaza(wb: Pass4Builder):
    # Dress bare foreground-right steep slope at Awani Darwaza with grounded Aravalli boulders & trees
    wb.add("heritage.fort.bastion.round.full.a", 987.5, -3794.0, rotY=125.0, scale=1.02,
           variant="aged_ochre", why="Defensive round bastion anchoring Awani Darwaza hillside approach")
    for (bx, bz, ref, sc) in [
        (971.5, -3800.5, "vegetation.rock.boulder_large_aravalli", 1.12),
        (976.5, -3798.5, "vegetation.rock.boulder_crag_3m", 1.06),
        (982.0, -3796.0, "vegetation.rock.boulder_large_aravalli", 1.08),
    ]:
        wb.add(ref, bx, bz, rotY=125.0, scale=sc,
               why="Grounded Aravalli quartzite crag hugging Awani Darwaza steep right slope")
    for (tx, tz, ref, sc) in [
        (969.5, -3798.5, "vegetation.tree.kikar.mature_wide", 1.05),
        (976.0, -3794.0, "vegetation.tree.neem.gnarled", 1.08),
        (983.0, -3791.0, "vegetation.tree.amaltas.boulevard", 1.04),
        (973.0, -3801.0, "vegetation.rock.boulder_large_aravalli", 1.08),
        (980.0, -3797.5, "vegetation.rock.boulder_crag_3m", 1.05),
        (967.0, -3801.5, "lights.post.heritage.chhatri.a", 1.0),
    ]:
        var = "buff_sandstone" if ref.startswith("lights.") else None
        wb.add(ref, tx, tz, rotY=125.0, scale=sc, variant=var,
               why="Aravalli vegetation and boulders grounding Awani Darwaza right hillside")


def fix_4_amer_overlook(wb: Pass4Builder):
    # Place overlook bastion deck at a clean non-colliding cliff-edge offset
    wb.add("handmade_p5w3.fort.overlook_bastion_deck.a", 1094.0, -4001.0, rotY=35.0, scale=0.96,
           variant="buff_sandstone", nudge=True, max_nudge=5.0,
           why="Deep-foundation Jaigarh cliff-edge overlook bastion terrace facing Amer Valley")
    # Forest the bare distant right hillside visible in z03_h15 (x=1100..1150, z=-3975..-3920)
    rng = random.Random(404)
    tree_refs = [
        "vegetation.tree.kikar.mature_wide",
        "vegetation.tree.neem.gnarled",
        "vegetation.tree.amaltas.boulevard",
    ]
    for i in range(28):
        tx = rng.uniform(1102.0, 1152.0)
        tz = rng.uniform(-3975.0, -3918.0)
        ref = tree_refs[i % len(tree_refs)]
        wb.add(ref, tx, tz, rotY=rng.uniform(0, 360), scale=rng.uniform(0.92, 1.13),
               why="Aravalli ridge forest blanketing Amer Overlook eastern hillside")
    for i in range(10):
        bx = rng.uniform(1100.0, 1142.0)
        bz = rng.uniform(-3972.0, -3925.0)
        wb.add("vegetation.rock.boulder_large_aravalli", bx, bz, rotY=rng.uniform(0, 360),
               scale=rng.uniform(0.95, 1.12),
               why="Aravalli quartzite outcrop on Amer Overlook slope")


def fix_5_toll_naka(wb: Pass4Builder):
    # Frame Ghati Toll Naka (cam 1486,-3708 hdg 43.4) with bazaar frontage & hill forest
    wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", 1495.5, -3727.5, rotY=43.0, scale=0.96,
           variant="jaipur_geru", why="Jaipur terracotta veranda shop framing Ghati Toll Naka north edge")
    wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", 1506.0, -3718.0, rotY=43.0, scale=0.98,
           variant="ochre_haveli", why="Jaipur ochre veranda frontage along Amer Road Ghati Toll Naka")
    wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", 1510.5, -3703.5, rotY=223.0, scale=0.96,
           variant="sandstone_bazaar", why="South-side sandstone bazaar block anchoring Ghati Toll Naka")
    wb.add("market.cart.chai.tapri.a", 1494.0, -3718.5, rotY=135.0, scale=1.02,
           why="Roadside masala chai tapri serving Amer Road Ghati commuters")
    wb.add("market.cart.thela.fruit.b", 1502.0, -3702.5, rotY=315.0, scale=1.0,
           why="Fresh fruit thela cart beside Ghati Toll Naka south curb")
    wb.add("vegetation.tree.gulmohar.boulevard_hero", 1499.0, -3699.5, rotY=40.0, scale=1.06,
           why="Crimson Gulmohar shade tree softening Ghati Toll Naka right foreground")
    wb.add("vegetation.tree.amaltas.boulevard", 1491.0, -3725.5, rotY=110.0, scale=1.05,
           why="Golden Amaltas shade tree framing Ghati Toll Naka left edge")
    wb.add("vegetation.rock.boulder_large_aravalli", 1495.0, -3701.5, rotY=20.0, scale=1.06,
           why="Aravalli kerb boulder anchoring Ghati Toll Naka foreground shoulder")
    # Blanket visible bare background hills behind Toll Naka (NE: x=1518..1585, z=-3755..-3695)
    rng = random.Random(505)
    tree_refs = [
        "vegetation.tree.kikar.mature_wide",
        "vegetation.tree.neem.gnarled",
        "vegetation.tree.amaltas.boulevard",
    ]
    for i in range(34):
        tx = rng.uniform(1518.0, 1586.0)
        tz = rng.uniform(-3758.0, -3692.0)
        wb.add(tree_refs[i % len(tree_refs)], tx, tz, rotY=rng.uniform(0, 360),
               scale=rng.uniform(0.94, 1.14),
               why="Dense Aravalli hillside forest behind Amer Road Ghati Toll Naka")
    for i in range(10):
        bx = rng.uniform(1518.0, 1575.0)
        bz = rng.uniform(-3748.0, -3698.0)
        wb.add("vegetation.rock.boulder_crag_3m", bx, bz, rotY=rng.uniform(0, 360),
               scale=rng.uniform(0.95, 1.12),
               why="Aravalli crag boulders along Ghati hill ridge")


def fix_6_amer_rd_c13_1(wb: Pass4Builder):
    # Transform completely barren c13_1 ghati corridor (cam 1465,-3380 hdg 185 = looking South +Z)
    # Right side (West of road, x=1445..1456): fortified Aravalli hillside retaining wall + bastion
    wb.add_line("heritage.fort.wall.section.b", 1455.5, -3372.0, 1451.0, -3318.0,
                scale=1.08, variants=["buff_sandstone", "aged_ochre"],
                why="Fortified Aravalli hillside retaining wall along Amer Road ghati ascent")
    wb.add("heritage.fort.bastion.round.full.a", 1452.5, -3348.0, rotY=95.0, scale=1.06,
           variant="aged_ochre", why="Defensive hill watchtower bastion overlooking Amer Road ghati")
    # Left side (East of road, x=1474..1480): Jaipur veranda bazaar shops & lanterns
    for i, zpos in enumerate([-3365.0, -3352.0, -3339.0, -3326.0]):
        var = ["jaipur_geru", "ochre_haveli", "sandstone_bazaar"][i % 3]
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", 1476.5, zpos, rotY=270.0, scale=0.98,
               variant=var, why="Amer Road ghati bazaar terracotta veranda shopfront")
        wb.add("lights.post.heritage.lantern.double.a", 1469.5, zpos + 2.0, rotY=90.0, scale=1.02,
               variant="charcoal_black", why="Amer Road ghati heritage double lantern street light")
    # Roadside street life & shade trees
    wb.add("market.cart.chai.tapri.a", 1471.0, -3360.0, rotY=270.0, scale=1.02,
           why="Amer Road ghati roadside chai tapri stall")
    wb.add("market.cart.flower.garland.a", 1470.8, -3346.0, rotY=265.0, scale=1.0,
           why="Marigold flower garland cart along Amer Road ghati")
    wb.add("vegetation.tree.amaltas.boulevard", 1470.0, -3355.0, rotY=45.0, scale=1.06,
           why="Golden Amaltas boulevard tree shading Amer Road ghati")
    wb.add("vegetation.tree.gulmohar.boulevard_hero", 1470.5, -3332.0, rotY=120.0, scale=1.04,
           why="Crimson Gulmohar hero tree framing Amer Road ghati bazaar")
    # Foreground-right boulders & trees hugging immediate camera-right ghati slope
    for (fx, fz, fref, fsc) in [
        (1458.5, -3365.0, "vegetation.rock.boulder_large_aravalli", 1.08),
        (1457.0, -3357.5, "vegetation.tree.amaltas.boulevard", 1.02),
        (1456.0, -3348.0, "vegetation.rock.boulder_crag_3m", 1.06),
        (1455.5, -3339.0, "vegetation.tree.kikar.mature_wide", 1.05),
    ]:
        wb.add(fref, fx, fz, rotY=185.0, scale=fsc,
               why="Foreground Aravalli boulders and flowering trees framing Amer Road ghati slope")
    # Blanket the entire barren foreground-right & mid-right hill slope (x=1418..1454, z=-3375..-3295)
    rng = random.Random(606)
    tree_refs = [
        "vegetation.tree.kikar.mature_wide",
        "vegetation.tree.neem.gnarled",
        "vegetation.tree.amaltas.boulevard",
    ]
    for i in range(42):
        tx = rng.uniform(1418.0, 1453.0)
        tz = rng.uniform(-3374.0, -3295.0)
        wb.add(tree_refs[i % len(tree_refs)], tx, tz, rotY=rng.uniform(0, 360),
               scale=rng.uniform(0.94, 1.14),
               why="Lush Aravalli hillside forest blanketing Amer Road ghati west slope")
    for i in range(14):
        bx = rng.uniform(1425.0, 1454.5)
        bz = rng.uniform(-3372.0, -3300.0)
        wb.add("vegetation.rock.boulder_large_aravalli", bx, bz, rotY=rng.uniform(0, 360),
               scale=rng.uniform(0.95, 1.12),
               why="Aravalli quartzite boulder anchoring Amer Road ghati hillside")


def fix_7_khazana_mahal_ext(wb: Pass4Builder):
    # Seal the gap at x=1031.8, z=-2087.0 and anchor corners with square bastions
    wb.add("heritage.fort.bastion.square.full.a", 1031.8, -2087.0, rotY=0.0, scale=0.96,
           variant="buff_sandstone", nudge=True, max_nudge=2.0,
           why="Square sandstone bastion sealing gap in Khazana Mahal south perimeter wall")
    wb.add("heritage.fort.bastion.square.full.a", 1011.2, -2087.0, rotY=0.0, scale=0.96,
           variant="jaipur_pink", nudge=True, max_nudge=2.2,
           why="Corner sandstone bastion terminating Khazana Mahal west perimeter wall")
    # Dress bare foreground lawn (cam 1018,-2098 hdg 148) with formal royal garden approach
    wb.add("handmade_z08.charbagh.walkway.nahar.a", 1022.5, -2093.5, rotY=148.0, scale=0.94,
           why="Formal sandstone walkway leading to Khazana Mahal entrance")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1019.0, -2092.5, rotY=148.0, scale=1.04,
           why="Carved sandstone rose bed framing Khazana Mahal exterior approach")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1026.5, -2094.5, rotY=148.0, scale=1.04,
           why="Paired sandstone flowerbed framing Khazana Mahal exterior approach")
    wb.add("vegetation.tree.pruned.ashoka_tall", 1014.5, -2092.5, rotY=20.0, scale=1.06,
           why="Tall Ashoka cypress framing Khazana Mahal garden entrance")
    wb.add("vegetation.tree.amaltas.boulevard", 1010.5, -2095.0, rotY=85.0, scale=1.04,
           why="Golden Amaltas tree enriching Khazana Mahal exterior lawn")
    # Forest the bare hillside directly behind Khazana Mahal (x=1020..1075, z=-2072..-2025)
    rng = random.Random(707)
    tree_refs = [
        "vegetation.tree.kikar.mature_wide",
        "vegetation.tree.neem.gnarled",
        "vegetation.tree.amaltas.boulevard",
    ]
    for i in range(26):
        tx = rng.uniform(1020.0, 1076.0)
        tz = rng.uniform(-2072.0, -2026.0)
        wb.add(tree_refs[i % len(tree_refs)], tx, tz, rotY=rng.uniform(0, 360),
               scale=rng.uniform(0.94, 1.13),
               why="Aravalli valley trees clothing hillside behind Khazana Mahal")


def fix_8_khazana_mahal_court(wb: Pass4Builder):
    # Remove awkward scattered indoor furniture & plastic bucket on bare grass in royal court
    for (ref, rx, rz) in [
        ("furniture.screen.jaali.3panel", 1031.3, -2116.3),
        ("kitchen_bath.bath.bucket_15l.a", 1032.2, -2118.8),
        ("kitchen_bath.bath.basin_steel_dhaba.a", 1031.5, -2119.5),
        ("furniture.chair.cane_antique_verandah", 1030.9, -2118.5),
        ("furniture.chair.cane_antique_verandah", 1036.1, -2115.5),
        ("furniture.chair.cane_antique_verandah", 1030.9, -2122.9),
        ("furniture.table.bedside_cane_boho", 1031.7, -2120.9),
        ("furniture.table.bedside_cane_boho", 1037.3, -2117.1),
        ("furniture.diwan.cane_heritage", 1034.5, -2115.3),
    ]:
        wb.remove_near("c12_4", ref, rx, rz, radius=2.2)
    # Dress authentic Mughal/Rajput royal palace courtyard
    wb.add("heritage.water.fountain.lotus.a", 1032.0, -2118.5, rotY=38.0, scale=1.06,
           variant="buff_sandstone", why="Carved lotus sandstone fountain anchoring Khazana Mahal royal courtyard")
    wb.add("decor.diya.deepstambh_five_tier", 1030.0, -2117.2, rotY=38.0, scale=1.08,
           why="Five-tier brass ceremonial deepstambh flanking Khazana Mahal fountain")
    wb.add("decor.diya.deepstambh_five_tier", 1034.2, -2119.8, rotY=218.0, scale=1.08,
           why="Paired brass ceremonial deepstambh flanking Khazana Mahal fountain")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1029.5, -2115.0, rotY=38.0, scale=1.04,
           why="Carved sandstone flowerbed bordering Khazana Mahal royal courtyard")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1035.5, -2121.5, rotY=38.0, scale=1.04,
           why="Symmetrical sandstone flowerbed bordering Khazana Mahal royal courtyard")
    wb.add("handmade_p5w3.fort.mashaal_brazier.a", 1028.8, -2118.5, rotY=38.0, scale=0.98,
           variant="golden_diya", why="Forged-iron ceremonial brazier illuminating Khazana Mahal courtyard")
    wb.add("vegetation.planter.sandstone_trough", 1035.8, -2116.5, rotY=128.0, scale=1.05,
           why="Sandstone courtyard planter along Khazana Mahal arcade")


def fix_9_amer_rd_hotels_n(wb: Pass4Builder):
    # Remove disconnected mid-road wall slabs & car-clipping awning in z07_s01 (cam 1448,-2640 hdg 178)
    for (ref, rx, rz) in [
        ("walls_gates.wall.pink_weathered.h250_w3", 1449.2, -2629.5),
        ("soft_cloth.awning.striped_shop_200.a", 1445.6, -2629.2),
        ("walls_gates.wall.brick_painted.h220_w3", 1451.1, -2622.2),
        ("walls_gates.wall.brick_painted.h220_w3", 1449.6, -2617.7),
        ("signage.shop.saloon.a", 1449.6, -2617.7),
        ("walls_gates.wall.brick_painted.h220_w3", 1453.3, -2618.0),
        ("walls_gates.wall.pink_fresh.h220_w3", 1459.6, -2622.5),
        ("walls_gates.wall.pink_fresh.h250_w3", 1462.5, -2642.3),
        ("rooftop.tank.sintex.1000l", 1462.5, -2642.3),
    ]:
        wb.remove_near("c13_3", ref, rx, rz, radius=2.5)
    # Build coherent dual-sided Amer Road Heritage Hotel Boulevard (x~1434 west, x~1462 east)
    for i, zpos in enumerate([-2631.0, -2618.0, -2605.0]):
        var_w = ["jaipur_geru", "ochre_haveli", "sandstone_bazaar"][i % 3]
        var_e = ["ochre_haveli", "jaipur_geru", "sandstone_bazaar"][i % 3]
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", 1434.0, zpos, rotY=90.0, scale=0.98,
               variant=var_w, why="Amer Road hotel strip west-side Jaipur heritage veranda block")
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", 1462.5, zpos, rotY=270.0, scale=0.98,
               variant=var_e, why="Amer Road hotel strip east-side Jaipur heritage veranda block")
    # Lush boulevard trees, stalls & planters along both curbs
    wb.add("vegetation.tree.gulmohar.boulevard_hero", 1456.5, -2630.0, rotY=30.0, scale=1.04,
           why="Crimson Gulmohar hero tree framing Amer Road hotel boulevard east curb")
    wb.add("vegetation.tree.amaltas.boulevard", 1456.5, -2612.0, rotY=110.0, scale=1.04,
           why="Golden Amaltas tree shading Amer Road hotel strip")
    wb.add("market.cart.chai.tapri.a", 1455.5, -2626.0, rotY=270.0, scale=1.02,
           why="Bustling masala chai tapri serving Amer Road hotel tourists")
    wb.add("market.cart.flower.garland.a", 1440.5, -2615.0, rotY=90.0, scale=1.0,
           why="Marigold flower stall along Amer Road hotel sidewalk")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1455.5, -2634.5, rotY=0.0, scale=1.04,
           why="Sandstone boulevard planter along Amer Road hotel strip")


def fix_10_amer_rd_hotels_s(wb: Pass4Builder):
    # Remove mid-boulevard road-blocking white wall panel in z07_s02 (cam 1458,-2240 hdg 180)
    wb.remove_near("c13_4", "walls_gates.wall.lime_white.h250_w3", 1459.9, -2220.7, radius=2.5)
    # Enrich both sidewalks with veranda shops, trees, carts & planters
    wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", 1442.0, -2209.0, rotY=90.0, scale=0.98,
           variant="ochre_haveli", why="Amer Road south west-side heritage veranda hotel frontage")
    wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", 1474.0, -2209.0, rotY=270.0, scale=0.98,
           variant="jaipur_geru", why="Amer Road south east-side heritage veranda hotel frontage")
    wb.add("market.cart.chai.tapri.a", 1449.5, -2228.0, rotY=90.0, scale=1.02,
           why="Amer Road south sidewalk chai tapri stall")
    wb.add("market.cart.sweet.jalebi.a", 1466.5, -2216.0, rotY=270.0, scale=1.02,
           why="Jaipur hot jalebi sweet cart along Amer Road south bazaar")
    wb.add("vegetation.tree.amaltas.boulevard", 1449.5, -2215.0, rotY=45.0, scale=1.05,
           why="Golden Amaltas boulevard shade tree along Amer Road south")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1449.8, -2232.0, rotY=0.0, scale=1.04,
           why="Sandstone flowerbed accenting Amer Road south sidewalk")
    wb.add("vegetation.flowerbed.palace_sandstone_2m", 1466.2, -2232.0, rotY=0.0, scale=1.04,
           why="Paired sandstone flowerbed accenting Amer Road south sidewalk")


def fix_11_marriage_garden(wb: Pass4Builder):
    # Remove overlapping foreground wooden arch & lone disconnected wall panels in z07_s03
    wb.remove_near("c13_4", "lights.festive.arch.gate.a", 1389.7, -2179.0, radius=2.5)
    wb.remove_near("c13_4", "walls_gates.wall.pink_weathered.h220_w3", 1389.3, -2175.1, radius=2.5)
    wb.remove_near("c13_4", "walls_gates.wall.pink_fresh.h250_w3", 1382.5, -2174.9, radius=2.5)
    # Symmetrical continuous pink Jaipur compound walls flanking the grand marriage garden gate (1400,-2179)
    wb.add_line("walls_gates.wall.pink_fresh.h250_w3", 1400.0, -2198.0, 1400.0, -2186.5,
                scale=1.04, why="Continuous north compound wall flanking Parasrampuri marriage garden gate")
    wb.add_line("walls_gates.wall.pink_fresh.h250_w3", 1400.0, -2171.5, 1400.0, -2160.0,
                scale=1.04, why="Continuous south compound wall flanking Parasrampuri marriage garden gate")
    # Lush festive framing trees & royal wedding canopy inside the courtyard
    wb.add("handmade_p5w3.fort.royal_canopy.a", 1413.5, -2179.0, rotY=270.0, scale=1.08,
           why="Festive Rajput wedding mandap canopy visible inside Parasrampuri marriage garden")
    wb.add("vegetation.tree.gulmohar.boulevard_hero", 1404.5, -2190.5, rotY=45.0, scale=1.08,
           why="Crimson Gulmohar tree framing marriage garden north wing")
    wb.add("vegetation.tree.amaltas.boulevard", 1404.5, -2167.5, rotY=135.0, scale=1.08,
           why="Golden Amaltas tree framing marriage garden south wing")
    wb.add("vegetation.tree.pruned.ashoka_tall", 1397.5, -2188.5, rotY=0.0, scale=1.06,
           why="Ashoka cypress flanking marriage garden entrance")
    wb.add("vegetation.tree.pruned.ashoka_tall", 1397.5, -2169.5, rotY=0.0, scale=1.06,
           why="Symmetrical Ashoka cypress flanking marriage garden entrance")
    # Background Jaipur veranda buildings behind the marriage garden so horizon is rich & urban
    for i, zpos in enumerate([-2194.0, -2179.0, -2164.0]):
        var = ["jaipur_geru", "ochre_haveli", "sandstone_bazaar"][i % 3]
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", 1425.0, zpos, rotY=270.0, scale=1.0,
               variant=var, why="Parasrampuri marriage garden banquet hall & backdrop veranda")


def fix_12_gujarghati_bazaar(wb: Pass4Builder):
    # Remove lone mid-plaza vertical stone slab in z07_s04 (cam 1390,-2710 hdg 150)
    wb.remove_near("c13_3", "walls_gates.wall.stone_rubble.h220_w3", 1392.1, -2701.5, radius=2.5)
    # Build dense, authentic Pink City Gujarghati bazaar corridor on BOTH sides of the road
    # Left/East side of street
    for i, (bx, bz) in enumerate([(1407.5, -2704.0), (1414.0, -2693.0), (1420.5, -2682.0)]):
        var = ["jaipur_geru", "ochre_haveli", "sandstone_bazaar"][i % 3]
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", bx, bz, rotY=240.0, scale=0.96,
               variant=var, why="Gujarghati Bazaar east-side Jaipur arcaded veranda shopfront")
    # Right/West side of street
    for i, (bx, bz) in enumerate([(1385.5, -2695.0), (1391.5, -2684.0), (1398.0, -2673.0)]):
        var = ["ochre_haveli", "jaipur_geru", "sandstone_bazaar"][i % 3]
        wb.add("handmade_p5w3.bazaar.jaipur_veranda_block.a", bx, bz, rotY=60.0, scale=0.96,
               variant=var, why="Gujarghati Bazaar west-side Jaipur arcaded veranda shopfront")
    # Lively market stalls, carts, shade trees & warm heritage lamps
    wb.add("market.struct.bamboo.stall.a", 1391.0, -2699.0, rotY=60.0, scale=1.02,
           why="Gujarghati Bazaar cloth and handicraft bamboo stall")
    wb.add("market.cart.chai.tapri.a", 1403.0, -2699.5, rotY=240.0, scale=1.02,
           why="Gujarghati Bazaar corner masala chai tapri")
    wb.add("market.cart.bangle.a", 1395.0, -2689.5, rotY=60.0, scale=1.04,
           why="Jaipur lac bangle vendor cart in Gujarghati Bazaar")
    wb.add("market.cart.thela.fruit.b", 1407.5, -2687.5, rotY=240.0, scale=1.02,
           why="Fresh fruit thela cart in Gujarghati Bazaar")
    wb.add("vegetation.tree.amaltas.boulevard", 1404.5, -2708.5, rotY=30.0, scale=1.04,
           why="Golden Amaltas shade tree framing Gujarghati Bazaar intersection")
    wb.add("vegetation.tree.gulmohar.boulevard_hero", 1388.5, -2680.0, rotY=150.0, scale=1.02,
           why="Crimson Gulmohar shade tree crowning Gujarghati Bazaar street")
    wb.add("lights.post.heritage.lantern.double.a", 1394.5, -2702.5, rotY=60.0, scale=1.02,
           variant="charcoal_black", why="Gujarghati Bazaar heritage double lantern street light")
    wb.add("lights.post.heritage.lantern.double.a", 1405.5, -2693.5, rotY=240.0, scale=1.02,
           variant="bronze_patina", why="Gujarghati Bazaar east heritage double lantern street light")


def main():
    wb = Pass4Builder()
    fix_1_subhat_niwas(wb)
    fix_2_aram_mandir(wb)
    fix_3_awani_darwaza(wb)
    fix_4_amer_overlook(wb)
    fix_5_toll_naka(wb)
    fix_6_amer_rd_c13_1(wb)
    fix_7_khazana_mahal_ext(wb)
    fix_8_khazana_mahal_court(wb)
    fix_9_amer_rd_hotels_n(wb)
    fix_10_amer_rd_hotels_s(wb)
    fix_11_marriage_garden(wb)
    fix_12_gujarghati_bazaar(wb)
    wb.save_all()
    print(f"Pass 4 complete: +{wb.added} added, -{wb.removed} removed, {wb.skipped} collision-skipped")


if __name__ == "__main__":
    main()
