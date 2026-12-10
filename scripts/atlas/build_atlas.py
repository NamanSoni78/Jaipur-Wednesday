#!/usr/bin/env python3
"""Build the Jaipur Wednesday texture atlas (public/world/atlas/) per docs/SPEC-TEXTURES.md.

Usage:
  tools/venv-atlas/bin/python scripts/atlas/build_atlas.py           # build + QA
  tools/venv-atlas/bin/python scripts/atlas/build_atlas.py --fast    # skip QA renders

Deterministic: fixed seeds per tile id; re-running produces identical PNG bytes.
Sources: ambientCG (CC0) + Poly Haven (CC0) real PBR + procedural Jaipur facades.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
from PIL import Image

import facades
import materials as M
import qa
import surfaces
from common import ROOT, save_png_u8

ATLAS_DIR = os.path.join(ROOT, "public", "world", "atlas")

MATERIAL_SLOTS = ["plaster", "concrete", "brick", "rock", "metal", "asphalt",
                  "gravel", "dirt", "grass", "leaves", "paving", "sand",
                  "rusted_metal", "shutter"]

FACADE_GRID_PX = 4096
ROOF_GRID_PX = 2048
ROAD_GRID_PX = 1024
GROUND_GRID_PX = 2048

ROOF_TILES = [
    ("gravel_flat", 0, 0, "tile_gravel_flat", "gravel"),
    ("pink_plaster", 1, 0, "tile_pink_plaster_roof", "plaster"),
    ("sandstone_slab", 0, 1, "tile_sandstone_slab", "rock"),
    ("tin_rusted", 1, 1, "tile_tin_rusted", "rusted_metal"),
    ("terracotta_tile", 2, 0, "tile_terracotta_tile", "plaster"),
    ("concrete_stained", 3, 0, "tile_concrete_stained", "concrete"),
]

ROAD_TILES = [
    ("asphalt_plain", 0, 0, "tile_asphalt_plain", "asphalt"),
    ("asphalt_marked", 1, 0, "tile_asphalt_marked", "asphalt"),
    ("concrete_road", 0, 1, "tile_concrete_road", "paving"),
    ("dirt_track", 1, 1, "tile_dirt_track", "dirt"),
]

GROUND_TILES = [
    ("dry_grass", 0, 0, "tile_dry_grass", "grass"),
    ("sand_dirt", 1, 0, "tile_sand_dirt", "sand"),
    ("rock_gravel", 0, 1, "tile_rock_gravel", "gravel"),
    ("forest_floor", 1, 1, "tile_forest_floor", "leaves"),
    ("urban_hardpack", 2, 0, "tile_urban_hardpack", "dirt"),
    ("grass_dry_mix", 3, 0, "tile_grass_dry_mix", "grass"),
]


def load_materials() -> dict:
    mats = {}
    for kind in MATERIAL_SLOTS:
        m = M.material(kind, 512, np.random.RandomState(0), tint=None)
        if m is not None:
            m["source"] = m.get("source", f"procedural:{kind}")
            mats[kind] = m
            print(f"  material {kind:<14} <- {m['source']}")
        else:
            print(f"  material {kind:<14} <- MISSING (will fail if used)")
    return mats


def build_facades(mats) -> dict[str, dict]:
    out = {}
    for tid, _x, _y in facades.FACADE_IDS:
        print(f"  facade {tid} ...", flush=True)
        out[tid] = facades.build_facade(tid, mats)
    return out


def _surface_defs(spec_list, mats):
    defs = []
    for tid, x, y, fn_name, mat_key in spec_list:
        fn = getattr(surfaces, fn_name)
        mat = mats.get(mat_key)
        if mat is None and mat_key == "rusted_metal":
            mat = mats.get("metal")
        defs.append((tid, x, y, fn, mat, mat_key))
    return defs


def main(fast=False):
    print("== Jaipur Wednesday atlas build (V2) ==")
    os.makedirs(ATLAS_DIR, exist_ok=True)
    print("[1/5] loading CC0 materials ...")
    mats = load_materials()

    fcoords = facades.FACADE_IDS
    print(f"[2/5] building {len(fcoords)} facade tiles ...")
    ftiles = build_facades(mats)

    # facade atlases 4096 (8x8 of 512; unused slots stay uniform for compact PNGs)
    print(f"[3/5] composing {FACADE_GRID_PX}px facade atlas ...")
    alb = np.zeros((FACADE_GRID_PX, FACADE_GRID_PX, 3), np.uint8)
    nrm = np.empty((FACADE_GRID_PX, FACADE_GRID_PX, 3), np.uint8)
    nrm[:, :, 0] = 128
    nrm[:, :, 1] = 128
    nrm[:, :, 2] = 255
    rgh = np.zeros((FACADE_GRID_PX, FACADE_GRID_PX, 3), np.uint8)
    rgh[:, :, 0] = 255
    rgh[:, :, 1] = 204
    emi = np.zeros((FACADE_GRID_PX, FACADE_GRID_PX, 3), np.uint8)
    f_rows = FACADE_GRID_PX // 512
    for tid, x, y in fcoords:
        t = ftiles[tid]
        py = f_rows - 1 - y  # WebGL flipY=true maps v=0 (tile.y=0) to bottom PNG row
        alb[py * 512:(py + 1) * 512, x * 512:(x + 1) * 512] = t["albedo"]
        nrm[py * 512:(py + 1) * 512, x * 512:(x + 1) * 512] = t["normal"]
        rgh[py * 512:(py + 1) * 512, x * 512:(x + 1) * 512, 0] = 255
        rgh[py * 512:(py + 1) * 512, x * 512:(x + 1) * 512, 1] = (t["rough"] // 8) * 8
        emi[py * 512:(py + 1) * 512, x * 512:(x + 1) * 512] = t["emissive"]
    save_png_u8(os.path.join(ATLAS_DIR, "facade_albedo.png"), alb)
    save_png_u8(os.path.join(ATLAS_DIR, "facade_normal.png"), nrm)
    save_png_u8(os.path.join(ATLAS_DIR, "facade_rough.png"), rgh)
    save_png_u8(os.path.join(ATLAS_DIR, "facade_emissive.png"), emi)

    print("[4/5] roofs / roads / ground / water / noise ...")
    _save_pair("roof_atlas.png", "roof_normal.png", _surface_defs(ROOF_TILES, mats), grid_px=ROOF_GRID_PX)
    _save_pair("road_atlas.png", "road_normal.png", _surface_defs(ROAD_TILES, mats), grid_px=ROAD_GRID_PX)
    _save_pair("ground_atlas.png", "ground_normal.png", _surface_defs(GROUND_TILES, mats), grid_px=GROUND_GRID_PX)
    # water + noise
    save_png_u8(os.path.join(ATLAS_DIR, "water_normal.png"), surfaces.water_normal(512))
    Image.fromarray(surfaces.noise_detail(512), "L").save(
        os.path.join(ATLAS_DIR, "noise_detail.png"), optimize=True)

    print("[5/5] atlas.json ...")
    write_atlas_json()

    if not fast:
        print("QA ...")
        qa.write_reports()
    print("BUILD DONE")


def _save_pair(albedo_name, normal_name, defs, grid_px=1024):
    alb = np.zeros((grid_px, grid_px, 3), np.uint8)
    nrm = np.empty((grid_px, grid_px, 3), np.uint8)
    nrm[:, :, 0] = 128
    nrm[:, :, 1] = 128
    nrm[:, :, 2] = 255
    for tid, x, y, fn, mat, mat_key in defs:
        print(f"  {albedo_name[:-4]} :: {tid} ...", flush=True)
        if mat is None:
            from common import rng_for
            from materials import procedural_fallback
            fb_key = "metal" if mat_key == "rusted_metal" else mat_key
            mat = procedural_fallback(fb_key, 512, rng_for("fb|" + tid))
            if mat is None:
                raise RuntimeError(f"no material for {tid}")
        t = fn(mat)
        out = t.outputs() if hasattr(t, "outputs") else t
        py = (grid_px // 512) - 1 - y  # WebGL flipY=true maps tile.y=0 to bottom PNG row
        alb[py * 512:(py + 1) * 512, x * 512:(x + 1) * 512] = out["albedo"]
        nrm[py * 512:(py + 1) * 512, x * 512:(x + 1) * 512] = out["normal"]
    save_png_u8(os.path.join(ATLAS_DIR, albedo_name), alb)
    save_png_u8(os.path.join(ATLAS_DIR, normal_name), nrm)


def write_atlas_json():
    srcs = M.used_sources()
    data = {
        "v": 2,
        "gridPx": FACADE_GRID_PX,
        "tilePx": 512,
        "facades": {
            "images": {"albedo": "facade_albedo.png", "normal": "facade_normal.png",
                       "rough": "facade_rough.png", "emissive": "facade_emissive.png"},
            "gridPx": FACADE_GRID_PX,
            "tiles": {tid: {"x": x, "y": y} for tid, x, y in facades.FACADE_IDS},
        },
        "roofs": {
            "images": {"albedo": "roof_atlas.png", "normal": "roof_normal.png"},
            "gridPx": ROOF_GRID_PX,
            "tiles": {tid: {"x": x, "y": y} for tid, x, y, _, _ in ROOF_TILES},
        },
        "roads": {
            "images": {"albedo": "road_atlas.png", "normal": "road_normal.png"},
            "gridPx": ROAD_GRID_PX,
            "tiles": {tid: {"x": x, "y": y} for tid, x, y, _, _ in ROAD_TILES},
        },
        "ground": {
            "images": {"albedo": "ground_atlas.png", "normal": "ground_normal.png"},
            "gridPx": GROUND_GRID_PX,
            "tiles": {tid: {"x": x, "y": y} for tid, x, y, _, _ in GROUND_TILES},
        },
        "water": {"normal": "water_normal.png"},
        "noise": {"file": "noise_detail.png"},
        "params": {"floorsPerTile": 2, "floorM": 3.2, "facadeTileWorldWidthM": 4.0},
        "sources": srcs,
    }
    with open(os.path.join(ATLAS_DIR, "atlas.json"), "w") as f:
        json.dump(data, f, separators=(",", ":"))


if __name__ == "__main__":
    fast = "--fast" in sys.argv
    main(fast=fast)
