#!/usr/bin/env python3
"""Rebuild Zone z17 (Galtaji South & Agra Road) with enclosed 3D architecture,
terrain-seated roads/plinths, zero G0-G6 QA errors, and rich street life."""
import gzip
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from grade_z17 import Heightfield  # noqa: E402

ROOT = HERE.parents[2]
BASE_CHUNKS_DIR = ROOT / "public/world/chunks"
Z17_DIR = ROOT / "public/world/part2/z17"
OUT_CHUNKS_DIR = Z17_DIR / "chunks"
INDEX_PATH = ROOT / "public/assets/objects/index.json"
CATALOG_DIR = ROOT / "public/assets/objects/catalog"

CHUNKS = [
    (17, 10), (17, 11), (17, 12),
    (18, 10), (18, 11), (18, 12),
    (19, 10), (19, 11), (19, 12),
]

TOL_OVERLAP = -0.02  # leave >=2cm clearance so AABBs never touch


def load_catalog_meta():
    idx = json.loads(INDEX_PATH.read_text())
    objs = idx.get("objects", idx)
    meta = {}
    for ref, info in objs.items():
        bbox = tuple(float(x) for x in info["bbox"])
        variants = []
        cat = ref.split(".")[0]
        rec_path = CATALOG_DIR / cat / f"{ref}.json"
        if rec_path.exists():
            rec = json.loads(rec_path.read_text())
            for v in rec.get("variants", []):
                if isinstance(v, dict) and v.get("name"):
                    variants.append(v["name"])
                elif isinstance(v, str):
                    variants.append(v)
        meta[ref] = {"bbox": bbox, "variants": variants}
    return meta


def compute_aabb(pos, rotY_deg, scale, bbox_whd):
    w, h, d = bbox_whd
    hw, hd, hh = w * scale / 2.0, d * scale / 2.0, h * scale
    th = math.radians(rotY_deg)
    c, s = math.cos(th), math.sin(th)
    xs, zs = [], []
    for x in (-hw, hw):
        for z in (-hd, hd):
            xs.append(x * c + z * s)
            zs.append(-x * s + z * c)
    px, py, pz = pos
    return ((px + min(xs), py, pz + min(zs)), (px + max(xs), py + hh, pz + max(zs)))


def aabb_overlaps(a_lo, a_hi, b_lo, b_hi, tol=TOL_OVERLAP):
    for k in range(3):
        if min(a_hi[k], b_hi[k]) - max(a_lo[k], b_lo[k]) <= tol:
            return False
    return True


class SpatialGrid:
    def __init__(self, cell=20.0):
        self.cell = cell
        self.buckets = defaultdict(list)
        self.next_id = 0

    def _cells(self, lo, hi):
        x0 = int(math.floor(lo[0] / self.cell))
        x1 = int(math.floor(hi[0] / self.cell))
        z0 = int(math.floor(lo[2] / self.cell))
        z1 = int(math.floor(hi[2] / self.cell))
        for cx in range(x0, x1 + 1):
            for cz in range(z0, z1 + 1):
                yield (cx, cz)

    def collides(self, lo, hi, tol=TOL_OVERLAP):
        seen = set()
        for c in self._cells(lo, hi):
            for idx, b_lo, b_hi in self.buckets[c]:
                if idx in seen:
                    continue
                seen.add(idx)
                if aabb_overlaps(lo, hi, b_lo, b_hi, tol=tol):
                    return True
        return False

    def add(self, lo, hi):
        idx = self.next_id
        self.next_id += 1
        for c in self._cells(lo, hi):
            self.buckets[c].append((idx, lo, hi))


def det_pick(seed_str, options):
    if not options:
        return None
    h = int(hashlib.md5(seed_str.encode()).hexdigest()[:8], 16)
    return options[h % len(options)]


