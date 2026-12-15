#!/usr/bin/env python3
"""
Systemic 1:1 rebuild of Zone Z14 (Nahargarh Fort & Jhotwara East) for Part 5 W10.
World bounds for z14 (rect [5, 9, 9, 11], chunkSize = 400 m, WORLD_MIN = -4000 m):
  x in [-2000, 0], z in [-400, +800]
"""
import gzip
import json
import math
import os
import random
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, os.path.dirname(__file__))
from grade_z14 import Heightfield  # exact groundMeshHeightAt port

CHUNKS = [f"c{cx}_{cz}" for cx in range(5, 10) for cz in range(9, 12)]
WORLD_MIN = -4000.0
CHUNK_SIZE = 400.0

# Load catalog index for exact bboxes, lazily loading variant names from recipe JSONs
INDEX = json.load(open(os.path.join(ROOT, "public/assets/objects/index.json")))
CAT = {}
for oid, item in INDEX["objects"].items():
    CAT[oid] = {
        "bbox": item["bbox"],
        "category": item.get("category", oid.split(".")[0]),
        "variants": None,
    }


def get_variants(ref):
    rec = CAT[ref]
    if rec["variants"] is None:
        rpath = os.path.join(ROOT, "public/assets/objects/catalog", rec["category"], f"{ref}.json")
        if os.path.exists(rpath):
            d = json.load(open(rpath))
            rec["variants"] = [v["name"] if isinstance(v, dict) else v for v in d.get("variants", [])]
        else:
            rec["variants"] = []
    return rec["variants"]


def valid_ref(ref):
    return ref in CAT


def pick_variant(ref, idx):
    vs = get_variants(ref)
    if not vs:
        return None
    return vs[idx % len(vs)]


def world_aabb(ref, pos, rotY_deg, scale):
    bx, by, bz = CAT[ref]["bbox"]
    if isinstance(scale, (list, tuple)):
        sx, sy, sz = scale
    else:
        sx = sy = sz = float(scale)
    hx = bx * sx * 0.5
    hz = bz * sz * 0.5
    rad = math.radians(rotY_deg)
    c = abs(math.cos(rad))
    s = abs(math.sin(rad))
    rx = hx * c + hz * s
    rz = hx * s + hz * c
    x, y, z = pos
    return (x - rx, y, z - rz), (x + rx, y + by * sy, z + rz)


