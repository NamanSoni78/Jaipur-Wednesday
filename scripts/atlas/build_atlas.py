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


def compose_grid(tiles: dict, coords: list[tuple[str, int, int]], size: int,
                 keys: list[str]) -> dict[str, np.ndarray]:
    """tiles: id -> {map: uint8 array}; coords: id -> (col,row) via FACADE_IDS-like list."""
    atl = {k: np.zeros((size, size, 3), np.uint8) for k in keys}
    for tid, x, y in coords:
        t = tiles[tid]
        h = t["albedo"].shape[0]
        for k in keys:
            arr = t[k]
            if k == "rough":
                arr = t["rough"]
            atl[k][y * h:(y + 1) * h, x * h:(x + 1) * h] = arr
    return atl


def main(fast=False):
    print("== Jaipur Wednesday atlas build ==")
    os.makedirs(ATLAS_DIR, exist_ok=True)
    print("[1/5] loading CC0 materials ...")
    mats = load_materials()

    print("[2/5] building 16 facade tiles ...")
    fcoords = facades.FACADE_IDS
    ftiles = build_facades(mats)

    # facade atlases 2048 (4x4 of 512)
    print("[3/5] composing facade atlas ...")
    alb = np.zeros((2048, 2048, 3), np.uint8)
    nrm = np.zeros((2048, 2048, 3), np.uint8)
    rgh = np.zeros((2048, 2048, 3), np.uint8)
    emi = np.zeros((2048, 2048, 3), np.uint8)
    for tid, x, y in fcoords:
        t = ftiles[tid]
        alb[y * 512:(y + 1) * 512, x * 512:(x + 1) * 512] = t["albedo"]
        nrm[y * 512:(y + 1) * 512, x * 512:(x + 1) * 512] = t["normal"]
        rgh[y * 512:(y + 1) * 512, x * 512:(x + 1) * 512, 0] = 255
        rgh[y * 512:(y + 1) * 512, x * 512:(x + 1) * 512, 1] = t["rough"]
        emi[y * 512:(y + 1) * 512, x * 512:(x + 1) * 512] = t["emissive"]
    save_png_u8(os.path.join(ATLAS_DIR, "facade_albedo.png"), alb)
    save_png_u8(os.path.join(ATLAS_DIR, "facade_normal.png"), nrm)
    save_png_u8(os.path.join(ATLAS_DIR, "facade_rough.png"), rgh)
    save_png_u8(os.path.join(ATLAS_DIR, "facade_emissive.png"), emi)

    print("[4/5] roofs / roads / ground / water / noise ...")
    # roofs
    roof_defs = [("gravel_flat", 0, 0, surfaces.tile_gravel_flat, mats.get("gravel")),
                 ("pink_plaster", 1, 0, surfaces.tile_pink_plaster_roof, mats.get("plaster")),
                 ("sandstone_slab", 0, 1, surfaces.tile_sandstone_slab, mats.get("rock")),
                 ("tin_rusted", 1, 1, surfaces.tile_tin_rusted, mats.get("rusted_metal") or mats.get("metal"))]
    _save_pair("roof_atlas.png", "roof_normal.png", roof_defs)
    # roads
    road_defs = [("asphalt_plain", 0, 0, surfaces.tile_asphalt_plain, mats.get("asphalt")),
                 ("asphalt_marked", 1, 0, surfaces.tile_asphalt_marked, mats.get("asphalt")),
                 ("concrete_road", 0, 1, surfaces.tile_concrete_road, mats.get("paving")),
                 ("dirt_track", 1, 1, surfaces.tile_dirt_track, mats.get("dirt"))]
    _save_pair("road_atlas.png", "road_normal.png", road_defs)
    # ground
    ground_defs = [("dry_grass", 0, 0, surfaces.tile_dry_grass, mats.get("grass")),
                   ("sand_dirt", 1, 0, surfaces.tile_sand_dirt, mats.get("sand")),
                   ("rock_gravel", 0, 1, surfaces.tile_rock_gravel, mats.get("gravel")),
                   ("forest_floor", 1, 1, surfaces.tile_forest_floor, mats.get("leaves"))]
    _save_pair("ground_atlas.png", "ground_normal.png", ground_defs)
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


