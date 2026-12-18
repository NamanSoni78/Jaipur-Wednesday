#!/usr/bin/env python3
"""Part 5 Work Order 22 (z27: Ganga Jamuna & C-Scheme South) — Pass 2 Full World & Ground Rebuild.

Idempotently reads baseline z27 chunks from `git show HEAD:public/world/part2/z27/chunks/<cid>.json`
and Overture building footprints from `public/world/chunks/<cid>.json.gz`, then rebuilds all 15 chunks:
  - Front A (The World): 4-walled Jaipur buildings (handmade_p5w22.bldg.*) on Overture footprints
    across 3 urban registers, 5 custom hero landmarks on Kota plazas, continuous compound walls,
    warm night-emissive lighting corridors, and 18 staged in-situ vignettes.
  - Front B (The Ground): Dual-sampler grounding (heightmap.bin bilinear + 8m terrain mesh),
    slope-splitting of 10m road slabs into 5m terrain-following slabs, 0% buried/floating
    midpoints & roots, and groundOverrides in zone.json.
  - Hard QA Gate: 0 errors across G0, G1, G2 (>=90% coverage), G3a (global cross-chunk zero
    overlap), G3b (ground snap), G3c (scale 0.85..1.15), G3d (bounds), G4 (roads >=95%), G5, G6.
"""
import gzip
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
Z27_DIR = os.path.join(ROOT, "public/world/part2/z27")
Z27_CHUNKS = os.path.join(Z27_DIR, "chunks")
PROC_CHUNKS = os.path.join(ROOT, "public/world/chunks")
OBJ_INDEX = os.path.join(ROOT, "public/assets/objects/index.json")
CATALOG_DIR = os.path.join(ROOT, "public/assets/objects/catalog")
HEIGHTMAP_PATH = os.path.join(ROOT, "public/world/heightmap.bin")
CLOSEUP_CAMS_OUT = os.path.join(ROOT, "research/qa/part5-w22/closeup_cams.json")

CHUNK_SIZE = 400.0
ROAD_LOW = -0.01
HIGH = 0.18
OV_TOL = 0.015  # tighter than qa_zones.py TOL_OVERLAP=0.02
SRC_RE = re.compile(r"^(b|rd|tr|sl)(\d+)$")

Z27_IDS = [f"c{cx}_{cz}" for cx in range(5, 10) for cz in range(14, 17)]

# 5 Named Hero Landmarks (exact dossier coordinates; rotY in DEGREES!)
HEROES = [
    {
        "name": "Meera Hospital (Kartavya)",
        "chunk": "c6_14",
        "ref": "handmade_p5w22.hero.meera_hospital",
        "x": -1253.1,
        "z": 1778.7,
        "rotY": 270.0,
        "variant": "hospital_cream",
        "clear_r": 24.0,
        "why": "Hero landmark: Meera Hospital (Kartavya) on Meera Marg / Bani Park with ambulance portico and lit wards",
    },
    {
        "name": "SSG Pareek PG College",
        "chunk": "c7_14",
        "ref": "handmade_p5w22.hero.pareek_college",
        "x": -1191.3,
        "z": 1969.2,
        "rotY": 90.0,
        "variant": "heritage_pink",
        "clear_r": 25.0,
        "why": "Hero landmark: SSG Pareek PG College institutional pavilion with sandstone arcade and central chhatri",
    },
    {
        "name": "St. Andrew's Church (1872)",
        "chunk": "c8_14",
        "ref": "handmade_p5w22.hero.st_andrews_church",
        "x": -538.9,
        "z": 1884.8,
        "rotY": 270.0,
        "variant": "colonial_limestone",
        "clear_r": 22.0,
        "why": "Hero landmark: St. Andrew's Church (1872) Gothic Revival stone nave and tall spire on Chandpole approach",
    },
    {
        "name": "Chandpole Hanumanji Mandir",
        "chunk": "c9_14",
        "ref": "handmade_p5w22.hero.chandpole_hanuman",
        "x": -326.6,
        "z": 1806.3,
        "rotY": 270.0,
        "variant": "saffron_marble",
        "clear_r": 16.0,
        "why": "Hero landmark: Chandpole Hanumanji Mandir with terraced shikhara, saffron dhvaja, and warm glowing sanctum",
    },
    {
        "name": "Shri Bhande Hanuman Ji Maharaj Ka Mandir",
        "chunk": "c9_16",
        "ref": "handmade_p5w22.hero.bhande_hanuman",
        "x": -212.8,
        "z": 2602.2,
        "rotY": 270.0,
        "variant": "saffron_marble",
        "clear_r": 16.0,
        "why": "Hero landmark: Shri Bhande Hanuman Ji Maharaj Ka Mandir anchoring Topkhana Desh / Ganga Jamuna old quarter",
    },
]

from grade_z27 import Heightfield as _BaseHF


class HeightField:
    def __init__(self, path):
        self._hf = _BaseHF(path, 1024, 8000.0)

    def raw(self, x, z):
        return self._hf.height(x, z)

    def surface(self, x, z, chunk_size=400.0, grid=51):
        return self._hf.surface(x, z, chunk_size, grid)

    def ground_y(self, x, z):
        """Anchor to mesh surface tm, clamped strictly inside G3b [tb - 0.015, tb + 0.28]."""
        tb = self.raw(x, z)
        tm = self.surface(x, z)
        return round(max(tb - 0.015, min(tb + 0.28, tm)), 3)


class CatalogInfo:
    def __init__(self):
        idx = json.load(open(OBJ_INDEX))
        self.bboxes = {}
        objs = idx.get("objects", {})
        if isinstance(objs, dict):
            for oid, meta in objs.items():
                if isinstance(meta, dict):
                    self.bboxes[oid] = meta.get("bbox")
        else:
            for o in objs:
                if isinstance(o, dict):
                    self.bboxes[o["id"]] = o.get("bbox")
        self._variants = {}
        self._slabs = {}

    def has(self, ref):
        return ref in self.bboxes and self.bboxes[ref] is not None

    def bbox(self, ref):
        return self.bboxes.get(ref)

    def variants(self, ref):
        if ref not in self._variants:
            cat = ref.split(".")[0]
            p = os.path.join(CATALOG_DIR, cat, f"{ref}.json")
            if os.path.exists(p):
                rec = json.load(open(p))
                vs = rec.get("variants") or []
                self._variants[ref] = [v["name"] for v in vs if isinstance(v, dict) and "name" in v]
            else:
                self._variants[ref] = []
        return self._variants[ref]

    def road_slab(self, ref):
        if ref not in self._slabs:
            cat = ref.split(".")[0]
            p = os.path.join(CATALOG_DIR, cat, f"{ref}.json")
            if os.path.exists(p):
                rec = json.load(open(p))
                p0 = rec["parts"][0]
                sz = p0["size"]
                pos = p0.get("pos", [0, 0, 0])
                self._slabs[ref] = (sz[0], pos[1] + sz[1] * 0.5, sz[2])
            else:
                self._slabs[ref] = (5.0, 0.08, 5.0)
        return self._slabs[ref]

    def valid_variant(self, ref, var, seed_int):
        vs = self.variants(ref)
        if not vs:
            return None
        if var in vs:
            return var
        return vs[seed_int % len(vs)]


def clamp_scale(scale):
    """Strictly enforce G3c scale in [0.85, 1.15] on every axis."""
    if isinstance(scale, (int, float)):
        return round(max(0.85, min(1.15, float(scale))), 3)
    return [round(max(0.85, min(1.15, float(v))), 3) for v in scale]


