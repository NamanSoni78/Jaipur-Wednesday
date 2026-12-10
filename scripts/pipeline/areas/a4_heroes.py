#!/usr/bin/env python3
"""a4_heroes.py — W4 hero landmarks for area a4.

1. Gaitor Ki Chhatriyan: terraced marble platform injected as chunk-data
   plinth records (weathered_white, cr:1) + 6 white-marble chhatri GLBs.
2. Govind Dev Ji: Nagara shikhara hero GLB rising behind the (data-upgraded)
   red sandstone hall.

Writes:
  public/world/heroes/a4_gaitor_*.glb, a4_govind_shikhara.glb
  public/world/heroes/a4.json          (placement manifest, explicit y)
  patches chunks c10_8 + c11_8         (platform records, w4-marked)

Idempotent: strips previous w4-marked records before injecting; platform
generics overlapping the site are suppressed (never hx/up records).

Run AFTER 07_area_overrides.py --area a4. Deterministic.
"""
from __future__ import annotations

import gzip
import json
import math
import os
import struct

import a4_glb
from a4_glb import Part, lathe, prism, regular_poly, cylinder, sphere, write_glb

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
HEROES = os.path.join(ROOT, "public", "world", "heroes")
HM = os.path.join(ROOT, "public", "world", "heightmap.bin")
RES, WORLD = 1024, 8000.0

_hm = struct.unpack(f"<{RES*RES}H", open(HM, "rb").read())


def height_at(x, z):
    """Bilinear sampler — mirrors chunkWorker.js heightAt exactly."""
    fx = min(max((x + WORLD / 2) / WORLD * (RES - 1), 0), RES - 1.0001)
    fz = min(max((z + WORLD / 2) / WORLD * (RES - 1), 0), RES - 1.0001)
    cx, cz = int(fx), int(fz)
    tx, tz = fx - cx, fz - cz
    i = cz * RES + cx
    a, b = _hm[i], _hm[i + 1]
    c, d = _hm[i + RES], _hm[i + RES + 1]
    top = a + (b - a) * tx
    bot = c + (d - c) * tx
    return (top + (bot - top) * tz) / 100.0


MAT_MARBLE = {"name": "marble_white", "baseColor": [0.925, 0.914, 0.878, 1.0],
              "roughness": 0.5, "metallic": 0.0}
MAT_MARBLE_DARK = {"name": "marble_shadow", "baseColor": [0.855, 0.845, 0.810, 1.0],
                   "roughness": 0.62, "metallic": 0.0}
MAT_GOLD = {"name": "kalash_gold", "baseColor": [1.0, 0.80, 0.38, 1.0],
            "roughness": 0.32, "metallic": 0.85}


# ------------------------------------------------------------ chhatri mesh

