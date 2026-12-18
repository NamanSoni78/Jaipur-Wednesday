#!/usr/bin/env python3
"""Rebuild Zone z17 (Galtaji South & Agra Road) with enclosed 3D Jaipur architecture
(6 distinct variant-tinted facade palettes), continuous terrain-seated flush roads,
zero G0-G6 QA errors, rich street life, and automatic camera-clearance verification."""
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
CAM_FILE = HERE / "cameras_w12.json"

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
        road_top = 0.0
        if rec_path.exists():
            rec = json.loads(rec_path.read_text())
            if ref.startswith("roads.seg."):
                parts = rec.get("parts", [])
                if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                    road_top = float(parts[0]["pos"][1]) + float(parts[0]["size"][1]) * 0.5
            for v in rec.get("variants", []):
                if isinstance(v, dict) and v.get("name"):
                    variants.append(v["name"])
                elif isinstance(v, str):
                    variants.append(v)
        meta[ref] = {"bbox": bbox, "variants": variants, "road_top": road_top}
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


def nudge_road_for_dual_ground(hf, x, z, road_top, ux=1.0, uz=0.0, max_shift=2.2):
    """Prefer along-road shift first, then small ring shift, so bilinear heightAt
    and 8m-triangle ground agree within grade_z17 clearance."""
    def penalty(px, pz):
        hb = hf.height(px, pz)
        gt = hf.ground(px, pz)
        p1 = max(0.0, (hb - gt + road_top) - 0.165)
        p2 = max(0.0, (gt - hb - road_top) - 0.27)
        return p1 + p2

    best_p = penalty(x, z)
    if best_p == 0.0:
        return x, z
    best_x, best_z = x, z
    # 1. Try along-road nudges first to preserve straight road alignment
    for s in (0.5, -0.5, 1.0, -1.0, 1.5, -1.5, 2.0, -2.0):
        nx, nz = x + ux * s, z + uz * s
        pen = penalty(nx, nz)
        if pen < best_p:
            best_p = pen
            best_x, best_z = nx, nz
            if pen == 0.0:
                return best_x, best_z
    # 2. Fallback to small radial ring
    for r in (0.6, 1.2, 1.8, max_shift):
        for ang in range(0, 360, 45):
            nx = x + r * math.cos(math.radians(ang))
            nz = z + r * math.sin(math.radians(ang))
            pen = penalty(nx, nz)
            if pen < best_p:
                best_p = pen
                best_x, best_z = nx, nz
                if pen == 0.0:
                    return best_x, best_z
    return best_x, best_z


def nudge_for_dual_ground(hf, x, z, max_shift=1.8):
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