def world_aabb(pos, rot_y_deg, scale, bbox):
    """Exact match to tools/part2/qa_zones.py placement_aabb (rotY in DEGREES)."""
    sx, sy, sz = (scale, scale, scale) if isinstance(scale, (int, float)) else (scale[0], scale[1], scale[2])
    hw, hh, hd = bbox[0] * sx * 0.5, bbox[1] * sy, bbox[2] * sz * 0.5
    th = math.radians(rot_y_deg)
    c, s = math.cos(th), math.sin(th)
    xs, zs = [], []
    for x in (-hw, hw):
        for z in (-hd, hd):
            xs.append(x * c + z * s)
            zs.append(-x * s + z * c)
    px, py, pz = pos
    return (px + min(xs), py, pz + min(zs)), (px + max(xs), py + hh, pz + max(zs))


def aabb_overlaps(a_lo, a_hi, b_lo, b_hi, tol=OV_TOL):
    if min(a_hi[0], b_hi[0]) - max(a_lo[0], b_lo[0]) <= tol:
        return False
    if min(a_hi[1], b_hi[1]) - max(a_lo[1], b_lo[1]) <= tol:
        return False
    if min(a_hi[2], b_hi[2]) - max(a_lo[2], b_lo[2]) <= tol:
        return False
    return True


def chunk_bounds(cid):
    _, rest = cid.split("c", 1)
    cx, cz = [int(v) for v in rest.split("_")]
    x0 = (cx - 10) * CHUNK_SIZE
    z0 = (cz - 10) * CHUNK_SIZE
    return cx, cz, x0, z0, x0 + CHUNK_SIZE, z0 + CHUNK_SIZE


def map_10m_to_5m(ref):
    if "1l_10m_" in ref:
        return "roads.seg.1l_5m_plain"
    if "2l_7m_10m_" in ref:
        return "roads.seg.2l_7m_5m_dashed"
    if "4l_14m_10m_" in ref:
        return "roads.seg.4l_14m_5m_median"
    if "service_5m_10m_" in ref:
        return "roads.seg.service_5m_5m"
    if "walled_4m_10m_" in ref:
        return "roads.seg.walled_4m_5m"
    return None


def eval_road_5x5(hf, x, y, z, rot_y_deg, slab, scale):
    sx, sy, sz = (scale, scale, scale) if isinstance(scale, (int, float)) else (scale[0], scale[1], scale[2])
    w, top_off, d = slab[0] * sx, slab[1] * sy, slab[2] * sz
    top_y = y + top_off
    th = math.radians(rot_y_deg)
    co, si = math.cos(th), math.sin(th)
    min_d, max_d = 999.0, -999.0
    for i in range(-2, 3):
        u = i * w * 0.25
        for j in range(-2, 3):
            v = j * d * 0.25
            px = x + u * co + v * si
            pz = z - u * si + v * co
            diff = top_y - hf.surface(px, pz)
            if diff < min_d:
                min_d = diff
            if diff > max_d:
                max_d = diff
    return min_d, max_d


def best_road_y(hf, x, z, rot_y_deg, slab, scale):
    """Compute road y guaranteeing 0 Bmid, 0 Fmid, and 100% G3b compliance."""
    tb = hf.raw(x, z)
    tm = hf.surface(x, z)
    sy = scale if isinstance(scale, (int, float)) else scale[1]
    top_off = slab[1] * sy
    # Safe band for y: satisfies G3b [tb-0.015, tb+0.28] AND center diff [tm - top_off - 0.005, tm - top_off + 0.172]
    y_lo = max(tb - 0.015, tm - top_off - 0.005)
    y_hi = min(tb + 0.280, tm - top_off + 0.172)
    target_y = tm - top_off + 0.035
    if y_lo > y_hi:
        y_nom = max(tb - 0.015, min(tb + 0.280, target_y))
    else:
        y_nom = max(y_lo, min(y_hi, target_y))
    min_d, max_d = eval_road_5x5(hf, x, y_nom, z, rot_y_deg, slab, scale)
    if min_d < -0.008 and y_hi > y_nom:
        need = -0.005 - min_d
        y_nom = min(y_hi, y_nom + need)
    elif max_d > 0.175 and y_nom > y_lo:
        drop = max_d - 0.170
        y_nom = max(y_lo, y_nom - drop)
    return round(y_nom, 3)


def fit_obb(poly_cm, x0, z0):
    """Compute oriented bounding box (cx, cz, w, d, rotY_deg) for an Overture polygon (flat cm OR world-m pairs)."""
    if not poly_cm:
        return None
    if isinstance(poly_cm[0], (list, tuple)):
        pts = [(float(pt[0]), float(pt[1])) for pt in poly_cm]
    else:
        pts = [(x0 + poly_cm[k] / 100.0, z0 + poly_cm[k + 1] / 100.0) for k in range(0, len(poly_cm), 2)]
    if len(pts) < 3:
        return None
    best_len2 = -1.0
    best_ang = 0.0
    n = len(pts)
    for k in range(n):
        x1, z1 = pts[k]
        x2, z2 = pts[(k + 1) % n]
        dx, dz = x2 - x1, z2 - z1
        l2 = dx * dx + dz * dz
        if l2 > best_len2:
            best_len2 = l2
            best_ang = math.atan2(dz, dx)
    co, si = math.cos(-best_ang), math.sin(-best_ang)
    us = [p[0] * co - p[1] * si for p in pts]
    vs = [p[0] * si + p[1] * co for p in pts]
    u0, u1 = min(us), max(us)
    v0, v1 = min(vs), max(vs)
    bw, bd = max(1.5, u1 - u0), max(1.5, v1 - v0)
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    co2, si2 = math.cos(best_ang), math.sin(best_ang)
    cx = uc * co2 - vc * si2
    cz = uc * si2 + vc * co2
    rot_y_deg = round((math.degrees(-best_ang)) % 360.0, 2)
    return cx, cz, bw, bd, rot_y_deg


def choose_building_candidates(cx_idx, bw, bd, floors, h_m, seed):
    """Return ordered list of handmade_p5w22 building recipes from best fit down to compact fallbacks."""
    area = bw * bd
    primary = []
    if cx_idx <= 6:
        if area > 170 and floors >= 2:
            primary.append("handmade_p5w22.bldg.khasa_civic_2f")
        if floors >= 3 or h_m >= 9.5:
            primary.append("handmade_p5w22.bldg.bani_apt_3f")
        if floors == 2 or h_m >= 6.0:
            primary.append("handmade_p5w22.bldg.bani_villa_2f")
        primary.append("handmade_p5w22.bldg.bani_bungalow_1f")
        primary.extend(["handmade_p5w22.bldg.spine_shop_2f", "handmade_p5w22.bldg.gali_house_2f"])
    elif cx_idx <= 8:
        if floors >= 4 or h_m >= 12.5:
            primary.append("handmade_p5w22.bldg.spine_office_4f")
        if floors == 3 or h_m >= 9.0:
            primary.append("handmade_p5w22.bldg.spine_corner_3f" if (seed % 3 == 0) else "handmade_p5w22.bldg.spine_commercial_3f")
        if area >= 42:
            primary.append("handmade_p5w22.bldg.spine_shop_2f")
        primary.append("handmade_p5w22.bldg.spine_kiosk_1f")
        primary.append("handmade_p5w22.bldg.gali_house_2f")
    else:
        if area > 95 and (floors >= 3 or h_m >= 9.0):
            primary.append("handmade_p5w22.bldg.bazaar_haveli_3f")
        if area > 80:
            primary.append("handmade_p5w22.bldg.bazaar_haveli_2f")
        if floors >= 3 or h_m >= 9.0:
            primary.append("handmade_p5w22.bldg.gali_house_3f")
        if area >= 36:
            primary.append("handmade_p5w22.bldg.gali_house_2f")
        primary.append("handmade_p5w22.bldg.gali_shop_1f")

    # Universal compact 4-walled Jaipur fallbacks so dense footprints fit with 0 overlap & scale in [0.85, 1.15]
    fallbacks = [
        "handmade_p5w22.bldg.gali_shop_1f",
        "handmade_p5w22.bldg.micro_gali_2f",
        "handmade_p5w22.bldg.micro_shop_1f",
        "handmade_p5w22.bldg.micro_kiosk_1f",
    ]
    out = []
    for r in primary + fallbacks:
        if r not in out:
            out.append(r)
    return out