def build_chhatri(two_storey=False, bulge=1.0, col_h=2.5, plinth_r=2.7,
                  col_r=1.85, seg_col=24, seg_dome=64):
    """Marble chhatri pavilion. Heights are absolute meters from GLB y=0."""
    marble = Part(0)
    dark = Part(1)
    # plinth steps
    prism(dark, regular_poly(plinth_r, 8, math.pi / 8), 0.0, 0.35, cap_bottom=True)
    prism(dark, regular_poly(plinth_r * 0.83, 8, math.pi / 8), 0.35, 0.65)
    # 8 columns with base collars, shaft, neck ring and capital
    y_col0 = 0.65
    for k in range(8):
        a = 2.0 * math.pi * k / 8
        cx, cz = col_r * math.cos(a), col_r * math.sin(a)
        cylinder(dark, 0.26, 0.23, y_col0, y_col0 + 0.18, seg_col)
        cylinder(dark, 0.23, 0.185, y_col0 + 0.18, y_col0 + 0.24, seg_col)
        cylinder(marble, 0.165, 0.14, y_col0 + 0.24, y_col0 + 0.24 + col_h, seg_col)
        cylinder(marble, 0.155, 0.175, y_col0 + 0.24 + col_h * 0.5,
                 y_col0 + 0.24 + col_h * 0.56, seg_col)  # mid neck ring
        cylinder(dark, 0.19, 0.24, y_col0 + 0.24 + col_h, y_col0 + 0.24 + col_h + 0.12, seg_col)
        cylinder(dark, 0.24, 0.28, y_col0 + 0.24 + col_h + 0.12,
                 y_col0 + 0.24 + col_h + 0.2, seg_col)
    y_ent = y_col0 + 0.24 + col_h + 0.2
    # entablature + bracketed cornice
    prism(dark, regular_poly(col_r + 0.45, 8, math.pi / 8), y_ent, y_ent + 0.3)
    prism(dark, regular_poly(col_r + 0.68, 8, math.pi / 8), y_ent + 0.3, y_ent + 0.42)
    # drum + bulbous dome (denser profile: ribbed read at game distance)
    y_d = y_ent + 0.42
    r_d = (col_r + 0.45) * 0.74
    cylinder(marble, r_d * 1.02, r_d, y_d, y_d + 0.35, seg_dome)
    y_dome = y_d + 0.35
    dome_h = 1.95 * bulge
    fr = [0.00, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.78, 0.85,
          0.90, 0.94, 0.97, 0.99, 1.0]
    rv = [1.00, 1.065, 1.105, 1.125, 1.125, 1.105, 1.065, 1.005, 0.93,
          0.845, 0.75, 0.625, 0.48, 0.30, 0.0]
    prof = [(r_d * rv[i], y_dome + fr[i] * dome_h) for i in range(len(fr))]
    lathe(marble, prof, seg_dome)
    y_fin = y_dome + 1.04 * dome_h
    if not two_storey:
        sphere(dark, 0.14, y_fin + 0.12, 12, 6)
        lathe(dark, [(0.11, y_fin + 0.2), (0.0, y_fin + 0.62)], 10)
        return [marble, dark]
    # --- second storey (great chhatri) ---
    y2 = y_fin + 0.05
    prism(dark, regular_poly(1.55, 8, math.pi / 8), y2, y2 + 0.22)
    yc = y2 + 0.22
    col_r2, col_h2 = 1.05, 1.55
    for k in range(8):
        a = 2.0 * math.pi * k / 8
        cx, cz = col_r2 * math.cos(a), col_r2 * math.sin(a)
        cylinder(dark, 0.15, 0.12, yc, yc + 0.1, seg_col)
        cylinder(marble, 0.12, 0.10, yc + 0.1, yc + col_h2, seg_col)
        cylinder(dark, 0.14, 0.18, yc + col_h2, yc + col_h2 + 0.12, seg_col)
    y_e2 = yc + col_h2 + 0.12
    prism(dark, regular_poly(col_r2 + 0.34, 8, math.pi / 8), y_e2, y_e2 + 0.22)
    prism(dark, regular_poly(col_r2 + 0.5, 8, math.pi / 8), y_e2 + 0.22, y_e2 + 0.31)
    y_dd = y_e2 + 0.31
    r2 = (col_r2 + 0.34) * 0.78
    cylinder(marble, r2 * 1.02, r2, y_dd, y_dd + 0.24, seg_dome)
    h2 = 1.15
    prof2 = [
        (r2, y_dd + 0.24), (r2 * 1.08, y_dd + 0.24 + 0.22 * h2),
        (r2 * 1.12, y_dd + 0.24 + 0.42 * h2), (r2 * 1.02, y_dd + 0.24 + 0.62 * h2),
        (r2 * 0.84, y_dd + 0.24 + 0.78 * h2), (r2 * 0.55, y_dd + 0.24 + 0.90 * h2),
        (r2 * 0.22, y_dd + 0.24 + 0.98 * h2), (0.0, y_dd + 0.24 + 1.0 * h2),
    ]
    lathe(marble, prof2, seg_dome)
    y_f2 = y_dd + 0.24 + h2
    sphere(dark, 0.12, y_f2 + 0.1, 12, 6)
    lathe(dark, [(0.09, y_f2 + 0.17), (0.0, y_f2 + 0.55)], 10)
    return [marble, dark]


# ------------------------------------------------------------ shikhara mesh

def build_shikhara():
    """Nagara-style white shikhara, ~21.9 m, golden kalash finial."""
    marble = Part(0)
    dark = Part(1)
    gold = Part(2)
    seg = 28
    # plinth steps (square reads: 4-fold symmetric 16-gon)
    prism(dark, regular_poly(2.65, 16), 0.0, 0.5, cap_bottom=True)
    prism(dark, regular_poly(2.35, 16), 0.5, 0.95)
    # body: curvilinear taper with course ridges
    y0, H_body = 0.95, 18.0
    r_base = 2.28
    prof = [(2.35, y0)]
    n_rings = 22
    for i in range(1, n_rings + 1):
        t = i / n_rings
        y = y0 + H_body * t
        # concave shikhara silhouette
        r = r_base * (1.0 - t) ** 1.28 + 0.52 * t ** 2.2
        # slight course ridge on alternate rings
        if i % 2 == 0:
            r += 0.035
        prof.append((r, y))
    # neck
    prof += [(0.5, y0 + H_body + 0.35), (0.48, y0 + H_body + 0.75)]
    lathe(marble, prof, seg)
    # amalaka (ridged orbicular disc — shallow ridges so smooth normals stay outward)
    ya = y0 + H_body + 0.75
    prof_am = [
        (0.48, ya), (1.02, ya + 0.10), (0.96, ya + 0.20), (1.02, ya + 0.30),
        (0.95, ya + 0.40), (0.46, ya + 0.50), (0.30, ya + 0.62),
    ]
    lathe(marble, prof_am, 24)
    # kalash (gold pot + spike)
    yk = ya + 0.62
    sphere(gold, 0.34, yk + 0.30, 16, 8, squash_y=1.15)
    lathe(gold, [(0.16, yk + 0.62), (0.0, yk + 1.45)], 12)
    sphere(gold, 0.10, yk + 1.52, 10, 5)
    return [marble, dark, gold]