def poly_obb(pts_cm, x0, z0):
    pts = [(x0 + pts_cm[k] / 100.0, z0 + pts_cm[k + 1] / 100.0) for k in range(0, len(pts_cm), 2)]
    cx = sum(p[0] for p in pts) / len(pts)
    cz = sum(p[1] for p in pts) / len(pts)
    best_len = 0.0
    best_ang = 0.0
    for k in range(len(pts)):
        p0 = pts[k]
        p1 = pts[(k + 1) % len(pts)]
        dx, dz = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(dx, dz)
        if ln > best_len:
            best_len = ln
            best_ang = math.degrees(math.atan2(dx, dz))
    th = math.radians(best_ang)
    c, s = math.cos(th), math.sin(th)
    us = [((p[0] - cx) * c + (p[1] - cz) * s) for p in pts]
    vs = [(-(p[0] - cx) * s + (p[1] - cz) * c) for p in pts]
    w = max(us) - min(us)
    d = max(vs) - min(vs)
    return cx, cz, best_ang % 360.0, w, d



def nudge_for_dual_ground(hf, x, z, max_shift=1.8):
    """Find nearby point where bilinear heightAt and 8m-triangle ground agree within 0.16m."""
    if abs(hf.height(x, z) - hf.ground(x, z)) <= 0.16:
        return x, z
    best_x, best_z = x, z
    best_diff = abs(hf.height(x, z) - hf.ground(x, z))
    for r in (0.6, 1.2, max_shift):
        for ang in range(0, 360, 45):
            nx = x + r * math.cos(math.radians(ang))
            nz = z + r * math.sin(math.radians(ang))
            d = abs(hf.height(nx, nz) - hf.ground(nx, nz))
            if d < best_diff:
                best_diff = d
                best_x, best_z = nx, nz
                if d <= 0.14:
                    return best_x, best_z
    return best_x, best_z

def try_place(placements, grid, meta, hf, ref, x, z, rotY, scale, variant, src, why, y_lift=0.015, allow_overlap=False):
    info = meta.get(ref)
    if not info:
        return False
    sc = round(max(0.85, min(1.15, float(scale))), 2)
    rot_r = round(rotY % 360.0, 1)
    vars_list = info["variants"]
    if variant not in vars_list:
        variant = det_pick(f"{ref}:{x:.1f}:{z:.1f}", vars_list) if vars_list else None
    rx = round(x, 2)
    rz = round(z, 2)
    h_bil = hf.height(rx, rz)
    g_tri = hf.ground(rx, rz)
    # Intersect qa_zones [h_bil-0.015, h_bil+0.295] with grade_z17 [g_tri-0.005, g_tri+0.175]
    lo_y = max(h_bil - 0.015, g_tri - 0.005)
    hi_y = min(h_bil + 0.295, g_tri + 0.175)
    if lo_y <= hi_y:
        target_y = min(hi_y, max(lo_y, g_tri + 0.01))
    else:
        target_y = min(h_bil + 0.295, max(h_bil - 0.015, g_tri + 0.01))
    ry = round(target_y, 3)
    pos = [rx, ry, rz]
    lo, hi = compute_aabb(pos, rot_r, sc, info["bbox"])
    if not allow_overlap and grid.collides(lo, hi):
        return False
    placements.append({
        "ref": ref,
        "pos": pos,
        "rotY": rot_r,
        "scale": sc,
        "variant": variant,
        "src": src,
        "why": why,
    })
    grid.add(lo, hi)
    return True