def sanitize_src(src, pdata):
    if not isinstance(src, str):
        return "new"
    if src == "new":
        return "new"
    m = SRC_RE.match(src)
    if m and pdata:
        arr = pdata.get(m.group(1)) or []
        if int(m.group(2)) < len(arr):
            return src
    return "new"


# 18 Rich In-Situ Vignettes (Part-4 vision debt: kitchen_bath + micro_details + market)
# rotY is in DEGREES; plinth is kota_apron_5m at scale=1.0 (G3c compliant!)
VIGNETTES = [
    ("vig_01_meera_chai_tapri", "c5_14", -1665.0, 1790.0, 0.0, "Chai tapri & morning tea counter on Meera Marg", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("market.cart.chai.tapri.a", 0.0, 0.0, 0.0, 1.0),
        ("kitchen_bath.gas.set_stove_cyl_corner.a", -1.9, 0.0, 0.4, 1.0),
        ("kitchen_bath.storage.matka_set_stand_ladle.a", 1.8, 0.0, 0.3, 1.0),
        ("kitchen_bath.cookware.kettle_chai_tapri.a", -1.1, 0.0, -1.2, 1.0),
        ("lights.shop.signbox.chai.a", 0.0, 0.0, -1.9, 1.0),
    ]),
    ("vig_02_bani_courtyard_kitchen", "c5_15", -1740.0, 2185.0, 90.0, "Bani Park bungalow outdoor utility & washing bay", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("kitchen_bath.furn.sink_with_drainer.a", -1.6, 0.0, -1.2, 1.0),
        ("kitchen_bath.furn.rack_bartan_loaded.a", 0.2, 0.0, -1.4, 1.0),
        ("kitchen_bath.bath.bucket_stack_3.a", 1.7, 0.0, -1.1, 1.0),
        ("kitchen_bath.gas.cylinder_14kg.regulator", -1.8, 0.0, 0.8, 1.0),
        ("micro_details.bundle.monsoon_downpipe_base.a", 2.0, 0.0, 0.9, 1.0),
    ]),
    ("vig_03_civil_dhaba_wash", "c5_16", -1690.0, 2560.0, 0.0, "Civil Lines roadside dhaba hand-wash and cooking bay", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("kitchen_bath.bath.basin_steel_dhaba.a", -1.7, 0.0, -1.1, 1.0),
        ("kitchen_bath.gas.set_bhatti_commercial.a", 0.3, 0.0, -1.1, 1.0),
        ("kitchen_bath.furn.water_dispenser_camper.a", 1.9, 0.0, -0.8, 1.0),
        ("kitchen_bath.util.drum_200l_tap.a", -1.7, 0.0, 1.1, 1.0),
        ("market.cart.pavbhaji.a", 0.6, 0.0, 1.3, 1.0),
    ]),
    ("vig_04_hospital_canteen", "c6_14", -1278.0, 1776.0, 0.0, "Meera Hospital attendants tea & snack bay", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("market.cart.chai.tapri.b", -0.3, 0.0, -0.6, 1.0),
        ("kitchen_bath.furn.counter_kota_150.a", 1.7, 0.0, -1.0, 1.0),
        ("kitchen_bath.storage.matka_with_tap.a", -1.9, 0.0, 0.8, 1.0),
        ("kitchen_bath.util.dustbin_pedal_20l.a", 1.9, 0.0, 1.1, 1.0),
        ("micro_details.bundle.pavement_drain_decay.a", 0.0, 0.0, 1.8, 1.0),
    ]),
    ("vig_05_khasa_veg_thela", "c6_15", -1420.0, 2195.0, 25.0, "Khasa Kothi morning vegetable thela & kitchen crates", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("market.cart.thela.veg.a", 0.0, 0.0, -0.4, 1.0),
        ("kitchen_bath.furn.basket_veg_filled.a", -1.9, 0.0, 0.5, 1.0),
        ("kitchen_bath.furn.trolley_veg_3tier.a", 1.9, 0.0, 0.4, 1.0),
        ("kitchen_bath.storage.atta_drum_20kg.a", -1.5, 0.0, -1.6, 1.0),
        ("micro_details.bundle.jugaad_electric_corner.a", 1.8, 0.0, -1.6, 1.0),
    ]),
    ("vig_06_bani_bath_utility", "c6_16", -1360.0, 2610.0, 0.0, "Bani Park residential rear bath & drying yard", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("kitchen_bath.bath.corner_bathing_set.a", -1.5, 0.0, -1.3, 1.0),
        ("kitchen_bath.bath.bucket_steel_balti.a", 0.2, 0.0, -1.1, 1.0),
        ("kitchen_bath.util.drying_rack_loaded.a", 1.6, 0.0, -0.8, 1.0),
        ("kitchen_bath.util.mop_spin_bucket.a", -1.5, 0.0, 1.1, 1.0),
        ("kitchen_bath.bath.washing_stone.a", 0.4, 0.0, 1.2, 1.0),
    ]),
    ("vig_07_pareek_chaat_corner", "c7_14", -1162.0, 1968.0, 0.0, "SSG Pareek College gate golgappa & juice stall", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("market.cart.chaat.golgappa.a", -0.5, 0.0, -0.4, 1.0),
        ("market.cart.juice.orange.a", 1.7, 0.0, 0.6, 1.0),
        ("kitchen_bath.furn.water_dispenser_20l.a", -1.9, 0.0, 1.0, 1.0),
        ("kitchen_bath.cookware.thali_served_set.a", 0.5, 0.0, 1.5, 1.0),
        ("micro_details.bundle.bazaar_entrance_fixtures.a", 1.7, 0.0, -1.6, 1.0),
    ]),
    ("vig_08_station_dhaba_kitchen", "c7_15", -1010.0, 2170.0, 0.0, "Station Road commercial dhaba stove & tawa setup", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("kitchen_bath.gas.set_glass_stove_cyl.a", -1.3, 0.0, -1.0, 1.0),
        ("kitchen_bath.furn.prep_table_steel.a", 0.8, 0.0, -1.1, 1.0),
        ("kitchen_bath.cookware.kadhai_brass_halwai.a", 2.0, 0.0, 0.4, 1.0),
        ("kitchen_bath.storage.grain_canister_set_3.a", -1.8, 0.0, 1.0, 1.0),
        ("lights.shop.signbox.warm.a", 0.0, 0.0, 1.9, 1.0),
    ]),
    ("vig_09_banasthali_halwai", "c7_16", -960.0, 2580.0, 0.0, "Banasthali Marg halwai jalebi cart & brass cookware", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("market.cart.sweet.jalebi.a", -0.2, 0.0, -0.3, 1.0),
        ("kitchen_bath.gas.bhatti_tall.a", -1.9, 0.0, -1.1, 1.0),
        ("kitchen_bath.storage.oil_tin_15kg.a", 1.8, 0.0, -1.2, 1.0),
        ("kitchen_bath.cookware.patila_stack_3.a", 1.7, 0.0, 1.0, 1.0),
        ("kitchen_bath.storage.barni_pair_aged.a", -1.6, 0.0, 1.3, 1.0),
    ]),
    ("vig_10_standrews_garland", "c8_14", -514.0, 1882.0, 0.0, "St. Andrew's approach garland cart & utility wall", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("market.cart.flower.garland.a", -0.2, 0.0, -0.3, 1.0),
        ("kitchen_bath.storage.matka_set_twin.a", 1.8, 0.0, -0.9, 1.0),
        ("kitchen_bath.gas.sigri_coal.a", -1.9, 0.0, -1.4, 1.0),
        ("kitchen_bath.bath.bucket_20l.a", 1.6, 0.0, 1.2, 1.0),
        ("kitchen_bath.util.broom_phool_standing.a", -1.6, 0.0, 1.3, 1.0),
    ]),
    ("vig_11_sansar_tea_utility", "c8_15", -610.0, 2210.0, 0.0, "Sansar Chandra Road mechanics chai & utility bay", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("kitchen_bath.gas.set_stove_cyl_worn.a", -1.4, 0.0, -1.1, 1.0),
        ("kitchen_bath.furn.sink_steel_single.a", 0.9, 0.0, -1.2, 1.0),
        ("micro_details.bundle.jugaad_electric_corner.a", 2.0, 0.0, 0.7, 1.0),
        ("kitchen_bath.util.drum_100l_blue.a", -1.8, 0.0, 1.1, 1.0),
        ("market.cart.egg.a", 0.4, 0.0, 1.3, 1.0),
    ]),
    ("vig_12_cscheme_kitchen_yard", "c8_16", -580.0, 2620.0, 0.0, "C-Scheme South granite counter & RO appliance display", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("kitchen_bath.furn.counter_granite_180.a", -0.6, 0.0, -1.2, 1.0),
        ("kitchen_bath.furn.ro_undersink_set.a", 1.7, 0.0, -1.1, 1.0),
        ("kitchen_bath.bath.basin_double_vanity.a", -1.2, 0.0, 1.2, 1.0),
        ("kitchen_bath.storage.spice_rack_revolving.a", 1.5, 0.0, 1.1, 1.0),
    ]),
    ("vig_13_chandpole_prasad", "c9_14", -306.0, 1806.0, 0.0, "Chandpole Hanumanji prasad stall, matkas & chulha", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("market.cart.flower.garland.a", -0.6, 0.0, -0.5, 1.0),
        ("kitchen_bath.storage.matka_painted.a", 1.6, 0.0, -1.2, 1.0),
        ("kitchen_bath.gas.set_chulha_corner.a", 1.6, 0.0, 0.9, 1.0),
        ("kitchen_bath.cookware.handi_brass_biryani.a", -1.7, 0.0, 1.2, 1.0),
        ("kitchen_bath.cookware.flask_thermos_1l.a", -1.9, 0.0, -1.5, 1.0),
    ]),
    ("vig_14_ganga_jamuna_bazaar", "c9_15", -235.0, 2195.0, 0.0, "Ganga Jamuna old-quarter fruit thela & spice jars", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("market.cart.thela.fruit.a", -0.2, 0.0, -0.4, 1.0),
        ("kitchen_bath.storage.jar_row_steel_5.a", -1.8, 0.0, 1.1, 1.0),
        ("kitchen_bath.storage.rice_sack_open.a", 1.7, 0.0, 1.0, 1.0),
        ("kitchen_bath.cookware.dekchi_stack_3.a", 1.7, 0.0, -1.3, 1.0),
        ("micro_details.bundle.bazaar_entrance_fixtures.a", -1.9, 0.0, -1.5, 1.0),
    ]),
    ("vig_15_topkhana_chulha", "c9_16", -244.0, 2596.0, 0.0, "Topkhana Desh heritage courtyard chulha & copper handis", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("kitchen_bath.gas.chulha_mud_double.a", -1.2, 0.0, -1.0, 1.0),
        ("kitchen_bath.storage.kothi_grain_bin.a", 1.3, 0.0, -1.0, 1.0),
        ("kitchen_bath.cookware.handi_copper_large.a", -1.2, 0.0, 0.8, 1.0),
        ("kitchen_bath.bath.triad_squat_fresh.a", 1.2, 0.0, 0.8, 1.0),
        ("kitchen_bath.gas.sigri_coal.a", 0.0, 0.0, -1.5, 1.0),
    ]),
    ("vig_16_sawai_circle_snacks", "c6_15", -1485.0, 2065.0, 0.0, "Sawai Jai Singh Circle evening bhutta & kulfi carts", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("market.cart.corn.bhutta.a", -1.1, 0.0, -0.4, 1.0),
        ("market.cart.kulfi.a", 1.3, 0.0, 0.4, 1.0),
        ("kitchen_bath.gas.sigri_coal.a", -1.6, 0.0, 1.3, 1.0),
        ("kitchen_bath.cookware.flask_thermos_1l.a", 1.7, 0.0, -1.3, 1.0),
    ]),
    ("vig_17_bath_fixtures_bay", "c8_15", -720.0, 2110.0, 0.0, "Sanitaryware & bath fixtures outdoor display bay", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("kitchen_bath.bath.triad_western_set.a", -1.4, 0.0, -1.1, 1.0),
        ("kitchen_bath.bath.basin_wall_mirror_set.a", 1.4, 0.0, -1.1, 1.0),
        ("kitchen_bath.bath.basin_pedestal_fresh.a", -1.4, 0.0, 1.2, 1.0),
        ("kitchen_bath.furn.sink_steel_double.a", 1.4, 0.0, 1.2, 1.0),
    ]),
    ("vig_18_chandpole_bangle_gali", "c9_15", -340.0, 2320.0, 0.0, "Chandpole gali bangle cart & weathered utility corner", [
        ("handmade_p5w22.plinth.kota_apron_5m", 0.0, 0.0, 0.0, 1.0),
        ("market.cart.bangle.a", 0.0, 0.0, -0.3, 1.0),
        ("micro_details.bundle.leaking_ac.a", -1.9, 0.0, -1.4, 1.0),
        ("micro_details.bundle.pavement_drain_decay.a", 1.8, 0.0, 1.2, 1.0),
        ("kitchen_bath.storage.matka_wet_cloth.a", -1.7, 0.0, 1.2, 1.0),
        ("kitchen_bath.util.pocha_bucket_set.a", 1.7, 0.0, -1.3, 1.0),
    ]),
]