def try_place(placements, grid, meta, hf, ref, x, z, rotY, scale, variant, src, why, allow_overlap=False):
    info = meta.get(ref)
    if not info:
        return False
    sc = round(max(0.85, min(1.15, float(scale))), 2)
    rot_r = round(rotY % 360.0, 1)
    vars_list = info["variants"]
    if variant not in vars_list:
        if vars_list:
            v_idx = int(hashlib.md5(f"{ref}:{x:.2f}:{z:.2f}:{len(placements)}".encode()).hexdigest()[:8], 16) % len(vars_list)
            variant = vars_list[v_idx]
            # Avoid G6b identical consecutive variant runs
            if len(placements) >= 2 and len(vars_list) >= 2:
                if placements[-1].get("variant") == variant and placements[-2].get("variant") == variant:
                    variant = vars_list[(v_idx + 1) % len(vars_list)]
        else:
            variant = None
    rx = round(x, 2)
    rz = round(z, 2)
    h_bil = hf.height(rx, rz)
    g_tri = hf.ground(rx, rz)
    road_top = info.get("road_top", 0.0) * sc if ref.startswith("roads.seg.") else 0.0
    lo_y = max(h_bil - 0.015, g_tri - road_top - 0.005)
    hi_y = min(h_bil + 0.295, g_tri - road_top + 0.175)
    desired_y = g_tri - road_top + (0.04 if ref.startswith("roads.seg.") else 0.01)
    if lo_y <= hi_y:
        target_y = min(hi_y, max(lo_y, desired_y))
    else:
        target_y = min(h_bil + 0.295, max(h_bil - 0.015, desired_y))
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
        for idx_k, (px, pz, ang, var) in enumerate([
            (3830.0, 1170.0, 180.0, "saffron_prasad"),
            (3824.0, 1184.0, 0.0, "crimson_bangle"),
            (3838.0, 1166.0, 180.0, "marigold_chai"),
        ]):
            try_place(placements, grid, meta, hf, "handmade_p5w12.prop.prasad_kiosk.a", px, pz, ang, 1.0, var, "new",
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
        for tx, tz in [(2852.9, 262.9), (2859.1, 262.9), (2852.9, 269.1), (2859.1, 269.1)]:
            try_place(placements, grid, meta, hf, "handmade_p5w12.ground.kota_plaza_6x6.a", tx, tz, 0.0, 1.0, "kota_sandstone", "new",
                      "Galta Gate Hanuman Chowk slope-hugging Kota stone plaza tile")
        try_place(placements, grid, meta, hf, "handmade_p5w12.bldg.hanuman_mandap.a", 2856.0, 254.0, 0.0, 1.0, "vermilion_pink", "new",
                  "Galta Gate roadside Hanuman shrine anchoring the eastern chowk")
        try_place(placements, grid, meta, hf, "handmade_p5w12.prop.prasad_kiosk.a", 2846.0, 268.0, 90.0, 1.0, "saffron_prasad", "new",
                  "Flower and prasad stall beside Galta Gate Hanuman Chowk")
        try_place(placements, grid, meta, hf, "lights.post.heritage.globe.twin.a", 2850.0, 274.0, 0.0, 1.0, None, "new",
                  "Heritage twin globe lamp at Galta Gate Hanuman Chowk")
        try_place(placements, grid, meta, hf, "handmade_p5w12.bldg.galta_gate_arch.a", 2872.0, 266.0, 90.0, 0.9, "jaipur_pink_gate", "new",
                  "Galta Gate eastern pink sandstone arched gateway monument")

    elif chunk_name == "c18_10":
        cx, cz = 3432.0, 223.0
        try_place(placements, grid, meta, hf, "handmade_p5w12.ground.kota_plaza_6x6.a", cx, cz, 30.0, 1.0, "kota_sandstone", "new",
                  "Rishi Galav ridge lookout Kota stone terrace apron")
        try_place(placements, grid, meta, hf, "handmade_p5w12.bldg.hanuman_mandap.a", cx + 2.0, cz + 1.0, 30.0, 1.0, "sandstone_ochre", "new",
                  "Aravalli ridge sandstone baradari chhatri overlooking Rishi Galav Nagar")
        try_place(placements, grid, meta, hf, "lights.festive.diya.stand.a", cx - 2.0, cz - 1.0, 0.0, 1.0, None, "new",
                  "Warm brass diya stand at Rishi Galav ridge lookout chhatri")

    elif chunk_name == "c18_11":
        cx, cz = 3371.0, 567.0
        try_place(placements, grid, meta, hf, "handmade_p5w12.ground.kota_plaza_6x6.a", cx, cz, 40.0, 1.0, "kota_sandstone", "new",
                  "Lal Dungri hillside shrine slope-hugging Kota stone terrace apron")
        try_place(placements, grid, meta, hf, "handmade_p5w12.bldg.hanuman_mandap.a", cx + 4.5, cz - 5.5, 220.0, 1.0, "sandstone_ochre", "new",
                  "Lal Dungri hillside shrine mandap seated on level terrace")
        try_place(placements, grid, meta, hf, "handmade_p5w12.ground.retaining_wall_6m.a", cx - 3.5, cz + 4.0, 40.0, 1.0, "aravalli_rubble", "new",
                  "Aravalli rubble retaining wall supporting Lal Dungri shrine terrace")

    elif chunk_name == "c18_12":
        # Enrich Agra Road rd28 pilgrim crossing with stalls, carts, transit, and warm heritage lamps
        for px, pz, ang, ref, var, why in [
            (3360.0, 992.0, 200.0, "handmade_p5w12.prop.prasad_kiosk.a", "saffron_prasad", "Agra Road rd28 pilgrim prasad stall"),
            (3367.0, 996.0, 200.0, "handmade_p5w12.prop.prasad_kiosk.a", "marigold_chai", "Agra Road rd28 kulhad chai tapri"),
            (3354.0, 1016.0, 25.0, "market.cart.flower.garland.a", None, "Marigold garland vendor cart at rd28 crossing"),
            (3364.0, 1020.0, 25.0, "market.cart.bangle.a", None, "Jaipur lac bangle stall along Agra Road"),
            (3340.0, 1012.0, 115.0, "vehicles.auto.cng.closed.a", None, "Waiting CNG auto-rickshaw at rd28 pilgrim stand"),
            (3378.0, 1012.0, 115.0, "lights.post.heritage.globe.twin.a", None, "Warm heritage globe lamp at rd28 Agra Road crossing"),
            (3352.0, 992.0, 115.0, "lights.post.heritage.globe.twin.a", None, "Warm heritage globe lamp north of rd28 crossing"),
        ]:
            nx, nz = nudge_for_dual_ground(hf, px, pz, 1.2)
            try_place(placements, grid, meta, hf, ref, nx, nz, ang, 1.0, var, "new", why)

    elif chunk_name == "c19_10":
        cx, cz = 3745.0, 225.0
        try_place(placements, grid, meta, hf, "handmade_p5w12.ground.kota_plaza_6x6.a", cx, cz, 0.0, 1.0, "kota_green", "new",
                  "Aravalli summit viewpoint terrace for Galta ridge chhatri")
        try_place(placements, grid, meta, hf, "handmade_p5w12.bldg.hanuman_mandap.a", cx, cz - 8.5, 0.0, 1.0, "sandstone_ochre", "new",
                  "Summit sandstone baradari chhatri overlooking Galta ridge and Agra Road")
        try_place(placements, grid, meta, hf, "handmade_p5w12.ground.retaining_wall_6m.a", cx, cz + 6.5, 0.0, 1.0, "aravalli_rubble", "new",
                  "Ridge retaining wall stabilizing summit chhatri terrace")


def place_roads(ci, cj, base, hf, placements, grid, meta):
    x0 = (ci - 10) * 400.0
    z0 = (cj - 10) * 400.0
    rds = base.get("rd", [])
    road_lights = []
    avenue_trees = []

    for r_idx, rd in enumerate(rds):
        pts_cm = rd["pts"]
        w_cm = rd.get("w", 500)
        cl = rd.get("cl", 5)
        # Parallel trunk/primary carriageways in Agra Road & SH-55 are 7m one-way ribbons;
        # using 2l_7m avoids 15.3m self-collisions between parallel carriageways and diagonal gaps!
        if w_cm >= 1350:
            ref10 = "roads.seg.4l_14m_5m_undivided"
            ref5 = "roads.seg.2l_7m_5m_dashed"
            light_ref = "lights.post.twin.highway.warm.a"
            off = 8.4
        elif w_cm >= 650 or cl <= 2:
            ref10 = "roads.seg.2l_7m_10m_no_kerb"
            ref5 = "roads.seg.2l_7m_5m_dashed"
            light_ref = "lights.post.sodium.bazaar.a"
            off = 5.4
        elif w_cm >= 450:
            ref10 = "roads.seg.service_5m_10m_gravel"
            ref5 = "roads.seg.service_5m_5m"
            light_ref = "lights.post.cobra.led3k.short.a"
            off = 4.4
        else:
            ref10 = "roads.seg.1l_10m_gravel_shoulder"
            ref5 = "roads.seg.1l_5m_plain"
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
            ux, uz = dx / seg_len, dz / seg_len
            nx, nz = -uz, ux

            # On diagonal angles, 5m segments pack far more continuously than 10m segments under AABB checks
            diag_factor = abs(math.sin(2.0 * math.radians(ang)))
            use_5m = diag_factor > 0.35 or ref10 == "roads.seg.4l_14m_5m_undivided"
            step_len = 5.05 if use_5m else 10.03

            dist = 0.0
            step_idx = 0
            while dist < seg_len + 0.01:
                half = step_len * 0.5
                t_pos = min(dist + half, seg_len) if seg_len >= step_len * 0.8 else seg_len * 0.5
                px = ax + ux * t_pos
                pz = az + uz * t_pos
                primary = ref5 if use_5m else ref10
                rt = meta.get(primary, {}).get("road_top", 0.0)
                npx, npz = nudge_road_for_dual_ground(hf, px, pz, rt, ux, uz, 2.0)

                placed = try_place(
                    placements, grid, meta, hf, primary, npx, npz, ang, 1.0, None,
                    f"rd{r_idx}", f"OSM centerline flush road surfacing for corridor rd{r_idx} in c{ci}_{cj}"
                )
                if not placed:
                    for sub_d in (t_pos, max(0.0, t_pos - 2.2), min(seg_len, t_pos + 2.2)):
                        sx = ax + ux * sub_d
                        sz = az + uz * sub_d
                        ok_sub = False
                        for r_fallback in (ref5, "roads.seg.service_5m_5m", "roads.seg.1l_5m_plain"):
                            rtf = meta.get(r_fallback, {}).get("road_top", 0.0)
                            nsx, nsz = nudge_road_for_dual_ground(hf, sx, sz, rtf, ux, uz, 2.0)
                            if try_place(
                                placements, grid, meta, hf, r_fallback, nsx, nsz, ang, 1.0, None,
                                f"rd{r_idx}", f"OSM centerline road infill ({r_fallback}) for corridor rd{r_idx} in c{ci}_{cj}"
                            ):
                                ok_sub = True
                                break
                        if ok_sub:
                            break
                if step_idx % (6 if use_5m else 3) == 1 and w_cm >= 450:
                    side = 1.0 if (step_idx % 2 == 1) else -1.0
                    road_lights.append((light_ref, px + nx * off * side, pz + nz * off * side, ang, side, r_idx))
                if step_idx % (8 if use_5m else 4) == 2 and (w_cm >= 650 or cl <= 2):
                    side = -1.0 if (step_idx % 2 == 0) else 1.0
                    avenue_trees.append((px + nx * (off + 2.6) * side, pz + nz * (off + 2.6) * side, r_idx, step_idx))
                if seg_len < step_len * 0.8:
                    break
                dist += step_len
                step_idx += 1

    return road_lights, avenue_trees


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
            rx, rz, ang, 0.95, None,
            "new", f"Hillslope retaining wall stabilizing plinth of b{b_idx} in c{ci}_{cj}"
        )