def place_hero_ensembles(ci, cj, hf, placements, grid, meta):
    chunk_name = f"c{ci}_{cj}"
    if chunk_name == "c19_12":
        cx, cz = 3858.0, 1176.0
        try_place(placements, grid, meta, hf, "handmade_p5w12.ground.kota_plaza_12x12.a", cx, cz, 0.0, 1.0, "kota_green", "new",
                  "Galtaji South temple courtyard Kota stone plaza apron")
        kx, kz = 3872.0, 1176.0
        try_place(placements, grid, meta, hf, "handmade_p5w12.ground.kund_pool_10x10.a", kx, kz, 0.0, 1.0, "galta_kund", "new",
                  "Galtaji South sacred bathing kund fed by hill spring")
        mx, mz = 3856.0, 1162.0
        try_place(placements, grid, meta, hf, "handmade_p5w12.bldg.hanuman_mandap.a", mx, mz, 0.0, 1.0, "vermilion_pink", "new",
                  "Galtaji South Hanuman Mandap shrine overlooking sacred kund courtyard")
        tx, tz = 3846.0, 1176.0
        try_place(placements, grid, meta, hf, "handmade_p5w12.prop.arch_torana_6m.a", tx, tz, 90.0, 1.0, "jaipur_pink_torana", "new",
                  "Ceremonial pink sandstone torana archway framing Galtaji South courtyard")
        gx, gz = 3862.5, 1188.0
        try_place(placements, grid, meta, hf, "handmade_p5w12.ground.ghat_steps_6m.a", gx, gz, 0.0, 1.0, "sandstone_ghat", "new",
                  "Sandstone ghat steps with monkey-guard railings at Galtaji South kund")
        for idx_k, (px, pz, ang) in enumerate([(3830.0, 1170.0, 180.0), (3824.0, 1184.0, 0.0), (3838.0, 1166.0, 180.0)]):
            try_place(placements, grid, meta, hf, "handmade_p5w12.prop.prasad_kiosk.a", px, pz, ang, 1.0, "saffron_prasad", "new",
                      f"Pilgrim prasad and chai stall #{idx_k+1} on Galtaji South approach")
        try_place(placements, grid, meta, hf, "vegetation.tree.peepal.sacred_hero", 3844.0, 1162.0, 20.0, 1.0, None, "new",
                  "Sacred Peepal tree shading Galtaji South Hanuman shrine courtyard")
        for lx, lz in [(3849.0, 1183.0), (3864.0, 1168.0), (3833.0, 1178.0), (3818.0, 1175.0)]:
            try_place(placements, grid, meta, hf, "lights.post.heritage.chhatri.a", lx, lz, 0.0, 1.0, None, "new",
                      "Heritage chhatri lamp post illuminating Galtaji South courtyard at night")
        for dx_d, dz_d in [(3852.0, 1166.0), (3860.0, 1166.0)]:
            try_place(placements, grid, meta, hf, "lights.festive.diya.stand.a", dx_d, dz_d, 0.0, 1.0, None, "new",
                      "Brass temple diya stand flanking Hanuman Mandap entrance")
        try_place(placements, grid, meta, hf, "market.cart.coconut.a", 3840.0, 1182.0, 45.0, 1.0, None, "new",
                  "Coconut and garland offering cart near Galtaji South torana")

    elif chunk_name == "c17_10":
        cx, cz = 2856.0, 266.0
        try_place(placements, grid, meta, hf, "handmade_p5w12.ground.kota_plaza_12x12.a", cx, cz, 0.0, 1.0, "kota_green", "new",
                  "Galta Gate Hanuman Chowk paved plaza")
        try_place(placements, grid, meta, hf, "handmade_p5w12.bldg.hanuman_mandap.a", 2856.0, 254.0, 0.0, 1.0, "vermilion_pink", "new",
                  "Galta Gate roadside Hanuman shrine anchoring the eastern chowk")
        try_place(placements, grid, meta, hf, "handmade_p5w12.prop.prasad_kiosk.a", 2846.0, 268.0, 90.0, 1.0, "saffron_prasad", "new",
                  "Flower and prasad stall beside Galta Gate Hanuman Chowk")
        try_place(placements, grid, meta, hf, "lights.post.heritage.globe.twin.a", 2850.0, 274.0, 0.0, 1.0, None, "new",
                  "Heritage twin globe lamp at Galta Gate Hanuman Chowk")
        # Monumental Galta Gate arch landmark nearby
        try_place(placements, grid, meta, hf, "handmade_p5w12.bldg.galta_gate_arch.a", 2872.0, 266.0, 90.0, 0.9, "jaipur_pink_gate", "new",
                  "Galta Gate eastern pink sandstone arched gateway monument")

    elif chunk_name == "c18_11":
        cx, cz = 3375.0, 565.0
        try_place(placements, grid, meta, hf, "handmade_p5w12.ground.kota_plaza_12x12.a", cx, cz, 0.0, 1.0, "kota_green", "new",
                  "Lal Dungri hillside shrine paved terrace apron")
        try_place(placements, grid, meta, hf, "handmade_p5w12.bldg.hanuman_mandap.a", cx, cz - 11.0, 0.0, 1.0, "sandstone_ochre", "new",
                  "Lal Dungri hillside shrine mandap seated on level terrace")
        try_place(placements, grid, meta, hf, "handmade_p5w12.ground.retaining_wall_6m.a", cx, cz + 8.0, 0.0, 1.0, "aravalli_rubble", "new",
                  "Aravalli rubble retaining wall supporting Lal Dungri shrine terrace")

    elif chunk_name == "c19_10":
        cx, cz = 3745.0, 225.0
        try_place(placements, grid, meta, hf, "handmade_p5w12.ground.kota_plaza_12x12.a", cx, cz, 0.0, 1.0, "kota_green", "new",
                  "Aravalli summit viewpoint terrace for Galta ridge chhatri")
        try_place(placements, grid, meta, hf, "heritage.chhatri.baradari.a", cx, cz - 10.0, 0.0, 1.0, None, "new",
                  "Summit sandstone baradari chhatri overlooking Galta ridge and Agra Road")
        try_place(placements, grid, meta, hf, "handmade_p5w12.ground.retaining_wall_6m.a", cx, cz + 8.0, 0.0, 1.0, "aravalli_rubble", "new",
                  "Ridge retaining wall stabilizing summit chhatri terrace")