# ------------------------------------------------------------ chunk patch

def load(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))


def centroid(b, x0, z0):
    n = len(b["p"]) // 2
    return (x0 + sum(b["p"][0::2]) / n / 100.0,
            z0 + sum(b["p"][1::2]) / n / 100.0)


# platform definitions: each rect is FULLY inside one chunk (no negative
# local coords -> 05_validate stays clean). The main enclosure is two
# terraces (the gorge floor drops ~1.5 m west->east; each terrace follows
# its own min-corner base so tops read as stepped terraces, not a buried slab).
# (name, chunk, x0w, z0w, x1w, z1w, h_cm)  world meters
PLATFORMS = [
    ("gaitor-terrace-main-w", "c10_8", 372.0, -448.0, 400.0, -404.0, 150),
    ("gaitor-terrace-main-e", "c11_8", 400.0, -448.0, 428.0, -404.0, 150),
    ("gaitor-terrace-north-w", "c10_8", 382.0, -462.0, 400.0, -440.0, 110),
    ("gaitor-terrace-north-e", "c11_8", 400.0, -462.0, 418.0, -440.0, 110),
]

# world rects used for generic-overlap suppression (union of the above)
SUPPRESS_RECTS = [
    (372.0, -448.0, 428.0, -404.0),
    (382.0, -462.0, 418.0, -440.0),
]

CHUNK_ORIGINS = {  # cid -> (x0, z0) world
    "c10_8": (0.0, -800.0),
    "c11_8": (400.0, -800.0),
}


def rect_record(platform):
    """One chunk-local platform record; top = own min-corner base + h."""
    name, cid, x0w, z0w, x1w, z1w, h_cm = platform
    ox, oz = CHUNK_ORIGINS[cid]
    corners = [(x0w, z0w), (x1w, z0w), (x1w, z1w), (x0w, z1w)]
    base = min(height_at(x, z) for (x, z) in corners) - 0.4
    top = base + h_cm / 100.0
    p = [int(round((x0w - ox) * 100)), int(round((z0w - oz) * 100)),
         int(round((x1w - ox) * 100)), int(round((z0w - oz) * 100)),
         int(round((x1w - ox) * 100)), int(round((z1w - oz) * 100)),
         int(round((x0w - ox) * 100)), int(round((z1w - oz) * 100))]
    rec = {
        "p": p, "h": h_cm, "f": 1, "r": 6,
        "c": [237, 232, 220], "rc": [222, 216, 204],
        "t": "weathered_white", "rt": "sandstone_slab", "cr": 1,
        "nm": "Gaitor Enclosure Terrace",
        "w4p": 1, "up": 1,
    }
    return cid, rec, top


def patch_chunks():
    """Strip old w4p platform records, suppress platform overlaps, inject."""
    summary = {"stripped": 0, "suppressed_overlap": 0, "injected": 0, "tops": {}}
    want = {cid: [] for cid in CHUNK_ORIGINS}
    for pf in PLATFORMS:
        cid, rec, top = rect_record(pf)
        want[cid].append(rec)
        summary["tops"][pf[0]] = round(top, 2)
    for cid, origin in CHUNK_ORIGINS.items():
        ox, oz = origin
        ch = load(cid)
        bs = ch.get("b", [])
        keep = [b for b in bs if not b.get("w4p")]
        summary["stripped"] += len(bs) - len(keep)
        # suppress generics whose centroid falls inside a platform rect (+2 m)
        final = []
        for b in keep:
            if b.get("hx") or b.get("up"):
                final.append(b)
                continue
            cx, cz = centroid(b, ox, oz)
            inside = False
            for (x0w, z0w, x1w, z1w) in SUPPRESS_RECTS:
                if x0w - 2 <= cx <= x1w + 2 and z0w - 2 <= cz <= z1w + 2:
                    inside = True
                    break
            if inside:
                summary["suppressed_overlap"] += 1
                continue
            final.append(b)
        final.extend(want[cid])
        summary["injected"] += len(want[cid])
        ch["b"] = final
        save(cid, ch)
    return summary


# ------------------------------------------------------------ driver