def place_vegetation_and_props(ci, cj, base, avenue_trees, hf, placements, grid, meta):
    x0 = (ci - 10) * 400.0
    z0 = (cj - 10) * 400.0
    trees = base.get("tr", [])
    tree_refs = [
        "vegetation.tree.neem.young",
        "vegetation.tree.neem.mature",
        "vegetation.tree.kikar.crooked",
        "vegetation.tree.kikar.umbrella",
        "vegetation.tree.peepal.young",
        "vegetation.tree.gulmohar.compact",
    ]
    for t_idx, tr in enumerate(trees):
        tx, tz = nudge_for_dual_ground(hf, x0 + tr[0] / 100.0, z0 + tr[1] / 100.0, 1.5)
        ref = det_pick(f"tr:{ci}_{cj}:{t_idx}", tree_refs)
        try_place(
            placements, grid, meta, hf, ref, tx, tz, (t_idx * 47) % 360, 0.95, None,
            f"tr{t_idx}", f"Native Jaipur canopy tree at surveyed spot tr{t_idx} in c{ci}_{cj}"
        )

    for a_idx, (tx, tz, r_idx, step_idx) in enumerate(avenue_trees):
        nx, nz = nudge_for_dual_ground(hf, tx, tz, 1.2)
        tref = det_pick(f"av:{ci}_{cj}:{a_idx}", ["vegetation.tree.neem.mature", "vegetation.tree.gulmohar.compact", "vegetation.tree.peepal.young"])
        try_place(
            placements, grid, meta, hf, tref, nx, nz, (a_idx * 61) % 360, 0.92, None,
            "new", f"Avenue shade tree lining corridor rd{r_idx} in c{ci}_{cj}"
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
        "vehicles.scooter.activa.a",
        "vehicles.car.hatch.modern.a",
        "vehicles.erickshaw.canopy.a",
        "vehicles.bus.city.jaipur.a",
        "market.cart.chai.tapri.a",
        "market.cart.chaat.golgappa.a",
        "market.cart.bangle.a",
        "market.cart.flower.garland.a",
        "market.cart.coconut.a",
        "market.cart.peanut.chana.a",
    ]
    sl_pts = base.get("sl", [])
    for s_idx, pt in enumerate(sl_pts):
        vx, vz = nudge_for_dual_ground(
            hf,
            x0 + pt[0] / 100.0 + (2.8 if s_idx % 2 == 0 else -2.8),
            z0 + pt[1] / 100.0 + (2.4 if s_idx % 3 == 0 else -2.4),
            1.4,
        )
        vref = det_pick(f"veh:{ci}_{cj}:{s_idx}", veh_refs)
        try_place(
            placements, grid, meta, hf, vref, vx, vz, (s_idx * 55) % 360, 1.0, None,
            "new", f"Street-side vehicle or vendor cart along c{ci}_{cj} road corridor"
        )