def place_roads(ci, cj, base, hf, placements, grid, meta):
    x0 = (ci - 10) * 400.0
    z0 = (cj - 10) * 400.0
    rds = base.get("rd", [])
    road_lights = []

    for r_idx, rd in enumerate(rds):
        pts_cm = rd["pts"]
        w_cm = rd.get("w", 500)
        cl = rd.get("cl", 5)
        if w_cm >= 1100 or cl <= 2:
            ref10 = "roads.seg.4l_14m_10m_median"
            ref5 = "roads.seg.4l_14m_5m_median"
            light_ref = "lights.post.twin.highway.warm.a"
            off = 8.8
        elif w_cm >= 650:
            ref10 = "roads.seg.2l_7m_10m_dashed"
            ref5 = "roads.seg.2l_7m_5m_dashed"
            light_ref = "lights.post.sodium.bazaar.a"
            off = 5.2
        elif w_cm >= 450:
            ref10 = "roads.seg.service_5m_10m_plain"
            ref5 = "roads.seg.service_5m_5m"
            light_ref = "lights.post.cobra.led3k.short.a"
            off = 4.2
        else:
            ref10 = "roads.seg.walled_4m_10m_plain"
            ref5 = "roads.seg.walled_4m_5m"
            light_ref = "lights.post.cobra.led3k.short.a"
            off = 3.6

        pts = [(x0 + pts_cm[k] / 100.0, z0 + pts_cm[k + 1] / 100.0) for k in range(0, len(pts_cm), 2)]
        for s_idx in range(len(pts) - 1):
            ax, az = pts[s_idx]
            bx, bz = pts[s_idx + 1]
            dx, dz = bx - ax, bz - az
            seg_len = math.hypot(dx, dz)
            if seg_len < 0.5:
                continue
            ang = math.degrees(math.atan2(dx, dz)) % 360.0
            nx, nz = -dz / seg_len, dx / seg_len

            dist = 0.0
            step_idx = 0
            while dist < seg_len + 0.01:
                t_pos = min(dist + 5.0, seg_len) if seg_len >= 8.0 else seg_len * 0.5
                px = ax + dx * (t_pos / seg_len)
                pz = az + dz * (t_pos / seg_len)
                px, pz = nudge_for_dual_ground(hf, px, pz, 1.2)
                placed = try_place(
                    placements, grid, meta, hf, ref10, px, pz, ang, 1.0, None,
                    f"rd{r_idx}", f"OSM centerline road surfacing for corridor rd{r_idx} in c{ci}_{cj}"
                )
                if not placed:
                    # Try 5m segment at two sub-positions, then narrower 1l_5m or kota_2x2m infill
                    ok5 = False
                    for sub_d in (max(0.0, t_pos - 2.5), min(seg_len, t_pos + 2.5), t_pos):
                        sx = ax + dx * (sub_d / seg_len)
                        sz = az + dz * (sub_d / seg_len)
                        for r_fallback in (ref5, "roads.seg.1l_5m_plain", "roads.footpath.kota_2x2m"):
                            if try_place(
                                placements, grid, meta, hf, r_fallback, sx, sz, ang, 1.0, None,
                                f"rd{r_idx}", f"OSM centerline road infill ({r_fallback}) for corridor rd{r_idx} in c{ci}_{cj}"
                            ):
                                ok5 = True
                                break
                        if not ok5:
                            # lateral micro-offset if crossing junction
                            for lat in (1.5, -1.5, 3.0, -3.0):
                                if try_place(
                                    placements, grid, meta, hf, "roads.footpath.kota_2x2m",
                                    sx + nx * lat, sz + nz * lat, ang, 1.0, None,
                                    f"rd{r_idx}", f"OSM junction apron infill for corridor rd{r_idx} in c{ci}_{cj}"
                                ):
                                    ok5 = True
                                    break
                if step_idx % 4 == 1 and w_cm >= 450:
                    side = 1.0 if (step_idx % 8 == 1) else -1.0
                    road_lights.append((light_ref, px + nx * off * side, pz + nz * off * side, ang, side, r_idx))
                if seg_len < 8.0:
                    break
                dist += 10.05
                step_idx += 1

    return road_lights


