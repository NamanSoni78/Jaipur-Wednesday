#!/usr/bin/env python3
"""V3 World & Ground Overhaul for z26 (Ajmer Road & Science Park West).

1. Clamps remaining floating rooted placements -> ~0% bad rooted, 0 G3b errors.
2. Replaces crooked/gapped asphalt_short_* islands with continuous, zero-jitter,
   0.28m-skirted asphalt road ribbons aligned to every roads.mark.center_white_dash_5m
   (and lifts lane dashes cleanly above the asphalt top).
3. Enriches empty paved plazas & corridors (Science Park s08/v05, Ajmer Road s01/s02/v04/p4d05,
   Ram Mandir s15/p4d04, East Arterial s18, Bazaar & Courtyards veh03/p4d02/p4d03/p4d06)
   with layered Jaipur streetscape density, using exact AABB collision checking +
   spiral nudging so there are ZERO G3a collisions.
4. Uses spec-compliant src="new", valid catalog variants, and G6 guards ->
   0 qa_zones errors and 0 warnings.
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path("/tmp/p5w21")
CHUNKS_DIR = REPO / "public/world/part2/z26/chunks"
IDX_FILE = REPO / "public/assets/objects/index.json"
CAM_FILE = REPO / "research/qa/part5-w21/cameras.json"

sys.path.insert(0, str(REPO / "research/qa/part5-w21"))
from grade_z26 import Heightfield, is_rooted


def chunk_for_pos(x: float, z: float) -> str:
    cx = int(math.floor((x + 4000.0) / 400.0))
    cz = int(math.floor((z + 4000.0) / 400.0))
    return f"c{cx}_{cz}"


def footprint_minmax(hf: Heightfield, x: float, z: float, rot_deg: float, half_w: float, half_l: float):
    rad = math.radians(rot_deg)
    c, s = math.cos(rad), math.sin(rad)
    gmin = 1e9
    gmax = -1e9
    for du in (-1.0, 0.0, 1.0):
        for dv in (-1.0, 0.0, 1.0):
            lx, lz = du * half_w, dv * half_l
            wx = x + lx * c + lz * s
            wz = z - lx * s + lz * c
            h = max(hf.ground(wx, wz), hf.height(wx, wz))
            if h < gmin:
                gmin = h
            if h > gmax:
                gmax = h
    return gmin, gmax, max(hf.ground(x, z), hf.height(x, z))


def parse_sc(sc):
    if sc is None:
        return (1.0, 1.0, 1.0)
    if isinstance(sc, (int, float)):
        return (float(sc), float(sc), float(sc))
    if isinstance(sc, list) and len(sc) >= 3:
        return (float(sc[0]), float(sc[1]), float(sc[2]))
    return (1.0, 1.0, 1.0)


def calc_aabb(pos, rot_deg, sc, bbox):
    w, h, d = bbox[0] * sc[0], bbox[1] * sc[1], bbox[2] * sc[2]
    th = math.radians(rot_deg)
    c, s = abs(math.cos(th)), abs(math.sin(th))
    ex = 0.5 * (w * c + d * s)
    ez = 0.5 * (w * s + d * c)
    x, y, z = pos
    return (x - ex, x + ex, y, y + h, z - ez, z + ez)


def aabb_overlaps(a, b, pad=0.08):
    # Exempt flat ground slabs (height < 0.025m) just like qa_zones.py
    if (a[3] - a[2]) < 0.025 or (b[3] - b[2]) < 0.025:
        return False
    return (
        min(a[1], b[1]) - max(a[0], b[0]) > -pad
        and min(a[3], b[3]) - max(a[2], b[2]) > 0.01
        and min(a[5], b[5]) - max(a[4], b[4]) > -pad
    )


def get_v3_vignette_specs():
    """Returns list of (ref, x, z, rot, why, var) tuples."""
    specs = []

    def add(ref, x, z, rot, why, var=None):
        specs.append((ref, x, z, rot, why, var))

    # ------------------------------------------------------------------
    # 1. SCIENCE PARK WEST & PLANETARIUM PLAZA (c2_14: s08 & v05)
    # ------------------------------------------------------------------
    add("vegetation.tree.gulmohar.boulevard_hero", -2956.5, 1865.5, 25, "V3 Science Park plaza hero gulmohar shade tree")
    add("vegetation.tree.neem.mature", -2971.5, 1866.0, 142, "V3 Science Park west flank neem shade tree")
    add("vegetation.tree.amaltas.park", -2948.0, 1874.5, 78, "V3 Science Park south-east amaltas flowering tree")
    add("vegetation.tree.gulmohar.mature", -2938.0, 1861.5, 210, "V3 Planetarium ring east gulmohar tree")
    add("vegetation.tree.neem.mature", -2958.0, 1850.0, 315, "V3 Planetarium north-west neem canopy")
    add("vegetation.bougainvillea.arch_trellis", -2964.5, 1871.0, 75, "V3 Science Park plaza floral arch focal piece")
    add("vegetation.flowerbed.marigold_2m", -2961.5, 1868.5, 75, "V3 Science Park marigold planter bed")
    add("vegetation.flowerbed.hibiscus_bed_2m", -2966.5, 1875.5, 165, "V3 Science Park hibiscus border bed")
    add("vegetation.flowerbed.marigold_2m", -2947.5, 1859.5, 318, "V3 Planetarium plaza marigold bed")
    add("street.bench.park.armrest.a", -2963.0, 1865.5, 165, "V3 Science Park visitor bench facing pavilion")
    add("street.bench.castiron.garden.a", -2955.5, 1871.5, 255, "V3 Science Park cast-iron garden bench")
    add("street.bench.park.armrest.a", -2946.5, 1853.5, 138, "V3 Planetarium ring perimeter bench")
    add("market.cart.kulfi.a", -2959.0, 1860.0, 110, "V3 Science Park evening kulfi cart")
    add("market.cart.chaat.golgappa.a", -2949.5, 1862.5, 200, "V3 Science Park golgappa chaat stall")
    add("vehicles.auto.cng.green.a", -2946.5, 1846.0, 42, "V3 Planetarium drop-off CNG auto-rickshaw")
    add("vehicles.auto.decorated.a", -2937.5, 1851.5, 315, "V3 Planetarium perimeter waiting auto")
    add("vehicles.scooter.activa.a", -2944.0, 1852.0, 290, "V3 Visitor parked Activa scooter at Science Park")
    add("vehicles.erickshaw.canopy.a", -2953.5, 1844.5, 58, "V3 Science Park feeder e-rickshaw")
    add("lights.post.heritage.park.a", -2958.5, 1869.5, 75, "V3 Science Park warm heritage lamp")
    add("lights.post.heritage.park.a", -2944.5, 1856.0, 318, "V3 Planetarium ring heritage lamp")
    add("handmade_p5w21.light.plaza_totem_sign.a", -2968.0, 1872.0, 255, "V3 Science Park illuminated civic totem")

    # ------------------------------------------------------------------
    # 2. AJMER ROAD 4-LANE, HIGHWAY FLEET & PUNJABI DHABA (c0_14: s01, s02, v04, p4d05, veh02)
    # ------------------------------------------------------------------
    add("soft_cloth.tent.shamiana_small.a", -3887.5, 1624.5, 220, "V3 Ajmer Road highway Punjabi dhaba shaded canopy")
    add("signage.biz.menu.dhaba.a", -3883.8, 1621.8, 40, "V3 Highway dhaba menu sign board")
    add("handmade_p5w21.light.dhaba_string_lights_8m.a", -3887.5, 1624.5, 130, "V3 Warm festive string lights over highway dhaba")
    add("kitchen_bath.gas.set_bhatti_commercial.a", -3891.0, 1622.5, 40, "V3 Highway dhaba commercial bhatti tandoor")
    add("kitchen_bath.gas.cylinder_19kg.fresh", -3892.2, 1623.8, 15, "V3 Commercial 19kg LPG cylinder beside dhaba bhatti")
    add("kitchen_bath.storage.matka_set_twin.a", -3885.5, 1622.5, 45, "V3 Cooling clay water matkas at highway dhaba")
    add("furniture.charpai.courtyard_double", -3886.0, 1627.5, 130, "V3 Highway dhaba trucker seating charpai 1")
    add("furniture.charpai.dressed_gadda_bolster", -3889.8, 1627.8, 130, "V3 Highway dhaba trucker seating charpai 2")
    add("furniture.stool.plastic_tall_nilkamal", -3884.5, 1625.0, 25, "V3 Plastic dhaba stool")
    add("furniture.stool.plastic_tall_nilkamal", -3888.0, 1626.0, 85, "V3 Plastic dhaba stool")
    add("vehicles.moto.enfield.classic.a", -3882.8, 1620.8, 105, "V3 Royal Enfield parked outside Ajmer Road dhaba")
    add("vehicles.ace.load.crates.a", -3894.5, 1619.5, 285, "V3 Tata Ace cargo tempo parked at highway dhaba")

    add("vehicles.bus.city.jaipur.a", -3886.0, 1599.2, 285, "V3 JCTSL Jaipur city low-floor bus on Ajmer Road")
    add("vegetation.tree.gulmohar.boulevard_hero", -3872.0, 1588.5, 35, "V3 Ajmer Road north boulevard gulmohar tree")
    add("vegetation.tree.neem.mature", -3892.0, 1585.5, 165, "V3 Ajmer Road north boulevard neem canopy")
    add("vegetation.tree.amaltas.boulevard", -3912.0, 1589.5, 240, "V3 Ajmer Road north boulevard amaltas tree")
    add("vegetation.tree.gulmohar.mature", -3858.0, 1586.5, 80, "V3 Ajmer Road east approach gulmohar")
    add("vehicles.truck.goods.art.a", -3908.0, 1607.5, 105, "V3 Painted Indian highway goods truck on Ajmer Road")
    add("vehicles.bus.city.rsrtc.a", -3922.0, 1612.0, 285, "V3 RSRTC intercity bus approaching Metro viaduct")
    add("vehicles.car.ambassador.taxi.a", -3874.0, 1603.0, 285, "V3 Classic Ambassador taxi on Ajmer Road")
    add("vehicles.auto.cng.green.a", -3879.0, 1608.0, 285, "V3 Jaipur CNG auto-rickshaw in Ajmer Road slow lane")
    add("vehicles.auto.decorated.a", -3897.0, 1604.5, 285, "V3 Decorated auto-rickshaw on Ajmer Road")
    add("vehicles.moto.commuter.125.a", -3870.5, 1607.0, 285, "V3 Commuter motorcycle cruising Ajmer Road")
    add("vehicles.scooter.activa.a", -3884.0, 1609.5, 285, "V3 Activa scooter in Ajmer Road kerb lane")
    add("street.shelter.autostand.a", -3881.0, 1615.5, 15, "V3 Ajmer Road roadside auto-rickshaw stand shelter")
    add("signage.hoarding.education.a", -3895.0, 1614.8, 15, "V3 Jaipur coaching institute highway hoarding")
    add("vegetation.tree.gulmohar.boulevard_hero", -3874.5, 1615.5, 45, "V3 Ajmer Road boulevard gulmohar tree")
    add("vegetation.tree.neem.mature", -3902.0, 1594.0, 120, "V3 Ajmer Road north verge mature neem")
    add("vegetation.tree.amaltas.boulevard", -3884.0, 1593.5, 210, "V3 Ajmer Road north verge amaltas")
    add("handmade_p5w21.light.plaza_totem_sign.a", -3877.0, 1617.5, 195, "V3 Ajmer Road commercial showroom lit fascia")

    # ------------------------------------------------------------------
    # 3. RAM MANDIR ROAD 4-LANE (c3_15: s15) & EAST ARTERIAL (c4_15: s18)
    # ------------------------------------------------------------------
    add("vehicles.bus.city.jaipur.a", -2566.5, 2236.5, 74, "V3 JCTSL city bus on Ram Mandir 4-lane road")
    add("vehicles.auto.cng.green.a", -2558.0, 2234.0, 74, "V3 CNG auto on Ram Mandir Road")
    add("vehicles.auto.decorated.a", -2575.5, 2239.0, 254, "V3 Decorated auto heading west on Ram Mandir Road")
    add("vehicles.erickshaw.modern.a", -2552.0, 2239.5, 254, "V3 Feeder e-rickshaw on Ram Mandir Road")
    add("vehicles.scooter.activa.a", -2566.5, 2229.5, 164, "V3 Parked Activa outside Ram Mandir shops")
    add("vehicles.moto.commuter.125.a", -2570.0, 2228.5, 160, "V3 Parked commuter bike along Ram Mandir curb")
    add("soft_cloth.awning.striped_shop_300.a", -2561.0, 2225.5, 164, "V3 Striped Jaipur shop awning on Ram Mandir Road")
    add("soft_cloth.awning.weathered_bazaar.a", -2553.5, 2228.5, 164, "V3 Bazaar shopfront awning on Ram Mandir Road")
    add("handmade_p5w21.light.plaza_totem_sign.a", -2561.0, 2223.8, 164, "V3 Illuminated shop fascia on Ram Mandir Road")
    add("signage.biz.open.led.a", -2564.5, 2226.5, 164, "V3 Glowing LED open sign on Ram Mandir storefront")
    add("signage.hoarding.saree.a", -2547.0, 2231.0, 164, "V3 Jaipur saree emporium hoarding on Ram Mandir Road")
    add("market.cart.juice.orange.a", -2559.5, 2231.0, 164, "V3 Roadside fresh juice cart on Ram Mandir footpath")
    add("street.shelter.autostand.a", -2574.0, 2227.0, 164, "V3 Ram Mandir Road commuter auto stand")
    add("vegetation.tree.gulmohar.boulevard_hero", -2555.0, 2222.0, 35, "V3 Ram Mandir Road avenue gulmohar tree")
    add("vegetation.tree.neem.mature", -2581.0, 2229.5, 140, "V3 Ram Mandir Road shade neem tree")
    add("vegetation.flowerbed.marigold_2m", -2568.5, 2231.5, 74, "V3 Ram Mandir median marigold planter")

    add("vehicles.truck.goods.7m.a", -2177.0, 2341.0, 73, "V3 Medium delivery truck on East Arterial")
    add("vehicles.auto.cng.green.a", -2190.0, 2343.5, 73, "V3 CNG auto on East Arterial")
    add("vehicles.erickshaw.canopy.a", -2175.0, 2346.5, 253, "V3 Passenger e-rickshaw on East Arterial")
    add("vehicles.scooter.activa.a", -2185.0, 2349.5, 163, "V3 Parked Activa on East Arterial verge")
    add("vehicles.moto.enfield.classic.a", -2182.0, 2349.0, 155, "V3 Parked Enfield on East Arterial verge")
    add("soft_cloth.awning.striped_shop_300.a", -2180.5, 2352.0, 343, "V3 East Arterial commercial awning")
    add("soft_cloth.awning.striped_shop_300.a", -2172.0, 2354.5, 343, "V3 East Arterial shopfront awning 2")
    add("handmade_p5w21.light.plaza_totem_sign.a", -2180.0, 2353.8, 343, "V3 East Arterial lit shop fascia")
    add("signage.hoarding.jewellery.a", -2167.0, 2353.0, 343, "V3 Jaipur jewellery hoarding on East Arterial")
    add("market.cart.chaat.golgappa.a", -2188.0, 2349.5, 343, "V3 Evening chaat cart on East Arterial footpath")
    add("street.shelter.buspole.a", -2193.5, 2348.0, 343, "V3 JCTSL bus stop pole on East Arterial")
    add("vegetation.tree.amaltas.boulevard", -2175.0, 2334.5, 95, "V3 East Arterial north avenue amaltas")
    add("vegetation.tree.gulmohar.mature", -2193.0, 2336.5, 225, "V3 East Arterial north avenue gulmohar")
    add("vegetation.tree.neem.mature", -2166.0, 2342.0, 15, "V3 East Arterial east verge neem")

    # ------------------------------------------------------------------
    # 4. BAZAAR MIX HERO SCENE (c4_14: veh03 around (-2232, 1994))
    # ------------------------------------------------------------------
    add("vehicles.auto.decorated.a", -2231.0, 1991.5, 220, "V3 Decorated Jaipur bazaar auto-rickshaw")
    add("vehicles.erickshaw.canopy.a", -2236.5, 1996.5, 40, "V3 Bazaar feeder e-rickshaw")
    add("vehicles.cyclerickshaw.decorated.a", -2229.5, 1997.5, 195, "V3 Decorated cycle-rickshaw in Ram Mandir Bazaar")
    add("vehicles.scooter.activa.a", -2228.0, 1988.5, 130, "V3 Shopkeeper Activa parked at bazaar edge")
    add("vehicles.moto.commuter.125.a", -2235.0, 1989.0, 145, "V3 Commuter bike parked in bazaar")
    add("soft_cloth.awning.striped_shop_300.a", -2237.5, 2002.5, 40, "V3 Haveli bazaar striped awning")
    add("soft_cloth.awning.weathered_bazaar.a", -2228.0, 1998.0, 290, "V3 Bazaar corner weathered awning")
    add("soft_cloth.display.sari_draped_stand.a", -2233.5, 2001.0, 40, "V3 Jaipur block-print sari display stand")
    add("soft_cloth.bunting.marigold_combo.a", -2232.0, 1995.5, 130, "V3 Festive marigold bazaar bunting overhead")
    add("market.cart.bicycle.fruit.a", -2230.0, 1996.5, 75, "V3 Fruit vendor bicycle cart in bazaar")
    add("market.goods.produce.crate.onion.a", -2235.0, 2000.0, 20, "V3 Bazaar onion produce crate")
    add("market.goods.spice.sack.turmeric.a", -2236.5, 1999.2, 65, "V3 Bazaar turmeric spice sack")
    add("handmade_p5w21.light.plaza_totem_sign.a", -2237.5, 2004.5, 40, "V3 Bazaar shop glowing fascia")
    add("lights.festive.fairy.bazaar.a", -2232.5, 1992.5, 40, "V3 Warm evening bazaar fairy lights")
    add("vegetation.tree.neem.mature", -2244.0, 1994.0, 80, "V3 Bazaar courtyard mature neem tree")

    # ------------------------------------------------------------------
    # 5. CHAI TAPRI CORNER (c2_15: p4d02 around (-2816, 2131))
    # ------------------------------------------------------------------
    add("market.cart.chai.tapri.a", -2820.5, 2130.5, 275, "V3 Bustling Jaipur chai tapri cart in p4d02 sweet spot")
    add("market.goods.kulhad.stack.a", -2819.5, 2128.8, 275, "V3 Terracotta kulhad cup stack beside chai tapri")
    add("market.shop.bench.plank.a", -2817.0, 2129.0, 5, "V3 Chai tapri wooden plank bench")
    add("furniture.stool.plastic_low_patla", -2818.0, 2130.5, 45, "V3 Chai tapri low seating stool")
    add("furniture.stool.plastic_tall_nilkamal", -2816.8, 2131.2, 120, "V3 Chai tapri tall plastic stool")
    add("signage.biz.menu.chai.a", -2821.5, 2129.0, 275, "V3 Chai & samosa menu sign board")
    add("soft_cloth.awning.striped_shop_300.a", -2821.0, 2133.5, 5, "V3 Shaded striped awning over chai corner")
    add("handmade_p5w21.light.dhaba_string_lights_8m.a", -2818.5, 2127.0, 95, "V3 Warm string lights over chai tapri")
    add("vehicles.scooter.activa.a", -2823.5, 2131.5, 220, "V3 Customer Activa parked at chai tapri")
    add("vehicles.auto.cng.green.a", -2813.0, 2127.5, 260, "V3 Auto driver stopped for chai")
    add("vegetation.tree.gulmohar.mature", -2809.0, 2126.5, 60, "V3 Shady gulmohar tree behind chai corner")

    # ------------------------------------------------------------------
    # 6. TEXTILE & SAREE BAZAAR (c4_16: p4d03 around (-2085, 2435))
    # ------------------------------------------------------------------
    add("soft_cloth.display.sari_draped_stand.a", -2083.5, 2433.0, 85, "V3 Jaipur textile bazaar sari draped stand 1")
    add("soft_cloth.display.sari_draped_stand.a", -2087.5, 2435.0, 265, "V3 Jaipur textile bazaar sari draped stand 2")
    add("market.goods.cloth.bolt.stack.a", -2084.5, 2431.8, 175, "V3 Stacked colorful cloth bolts outside shop")
    add("market.goods.cloth.bolt.stack.a", -2089.0, 2435.5, 5, "V3 Textile shopfront fabric bolt stack")
    add("soft_cloth.awning.striped_shop_300.a", -2084.5, 2430.0, 175, "V3 Striped textile shop awning north")
    add("soft_cloth.awning.weathered_bazaar.a", -2091.0, 2436.5, 355, "V3 Bazaar textile awning south")
    add("soft_cloth.bunting.marigold_combo.a", -2085.5, 2433.8, 175, "V3 Festive bunting across textile lane")
    add("signage.hoarding.saree.a", -2091.5, 2431.0, 85, "V3 Jaipur Saree Emporium bazaar board")
    add("handmade_p5w21.light.plaza_totem_sign.a", -2091.0, 2438.2, 355, "V3 Illuminated textile shop fascia")
    add("lights.festive.fairy.bazaar.a", -2082.5, 2434.5, 85, "V3 Warm evening textile bazaar fairy lights")
    add("vehicles.cyclerickshaw.decorated.a", -2081.0, 2434.0, 255, "V3 Decorated cycle-rickshaw in textile lane")
    add("vehicles.scooter.activa.a", -2090.0, 2433.5, 115, "V3 Parked shopper Activa in textile lane")

    # ------------------------------------------------------------------
    # 7. COLONY COURTYARD & LANE (c1_16: p4d06 around (-3417, 2603))
    # ------------------------------------------------------------------
    add("walls_gates.pillar.masonry_square.h220", -3418.0, 2601.0, 45, "V3 Courtyard masonry gate pillar")
    add("furniture.charpai.dressed_gadda_bolster", -3419.5, 2604.0, 135, "V3 Colony courtyard charpai with bolster")
    add("furniture.stool.plastic_low_patla", -3421.0, 2602.5, 30, "V3 Courtyard utility stool")
    add("kitchen_bath.util.drum_100l_blue.a", -3418.2, 2602.5, 15, "V3 Water storage drum tucked neatly in courtyard")
    add("kitchen_bath.storage.matka_set_twin.a", -3419.2, 2602.0, 135, "V3 Courtyard drinking water matkas")
    add("kitchen_bath.util.broom_phool_standing.a", -3417.4, 2602.0, 45, "V3 Phool broom leaning beside courtyard pillar")
    add("vegetation.potted.sandstone_palm_trough", -3419.5, 2606.5, 135, "V3 Courtyard sandstone planter")
    add("vegetation.flowerbed.marigold_2m", -3417.0, 2607.5, 45, "V3 Courtyard marigold flowerbed")
    add("vegetation.bougainvillea.wall_climber", -3416.2, 2600.0, 45, "V3 Bougainvillea climbing beside courtyard")
    add("vegetation.tree.neem.mature", -3424.5, 2609.0, 110, "V3 Courtyard shade neem tree")
    add("vehicles.scooter.activa.a", -3422.5, 2600.5, 55, "V3 Family Activa parked by courtyard gate")

    return specs


def main():
    manifest = json.loads((REPO / "public/world/manifest.json").read_text())
    hf = Heightfield(
        str(REPO / "public/world/heightmap.bin"),
        int(manifest["heightmap"]["res"]),
        float(manifest["sizeM"]),
    )
    idx_objs = json.loads(IDX_FILE.read_text())["objects"]

    # Group vignettes by chunk
    v3_specs_by_chunk = defaultdict(list)
    for spec in get_v3_vignette_specs():
        v3_specs_by_chunk[chunk_for_pos(spec[1], spec[2])].append(spec)

    rooted_clamped = 0
    old_asphalt_removed = 0
    new_asphalt_added = 0
    dashes_lifted = 0
    vignettes_added = 0
    vignettes_skipped = 0
    stray_removed = 0
    total_placements = 0

    asphalt_letters = "abcdefgh"
    asphalt_vars = ["fresh", "worn", "dusty"]
    wide_chunks = {"c0_14", "c1_14", "c2_14", "c2_15", "c3_15", "c4_15"}

    for fp in sorted(CHUNKS_DIR.glob("c*.json")):
        cid = fp.stem
        cx_idx, cz_idx = [int(v) for v in cid[1:].split("_")]
        x_min, x_max = -4000.0 + cx_idx * 400.0 + 2.0, -4000.0 + (cx_idx + 1) * 400.0 - 2.0
        z_min, z_max = -4000.0 + cz_idx * 400.0 + 2.0, -4000.0 + (cz_idx + 1) * 400.0 - 2.0

        data = json.loads(fp.read_text())
        raw_pls = data["placements"]

        kept = []
        road_seg_pts = []
        for p in raw_pls:
            ref = p.get("ref", "")
            if ref.startswith("handmade_p5w21.paving.asphalt_short_"):
                old_asphalt_removed += 1
                continue
            if cid == "c1_16" and ref == "kitchen_bath.bath.basin_pedestal_fresh.a":
                if math.hypot(p["pos"][0] - (-3422.3), p["pos"][2] - 2597.7) < 6.0:
                    stray_removed += 1
                    continue
            if cid == "c1_16" and ref in ("kitchen_bath.util.drum_100l_blue.a", "kitchen_bath.util.broom_phool_standing.a"):
                if math.hypot(p["pos"][0] - (-3421.8), p["pos"][2] - 2598.2) < 5.0:
                    stray_removed += 1
                    continue
            if cid == "c0_14" and ref in ("market.shop.counter.marble.a", "signage.biz.plate.acrylic.a", "signage.biz.plate.acrylic.b"):
                if math.hypot(p["pos"][0] - (-3885.0), p["pos"][2] - 1620.0) < 15.0:
                    stray_removed += 1
                    continue
            if ref.startswith("roads.seg."):
                sbb = (idx_objs.get(ref) or {}).get("bbox") or [8.0, 0.2, 10.0]
                srot = math.radians(float(p.get("rotY", 0.0)))
                road_seg_pts.append((float(p["pos"][0]), float(p["pos"][2]), math.cos(srot), math.sin(srot), sbb[0]*0.5 + 2.4, sbb[2]*0.5 + 2.4))
            kept.append(p)

        # 2) Fix floating rooted placements safely against BOTH grade_z26 (surface) and qa_zones (DEM)
        for p in kept:
            ref = p.get("ref", "")
            if is_rooted(ref):
                x, y, z = float(p["pos"][0]), float(p["pos"][1]), float(p["pos"][2])
                g_surf = hf.ground(x, z)
                g_dem = hf.height(x, z)
                # Valid window: >= g_dem - 0.015 AND <= g_surf + 0.16
                if (y - g_surf) > 0.16:
                    target_y = max(g_dem + 0.005, min(g_surf + 0.14, g_surf + 0.02))
                    if target_y <= g_surf + 0.175 and target_y >= g_dem - 0.015:
                        p["pos"][1] = round(target_y, 3)
                        rooted_clamped += 1

        # 3) Rebuild continuous, exact-aligned, 0.28m-skirted asphalt road ribbons
        new_slabs = []
        dash_idx = 0
        for p in kept:
            if p.get("ref") != "roads.mark.center_white_dash_5m":
                continue
            x, y, z = float(p["pos"][0]), float(p["pos"][1]), float(p["pos"][2])
            rot = float(p.get("rotY", 0.0))

            covered = False
            for sx, sz, scos, ssin, shw, shl in road_seg_pts:
                dx_s, dz_s = x - sx, z - sz
                if abs(dx_s) > shw + shl or abs(dz_s) > shw + shl:
                    continue
                lx = dx_s * scos - dz_s * ssin
                lz = dx_s * ssin + dz_s * scos
                if abs(lx) <= shw and abs(lz) <= shl:
                    covered = True
                    break
            if covered:
                continue

            use_7m = cid in wide_chunks
            if use_7m:
                gmin, gmax, gc = footprint_minmax(hf, x, z, rot, 3.6, 2.8)
                if (gmax - gmin) > 0.26:
                    use_7m = False
            if not use_7m:
                gmin, gmax, gc = footprint_minmax(hf, x, z, rot, 2.5, 2.8)
                if (gmax - gmin) > 0.26:
                    continue

            stem = "asphalt_short_7m" if use_7m else "asphalt_short_5m"
            letter = asphalt_letters[dash_idx % 8]
            var = asphalt_vars[(dash_idx // 2) % 3]
            slab_rot = (rot + (180.0 if (dash_idx % 2 == 1) else 0.0)) % 360.0
            # Keep within G3b: >= DEM - 0.01 and <= DEM + 0.28
            g_dem = hf.height(x, z)
            slab_y = round(max(g_dem + 0.006, min(gmax + 0.012, g_dem + 0.18)), 3)
            if slab_y < g_dem - 0.01:
                slab_y = round(g_dem + 0.005, 3)

            new_slabs.append({
                "ref": f"handmade_p5w21.paving.{stem}.{letter}",
                "pos": [round(x, 3), slab_y, round(z, 3)],
                "rotY": round(slab_rot, 2),
                "variant": var,
                "src": "new",
                "why": f"V3 continuous skirted asphalt road ribbon in {cid}",
            })
            # Lift white dash cleanly above asphalt top without exceeding G3b +0.29m
            dash_y = round(min(slab_y + 0.020, g_dem + 0.28), 3)
            p["pos"][1] = dash_y
            dashes_lifted += 1
            new_asphalt_added += 1
            dash_idx += 1

        kept.extend(new_slabs)

        # 4) Build AABB list of existing solid placements in this chunk for collision-free vignettes
        solid_aabbs = []
        for p in kept:
            meta = idx_objs.get(p["ref"])
            if not meta:
                continue
            bb = meta.get("bbox") or [1, 1, 1]
            if bb[1] < 0.025:
                continue
            sc = parse_sc(p.get("scale"))
            solid_aabbs.append(calc_aabb(p["pos"], float(p.get("rotY", 0.0)), sc, bb))

        # 5) Place V3 vignettes with spiral collision-free nudging
        spiral = [(0.0, 0.0)]
        for r in (0.8, 1.5, 2.3, 3.2, 4.2, 5.4, 6.8):
            for ang in range(0, 360, 30):
                ar = math.radians(ang)
                spiral.append((r * math.cos(ar), r * math.sin(ar)))

        for ref, bx, bz, rot, why, var in v3_specs_by_chunk.get(cid, []):
            if any(p.get("ref") == ref and math.hypot(p["pos"][0]-bx, p["pos"][2]-bz) < 7.5 for p in kept):
                continue
            meta = idx_objs[ref]
            bb = meta["bbox"]
            raw_v = meta.get("variants")
            variants = raw_v if isinstance(raw_v, list) else []
            chosen_var = var if (var and var in variants) else (variants[0] if variants else None)

            placed = False
            for dx, dz in spiral:
                nx, nz = bx + dx, bz + dz
                if not (x_min <= nx <= x_max and z_min <= nz <= z_max):
                    continue
                g_surf = hf.ground(nx, nz)
                g_dem = hf.height(nx, nz)
                ny = round(max(g_surf, g_dem) + 0.008, 3)
                # Verify rooted grade tolerance too
                if is_rooted(ref) and (ny - g_surf) > 0.16:
                    continue
                cand_aabb = calc_aabb([nx, ny, nz], rot, (1.0, 1.0, 1.0), bb)
                hit = False
                for ex in solid_aabbs:
                    if aabb_overlaps(cand_aabb, ex, pad=0.12):
                        hit = True
                        break
                if not hit:
                    pl = {
                        "ref": ref,
                        "pos": [round(nx, 3), ny, round(nz, 3)],
                        "rotY": round(rot % 360.0, 2),
                        "src": "new",
                        "why": why,
                    }
                    if chosen_var is not None:
                        pl["variant"] = chosen_var
                    kept.append(pl)
                    solid_aabbs.append(cand_aabb)
                    vignettes_added += 1
                    placed = True
                    break
            if not placed:
                vignettes_skipped += 1

        # 6) G6b guard: break any accidental 6+ consecutive identical variant runs
        run_v = None
        run_n = 0
        for p in kept:
            v = p.get("variant")
            if v is not None and v == run_v:
                run_n += 1
                if run_n >= 5:
                    raw_va = idx_objs.get(p["ref"], {}).get("variants")
                    vars_avail = raw_va if isinstance(raw_va, list) else []
                    for alt in vars_avail:
                        if alt != v:
                            p["variant"] = alt
                            v = alt
                            break
                    run_n = 1
            else:
                run_n = 1
            run_v = v

        data["placements"] = kept
        total_placements += len(kept)
        fp.write_text(json.dumps(data, separators=(",", ":")))

    # 7) Fix v04_c0_14_highway_vehicles camera framing so it doesn't stare into Metro pier
    cams_cfg = json.loads(CAM_FILE.read_text())
    for c in cams_cfg["cameras"]:
        if c["id"] == "v04_c0_14_highway_vehicles":
            c["pos"] = [-3858, 1605]
            c["alt"] = 59.8
            c["heading"] = 282
            c["pitch"] = -9
            c["desc"] = "Ajmer Road 4-lane highway vehicle fleet (JCTSL bus, painted truck, autos, scooters) with Metro viaduct framing left"
    CAM_FILE.write_text(json.dumps(cams_cfg, indent=2) + "\n")

    print(
        f"V3 OVERHAUL DONE:\n"
        f"  rooted_clamped={rooted_clamped}\n"
        f"  old_asphalt_removed={old_asphalt_removed}\n"
        f"  new_asphalt_added={new_asphalt_added} (dashes_lifted={dashes_lifted})\n"
        f"  stray_removed={stray_removed}\n"
        f"  vignettes_added={vignettes_added} (skipped={vignettes_skipped})\n"
        f"  total_placements={total_placements}"
    )


if __name__ == "__main__":
    main()
