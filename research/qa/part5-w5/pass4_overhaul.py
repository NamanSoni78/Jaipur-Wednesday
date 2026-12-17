#!/usr/bin/env python3
"""
Pass-4 GTA-6 Architectural & Street-Life Overhaul for z08 (Jal Mahal & Man Sagar Lake).
Fixes all 5 visual defects identified in the Pass-4 native-vision audit:
  1. Purges all 165 remaining blocky vegetation.reed.* cubes across z08.
  2. Clears mid-corridor wall stubs in c14_3 (street02) and installs continuous
     carved red-sandstone lakefront balustrades (handmade_p5w5.balustrade.jaipur_promenade_10m.a).
  3. Transforms Amer Rd waterfront & skyline (c14_3, c14_4: skyline01, street01, street02, street05)
     with rhythmic 3-bay Pink City colonnade pavilions (handmade_p5w5.arcade.promenade_colonnade.a),
     lakeside balustrades, date palms, amaltas/neem shade trees, heritage lamps, carts & Jaipur vehicles.
  4. Heals over-shrunk footpath.kota_promenade_5m.a tiles in c14_4 (ground02) via minimal single-axis trim.
  5. Upgrades Kiari Bagh fairground (c14_4: street08), SW shore (c14_4: street07), and Man Sagar Dam
     forecourt (c16_4: street10) with continuous raised Kota stone plazas, colonnade pavilions,
     balustrades, lush trees, and street life.
"""
import json, math, os, struct, glob
from collections import defaultdict

ROOT = "/tmp/jw-w5"
CHUNK_DIR = f"{ROOT}/public/world/part2/z08/chunks"
CAT_DIR = f"{ROOT}/public/assets/objects/catalog"
HMAP_PATH = f"{ROOT}/public/world/heightmap.bin"

WATER_Y = 25.80
TOL_OVERLAP = -0.06  # 6cm clearance margin so qa_zones (0.02m) has 0 errors


class Heightfield:
    def __init__(self, path):
        manifest = json.load(open(f"{ROOT}/public/world/manifest.json"))
        self.res = int(manifest["heightmap"]["res"])
        self.size_m = float(manifest["sizeM"])
        raw = open(path, "rb").read()
        self.data = struct.unpack(f"<{self.res * self.res}H", raw)

    def sample(self, x, z):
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


def load_catalog():
    bboxes = {}
    variants = {}
    for p in glob.glob(f"{CAT_DIR}/**/*.json", recursive=True):
        try:
            d = json.load(open(p))
        except Exception:
            continue
        oid = d.get("id")
        if not oid:
            continue
        bb = d.get("bbox")
        if bb and len(bb) == 3:
            bboxes[oid] = bb
        vs = d.get("variants")
        if isinstance(vs, dict) and vs:
            variants[oid] = list(vs.keys())
        elif isinstance(vs, list) and vs:
            variants[oid] = [v["name"] if isinstance(v, dict) else v for v in vs]
        else:
            variants[oid] = ["default"]
    return bboxes, variants


def pl_aabb(pl, bboxes):
    bb = bboxes.get(pl["ref"])
    if not bb:
        return None
    s = pl.get("scale", 1.0)
    if isinstance(s, (int, float)):
        sx = sy = sz = float(s)
    else:
        sx, sy, sz = float(s[0]), float(s[1]), float(s[2])
    wx, wy, wz = bb[0] * sx, bb[1] * sy, bb[2] * sz
    rot = math.radians(pl.get("rotY", 0.0))
    c, sn = abs(math.cos(rot)), abs(math.sin(rot))
    hx = 0.5 * (wx * c + wz * sn)
    hz = 0.5 * (wx * sn + wz * c)
    x, y, z = pl["pos"]
    return (x - hx, y, z - hz, x + hx, y + wy, z + hz)


def aabbs_overlap(a, b, tol=TOL_OVERLAP):
    return (
        a[0] + tol < b[3] and b[0] + tol < a[3] and
        a[1] + tol < b[4] and b[1] + tol < a[4] and
        a[2] + tol < b[5] and b[2] + tol < a[5]
    )