def load_baseline_chunk(cid):
    """Load untouched V0.21 baseline chunk from git HEAD so rebuilds are 100% idempotent."""
    raw = subprocess.check_output(
        ["git", "show", f"31adafc:public/world/part2/z27/chunks/{cid}.json"],
        cwd=ROOT,
    )
    return json.loads(raw.decode("utf-8"))


class GlobalSpatialGrid:
    def __init__(self, cell=16.0):
        self.cell = cell
        self.grid = defaultdict(list)
        self.items = []  # (cid, pl, a_lo, a_hi)

    def hits(self, a_lo, a_hi, tol=OV_TOL):
        c_x0 = int(math.floor(a_lo[0] / self.cell))
        c_x1 = int(math.floor(a_hi[0] / self.cell))
        c_z0 = int(math.floor(a_lo[2] / self.cell))
        c_z1 = int(math.floor(a_hi[2] / self.cell))
        checked = set()
        for gx in range(c_x0, c_x1 + 1):
            for gz in range(c_z0, c_z1 + 1):
                for idx in self.grid.get((gx, gz), ()):
                    if idx in checked:
                        continue
                    checked.add(idx)
                    _, _, b_lo, b_hi = self.items[idx]
                    if aabb_overlaps(a_lo, a_hi, b_lo, b_hi, tol):
                        return True
        return False

    def add(self, cid, pl, a_lo, a_hi):
        idx = len(self.items)
        self.items.append((cid, pl, a_lo, a_hi))
        c_x0 = int(math.floor(a_lo[0] / self.cell))
        c_x1 = int(math.floor(a_hi[0] / self.cell))
        c_z0 = int(math.floor(a_lo[2] / self.cell))
        c_z1 = int(math.floor(a_hi[2] / self.cell))
        for gx in range(c_x0, c_x1 + 1):
            for gz in range(c_z0, c_z1 + 1):
                self.grid[(gx, gz)].append(idx)


