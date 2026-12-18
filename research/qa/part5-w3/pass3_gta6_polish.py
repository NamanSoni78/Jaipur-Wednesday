#!/usr/bin/env python3
"""
Pass 3 GTA-6 Visual Craft, Architectural Closure & Aravalli Horizon Overhaul
for Part 5 Work Order 3 (z03: Jaigarh Fort Crown + z07: Khazana Valley & Lake North).

Addresses all 12 visual defects identified during the Pass-3 native-vision audit:
  1. Jaivana Bastion (c11_0, z03_h01): remove sightline-blocking brazier + seal backdrop rampart gaps.
  2. Dungar Darwaza (c11_0, z03_h04): remove jarring pink lamp & floating dirt jaali + seal flanking wall gaps.
  3. Diya Burj (c11_0, z03_h05): remove floating rooftop chhatri + enclose background void with fort curtain wall.
  4. Rainwater Tanka (c11_1, z03_h10): build monumental triple rainwater tanka reservoir complex in camera view.
  5. Amer Overlook (c12_0, z03_h15): clear buried slope clutter + build deep-foundation cliff-edge bastion terrace.
  6. Charan Mandir (c10_1, z03_h16): build authentic Nagara shikhara hilltop temple courtyard & sacred grove.
  7. Man Sagar North Ghats (c13_4, z07_l04..l06): orient low-profile ghat steps eastward toward lake (0 occlusion).
  8. Lake Rd Gateway (c13_2, z03_s03): transform empty gray plaza into dual-sided Jaipur terracotta veranda corridor.
  9. Khazana Village North (c12_3, z07_s05): transform empty lawn into Rajasthani valley village & chowk.
 10. Khazana Orchard (c12_3, z07_s06): transform single boulder into lush 38-tree mango/neem orchard & farmstead.
 11. Lake North Vista (c13_4/c12_4, z07_sky02): fill barren gray foreground with coherent Pink-City lakefront blocks.
 12. Aravalli Hills & Ridge Walls (z03_sky01/02, z03_s02, z07_sky01): ~180 Aravalli trees/boulders + ridge fort walls.

100% idempotent (strips prior `[P5W3-P3]` tagged placements before rebuilding).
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
P3_TAG = "[P5W3-P3] "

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


class Pass3Builder:
    def __init__(self):
        self.chunks = {}
        self.boxes = {}
        self.added = 0
        self.skipped = 0
        self.removed = 0
        self.modified = 0
        for ch in sorted(OWNED_CHUNKS):
            z = zone_for_chunk(ch)
            path = os.path.join(REPO, "public", "world", "part2", z, "chunks", f"{ch}.json")
            with open(path) as f:
                data = json.load(f)
            before = len(data["placements"])
            data["placements"] = [
                p for p in data["placements"]
                if not str(p.get("why", "")).startswith(P3_TAG)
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
            variant: str = None, why: str = "", allow_near_jaivana: bool = False,
            nudge: bool = True, max_nudge: float = 3.2, ignore_collision: bool = False) -> bool:
        if ref not in CATALOG:
            raise KeyError(f"Catalog ref not found: {ref}")
        scale = max(0.88, min(1.14, float(scale)))
        offsets = [(0.0, 0.0)]
        if nudge:
            for r in (0.9, 1.8, max_nudge):
                for ang in range(0, 360, 45):
                    offsets.append((r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))))

        for ox, oz in offsets:
            tx, tz = x + ox, z + oz
            if not allow_near_jaivana:
                if math.hypot(tx - JAIVANA_CENTER[0], tz - JAIVANA_CENTER[1]) < JAIVANA_BUFFER_M:
                    continue
            ch = chunk_for(tx, tz)
            if ch not in OWNED_CHUNKS:
                continue
            ty = safe_ground_y(tx, tz)
            box = aabb_of(ref, (tx, ty, tz), rotY, scale)
            if not ignore_collision and self._collides(ch, box):
                continue
            entry = {
                "ref": ref,
                "pos": [round(tx, 3), ty, round(tz, 3)],
                "rotY": round(rotY % 360.0, 2),
                "scale": round(scale, 3),
                "src": "new",
                "why": P3_TAG + why,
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


def fix_1_jaivana_bastion(wb: Pass3Builder):
    # Remove the sightline-blocking brazier right in front of camera z03_h01 (522,-3922 -> 42 deg)
    wb.remove_near("c11_0", "handmade_p5w3.fort.mashaal_brazier.a", 526.0, -3927.5, radius=3.5)
    # Seal backdrop rampart gaps behind Jaivana (north-east & north-west rim)
    wb.add_line("heritage.fort.wall.section.b", 532.0, -3961.5, 563.0, -3961.5,
                scale=1.08, variants=["buff_sandstone", "aged_ochre"],
                why="Continuous Jaigarh north backdrop rampart wall sealing gaps behind Jaivana")
    wb.add_line("heritage.fort.wall.section.b", 563.5, -3960.0, 563.5, -3930.0,
                scale=1.08, variants=["aged_ochre", "buff_sandstone"],
                why="Continuous Jaigarh east backdrop rampart wall enclosing Jaivana terrace")
    wb.add("heritage.fort.bastion.round.full.a", 564.5, -3962.0, rotY=45.0, scale=1.08,
           variant="buff_sandstone", why="Corner round fort bastion anchoring Jaivana northeast skyline")
    wb.add("heritage.fort.bastion.round.full.a", 528.0, -3962.0, rotY=315.0, scale=1.05,
           variant="aged_ochre", why="Corner round fort bastion anchoring Jaivana northwest skyline")
    # Reposition clean forged-iron brazier slightly left of cannon frame so it accents without blocking
    wb.add("handmade_p5w3.fort.mashaal_brazier.a", 521.5, -3930.5, rotY=35.0, scale=1.02,
           variant="amber_flame", why="Forged-iron ceremonial mashaal framing Jaivana approach cleanly")


def fix_2_dungar_darwaza(wb: Pass3Builder):
    # Remove jarring bright pink lamp & stray floating ground jaali window
    wb.remove_near("c11_0", "lights.post.heritage.chhatri.a", 450.2, -3919.5, radius=2.5, variant="jaipur_pink")
    wb.remove_near("c11_0", "windows.arch.mughal_pointed_jaali.a", 460.4, -3911.8, radius=2.5)
    # Replace with warm sandstone heritage lantern post
    wb.add("lights.post.heritage.lantern.hex.a", 449.8, -3919.2, rotY=48.0, scale=1.04,
           why="Warm sandstone heritage hex lantern replacing off-palette pink lamp at Dungar Darwaza")
    # Seal vertical wall gaps flanking Dungar Darwaza gate (455.7, -3926.1)
    for bx, bz, rot in [
        (447.2, -3924.2, 42.0),
        (463.8, -3927.5, 48.0),
        (442.0, -3919.5, 40.0),
        (468.5, -3931.5, 52.0),
    ]:
        wb.add("heritage.fort.bastion.square.full.a", bx, bz, rotY=rot, scale=1.06,
               variant="buff_sandstone",
               why="Flanking square sandstone bastion sealing Dungar Darwaza curtain wall joints")
    wb.add("handmade_p5w3.fort.mashaal_brazier.a", 452.2, -3920.0, rotY=48.0, scale=1.0,
           variant="golden_diya", why="Dungar Darwaza left forged-iron entry mashaal")
    wb.add("handmade_p5w3.fort.mashaal_brazier.a", 459.4, -3920.8, rotY=48.0, scale=1.0,
           variant="amber_flame", why="Dungar Darwaza right forged-iron entry mashaal")
    wb.add("street.bench.stone.slab.a", 448.0, -3915.0, rotY=135.0, scale=1.05,
           why="Sandstone visitor resting bench along Dungar Darwaza approach")


def fix_3_diya_burj(wb: Pass3Builder):
    # Remove floating rooftop chhatri at (520.0, 227.5, -3813.9)
    wb.remove_near("c11_0", "heritage.chhatri.rooftop.small.a", 520.0, -3813.9, radius=3.0)
    # Enclose the open gray void behind Diya Burj (cam 502,-3800 looking 52 deg toward 525..565, -3815..-3855)
    wb.add_line("heritage.fort.wall.section.a", 514.0, -3824.0, 558.0, -3850.0,
                scale=1.10, variants=["buff_sandstone", "aged_ochre"],
                why="Jaigarh upper curtain rampart enclosing background skyline behind Diya Burj")
    wb.add_line("heritage.fort.wall.section.a", 530.0, -3808.0, 562.0, -3834.0,
                scale=1.08, variants=["aged_ochre", "buff_sandstone"],
                why="Jaigarh east inner rampart wall framing Diya Burj watchtower courtyard")
    wb.add("heritage.fort.bastion.round.full.a", 538.0, -3837.0, rotY=52.0, scale=1.12,
           variant="buff_sandstone", why="Diya Burj background round fort bastion breaking horizon")
    wb.add("heritage.fort.bastion.round.full.a", 556.0, -3847.0, rotY=60.0, scale=1.12,
           variant="aged_ochre", why="Far northeast ridge fort bastion behind Diya Burj")
    wb.add("heritage.fort.watchtower.top.b", 532.0, -3818.0, rotY=48.0, scale=1.08,
           variant="buff_sandstone", why="Secondary Jaigarh watchtower turret flanking Diya Burj")
    wb.add("heritage.fort.flagpole.a", 525.0, -3817.5, rotY=20.0, scale=1.12,
           why="Kachwaha royal fort flagpole beside Diya Burj")
    for tx, tz, ref in [
        (512.0, -3818.0, "vegetation.tree.neem.gnarled"),
        (526.0, -3806.0, "vegetation.tree.kikar.mature_wide"),
        (542.0, -3824.0, "vegetation.tree.neem.mature"),
        (548.0, -3838.0, "vegetation.tree.kikar.umbrella"),
    ]:
        wb.add(ref, tx, tz, rotY=(tx * 17) % 360, scale=1.06,
               why="Aravalli hillside tree softening Diya Burj rampart backdrop")


def fix_4_rainwater_tanka(wb: Pass3Builder):
    # Camera z03_h10 at (666, -3532), heading 125 deg (looking SE toward 680..715, -3522..-3495)
    for x, z, r, v in [
        (686.0, -3517.0, 35.0, "monsoon_full"),
        (701.0, -3507.5, 36.5, "winter_clear"),
        (679.0, -3501.0, 125.0, "monsoon_full"),
    ]:
        wb.add("handmade_p5w3.fort.tanka_basin.a", x, z, rotY=r, scale=1.08, variant=v,
               why="Monumental Jaigarh stepped rainwater harvesting tanka reservoir basin")
    # Framing sandstone merlon parapet walls & pavilions
    wb.add_line("heritage.fort.merlon.run.a", 674.0, -3525.0, 709.0, -3501.0,
                scale=1.04, variants=["buff_sandstone", "aged_ochre"],
                why="Crenellated sandstone catchment channel parapet framing tanka reservoirs")
    wb.add("heritage.chhatri.dome4.a", 693.5, -3522.0, rotY=35.0, scale=1.08,
           variant="buff_sandstone", why="Jaigarh waterworks inspection chhatri pavilion overlooking tankas")
    wb.add("heritage.chhatri.dome4.a", 672.0, -3509.0, rotY=125.0, scale=1.05,
           variant="jaipur_pink", why="West catchment chhatri pavilion beside Jaigarh tanka")
    wb.add("heritage.water.well.covered.a", 677.5, -3517.5, rotY=45.0, scale=1.06,
           why="Covered sandstone filtration draw-well feeding Jaigarh tanka complex")
    for lx, lz in [(676.0, -3523.0), (692.0, -3511.0), (685.0, -3496.0), (705.0, -3515.0)]:
        wb.add("lights.post.heritage.lantern.hex.a", lx, lz, rotY=35.0, scale=1.04,
               why="Warm heritage sandstone lamp illuminating Jaigarh rainwater tanka deck")
    for bx, bz in [(679.0, -3523.5), (696.0, -3516.0)]:
        wb.add("street.bench.stone.slab.a", bx, bz, rotY=125.0, scale=1.04,
               why="Carved stone viewing bench overlooking Jaigarh rainwater reservoir")
    for tx, tz, ref in [
        (670.0, -3518.0, "vegetation.tree.neem.mature"),
        (698.0, -3523.0, "vegetation.tree.peepal.mature"),
        (712.0, -3504.0, "vegetation.tree.neem.old_spreading"),
        (686.0, -3491.0, "vegetation.tree.kikar.mature_wide"),
        (668.0, -3498.0, "vegetation.tree.amaltas.mature"),
    ]:
        wb.add(ref, tx, tz, rotY=(tx * 13) % 360, scale=1.08,
               why="Lush shade tree framing Jaigarh rainwater tanka hillside")


def fix_5_amer_overlook(wb: Pass3Builder):
    # Remove buried slope clutter in front of z03_h15 (cam 1076,-3982 looking 35 deg)
    wb.remove_near("c12_0", "signage.wallart.map.milestone.a", 1080.0, -3983.5, radius=3.5)
    wb.remove_near("c12_0", "street.bench.stone.slab.d", 1091.6, -3982.9, radius=3.5)
    wb.remove_near("c12_0", "heritage.haveli.parapet.jali.a", 1084.1, -3983.4, radius=3.5)
    # Place deep-foundation cliff-edge bastion terrace deck right at the overlook rim
    wb.add("handmade_p5w3.fort.overlook_bastion_deck.a", 1086.0, -3993.0, rotY=35.0, scale=1.08,
           variant="amber_ridge",
           why="Deep-foundation battered sandstone cliff-edge bastion deck at Amer Valley Overlook")
    # Flanking retaining rampart walls & royal viewing canopy
    wb.add("heritage.fort.wall.section.a", 1075.5, -3996.0, rotY=125.0, scale=1.08,
           variant="buff_sandstone", why="West cliff-edge retaining fort parapet flanking Amer Overlook")
    wb.add("heritage.fort.wall.section.a", 1096.5, -3988.0, rotY=125.0, scale=1.08,
           variant="aged_ochre", why="East cliff-edge retaining fort parapet flanking Amer Overlook")
    wb.add("handmade_p5w3.fort.royal_canopy.a", 1083.0, -3986.5, rotY=35.0, scale=1.02,
           variant="amber_saffron", why="Royal sandstone & silk viewing pavilion on Amer Overlook terrace")
    wb.add("handmade_p5w3.fort.mashaal_brazier.a", 1081.0, -3990.0, rotY=35.0, scale=1.02,
           variant="amber_flame", why="Forged-iron watchfire mashaal flanking Amer Overlook deck")
    wb.add("handmade_p5w3.fort.mashaal_brazier.a", 1091.5, -3988.5, rotY=35.0, scale=1.02,
           variant="golden_diya", why="Forged-iron watchfire mashaal flanking Amer Overlook deck")
    for tx, tz, ref in [
        (1070.0, -3991.0, "vegetation.tree.kikar.mature_wide"),
        (1099.0, -3984.0, "vegetation.tree.neem.gnarled"),
        (1094.0, -3997.0, "vegetation.rock.boulder_large_aravalli"),
        (1073.0, -3999.0, "vegetation.rock.boulder_crag_3m"),
    ]:
        wb.add(ref, tx, tz, rotY=(tx * 19) % 360, scale=1.08,
               why="Aravalli cliff framing vegetation & crag boulders at Amer Overlook")


def fix_6_charan_mandir(wb: Pass3Builder):
    # Camera z03_h16 at (304, -3218), heading 52 deg (looking NE toward 316..345, -3226..-3250)
    # Hero Charan Mandir Nagara Shikhara temple
    wb.add("handmade_p5w3.temple.charan_mandir.a", 326.0, -3235.0, rotY=232.0, scale=1.12,
           variant="ochre_hill_shrine",
           why="Charan Mandir hilltop Nagara shikhara temple hero sanctuary on Nahargarh-Jaigarh ridge")
    # Grand entry torana, bell frame, Nandi mandap & deep stambhs
    wb.add("heritage.temple.torana.grand.a", 317.5, -3228.5, rotY=52.0, scale=1.08,
           variant="buff_sandstone", why="Charan Mandir carved stone entry torana archway")
    wb.add("heritage.temple.deep.stambh.a", 320.5, -3233.5, rotY=52.0, scale=1.08,
           why="Charan Mandir carved sandstone oil-lamp deep stambh pillar left")
    wb.add("heritage.temple.deep.stambh.a", 323.5, -3229.0, rotY=52.0, scale=1.08,
           why="Charan Mandir carved sandstone oil-lamp deep stambh pillar right")
    wb.add("heritage.temple.bell.frame.a", 319.5, -3230.2, rotY=52.0, scale=1.06,
           why="Charan Mandir brass temple bell frame at sanctum approach")
    wb.add("heritage.temple.nandi.mandap.a", 322.0, -3231.8, rotY=52.0, scale=1.04,
           why="Charan Mandir stone mandap pavilion facing garbhagriha")
    # Flanking courtyard chhatris & temple compound walls
    wb.add("heritage.chhatri.dome4.a", 318.0, -3240.0, rotY=45.0, scale=1.06,
           variant="jaipur_pink", why="Charan Mandir northwest courtyard sandstone chhatri")
    wb.add("heritage.chhatri.dome4.a", 334.0, -3229.0, rotY=55.0, scale=1.06,
           variant="buff_sandstone", why="Charan Mandir southeast courtyard sandstone chhatri")
    wb.add_line("heritage.temple.parapet.shikhara.a", 316.0, -3244.0, 338.0, -3244.0,
                scale=1.05, why="Charan Mandir north carved temple courtyard enclosure wall")
    wb.add_line("heritage.temple.parapet.shikhara.a", 338.0, -3243.0, 338.0, -3227.0,
                scale=1.05, why="Charan Mandir east carved temple courtyard enclosure wall")
    # Warm festive diya stands & heritage lamps
    for lx, lz in [(314.5, -3226.0), (319.0, -3224.5), (331.0, -3239.0), (322.0, -3239.5)]:
        wb.add("lights.festive.diya.stand.a", lx, lz, rotY=52.0, scale=1.10,
               why="Charan Mandir glowing brass diya lamp stand")
    wb.add("lights.post.heritage.lantern.hex.a", 313.0, -3229.0, rotY=52.0, scale=1.06,
           why="Charan Mandir approach heritage lantern post")
    wb.add("lights.post.heritage.lantern.hex.a", 329.0, -3225.0, rotY=52.0, scale=1.06,
           why="Charan Mandir courtyard heritage lantern post")
    # Sacred Peepal & Neem grove around temple
    for tx, tz, ref in [
        (312.5, -3235.5, "vegetation.tree.peepal.sacred_hero"),
        (333.5, -3243.5, "vegetation.tree.neem.old_spreading"),
        (341.0, -3233.0, "vegetation.tree.peepal.mature"),
        (325.0, -3246.5, "vegetation.tree.amaltas.mature"),
        (315.0, -3221.0, "vegetation.tree.neem.mature"),
    ]:
        wb.add(ref, tx, tz, rotY=(tx * 23) % 360, scale=1.08,
               why="Sacred Peepal/Neem temple grove framing Charan Mandir ridge")


def fix_7_lake_ghats_orientation(wb: Pass3Builder):
    # Orient all Pass-2 ghat_terrace_steps in c13_4 to rotY ~270 deg so low steps descend eastward into Man Sagar Lake
    _, data = wb.chunks["c13_4"]
    changed = 0
    for p in data["placements"]:
        if p["ref"] == "handmade_p5w3.lake.ghat_terrace_steps.a":
            old_r = float(p.get("rotY", 90.0))
            if 60.0 <= old_r <= 120.0:
                p["rotY"] = round((old_r + 180.0) % 360.0, 2)
                changed += 1
                wb.modified += 1
    if changed:
        wb._rebuild_boxes("c13_4")
    # Remove the 3 tall-backed baoli steps blocking z07_l04 (1546,-2150 -> east) and replace with low-profile ghat terrace
    for gz in (-2146.0, -2150.0, -2154.0):
        wb.remove_near("c13_4", "heritage.water.baoli.steps.straight.a", 1558.0, gz, radius=2.0)
    wb.add("handmade_p5w3.lake.ghat_terrace_steps.a", 1559.0, -2150.0, rotY=270.0, scale=1.06,
           variant="buff_ghat", why="Low-profile open-sightline Man Sagar Lake ghat steps framing Jal Mahal")


def fix_8_lake_rd_gateway(wb: Pass3Builder):
    # Camera z03_s03 at (1475, -2960), heading 175 deg (looking south down x=1476..1484, z=-2945..-2870)
    # Build coherent dual-sided Jaipur Pink-City terracotta veranda & haveli street corridor
    west_blocks = [
        (1464.5, -2940.0, 90.0, "handmade_p5w3.bazaar.jaipur_veranda_block.a", "jaipur_geru"),
        (1464.5, -2929.5, 90.0, "handmade_z26.bldg.bazaar_shophouse_2f.a", None),
        (1464.5, -2918.5, 90.0, "handmade_p5w3.bazaar.jaipur_veranda_block.a", "ochre_haveli"),
        (1464.0, -2905.5, 90.0, "handmade_z26.bldg.bani_haveli_3f.a", None),
        (1465.0, -2892.0, 90.0, "handmade_p5w3.bazaar.jaipur_veranda_block.a", "sandstone_bazaar"),
    ]
    east_blocks = [
        (1491.5, -2939.0, 270.0, "handmade_p5w3.bazaar.jaipur_veranda_block.a", "sandstone_bazaar"),
        (1492.0, -2928.0, 270.0, "handmade_z26.bldg.bazaar_shophouse_2f.a", None),
        (1491.5, -2916.5, 270.0, "handmade_p5w3.bazaar.jaipur_veranda_block.a", "jaipur_geru"),
        (1492.5, -2903.5, 270.0, "handmade_z26.bldg.bani_haveli_3f.a", None),
        (1491.5, -2890.0, 270.0, "handmade_p5w3.bazaar.jaipur_veranda_block.a", "ochre_haveli"),
    ]
    for x, z, r, ref, v in west_blocks + east_blocks:
        wb.add(ref, x, z, rotY=r, scale=1.06, variant=v,
               why="Lake Road Gateway Jaipur terracotta veranda & haveli bazaar frontage")

    # Monumental Jaipur gateway arch across the far end of the corridor
    wb.add("heritage.fort.gate.frame.a", 1478.5, -2882.0, rotY=0.0, scale=1.12,
           variant="jaipur_pink", why="Lake Road ceremonial Jaipur sandstone gateway arch")
    # Avenue shade trees, heritage streetlamps, street carts & parked autos
    for i, z in enumerate([-2946.0, -2933.0, -2920.0, -2907.0, -2894.0]):
        wb.add("lights.post.heritage.jalmahal.a", 1470.5, z, rotY=90.0, scale=1.05,
               why="Lake Road Gateway west heritage streetlamp")
        wb.add("lights.post.heritage.jalmahal.a", 1485.5, z - 4.0, rotY=270.0, scale=1.05,
               why="Lake Road Gateway east heritage streetlamp")
        tref = ["vegetation.tree.neem.tall_avenue", "vegetation.tree.amaltas.boulevard", "vegetation.tree.gulmohar.mature"][i % 3]
        wb.add(tref, 1469.5, z - 6.0, rotY=i * 53.0, scale=1.05,
               why="Lake Road Gateway avenue shade tree")
        wb.add(tref, 1486.5, z + 2.0, rotY=(i * 71.0 + 30.0) % 360, scale=1.05,
               why="Lake Road Gateway avenue shade tree")
    wb.add("market.cart.chai.tapri.a", 1471.0, -2937.0, rotY=90.0, scale=1.05,
           why="Roadside chai tapri energizing Lake Road Gateway")
    wb.add("market.cart.thela.fruit.b", 1484.5, -2931.0, rotY=270.0, scale=1.05,
           why="Color-rich fruit thela cart along Lake Road Gateway")
    wb.add("vehicles.auto.cng.green.a", 1472.5, -2926.0, rotY=175.0, scale=1.02,
           why="Parked Jaipur CNG auto-rickshaw along Lake Road Gateway curb")
    wb.add("vehicles.auto.cng.green.a", 1483.5, -2914.0, rotY=355.0, scale=1.02,
           why="Parked Jaipur CNG auto-rickshaw along Lake Road Gateway curb")


def fix_9_khazana_village_north(wb: Pass3Builder):
    # Camera z07_s05 at (1020, -2550), heading 110 deg (looking ESE toward 1034..1098, -2546..-2518)
    village_buildings = [
        (1042.0, -2545.0, 200.0, "handmade_z26.bldg.colony_bungalow_1f.a", None),
        (1056.0, -2541.0, 195.0, "handmade_p5w3.bazaar.jaipur_veranda_block.a", "ochre_haveli"),
        (1071.0, -2535.0, 205.0, "handmade_z26.bldg.bani_kothi_2f.a", None),
        (1046.0, -2526.0, 20.0, "handmade_z26.bldg.colony_bungalow_1f.a", None),
        (1062.0, -2521.0, 15.0, "handmade_z26.bldg.kiosk_shop_1f.a", None),
        (1078.0, -2524.0, 25.0, "handmade_p5w3.bazaar.jaipur_veranda_block.a", "jaipur_geru"),
    ]
    for x, z, r, ref, v in village_buildings:
        wb.add(ref, x, z, rotY=r, scale=1.04, variant=v,
               why="Khazana Valley Rajasthani village residence & veranda home")

    # Village compound walls
    wb.add_line("handmade_z26.bldg.compound_wall_kothi.a", 1035.0, -2549.0, 1051.0, -2546.0,
                scale=1.0, why="Khazana Village north courtyard stone compound wall")
    wb.add_line("handmade_z26.bldg.compound_wall_kothi.a", 1038.0, -2529.0, 1055.0, -2524.0,
                scale=1.0, why="Khazana Village south courtyard stone compound wall")

    # Village chowk life: open well, dhaba canopy, charpais, chai tapri, shrine, carts, rural lamps
    wb.add("heritage.water.well.open.a", 1052.0, -2534.0, rotY=20.0, scale=1.06,
           why="Khazana Village central community stone draw-well")
    wb.add("handmade_z05.highway.dhaba_charpai_canopy.a", 1064.0, -2529.0, rotY=110.0, scale=1.02,
           why="Khazana Village shaded gathering chaupal canopy")
    wb.add("street.misc.shrine.a", 1039.5, -2537.5, rotY=290.0, scale=1.08,
           why="Khazana Village roadside Hanuman/Shiva shrine")
    wb.add("market.cart.chai.tapri.a", 1048.5, -2537.0, rotY=200.0, scale=1.04,
           why="Khazana Village morning chai tapri stall")
    wb.add("market.cart.thela.veg.a", 1057.0, -2532.0, rotY=110.0, scale=1.04,
           why="Khazana Village fresh vegetable thela cart")
    for cx, cz, cr in [(1045.0, -2533.0, 20.0), (1059.0, -2526.0, 105.0)]:
        wb.add("furniture.charpai.rural_weathered", cx, cz, rotY=cr, scale=1.06,
               why="Traditional woven Rajasthani charpai outside village courtyard")
    for lx, lz in [(1038.0, -2541.0), (1054.0, -2537.0), (1070.0, -2528.0), (1048.0, -2529.0)]:
        wb.add("lights.post.solar.rural.a", lx, lz, rotY=20.0, scale=1.04,
               why="Warm rural solar streetlamp illuminating Khazana Village lane")
    # Lush village canopy trees
    for i, (tx, tz, ref) in enumerate([
        (1035.0, -2535.0, "vegetation.tree.peepal.sacred_hero"),
        (1049.0, -2547.0, "vegetation.tree.neem.old_spreading"),
        (1065.0, -2544.0, "vegetation.tree.mango.mature"),
        (1082.0, -2536.0, "vegetation.tree.neem.mature"),
        (1036.0, -2523.0, "vegetation.tree.gulmohar.mature"),
        (1054.0, -2518.0, "vegetation.tree.amaltas.mature"),
        (1073.0, -2516.0, "vegetation.tree.neem.tall_avenue"),
        (1088.0, -2526.0, "vegetation.tree.kikar.mature_wide"),
        (1094.0, -2538.0, "vegetation.tree.neem.mature"),
        (1041.0, -2553.0, "vegetation.tree.mango.courtyard"),
    ]):
        wb.add(ref, tx, tz, rotY=(i * 47.0) % 360, scale=1.06 + (i % 3) * 0.03,
               why="Khazana Village shade tree enriching Rajasthani rural silhouette")


def fix_10_khazana_orchard(wb: Pass3Builder):
    # Camera z07_s06 at (920, -2450), heading 65 deg (looking ENE toward 932..998, -2455..-2490)
    rng = random.Random(50310)
    orchard_refs = [
        "vegetation.tree.mango.orchard",
        "vegetation.tree.mango.mature",
        "vegetation.tree.mango.orchard",
        "vegetation.tree.neem.mature",
        "vegetation.tree.amaltas.mature",
        "vegetation.tree.date_palm.fruiting",
    ]
    # 40-tree lush semi-organic mango & neem farm orchard
    idx = 0
    for row in range(5):
        for col in range(8):
            tx = 935.0 + col * 8.0 + rng.uniform(-1.6, 1.6)
            tz = -2453.0 - row * 8.2 + rng.uniform(-1.6, 1.6)
            # Leave a clearing around the farm well & cottage
            if math.hypot(tx - 952.0, tz - (-2464.0)) < 7.5:
                continue
            ref = orchard_refs[idx % len(orchard_refs)]
            wb.add(ref, tx, tz, rotY=rng.uniform(0, 360), scale=rng.uniform(0.96, 1.13),
                   why="Khazana Valley irrigated mango & neem heritage orchard tree")
            idx += 1

    # Orchard farmstead clearing: caretaker cottage, stone well, chhatri, harvest crates & lamps
    wb.add("handmade_z26.bldg.colony_bungalow_1f.a", 960.0, -2469.0, rotY=245.0, scale=1.0,
           why="Khazana Orchard caretaker stone farmhouse")
    wb.add("heritage.water.well.open.a", 949.5, -2462.5, rotY=65.0, scale=1.06,
           why="Khazana Orchard stone irrigation draw-well")
    wb.add("heritage.chhatri.dome4.a", 954.0, -2458.5, rotY=65.0, scale=1.02,
           variant="buff_sandstone", why="Orchard garden sandstone resting chhatri beside irrigation well")
    wb.add("market.cart.thela.fruit.a", 945.0, -2460.0, rotY=150.0, scale=1.04,
           why="Fresh mango harvest wooden handcart in Khazana Orchard")
    wb.add("market.goods.produce.crate.mango.a", 947.2, -2460.5, rotY=40.0, scale=1.10,
           why="Stacked harvest mango crates beside orchard well")
    wb.add("furniture.charpai.bamboo_rope_summer", 951.5, -2466.0, rotY=65.0, scale=1.06,
           why="Orchard keeper woven bamboo charpai under mango shade")
    wb.add_line("handmade_z26.bldg.compound_wall_kothi.a", 932.0, -2448.0, 976.0, -2448.0,
                scale=1.0, why="Khazana Orchard south rubble/plaster farm boundary wall")
    for lx, lz in [(938.0, -2454.0), (950.0, -2459.0), (964.0, -2464.0)]:
        wb.add("lights.post.solar.park.a", lx, lz, rotY=65.0, scale=1.05,
               why="Warm solar garden lantern along Khazana Orchard path")
    for rx, rz in [(934.0, -2460.0), (944.0, -2474.0), (972.0, -2456.0)]:
        wb.add("vegetation.rock.boulder_sandstone", rx, rz, rotY=rx % 360, scale=1.08,
               why="Natural Aravalli sandstone outcrop boulder in Khazana Orchard")


def fix_11_lake_north_vista(wb: Pass3Builder):
    # Camera z07_sky02 at (1565, -2030), alt 55.34, heading 315 deg (looking NW across 1550..1460, -2045..-2140)
    vista_blocks = [
        (1542.0, -2056.0, 45.0, "handmade_p5w3.bazaar.jaipur_veranda_block.a", "jaipur_geru"),
        (1532.0, -2066.0, 45.0, "handmade_z26.bldg.bani_haveli_3f.a", None),
        (1521.0, -2077.0, 45.0, "handmade_p5w3.bazaar.jaipur_veranda_block.a", "sandstone_bazaar"),
        (1510.0, -2088.0, 45.0, "handmade_z26.bldg.sindhi_villa_2f.a", None),
        (1498.0, -2100.0, 45.0, "handmade_p5w3.bazaar.jaipur_veranda_block.a", "ochre_haveli"),
        (1486.0, -2112.0, 45.0, "handmade_z26.bldg.bani_kothi_2f.a", None),
        # Second parallel lakeside row
        (1528.0, -2046.0, 225.0, "handmade_z26.bldg.bani_kothi_2f.a", None),
        (1516.0, -2058.0, 225.0, "handmade_p5w3.bazaar.jaipur_veranda_block.a", "jaipur_geru"),
        (1504.0, -2070.0, 225.0, "handmade_z26.bldg.bani_haveli_3f.a", None),
        (1492.0, -2082.0, 225.0, "handmade_p5w3.bazaar.jaipur_veranda_block.a", "sandstone_bazaar"),
        (1480.0, -2094.0, 225.0, "handmade_z26.bldg.sindhi_villa_2f.a", None),
        (1468.0, -2106.0, 225.0, "handmade_p5w3.bazaar.jaipur_veranda_block.a", "ochre_haveli"),
    ]
    for x, z, r, ref, v in vista_blocks:
        wb.add(ref, x, z, rotY=r, scale=1.06, variant=v,
               why="Coherent Jaipur Pink-City lakefront urban block anchoring Lake North skyline")

    # Avenue trees & warm heritage streetlamps between the two rows
    tree_cycle = [
        "vegetation.tree.neem.tall_avenue",
        "vegetation.tree.gulmohar.mature",
        "vegetation.tree.date_palm.fruiting",
        "vegetation.tree.amaltas.boulevard",
        "vegetation.tree.pruned.ashoka_tall",
    ]
    for i in range(12):
        t = i / 11.0
        tx = 1545.0 - t * 82.0
        tz = -2046.0 - t * 68.0
        wb.add(tree_cycle[i % len(tree_cycle)], tx, tz, rotY=i * 37.0, scale=1.08,
               why="Lake North urban avenue shade tree greening aerial vista")
        wb.add(tree_cycle[(i + 2) % len(tree_cycle)], tx - 14.0, tz + 10.0, rotY=i * 61.0, scale=1.06,
               why="Lake North courtyard tree greening aerial vista")
        if i % 2 == 0:
            wb.add("lights.post.heritage.jalmahal.a", tx - 5.0, tz - 4.0, rotY=45.0, scale=1.06,
                   why="Warm Jal Mahal heritage boulevard streetlamp in Lake North district")


def fix_12_aravalli_hills_and_ridge_walls(wb: Pass3Builder):
    # Add ~180 natural Aravalli trees & boulders + continuous fort ridge defense walls
    # across the visible bald hills of z03_sky01, z03_sky02, z03_s02, and z07_sky01.
    rng = random.Random(50312)
    hill_trees = [
        "vegetation.tree.kikar.mature_wide",
        "vegetation.tree.kikar.umbrella",
        "vegetation.tree.kikar.dry_scrub",
        "vegetation.tree.neem.gnarled",
        "vegetation.tree.neem.mature",
        "vegetation.tree.peepal.mature",
        "vegetation.tree.amaltas.mature",
    ]
    hill_rocks = [
        "vegetation.rock.boulder_large_aravalli",
        "vegetation.rock.boulder_crag_3m",
        "vegetation.rock.boulder_sandstone",
    ]

    # 4 hillside reforestation zones aligned directly to the 4 skyline/slope camera frustums:
    # (cx, cz, rx, rz, count, label)
    forest_zones = [
        # z03_sky01 (1420,-3520 looking W 265 deg -> x=1120..1380, z=-3620..-3440)
        (1250.0, -3530.0, 125.0, 85.0, 52, "Jaigarh east Aravalli slope forest (z03_sky01)"),
        # z03_sky02 (620,-2850 looking N 355 deg -> x=500..740, z=-3160..-2900)
        (620.0, -3030.0, 115.0, 120.0, 48, "Jaigarh south Aravalli hill slope forest (z03_sky02)"),
        # z03_s02 (1465,-3380 looking S 185 deg -> x=1380..1540, z=-3360..-3160)
        (1460.0, -3260.0, 75.0, 95.0, 38, "Amer-Jaigarh eastern hill road Aravalli scrub (z03_s02)"),
        # z07_sky01 (560,-2450 looking E 95 deg -> x=620..920, z=-2560..-2360)
        (770.0, -2460.0, 145.0, 95.0, 48, "Khazana Valley western Aravalli foothills (z07_sky01)"),
    ]
    for cx, cz, rx, rz, count, label in forest_zones:
        for i in range(count):
            x = cx + rng.uniform(-rx, rx)
            z = cz + rng.uniform(-rz, rz)
            if i % 5 == 0:
                ref = hill_rocks[i % len(hill_rocks)]
            else:
                ref = hill_trees[i % len(hill_trees)]
            wb.add(ref, x, z, rotY=rng.uniform(0, 360), scale=rng.uniform(0.95, 1.14),
                   why=label, nudge=False)

    # Continuous defensive Jaigarh fort ridge walls & watchtower bastions along visible crests!
    # Ridge A: visible from z03_sky01 (1420,-3520 looking W)
    wb.add_line("heritage.fort.wall.section.a", 1295.0, -3565.0, 1220.0, -3495.0,
                scale=1.12, variants=["buff_sandstone", "aged_ochre"],
                why="Jaigarh eastern defensive ridge curtain wall visible in skyline")
    wb.add("heritage.fort.bastion.round.full.a", 1295.0, -3565.0, rotY=85.0, scale=1.14,
           variant="buff_sandstone", why="Jaigarh eastern ridge watchtower bastion")
    wb.add("heritage.fort.bastion.round.full.a", 1220.0, -3495.0, rotY=85.0, scale=1.14,
           variant="aged_ochre", why="Jaigarh central ridge watchtower bastion")
    wb.add("heritage.fort.watchtower.top.a", 1258.0, -3530.0, rotY=85.0, scale=1.12,
           variant="buff_sandstone", why="Jaigarh mid-ridge watchtower silhouette")

    # Ridge B: visible from z03_sky02 (620,-2850 looking N)
    wb.add_line("heritage.fort.wall.section.a", 555.0, -3045.0, 685.0, -3055.0,
                scale=1.12, variants=["buff_sandstone", "aged_ochre"],
                why="Jaigarh southern outer defensive ridge wall crowning hilltop skyline")
    wb.add("heritage.fort.bastion.round.full.a", 555.0, -3045.0, rotY=180.0, scale=1.14,
           variant="buff_sandstone", why="Jaigarh southwest hilltop bastion")
    wb.add("heritage.fort.bastion.round.full.a", 620.0, -3050.0, rotY=180.0, scale=1.14,
           variant="aged_ochre", why="Jaigarh south-central hilltop bastion")
    wb.add("heritage.fort.bastion.round.full.a", 685.0, -3055.0, rotY=180.0, scale=1.14,
           variant="buff_sandstone", why="Jaigarh southeast hilltop bastion")
    wb.add("heritage.fort.watchtower.top.a", 620.0, -3060.0, rotY=180.0, scale=1.12,
           variant="buff_sandstone", why="Jaigarh southern crest watchtower silhouette")

    # Ridge C: eastern cliff watchpost visible from z03_s02 (1465,-3380 looking S)
    wb.add_line("heritage.fort.wall.section.a", 1420.0, -3290.0, 1455.0, -3255.0,
                scale=1.10, variants=["buff_sandstone", "aged_ochre"],
                why="Eastern hill defensive retaining wall overlooking Amer-Jaigarh descent")
    wb.add("heritage.fort.bastion.round.full.a", 1438.0, -3272.0, rotY=135.0, scale=1.12,
           variant="buff_sandstone", why="Eastern descent watch bastion overlooking slope road")


def main():
    wb = Pass3Builder()
    fix_1_jaivana_bastion(wb)
    fix_2_dungar_darwaza(wb)
    fix_3_diya_burj(wb)
    fix_4_rainwater_tanka(wb)
    fix_5_amer_overlook(wb)
    fix_6_charan_mandir(wb)
    fix_7_lake_ghats_orientation(wb)
    fix_8_lake_rd_gateway(wb)
    fix_9_khazana_village_north(wb)
    fix_10_khazana_orchard(wb)
    fix_11_lake_north_vista(wb)
    fix_12_aravalli_hills_and_ridge_walls(wb)
    wb.save_all()
    print(f"Pass 3 complete: added={wb.added}, removed={wb.removed}, modified={wb.modified}, skipped_overlap={wb.skipped}")


if __name__ == "__main__":
    main()