def main():
    os.makedirs(HEROES, exist_ok=True)
    built = []

    # Gaitor chhatri variants (mission: 4-6 marble chhatris, 5-8k tris each)
    built.append(write_glb(os.path.join(HEROES, "a4_gaitor_big.glb"),
                           build_chhatri(two_storey=True, col_h=3.1, plinth_r=3.05,
                                         col_r=2.05, bulge=0.92),
                           [MAT_MARBLE, MAT_MARBLE_DARK]))
    built.append(write_glb(os.path.join(HEROES, "a4_gaitor_chhatri_a.glb"),
                           build_chhatri(bulge=1.06, col_h=2.6),
                           [MAT_MARBLE, MAT_MARBLE_DARK]))
    built.append(write_glb(os.path.join(HEROES, "a4_gaitor_chhatri_b.glb"),
                           build_chhatri(bulge=0.94, col_h=2.4, plinth_r=2.55),
                           [MAT_MARBLE, MAT_MARBLE_DARK]))
    built.append(write_glb(os.path.join(HEROES, "a4_gaitor_chhatri_c.glb"),
                           build_chhatri(bulge=1.12, col_h=2.2, plinth_r=2.4,
                                         col_r=1.65),
                           [MAT_MARBLE, MAT_MARBLE_DARK]))
    built.append(write_glb(os.path.join(HEROES, "a4_gaitor_chhatri_d.glb"),
                           build_chhatri(bulge=1.0, col_h=2.8, plinth_r=2.85),
                           [MAT_MARBLE, MAT_MARBLE_DARK]))
    built.append(write_glb(os.path.join(HEROES, "a4_gaitor_chhatri_e.glb"),
                           build_chhatri(bulge=0.9, col_h=2.0, plinth_r=2.2,
                                         col_r=1.5),
                           [MAT_MARBLE, MAT_MARBLE_DARK]))
    # Govind Dev Ji shikhara
    built.append(write_glb(os.path.join(HEROES, "a4_govind_shikhara.glb"),
                           build_shikhara(),
                           [MAT_MARBLE, MAT_MARBLE_DARK, MAT_GOLD]))
    for b in built:
        print(f"  GLB {os.path.basename(b['path'])}: {b['tris']} tris, {b['bytes']} bytes")

    # platform injection
    summary = patch_chunks()
    print(f"  platforms: stripped={summary['stripped']} "
          f"suppressed_overlap={summary['suppressed_overlap']} "
          f"injected={summary['injected']} tops={summary['tops']}")

    tops = summary["tops"]
    t_main_w = tops["gaitor-terrace-main-w"]
    t_main_e = tops["gaitor-terrace-main-e"]
    t_north_w = tops["gaitor-terrace-north-w"]

    def item(name, file, x, z, y, ry=0.0, s=1.0):
        return {"name": name, "file": file, "x": round(x, 1), "z": round(z, 1),
                "y": round(y, 2), "ry": round(ry, 3), "s": s}

    items = [
        # Gaitor chhatri garden — each GLB sits fully on its own terrace half
        item("Gaitor Great Chhatri", "a4_gaitor_big.glb", 403.5, -428.0,
             t_main_e - 0.06, 0.26, 1.0),
        item("Gaitor Chhatri A", "a4_gaitor_chhatri_a.glb", 386.0, -436.0,
             t_main_w - 0.06, 1.12, 0.92),
        item("Gaitor Chhatri B", "a4_gaitor_chhatri_b.glb", 417.0, -439.0,
             t_main_e - 0.06, 2.21, 0.85),
        item("Gaitor Chhatri C", "a4_gaitor_chhatri_c.glb", 410.0, -414.0,
             t_main_e - 0.06, 0.68, 0.88),
        item("Gaitor Chhatri E", "a4_gaitor_chhatri_e.glb", 390.0, -418.0,
             t_main_w - 0.06, 2.82, 0.78),
        item("Gaitor Chhatri D", "a4_gaitor_chhatri_d.glb", 397.0, -452.0,
             t_north_w - 0.06, 1.57, 0.95),
        # Govind Dev Ji shikhara rises behind the hall's west end
        item("Govind Dev Ji Shikhara", "a4_govind_shikhara.glb", 872.0, 1057.0,
             height_at(872.0, 1057.0) - 0.12, 0.0, 1.0),
    ]
    manifest = {"v": 1, "items": items}
    with open(os.path.join(HEROES, "a4.json"), "w") as fh:
        json.dump(manifest, fh, indent=1)
    print(f"  manifest: {len(items)} items -> public/world/heroes/a4.json")
    qa = {"glbs": [{"file": os.path.basename(b['path']), "tris": b["tris"],
                    "bytes": b["bytes"]} for b in built],
          "platforms": summary}
    with open(os.path.join(ROOT, "research", "qa", "areas", "a4-heroes.json"), "w") as fh:
        json.dump(qa, fh, indent=1)


if __name__ == "__main__":
    main()
