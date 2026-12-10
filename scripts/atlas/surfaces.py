#!/usr/bin/env python3
"""Roof (4x4), road (2x2), ground (4x4) tiles + water normal + detail noise.

All 512px tiles tile on both axes; roofs/ground use 2048px (4x4) atlases and
roads use a 1024px (2x2) atlas.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from common import (Mask, TileCanvas, ao_under, blur, height_to_normal, hexc, rng_for,
                    spectral_noise)

TILE = 512


# ------------------------------------------------------------------ roofs

def tile_gravel_flat(mat):
    tid = "roof_gravel_flat"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(8.0 / TILE, 8.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    # thin spots showing the dark under-layer
    n = spectral_noise(TILE, rng, beta=1.8, fmin=2)
    thin = np.clip((n - 0.62) * 3.0, 0, 1)
    c.paint(blur(thin, 2.0), color=hexc("#5a564e"), rough=0.95, detail=0.3, feather=2.0)
    # drainage stains (streaky)
    st = spectral_noise(TILE, rng, beta=1.6, fmin=2, aniso_x=3.0, aniso_y=1.0)
    stain = np.clip((st - 0.68) * 3.0, 0, 1)
    c.albedo *= (1 - stain[:, :, None] * 0.3)
    c.rough = np.clip(c.rough + stain * 0.03, 0, 0.98)
    # a few leaves/twigs
    for _ in range(14):
        x, y = int(rng.randint(0, TILE)), int(rng.randint(0, TILE))
        m = Mask(TILE)
        ang = rng.uniform(0, math.pi)
        w, h = int(rng.randint(6, 14)), int(rng.randint(3, 6))
        m.polygon([(x, y), (x + w * math.cos(ang), y + w * math.sin(ang)),
                   (x + w * math.cos(ang) - h * math.sin(ang), y + w * math.sin(ang) + h * math.cos(ang)),
                   (x - h * math.sin(ang), y + h * math.cos(ang))])
        col = [hexc("#8a7040"), hexc("#6d5a34"), hexc("#95803f")][int(rng.randint(0, 3))]
        c.paint(m.array(), color=col, rough=0.88, height=0.008, detail=0.7, feather=0.5)
    return c


def tile_pink_plaster_roof(mat):
    tid = "roof_pink_plaster"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(8.0 / TILE, 8.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#c98876"), np.float32), 0.85)
    n = spectral_noise(TILE, rng, beta=2.0, fmin=2)
    c.albedo *= (1 - 0.10 * n)[:, :, None]
    # parapet shadow at the tile border (symmetric on all 4 edges -> tiles)
    d = np.arange(TILE).astype(np.float32)
    dist = np.minimum(np.minimum(d, TILE - 1 - d)[None, :], np.minimum(d, TILE - 1 - d)[:, None])
    shadow = np.clip(1 - dist / 46.0, 0, 1) ** 1.5
    c.albedo *= (1 - shadow[:, :, None] * 0.26)
    # parapet cap line (lighter, slightly raised) at the extreme border
    cap = np.clip(1 - dist / 7.0, 0, 1)
    c.paint(cap, color=hexc("#d9a28e"), rough=0.7, height=0.05, detail=0.9, feather=0.8)
    # cracks
    for _ in range(4):
        x, y = int(rng.randint(40, TILE - 40)), int(rng.randint(40, TILE - 40))
        m = Mask(TILE)
        pts = [(x, y)]
        for _s in range(6):
            x += int(rng.randint(-26, 26))
            y += int(rng.randint(-26, 26))
            pts.append((x, y))
        m.line(pts, width=1, fill=200)
        cm = m.array()
        c.albedo *= (1 - cm[:, :, None] * 0.4)
        c.height = c.height * (1 - cm) - 0.006 * cm
    # water stain blotches
    w = spectral_noise(TILE, rng, beta=1.7, fmin=2)
    ws = np.clip((w - 0.6) * 2.5, 0, 1)
    c.albedo *= (1 - blur(ws, 2.0)[:, :, None] * 0.18)
    return c


def tile_sandstone_slab(mat):
    tid = "roof_sandstone_slab"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(8.0 / TILE, 8.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#a8785a"), np.float32), 0.8)
    # slab grid: 4x4 slabs of 128 px, per-slab tint variation
    joint = Mask(TILE)
    for x in range(0, TILE + 1, 128):
        joint.rect([x - 1, 0, x + 1, TILE])
    for y in range(0, TILE + 1, 128):
        joint.rect([0, y - 1, TILE, y + 1])
    jm = joint.array()
    c.albedo *= (1 - jm[:, :, None] * 0.45)
    c.height = c.height * (1 - jm) + (-0.012) * jm
    c.rough = np.clip(c.rough + jm * 0.04, 0, 0.98)
    c.detail = np.maximum(c.detail, blur(jm, 1.0) * 0.9)
    tint_grid = np.zeros((TILE, TILE, 3), np.float32)
    for sy in range(4):
        for sx in range(4):
            v = 0.9 + 0.25 * rng.uniform(0, 1)
            tint_grid[sy * 128:(sy + 1) * 128, sx * 128:(sx + 1) * 128, :] = v
    c.albedo *= (1 - jm[:, :, None]) * tint_grid + jm[:, :, None]
    # weathering
    n = spectral_noise(TILE, rng, beta=2.0, fmin=2)
    c.albedo *= (1 - 0.12 * n)[:, :, None]
    return c


def tile_tin_rusted(mat):
    tid = "roof_tin_rusted"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(8.0 / TILE, 8.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#9a6a48"), np.float32), 0.7)
    # corrugation ribs (vertical)
    xx = np.arange(TILE)
    rib = np.sin(xx / 11.0 * 2 * math.pi).astype(np.float32)
    ribs = np.broadcast_to(rib, (TILE, TILE)).copy()
    c.height = c.height * 0 + ribs * 0.008
    c.detail = np.maximum(c.detail, np.ones((TILE, TILE), np.float32) * 0.85)
    c.albedo *= (1 - np.clip(ribs, 0, 1)[:, :, None] * 0.12)
    # rust stages: two fbm layers
    r1 = spectral_noise(TILE, rng, beta=1.9, fmin=2)
    r2 = spectral_noise(TILE, rng, beta=2.4, fmin=6)
    light_rust = np.clip((r1 - 0.52) * 3, 0, 1)
    heavy_rust = np.clip((r1 * 0.6 + r2 * 0.6 - 0.72) * 4, 0, 1)
    c.paint(blur(light_rust, 1.0), color=hexc("#a8744a"), rough=0.85, detail=0.2, feather=1.0)
    c.paint(blur(heavy_rust, 1.0), color=hexc("#6e4226"), rough=0.9, detail=0.2, feather=1.0)
    # joints + rivets (wrap-safe)
    joint = Mask(TILE)
    for x in (0, 170, 341):
        joint.rect([x - 1, 0, x + 1, TILE])
    jm = joint.array()
    c.albedo *= (1 - jm[:, :, None] * 0.4)
    c.height = c.height - 0.003 * jm
    riv = Mask(TILE)
    for x in (0, 170, 341):
        for y in range(16, TILE, 40):
            riv.ellipse([x - 2, y - 2, x + 2, y + 2])
    c.paint(riv.array(), color=hexc("#5c4630"), rough=0.6, height=0.01, detail=0.8, feather=0.3)
    return c


def tile_terracotta_tile(mat):
    """Curved Rajasthani/Mangalore clay roof tiles with sinusoidal barrel normal profile."""
    tid = "roof_terracotta_tile"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(6.0 / TILE, 6.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#a85838"), np.float32), 0.88)

    N = TILE
    cols = 16   # 32 px per barrel column (divides 512 cleanly -> exact H wrap)
    rows = 8    # 64 px per overlapping course (divides 512 cleanly -> exact V wrap)
    col_w = N // cols
    row_h = N // rows

    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    # Shift by half-cell so tile boundaries (x=0, y=0) sit smoothly mid-tile
    xxs = (xx + col_w // 2) % N
    yys = (yy + row_h // 2) % N
    # Curved barrel profile: sin peak at tile center, valley at column seam
    u_phase = (xxs % col_w) / float(col_w)
    barrel = np.sin(u_phase * math.pi).astype(np.float32)  # 0 at trough, 1 at crest
    # Slight lap slope within each course (higher at lip, tapering up)
    v_phase = (yys % row_h) / float(row_h)
    lap_slope = (0.35 + 0.65 * v_phase).astype(np.float32)
    # Course overlap shadow (centered on course seam, away from y=0/511)
    lip_shadow = np.exp(-((yys % row_h) / 4.5) ** 2).astype(np.float32)

    # Per-tile kiln variation (shifted by half-cell so wrap edges share the same tile)
    tile_tint = np.zeros((N, N, 3), np.float32)
    tile_rough = np.zeros((N, N), np.float32)
    pal = [hexc("#b65e3c"), hexc("#a45134"), hexc("#c16d48"), hexc("#954930"), hexc("#ad5e3e")]
    for r in range(rows):
        for cl in range(cols):
            col = np.array(pal[int(rng.randint(0, len(pal)))], np.float32)
            col *= (0.90 + 0.20 * rng.uniform(0, 1))
            tile_tint[r * row_h:(r + 1) * row_h, cl * col_w:(cl + 1) * col_w, :] = col
            tile_rough[r * row_h:(r + 1) * row_h, cl * col_w:(cl + 1) * col_w] = 0.72 + 0.16 * rng.uniform(0, 1)
    tile_tint = np.roll(np.roll(tile_tint, -(row_h // 2), axis=0), -(col_w // 2), axis=1)
    tile_rough = np.roll(np.roll(tile_rough, -(row_h // 2), axis=0), -(col_w // 2), axis=1)

    # Blend kiln color onto base while keeping CC0 micro-grain
    c.albedo = np.clip(c.albedo * 0.28 + tile_tint * 0.72, 0, 1)
    # Darken valleys between barrels and under each course lip
    trough_ao = (1.0 - barrel) ** 1.8
    c.albedo *= (1.0 - trough_ao[:, :, None] * 0.36)
    c.albedo *= (1.0 - lip_shadow[:, :, None] * 0.34)
    # Sun-baked dust and lichen in troughs
    dust = spectral_noise(N, rng, beta=1.9, fmin=2)
    dust_m = np.clip((dust - 0.56) * 2.4, 0, 1) * (0.45 + 0.55 * trough_ao)
    c.paint(blur(dust_m, 1.4), color=hexc("#9f8669"), rough=0.92, detail=0.25, feather=1.0)

    # Strong curved heightfield -> vivid barrel-tile normal map
    c.height = (barrel * 0.022 + lap_slope * 0.008 - lip_shadow * 0.006).astype(np.float32)
    c.rough = np.clip(tile_rough + trough_ao * 0.10, 0.55, 0.96)
    c.detail = np.full((N, N), 0.92, np.float32)
    return c


def tile_concrete_stained(mat):
    """Weathered Indian RCC concrete slab with AC-rust stains and parapet edge shadow."""
    tid = "roof_concrete_stained"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(8.0 / TILE, 8.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#8d8b85"), np.float32), 0.82)

    N = TILE
    # 2x2 RCC screed panel joints (256 px periodic -> wraps cleanly)
    joint = Mask(N)
    for x in (0, 256):
        joint.rect([x - 1, 0, x + 1, N])
    for y in (0, 256):
        joint.rect([0, y - 1, N, y + 1])
    jm = joint.array()
    c.albedo *= (1.0 - jm[:, :, None] * 0.38)
    c.height = c.height * (1.0 - jm) - 0.009 * jm
    c.detail = np.maximum(c.detail, blur(jm, 1.0) * 0.85)

    # Broad damp/efflorescence blotches across slab
    n1 = spectral_noise(N, rng, beta=1.8, fmin=2)
    damp = np.clip((n1 - 0.56) * 2.6, 0, 1)
    c.albedo *= (1.0 - blur(damp, 3.0)[:, :, None] * 0.24)
    c.rough = np.clip(c.rough - blur(damp, 2.0) * 0.10, 0.55, 0.98)

    # AC condensate / water-tank rust stains (2-3 localized oxide runoff patches away from border)
    for cx, cy, rx, ry in ((165, 175, 44, 62), (345, 315, 52, 38), (220, 360, 36, 44)):
        yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
        rn = spectral_noise(N, rng, beta=2.1, fmin=4)
        blob = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)).astype(np.float32)
        rust = np.clip((blob * (0.65 + 0.7 * rn) - 0.28) * 2.2, 0, 1)
        c.paint(blur(rust, 1.5), color=hexc("#824e2d"), rough=0.90, detail=0.35, feather=1.5)
        core = np.clip((blob * (0.75 + 0.5 * rn) - 0.55) * 3.0, 0, 1)
        c.paint(blur(core, 1.0), color=hexc("#5e361e"), rough=0.94, detail=0.4, feather=1.0)

    # Hairline thermal cracks
    for _ in range(5):
        x, y = int(rng.randint(55, N - 55)), int(rng.randint(55, N - 55))
        m = Mask(N)
        pts = [(x, y)]
        for _s in range(7):
            x += int(rng.randint(-24, 24))
            y += int(rng.randint(-24, 24))
            pts.append((x, y))
        m.line(pts, width=1, fill=190)
        cm = m.array()
        c.albedo *= (1.0 - cm[:, :, None] * 0.42)
        c.height = c.height * (1.0 - cm) - 0.006 * cm
        c.detail = np.maximum(c.detail, blur(cm, 0.8) * 0.75)

    # Symmetric parapet shadow + cap line at tile edges (tiles cleanly on all 4 sides)
    d = np.arange(N).astype(np.float32)
    dist = np.minimum(np.minimum(d, N - 1 - d)[None, :], np.minimum(d, N - 1 - d)[:, None])
    shadow = np.clip(1.0 - dist / 44.0, 0, 1) ** 1.6
    c.albedo *= (1.0 - shadow[:, :, None] * 0.30)
    cap = np.clip(1.0 - dist / 6.5, 0, 1)
    c.paint(cap, color=hexc("#b5b0a6"), rough=0.78, height=0.045, detail=0.9, feather=0.8)
    return c


# ------------------------------------------------------------------ roads
# v (rows) = along the road; u (cols) = across the road width.

def _asphalt_base(c, rng, patch_seed):
    rng2 = rng_for(patch_seed)
    # wheel-wear: two slightly darker, smoother tracks
    d = np.arange(TILE).astype(np.float32)
    for cx in (TILE * 0.30, TILE * 0.70):
        track = np.exp(-((d - cx) / 26.0) ** 2).astype(np.float32)
        c.albedo *= (1 - track[None, :, None] * 0.16)
        c.rough = np.clip(c.rough - track[None, :] * 0.06, 0.03, 0.98)
    # repair patches
    for _ in range(2):
        x, y = int(rng2.randint(40, TILE - 200)), int(rng2.randint(40, TILE - 160))
        w, h = int(rng2.randint(90, 190)), int(rng2.randint(70, 150))
        m = Mask(TILE)
        m.rect([x, y, x + w, y + h])
        pm = m.array()
        c.paint(pm, color=hexc("#333338"), rough=0.9, detail=0.5, feather=2.5)
        edge = Mask(TILE)
        edge.rect([x - 2, y - 2, x + w + 2, y + h + 2])
        em_ = np.clip(edge.array() - pm, 0, 1)
        c.albedo *= (1 - em_[:, :, None] * 0.5)
    # scattered aggregate specks + cracks
    n = spectral_noise(TILE, rng2, beta=2.4, fmin=10, fmax=120)
    specks = np.clip((n - 0.78) * 5, 0, 1)
    c.albedo *= (1 + specks[:, :, None] * 0.25)
    c.albedo = np.clip(c.albedo, 0, 1)
    for _ in range(3):
        x, y = int(rng2.randint(0, TILE)), int(rng2.randint(0, TILE))
        m = Mask(TILE)
        pts = [(x, y)]
        for _s in range(7):
            x += int(rng2.randint(-30, 30))
            y += int(rng2.randint(-30, 30))
            pts.append((x, y))
        m.line(pts, width=1, fill=170)
        cm = m.array()
        c.albedo *= (1 - cm[:, :, None] * 0.35)


def tile_asphalt_plain(mat):
    tid = "road_asphalt_plain"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(6.0 / TILE, 6.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#34343a"), np.float32), 0.8)
    _asphalt_base(c, rng, tid)
    n = spectral_noise(TILE, rng, beta=2.2, fmin=3)
    c.albedo *= (0.92 + 0.16 * n)[:, :, None]
    return c


def tile_asphalt_marked(mat):
    tid = "road_asphalt_marked"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(6.0 / TILE, 6.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#34343a"), np.float32), 0.8)
    _asphalt_base(c, rng, tid)
    # dashed white center line: 2 dash cycles per tile (96 on / 160 off)
    line = Mask(TILE)
    for y0 in (14, 270):
        line.rect([TILE // 2 - 6, y0, TILE // 2 + 6, y0 + 96])
    lm = line.array()
    c.paint(lm, color=hexc("#cfcabf"), rough=0.75, height=0.002, detail=0.9, feather=0.6)
    # wear holes in the line
    wear = spectral_noise(TILE, rng, beta=2.2, fmin=8)
    holes = np.clip((wear - 0.55) * 3, 0, 1)
    c.albedo = c.albedo * (1 - holes[:, :, None] * lm[:, :, None] * 0.8) + \
        np.array(hexc("#34343a"))[None, None, :] * holes[:, :, None] * lm[:, :, None]
    # faded edge lines
    edge = Mask(TILE)
    edge.rect([52, 0, 58, TILE])
    edge.rect([TILE - 58, 0, TILE - 52, TILE])
    em_ = edge.array() * 0.55  # faded
    c.paint(em_, color=hexc("#b8b2a4"), rough=0.75, height=0.001, detail=0.7, feather=0.8)
    return c


def tile_concrete_road(mat):
    tid = "road_concrete_road"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(6.0 / TILE, 6.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#8e8a82"), np.float32), 0.75)
    # expansion joints (transverse every 170px + center longitudinal)
    joint = Mask(TILE)
    for y in (0, 170, 341):
        joint.rect([0, y - 1, TILE, y + 1])
    joint.rect([TILE // 2 - 1, 0, TILE // 2 + 1, TILE])
    jm = joint.array()
    c.albedo *= (1 - jm[:, :, None] * 0.42)
    c.height = c.height * (1 - jm) + (-0.008) * jm
    c.detail = np.maximum(c.detail, blur(jm, 0.8) * 0.8)
    # cracks
    for _ in range(4):
        x, y = int(rng.randint(30, TILE - 30)), int(rng.randint(30, TILE - 30))
        m = Mask(TILE)
        pts = [(x, y)]
        for _s in range(8):
            x += int(rng.randint(-24, 24))
            y += int(rng.randint(-24, 24))
            pts.append((x, y))
        m.line(pts, width=1, fill=190)
        cm = m.array()
        c.albedo *= (1 - cm[:, :, None] * 0.4)
        c.height = c.height * (1 - cm) - 0.006 * cm
        c.detail = np.maximum(c.detail, blur(cm, 0.8) * 0.7)
    # oil stains (darker + glossier)
    oil = spectral_noise(TILE, rng, beta=1.8, fmin=2)
    o = np.clip((oil - 0.64) * 3, 0, 1)
    ob = blur(o, 3.0)
    c.albedo *= (1 - ob[:, :, None] * 0.35)
    c.rough = np.clip(c.rough - ob * 0.3, 0.05, 0.98)
    return c


def tile_dirt_track(mat):
    tid = "road_dirt_track"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(6.0 / TILE, 6.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#96794f"), np.float32), 0.8)
    N = TILE
    # two wheel ruts: darker, smoother, slight trough in the height
    d = np.arange(N).astype(np.float32)
    for cx in (N * 0.28, N * 0.72):
        rut = np.exp(-((d - cx) / 20.0) ** 2).astype(np.float32)
        c.albedo *= (1 - rut[None, :, None] * 0.22)
        c.rough = np.clip(c.rough - rut[None, :] * 0.12, 0.05, 0.98)
        c.height = c.height - 0.02 * rut[None, :]
        c.detail = np.maximum(c.detail, blur(rut[None, :] * np.ones((N, 1), np.float32), 2.0))
        # fine striations along v inside the rut
        stripes = (np.arange(N)[:, None] % 5 < 2).astype(np.float32)
        st = stripes * rut[None, :]
        c.albedo *= (1 - st[:, :, None] * 0.08)
    # center grass strip + edges
    g = spectral_noise(N, rng, beta=1.6, fmin=2)
    center = np.exp(-((d - N / 2) / 60.0) ** 2).astype(np.float32)
    edges = np.clip(np.exp(-((d - 8) / 22.0) ** 2) + np.exp(-((d - (N - 8)) / 22.0) ** 2), 0, 1).astype(np.float32)
    green = np.clip((g - 0.35) * (center + edges), 0, 1)
    c.paint(blur(green, 1.5), color=hexc("#6d7440"), rough=0.9, detail=0.4, feather=1.2)
    # scattered stones
    for _ in range(26):
        x, y = int(rng.randint(0, N)), int(rng.randint(0, N))
        r = int(rng.randint(2, 6))
        m = Mask(N)
        m.ellipse([x, y, x + r, y + r])
        v = 0.8 + 0.5 * rng.uniform(0, 1)
        c.paint(m.array(), color=np.array(hexc("#a49070")) * v, rough=0.95,
                height=0.03, detail=0.9, feather=0.4)
    n = spectral_noise(N, rng, beta=2.2, fmin=4)
    c.albedo *= (0.92 + 0.16 * n)[:, :, None]
    return c


# ------------------------------------------------------------------ ground

def tile_dry_grass(mat):
    tid = "ground_dry_grass"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(8.0 / TILE, 8.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#a08a52"), np.float32), 0.8)
    N = TILE
    # bare soil patches
    n = spectral_noise(N, rng, beta=1.6, fmin=1)
    bare = np.clip((n - 0.55) * 2.6, 0, 1)
    bare = blur(bare, 2.5)
    c.paint(bare, color=hexc("#8a6c48"), rough=0.92, detail=0.35, feather=2.0)
    # grass blade clumps (tiny vertical strokes)
    for _ in range(220):
        x, y = int(rng.randint(0, N)), int(rng.randint(0, N))
        if bare[y, x] > 0.6:
            continue
        m = Mask(N)
        h = int(rng.randint(4, 9))
        m.line([(x, y), (x + int(rng.randint(-3, 3)), y - h)], width=1, fill=160)
        v = 0.75 + 0.5 * rng.uniform(0, 1)
        col = np.array(hexc("#8f7a3e")) * v
        c.paint(m.array(), color=col, rough=0.9, height=0.006, detail=0.5, feather=0.3)
    # stones
    for _ in range(18):
        x, y = int(rng.randint(0, N)), int(rng.randint(0, N))
        r = int(rng.randint(2, 5))
        m = Mask(N)
        m.ellipse([x, y, x + r, y + r])
        c.paint(m.array(), color=hexc("#9c9484"), rough=0.95, height=0.02, detail=0.9, feather=0.4)
    n2 = spectral_noise(N, rng, beta=2.2, fmin=3)
    c.albedo *= (0.93 + 0.14 * n2)[:, :, None]
    return c


def tile_sand_dirt(mat):
    tid = "ground_sand_dirt"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(8.0 / TILE, 8.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#b89668"), np.float32), 0.85)
    N = TILE
    # wind ripples: diagonal periodic waves (tileable both axes)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    phase = (xx * math.cos(0.35) + yy * math.sin(0.35))
    ripple = np.sin(phase * 2 * math.pi / 64.0).astype(np.float32)
    c.height = c.height + ripple * 0.006
    c.detail = np.maximum(c.detail, np.full((N, N), 0.55, np.float32))
    c.albedo *= (1 - np.clip(ripple, 0, 1)[:, :, None] * 0.07)
    # pebbles
    for _ in range(30):
        x, y = int(rng.randint(0, N)), int(rng.randint(0, N))
        r = int(rng.randint(2, 6))
        m = Mask(N)
        m.ellipse([x, y, x + r, y + r])
        v = 0.7 + 0.6 * rng.uniform(0, 1)
        c.paint(m.array(), color=np.array(hexc("#98865e")) * v, rough=0.93,
                height=0.02, detail=0.85, feather=0.4)
    n = spectral_noise(N, rng, beta=2.0, fmin=3)
    c.albedo *= (0.93 + 0.14 * n)[:, :, None]
    return c


def tile_rock_gravel(mat):
    tid = "ground_rock_gravel"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(8.0 / TILE, 8.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#8a8076"), np.float32), 0.8)
    N = TILE
    # scattered larger rocks on top
    for _ in range(46):
        x, y = int(rng.randint(0, N)), int(rng.randint(0, N))
        w, h = int(rng.randint(5, 16)), int(rng.randint(4, 12))
        m = Mask(N)
        m.ellipse([x, y, x + w, y + h])
        v = 0.7 + 0.6 * rng.uniform(0, 1)
        col = np.array(hexc("#969084")) * v
        c.paint(m.array(), color=col, rough=0.95, height=0.03, detail=0.95, feather=0.6)
        c.apply_ao(ao_under(m.array(), 3, 2, N), 0.3)
    n = spectral_noise(N, rng, beta=2.1, fmin=3)
    c.albedo *= (0.9 + 0.2 * n)[:, :, None]
    return c


def tile_forest_floor(mat):
    tid = "ground_forest_floor"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(8.0 / TILE, 8.0 / TILE))
    # dark humus base (procedural, then leaves from CC0 material tinted variety)
    rng2 = rng_for(tid + "|base")
    from common import spectral_noise as sn
    hum = sn(TILE, rng2, beta=1.7, fmin=2)
    base_col = np.array(hexc("#4a3a2a"), np.float32)
    c.set_base(base_col[None, None, :] * (0.7 + 0.6 * hum[:, :, None]),
               np.full((TILE, TILE), 0.92, np.float32),
               mat["normal"] if mat else np.full((TILE, TILE, 3), (0.5, 0.5, 1.0), np.float32))
    N = TILE
    # leaf litter: rotated small quads in warm browns
    pal = [hexc("#8a5a2e"), hexc("#a06a30"), hexc("#6d4522"), hexc("#7d5c2a"), hexc("#94763a")]
    for _ in range(320):
        x, y = int(rng.randint(0, N)), int(rng.randint(0, N))
        ang = rng.uniform(0, math.pi)
        w, h = int(rng.randint(6, 13)), int(rng.randint(4, 8))
        m = Mask(N)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for dx, dy in ((-w, -h), (w, -h), (w, h), (-w, h)):
            pts.append((x + dx * ca - dy * sa, y + dx * sa + dy * ca))
        m.polygon(pts)
        col = np.array(pal[int(rng.randint(0, len(pal)))]) * (0.8 + 0.4 * rng.uniform(0, 1))
        c.paint(m.array(), color=col, rough=0.88, height=0.006, detail=0.6, feather=0.4)
    # twigs
    for _ in range(24):
        x, y = int(rng.randint(0, N)), int(rng.randint(0, N))
        ang = rng.uniform(0, math.pi)
        L = int(rng.randint(18, 48))
        m = Mask(N)
        m.line([(x, y), (x + L * math.cos(ang), y + L * math.sin(ang))], width=2, fill=200)
        c.paint(m.array(), color=hexc("#5a4630"), rough=0.9, height=0.01, detail=0.85, feather=0.3)
    n = spectral_noise(N, rng, beta=2.0, fmin=3)
    c.albedo *= (0.93 + 0.12 * n)[:, :, None]
    return c


def tile_urban_hardpack(mat):
    """Compacted urban dirt-gravel hardpack (default Jaipur urban plots and verges)."""
    tid = "ground_urban_hardpack"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(8.0 / TILE, 8.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#9b8a72"), np.float32), 0.84)

    N = TILE
    # Compacted pale-dusty patches vs darker trodden earth
    n_lo = spectral_noise(N, rng, beta=1.7, fmin=2)
    dust = np.clip((n_lo - 0.56) * 2.5, 0, 1)
    c.paint(blur(dust, 2.5), color=hexc("#b5a389"), rough=0.92, detail=0.25, feather=2.0)
    trodden = np.clip((0.42 - n_lo) * 2.5, 0, 1)
    c.paint(blur(trodden, 2.5), color=hexc("#7d6c58"), rough=0.84, detail=0.3, feather=2.0)

    # Fine crushed stone/brick aggregate grit
    grit = spectral_noise(N, rng, beta=2.4, fmin=14, fmax=140)
    sp = np.clip((grit - 0.72) * 3.8, 0, 1)
    c.albedo = np.clip(c.albedo * (1.0 + sp[:, :, None] * 0.22), 0, 1)
    c.height = c.height + sp * 0.004

    # Scattered limestone pebbles & brick chips (wrap-safe via Mask)
    chip_pal = [hexc("#a89d8e"), hexc("#8e857a"), hexc("#b2795e"), hexc("#9c907e")]
    for _ in range(72):
        x, y = int(rng.randint(0, N)), int(rng.randint(0, N))
        w, h = int(rng.randint(2, 8)), int(rng.randint(2, 6))
        m = Mask(N)
        m.ellipse([x, y, x + w, y + h])
        col = np.array(chip_pal[int(rng.randint(0, len(chip_pal)))]) * (0.85 + 0.3 * rng.uniform(0, 1))
        c.paint(m.array(), color=col, rough=0.94, height=0.018, detail=0.9, feather=0.4)
        c.apply_ao(ao_under(m.array(), 2, 1, N), 0.22)

    # Subtle dry weed tufts in a few spots
    for _ in range(16):
        x, y = int(rng.randint(0, N)), int(rng.randint(0, N))
        m = Mask(N)
        for _b in range(3):
            dx = int(rng.randint(-5, 6))
            dy = int(rng.randint(-6, -2))
            m.line([(x, y), (x + dx, y + dy)], width=1, fill=160)
        c.paint(m.array(), color=hexc("#787448"), rough=0.92, height=0.005, detail=0.5, feather=0.3)

    n2 = spectral_noise(N, rng, beta=2.1, fmin=3)
    c.albedo *= (0.93 + 0.14 * n2)[:, :, None]
    return c


def tile_grass_dry_mix(mat):
    """Dry Rajasthan savanna grass mixed with sun-baked ochre soil and scrub tufts."""
    tid = "ground_grass_dry_mix"
    rng = rng_for(tid)
    c = TileCanvas(TILE, seed=tid, mpp=(8.0 / TILE, 8.0 / TILE))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#8c8248"), np.float32), 0.82)

    N = TILE
    # Macro patches: exposed ochre earth vs muted olive-green grass pockets
    n_soil = spectral_noise(N, rng, beta=1.6, fmin=2)
    soil = blur(np.clip((n_soil - 0.54) * 2.6, 0, 1), 2.5)
    c.paint(soil, color=hexc("#a6865a"), rough=0.93, detail=0.3, feather=2.0)

    n_green = spectral_noise(N, rng, beta=1.7, fmin=2)
    green = blur(np.clip((n_green - 0.56) * 2.5, 0, 1) * (1.0 - soil * 0.7), 2.2)
    c.paint(green, color=hexc("#687442"), rough=0.90, detail=0.4, feather=1.8)

    # Dense savanna grass blades (straw-gold and olive)
    blade_pal = [hexc("#9e8d4c"), hexc("#7a7e44"), hexc("#b09a58"), hexc("#6c723e")]
    for _ in range(340):
        x, y = int(rng.randint(0, N)), int(rng.randint(0, N))
        if soil[y, x] > 0.65:
            continue
        m = Mask(N)
        h = int(rng.randint(4, 11))
        dx = int(rng.randint(-4, 5))
        m.line([(x, y), (x + dx, y - h)], width=1, fill=175)
        col = np.array(blade_pal[int(rng.randint(0, len(blade_pal)))]) * (0.82 + 0.36 * rng.uniform(0, 1))
        c.paint(m.array(), color=col, rough=0.90, height=0.007, detail=0.55, feather=0.3)

    # Small dry stones in exposed soil
    for _ in range(24):
        x, y = int(rng.randint(0, N)), int(rng.randint(0, N))
        r = int(rng.randint(2, 6))
        m = Mask(N)
        m.ellipse([x, y, x + r, y + r])
        c.paint(m.array(), color=hexc("#a4947a"), rough=0.95, height=0.02, detail=0.9, feather=0.4)

    n2 = spectral_noise(N, rng, beta=2.1, fmin=3)
    c.albedo *= (0.92 + 0.16 * n2)[:, :, None]
    return c


# ------------------------------------------------------------------ water + noise

def water_normal(size=512) -> np.ndarray:
    """Tileable two-scale ripple normal map (OpenGL green-up)."""
    rng = rng_for("water_normal")
    N = size
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    h = np.zeros((N, N), np.float32)
    trains = []
    # large gentle swells
    for i in range(5):
        fx = int(rng.randint(2, 6)) * rng.choice([-1, 1])
        fy = int(rng.randint(2, 6)) * rng.choice([-1, 1])
        trains.append((fx, fy, rng.uniform(0, 2 * math.pi), 0.55))
    # small ripples
    for i in range(7):
        fx = int(rng.randint(12, 26)) * rng.choice([-1, 1])
        fy = int(rng.randint(12, 26)) * rng.choice([-1, 1])
        trains.append((fx, fy, rng.uniform(0, 2 * math.pi), 0.10))
    for fx, fy, ph, amp in trains:
        h += amp * np.sin(2 * math.pi * (fx * xx + fy * yy) / N + ph)
    nrm = height_to_normal(h, (1.6 / N, 1.6 / N), strength=1.0)
    return np.round(np.clip(nrm, 0, 1) * 255).astype(np.uint8)


def noise_detail(size=512) -> np.ndarray:
    """Tileable grayscale detail-breakup noise."""
    rng = rng_for("noise_detail")
    a = spectral_noise(size, rng, beta=2.2, fmin=2)
    b = spectral_noise(size, rng, beta=3.0, fmin=6, fmax=140)
    g = np.clip(0.5 + (a - 0.5) * 0.85 + (b - 0.5) * 0.55, 0, 1)
    return np.round(g * 255).astype(np.uint8)