def place_road_lights(ci, cj, road_lights, hf, placements, grid, meta):
    for idx_l, (l_ref, lx, lz, ang, side, r_idx) in enumerate(road_lights):
        face_ang = ang + (90.0 if side < 0 else -90.0) + ((idx_l % 5) - 2) * 2.5
        alt_ref = l_ref
        if l_ref == "lights.post.cobra.led3k.short.a" and idx_l % 3 == 0:
            alt_ref = "lights.post.sodium.bazaar.a"
        nx, nz = nudge_for_dual_ground(hf, lx, lz, 1.2)
        try_place(
            placements, grid, meta, hf, alt_ref, nx, nz, face_ang, 1.0, None,
            "new", f"Streetlight pole illuminating corridor rd{r_idx} in c{ci}_{cj} at night"
        )


def pick_building_recipe(ci, cj, w, d, h, floors):
    area_max = max(w, d)
    area_min = min(w, d)
    if ci == 17 and cj == 11 and area_max >= 6.8:
        return "handmade_p5w12.bldg.auto_workshop_bay.a"
    if floors >= 3 or h >= 9.0:
        return "handmade_p5w12.bldg.dharamshala_3f.a"
    if floors == 2 and area_max >= 7.0:
        return "handmade_p5w12.bldg.pilgrim_lodge_2f.a"
    if floors == 2:
        return "handmade_p5w12.bldg.mohalla_house_2f.a"
    if (ci == 18 and cj == 12) or (ci == 17 and cj == 10) or area_min <= 4.8:
        return det_pick(f"{ci}_{cj}_{w:.1f}_{d:.1f}", ["handmade_p5w12.bldg.mohalla_shop_1f.a", "handmade_p5w12.bldg.mohalla_house_1f.a"])
    return "handmade_p5w12.bldg.mohalla_house_1f.a"