def _save_pair(albedo_name, normal_name, defs):
    alb = np.zeros((1024, 1024, 3), np.uint8)
    nrm = np.zeros((1024, 1024, 3), np.uint8)
    rough_store = np.zeros((1024, 1024), np.uint8)
    for tid, x, y, fn, mat in defs:
        print(f"  {albedo_name[:-4]} :: {tid} ...", flush=True)
        if mat is None:
            from common import rng_for
            from materials import procedural_fallback
            kind = {"tile_gravel_flat": "gravel", "tile_pink_plaster_roof": "plaster",
                    "tile_sandstone_slab": "rock", "tile_tin_rusted": "metal",
                    "tile_asphalt_plain": "asphalt", "tile_asphalt_marked": "asphalt",
                    "tile_concrete_road": "paving", "tile_dirt_track": "dirt",
                    "tile_dry_grass": "grass", "tile_sand_dirt": "sand",
                    "tile_rock_gravel": "gravel", "tile_forest_floor": "leaves"}[fn.__name__]
            mat = procedural_fallback(kind, 512, rng_for("fb|" + tid))
            if mat is None:
                raise RuntimeError(f"no material for {tid}")
        t = fn(mat)
        out = t.outputs() if hasattr(t, "outputs") else t
        alb[y * 512:(y + 1) * 512, x * 512:(x + 1) * 512] = out["albedo"]
        nrm[y * 512:(y + 1) * 512, x * 512:(x + 1) * 512] = out["normal"]
        rough_store[y * 512:(y + 1) * 512, x * 512:(x + 1) * 512] = out["rough"]
    save_png_u8(os.path.join(ATLAS_DIR, albedo_name), alb)
    save_png_u8(os.path.join(ATLAS_DIR, normal_name), nrm)
    # stash rough for the report only (roads/ground atlases have no rough file per spec)
    np.save(os.path.join(os.path.dirname(__file__), "..", "..",
                         "research", "qa", "atlas",
                         albedo_name.replace("_atlas.png", "_rough.npy")), rough_store) \
        if False else None


def write_atlas_json():
    srcs = M.used_sources()
    data = {
        "v": 1,
        "gridPx": 2048,
        "tilePx": 512,
        "facades": {
            "images": {"albedo": "facade_albedo.png", "normal": "facade_normal.png",
                       "rough": "facade_rough.png", "emissive": "facade_emissive.png"},
            "tiles": {tid: {"x": x, "y": y} for tid, x, y in facades.FACADE_IDS},
        },
        "roofs": {
            "images": {"albedo": "roof_atlas.png", "normal": "roof_normal.png"},
            "gridPx": 1024,
            "tiles": {"gravel_flat": {"x": 0, "y": 0}, "pink_plaster": {"x": 1, "y": 0},
                      "sandstone_slab": {"x": 0, "y": 1}, "tin_rusted": {"x": 1, "y": 1}},
        },
        "roads": {
            "images": {"albedo": "road_atlas.png", "normal": "road_normal.png"},
            "gridPx": 1024,
            "tiles": {"asphalt_plain": {"x": 0, "y": 0}, "asphalt_marked": {"x": 1, "y": 0},
                      "concrete_road": {"x": 0, "y": 1}, "dirt_track": {"x": 1, "y": 1}},
        },
        "ground": {
            "images": {"albedo": "ground_atlas.png", "normal": "ground_normal.png"},
            "gridPx": 1024,
            "tiles": {"dry_grass": {"x": 0, "y": 0}, "sand_dirt": {"x": 1, "y": 0},
                      "rock_gravel": {"x": 0, "y": 1}, "forest_floor": {"x": 1, "y": 1}},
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