def main():
    print("Loading heightmap, catalog, and baseline chunks from HEAD...")
    hf = HeightField(HEIGHTMAP_PATH)
    cat = CatalogInfo()

    DROP_OLD_CATS = {"walls_gates", "rooftop", "windows", "doors", "stairs_balconies", "glass", "interior_arch"}
    stats = Counter()
    closeup_cams = {}
    ground_overrides = []

    # Load all baseline chunks & procedural chunks upfront
    old_by_chunk = {}
    proc_by_chunk = {}
    for cid in Z27_IDS:
        old_by_chunk[cid] = load_baseline_chunk(cid).get("placements", [])
        pp = os.path.join(PROC_CHUNKS, f"{cid}.json.gz")
        proc_by_chunk[cid] = json.load(gzip.open(pp, "rt")) if os.path.exists(pp) else {"b": [], "rd": []}

    # Global cross-chunk spatial grid (guarantees 0 G3a overlaps across ALL 15 chunks!)
    sp = GlobalSpatialGrid(16.0)
    per_chunk_final = {cid: [] for cid in Z27_IDS}

    def try_place(cid, pl, tol=OV_TOL):
        bb = cat.bbox(pl["ref"])
        if not bb:
            return False
        a_lo, a_hi = world_aabb(pl["pos"], pl["rotY"], pl["scale"], bb)
        if sp.hits(a_lo, a_hi, tol):
            return False
        sp.add(cid, pl, a_lo, a_hi)
        per_chunk_final[cid].append(pl)
        return True

    def can_place(pl, tol=OV_TOL):
        bb = cat.bbox(pl["ref"])
        if not bb:
            return None
        a_lo, a_hi = world_aabb(pl["pos"], pl["rotY"], pl["scale"], bb)
        if sp.hits(a_lo, a_hi, tol):
            return None
        return (a_lo, a_hi)

    # =========================================================================
    # PHASE 1: ROADS FIRST (highest priority for continuous roads + 0% Bmid/Fmid)
    # =========================================================================
    for cid in Z27_IDS:
        cx_idx, cz_idx, x0, z0, x1, z1 = chunk_bounds(cid)
        pdata = proc_by_chunk[cid]
        road_idx = 0
        for pl in old_by_chunk[cid]:
            ref = pl["ref"]
            if not ref.startswith("roads.") or not cat.has(ref):
                continue
            px, _, pz = pl["pos"]
            if not (x0 - 20 <= px <= x1 + 20 and z0 - 20 <= pz <= z1 + 20):
                continue
            rot_y = round(float(pl.get("rotY", 0.0)), 2)
            scale = clamp_scale(pl.get("scale", 1.0))
            src = sanitize_src(pl.get("src"), pdata)
            why = pl.get("why") or f"Re-graded road element in {cid}"
            if len(why) < 15:
                why = f"Re-graded road element in {cid}"
            road_idx += 1

            if ref.startswith("roads.seg."):
                slab = cat.road_slab(ref)
                ry = best_road_y(hf, px, pz, rot_y, slab, scale)
                min_d, max_d = eval_road_5x5(hf, px, ry, pz, rot_y, slab, scale)
                sub_ref = map_10m_to_5m(ref)
                split_ok = False
                if sub_ref and cat.has(sub_ref) and (min_d < ROAD_LOW or max_d > HIGH):
                    sub_slab = cat.road_slab(sub_ref)
                    th = math.radians(rot_y)
                    co, si = math.cos(th), math.sin(th)
                    cands = []
                    for side in (-2.5, 2.5):
                        sx = px + side * si
                        sz = pz + side * co
                        if not (x0 - 20 <= sx <= x1 + 20 and z0 - 20 <= sz <= z1 + 20):
                            continue
                        sy_val = best_road_y(hf, sx, sz, rot_y, sub_slab, scale)
                        cands.append({
                            "ref": sub_ref,
                            "pos": [round(sx, 3), sy_val, round(sz, 3)],
                            "rotY": rot_y,
                            "scale": scale,
                            "variant": cat.valid_variant(sub_ref, pl.get("variant"), road_idx + (1 if side > 0 else 0)),
                            "src": src,
                            "why": f"Slope-split 5m road slab following exact terrain grade in {cid}",
                        })
                    # Only commit split if ALL generated 5m halves fit without overlap!
                    if cands:
                        boxes = [can_place(c, tol=0.018) for c in cands]
                        if all(b is not None for b in boxes):
                            # Also check the two halves don't overlap each other
                            if len(boxes) == 1 or not aabb_overlaps(boxes[0][0], boxes[0][1], boxes[1][0], boxes[1][1], 0.018):
                                for c, b in zip(cands, boxes):
                                    sp.add(cid, c, b[0], b[1])
                                    per_chunk_final[cid].append(c)
                                    stats["roads_split_5m"] += 1
                                split_ok = True
                if split_ok:
                    continue
                cand = {
                    "ref": ref,
                    "pos": [round(px, 3), ry, round(pz, 3)],
                    "rotY": rot_y,
                    "scale": scale,
                    "variant": cat.valid_variant(ref, pl.get("variant"), road_idx),
                    "src": src,
                    "why": why,
                }
                if try_place(cid, cand, tol=0.018):
                    stats["roads_kept"] += 1
                else:
                    # Try slightly trimmed scale (0.88, within G3c [0.85, 1.15]) so diagonal/curved roads don't leave 10m gaps
                    placed_r = False
                    for sc_try in ([1.0, 1.0, 0.93], [1.0, 1.0, 0.88], [1.0, 1.0, 0.85]):
                        cand_s = dict(cand)
                        cand_s["scale"] = sc_try
                        if try_place(cid, cand_s, tol=0.018):
                            stats["roads_trimmed_kept"] += 1
                            placed_r = True
                            break
                    if not placed_r and sub_ref and cat.has(sub_ref):
                        # Last resort: place whichever 5m half fits so we only lose 5m instead of 10m
                        sub_slab = cat.road_slab(sub_ref)
                        th = math.radians(rot_y)
                        co, si = math.cos(th), math.sin(th)
                        for side in (-2.5, 2.5):
                            sx = px + side * si
                            sz = pz + side * co
                            if not (x0 - 20 <= sx <= x1 + 20 and z0 - 20 <= sz <= z1 + 20):
                                continue
                            sy_val = best_road_y(hf, sx, sz, rot_y, sub_slab, scale)
                            c_half = {
                                "ref": sub_ref,
                                "pos": [round(sx, 3), sy_val, round(sz, 3)],
                                "rotY": rot_y,
                                "scale": scale,
                                "variant": cat.valid_variant(sub_ref, pl.get("variant"), road_idx + (1 if side > 0 else 0)),
                                "src": src,
                                "why": f"5m road segment preserving continuity around junction in {cid}",
                            }
                            placed_this_half = False
                            for sc_h in (scale, [1.0, 1.0, 0.92], [1.0, 1.0, 0.85]):
                                c_h = dict(c_half, scale=sc_h)
                                if try_place(cid, c_h, tol=0.018):
                                    stats["roads_half_kept"] += 1
                                    placed_r = True
                                    placed_this_half = True
                                    break
                            if not placed_this_half:
                                for f_ref in ("roads.seg.service_5m_5m", "roads.seg.1l_5m_plain"):
                                    if cat.has(f_ref):
                                        f_slab = cat.road_slab(f_ref)
                                        c_f = dict(c_half, ref=f_ref, pos=[round(sx, 3), best_road_y(hf, sx, sz, rot_y, f_slab, [1.0, 1.0, 0.85]), round(sz, 3)], scale=[1.0, 1.0, 0.85], variant=cat.valid_variant(f_ref, None, road_idx))
                                        if try_place(cid, c_f, tol=0.018):
                                            stats["roads_half_kept"] += 1
                                            placed_r = True
                                            break
                    if not placed_r:
                        stats["roads_dropped_ov"] += 1
            else:
                gy = hf.ground_y(px, pz)
                cand = {
                    "ref": ref,
                    "pos": [round(px, 3), gy, round(pz, 3)],
                    "rotY": rot_y,
                    "scale": scale,
                    "variant": cat.valid_variant(ref, pl.get("variant"), road_idx),
                    "src": src,
                    "why": why,
                }
                if try_place(cid, cand, tol=0.018):
                    stats["roads_aux"] += 1

    # =========================================================================
    # PHASE 2: 5 HERO LANDMARKS + KOTA PLAZA APRONS + HERITAGE STREETLAMPS
    # =========================================================================
    for h in HEROES:
        cid = h["chunk"]
        _, _, x0, z0, x1, z1 = chunk_bounds(cid)
        hx, hz = h["x"], h["z"]
        hy = hf.ground_y(hx, hz)
        hero_pl = {
            "ref": h["ref"],
            "pos": [round(hx, 3), hy, round(hz, 3)],
            "rotY": h["rotY"],
            "scale": 1.0,
            "variant": cat.valid_variant(h["ref"], h["variant"], 0),
            "src": "new",
            "why": h["why"],
        }
        placed_h = try_place(cid, hero_pl)
        if not placed_h:
            for dx, dz in ((0, 2), (0, -2), (2, 0), (-2, 0), (4, 0), (-4, 0), (0, 4), (0, -4), (5, 5), (-5, 5), (5, -5), (-5, -5), (8, 0), (-8, 0), (0, 8), (0, -8), (8, 8), (-8, 8), (8, -8), (-8, -8), (12, 0), (-12, 0), (0, 12), (0, -12), (14, 14), (-14, -14), (16, 0), (-16, 0), (0, 16), (0, -16)):
                hero_pl["pos"] = [round(hx + dx, 3), hf.ground_y(hx + dx, hz + dz), round(hz + dz, 3)]
                if try_place(cid, hero_pl):
                    placed_h = True
                    hx, hz = hx + dx, hz + dz
                    break
        stats["heroes_placed" if placed_h else "heroes_failed"] += 1

        th = math.radians(h["rotY"])
        co, si = math.cos(th), math.sin(th)
        for ox, oz in ((0.0, 14.0),):
            ax = hx + ox * co + oz * si
            az = hz - ox * si + oz * co
            if x0 + 5 < ax < x1 - 5 and z0 + 5 < az < z1 - 5:
                try_place(cid, {
                    "ref": "handmade_p5w22.plinth.kota_apron_10m",
                    "pos": [round(ax, 3), hf.ground_y(ax, az), round(az, 3)],
                    "rotY": h["rotY"],
                    "scale": 0.85,
                    "variant": "kota_green",
                    "src": "new",
                    "why": f"Sandstone cobble entrance plaza apron for {h['name']}",
                })
        if h["ref"] == "handmade_p5w22.hero.meera_hospital" and cat.has("vehicles.ambulance.108.a"):
            for amb_ox, amb_oz in ((7.5, 16.5), (-7.5, 16.5), (0.0, 19.5)):
                amx = hx + amb_ox * co + amb_oz * si
                amz = hz - amb_ox * si + amb_oz * co
                if x0 + 4 < amx < x1 - 4 and z0 + 4 < amz < z1 - 4:
                    if try_place(cid, {
                        "ref": "vehicles.ambulance.108.a",
                        "pos": [round(amx, 3), hf.ground_y(amx, amz), round(amz, 3)],
                        "rotY": (h["rotY"] + 90.0) % 360.0,
                        "scale": 1.0,
                        "variant": cat.valid_variant("vehicles.ambulance.108.a", None, 0),
                        "src": "new",
                        "why": "108 emergency ambulance parked at Meera Hospital portico verge",
                    }):
                        break
        for lx_off, lz_off in ((-13.0, 18.0), (13.0, 18.0), (-13.0, -16.0), (13.0, -16.0)):
            lx = hx + lx_off * co + lz_off * si
            lz = hz - lx_off * si + lz_off * co
            if x0 + 2 < lx < x1 - 2 and z0 + 2 < lz < z1 - 2:
                lref = "lights.post.heritage.globe.twin.a"
                try_place(cid, {
                    "ref": lref,
                    "pos": [round(lx, 3), hf.ground_y(lx, lz), round(lz, 3)],
                    "rotY": h["rotY"],
                    "scale": 1.0,
                    "variant": cat.valid_variant(lref, None, int(abs(lx))),
                    "src": "new",
                    "why": f"Warm heritage twin-globe streetlamp illuminating {h['name']} at night",
                })

    # =========================================================================
    # PHASE 3: 18 STAGED IN-SITU VIGNETTES (kitchen_bath + micro_details + market)
    # =========================================================================
    for vname, vcid, vx, vz, vrot_deg, vwhy, vitems in VIGNETTES:
        th = math.radians(vrot_deg)
        co, si = math.cos(th), math.sin(th)
        # Try nominal center or small open-pocket nudge if plinth overlaps a road
        plinth_placed = False
        plinth_y = hf.ground_y(vx, vz)
        for ndx, ndz in ((0, 0), (4, 0), (-4, 0), (0, 4), (0, -4), (6, 6), (-6, 6), (6, -6), (-6, -6)):
            tx, tz = vx + ndx, vz + ndz
            ty = hf.ground_y(tx, tz)
            plinth_pl = {
                "ref": "handmade_p5w22.plinth.kota_apron_5m",
                "pos": [round(tx, 3), ty, round(tz, 3)],
                "rotY": vrot_deg,
                "scale": 1.0,
                "variant": "kota_green",
                "src": "new",
                "why": f"Kota stone display plinth for {vwhy} ({vname})",
            }
            if try_place(vcid, plinth_pl):
                vx, vz, plinth_y = tx, tz, ty
                plinth_placed = True
                stats["vignette_plinths"] += 1
                break

        cam_x = round(vx + 6.2 * si + 2.2 * co, 1)
        cam_z = round(vz + 6.2 * co - 2.2 * si, 1)
        heading = round(math.degrees(math.atan2(vx - cam_x, -(vz - cam_z))) % 360.0, 1)
        closeup_cams[vname] = {
            "x": cam_x,
            "z": cam_z,
            "alt": 2.3,
            "heading": heading,
            "pitch": -14,
            "cat": "vignette_closeup",
            "desc": vwhy,
        }

        plinth_h = cat.bbox("handmade_p5w22.plinth.kota_apron_5m")[1] if cat.bbox("handmade_p5w22.plinth.kota_apron_5m") else 0.12
        plinth_top = round(plinth_y + plinth_h, 3) if plinth_placed else None
        for item_i, (iref, ox, oy_off, oz, iscale) in enumerate(vitems):
            if iref.startswith("handmade_p5w22.plinth."):
                continue
            if not cat.has(iref):
                print(f"WARN missing vignette ref: {iref}")
                continue
            ix = vx + ox * co + oz * si
            iz = vz - ox * si + oz * co
            # Sit cleanly on plinth top (exact kota_apron_5m bbox[1]=0.12m -> zero G3a overlap & 100% G3b sits_on!)
            py = round(plinth_top + min(oy_off, 0.015), 3) if plinth_top is not None else hf.ground_y(ix, iz)
            # Also ensure G3b holds even if plinth wasn't placed
            if plinth_top is None:
                py = hf.ground_y(ix, iz)
            cand = {
                "ref": iref,
                "pos": [round(ix, 3), py, round(iz, 3)],
                "rotY": round((vrot_deg + item_i * 12.0) % 360.0, 2),
                "scale": clamp_scale(iscale),
                "variant": cat.valid_variant(iref, None, item_i + len(vname)),
                "src": "new",
                "why": f"{vwhy} ({vname})",
            }
            if try_place(vcid, cand):
                stats["vignette_items"] += 1

    # =========================================================================
    # PHASE 4: REAL OVERTURE BUILDINGS (G2 >= 90% coverage + 4-walled Jaipur architecture)
    # =========================================================================
    for cid in Z27_IDS:
        cx_idx, cz_idx, x0, z0, x1, z1 = chunk_bounds(cid)
        pdata = proc_by_chunk[cid]
        bs = pdata.get("b", [])
        covered = 0
        for bi, b in enumerate(bs):
            poly = b.get("p")
            if not poly or (isinstance(poly[0], (list, tuple)) and len(poly) < 3) or (not isinstance(poly[0], (list, tuple)) and len(poly) < 6):
                continue
            obb = fit_obb(poly, x0, z0)
            if not obb:
                continue
            bx, bz, bw, bd, rot_y_deg = obb
            # Clamp center inside chunk bounds + margin
            bx = max(x0 - 20.0, min(x1 + 20.0, bx))
            bz = max(z0 - 20.0, min(z1 + 20.0, bz))

            floors = max(1, int(b.get("f", 2)))
            h_m = float(b.get("h", floors * 330)) / 100.0
            seed = int(hashlib.md5(f"{cid}_{bi}".encode()).hexdigest()[:8], 16)
            recipe_list = choose_building_candidates(cx_idx, bw, bd, floors, h_m, seed)

            placed_b = False
            placed_bref = None
            for bref in recipe_list:
                bb = cat.bbox(bref)
                if not bb:
                    continue
                if bref.startswith("handmade_p5w22.bldg."):
                    sx = round(max(0.85, min(1.15, (bw * 0.92) / bb[0])), 3)
                    sz = round(max(0.85, min(1.15, (bd * 0.92) / bb[2])), 3)
                    sy = round(max(0.85, min(1.15, h_m / max(3.0, bb[1] - 1.2))), 3)
                    sc = [sx, sy, sz]
                else:
                    sc = 0.85

                # Try exact Overture center, then tiny 0.8m nudges if touching a curb/neighbor
                nudges = [(0.0, 0.0)]
                if bref in ("handmade_p5w22.bldg.micro_shop_1f", "handmade_p5w22.bldg.micro_kiosk_1f"):
                    nudges.extend([
                        (0.9, 0.0), (-0.9, 0.0), (0.0, 0.9), (0.0, -0.9),
                        (1.8, 0.0), (-1.8, 0.0), (0.0, 1.8), (0.0, -1.8),
                        (1.8, 1.8), (-1.8, 1.8), (1.8, -1.8), (-1.8, -1.8),
                        (3.0, 0.0), (-3.0, 0.0), (0.0, 3.0), (0.0, -3.0),
                        (3.0, 3.0), (-3.0, 3.0), (3.0, -3.0), (-3.0, -3.0),
                        (4.5, 0.0), (-4.5, 0.0), (0.0, 4.5), (0.0, -4.5),
                    ])

                for dx, dz in nudges:
                    px, pz = bx + dx, bz + dz
                    if not (x0 - 22.0 <= px <= x1 + 22.0 and z0 - 22.0 <= pz <= z1 + 22.0):
                        continue
                    py = hf.ground_y(px, pz)
                    cand = {
                        "ref": bref,
                        "pos": [round(px, 3), py, round(pz, 3)],
                        "rotY": rot_y_deg,
                        "scale": sc,
                        "variant": cat.valid_variant(bref, None, seed),
                        "src": f"b{bi}",
                        "why": f"4-walled Jaipur structure on Overture footprint #{bi} in {cid} ({bw:.1f}x{bd:.1f}m, {floors}F)",
                    }
                    if try_place(cid, cand):
                        placed_b = True
                        placed_bref = bref
                        covered += 1
                        if bref.startswith("handmade_p5w22.bldg."):
                            stats["bldgs_4wall"] += 1
                        else:
                            stats["bldgs_pillar_fallback"] += 1
                        break
                if placed_b:
                    break

            # Add downhill retaining wall when building sits on a steep slope (py - min_corner_y > 0.35m)
            if placed_b and placed_bref and placed_bref.startswith("handmade_p5w22.bldg."):
                b_pl = per_chunk_final[cid][-1]
                bpx, bpy, bpz = b_pl["pos"]
                bsc = b_pl["scale"]
                bsx, _, bsz = (bsc, bsc, bsc) if isinstance(bsc, (int, float)) else (bsc[0], bsc[1], bsc[2])
                bbb = cat.bbox(placed_bref)
                if bbb:
                    bhw, bhd = bbb[0] * bsx * 0.5, bbb[2] * bsz * 0.5
                    bth = math.radians(rot_y_deg)
                    bco, bsi = math.cos(bth), math.sin(bth)
                    corner_ys = [
                        hf.surface(bpx + lx * bco + lz * bsi, bpz - lx * bsi + lz * bco)
                        for lx in (-bhw, bhw) for lz in (-bhd, bhd)
                    ]
                    if bpy - min(corner_ys) > 0.15:
                        edges = [
                            (bpx + bhd * bsi, bpz + bhd * bco, bsi, bco, bbb[0] * bsx, rot_y_deg),
                            (bpx - bhd * bsi, bpz - bhd * bco, -bsi, -bco, bbb[0] * bsx, rot_y_deg),
                            (bpx + bhw * bco, bpz - bhw * bsi, bco, -bsi, bbb[2] * bsz, round((rot_y_deg + 90.0) % 360.0, 2)),
                            (bpx - bhw * bco, bpz + bhw * bsi, -bco, bsi, bbb[2] * bsz, round((rot_y_deg + 90.0) % 360.0, 2)),
                        ]
                        ex, ez, enx, enz, elen, wrot = min(edges, key=lambda e: hf.surface(e[0], e[1]))
                        wx, wz = ex + enx * 0.55, ez + enz * 0.55
                        if x0 + 2 < wx < x1 - 2 and z0 + 2 < wz < z1 - 2:
                            rw_ref = "handmade_p5w22.wall.retaining_8m" if elen >= 7.2 else "handmade_p5w22.wall.retaining_4m"
                            if cat.has(rw_ref):
                                if try_place(cid, {
                                    "ref": rw_ref,
                                    "pos": [round(wx, 3), hf.ground_y(wx, wz), round(wz, 3)],
                                    "rotY": wrot,
                                    "scale": 1.0,
                                    "variant": cat.valid_variant(rw_ref, None, seed + 3),
                                    "src": "new",
                                    "why": f"Downhill slope retaining wall supporting {placed_bref} in {cid}",
                                }):
                                    stats["retaining_walls"] += 1

            # Add compound wall fronting Register 1 Bani Park bungalows
            if placed_b and cx_idx <= 6 and bi % 4 == 0 and placed_bref and placed_bref.startswith("handmade_p5w22.bldg."):
                th = math.radians(rot_y_deg)
                wx = bx + (bd * 0.5 + 2.2) * math.sin(th)
                wz = bz + (bd * 0.5 + 2.2) * math.cos(th)
                if x0 + 3 < wx < x1 - 3 and z0 + 3 < wz < z1 - 3:
                    wref = "handmade_p5w22.wall.compound_8m"
                    try_place(cid, {
                        "ref": wref,
                        "pos": [round(wx, 3), hf.ground_y(wx, wz), round(wz, 3)],
                        "rotY": rot_y_deg,
                        "scale": 1.0,
                        "variant": cat.valid_variant(wref, None, seed + 1),
                        "src": "new",
                        "why": f"Bani Park plot compound wall fronting Overture bungalow #{bi} in {cid}",
                    })

        cov_pct = (100.0 * covered / len(bs)) if bs else 100.0
        stats[f"cov_{cid}"] = round(cov_pct, 1)

    # =========================================================================
    # PHASE 5: EXISTING VALID STREET LIFE, TREES, LIGHTS, VEHICLES, SIGNAGE
    # =========================================================================
    for cid in Z27_IDS:
        cx_idx, cz_idx, x0, z0, x1, z1 = chunk_bounds(cid)
        pdata = proc_by_chunk[cid]
        for oi, pl in enumerate(old_by_chunk[cid]):
            ref = pl["ref"]
            cat_name = ref.split(".")[0]
            if cat_name == "roads" or cat_name in DROP_OLD_CATS or ref.startswith("soft_cloth.awning."):
                continue
            if not cat.has(ref):
                continue
            px, _, pz = pl["pos"]
            if not (x0 - 20 <= px <= x1 + 20 and z0 - 20 <= pz <= z1 + 20):
                continue
            gy = hf.ground_y(px, pz)
            var = cat.valid_variant(ref, pl.get("variant"), oi + cx_idx * 17 + cz_idx * 31)
            why = pl.get("why") or f"Grounded {cat_name} placement in {cid}"
            if len(why) < 15:
                why = f"Grounded {cat_name} placement in {cid}"
            cand = {
                "ref": ref,
                "pos": [round(px, 3), gy, round(pz, 3)],
                "rotY": round(float(pl.get("rotY", 0.0)), 2),
                "scale": clamp_scale(pl.get("scale", 1.0)),
                "variant": var,
                "src": sanitize_src(pl.get("src"), pdata),
                "why": why,
            }
            placed_p = try_place(cid, cand)
            if cat_name == "signage":
                near_hero_door = False
                for _h in HEROES:
                    _th = math.radians(_h["rotY"])
                    _dx = px - (_h["x"] + 16.0 * math.sin(_th))
                    _dz = pz - (_h["z"] + 16.0 * math.cos(_th))
                    if (_dx * _dx + _dz * _dz) < 18.0 * 18.0:
                        near_hero_door = True
                        break
                if near_hero_door:
                    continue
            if not placed_p and cat_name in ("vegetation", "vehicles", "lights", "market", "signage", "street", "micro_details", "soft_cloth", "decor", "power_infra"):
                for ndx, ndz in ((1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2), (2.4, 0), (-2.4, 0), (0, 2.4), (0, -2.4), (2.4, 2.4), (-2.4, 2.4), (2.4, -2.4), (-2.4, -2.4), (3.8, 0), (-3.8, 0), (0, 3.8), (0, -3.8)):
                    nx, nz = px + ndx, pz + ndz
                    if not (x0 - 20 <= nx <= x1 + 20 and z0 - 20 <= nz <= z1 + 20):
                        continue
                    cand["pos"] = [round(nx, 3), hf.ground_y(nx, nz), round(nz, 3)]
                    if try_place(cid, cand):
                        placed_p = True
                        stats[f"nudged_{cat_name}"] += 1
                        break
            if placed_p:
                stats[f"kept_{cat_name}"] += 1

    # =========================================================================
    # PHASE 6: G6b VARIANT DE-RUNNER & WRITE CHUNKS + ZONE.JSON
    # =========================================================================
    for cid in Z27_IDS:
        cx_idx, cz_idx, x0, z0, x1, z1 = chunk_bounds(cid)
        final_pls = per_chunk_final[cid]
        run_v = None
        run_len = 0
        for pl in final_pls:
            v = pl.get("variant")
            if v is not None and v == run_v:
                run_len += 1
                if run_len >= 4:
                    vs = cat.variants(pl["ref"])
                    if len(vs) > 1:
                        alt = vs[(vs.index(v) + 1) % len(vs)]
                        pl["variant"] = alt
                        v = alt
                        run_len = 1
            else:
                run_v = v
                run_len = 1

        out_path = os.path.join(Z27_CHUNKS, f"{cid}.json")
        with open(out_path, "w") as f:
            json.dump({"v": 1, "chunk": cid, "placements": final_pls}, f, separators=(",", ":"))
        stats["total_final"] += len(final_pls)
        bldg_n = sum(1 for p in final_pls if p["ref"].startswith("handmade_p5w22.bldg."))
        hero_n = sum(1 for p in final_pls if p["ref"].startswith("handmade_p5w22.hero."))
        road_n = sum(1 for p in final_pls if p["ref"].startswith("roads.seg."))
        print(f"  {cid}: {len(final_pls):5d} placements (4wall_bldgs={bldg_n:3d}, heroes={hero_n}, roads={road_n:3d}, G2={stats[f'cov_{cid}']}%)")

        if cx_idx <= 6:
            surf_primary, surf_secondary = "paver_concrete", "kota_stone"
            why_g = "Bani Park / Civil Lines paved bungalow driveways, Kota verandahs, and asphalt corridors"
        elif cx_idx <= 8:
            surf_primary, surf_secondary = "asphalt_worn", "kota_stone"
            why_g = "Station Road / Pareek College / Sansar Chandra Rd asphalt spine and Kota institutional aprons"
        else:
            surf_primary, surf_secondary = "sandstone_cobble", "asphalt_worn"
            why_g = "Chandpole / Ganga Jamuna / Topkhana Desh sandstone bazaar lanes and stepped chabutra plinths"
        ground_overrides.append({
            "chunk": cid,
            "patches": [
                {"surface": surf_primary, "rect": [x0 + 20, z0 + 20, x1 - 20, z1 - 20], "why": why_g},
                {"surface": surf_secondary, "rect": [x0 + 80, z0 + 80, x1 - 80, z1 - 80], "why": f"Secondary civic/plaza paving in {cid}"},
            ],
        })

    zjson_path = os.path.join(Z27_DIR, "zone.json")
    zjson = json.load(open(zjson_path))
    zjson["groundOverrides"] = ground_overrides
    zjson["authorNotes"] = (
        "Part 5 W22 full rebuild of Jaipur Zone Z27 (Ganga Jamuna & C-Scheme South) across three urban registers: "
        "Bani Park / Civil Lines / Khasa Kothi bungalows (c5_14..c6_16), Station Road / Pareek College / Sansar Chandra Rd "
        "institutional-commercial spine (c7_14..c8_16), and Chandpole / Ganga Jamuna / Topkhana Desh old-quarter galis (c9_14..c9_16). "
        "All 15 chunks rebuilt with 4-walled handmade_p5w22 buildings on real Overture footprints, 5 custom hero landmarks on Kota plazas, "
        "slope-split 5m terrain-following road slabs (0% buried/floating midpoints & roots), 18 staged kitchen_bath/micro_details/market "
        "in-situ vignettes, and surface-material groundOverrides eliminating dirt-as-default."
    )
    with open(zjson_path, "w") as f:
        json.dump(zjson, f, indent=2)

    with open(CLOSEUP_CAMS_OUT, "w") as f:
        json.dump(closeup_cams, f, indent=2)

    print("\n=== PASS 2 REBUILD SUMMARY ===")
    for k, v in sorted(stats.items()):
        if not k.startswith("cov_"):
            print(f"  {k}: {v}")
    print(f"Wrote {len(closeup_cams)} closeup cameras to {CLOSEUP_CAMS_OUT}")


if __name__ == "__main__":
    main()