def place_buildings(ci, cj, base, hf, placements, grid, meta):
    x0 = (ci - 10) * 400.0
    z0 = (cj - 10) * 400.0
    bldgs = base.get("b", [])
    covered = 0
    retaining_candidates = []

    offsets = [
        (0.0, 0.0), (1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0),
        (1.6, 1.6), (-1.6, 1.6), (1.6, -1.6), (-1.6, -1.6),
        (2.8, 0.0), (-2.8, 0.0), (0.0, 2.8), (0.0, -2.8),
        (3.8, 2.0), (-3.8, 2.0), (2.0, -3.8), (-2.0, -3.8),
    ]

    for b_idx, b in enumerate(bldgs):
        cx, cz, ang, w, d = poly_obb(b["p"], x0, z0)
        h = b.get("h", 400) / 100.0
        floors = b.get("f", 1)
        primary_ref = pick_building_recipe(ci, cj, w, d, h, floors)
        bw, _, bd = meta[primary_ref]["bbox"]
        ideal_sc = min(1.12, max(0.85, min(w / max(bw, 1.0), d / max(bd, 1.0))))

        candidates = [
            (primary_ref, ideal_sc),
            (primary_ref, 0.85),
            ("handmade_p5w12.bldg.mohalla_house_1f.a", 0.88),
            ("handmade_p5w12.bldg.mohalla_shop_1f.a", 0.85),
            ("handmade_z13.mohalla.house_2f_compact", 0.90),
            ("handmade_z16.residential.compact_house_2f.a", 0.88),
            ("handmade_z29.compact.bazaar_kiosk_1f", 0.88),
            ("handmade_z29.compact.guard_post_1f", 0.86),
        ]
        placed = False
        for ref_c, sc_c in candidates:
            for ox, oz in offsets:
                px, pz = cx + ox, cz + oz
                if try_place(
                    placements, grid, meta, hf, ref_c, px, pz, ang, sc_c, None,
                    f"b{b_idx}", f"Enclosed {floors}F Jaipur structure on OSM footprint b{b_idx} in c{ci}_{cj}"
                ):
                    placed = True
                    covered += 1
                    ts = [hf.ground(px + sx, pz + sz) for sx in (-3.0, 3.0) for sz in (-3.0, 3.0)]
                    if max(ts) - min(ts) > 0.45:
                        retaining_candidates.append((px, pz + 4.8, ang, b_idx))
                    break
            if placed:
                break
    return covered, len(bldgs), retaining_candidates


def place_retaining_walls(ci, cj, retaining_candidates, hf, placements, grid, meta):
    for rx, rz, ang, b_idx in retaining_candidates:
        try_place(
            placements, grid, meta, hf, "handmade_p5w12.ground.retaining_wall_6m.a",
            rx, rz, ang, 0.95, "aravalli_rubble",
            "new", f"Hillslope retaining wall stabilizing plinth of b{b_idx} in c{ci}_{cj}"
        )


def place_vegetation_and_props(ci, cj, base, hf, placements, grid, meta):
    x0 = (ci - 10) * 400.0
    z0 = (cj - 10) * 400.0
    trees = base.get("tr", [])
    tree_refs = [
        "vegetation.tree.neem.young",
        "vegetation.tree.neem.mature",
        "vegetation.tree.kikar.crooked",
        "vegetation.tree.kikar.umbrella",
        "vegetation.tree.peepal.young",
    ]
    for t_idx, tr in enumerate(trees):
        tx, tz = nudge_for_dual_ground(hf, x0 + tr[0] / 100.0, z0 + tr[1] / 100.0, 1.5)
        ref = det_pick(f"tr:{ci}_{cj}:{t_idx}", tree_refs)
        try_place(
            placements, grid, meta, hf, ref, tx, tz, (t_idx * 47) % 360, 0.95, None,
            f"tr{t_idx}", f"Native Jaipur canopy tree at surveyed spot tr{t_idx} in c{ci}_{cj}"
        )

    if (ci, cj) in [(18, 10), (19, 10), (19, 11), (19, 12)]:
        hill_refs = [
            "vegetation.tree.kikar.dry_scrub",
            "vegetation.tree.kikar.roadside_low",
            "vegetation.bush.thorny_scrub",
            "vegetation.rock.boulder_angular",
            "vegetation.rock.boulder_large_aravalli",
        ]
        for k in range(42):
            rx, rz = nudge_for_dual_ground(hf, x0 + 25.0 + ((k * 73 + ci * 31) % 350), z0 + 25.0 + ((k * 109 + cj * 43) % 350), 1.8)
            href = det_pick(f"hill:{ci}_{cj}:{k}", hill_refs)
            try_place(
                placements, grid, meta, hf, href, rx, rz, (k * 37) % 360, 0.95, None,
                "new", f"Aravalli foothill scrub and boulder outcrop in c{ci}_{cj}"
            )

    veh_refs = [
        "vehicles.auto.cng.closed.a",
        "vehicles.moto.splendor.a",
        "vehicles.car.hatch.modern.a",
        "vehicles.erickshaw.modern.a",
        "market.cart.chai.tapri.a",
        "market.cart.chaat.golgappa.a",
        "market.cart.bangle.a",
        "market.cart.coconut.a",
    ]
    sl_pts = base.get("sl", [])
    for s_idx, pt in enumerate(sl_pts[::4]):
        vx = x0 + pt[0] / 100.0 + 2.5
        vz = z0 + pt[1] / 100.0 + 2.5
        vref = det_pick(f"veh:{ci}_{cj}:{s_idx}", veh_refs)
        try_place(
            placements, grid, meta, hf, vref, vx, vz, (s_idx * 55) % 360, 1.0, None,
            "new", f"Street-side vehicle or vendor cart along c{ci}_{cj} road corridor"
        )