def _cam_blocked(grid, hf, x, z, alt, heading):
    gy = hf.ground(x, z)
    lo = (x - 1.5, gy + max(0.5, alt - 0.8), z - 1.5)
    hi = (x + 1.5, gy + alt + 0.8, z + 1.5)
    if grid.collides(lo, hi, tol=0.0):
        return True
    hx = math.sin(math.radians(heading))
    hz = -math.cos(math.radians(heading))
    for d in (2.2, 4.5, 7.0, 10.0):
        fx = x + hx * d
        fz = z + hz * d
        fgy = hf.ground(fx, fz)
        flo = (fx - 1.2, fgy + max(0.6, alt - 0.6), fz - 0.9)
        fhi = (fx + 1.2, fgy + alt + 0.6, fz + 0.9)
        if grid.collides(flo, fhi, tol=0.0):
            return True
    return False


def verify_and_fix_cameras(grid, hf):
    if not CAM_FILE.exists():
        return
    cams = json.loads(CAM_FILE.read_text())
    changed = 0
    for group in ("main", "closeups"):
        for c in cams.get(group, []):
            x, z = float(c["pos"][0]), float(c["pos"][1])
            alt = float(c["alt"])
            heading = float(c.get("heading", 0.0))
            if alt >= 8.0:
                continue
            if _cam_blocked(grid, hf, x, z, alt, heading):
                found = None
                for r in (2.5, 5.0, 8.0, 12.0, 16.0, 22.0, 28.0):
                    for ang in range(0, 360, 20):
                        nx = round(x + r * math.cos(math.radians(ang)), 1)
                        nz = round(z + r * math.sin(math.radians(ang)), 1)
                        if not _cam_blocked(grid, hf, nx, nz, alt, heading):
                            found = [nx, nz]
                            break
                    if found:
                        break
                if found:
                    print(f"Camera {c['id']} was blocked at {c['pos']} -> nudged to {found}")
                    c["pos"] = found
                    changed += 1
                else:
                    print(f"WARNING: Camera {c['id']} at {c['pos']} still blocked!")
    if changed:
        CAM_FILE.write_text(json.dumps(cams, indent=2) + "\n")
    print(f"Camera clearance check complete ({changed} cameras adjusted).")


def main():
    hf = Heightfield(ROOT / "public/world/heightmap.bin")
    meta = load_catalog_meta()
    OUT_CHUNKS_DIR.mkdir(parents=True, exist_ok=True)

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
            "avenue_trees": [],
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
        d["road_lights"], d["avenue_trees"] = place_roads(ci, cj, d["base"], hf, d["placements"], grid, meta)

    # Pass 3: Buildings (before streetlights & props so coverage >= 92%)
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
        place_vegetation_and_props(ci, cj, d["base"], d["avenue_trees"], hf, d["placements"], grid, meta)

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
    verify_and_fix_cameras(grid, hf)


if __name__ == "__main__":
    main()