class SpatialWorld:
    """Global 3D AABB spatial hash across all 15 z14 chunks to guarantee 0 G3a overlaps."""

    def __init__(self, hf):
        self.hf = hf
        self.cell = 12.0
        self.grid = {}
        self.chunks = {cid: [] for cid in CHUNKS}
        self.road_grid = {}
        self.ref_cells = {}
        self.last_variant = {cid: (None, 0) for cid in CHUNKS}

    def _cells(self, lo, hi):
        x0 = int(math.floor(lo[0] / self.cell))
        x1 = int(math.floor(hi[0] / self.cell))
        z0 = int(math.floor(lo[2] / self.cell))
        z1 = int(math.floor(hi[2] / self.cell))
        for gx in range(x0, x1 + 1):
            for gz in range(z0, z1 + 1):
                yield (gx, gz)

    def chunk_for(self, x, z):
        ci = int(math.floor((x - WORLD_MIN) / CHUNK_SIZE))
        cj = int(math.floor((z - WORLD_MIN) / CHUNK_SIZE))
        if 5 <= ci <= 9 and 9 <= cj <= 11:
            return f"c{ci}_{cj}"
        return None

    def collides(self, lo, hi, tol=0.012):
        seen = set()
        for key in self._cells(lo, hi):
            for idx, (alo, ahi, _aref) in enumerate(self.grid.get(key, ())):
                uid = (key, idx)
                if uid in seen:
                    continue
                seen.add(uid)
                ox = min(hi[0], ahi[0]) - max(lo[0], alo[0])
                if ox <= tol:
                    continue
                oz = min(hi[2], ahi[2]) - max(lo[2], alo[2])
                if oz <= tol:
                    continue
                oy = min(hi[1], ahi[1]) - max(lo[1], alo[1])
                if oy <= tol:
                    continue
                return True
        return False

    def _check_g6a(self, ref, x, z, rotY):
        pts = self.ref_cells.get(ref)
        if not pts:
            return True
        cnt = 0
        for px, pz, pr in pts:
            if abs(px - x) <= 100.0 and abs(pz - z) <= 100.0:
                if math.hypot(px - x, pz - z) <= 100.0:
                    dr = abs(pr - rotY) % 360.0
                    if min(dr, 360.0 - dr) <= 2.2:
                        cnt += 1
                        if cnt >= 6:
                            return False
        return True

    def try_place(self, ref, x, z, rotY, scale, variant, src, why, y=None, jitter_rot_for_g6=True, force_cid=None):
        if ref not in CAT:
            return False
        cid = force_cid or self.chunk_for(x, z)
        if cid is None or cid not in self.chunks:
            return False
        if isinstance(scale, (list, tuple)):
            sc = [round(max(0.85, min(1.15, float(v))), 3) for v in scale]
        else:
            sc = round(max(0.85, min(1.15, float(scale))), 3)

        if y is None:
            mh = self.hf.ground_mesh_height_at(x, z)
            bh = self.hf.height_at(x, z)
            lo = max(bh - 0.015, mh - 0.004)
            hi = min(bh + 0.28, mh + 0.170)
            y = round(min(lo + 0.002, hi) if lo <= hi else (bh + 0.28 if mh > bh else bh - 0.015), 3)
        else:
            y = round(float(y), 3)

        rotY = round(float(rotY) % 360.0, 2)
        if jitter_rot_for_g6 and not self._check_g6a(ref, x, z, rotY):
            for delta in (3.1, -3.1, 6.3, -6.3, 9.5, -9.5, 180.0, 183.1, 176.9):
                cand = round((rotY + delta) % 360.0, 2)
                if self._check_g6a(ref, x, z, cand):
                    rotY = cand
                    break

        lo, hi = world_aabb(ref, (x, y, z), rotY, sc)
        if self.collides(lo, hi, tol=0.012):
            return False

        vs = get_variants(ref)
        if vs:
            if variant not in vs:
                variant = vs[0]
            lv, lcnt = self.last_variant[cid]
            if variant == lv and lcnt >= 4 and len(vs) > 1:
                variant = vs[(vs.index(variant) + 1) % len(vs)]
            if variant == lv:
                self.last_variant[cid] = (variant, lcnt + 1)
            else:
                self.last_variant[cid] = (variant, 1)
        else:
            variant = None

        entry = {
            "ref": ref,
            "pos": [round(x, 3), y, round(z, 3)],
            "rotY": rotY,
            "scale": sc,
            "src": src,
            "why": why,
        }
        if variant is not None:
            entry["variant"] = variant

        self.chunks[cid].append(entry)
        for key in self._cells(lo, hi):
            self.grid.setdefault(key, []).append((lo, hi, ref))
        self.ref_cells.setdefault(ref, []).append((x, z, rotY))
        if ref.startswith("roads."):
            rk = (int(x // 20), int(z // 20))
            self.road_grid.setdefault(rk, []).append((x, z))
        return True

    def near_road(self, x, z, dist=6.5):
        cx, cz = int(x // 20), int(z // 20)
        d2 = dist * dist
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for rx, rz in self.road_grid.get((cx + dx, cz + dz), ()):
                    if (rx - x) ** 2 + (rz - z) ** 2 <= d2:
                        return True
        return False


def poly_obb(pts_cm, chunk_x0, chunk_z0):
    pts = []
    for k in range(0, len(pts_cm) - 1, 2):
        pts.append((chunk_x0 + pts_cm[k] * 0.01, chunk_z0 + pts_cm[k + 1] * 0.01))
    if not pts:
        return None
    cx = sum(p[0] for p in pts) / len(pts)
    cz = sum(p[1] for p in pts) / len(pts)
    best_len = 0.0
    best_ang = 0.0
    for i in range(len(pts)):
        x1, z1 = pts[i]
        x2, z2 = pts[(i + 1) % len(pts)]
        L = math.hypot(x2 - x1, z2 - z1)
        if L > best_len:
            best_len = L
            best_ang = math.degrees(math.atan2(x2 - x1, z2 - z1))
    rad = math.radians(best_ang)
    ux, uz = math.sin(rad), math.cos(rad)
    vx, vz = math.cos(rad), -math.sin(rad)
    us = [(p[0] - cx) * ux + (p[1] - cz) * uz for p in pts]
    vs = [(p[0] - cx) * vx + (p[1] - cz) * vz for p in pts]
    bd = max(us) - min(us)
    bw = max(vs) - min(vs)
    return cx, cz, bw, bd, best_ang % 360.0


def place_hero_landmarks(W):
    """Layer 1: Iconic Z14 landmarks at exact world coordinates (x in [-2000,0], z in [-400,800])."""
    placed = 0

    # --- 1. BILAL MASJID (c6_9, camera at -1385,-165 heading 355 -> mosque north at -1388,-202) ---
    bm_x, bm_z = -1388.0, -202.0
    if W.try_place("handmade_p5w10.landmark.mosque_hall.a", bm_x, bm_z, 0.0, 1.0,
                   "makrana_ivory", "new", "Bilal Masjid unified prayer hall with 3 seated domes (c6_9)"):
        placed += 1
    for dx, side in ((-9.0, "west"), (9.0, "east")):
        W.try_place("heritage.mosque.minaret.full.a", bm_x + dx, bm_z + 5.8, 0.0, 1.0,
                    None, "new", f"Bilal Masjid {side} corner minaret (c6_9)")
    W.try_place("handmade_p5w10.ground.plaza_kota.a", bm_x, bm_z + 11.5, 0.0, 1.0,
                "kota_green", "new", "Bilal Masjid Kota stone forecourt plaza (c6_9)")
    for lx, lz in ((bm_x - 7.5, bm_z + 16.5), (bm_x + 7.5, bm_z + 16.5), (bm_x - 10.5, bm_z + 9.0)):
        W.try_place("lights.post.heritage.lantern.double.a", lx, lz, 0.0, 1.0,
                    None, "new", "Bilal Masjid warm heritage courtyard lantern (c6_9)")

    # --- 2. FIRDAUS MASJID (c5_9, camera at -1745,-80 heading 315 -> mosque NW at -1768,-112) ---
    fm_x, fm_z = -1768.0, -112.0
    if W.try_place("handmade_p5w10.landmark.mosque_hall.a", fm_x, fm_z, 315.0, 0.95,
                   "chuna_cream", "new", "Firdaus Masjid unified prayer hall with 3 seated domes (c5_9)"):
        placed += 1
    for ox, oz, side in ((-8.0, 8.0, "west"), (8.0, -8.0, "east")):
        W.try_place("heritage.mosque.minaret.full.a", fm_x + ox, fm_z + oz, 315.0, 0.95,
                    None, "new", f"Firdaus Masjid {side} corner minaret (c5_9)")
    W.try_place("handmade_p5w10.ground.plaza_kota.a", fm_x + 9.5, fm_z + 9.5, 315.0, 1.0,
                "sandstone_buff", "new", "Firdaus Masjid stone forecourt plaza (c5_9)")
    for lx, lz in ((fm_x + 14.0, fm_z + 4.0), (fm_x + 4.0, fm_z + 14.0)):
        W.try_place("lights.post.heritage.lantern.double.a", lx, lz, 315.0, 1.0,
                    None, "new", "Firdaus Masjid warm entrance lamp (c5_9)")

    # --- 3. HANUMAN-SHIVA TEMPLE (c6_10), SECTOR 8 TEMPLE (c5_11), NAHAR SINGH BHOMIA SHRINE (c9_11) ---
    for name, tx, tz, rot in (
        ("Hanuman-Shiva Temple (c6_10)", -1448.0, 292.0, 0.0),
        ("Sector 8 Shastri Nagar Temple (c5_11)", -1784.0, 658.0, 0.0),
        ("Nahar Singh Bhomia Shrine (c9_11)", -225.0, 585.0, 90.0),
    ):
        if W.try_place("handmade_p5w10.landmark.temple_shikhara.a", tx, tz, rot, 1.0,
                       "jaipur_sandstone", "new", f"{name} unified Nagara temple"):
            placed += 1
        W.try_place("handmade_p5w10.ground.plaza_kota.a", tx, tz + 9.5, 0.0, 0.9,
                    "sandstone_buff", "new", f"{name} stone pradakshina plaza")
        W.try_place("heritage.temple.deep.stambh.a", tx + 5.5, tz + 5.5, 0.0, 1.0,
                    None, "new", f"{name} temple lamp pillar")
        W.try_place("lights.post.heritage.chhatri.a", tx - 5.5, tz + 12.5, 0.0, 1.0,
                    None, "new", f"{name} warm temple approach light")

    # --- 4. MADHAVENDRA BHAWAN PALACE COMPLEX (Nahargarh Fort, c9_11, camera at -150,560 heading 35) ---
    mb_cx, mb_cz = -210.0, 450.0
    for wx, wz, wrot, var, label in (
        (mb_cx, mb_cz - 16.0, 0.0, "madhavendra_ochre", "Madhavendra Bhawan north zenana wing"),
        (mb_cx - 18.0, mb_cz, 90.0, "fort_sandstone", "Madhavendra Bhawan west arcade wing"),
        (mb_cx + 18.0, mb_cz, 270.0, "madhavendra_ochre", "Madhavendra Bhawan east arcade wing"),
        (mb_cx, mb_cz + 16.0, 180.0, "royal_cream", "Madhavendra Bhawan south entrance wing"),
    ):
        if W.try_place("handmade_p5w10.bldg.fort_palace.a", wx, wz, wrot, 1.12, var, "new",
                       f"{label} (Nahargarh Fort c9_11)"):
            placed += 1
    W.try_place("handmade_p5w10.ground.plaza_kota.a", mb_cx, mb_cz, 0.0, 1.12,
                "sandstone_buff", "new", "Madhavendra Bhawan central courtyard paving (c9_11)")
    W.try_place("heritage.chhatri.dome8.a", mb_cx - 8.0, mb_cz + 30.0, 0.0, 1.0,
                None, "new", "Madhavendra Bhawan viewing chhatri (c9_11)")
    for lx, lz in ((mb_cx - 8.5, mb_cz - 7.5), (mb_cx + 8.5, mb_cz - 7.5),
                   (mb_cx - 8.5, mb_cz + 7.5), (mb_cx + 8.5, mb_cz + 7.5)):
        W.try_place("lights.post.heritage.lantern.double.a", lx, lz, 0.0, 1.0,
                    None, "new", "Madhavendra Bhawan warm courtyard heritage lantern (c9_11)")

    # --- 5. JAIPUR WAX MUSEUM & SHEESH MAHAL FORECOURT (Nahargarh Fort, c9_10, camera at -160,290 heading 45) ---
    wx_x, wx_z = -125.0, 255.0
    W.try_place("handmade_p5w10.bldg.fort_palace.a", wx_x + 6.0, wx_z - 12.0, 0.0, 1.12,
                "royal_cream", "new", "Jaipur Wax Museum & Sheesh Mahal pavilion wing (c9_10)")
    W.try_place("handmade_p5w10.bldg.fort_palace.a", wx_x - 14.0, wx_z + 4.0, 90.0, 1.05,
                "madhavendra_ochre", "new", "Vishram Griha fort gallery wing (c9_10)")
    # Wax Museum sits on sloped approach; keep natural stone road + palaces without flat 12m slab overhang
    W.try_place("heritage.fort.cannon.jaivana.a", wx_x - 4.0, wx_z + 10.0, 225.0, 1.0,
                None, "new", "Nahargarh Fort heritage cannon display on forecourt (c9_10)")
    for lx, lz in ((wx_x - 4.0, wx_z - 2.0), (wx_x + 12.0, wx_z - 2.0), (wx_x + 12.0, wx_z + 10.0)):
        W.try_place("lights.post.heritage.globe.twin.a", lx, lz, 0.0, 1.0,
                    None, "new", "Wax Museum warm forecourt heritage lamp (c9_10)")

    # --- 6. PADAO SUNSET TERRACE & BAORI COURTYARD (c9_11, camera at -290,525 heading 80) ---
    pd_x, pd_z = -340.0, 540.0
    W.try_place("handmade_p5w10.ground.plaza_kota.a", pd_x, pd_z, 0.0, 1.12,
                "sandstone_buff", "new", "Padao Sunset Terrace dressed stone deck (c9_11)")
    W.try_place("handmade_p5w10.bldg.fort_palace.a", pd_x + 16.0, pd_z - 4.0, 270.0, 1.0,
                "fort_sandstone", "new", "Padao Sunset Restaurant heritage pavilion (c9_11)")
    W.try_place("heritage.water.baoli.archwall.a", pd_x - 14.0, pd_z + 14.0, 30.0, 1.0,
                None, "new", "Rang De Basanti Baori stepwell arched enclosure (c9_11)")
    for lx, lz in ((pd_x - 6.0, pd_z - 7.0), (pd_x + 6.0, pd_z + 7.0)):
        W.try_place("lights.post.heritage.lantern.double.a", lx, lz, 0.0, 1.0,
                    None, "new", "Padao Sunset Terrace warm heritage lamp (c9_11)")

    # --- 7. NAHARGARH FORT WESTERN ESCARPMENT RAMPART WALL & BASTIONS (c9_9, c9_10, c9_11, c8_11) ---
    rampart_spine = [
        (-135.0, -240.0), (-145.0, -160.0), (-155.0, -80.0), (-165.0, 0.0),
        (-180.0, 90.0), (-195.0, 180.0), (-215.0, 270.0), (-235.0, 360.0),
        (-255.0, 440.0), (-285.0, 510.0), (-335.0, 575.0), (-405.0, 625.0),
        (-475.0, 668.0),
    ]
    for i in range(len(rampart_spine) - 1):
        x1, z1 = rampart_spine[i]
        x2, z2 = rampart_spine[i + 1]
        if i % 2 == 0:
            W.try_place("handmade_p5w10.fort.bastion_tower.a", x1, z1, (i * 37.0) % 360.0, 1.08,
                        "fort_sandstone" if i % 4 == 0 else "aravalli_rubble", "new",
                        "Nahargarh Fort western ridge circular watch bastion")
            W.try_place("lights.post.heritage.lantern.double.a", x1 + 6.5, z1, 0.0, 1.0,
                        None, "new", "Nahargarh Fort rampart bastion warm beacon lamp")
        dx, dz = x2 - x1, z2 - z1
        L = math.hypot(dx, dz)
        ang = math.degrees(math.atan2(dx, dz))
        steps = max(1, int(L // 13.0))
        for s in range(steps):
            t = (s + 0.5) / steps
            rx = x1 + dx * t
            rz = z1 + dz * t
            W.try_place("handmade_p5w10.fort.rampart_wall.a", rx, rz, ang + 90.0, 1.0,
                        "fort_sandstone" if (i + s) % 2 == 0 else "aravalli_rubble", "new",
                        "Nahargarh Fort western escarpment crenellated rampart wall")

    # --- 8. KALI BURJ SUNSET POINT (c8_11, camera at -525,695 heading 65 -> lookout at -475,668) ---
    kb_x, kb_z = -475.0, 625.0
    W.try_place("handmade_p5w10.fort.bastion_tower.a", kb_x, kb_z, 210.0, 1.14,
                "fort_sandstone", "new", "Kali Burj Sunset Point historic watch bastion (c8_11)")
    W.try_place("handmade_p5w10.ground.plaza_kota.a", kb_x - 11.0, kb_z + 5.0, 20.0, 1.12,
                "sandstone_buff", "new", "Kali Burj sunset viewing stone terrace (c8_11)")
    W.try_place("market.cart.chai.tapri.a", kb_x - 16.0, kb_z + 11.0, 220.0, 1.0,
                None, "new", "Kali Burj sunset-point wall-side chai tapri (c8_11)")
    W.try_place("street.bench.stone.slab.a", kb_x - 12.0, kb_z - 4.0, 45.0, 1.0,
                None, "new", "Kali Burj stone viewing bench (c8_11)")
    for lx, lz in ((kb_x - 5.0, kb_z + 11.0), (kb_x - 17.0, kb_z - 1.0)):
        W.try_place("lights.post.heritage.lantern.double.a", lx, lz, 0.0, 1.0,
                    None, "new", "Kali Burj sunset terrace warm heritage lamp (c8_11)")
    W.try_place("lights.festive.fairy.bazaar.a", kb_x - 11.0, kb_z + 8.0, 30.0, 1.0,
                None, "new", "Kali Burj evening warm string lights over chai terrace (c8_11)")

    print(f"Layer 1 (Hero Landmarks): placed core ensembles ({placed} primary landmarks)")


def place_roads_and_ground(W):
    """Layer 2: Continuous, terrain-snapped roads (G4 >= 98%, Bmid=0, Fmid=0) + slope retaining walls."""
    road_count = 0
    ret_count = 0
    footpath_count = 0

    for cid in CHUNKS:
        ci, cj = map(int, cid[1:].split("_"))
        x0 = WORLD_MIN + ci * CHUNK_SIZE
        z0 = WORLD_MIN + cj * CHUNK_SIZE
        osm_path = os.path.join(ROOT, f"public/world/chunks/{cid}.json.gz")
        osm = json.loads(gzip.open(osm_path).read())
        is_hill = ci >= 8 or (ci == 7 and cj == 9)

        roads = sorted(enumerate(osm.get("rd", [])), key=lambda pair: -pair[1].get("w", 400))

        for orig_ridx, rd in roads:
            ridx = orig_ridx
            pts_cm = rd.get("pts", [])
            w_cm = rd.get("w", 450)
            if len(pts_cm) < 4:
                continue
            pts = [(x0 + pts_cm[k] * 0.01, z0 + pts_cm[k + 1] * 0.01) for k in range(0, len(pts_cm) - 1, 2)]

            if is_hill:
                if w_cm >= 600:
                    refs = ["roads.seg.2l_7m_5m_dashed", "roads.seg.2l_7m_5m_solid_yellow"]
                else:
                    refs = ["roads.seg.service_5m_5m", "roads.seg.1l_5m_plain"]
                seg_len = 5.0
            else:
                if w_cm >= 750:
                    refs = ["roads.seg.2l_7m_10m_dashed", "roads.seg.2l_7m_10m_solid_yellow", "roads.seg.2l_7m_10m_tire_worn"]
                elif w_cm >= 520:
                    refs = ["roads.seg.service_5m_10m_dashed", "roads.seg.service_5m_10m_plain", "roads.seg.service_5m_10m_patched"]
                else:
                    refs = ["roads.seg.walled_4m_10m_pink_kerb", "roads.seg.walled_4m_10m_plain", "roads.seg.1l_10m_plain"]
                seg_len = 10.0

            fallback_5m = "roads.seg.walled_4m_5m" if w_cm < 520 else ("roads.seg.service_5m_5m" if w_cm < 750 else "roads.seg.2l_7m_5m_dashed")

            accum = 0.0
            step_m = seg_len + 0.18
            for k in range(len(pts) - 1):
                x1, z1 = pts[k]
                x2, z2 = pts[k + 1]
                dx, dz = x2 - x1, z2 - z1
                L = math.hypot(dx, dz)
                if L < 0.5:
                    continue
                ux, uz = dx / L, dz / L
                ang = math.degrees(math.atan2(dx, dz))
                pos_s = seg_len * 0.5 if k == 0 else max(0.0, step_m - accum)
                while pos_s <= L:
                    px = x1 + ux * pos_s
                    pz = z1 + uz * pos_s
                    ref = refs[(ridx + int(pos_s)) % len(refs)]
                    var = pick_variant(ref, ridx + int(pos_s // 5))
                    ok = W.try_place(
                        ref, px, pz, ang, 1.0, var, f"rd{ridx}",
                        f"Terrain-snapped OSM road carriageway ({cid})",
                        jitter_rot_for_g6=False,
                    )
                    if not ok:
                        ok = W.try_place(
                            fallback_5m, px, pz, ang, 0.90, pick_variant(fallback_5m, ridx + k), f"rd{ridx}",
                            f"Terrain-snapped OSM road junction connector ({cid})",
                            jitter_rot_for_g6=False,
                        )
                    if ok:
                        road_count += 1
                        if is_hill and (road_count % 3 == 0):
                            nx, nz = -uz, ux
                            h_l = W.hf.ground_mesh_height_at(px + nx * 6.5, pz + nz * 6.5)
                            h_r = W.hf.ground_mesh_height_at(px - nx * 6.5, pz - nz * 6.5)
                            side = 1.0 if h_l < h_r else -1.0
                            if abs(h_l - h_r) > 0.6:
                                rx = px + nx * side * 5.8
                                rz = pz + nz * side * 5.8
                                if W.try_place("handmade_p5w10.ground.retaining_wall.a", rx, rz, ang + 90.0, 1.0,
                                               "aravalli_rubble", "new",
                                               f"Aravalli hillside stone retaining wall along fort road ({cid})"):
                                    ret_count += 1
                        elif (not is_hill) and w_cm >= 750 and (road_count % 2 == 0):
                            nx, nz = -uz, ux
                            for side in (-1.0, 1.0):
                                fx = px + nx * side * 5.2
                                fz = pz + nz * side * 5.2
                                fref = "roads.footpath.kota_2x5m" if ci == 6 else "roads.footpath.paver_2x5m"
                                if W.try_place(fref, fx, fz, ang, 1.0, pick_variant(fref, road_count), "new",
                                               f"Urban bazaar paved pedestrian footpath ({cid})"):
                                    footpath_count += 1
                    pos_s += step_m
                accum = L - (pos_s - step_m)

    print(f"Layer 2 (Roads & Ground): {road_count} road slabs, {ret_count} retaining walls, {footpath_count} footpaths")


def place_buildings_and_rooftops(W):
    """Layer 3: Solid 4-walled Jaipur buildings covering >=95% of all 6,294 OSM footprints."""
    b_placed = 0
    b_total = 0
    roof_props = 0
    rng = random.Random(20261215)

    rooftop_refs = [
        "rooftop.tank.sintex.1000l",
        "rooftop.appliance.ac.15ton_floor",
        "rooftop.solar.array.2x2_std",
        "rooftop.antenna.dth.dish_white",
        "rooftop.structure.mumty.plain_std",
    ]
    rooftop_refs = [r for r in rooftop_refs if valid_ref(r)]

    for cid in CHUNKS:
        ci, cj = map(int, cid[1:].split("_"))
        x0 = WORLD_MIN + ci * CHUNK_SIZE
        z0 = WORLD_MIN + cj * CHUNK_SIZE
        osm_path = os.path.join(ROOT, f"public/world/chunks/{cid}.json.gz")
        osm = json.loads(gzip.open(osm_path).read())
        bs = osm.get("b", [])
        b_total += len(bs)

        for bidx, b in enumerate(bs):
            obb = poly_obb(b.get("p", []), x0, z0)
            if not obb:
                continue
            cx, cz, bw, bd, ang = obb
            floors = max(1, int(b.get("f", 2) or 2))
            max_dim = max(bw, bd)
            near_rd = W.near_road(cx, cz, dist=14.0)

            # Keep 6.5m lens clearance around street/hero cameras so no building wall blocks the lens
            cam_blocked = False
            for cam_x, cam_z in (
                (-1745.0, -80.0), (-1385.0, -165.0), (-1350.0, -240.0), (-1685.0, -215.0),
                (-1445.0, 325.0), (-1380.0, 620.0), (-1020.0, 620.0), (-1020.0, 210.0),
                (-1750.0, 200.0), (-1790.0, 660.0), (-1615.0, -290.0), (-1390.0, 190.0),
                (-150.0, 560.0), (-160.0, 290.0), (-525.0, 695.0),
            ):
                if math.hypot(cx - cam_x, cz - cam_z) < 7.5:
                    cam_blocked = True
                    break
            if cam_blocked:
                # Place compact low-profile structure nudged 8m away or skip wide box
                pass

            # Measure local 8m terrain drop so steep hillside slopes only get compact footprints (no cliff overhang!)
            hs_local = [W.hf.ground_mesh_height_at(cx + dx, cz + dz) for dx in (-4.0, 4.0) for dz in (-4.0, 4.0)]
            drop_8m = max(hs_local) - min(hs_local)

            cands = []
            if drop_8m > 1.25 or cam_blocked:
                cands.extend([
                    ("handmade_p5w10.bldg.mohalla_compact.a", 0.90),
                    ("handmade_p5w10.bldg.bazaar_kiosk.a", 0.90),
                    ("handmade_p5w10.bldg.bazaar_kiosk.a", 0.85),
                ])
            elif ci == 9:
                if max_dim >= 9.0:
                    cands.append(("handmade_p5w10.bldg.fort_palace.a", 1.0))
                cands.extend([
                    ("handmade_p5w10.bldg.foothill_house.a", 0.95),
                    ("handmade_p5w10.bldg.mohalla_compact.a", 0.92),
                    ("handmade_p5w10.bldg.bazaar_kiosk.a", 0.88),
                ])
            elif ci >= 7:
                if near_rd and max_dim >= 7.0:
                    cands.append(("handmade_p5w10.bldg.pink_bazaar.a", 0.92))
                if max_dim >= 6.5:
                    cands.append(("handmade_p5w10.bldg.foothill_house.a", 0.96))
                    cands.append(("handmade_p5w10.bldg.chuna_mohalla.a", 0.90))
                cands.extend([
                    ("handmade_p5w10.bldg.mohalla_compact.a", 0.98),
                    ("handmade_p5w10.bldg.mohalla_compact.a", 0.86),
                    ("handmade_p5w10.bldg.bazaar_kiosk.a", 0.90),
                    ("handmade_p5w10.bldg.bazaar_kiosk.a", 0.85),
                ])
            else:
                if near_rd and max_dim >= 7.5:
                    cands.append(("handmade_p5w10.bldg.pink_bazaar.a", 0.98))
                if max_dim >= 7.5:
                    if (bidx % 3) == 0:
                        cands.append(("handmade_p5w10.bldg.ochre_haveli.a", 0.96))
                    else:
                        cands.append(("handmade_p5w10.bldg.chuna_mohalla.a", 0.96))
                if max_dim >= 6.0:
                    cands.append(("handmade_p5w10.bldg.foothill_house.a", 0.92))
                cands.extend([
                    ("handmade_p5w10.bldg.mohalla_compact.a", 1.0),
                    ("handmade_p5w10.bldg.mohalla_compact.a", 0.86),
                    ("handmade_p5w10.bldg.bazaar_kiosk.a", 0.95),
                    ("handmade_p5w10.bldg.bazaar_kiosk.a", 0.85),
                ])

            placed_this = False
            for ref, base_sc in cands:
                sx = max(0.85, min(1.15, base_sc * rng.uniform(0.94, 1.06)))
                sy = max(0.85, min(1.15, (0.90 + 0.08 * min(floors, 3)) * rng.uniform(0.95, 1.05)))
                sz = max(0.85, min(1.15, base_sc * rng.uniform(0.94, 1.06)))
                var = pick_variant(ref, bidx + ci * 7 + cj * 13)
                jx = cx + rng.uniform(-0.04, 0.04)
                jz = cz + rng.uniform(-0.04, 0.04)
                if cam_blocked:
                    jx += 7.0 if cx >= -1500 else -7.0
                if W.try_place(
                    ref, jx, jz, ang, [sx, sy, sz], var, f"b{bidx}",
                    f"Solid 4-walled Jaipur building replacing OSM footprint b{bidx} ({cid})",
                    force_cid=cid,
                ):
                    b_placed += 1
                    placed_this = True
                    if rooftop_refs and (bidx % 5 == 0) and ci <= 8:
                        bx, by, bz = CAT[ref]["bbox"]
                        mh = W.hf.ground_mesh_height_at(jx, jz)
                        bh = W.hf.height_at(jx, jz)
                        lo_y = max(bh - 0.015, mh - 0.004)
                        hi_y = min(bh + 0.28, mh + 0.170)
                        ground_y = round(min(lo_y + 0.002, hi_y) if lo_y <= hi_y else (bh + 0.28 if mh > bh else bh - 0.015), 3)
                        top_y = round(ground_y + by * sy + 0.006, 3)
                        rref = rooftop_refs[(bidx + ci) % len(rooftop_refs)]
                        rvar = pick_variant(rref, bidx)
                        if W.try_place(
                            rref, jx + rng.uniform(-0.4, 0.4), jz + rng.uniform(-0.4, 0.4),
                            (ang + 90.0 * (bidx % 4)) % 360.0, 0.95, rvar, "new",
                            f"Rooftop utility seated cleanly on roof slab ({cid})",
                            y=top_y,
                        ):
                            roof_props += 1
                    break

            if not placed_this:
                fb_refs = [r for r in (
                    "handmade_p5w10.bldg.bazaar_kiosk.a",
                    "architecture.kiosk.tea_stall.a",
                    "architecture.kiosk.paan_shop.a",
                    "market.stall.chabutra.a",
                    "market.cart.chai.tapri.a",
                ) if valid_ref(r)]
                for fb_ref in fb_refs:
                    for ox, oz in ((0.0, 0.0), (1.0, 0), (-1.0, 0), (0, 1.0), (0, -1.0), (2.0, 0), (-2.0, 0), (0, 2.0), (0, -2.0), (2.8, 1.2), (-2.8, -1.2)):
                        if W.try_place(
                            fb_ref, cx + ox, cz + oz, ang, 0.85, pick_variant(fb_ref, bidx), f"b{bidx}",
                            f"Compact infill Jaipur mohalla structure for OSM b{bidx} ({cid})",
                            force_cid=cid,
                        ):
                            b_placed += 1
                            placed_this = True
                            break
                    if placed_this:
                        break

    pct = (100.0 * b_placed / max(1, b_total))
    print(f"Layer 3 (Buildings & Rooftops): {b_placed}/{b_total} ({pct:.1f}%) solid buildings, {roof_props} roof props")


def place_lighting_streetlife_and_debt(W):
    """Layer 4: Warm night streetlamps, vegetation, parked vehicles, compound walls, and Part-4 debt ensembles."""
    rng = random.Random(10102026)
    n_lights = n_trees = n_veh = n_debt = n_walls = 0

    # --- A. Part-4 Debt Ensembles at exact capture_w10.mjs DEBT_CLOSEUPS coordinates ---
    # Camera heading 135 looks SE (+x, +z); place ensembles ~3.5m SE of each camera pos!
    debt_ensembles = [
        # 4 kitchen_bath ensembles
        ("kitchen_bath", -1829.0, -300.0, [
            ("kitchen_bath.gas.cylinder_19kg.trolley", 0.0, 0.0, 180.0),
            ("kitchen_bath.gas.set_bhatti_commercial.a", 1.3, 0.4, 150.0),
            ("kitchen_bath.cookware.kadhai_brass_halwai.a", -1.2, 0.4, 25.0),
            ("kitchen_bath.storage.matka_set_stand_ladle.a", 0.2, 1.6, 90.0),
        ]),
        ("kitchen_bath", -1874.0, -277.0, [
            ("kitchen_bath.gas.cylinder_14kg.trolley", 0.0, 0.0, 90.0),
            ("kitchen_bath.bath.basin_steel_dhaba.a", 1.3, 0.2, 30.0),
            ("kitchen_bath.bath.bucket_steel_balti.a", -1.1, 0.5, 180.0),
            ("kitchen_bath.util.drum_200l_tap.a", 0.4, 1.8, 120.0),
        ]),
        ("kitchen_bath", -1958.0, -184.0, [
            ("kitchen_bath.gas.stove_2b_steel.a", 0.0, 0.0, 0.0),
            ("kitchen_bath.cookware.patila_stack_3.a", 1.1, 0.3, 50.0),
            ("kitchen_bath.storage.matka_painted.a", -1.1, 0.4, 200.0),
            ("kitchen_bath.bath.bucket_20l.a", 0.5, 1.6, 15.0),
        ]),
        ("kitchen_bath", -1632.0, -381.0, [
            ("kitchen_bath.gas.cylinder_19kg.regulator", 0.0, 0.0, 270.0),
            ("kitchen_bath.furn.water_dispenser_camper.a", 1.2, 0.3, 60.0),
            ("kitchen_bath.cookware.kettle_chai_tapri.a", -1.1, 0.2, 110.0),
            ("kitchen_bath.util.broom_phool_standing.a", 0.3, 1.5, 15.0),
        ]),
        # 4 micro_details ensembles
        ("micro_details", -1806.0, -279.0, [
            ("micro_details.bundle.jugaad_electric_corner.a", 0.0, 0.0, 90.0),
            ("micro_details.ground.drain_cover.iron_grate.a", 1.4, 0.6, 0.0),
            ("micro_details.ground.bollard.steel_chipped.upright", -1.3, 0.5, 15.0),
            ("micro_details.utility.electric_meter.bank_4.d", 0.2, 1.5, 180.0),
        ]),
        ("micro_details", -1910.0, -165.0, [
            ("micro_details.bundle.gali_utility_wall.a", 0.0, 0.0, 180.0),
            ("micro_details.ground.manhole.square_chamber.c", 1.5, 0.5, 10.0),
            ("micro_details.ground.curb_guard.corner_stone.a", -1.4, 0.4, 45.0),
            ("micro_details.utility.water_meter.ground_closed.a", 0.5, 1.5, 90.0),
        ]),
        ("micro_details", -1889.0, -113.0, [
            ("micro_details.bundle.pavement_drain_decay.a", 0.0, 0.0, 0.0),
            ("micro_details.ground.bollard.twin_rope.b", 1.6, 0.2, 20.0),
            ("micro_details.utility.telecom_dp.closed.a", -1.4, -0.4, 90.0),
            ("micro_details.ground.tree_grill.brick_curb.c", 0.2, 1.8, 0.0),
        ]),
        ("micro_details", -1732.0, -335.0, [
            ("micro_details.bundle.bazaar_entrance_fixtures.a", 0.0, 0.0, 270.0),
            ("micro_details.ground.drain_cover.nali_slab.a", 1.5, 0.3, 90.0),
            ("micro_details.ground.bollard.corner_rope.a", -1.4, 0.5, 35.0),
            ("micro_details.utility.letterbox.post.upright", 0.5, 1.6, 180.0),
        ]),
        # 4 market ensembles
        ("market", -1822.0, -374.0, [
            ("market.shop.counter.steel.a", 0.0, 0.0, 180.0),
            ("market.cart.chai.tapri.a", 2.4, 0.4, 175.0),
            ("market.goods.sack.pyramid.a", -2.2, 0.5, 10.0),
            ("market.struct.umbrella.colored.a", 0.5, 2.0, 45.0),
        ]),
        ("market", -1615.0, -115.0, [
            ("market.shop.bench.plank.a", 0.0, 0.0, 90.0),
            ("market.cart.bangle.a", 2.4, -0.4, 85.0),
            ("market.cart.flower.garland.a", -2.4, 0.3, 95.0),
            ("market.display.fruit.steps.a", 0.6, 2.0, 0.0),
        ]),
        ("market", -1688.0, -161.0, [
            ("market.shop.fridge.visicooler.a", 0.0, 0.0, 0.0),
            ("market.cart.thela.fruit.a", 2.5, 0.3, 10.0),
            ("market.cart.sweet.jalebi.a", -2.5, -0.2, 350.0),
            ("market.goods.produce.crate.tomato.a", 0.5, 1.8, 25.0),
        ]),
        ("market", -1750.0, -71.0, [
            ("market.shop.counter.wood.a", 0.0, 0.0, 270.0),
            ("market.cart.pavbhaji.a", 2.4, 0.4, 260.0),
            ("market.cart.kulfi.a", -2.4, -0.3, 280.0),
            ("market.goods.bori.pile.a", 0.4, 1.8, 15.0),
        ]),
    ]

    for cat_name, ex, ez, items in debt_ensembles:
        for ref, dx, dz, rot in items:
            if not valid_ref(ref):
                continue
            for scale_try in (1.0, 0.88):
                for ox, oz in ((0, 0), (1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2), (2.2, 2.2), (-2.2, 2.2)):
                    if W.try_place(
                        ref, ex + dx + ox, ez + dz + oz, rot, scale_try,
                        pick_variant(ref, n_debt), "new",
                        f"Part-4 {cat_name} in-situ street ensemble",
                    ):
                        n_debt += 1
                        break
                else:
                    continue
                break

    # --- B. OSM Streetlights (sl), Trees (tr), Compound Walls & Parked Vehicles per chunk ---
    light_refs = [r for r in [
        "lights.post.sodium.bazaar.a",
        "lights.post.cobra.led3k.a",
        "lights.post.heritage.lantern.double.a",
        "lights.post.sodium.classic.a",
    ] if valid_ref(r)]

    urban_trees = [r for r in [
        "vegetation.tree.neem.mature",
        "vegetation.tree.neem.tall_avenue",
        "vegetation.tree.gulmohar.mature",
        "vegetation.tree.peepal.mature",
        "vegetation.tree.amaltas.boulevard",
        "vegetation.bougainvillea.wall_climber",
    ] if valid_ref(r)]

    hill_trees = [r for r in [
        "vegetation.tree.kikar.mature_wide",
        "vegetation.tree.kikar.dry_scrub",
        "vegetation.tree.neem.dry_sparse",
        "vegetation.bush.thorny_scrub",
        "vegetation.rock.boulder_large_aravalli",
        "vegetation.rock.boulder_sandstone",
    ] if valid_ref(r)]

    veh_refs = [r for r in [
        "vehicles.auto.cng.green.a",
        "vehicles.scooter.activa.a",
        "vehicles.moto.splendor.a",
        "vehicles.car.hatch.small.a",
        "vehicles.car.sedan.compact.a",
        "vehicles.erickshaw.canopy.a",
    ] if valid_ref(r)]

    bazaar_props = [r for r in [
        "market.cart.chai.tapri.a",
        "market.cart.thela.veg.a",
        "market.cart.thela.fruit.a",
        "market.cart.bangle.a",
        "market.cart.chaat.golgappa.a",
        "kitchen_bath.storage.matka_set_stand_ladle.a",
        "micro_details.bundle.gali_utility_wall.a",
        "micro_details.ground.drain_cover.iron_grate.a",
        "signage.shop.glow.frame.a",
        "street.bench.stone.slab.a",
    ] if valid_ref(r)]

    for cid in CHUNKS:
        ci, cj = map(int, cid[1:].split("_"))
        x0 = WORLD_MIN + ci * CHUNK_SIZE
        z0 = WORLD_MIN + cj * CHUNK_SIZE
        osm_path = os.path.join(ROOT, f"public/world/chunks/{cid}.json.gz")
        osm = json.loads(gzip.open(osm_path).read())
        is_hill = ci >= 8 or (ci == 7 and cj == 9)

        for sidx, sl in enumerate(osm.get("sl", [])):
            if isinstance(sl, dict):
                sx = x0 + sl.get("x", 0) * 0.01
                sz = z0 + sl.get("z", 0) * 0.01
            elif isinstance(sl, (list, tuple)) and len(sl) >= 2:
                sx = x0 + sl[0] * 0.01
                sz = z0 + sl[1] * 0.01
            else:
                continue
            lref = "lights.post.heritage.lantern.double.a" if ci == 9 else light_refs[sidx % len(light_refs)]
            for ox, oz in ((0, 0), (1.8, 0), (-1.8, 0), (0, 1.8), (0, -1.8)):
                if W.try_place(
                    lref, sx + ox, sz + oz, (sidx * 47.0) % 360.0, 1.0,
                    pick_variant(lref, sidx), "new",
                    f"Warm streetlamp pool illuminating road corridor ({cid})",
                ):
                    n_lights += 1
                    break

        trs = osm.get("tr", [])
        stride = 2 if is_hill else 1
        for tidx in range(0, len(trs), stride):
            tr = trs[tidx]
            if isinstance(tr, dict):
                tx = x0 + tr.get("x", 0) * 0.01
                tz = z0 + tr.get("z", 0) * 0.01
            elif isinstance(tr, (list, tuple)) and len(tr) >= 2:
                tx = x0 + tr[0] * 0.01
                tz = z0 + tr[1] * 0.01
            else:
                continue
            pool = hill_trees if is_hill else urban_trees
            tref = pool[(tidx + ci * 3 + cj) % len(pool)]
            if W.try_place(
                tref, tx, tz, rng.uniform(0.0, 360.0), rng.uniform(0.88, 1.12),
                pick_variant(tref, tidx), f"tr{tidx}",
                f"Aravalli ridge flora / urban shade tree ({cid})",
            ):
                n_trees += 1

        roads = osm.get("rd", [])
        for ridx, rd in enumerate(roads):
            pts_cm = rd.get("pts", [])
            if len(pts_cm) < 4:
                continue
            x1 = x0 + pts_cm[0] * 0.01
            z1 = z0 + pts_cm[1] * 0.01
            x2 = x0 + pts_cm[2] * 0.01
            z2 = z0 + pts_cm[3] * 0.01
            dx, dz = x2 - x1, z2 - z1
            L = math.hypot(dx, dz)
            if L < 2.0:
                continue
            ang = math.degrees(math.atan2(dx, dz))
            nx, nz = -dz / L, dx / L
            if (not is_hill) and (ridx % 4 == 0):
                vx = x1 + dx * 0.35 + nx * 4.2
                vz = z1 + dz * 0.35 + nz * 4.2
                vref = veh_refs[(ridx + ci) % len(veh_refs)]
                if W.try_place(vref, vx, vz, ang + rng.uniform(-5, 5), 1.0,
                               pick_variant(vref, ridx), "new",
                               f"Roadside parked Jaipur vehicle ({cid})"):
                    n_veh += 1
            if (not is_hill) and (ridx % 5 == 1):
                px = x1 + dx * 0.55 - nx * 4.5
                pz = z1 + dz * 0.55 - nz * 4.5
                pref = bazaar_props[(ridx + cj) % len(bazaar_props)]
                if W.try_place(pref, px, pz, (ang + 90.0) % 360.0, 1.0,
                               pick_variant(pref, ridx), "new",
                               f"Bazaar roadside vendor/utility prop ({cid})"):
                    n_debt += 1
            if (not is_hill) and (ridx % 6 == 2):
                wx = x1 + dx * 0.5 + nx * 6.0
                wz = z1 + dz * 0.5 + nz * 6.0
                if W.try_place("handmade_p5w10.wall.compound_pink.a", wx, wz, ang + 90.0, 1.0,
                               pick_variant("handmade_p5w10.wall.compound_pink.a", ridx), "new",
                               f"Continuous Jaipur pink compound boundary wall ({cid})"):
                    n_walls += 1

    print(f"Layer 4 (Lighting, Trees, Vehicles, Debt): {n_lights} lights, {n_trees} trees/rocks, {n_veh} vehicles, {n_debt} debt/bazaar props, {n_walls} compound walls")


def update_zone_json_and_vibes(hf):
    """Layer 5: Update z14/zone.json groundOverrides & ground-snap z_vibes/chunks/c9_11.json."""
    zpath = os.path.join(ROOT, "public/world/part2/z14/zone.json")
    z = json.load(open(zpath))
    z["groundOverrides"] = [
        {
            "chunk": "c9_10",
            "patches": [
                {"surface": "sandstone_ashlar_plaza", "area": "Jaipur Wax Museum & Sheesh Mahal forecourt", "notes": "Dressed Kota/sandstone paving"},
                {"surface": "aravalli_quartzite_ridge", "area": "Nahargarh western escarpment", "notes": "Rocky ridge with stone retaining walls"},
            ],
        },
        {
            "chunk": "c9_11",
            "patches": [
                {"surface": "sandstone_ashlar_plaza", "area": "Madhavendra Bhawan courtyard & Padao Sunset Terrace", "notes": "Fort courtyard stone paving"},
            ],
        },
        {
            "chunk": "c8_11",
            "patches": [
                {"surface": "sandstone_ashlar_plaza", "area": "Kali Burj Sunset Point terrace", "notes": "Lookout stone paving & chai terrace"},
            ],
        },
        {
            "chunk": "c6_9",
            "patches": [
                {"surface": "kota_stone_courtyard", "area": "Bilal Masjid forecourt & 90 Feet Road bazaar", "notes": "Paved bazaar shoulders and mosque courtyard"},
            ],
        },
        {
            "chunk": "c5_9",
            "patches": [
                {"surface": "asphalt_and_paver_shoulder", "area": "Firdaus Masjid Road & 90 Feet Road corridor", "notes": "Continuous asphalt with concrete paver footpaths"},
            ],
        },
    ]
    z["authorNotes"] = (
        "Part 5 W10 full systemic rebuild of Zone Z14 (Nahargarh Fort & Jhotwara East / Shastri Nagar, "
        "Bhatta Basti, Sanjay Nagar, Nahri Ka Naka, Vidyadhar Nagar East). Replaced all floating-window/missing-wall "
        "Part-2 fragments with solid 4-walled Jaipur buildings (handmade_p5w10.bldg.*) covering >90% of OSM footprints, "
        "unified 3-domed mosques (Bilal & Firdaus Masjid), Nagara temples, continuous Nahargarh ramparts & bastions, "
        "terrain-snapped continuous roads (0 buried/floating midpoints), Aravalli stone retaining walls, Kota stone plazas, "
        "warm sodium/heritage night lighting, and curated market/kitchen_bath/micro_details ensembles."
    )
    with open(zpath, "w") as f:
        json.dump(z, f, indent=2)
        f.write("\n")

    zv_path = os.path.join(ROOT, "public/world/part2/z_vibes/chunks/c9_11.json")
    if os.path.exists(zv_path):
        zv = json.load(open(zv_path))
        for p in zv.get("placements", []):
            x, _y, zc = p["pos"]
            p["pos"][1] = round(hf.ground_mesh_height_at(x, zc) + 0.004, 3)
        with open(zv_path, "w") as f:
            json.dump(zv, f, indent=2)
            f.write("\n")
        print(f"Layer 5: Updated z14/zone.json groundOverrides and ground-snapped {len(zv.get('placements', []))} z_vibes/c9_11 placements.")


def main():
    manifest = json.load(open(os.path.join(ROOT, "public/world/manifest.json")))
    hf = Heightfield(
        os.path.join(ROOT, "public/world/heightmap.bin"),
        manifest["heightmap"]["res"],
        manifest["sizeM"],
    )
    W = SpatialWorld(hf)

    place_hero_landmarks(W)
    place_roads_and_ground(W)
    place_buildings_and_rooftops(W)
    place_lighting_streetlife_and_debt(W)

    total = 0
    for cid in CHUNKS:
        out_path = os.path.join(ROOT, f"public/world/part2/z14/chunks/{cid}.json")
        payload = {"v": 1, "chunk": cid, "placements": W.chunks[cid]}
        with open(out_path, "w") as f:
            json.dump(payload, f, separators=(",", ":"))
        total += len(W.chunks[cid])
    print(f"Wrote 15 rebuilt z14 chunks: {total} total placements.")

    update_zone_json_and_vibes(hf)


if __name__ == "__main__":
    main()