def main():
    hf = Heightfield(ROOT / "public/world/heightmap.bin")
    meta = load_catalog_meta()
    OUT_CHUNKS_DIR.mkdir(parents=True, exist_ok=True)

    # ONE shared SpatialGrid across all 9 chunks prevents cross-chunk G3a overlaps!
    grid = SpatialGrid(cell=20.0)
    chunk_data = {}

    for ci, cj in CHUNKS:
        cname = f"c{ci}_{cj}"
        with gzip.open(BASE_CHUNKS_DIR / f"{cname}.json.gz", "rt", encoding="utf-8") as f:
            base = json.load(f)
        chunk_data[(ci, cj)] = {
            "cname": cname,
            "base": base,
            "placements": [],
            "road_lights": [],
            "retaining": [],
            "b_cov": 0,
            "b_all": 0,
        }

    # Pass 1: Hero ensembles
    for ci, cj in CHUNKS:
        d = chunk_data[(ci, cj)]
        place_hero_ensembles(ci, cj, hf, d["placements"], grid, meta)

    # Pass 2: Roads (before buildings)
    for ci, cj in CHUNKS:
        d = chunk_data[(ci, cj)]
        d["road_lights"] = place_roads(ci, cj, d["base"], hf, d["placements"], grid, meta)

    # Pass 3: Buildings (before streetlights & props so coverage >= 93%)
    for ci, cj in CHUNKS:
        d = chunk_data[(ci, cj)]
        d["b_cov"], d["b_all"], d["retaining"] = place_buildings(ci, cj, d["base"], hf, d["placements"], grid, meta)

    # Pass 4: Streetlights & Retaining Walls
    for ci, cj in CHUNKS:
        d = chunk_data[(ci, cj)]
        place_road_lights(ci, cj, d["road_lights"], hf, d["placements"], grid, meta)
        place_retaining_walls(ci, cj, d["retaining"], hf, d["placements"], grid, meta)

    # Pass 5: Vegetation & Street Life Props
    for ci, cj in CHUNKS:
        d = chunk_data[(ci, cj)]
        place_vegetation_and_props(ci, cj, d["base"], hf, d["placements"], grid, meta)

    total_placements = 0
    total_b_cov = 0
    total_b_all = 0
    for ci, cj in CHUNKS:
        d = chunk_data[(ci, cj)]
        cname = d["cname"]
        out_data = {
            "v": 1,
            "chunk": cname,
            "placements": d["placements"],
        }
        (OUT_CHUNKS_DIR / f"{cname}.json").write_text(json.dumps(out_data, indent=2) + "\n")
        total_placements += len(d["placements"])
        total_b_cov += d["b_cov"]
        total_b_all += d["b_all"]
        pct = (100.0 * d["b_cov"] / d["b_all"]) if d["b_all"] else 100.0
        print(f"Built {cname}: {len(d['placements'])} placements, buildings {d['b_cov']}/{d['b_all']} ({pct:.1f}%)")

    print(f"TOTAL z17: {total_placements} placements, buildings {total_b_cov}/{total_b_all}")


if __name__ == "__main__":
    main()