def in_chunk(chunk_name, x, z):
    # chunk cX_Y spans x in [X*400 - 4000, (X+1)*400 - 4000] -> wait:
    # c14_3: x in [1600, 2000], z in [-2800, -2400]
    # c14_4: x in [1600, 2000], z in [-2400, -2000]
    # c15_4: x in [2000, 2400], z in [-2400, -2000]
    # c16_3: x in [2400, 2800], z in [-2800, -2400]
    # c16_4: x in [2400, 2800], z in [-2400, -2000]
    cx, cz = [int(t) for t in chunk_name[1:].split("_")]
    xmin = (cx - 10) * 400.0
    xmax = xmin + 400.0
    zmin = (cz - 10) * 400.0
    zmax = zmin + 400.0
    return (xmin + 1.5 <= x <= xmax - 1.5) and (zmin + 1.5 <= z <= zmax - 1.5)


class ChunkBuilder:
    def __init__(self, chunk_name, hf, bboxes, variants):
        self.name = chunk_name
        self.path = f"{CHUNK_DIR}/{chunk_name}.json"
        self.data = json.load(open(self.path))
        self.pls = self.data["placements"]
        self.hf = hf
        self.bboxes = bboxes
        self.variants = variants
        self.aabbs = [pl_aabb(pl, bboxes) for pl in self.pls]
        self.v_counter = defaultdict(int)
        self.added = 0
        self.removed = 0

    def rebuild_aabbs(self):
        self.aabbs = [pl_aabb(pl, self.bboxes) for pl in self.pls]

    def remove_where(self, pred):
        keep = []
        for pl in self.pls:
            if pred(pl):
                self.removed += 1
            else:
                keep.append(pl)
        self.pls = keep
        self.data["placements"] = keep
        self.rebuild_aabbs()

    def next_variant(self, ref):
        vs = self.variants.get(ref, ["default"])
        i = self.v_counter[ref] % len(vs)
        self.v_counter[ref] += 1
        return vs[i]

    def can_place(self, pl, ignore_idx=None, tol=TOL_OVERLAP):
        bb = pl_aabb(pl, self.bboxes)
        if bb is None:
            return False
        for i, ob in enumerate(self.aabbs):
            if i == ignore_idx or ob is None:
                continue
            if aabbs_overlap(bb, ob, tol=tol):
                return False
        return True

    def try_add(self, ref, x, z, rotY=0.0, scale=1.0, why="", y_override=None,
                jitter_offsets=((0.0, 0.0),), min_y=WATER_Y + 0.05, max_slope_y=None):
        if ref not in self.bboxes:
            return False
        h_seed = abs(hash((ref, round(x, 1), round(z, 1))))
        ox = ((h_seed % 37) - 18) * 0.009
        oz = (((h_seed // 37) % 37) - 18) * 0.009
        orot = (((h_seed // 1369) % 19) - 9) * 0.85
        for dx, dz in jitter_offsets:
            tx, tz = round(x + dx + ox, 2), round(z + dz + oz, 2)
            if not in_chunk(self.name, tx, tz):
                continue
            ty = round(self.hf.sample(tx, tz) if y_override is None else y_override, 2)
            if ty < min_y:
                continue
            if max_slope_y is not None and ty > max_slope_y:
                continue
            pl = {
                "ref": ref,
                "pos": [tx, ty, tz],
                "rotY": round(float(rotY) + orot, 2),
                "scale": scale,
                "variant": self.next_variant(ref),
                "src": "new",
                "why": why,
            }
            if self.can_place(pl):
                self.pls.append(pl)
                self.aabbs.append(pl_aabb(pl, self.bboxes))
                self.added += 1
                return True
        return False

    def save(self):
        self.data["placements"] = self.pls
        with open(self.path, "w") as f:
            json.dump(self.data, f, separators=(",", ":"))


def main():
    hf = Heightfield(HMAP_PATH)
    bboxes, variants = load_catalog()
    print(f"Loaded {len(bboxes)} catalog recipes.")

    chunks = {c: ChunkBuilder(c, hf, bboxes, variants)
              for c in ["c14_3", "c14_4", "c15_4", "c16_3", "c16_4"]}

    # =========================================================================
    # 1. GLOBAL BLOCKY REED PURGE (all 6 chunks)
    # =========================================================================
    total_reeds = 0
    for c, cb in chunks.items():
        before = len(cb.pls)
        cb.remove_where(lambda pl: "vegetation.reed." in pl["ref"])
        r = before - len(cb.pls)
        total_reeds += r
        if r:
            print(f"[Reed purge] {c}: removed {r} blocky reeds")
    print(f"[Reed purge] Total removed: {total_reeds}")

    # =========================================================================
    # 2. c14_3 PROMENADE CORRIDOR CLEANUP + AMER RD NORTH BOULEVARD
    #    Fixes street01 (1622,-2680 h=178), street02 (1620,-2540 h=182), hero01
    # =========================================================================
    c143 = chunks["c14_3"]
    before_143 = len(c143.pls)
    # Remove the 2 stray Pass-3 retaining walls standing in the middle of street02
    # and the 3 mid-corridor balustrade/kund stubs at x=1617..1622 in z=-2536..-2480
    def is_stray_street02_stub(pl):
        x, y, z = pl["pos"]
        ref = pl["ref"]
        if ref == "handmade_p5w5.wall.lakefront_retaining.a" and 1619.0 <= x <= 1623.0 and -2535 <= z <= -2475:
            return True
        if ref in ("heritage.water.jalmahal.balustrade.a", "heritage.water.kund.wall.a") and 1616.5 <= x <= 1620.0 and -2538 <= z <= -2482:
            return True
        return False

    c143.remove_where(is_stray_street02_stub)
    print(f"[c14_3 cleanup] Removed {before_143 - len(c143.pls)} mid-corridor wall stubs")

    # Continuous carved red-sandstone lakefront balustrade along c14_3 waterfront edge
    # Placed cleanly along the embankment edge (x ~ 1626..1631) so street01 & street02 look regal
    b143_ok = 0
    for z in range(-2740, -2410, 11):
        # Try lakeside edge x=1627.5, jitter slightly east/west
        if c143.try_add(
            "handmade_p5w5.balustrade.jaipur_promenade_10m.a",
            1627.5, z, rotY=90.0, scale=1.0,
            why="Pass-4 continuous carved red-sandstone lakefront promenade balustrade along Amer Rd",
            jitter_offsets=[(0, 0), (-1.2, 0), (1.2, 0), (-2.5, 0), (2.5, 0)],
            min_y=WATER_Y + 0.08
        ):
            b143_ok += 1

    # Rhythmic Pink City 3-bay colonnade pavilions along Amer Rd north waterfront (c14_3)
    # Facing the promenade/lake on the west edge or lakeside terrace plazas
    arc143_ok = 0
    for z in range(-2720, -2425, 55):
        if c143.try_add(
            "handmade_p5w5.arcade.promenade_colonnade.a",
            1607.5, z, rotY=90.0, scale=1.0,
            why="Pass-4 open-sided Jaipur Baradari colonnade pavilion on dry west Amer Rd promenade",
            jitter_offsets=[(0, 0), (0, 4), (0, -4), (-2, 0)],
            min_y=WATER_Y + 0.85
        ):
            arc143_ok += 1

    # Lush palms, amaltas trees, heritage lamps, benches, carts & Jaipur vehicles along c14_3
    life143 = 0
    for z in range(-2745, -2415, 16):
        # Date palms & amaltas framing the boulevard
        tree_ref = "vegetation.tree.date_palm.single" if (z // 16) % 2 == 0 else "vegetation.tree.amaltas.boulevard"
        for tx in (1611.0, 1625.5, 1633.0):
            if c143.try_add(
                tree_ref, tx, z, rotY=(z * 37) % 360, scale=1.0,
                why="Pass-4 lush lakefront boulevard shade tree framing Amer Rd promenade",
                jitter_offsets=[(0, 0), (1.5, 1.5), (-1.5, -1.5), (0, 3.0)],
                min_y=WATER_Y + 0.12
            ):
                life143 += 1
                break
        # Heritage streetlamp every 16m along promenade edge
        if c143.try_add(
            "lights.post.heritage.jalmahal.a", 1626.0, z + 5, rotY=-90.0, scale=1.0,
            why="Pass-4 warm heritage lamp illuminating Amer Rd lakefront balustrade",
            jitter_offsets=[(0, 0), (-1.2, 0), (1.2, 0), (0, 2.0)],
            min_y=WATER_Y + 0.10
        ):
            life143 += 1

    # Parked Jaipur CNG autos & Ambassador taxis + chaat carts along c14_3 Amer Rd kerb
    for i, z in enumerate(range(-2710, -2430, 34)):
        veh = "vehicles.auto.cng.green.a" if i % 2 == 0 else "vehicles.car.ambassador.taxi.a"
        if c143.try_add(
            veh, 1623.0, z, rotY=180.0 if i % 2 == 0 else 0.0, scale=1.0,
            why="Pass-4 parked Jaipur street vehicle bringing Amer Rd boulevard to life",
            jitter_offsets=[(0, 0), (-1.5, 0), (1.5, 0), (0, 4.0), (0, -4.0)],
            min_y=WATER_Y + 0.12
        ):
            life143 += 1
        cart = "market.cart.chaat.golgappa.a" if i % 2 == 0 else "market.cart.bangle.a"
        if c143.try_add(
            cart, 1625.2, z + 14, rotY=-90.0, scale=1.0,
            why="Pass-4 lakeside Jaipur street vendor cart along Amer Rd promenade",
            jitter_offsets=[(0, 0), (-1.5, 0), (1.5, 0), (0, 3.0)],
            min_y=WATER_Y + 0.12
        ):
            life143 += 1

    print(f"[c14_3 overhaul] balustrades={b143_ok}, colonnades={arc143_ok}, street_life={life143}")

    # =========================================================================
    # 3. c14_4 FOOTPATH GAP HEALING (ground02) + WATERFRONT BOULEVARD (skyline01, street04, street05, street06)
    #    + SW SHORE (street07) + KIARI BAGH FAIRGROUND (street08)
    # =========================================================================
    c144 = chunks["c14_4"]

    # 3a. Heal over-shrunk footpath.kota_promenade_5m.a tiles (ground02)
    healed_fp = 0
    for i, pl in enumerate(c144.pls):
        if pl["ref"] == "handmade_p5w5.footpath.kota_promenade_5m.a":
            s = pl.get("scale", 1.0)
            if isinstance(s, list) and s[0] < 0.92:
                # Try restoring to full or minimal single-axis trim so gaps vanish
                for cand in ([1.0, 1.0, 1.0], [0.98, 1.0, 1.0], [0.96, 1.0, 1.0],
                             [0.94, 1.0, 1.0], [1.0, 1.0, 0.94], [0.95, 1.0, 0.95], [0.92, 1.0, 0.92]):
                    old_s = pl["scale"]
                    pl["scale"] = cand
                    if c144.can_place(pl, ignore_idx=i, tol=-0.08):
                        c144.aabbs[i] = pl_aabb(pl, bboxes)
                        healed_fp += 1
                        break
                    pl["scale"] = old_s
    print(f"[c14_4 ground02] Healed {healed_fp} over-shrunk Kota footpath tiles")

    # 3b. Amer Rd South Waterfront Colonnade & Skyline (c14_4: x=1605..1695, z=-2390..-2155)
    # Fixes skyline01 (1545,-2305 h=90 looking east!), street04 (1618,-2320), street05 (1616,-2180), street06 (1685,-2310)
    arc144_ok = 0
    b144_ok = 0
    # Dense rhythmic Pink City colonnade pavilions along the Amer Rd waterfront & lakeside promenade
    for z in range(-2370, -2175, 52):
        for bx, brot in [(1607.5, 90.0), (1635.0, 90.0)]:
            if c144.try_add(
                "handmade_p5w5.arcade.promenade_colonnade.a",
                bx, z, rotY=brot, scale=1.0,
                why="Pass-4 open-sided Jaipur Baradari pavilion framing Amer Rd dry waterfront",
                jitter_offsets=[(0, 0), (0, 4), (0, -4)],
                min_y=WATER_Y + 0.95
            ):
                arc144_ok += 1

    # Continuous carved red-sandstone lakefront balustrade along c14_4 west & SW promenade
    for z in range(-2390, -2175, 11):
        for bx in (1691.5, 1687.5, 1630.0):
            if c144.try_add(
                "handmade_p5w5.balustrade.jaipur_promenade_10m.a",
                bx, z, rotY=90.0, scale=1.0,
                why="Pass-4 continuous carved red-sandstone lakefront promenade balustrade",
                jitter_offsets=[(0, 0), (-1.5, 0), (1.5, 0)],
                min_y=WATER_Y + 0.08
            ):
                b144_ok += 1
                break

    # Raised Kota stone plaza aprons filling bare-earth pockets between Amer Rd and lakeside promenade
    apron144_ok = 0
    for z in range(-2370, -2170, 14):
        for ax in (1648.0, 1662.0, 1676.0):
            if c144.try_add(
                "handmade_p5w5.paving.kota_apron_12m.a",
                ax, z, rotY=0.0, scale=0.96,
                why="Pass-4 raised Kota stone waterfront plaza apron eliminating bare-earth gaps",
                jitter_offsets=[(0, 0), (2, 0), (-2, 0), (0, 2)],
                min_y=WATER_Y + 0.10
            ):
                apron144_ok += 1

    # Trees, lamps, vehicles & carts along Amer Rd South (street04, street05, street06)
    life144 = 0
    for i, z in enumerate(range(-2385, -2160, 16)):
        tref = "vegetation.tree.date_palm.single" if i % 2 == 0 else "vegetation.tree.amaltas.boulevard"
        for tx in (1626.0, 1656.0, 1689.0):
            if c144.try_add(
                tref, tx, z, rotY=(i * 47) % 360, scale=1.0,
                why="Pass-4 lush avenue palm/amaltas framing Amer Rd south waterfront",
                jitter_offsets=[(0, 0), (2, 2), (-2, -2)],
                min_y=WATER_Y + 0.12
            ):
                life144 += 1
        if c144.try_add(
            "lights.post.heritage.jalmahal.a", 1625.5, z + 6, rotY=-90.0, scale=1.0,
            why="Pass-4 warm heritage streetlamp lining Amer Rd south boulevard",
            jitter_offsets=[(0, 0), (-1.5, 0), (1.5, 0)],
            min_y=WATER_Y + 0.12
        ):
            life144 += 1

    for i, z in enumerate(range(-2365, -2175, 28)):
        veh = "vehicles.auto.cng.green.a" if i % 2 == 0 else "vehicles.car.ambassador.taxi.a"
        if c144.try_add(
            veh, 1621.5, z, rotY=0.0 if i % 2 == 0 else 180.0, scale=1.0,
            why="Pass-4 parked Jaipur vehicle along Amer Rd south bazaar kerb",
            jitter_offsets=[(0, 0), (-1.5, 0), (1.5, 0), (0, 4)],
            min_y=WATER_Y + 0.12
        ):
            life144 += 1

    # 3c. SW Shore Bazaar (street07: 1720,-2160 h=130) & Kiari Bagh Fairground (street08: 1825,-2056 h=88)
    # Fill bare-dirt pockets with raised 0.36m Kota stone aprons + colonnade pavilions + balustrades + trees
    sw_aprons = 0
    # SW shore promenade diagonal (x=1715..1815, z=-2170..-2075)
    for x in range(1715, 1820, 13):
        for z in range(-2165, -2065, 11):
            if c144.try_add(
                "handmade_p5w5.paving.kota_apron_12m.a",
                x, z, rotY=0.0, scale=0.95,
                why="Pass-4 raised Kota stone plaza paving across SW promenade bazaar",
                jitter_offsets=[(0, 0), (2, 0), (0, 2)],
                min_y=WATER_Y + 0.18
            ):
                sw_aprons += 1

    # Kiari Bagh Fairground (street08 sightline: x=1825..1985, z=-2090..-2025)
    kb_aprons = 0
    for x in range(1830, 1985, 13):
        for z in range(-2085, -2028, 11):
            if c144.try_add(
                "handmade_p5w5.paving.kota_apron_12m.a",
                x, z, rotY=0.0, scale=0.95,
                why="Pass-4 raised Kota stone fairground plaza apron across Kiari Bagh",
                jitter_offsets=[(0, 0), (2, 0), (0, 2)],
                min_y=WATER_Y + 0.18
            ):
                kb_aprons += 1

    # Frame SW shore (street07) & Kiari Bagh (street08) with Pink City colonnades, balustrades, trees & shamianas
    kb_hero = 0
    # Colonnade pavilions along south edge of Kiari Bagh fairground facing north toward lake
    for x in range(1755, 1975, 48):
        if c144.try_add(
            "handmade_p5w5.arcade.promenade_colonnade.a",
            x, -2034.0, rotY=180.0, scale=1.0,
            why="Pass-4 Pink City 3-bay fairground pavilion framing Kiari Bagh south promenade",
            jitter_offsets=[(0, 0), (0, -4), (0, 4), (4, 0), (-4, 0)],
            min_y=WATER_Y + 0.18
        ):
            kb_hero += 1
    # Colonnade pavilions along SW shore bazaar (street07 sightline)
    for x, z, r in [(1734, -2148, 135), (1754, -2132, 135), (1774, -2116, 135), (1794, -2100, 135)]:
        if c144.try_add(
            "handmade_p5w5.arcade.promenade_colonnade.a",
            x, z, rotY=r, scale=1.0,
            why="Pass-4 Pink City 3-bay lakeside pavilion anchoring SW promenade bazaar",
            jitter_offsets=[(0, 0), (-3, -3), (3, 3), (0, -4)],
            min_y=WATER_Y + 0.18
        ):
            kb_hero += 1

    # Lakeside balustrades along Kiari Bagh north edge (x=1815..1985, z=-2088)
    for x in range(1815, 1985, 11):
        if c144.try_add(
            "handmade_p5w5.balustrade.jaipur_promenade_10m.a",
            x, -2088.0, rotY=0.0, scale=1.0,
            why="Pass-4 carved red-sandstone lakefront balustrade along Kiari Bagh shoreline",
            jitter_offsets=[(0, 0), (0, 2.5), (0, -2.5), (0, 5.0)],
            min_y=WATER_Y + 0.10
        ):
            kb_hero += 1

    # Lush palms, amaltas, sandstone planters, benches & shamianas across Kiari Bagh & SW shore
    for i, x in enumerate(range(1725, 1985, 18)):
        tref = "vegetation.tree.date_palm.single" if i % 2 == 0 else "vegetation.tree.amaltas.boulevard"
        z_t = -2078.0 if x >= 1820 else -2125.0
        if c144.try_add(
            tref, x, z_t, rotY=(i * 53) % 360, scale=1.0,
            why="Pass-4 lush palm/amaltas canopy shading Kiari Bagh & SW promenade",
            jitter_offsets=[(0, 0), (3, 3), (-3, -3), (0, 6)],
            min_y=WATER_Y + 0.15
        ):
            kb_hero += 1
        if i % 2 == 0:
            if c144.try_add(
                "soft_cloth.tent.shamiana_small.a", x + 5, -2046.0 if x >= 1820 else -2138.0,
                rotY=(i * 30) % 360, scale=1.0,
                why="Pass-4 festive Jaipur shamiana stall enlivening Kiari Bagh fairground",
                jitter_offsets=[(0, 0), (3, 0), (-3, 0), (0, 4)],
                min_y=WATER_Y + 0.18
            ):
                kb_hero += 1

    print(f"[c14_4 overhaul] colonnades={arc144_ok}, balustrades={b144_ok}, wf_aprons={apron144_ok}, "
          f"sw_aprons={sw_aprons}, kb_aprons={kb_aprons}, kb_hero={kb_hero}, life={life144}")

    # =========================================================================
    # 4. c16_4 MAN SAGAR DAM FORECOURT GRAND APPROACH (fixes street10 & hero03)
    #    street10 is at (2465, -2185) heading 325 (looking NW toward 2425, -2225)
    # =========================================================================
    c164 = chunks["c16_4"]
    dam_aprons = 0
    # Dense continuous raised Kota stone plaza across dam forecourt (x=2412..2476, z=-2212..-2172)
    for x in range(2416, 2476, 13):
        for z in range(-2208, -2172, 11):
            if c164.try_add(
                "handmade_p5w5.paving.kota_apron_12m.a",
                x, z, rotY=0.0, scale=0.95,
                why="Pass-4 continuous raised Kota stone plaza paving Man Sagar Dam forecourt",
                jitter_offsets=[(0, 0), (1.5, 0), (-1.5, 0), (0, 1.5)],
                min_y=WATER_Y + 0.20
            ):
                dam_aprons += 1

    dam_hero = 0
    # 3 Pink City colonnade overlook pavilions framing the Man Sagar Dam forecourt approach
    for px, pz, pr in [(2452.0, -2206.0, -11.0), (2424.0, -2196.0, 20.0), (2466.0, -2198.0, -90.0)]:
        if c164.try_add(
            "handmade_p5w5.arcade.promenade_colonnade.a",
            px, pz, rotY=pr, scale=1.0,
            why="Pass-4 Pink City 3-bay dam overlook colonnade pavilion anchoring Man Sagar Dam forecourt",
            jitter_offsets=[(0, 0), (3, 0), (-3, 0), (0, 3), (0, -3)],
            min_y=WATER_Y + 0.20
        ):
            dam_hero += 1

    # Carved red-sandstone balustrades lining the dam approach & spillway overlook
    for bx, bz, br in [
        (2458.0, -2176.0, 0.0), (2446.0, -2176.0, 0.0), (2434.0, -2176.0, 0.0),
        (2472.0, -2186.0, 90.0), (2472.0, -2198.0, 90.0),
    ]:
        if c164.try_add(
            "handmade_p5w5.balustrade.jaipur_promenade_10m.a",
            bx, bz, rotY=br, scale=1.0,
            why="Pass-4 carved red-sandstone balustrade framing Man Sagar Dam forecourt",
            jitter_offsets=[(0, 0), (2, 0), (-2, 0), (0, 2)],
            min_y=WATER_Y + 0.20
        ):
            dam_hero += 1

    # Lush palms, amaltas trees, heritage lamps & parked Ambassador/auto at dam forecourt
    for i, (tx, tz) in enumerate([
        (2446, -2188), (2436, -2184), (2460, -2184), (2422, -2186), (2456, -2200), (2432, -2204)
    ]):
        tref = "vegetation.tree.date_palm.single" if i % 2 == 0 else "vegetation.tree.amaltas.boulevard"
        if c164.try_add(
            tref, tx, tz, rotY=(i * 61) % 360, scale=1.0,
            why="Pass-4 lush shade tree framing Man Sagar Dam approach forecourt",
            jitter_offsets=[(0, 0), (2, 2), (-2, -2)],
            min_y=WATER_Y + 0.20
        ):
            dam_hero += 1
        if c164.try_add(
            "lights.post.heritage.jalmahal.a", tx + 3.0, tz + 2.0, rotY=0.0, scale=1.0,
            why="Pass-4 warm heritage lamp lighting Man Sagar Dam forecourt",
            jitter_offsets=[(0, 0), (-2, 0), (0, -2)],
            min_y=WATER_Y + 0.20
        ):
            dam_hero += 1

    for veh, vx, vz, vr in [
        ("vehicles.car.ambassador.taxi.a", 2450.0, -2182.0, 325.0),
        ("vehicles.auto.cng.green.a", 2442.0, -2186.0, 315.0),
    ]:
        if c164.try_add(
            veh, vx, vz, rotY=vr, scale=1.0,
            why="Pass-4 parked Jaipur visitor vehicle at Man Sagar Dam overlook forecourt",
            jitter_offsets=[(0, 0), (2, 0), (-2, 0), (0, 2)],
            min_y=WATER_Y + 0.20
        ):
            dam_hero += 1

    print(f"[c16_4 dam overhaul] aprons={dam_aprons}, hero_and_life={dam_hero}")

    # Save all modified chunks
    total_final = 0
    for c, cb in chunks.items():
        cb.save()
        total_final += len(cb.pls)
        print(f"Saved {c}: {len(cb.pls)} placements (+{cb.added}, -{cb.removed})")
    print(f"TOTAL z08 placements (non-empty chunks): {total_final}")


if __name__ == "__main__":
    main()
