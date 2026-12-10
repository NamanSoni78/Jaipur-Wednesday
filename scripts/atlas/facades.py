#!/usr/bin/env python3
"""The 16 Jaipur facade tiles (512px, 2 floors each).

Grid + ids are fixed by docs/SPEC-TEXTURES.md §2. One tile = 4 m wide x 6.4 m
tall (128 px/m horizontal, 80 px/m vertical), floor lines at v=0 and v=0.5
(image rows 512/0 and 256). All structural drawing wraps in x (horizontal
tiling is seamless by construction) and floor-line bands wrap in y so tiles
stack vertically.
"""
from __future__ import annotations

import numpy as np

from common import (Mask, TileCanvas, ao_under, blur, hexc, rng_for, spectral_noise)

PXMX = 128.0   # px per meter, horizontal (4 m per tile)
PXMY = 80.0    # px per meter, vertical (6.4 m per tile, 2 floors of 3.2 m)
FLOOR_ROWS = 256

# warm window emissive palette (#ffc27a .. #ffdf9e)
EMIS_LO = np.array([255, 194, 122], np.float32) / 255.0
EMIS_HI = np.array([255, 223, 158], np.float32) / 255.0


def emis_warm(rng) -> np.ndarray:
    t = rng.uniform(0, 1)
    return (EMIS_LO * (1 - t) + EMIS_HI * t).astype(np.float32)


def emis_cfl_band(N: int, x0: int, y0: int, x1: int, y1: int, rng) -> np.ndarray:
    """Realistic warm CFL/tungsten interior light gradient inside a window rect.
    Brighter warm-white ceiling tube wash near top, warm amber mid-room below."""
    out = np.zeros((N, N, 3), np.float32)
    h = max(1, y1 - y0)
    w = max(1, x1 - x0)
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    # Warm CFL top band (#ffe4ad) fading to cozy tungsten lower room (#ffa954)
    c_top = np.array([1.0, 0.89, 0.68], np.float32)
    c_bot = np.array([0.96, 0.63, 0.30], np.float32)
    # Slight per-window color temperature shift (warm CFL vs incandescent)
    temp = rng.uniform(0.0, 1.0)
    c_top = c_top * (0.92 + 0.14 * temp)
    c_bot = c_bot * (0.88 + 0.18 * (1.0 - temp))
    band = c_top[None, None, :] * (1.0 - yy) + c_bot[None, None, :] * yy
    # Bright ceiling tube highlight in upper 28% of window
    tube = 1.0 + 0.35 * np.exp(-((yy - 0.18) / 0.14) ** 2)
    # Soft vignette toward vertical jambs
    xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :, None]
    vig = 1.0 - 0.22 * (xx ** 2)
    patch = np.clip(band * tube * vig * (0.82 + 0.30 * rng.uniform(0, 1)), 0.0, 1.0)
    # Safe slice into canvas
    sy0, sy1 = max(0, y0), min(N, y1)
    sx0, sx1 = max(0, x0), min(N, x1)
    if sy1 > sy0 and sx1 > sx0:
        out[sy0:sy1, sx0:sx1, :] = patch[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0, :]
    return out


def stone_courses(canvas: TileCanvas, rng, course_h: int = 32, block_w: int = 64,
                  mortar_dark: float = 0.16, var: float = 0.06, depth: float = -0.006):
    """Horizontal ashlar sandstone courses with staggered vertical joints.
    Periods divide 512 cleanly so both H and V seams stay zero-phase."""
    N = canvas.N
    # Per-course subtle tonal shift (visible at 4 m, subtle at 100 m)
    n_courses = N // course_h
    n_blocks = N // block_w
    tone = np.ones((N, N), np.float32)
    for r in range(n_courses):
        y0, y1 = r * course_h, (r + 1) * course_h
        c_shift = 1.0 + rng.uniform(-var, var)
        off = (3 * block_w // 4) if (r % 2 == 1) else (block_w // 4)
        for b in range(n_blocks):
            b_shift = c_shift * (1.0 + rng.uniform(-var * 0.7, var * 0.7))
            x0 = (b * block_w + off) % N
            x1 = x0 + block_w
            if x1 <= N:
                tone[y0:y1, x0:x1] = b_shift
            else:
                tone[y0:y1, x0:N] = b_shift
                tone[y0:y1, 0:x1 - N] = b_shift
    canvas.albedo = np.clip(canvas.albedo * tone[:, :, None], 0.0, 1.0)

    # Mortar joint lines (wrap-safe)
    jm = Mask(N)
    for y in range(0, N, course_h):
        jm.rect([0, y, N, y + 2])
    for r in range(n_courses):
        y0, y1 = r * course_h, (r + 1) * course_h
        off = (3 * block_w // 4) if (r % 2 == 1) else (block_w // 4)
        for b in range(n_blocks):
            x = (b * block_w + off) % N
            jm.rect([x, y0, x + 2, y1])
    jarr = jm.array()
    canvas.albedo *= (1.0 - jarr[:, :, None] * mortar_dark)
    canvas.height = canvas.height + jarr * depth
    canvas.rough = np.clip(canvas.rough + jarr * 0.04, 0.05, 0.98)
    canvas.detail = np.maximum(canvas.detail, blur(jarr, 0.6) * 0.65)


# ----------------------------------------------------------------- elements

def streak(canvas: TileCanvas, x: int, y0: int, length: int, width: int,
           alpha: float, rng, tint_brown=False):
    """Vertical weathering streak falling from (x, y0)."""
    m = Mask(canvas.N)
    for i, w in enumerate([width, max(1, width - 2)]):
        m.line([(x - w // 2, y0 + i * 3), (x - w // 2 + (1 if rng.random() < 0.5 else 0),
                                            y0 + length)], width=w, fill=int(255 * (1 - i * 0.45)))
    a = m.array() * alpha
    # fade with distance
    rows = np.linspace(1.0, 0.0, length + 1)[:, None]
    fade = np.ones((canvas.N, canvas.N), np.float32)
    yy = np.arange(y0, y0 + length + 1).clip(0, canvas.N - 1)
    fade[yy, :] = 0
    fade = 1 - fade  # 1 near streak start
    prof = np.linspace(1.0, 0.25, length + 1)
    fade = np.zeros((canvas.N, canvas.N), np.float32)
    for j, y in enumerate(range(y0, min(y0 + length, canvas.N))):
        fade[y, :] = prof[j]
    col = hexc("#4a3626") if tint_brown else hexc("#3a3a3c")
    canvas.paint(a, color=None)
    canvas.albedo *= (1 - (a * fade)[:, :, None] * 0.5)
    canvas.add_rough(0.06, a * fade)


def indian_window(canvas: TileCanvas, cx: int, floor_base_row: int, rng,
                  w_px=154, h_px=120, sill_m=0.9, frame_col=None, glass_col=None,
                  shutter_frac=0.0, lit_frac=0.35, ac_frac=0.0, lintel=True,
                  mullion=True, scale=1.0, style="punched"):
    """Classic Indian punched window: recessed reveal + frame + glass/shutters.

    Returns (x0, y0, x1, y1) window glass rect.
    """
    N = canvas.N
    W, H = int(w_px * scale), int(h_px * scale)
    y1 = floor_base_row - int(sill_m * PXMY)
    y0 = y1 - H
    x0, x1 = cx - W // 2, cx + W // 2
    if frame_col is None:
        frame_col = hexc("#e8e2d2")
    if glass_col is None:
        # V0.15: windows must read as GLASS at 30 m, not black holes — slate-blue
        # sky reflection base (brighter top via the gy gradient below)
        glass_col = np.array(hexc("#3d4c60"), np.float32)

    # --- recess / reveal (deeper jamb + soffit shadow for crisp 4 m read)
    rev = Mask(N)
    rev.rect([x0 - 9, y0 - 9, x1 + 9, y1 + 9])
    revm = rev.array()
    canvas.paint(revm, height=-0.065, detail=1.0)
    # Shadow cast inside the reveal (strongest at top soffit & left jamb)
    jamb = Mask(N)
    jamb.rect([x0 - 8, y0 - 8, x1 + 8, y0 + 2])
    jamb.rect([x0 - 8, y0 - 8, x0 + 2, y1 + 4])
    canvas.albedo *= (1.0 - blur(jamb.array(), 1.5)[:, :, None] * 0.34)

    # --- stone sill (bottom)
    sill = Mask(N)
    sill.rect([x0 - 20, y1, x1 + 20, y1 + 9])
    canvas.paint(sill.array(), color=frame_col, rough=0.72, height=0.03, detail=1.0, feather=0.6)
    canvas.apply_ao(ao_under(sill.array(), 4, 3, N), 0.4)

    # --- lintel (top)
    if lintel:
        lin_ = Mask(N)
        lin_.rect([x0 - 18, y0 - 15, x1 + 18, y0 - 4])
        canvas.paint(lin_.array(), color=frame_col, rough=0.72, height=0.02, detail=1.0, feather=0.6)
        canvas.apply_ao(ao_under(lin_.array(), 5, 3, N), 0.45)

    # --- frame ring (painted border around glass)
    fr = Mask(N)
    fr.rect([x0 - 5, y0 - 5, x1 + 5, y1 + 5])
    inner = Mask(N)
    inner.rect([x0, y0, x1, y1])
    frame_mask = np.clip(fr.array() - inner.array(), 0, 1)
    canvas.paint(frame_mask, color=frame_col, rough=0.55, height=0.015, detail=1.0)

    # --- glass with vertical reflection gradient
    gx = np.linspace(0, 1, W)[None, :, None]  # (1,W,1)
    gy = np.linspace(0, 1, H)[:, None, None]  # (H,1,1)
    glass = glass_col[None, None, :] * (1.55 - 0.85 * gy) * (1 + 0.12 * gx)  # (H,W,3) local patch
    # V0.15: top 18% of the pane catches sky light (soft horizon reflection band)
    glass = glass * (0.9 + 0.2 * rng.uniform(0, 1))
    # expand patch to full canvas coords so it blends against the (N,N) mask
    glass_full = np.zeros((N, N, 3), np.float32)
    glass_full[y0:y1, x0:x1, :] = glass
    gm = inner.array()
    canvas.paint(gm, color=None)
    canvas.albedo = canvas.albedo * (1 - gm[:, :, None]) + glass_full * gm[:, :, None]
    canvas.rough = canvas.rough * (1 - gm) + 0.10 * gm
    canvas.height = canvas.height * (1 - gm) + (-0.09) * gm
    canvas.detail = np.maximum(canvas.detail, gm)

    # diagonal reflection streak on glass
    refl = Mask(N)
    for i in range(3):
        x = x0 + int(W * (0.12 + 0.3 * i))
        refl.polygon([(x, y0), (x + 18, y0), (x + 34, y1), (x + 16, y1)], fill=70)
    canvas.albedo = np.clip(canvas.albedo * (1 + 0.55 * (refl.array() * gm)[:, :, None]), 0, 1)

    # --- mullion + transom (Indian: vertical bar + horizontal at 38%)
    if mullion:
        bar_col = hexc("#3d3a36")
        mul = Mask(N)
        mul.rect([cx - 3, y0, cx + 3, y1])
        mul.rect([x0, y0 + int(H * 0.38), x1, y0 + int(H * 0.38) + 4])
        canvas.paint(mul.array() * gm, color=bar_col, rough=0.6, height=-0.06, detail=1.0)

    # --- shutters (closed wooden panels)
    if rng.random() < shutter_frac:
        wood = np.array(hexc("#7a5a3a"), np.float32) * (0.85 + 0.3 * rng.uniform(0, 1))
        sh = Mask(N)
        sh.rect([x0, y0, cx - 3, y1])
        sh.rect([cx + 3, y0, x1, y1])
        sm = sh.array() * gm
        canvas.paint(sm, color=wood, rough=0.75, height=-0.03, detail=1.0)
        # panel lines
        pl = Mask(N)
        for dx in (int(W * 0.22), int(W * 0.72)):
            pl.line([(x0 + dx, y0 + 6), (x0 + dx, y1 - 6)], width=2, fill=160)
        canvas.albedo *= (1 - (pl.array() * sm)[:, :, None] * 0.35)
    elif rng.random() < lit_frac:
        # lit window: realistic warm CFL/tungsten interior band + curtain silhouette
        cfl = emis_cfl_band(N, x0, y0, x1, y1, rng)
        cur = Mask(N)
        if rng.random() < 0.5:
            for i in range(rng.randint(2, 4)):
                xx = x0 + int(W * (0.15 + 0.25 * i))
                cur.rect([xx, y0 + 4, xx + int(W * 0.10), y1 - 4], fill=200)
        else:
            cur.rect([x0, y1 - int(H * 0.32), x1, y1], fill=215)
        cm = cur.array() * gm
        canvas.emissive = canvas.emissive * (1 - gm[:, :, None]) + \
            (cfl * (1 - 0.72 * cm[:, :, None])) * gm[:, :, None]

    # --- AC box beside/below the window
    if ac_frac > 0 and rng.random() < ac_frac:
        ax0 = x1 + 16 if x1 + 110 < N else x0 - 106
        ay0 = y1 + 8
        ac = Mask(N)
        ac.rect([ax0, ay0, ax0 + 90, ay0 + 40])
        acm = ac.array()
        canvas.paint(acm, color=hexc("#b9bdb9"), rough=0.62, height=0.12, detail=1.0, feather=0.5)
        gl = Mask(N)
        for gy_ in range(ay0 + 7, ay0 + 34, 5):
            gl.line([(ax0 + 6, gy_), (ax0 + 84, gy_)], width=2, fill=190)
        canvas.albedo *= (1 - (gl.array() * acm)[:, :, None] * 0.4)
        canvas.apply_ao(ao_under(acm, 3, 2, N), 0.5)
        st = rng.randint(0, 2)
        streak(canvas, int(ax0 + 20 + st * 50), ay0 + 42, 60, 4, 0.35, rng, tint_brown=True)

    # --- weather streaks from sill corners
    if rng.random() < 0.7:
        streak(canvas, x0 - 8, y1 + 10, int(40 + rng.randint(0, 60)), 4, 0.3, rng)
    if rng.random() < 0.6:
        streak(canvas, x1 + 6, y1 + 10, int(30 + rng.randint(0, 50)), 3, 0.25, rng)
    return x0, y0, x1, y1


def jharokha(canvas: TileCanvas, cx: int, floor_base_row: int, rng,
             pink_lin, stone_lin, lit_frac=0.3):
    """Arched jharokha balcony: cusped arch recess, railing, brackets, crown."""
    N = canvas.N
    W, H = 190, 226
    y1 = floor_base_row - 52           # railing base
    y0 = y1 - H
    # --- arch recess (cusped/pointed arch shape)
    pts = []
    apex = y0 + 8
    arch_h = 118
    import math
    for i in range(41):
        t = i / 40.0
        th = -math.pi / 2 + t * math.pi  # -90..+90
        r = (W / 2) * (0.55 + 0.45 * abs(math.cos(th)) ** 0.8)
        cusp = 5.0 * abs(math.sin(4.5 * th))
        x = cx + (r + cusp) * math.cos(th) * (1.0 if th >= 0 else 1.0)
        y = apex + arch_h * (1 - abs(math.cos(th)) ** 1.35)
        pts.append((x, y))
    # close down the sides to the railing line
    poly = [(cx - W / 2 - 6, y1), (cx - W / 2 - 6, y0 + arch_h)] + pts + \
           [(cx + W / 2 + 6, y0 + arch_h), (cx + W / 2 + 6, y1)]
    recess = Mask(N)
    recess.polygon(poly)
    recm = recess.array()
    canvas.paint(recm, height=-0.10, detail=1.0)
    # dark interior (V0.15: lifted from #241c16 so the recess reads as a shaded
    # balcony in daylight instead of a black void at 30 m)
    canvas.albedo *= (1 - recm[:, :, None] * 0.55)
    inner_dark = np.array(hexc("#43392e"), np.float32)
    canvas.albedo = canvas.albedo * (1 - recm[:, :, None]) + inner_dark[None, None, :] * recm[:, :, None]
    canvas.rough = canvas.rough * (1 - recm) + 0.85 * recm

    # small pane grid inside arch
    pane = Mask(N)
    py0 = y0 + int(arch_h * 0.55)
    for r_ in range(2):
        for c_ in range(3):
            px0 = cx - 60 + c_ * 42
            py = py0 + r_ * 34
            pane.rect([px0, py, px0 + 32, py + 26], fill=150)
    pm = pane.array() * recm
    canvas.rough = canvas.rough * (1 - pm) + 0.12 * pm
    # V0.15: paint panes as sky-reflecting slate glass (readable at 30 m)
    glass_pane = np.array(hexc("#42536b"), np.float32)
    canvas.albedo = np.clip(
        canvas.albedo * (1 - pm[:, :, None]) + glass_pane[None, None, :] * pm[:, :, None] * 1.35, 0, 1)
    if rng.random() < lit_frac:
        e = emis_warm(rng) * (0.75 + 0.4 * rng.uniform(0, 1))
        canvas.emissive = canvas.emissive * (1 - pm[:, :, None]) + e[None, None, :] * pm[:, :, None]

    # --- carved arch ring (border following the arch, simplified as stroke band)
    ring = Mask(N)
    ring.polygon(poly)
    ring2 = Mask(N)
    inner_poly = [(x - 6, y - 6) for x, y in poly]
    ring2.polygon([(cx - W / 2 + 2, y1 - 2), (cx - W / 2 + 2, y0 + arch_h - 6)] +
                  [(x, y + 8) for x, y in pts[6:-6]] +
                  [(cx + W / 2 - 2, y0 + arch_h - 6), (cx + W / 2 - 2, y1 - 2)])
    ringm = np.clip(ring.array() - ring2.array(), 0, 1)
    canvas.paint(ringm, color=np.array(stone_lin, np.float32), rough=0.6, height=0.025, detail=1.0, feather=0.8)

    # --- railing: balusters + top rail
    rail = Mask(N)
    rail.rect([cx - W // 2 + 4, y1 - 36, cx + W // 2 - 4, y1 - 30], fill=255)
    for b in range(9):
        bx = cx - W // 2 + 12 + b * ((W - 24) // 8)
        rail.rect([bx - 2, y1 - 30, bx + 2, y1 - 4], fill=220)
    rail.rect([cx - W // 2, y1 - 4, cx + W // 2, y1], fill=255)
    railm = rail.array()
    canvas.paint(railm, color=np.array(pink_lin, np.float32) * 1.12, rough=0.65, height=0.06, detail=1.0, feather=0.5)
    canvas.apply_ao(ao_under(railm, 4, 2, N), 0.4)

    # --- brackets under the balcony
    br = Mask(N)
    for b in range(3):
        bx = cx - W // 2 + 18 + b * ((W - 36) // 2)
        br.polygon([(bx, y1), (bx + 26, y1), (bx + 13, y1 + 20)])
    canvas.paint(br.array(), color=np.array(pink_lin, np.float32) * 0.9, rough=0.7, height=0.05, detail=1.0)

    # --- crown band + merlons above the arch
    cr = Mask(N)
    cr.rect([cx - W // 2 - 10, y0 - 26, cx + W // 2 + 10, y0 - 16])
    for k in range(5):
        mx = cx - W // 2 - 4 + k * ((W + 8) // 4)
        cr.rect([mx, y0 - 34, mx + 12, y0 - 26], fill=200)
    canvas.paint(cr.array(), color=np.array(stone_lin, np.float32), rough=0.6, height=0.035, detail=1.0)
    canvas.apply_ao(ao_under(cr.array(), 3, 2, N), 0.4)
    return


def floor_band(canvas: TileCanvas, band_col, band_h=12, rows=(0, 256), rough=0.68,
               grime=True, stone=True):
    """Cornice/slab band centered on a floor line (wraps in y for the seam band)."""
    N = canvas.N
    for row in rows:
        m = Mask(N)
        m.rect([-8, row - band_h // 2, N + 8, row + band_h // 2])
        bm = m.array()
        col = np.array(band_col, np.float32) if stone else None
        canvas.paint(bm, color=col, rough=rough, height=0.035, detail=1.0, feather=0.5)
        # thin shadow line right under the band (grime wash below ledges)
        if grime:
            g = np.roll(blur(bm, 2.0), band_h // 2 + 4, 0)
            gm = np.clip(g, 0, 1) * 0.22
            canvas.albedo *= (1 - gm[:, :, None])
            canvas.add_rough(0.04, gm)


def grime_base(canvas: TileCanvas, rng, strength=0.30, length_px=44):
    """Dark grime gradient at the module seam (v=0), symmetric so stacking sears."""
    N = canvas.N
    n = spectral_noise(N, rng, beta=1.9, fmin=2, aniso_x=2.2, aniso_y=1.0)
    prof = np.zeros(N, np.float32)
    for i in range(length_px):
        prof[i] = (1 - i / length_px) ** 1.6
        prof[N - 1 - i] = (1 - i / length_px) ** 1.6
    m = prof[None, :] * 0  # placeholder, unused
    grad = np.maximum(prof[:, None], np.zeros((N, N), np.float32))
    g = np.clip(grad * (0.55 + 0.9 * n), 0, 1) * strength
    canvas.add_grime(g, strength=0.55, rough_delta=0.07)


def sun_fade(canvas: TileCanvas, rng, amount=0.05):
    n = spectral_noise(canvas.N, rng, beta=2.6, fmin=1)
    canvas.albedo *= (1 - amount + 2 * amount * n)[:, :, None]


def weathering(canvas: TileCanvas, rng, strength=0.10):
    """Subtle blotchy weathering over the whole wall (sun fade + dust)."""
    n = spectral_noise(canvas.N, rng, beta=2.0, fmin=2)
    canvas.albedo *= (1 - strength + 2 * strength * n)[:, :, None]
    canvas.add_rough(0.05 * (n - 0.5) * 2, np.ones_like(n))


# ----------------------------------------------------------------- tile builders

def base_plaster_tile(tile_id: str, mat, tint, tint_strength, rng_extra=0.0):
    c = TileCanvas(TILE := 512, seed=tile_id, mpp=(4.0 / 512, 6.4 / 512))
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    # re-tint per tile id
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(tint, np.float32), tint_strength)
    return c


def tile_pink_plain(mat, v2=False):
    tid = "pink_plain_v2" if v2 else "pink_plain"
    rng = rng_for(tid)
    pink = hexc("#cc7f6c") if not v2 else hexc("#c77865")
    c = base_plaster_tile(tid, mat, pink, 0.84)
    # Stone-course ashlar banding (visible at 4 m, subtle at 100 m)
    stone_courses(c, rng, course_h=32, block_w=64, mortar_dark=0.17, var=0.065, depth=-0.007)
    sun_fade(c, rng, amount=0.065)
    trim_col = hexc("#efe2cc") if not v2 else hexc("#ead8bc")
    floor_band(c, trim_col, band_h=14)
    # Jaipur chuna-white lime-painted border line below cornice
    chuna = Mask(512)
    for row in (0, 256):
        chuna.rect([-4, row + 12, 516, row + 15])
        chuna.rect([-4, row - 15, 516, row - 12])
    c.paint(chuna.array(), color=hexc("#f4ecdc"), rough=0.72, height=0.008, detail=0.6)
    # 2 windows per floor for richer 4 m architectural rhythm + realistic lit clustering
    for f, base_row in ((0, 512), (1, 256)):
        floor_lit = 0.58 if (f == (1 if v2 else 0)) else 0.14
        for cx in (148 + int(rng.randint(-12, 12)), 364 + int(rng.randint(-12, 12))):
            indian_window(c, cx, base_row, rng, w_px=126, h_px=124,
                          shutter_frac=0.32 if v2 else 0.16,
                          lit_frac=floor_lit, ac_frac=0.16 if f == 0 else 0.06,
                          frame_col=hexc("#f2e8d4"))
    # Extra vertical rain/dust weathering streaks from cornice
    for _ in range(5):
        streak(c, int(rng.randint(16, 496)), int(rng.choice([14, 270])),
               int(rng.randint(55, 115)), int(rng.randint(3, 6)), 0.34, rng, tint_brown=True)
    weathering(c, rng, 0.11)
    grime_base(c, rng, strength=0.34)
    return c


def tile_pink_jharokha(mat):
    tid = "pink_jharokha"
    rng = rng_for(tid)
    pink = hexc("#bf725e")
    stone = hexc("#ebd1b2")
    c = base_plaster_tile(tid, mat, pink, 0.86)
    stone_courses(c, rng, course_h=32, block_w=64, mortar_dark=0.18, var=0.07, depth=-0.008)
    sun_fade(c, rng, amount=0.06)
    floor_band(c, stone, band_h=14)
    # Chuna-white Jaipur heritage framing band
    chuna = Mask(512)
    for row in (0, 256):
        chuna.rect([-4, row + 13, 516, row + 16])
    c.paint(chuna.array(), color=hexc("#f5eedf"), rough=0.7, height=0.01, detail=0.7)
    for f, base_row in ((0, 512), (1, 256)):
        cx = 256 + int(rng.randint(-20, 20))
        jharokha(c, cx, base_row, rng, pink, stone, lit_frac=0.45 if f == 1 else 0.18)
        # Flanking blind recessed arches (Jaipur haveli rhythm)
        for sx in (64, 448):
            m = Mask(512)
            m.rect([sx - 28, base_row - 165, sx + 28, base_row - 70])
            sm = m.array()
            c.paint(sm, color=np.array(pink, np.float32) * 0.78, rough=0.82, height=-0.03, detail=0.9, feather=0.6)
            fr = Mask(512)
            fr.rect([sx - 32, base_row - 169, sx + 32, base_row - 66])
            c.paint(np.clip(fr.array() - sm, 0, 1), color=hexc("#f2e5ce"), rough=0.72, height=0.012, detail=0.8)
    for _ in range(4):
        streak(c, int(rng.randint(20, 492)), int(rng.choice([16, 272])),
               int(rng.randint(60, 120)), 4, 0.34, rng, tint_brown=True)
    weathering(c, rng, 0.11)
    grime_base(c, rng, strength=0.35)
    return c


def tile_plaster_cream(mat):
    tid = "plaster_cream"
    rng = rng_for(tid)
    cream = hexc("#e6d3a6")
    c = base_plaster_tile(tid, mat, cream, 0.85)
    sun_fade(c, rng)
    floor_band(c, hexc("#efe0bb"))
    for f, base_row in ((0, 512), (1, 256)):
        for cx in (150 + int(rng.randint(-14, 14)), 362 + int(rng.randint(-14, 14))):
            indian_window(c, cx, base_row, rng, w_px=130, shutter_frac=0.28,
                          lit_frac=0.35, ac_frac=0.12 if f == 0 else 0.0)
    weathering(c, rng, 0.09)
    grime_base(c, rng)
    return c


def tile_plaster_pastel(mat):
    tid = "plaster_pastel"
    rng = rng_for(tid)
    pastel = hexc("#b0ccc4") if rng_for(tid).random() < 0.5 else hexc("#b0ccc4")
    c = base_plaster_tile(tid, mat, pastel, 0.85)
    # per-floor hue variation like repainted floors
    c.albedo[:256] *= np.array([1.03, 0.99, 0.99], np.float32)[None, None, :]
    sun_fade(c, rng)
    floor_band(c, hexc("#d8e4dc"))
    for f, base_row in ((0, 512), (1, 256)):
        cx = 256 + int(rng.randint(-40, 40))
        indian_window(c, cx, base_row, rng, shutter_frac=0.22, lit_frac=0.35,
                      ac_frac=0.15 if f == 0 else 0.0, frame_col=hexc("#f2efe4"))
        # drying clothes on a line on the upper floor
        if f == 1 and rng.random() < 0.75:
            ly = base_row - 96
            ln = Mask(512)
            ln.line([(cx + 96, ly), (cx + 232 if cx + 232 < 500 else 505, ly)], width=2, fill=220)
            canvas_albedo_line = ln.array()
            c.albedo *= (1 - canvas_albedo_line[:, :, None] * 0.5)
            clothes_cols = [hexc("#c25b52"), hexc("#4f74a8"), hexc("#d9c96a"), hexc("#7a9e6d")]
            for i in range(rng.randint(2, 4)):
                x = cx + 104 + i * 42
                col = clothes_cols[int(rng.randint(0, len(clothes_cols)))]
                cl = Mask(512)
                cl.polygon([(x, ly), (x + 30, ly + 3), (x + 30, ly + 46), (x + 3, ly + 46)])
                c.paint(cl.array(), color=np.array(col) * (0.85 + 0.3 * rng.uniform(0, 1)),
                        rough=0.82, height=0.02, detail=0.7, feather=0.4)
    weathering(c, rng, 0.08)
    grime_base(c, rng)
    return c


def tile_shopfront(mat, v2=False):
    tid = "shopfront_v2" if v2 else "shopfront"
    rng = rng_for(tid)
    cream = hexc("#ded0b2") if not v2 else hexc("#e6d8ac")
    c = base_plaster_tile(tid, mat, cream, 0.85)
    sun_fade(c, rng)
    # upper floor (rows 0..255): plaster + 2 windows + painted sign strip
    floor_band(c, hexc("#e9d9b4"))
    for cx in (150 + int(rng.randint(-10, 10)), 362 + int(rng.randint(-10, 10))):
        indian_window(c, cx, 256, rng, w_px=126, shutter_frac=0.2, lit_frac=0.4,
                      frame_col=hexc("#efe8d5"))
    if not v2:
        # small painted strip on the upper floor top
        sign_strip(c, rng, rows=(16, 52), cols=(26, 486), n_glyphs=7, glyph_h=22)
    # ground floor: sign band + rolling shutter + plinth
    sign_strip(c, rng, rows=(268, 306), cols=(10, 502), n_glyphs=6, glyph_h=26, big=True)
    awning(c, rng, enabled=v2)
    rolling_shutter(c, rng, rows=(314, 494))
    plinth(c, rng, rows=(494, 512))
    weathering(c, rng, 0.09)
    grime_base(c, rng, strength=0.22)
    return c


def sign_strip(c: TileCanvas, rng, rows, cols, n_glyphs, glyph_h, big=False):
    """Painted signage band with abstract glyph blocks (no real text)."""
    N = c.N
    y0, y1 = rows
    x0, x1 = cols
    pal = [hexc("#8f2f28"), hexc("#2f5e3a"), hexc("#2c4a72"), hexc("#7a2f4f"), hexc("#8a5a1e")]
    bg = np.array(pal[int(rng.randint(0, len(pal)))], np.float32)
    m = Mask(N)
    m.rect([x0, y0, x1, y1])
    c.paint(m.array(), color=bg * (0.9 + 0.2 * rng.uniform(0, 1)),
            rough=0.55, height=0.012, detail=0.8, feather=0.4)
    bd = Mask(N)
    bd.rect([x0, y0, x1, y0 + 3])
    bd.rect([x0, y1 - 3, x1, y1])
    c.albedo *= (1 - (bd.array() * 0.4)[:, :, None])
    # glyph blocks
    lit = rng.random() < 0.6
    glyph_col = hexc("#f2e6c8")
    gw = (x1 - x0 - 16) // n_glyphs
    for i in range(n_glyphs):
        gx0 = x0 + 8 + i * gw + int(rng.randint(-2, 3))
        gy0 = y0 + (y1 - y0 - glyph_h) // 2 + int(rng.randint(-2, 3))
        g = Mask(N)
        for b in range(3):
            bw = int(gw * (0.16 + 0.20 * rng.uniform(0, 1)))
            bh = int(glyph_h * (0.16 + 0.24 * rng.uniform(0, 1)))
            bx = gx0 + int((gw - bw) * rng.uniform(0.1, 0.7))
            by = gy0 + int((glyph_h - bh) * rng.uniform(0.1, 0.8))
            g.rect([bx, by, bx + bw, by + bh], fill=255)
        gm = g.array()
        c.paint(gm, color=glyph_col, rough=0.5, height=0.018, detail=0.5)
        if lit:
            e = emis_warm(rng) * 0.85
            c.emissive = c.emissive * (1 - gm[:, :, None]) + e[None, None, :] * gm[:, :, None]


def awning(c: TileCanvas, rng, enabled=True):
    if not enabled:
        return
    N = c.N
    y0, y1 = 306, 340
    stripe_a = hexc("#c8443a")
    stripe_b = hexc("#efe6d4")
    m = Mask(N)
    m.rect([4, y0, N - 4, y1])
    base = m.array()
    st = Mask(N)
    for i, x in enumerate(range(0, N, 34)):
        st.rect([x, y0, x + 17, y1], fill=255)
    stripes = st.array() * base
    c.paint(base, color=stripe_b, rough=0.8, height=0.05, detail=1.0, feather=0.5)
    c.paint(stripes, color=stripe_a, rough=0.8, detail=1.0)
    # scalloped bottom edge
    cut = Mask(N)
    for x in range(0, N, 26):
        cut.ellipse([x, y1 - 6, x + 26, y1 + 8])
    cm = cut.array()
    keep = base * (1 - cm)
    # erase below by painting transparent: approximate by darkening to shadow
    c.albedo *= (1 - (base * (1 - keep))[:, :, None] * 0.9) + (base * (1 - keep))[:, :, None] * 0.08
    c.apply_ao(ao_under(keep, 6, 3, N), 0.45)


def rolling_shutter(c: TileCanvas, rng, rows=(314, 494)):
    """Ground-floor rolling shutter: horizontal slats, side rails, rust at bottom."""
    N = c.N
    y0, y1 = rows
    x0, x1 = 16, N - 16
    m = Mask(N)
    m.rect([x0, y0, x1, y1])
    sm = m.array()
    painted = rng.random() < 0.55
    base_col = hexc("#8b98a8") if painted else hexc("#9aa0a2")
    c.paint(sm, color=base_col, rough=0.42, height=0.0, detail=1.0, feather=0.4)
    # slat corrugation via numpy rows
    slat = 7
    yy = np.arange(N)
    slat_profile = ((yy % slat) / slat).astype(np.float32)
    band = (slat_profile < 0.5).astype(np.float32)
    rows_ = np.zeros((N, N), np.float32)
    rows_[:] = band[:, None]
    slats = rows_ * sm
    c.albedo *= (1 - slats[:, :, None] * 0.28)
    c.rough = c.rough * (1 - slats * 0.0)  # metal smooth
    # height ribs
    c.height = c.height * (1 - sm) + (slat_profile - 0.5) * 0.016 * sm
    c.detail = np.maximum(c.detail, sm)
    if painted:
        # worn paint patches showing silver metal
        n = spectral_noise(N, rng, beta=2.2, fmin=6)
        worn = np.clip((n - 0.62) * 4, 0, 1) * sm
        c.paint(worn, color=hexc("#a8aca8"), rough=0.45, detail=0.4, feather=1.5)
    # rust at the bottom + along rails
    rust = np.clip((np.arange(N)[:, None] / N - 0.88) * 8, 0, 1)
    rn = spectral_noise(N, rng, beta=2.0, fmin=4)
    rustm = np.clip(rust * (rn * 1.6 - 0.35), 0, 1) * sm
    c.paint(rustm, color=hexc("#9a5a30"), rough=0.8, detail=0.3, feather=1.2)
    # side guide rails
    rail = Mask(N)
    rail.rect([x0 - 8, y0 - 4, x0 + 2, y1 + 4])
    rail.rect([x1 - 2, y0 - 4, x1 + 8, y1 + 4])
    c.paint(rail.array(), color=hexc("#5c6062"), rough=0.5, height=-0.03, detail=1.0, feather=0.5)
    # bottom lock box
    lb = Mask(N)
    lb.rect([N // 2 - 34, y1 - 26, N // 2 + 34, y1 - 2])
    c.paint(lb.array(), color=hexc("#6a6e70"), rough=0.5, height=0.02, detail=1.0)
    # night glow strip behind the shutter gaps
    if rng.random() < 0.7:
        e = emis_warm(rng) * 0.5
        glow = Mask(N)
        glow.rect([x0 + 8, y1 - 18, x1 - 8, y1 - 6])
        gm = glow.array() * sm
        c.emissive = c.emissive * (1 - gm[:, :, None]) + e[None, None, :] * gm[:, :, None]


def plinth(c: TileCanvas, rng, rows=(494, 512)):
    N = c.N
    y0, y1 = rows
    m = Mask(N)
    m.rect([-4, y0, N + 4, y1])
    pm = m.array()
    c.paint(pm, color=hexc("#6e6459"), rough=0.85, height=0.01, detail=0.6, feather=0.6)
    c.albedo *= (1 - 0.25 * pm[:, :, None])  # extra dark
    # the band must wrap y (it touches the seam) -> ensure symmetric top edge too
    top = Mask(N)
    top.rect([-4, 0, N + 4, y1 - y0 - 2])
    tp = top.array()
    c.paint(tp, color=hexc("#6e6459"), rough=0.85, height=0.01, detail=0.6, feather=0.6)
    c.albedo *= (1 - 0.25 * tp[:, :, None])


def tile_commercial(mat):
    tid = "commercial"
    rng = rng_for(tid)
    c = base_plaster_tile(tid, mat, hexc("#d8cbb4"), 0.85)
    sun_fade(c, rng)
    floor_band(c, hexc("#e6d6b2"))
    # upper floor: 2 windows + painted sign strip under the cornice
    for cx in (150 + int(rng.randint(-10, 10)), 362 + int(rng.randint(-10, 10))):
        indian_window(c, cx, 256, rng, w_px=130, shutter_frac=0.15, lit_frac=0.4,
                      frame_col=hexc("#efe8d5"))
    sign_strip(c, rng, rows=(28, 60), cols=(22, 490), n_glyphs=6, glyph_h=20)
    # ground floor: glass shopfront with interior glow
    shop_glass(c, rng, rows=(300, 494))
    plinth(c, rng, rows=(494, 512))
    weathering(c, rng, 0.08)
    grime_base(c, rng, strength=0.2)
    return c


def shop_glass(c: TileCanvas, rng, rows=(300, 494)):
    """Large glass display windows with visible interior + warm glow."""
    N = c.N
    y0, y1 = rows
    glass_col = hexc("#2c3640")
    frame_col = hexc("#4c4842")
    # sign band above the glass
    sign_strip(c, rng, rows=(266, 294), cols=(12, 500), n_glyphs=5, glyph_h=20)
    # mullion grid: 3 bays
    bayw = (N - 40) // 3
    for b in range(3):
        bx0, bx1 = 20 + b * bayw, 20 + (b + 1) * bayw - 8
        m = Mask(N)
        m.rect([bx0, y0, bx1, y1])
        gm = m.array()
        c.paint(gm, color=glass_col, rough=0.10, height=-0.06, detail=1.0, feather=0.6)
        # interior silhouettes (shelves)
        inter = Mask(N)
        inter.rect([bx0 + 8, y1 - 74, bx1 - 8, y1 - 60])
        inter.rect([bx0 + 14, y0 + 36, bx0 + 30, y1 - 80])
        im_ = inter.array() * gm
        c.albedo = c.albedo * (1 - im_[:, :, None]) + np.array(hexc("#1c2126"))[None, None, :] * im_[:, :, None]
        c.rough = c.rough * (1 - im_) + 0.3 * im_
        # warm interior glow
        e = emis_warm(rng) * (0.45 + 0.4 * rng.uniform(0, 1))
        glow = gm * (1 - im_ * 0.5)
        c.emissive = c.emissive * (1 - glow[:, :, None]) + e[None, None, :] * glow[:, :, None]
        # frame
        fr = Mask(N)
        fr.rect([bx0 - 6, y0 - 6, bx1 + 6, y0])
        fr.rect([bx0 - 6, y1, bx1 + 6, y1 + 6])
        fr.rect([bx0 - 6, y0, bx0, y1])
        fr.rect([bx1, y0, bx1 + 6, y1])
        c.paint(fr.array(), color=frame_col, rough=0.55, height=0.02, detail=1.0)
    # reflections
    refl = Mask(N)
    for i in range(4):
        x = 40 + i * 128
        refl.polygon([(x, y0), (x + 20, y0), (x + 52, y1), (x + 32, y1)], fill=60)
    c.albedo = np.clip(c.albedo * (1 + 0.5 * refl.array()[:, :, None]), 0, 1)


def tile_office_glass(mat):
    tid = "office_glass"
    rng = rng_for(tid)
    c = TileCanvas(512, seed=tid)
    conc = hexc("#b3ada0")
    # concrete spandrel base + mullion grid
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(conc, np.float32), 0.7)
    sun_fade(c, rng)
    glass_grid(c, rng, mullion_step=128, spandrel_h=30)
    weathering(c, rng, 0.05)
    return c


def glass_grid(c: TileCanvas, rng, mullion_step=128, spandrel_h=30):
    """Curtain wall: spandrel bands at floor lines, mullions, glass/curtain/blind panels."""
    N = c.N
    conc_col = hexc("#9d968a")
    mull_col = hexc("#3c4046")
    glass_col = hexc("#3a4a56")
    # spandrel bands (concrete) at rows 256 and the seam
    for row in (256, 0):
        m = Mask(N)
        m.rect([-4, row - spandrel_h // 2, N + 4, row + spandrel_h // 2])
        c.paint(m.array(), color=conc_col, rough=0.8, height=0.015, detail=1.0, feather=0.6)
    # mullions
    mul = Mask(N)
    for x in range(0, N + 1, mullion_step):
        mul.rect([x - 3, 0, x + 3, N])
    mm = mul.array()
    c.paint(mm, color=mull_col, rough=0.5, height=0.01, detail=1.0)
    # panels
    y_lo = spandrel_h // 2
    for bi in range(N // mullion_step):
        x0, x1 = bi * mullion_step + 4, (bi + 1) * mullion_step - 4
        for f, (py0, py1) in enumerate([(y_lo, 256 - spandrel_h // 2), (256 + y_lo, N - y_lo)]):
            kind = rng.choice(["glass", "curtain", "blind", "glass"], p=[0.42, 0.22, 0.2, 0.16])
            panel = Mask(N)
            panel.rect([x0, py0, x1, py1])
            pm = panel.array()
            if kind == "glass":
                gy = np.linspace(0, 1, py1 - py0)[:, None, None]  # (H,1,1)
                col = np.zeros((N, N, 3), np.float32)
                col[py0:py1, x0:x1, :] = np.array(glass_col, np.float32)[None, None, :] * (1.35 - 0.7 * gy)
                c.paint(pm, color=None)
                c.albedo = c.albedo * (1 - pm[:, :, None]) + col * pm[:, :, None]
                c.rough = c.rough * (1 - pm) + 0.08 * pm
                c.height = c.height * (1 - pm) + (-0.05) * pm
                c.detail = np.maximum(c.detail, pm)
            elif kind == "curtain":
                col = hexc("#b09876")
                c.paint(pm, color=col, rough=0.72, height=-0.03, detail=0.8, feather=0.4)
                fold = Mask(N)
                for fx in range(x0 + 8, x1, 12):
                    fold.line([(fx, py0), (fx, py1)], width=3, fill=120)
                c.albedo *= (1 - (fold.array() * pm)[:, :, None] * 0.3)
            else:  # blind
                c.paint(pm, color=hexc("#c4c0b4"), rough=0.6, height=-0.03, detail=0.8, feather=0.4)
                bl = Mask(N)
                for by in range(py0 + 6, py1 - 4, 7):
                    bl.line([(x0 + 2, by), (x1 - 2, by)], width=2, fill=150)
                c.albedo *= (1 - (bl.array() * pm)[:, :, None] * 0.22)
            # lit at night
            if kind != "glass" or rng.random() < 0.25:
                if rng.random() < 0.38:
                    e = emis_warm(rng) * (0.5 + 0.5 * rng.uniform(0, 1))
                    if kind == "glass" and rng.random() < 0.6:
                        sil = Mask(N)
                        for i in range(2):
                            sx = x0 + int((x1 - x0) * (0.2 + 0.4 * i))
                            sil.rect([sx, py1 - 34, sx + 12, py1 - 4], fill=200)
                        pm2 = pm * (1 - sil.array() * 0.8)
                        c.emissive = c.emissive * (1 - pm2[:, :, None]) + e[None, None, :] * pm2[:, :, None]
                    else:
                        c.emissive = c.emissive * (1 - pm[:, :, None]) + e[None, None, :] * pm[:, :, None] * 0.8


def tile_red_sandstone(mat):
    tid = "red_sandstone"
    rng = rng_for(tid)
    red = hexc("#96442e")
    cream = hexc("#e8d9b0")
    c = base_plaster_tile(tid, mat, red, 0.88)
    sun_fade(c, rng)
    # carved bands + cream inlay at floor lines
    N = c.N
    for row in (0, 256):
        band = Mask(N)
        band.rect([-4, row - 16, N + 4, row + 16])
        c.paint(band.array(), color=hexc("#a3523a"), rough=0.62, height=0.03, detail=1.0, feather=0.6)
        groove = Mask(N)
        groove.rect([-4, row - 8, N + 4, row - 5])
        groove.rect([-4, row + 5, N + 4, row + 8])
        c.albedo *= (1 - (groove.array() * 0.45)[:, :, None])
        c.height = c.height * (1 - groove.array()) + (-0.012) * groove.array()
        inlay = Mask(N)
        inlay.rect([-4, row - 21, N + 4, row - 17])
        c.paint(inlay.array(), color=cream, rough=0.55, height=0.026, detail=0.9, feather=0.5)
        # merlon-ish dentils under the band
        d = Mask(N)
        for x in range(8, N - 16, 32):
            d.rect([x, row + 17, x + 16, row + 24], fill=200)
        c.paint(d.array(), color=hexc("#a85b40"), rough=0.65, height=0.022, detail=0.9, feather=0.5)
    # arched niche windows per floor
    import math
    for f, base_row in ((0, 512), (1, 256)):
        cx = 256 + int(rng.randint(-20, 20))
        W, H, arch = 120, 176, 96
        y1 = base_row - 66
        y0 = y1 - H
        pts = []
        for i in range(33):
            t = i / 32.0
            th = -math.pi / 2 + t * math.pi
            x = cx + (W / 2) * math.cos(th) * (1 + 0.06 * abs(math.sin(5 * th)))
            y = y0 + arch * (1 - abs(math.cos(th)) ** 1.3)
            pts.append((x, y))
        poly = [(cx - W / 2 - 4, y1), (cx - W / 2 - 4, y0 + arch)] + pts + \
               [(cx + W / 2 + 4, y0 + arch), (cx + W / 2 + 4, y1)]
        niche = Mask(N)
        niche.polygon(poly)
        nm = niche.array()
        c.paint(nm, height=-0.07, detail=1.0)
        dark = hexc("#301d16")
        c.albedo = c.albedo * (1 - nm[:, :, None]) + np.array(dark)[None, None, :] * nm[:, :, None]
        c.rough = c.rough * (1 - nm) + 0.8 * nm
        # jali lattice inside
        jali = Mask(N)
        for k in range(-4, 5):
            jali.line([(cx - 70 + k * 18, y0 + 30), (cx + 40 + k * 18, y1)], width=2, fill=140)
            jali.line([(cx - 70 + k * 18, y1), (cx + 40 + k * 18, y0 + 30)], width=2, fill=140)
        jm = jali.array() * nm
        c.albedo = c.albedo * (1 - jm[:, :, None]) + np.array(hexc("#7d4534"))[None, None, :] * jm[:, :, None]
        c.height = c.height * (1 - jm) + (-0.02) * jm
        # carved ring
        ring = Mask(N)
        ring.polygon([(x * 1.0, y) for x, y in poly])
        ring2 = Mask(N)
        ring2.polygon([(cx - W / 2 - 10, y1 + 2), (cx - W / 2 - 10, y0 + arch - 6)] +
                      [(x, y + 6) for x, y in pts[4:-4]] +
                      [(cx + W / 2 + 10, y0 + arch - 6), (cx + W / 2 + 10, y1 + 2)])
        ringm = np.clip(ring.array() - ring2.array(), 0, 1)
        c.paint(ringm, color=hexc("#b06a4c"), rough=0.6, height=0.02, detail=1.0, feather=0.7)
        # sill
        sill = Mask(N)
        sill.rect([cx - W // 2 - 16, y1, cx + W // 2 + 16, y1 + 8])
        c.paint(sill.array(), color=hexc("#b5764f"), rough=0.65, height=0.03, detail=1.0, feather=0.5)
        c.apply_ao(ao_under(sill.array(), 4, 3, N), 0.4)
        if rng.random() < 0.25:
            e = emis_warm(rng) * 0.5
            gm2 = nm * (1 - jm * 0.4)
            c.emissive = c.emissive * (1 - gm2[:, :, None]) + e[None, None, :] * gm2[:, :, None]
    weathering(c, rng, 0.06)
    grime_base(c, rng, strength=0.18)
    return c


def tile_industrial_brick(mat):
    tid = "industrial_brick"
    rng = rng_for(tid)
    c = TileCanvas(512, seed=tid)
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#a1563f"), np.float32), 0.45)
    sun_fade(c, rng)
    # soot
    n = spectral_noise(512, rng, beta=2.1, fmin=2)
    c.albedo *= (1 - 0.22 * n)[:, :, None]
    floor_band(c, hexc("#8b8578"), stone=True, grime=True)
    # steel I-beam lintel lines at floor lines
    N = 512
    beam = Mask(N)
    for row in (0, 256):
        beam.rect([-4, row - 26, N + 4, row - 14])
    c.paint(beam.array(), color=hexc("#5a5c5e"), rough=0.5, height=0.02, detail=1.0, feather=0.5)
    c.apply_ao(ao_under(beam.array(), 6, 3, N), 0.5)
    for f, base_row in ((0, 512), (1, 256)):
        for cx in (148 + int(rng.randint(-8, 8)), 364 + int(rng.randint(-8, 8))):
            steel_window(c, cx, base_row, rng)
    weathering(c, rng, 0.12)
    grime_base(c, rng, strength=0.3)
    return c


def steel_window(c: TileCanvas, cx: int, floor_base_row: int, rng):
    """Industrial multi-pane steel window."""
    N = c.N
    W, H = 158, 148
    y1 = floor_base_row - 56
    y0 = y1 - H
    x0, x1 = cx - W // 2, cx + W // 2
    steel = hexc("#8a9288")
    rev = Mask(N)
    rev.rect([x0 - 6, y0 - 6, x1 + 6, y1 + 6])
    c.paint(rev.array(), height=-0.06, detail=1.0)
    gl = Mask(N)
    gl.rect([x0, y0, x1, y1])
    gm = gl.array()
    col = hexc("#26303a")
    gy = np.linspace(0, 1, H)[:, None, None]  # (H,1,1)
    glass = np.zeros((N, N, 3), np.float32)
    glass[y0:y1, x0:x1, :] = np.array(col, np.float32)[None, None, :] * (1.3 - 0.6 * gy)
    c.paint(gm, color=None)
    c.albedo = c.albedo * (1 - gm[:, :, None]) + glass * gm[:, :, None]
    c.rough = c.rough * (1 - gm) + 0.1 * gm
    c.height = c.height * (1 - gm) + (-0.1) * gm
    c.detail = np.maximum(c.detail, gm)
    # pane bars: 3 cols x 4 rows
    bars = Mask(N)
    for i in range(1, 3):
        bx = x0 + int(W * i / 3)
        bars.rect([bx - 1, y0, bx + 1, y1])
    for i in range(1, 4):
        by = y0 + int(H * i / 4)
        bars.rect([x0, by - 1, x1, by + 1])
    bm = bars.array() * gm
    c.paint(bm, color=steel, rough=0.5, height=-0.07, detail=1.0)
    # outer frame
    fr = Mask(N)
    fr.rect([x0 - 4, y0 - 4, x1 + 4, y1 + 4])
    inner = Mask(N)
    inner.rect([x0, y0, x1, y1])
    frm = np.clip(fr.array() - inner.array(), 0, 1)
    c.paint(frm, color=steel, rough=0.5, height=0.012, detail=1.0)
    # concrete sill
    sill = Mask(N)
    sill.rect([x0 - 14, y1, x1 + 14, y1 + 8])
    c.paint(sill.array(), color=hexc("#9a948a"), rough=0.85, height=0.02, detail=1.0, feather=0.5)
    c.apply_ao(ao_under(sill.array(), 4, 3, N), 0.45)
    if rng.random() < 0.3:
        e = emis_warm(rng) * 0.7
        c.emissive = c.emissive * (1 - gm[:, :, None]) + e[None, None, :] * gm[:, :, None] * 0.6
    streak(c, x0 - 4, y1 + 10, 50, 4, 0.28, rng, tint_brown=True)


def tile_ochre_residential(mat):
    tid = "ochre_residential"
    rng = rng_for(tid)
    ochre = hexc("#d4a552")
    terra = hexc("#b0664a")
    c = base_plaster_tile(tid, mat, ochre, 0.86)
    sun_fade(c, rng)
    floor_band(c, terra)
    for f, base_row in ((0, 512), (1, 256)):
        for cx in (150 + int(rng.randint(-12, 12)), 362 + int(rng.randint(-12, 12))):
            indian_window(c, cx, base_row, rng, w_px=132, shutter_frac=0.32,
                          lit_frac=0.35, ac_frac=0.12 if f == 0 else 0.0,
                          frame_col=hexc("#f0e6cc"))
            # terracotta sill course under each window
            sc = Mask(512)
            sc.rect([cx - 92, base_row - 62, cx + 92, base_row - 54])
            c.paint(sc.array(), color=terra, rough=0.72, height=0.014, detail=0.9, feather=0.5)
    weathering(c, rng, 0.09)
    grime_base(c, rng)
    return c


def tile_weathered_white(mat):
    tid = "weathered_white"
    rng = rng_for(tid)
    white = hexc("#e2ddd2")
    c = base_plaster_tile(tid, mat, white, 0.88)
    sun_fade(c, rng, 0.04)
    floor_band(c, hexc("#d8d2c4"))
    # damp grey stains
    n = spectral_noise(512, rng, beta=1.8, fmin=2)
    damp = np.clip((n - 0.52) * 3, 0, 1)
    damp = blur(damp, 3)
    c.albedo *= (1 - damp[:, :, None] * 0.42)
    c.rough = np.clip(c.rough + damp * 0.05, 0, 0.98)
    # chipped patches revealing grey undercoat
    chip = np.clip((spectral_noise(512, rng, beta=2.6, fmin=6, fmax=90) - 0.66) * 5, 0, 1)
    chipm = blur(chip, 1.0)
    c.paint(chipm, color=hexc("#a29a8c"), rough=0.9, detail=0.4, feather=1.2)
    for f, base_row in ((0, 512), (1, 256)):
        for cx in (150 + int(rng.randint(-12, 12)), 362 + int(rng.randint(-12, 12))):
            indian_window(c, cx, base_row, rng, w_px=132, shutter_frac=0.24,
                          lit_frac=0.3, ac_frac=0.1 if f == 0 else 0.0,
                          frame_col=hexc("#d9d2c2"))
    # algae tint near the base grime
    alg = spectral_noise(512, rng, beta=2.0, fmin=3)
    prof = np.zeros(512, np.float32)
    for i in range(60):
        prof[i] = (1 - i / 60) ** 2
        prof[511 - i] = (1 - i / 60) ** 2
    algae = np.clip(prof[:, None] * (alg - 0.35) * 2.0, 0, 1)
    c.albedo = np.clip(c.albedo * (1 + algae[:, :, None] * np.array([-0.12, 0.02, -0.10], np.float32)), 0, 1)
    weathering(c, rng, 0.06)
    grime_base(c, rng, strength=0.34)
    return c


def tile_tin_shed(mat):
    tid = "tin_shed"
    rng = rng_for(tid)
    N = 512
    c = TileCanvas(N, seed=tid)
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#a8aca6"), np.float32), 0.55)
    # vertical corrugation painted into height + albedo shading;
    # period 32 px so an integer number of ribs fits 512 (26 did not divide -> H seam)
    xx = np.arange(N)
    phase = (xx / 32.0 * 2 * np.pi)
    rib = np.sin(phase).astype(np.float32)
    ribs = np.broadcast_to(rib, (N, N)).copy()
    c.height = c.height * 0 + ribs * 0.011
    # detail=1.0: the corrugation is the whole look; a ghost-band from the
    # rolled base normal would leak ~25/255 at the seam otherwise
    c.detail = np.maximum(c.detail, np.ones((N, N), np.float32))
    c.albedo *= (1 - np.clip(ribs, 0, 1)[:, :, None] * 0.10)
    c.rough = np.clip(c.rough + 0.05 * (1 - ribs), 0.05, 0.95)
    # sheet joints every 128 px (wrap-safe x positions)
    joint = Mask(N)
    for x in (0, 128, 256, 384):
        joint.rect([x - 1, 0, x + 1, N])
    jm = joint.array()
    c.albedo *= (1 - jm[:, :, None] * 0.5)
    # BUG (seam): was `(1 - jm * 0)` which zeroes the first term -> groove
    # columns got 2*h-0.004 (doubled rib slope) -> 50/255 normal seam
    c.height = c.height * (1 - jm) + (c.height - 0.004) * jm
    # rivets along joints
    riv = Mask(N)
    for x in (0, 128, 256, 384):
        for y in range(18, N, 42):
            riv.ellipse([x - 2, y - 2, x + 2, y + 2])
    rv = riv.array()
    c.paint(rv, color=hexc("#7d8284"), rough=0.5, height=0.012, detail=0.8, feather=0.3)
    # rust patches (fbm threshold; uniform in y — a bottom-heavy gradient would
    # break vertical stacking of the 2-floor tile)
    rn = spectral_noise(N, rng, beta=2.0, fmin=3)
    rust = np.clip((rn * 1.3 - 0.56) * 4, 0, 1)
    # detail=0: keep the corrugation normal pure (rust is a color change;
    # detail>0 would leak the base-material ghost at the tile seam)
    c.paint(blur(rust, 1.2), color=hexc("#9a5a30"), rough=0.85, detail=0.0, feather=1.0)
    # patch panel with a different tint + border
    if True:
        px, py = int(rng.randint(60, 200)), int(rng.randint(60, 300))
        pw, ph = int(rng.randint(80, 130)), int(rng.randint(60, 100))
        pat = Mask(N)
        pat.rect([px, py, px + pw, py + ph])
        pm = pat.array()
        c.paint(pm, color=hexc("#7f8c84"), rough=0.55, detail=0.6, feather=0.5)
        bd = Mask(N)
        bd.rect([px, py, px + pw, py + 2])
        bd.rect([px, py + ph - 2, px + pw, py + ph])
        bd.rect([px, py, px + 2, py + ph])
        bd.rect([px + pw - 2, py, px + pw, py + ph])
        c.albedo *= (1 - (bd.array() * pm)[:, :, None] * 0.5)
    # louvered vent
    lx, ly = int(rng.randint(300, 400)), int(rng.randint(80, 380))
    lv = Mask(N)
    lv.rect([lx, ly, lx + 58, ly + 42])
    c.paint(lv.array(), color=hexc("#6e7472"), rough=0.5, height=0.02, detail=1.0, feather=0.4)
    sl = Mask(N)
    for y in range(ly + 6, ly + 38, 6):
        sl.line([(lx + 4, y), (lx + 54, y)], width=2, fill=170)
    c.albedo *= (1 - (sl.array() * lv.array())[:, :, None] * 0.45)
    # weathering + grime
    weathering(c, rng, 0.07)
    grime_base(c, rng, strength=0.2)
    return c


def tile_glass_v2(mat):
    tid = "glass_v2"
    rng = rng_for(tid)
    c = TileCanvas(512, seed=tid)
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#9d968a"), np.float32), 0.6)
    sun_fade(c, rng)
    glass_grid(c, rng, mullion_step=256, spandrel_h=24)
    weathering(c, rng, 0.05)
    return c


def tile_brick_v2(mat):
    tid = "brick_v2"
    rng = rng_for(tid)
    c = TileCanvas(512, seed=tid)
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    # painted wash over the brick: brick shows through where worn
    n = spectral_noise(512, rng, beta=2.3, fmin=5, fmax=120)
    worn = np.clip((n - 0.55) * 3.2, 0, 1)
    from materials import _tint
    paint = _tint(c.albedo, np.array(hexc("#a8bcae"), np.float32), 0.9)
    c.albedo[:] = paint * (1 - worn[:, :, None] * 0.85) + c.albedo * worn[:, :, None] * 0.85
    c.rough = np.clip(c.rough + 0.08 * (1 - worn) - 0.05 * worn, 0.05, 0.98)
    sun_fade(c, rng)
    floor_band(c, hexc("#cfd4c8"))
    for f, base_row in ((0, 512), (1, 256)):
        for cx in (150 + int(rng.randint(-10, 10)), 362 + int(rng.randint(-10, 10))):
            indian_window(c, cx, base_row, rng, w_px=132, shutter_frac=0.2,
                          lit_frac=0.35, ac_frac=0.1 if f == 0 else 0.0,
                          frame_col=hexc("#f2ecd8"))
    weathering(c, rng, 0.08)
    grime_base(c, rng)
    return c


# ----------------------------------------------------------------- W12 Atlas V2 new Jaipur families

def tile_pink_deep(mat):
    """Darker terracotta-pink Jaipur heritage facade with heavy jharokha shadow & chuna trim."""
    tid = "pink_deep"
    rng = rng_for(tid)
    pink = hexc("#9e4f3f")
    stone = hexc("#dfc0a0")
    c = base_plaster_tile(tid, mat, pink, 0.88)
    stone_courses(c, rng, course_h=32, block_w=64, mortar_dark=0.22, var=0.08, depth=-0.009)
    sun_fade(c, rng, amount=0.06)
    floor_band(c, stone, band_h=16)
    # Decorative chuna-white geometric border lines + dentils
    chuna = Mask(512)
    for row in (0, 256):
        chuna.rect([-4, row + 14, 516, row + 17])
        chuna.rect([-4, row - 17, 516, row - 14])
        for x in range(8, 512, 32):
            chuna.rect([x, row + 18, x + 12, row + 24], fill=210)
    c.paint(chuna.array(), color=hexc("#f2e6d0"), rough=0.72, height=0.015, detail=0.85)
    for f, base_row in ((0, 512), (1, 256)):
        cx = 256 + int(rng.randint(-14, 14))
        jharokha(c, cx, base_row, rng, pink, stone, lit_frac=0.50 if f == 0 else 0.15)
        # Extra deep cast shadow beneath balcony corbels
        sh = Mask(512)
        sh.rect([cx - 102, base_row - 52, cx + 102, base_row - 26])
        c.albedo *= (1.0 - blur(sh.array(), 4.0)[:, :, None] * 0.42)
    for _ in range(5):
        streak(c, int(rng.randint(20, 492)), int(rng.choice([18, 274])),
               int(rng.randint(65, 130)), 4, 0.36, rng, tint_brown=True)
    weathering(c, rng, 0.12)
    grime_base(c, rng, strength=0.38)
    return c


def tile_marble_inlay(mat):
    """White Makrana marble civic/monument panels with pietra-dura inlay borders."""
    tid = "marble_inlay"
    rng = rng_for(tid)
    N = 512
    marble = hexc("#ebe6dc")
    c = base_plaster_tile(tid, mat, marble, 0.90)
    # Subtle marble veining (periodic anisotropic spectral noise)
    vein = spectral_noise(N, rng, beta=2.1, fmin=2, aniso_x=0.6, aniso_y=2.2)
    v_line = np.exp(-((vein - 0.52) / 0.045) ** 2).astype(np.float32)
    c.albedo *= (1.0 - v_line[:, :, None] * 0.14)
    c.rough = np.clip(c.rough * 0.55 + 0.18, 0.18, 0.55)  # honed marble sheen
    # Large ashlar marble slabs (64x64)
    stone_courses(c, rng, course_h=64, block_w=128, mortar_dark=0.12, var=0.03, depth=-0.005)
    # Floor cornice with dark slate & sandstone inlay strip
    floor_band(c, hexc("#dfd8ca"), band_h=16, rough=0.45)
    inlay_dark = hexc("#5a4d42")
    inlay_gold = hexc("#b88e5a")
    for row in (0, 256):
        in1 = Mask(N)
        in1.rect([-4, row - 22, N + 4, row - 17])
        in1.rect([-4, row + 17, N + 4, row + 22])
        c.paint(in1.array(), color=inlay_dark, rough=0.38, height=0.008, detail=0.8)
        in2 = Mask(N)
        for x in range(16, N, 64):
            in2.polygon([(x, row + 22), (x + 16, row + 30), (x + 32, row + 22), (x + 16, row + 14)])
        c.paint(in2.array(), color=inlay_gold, rough=0.42, height=0.01, detail=0.75)
    # Carved dado panel borders + tall civic arched/framed windows
    for f, base_row in ((0, 512), (1, 256)):
        # Dado panel frame between windows
        dado = Mask(N)
        dado.rect([18, base_row - 60, 494, base_row - 16])
        dado_in = Mask(N)
        dado_in.rect([24, base_row - 54, 488, base_row - 22])
        c.paint(np.clip(dado.array() - dado_in.array(), 0, 1), color=inlay_dark, rough=0.45, height=-0.006, detail=0.8)
        for cx in (148, 364):
            indian_window(c, cx, base_row, rng, w_px=120, h_px=128, sill_m=0.85,
                          frame_col=hexc("#c8b89e"), glass_col=np.array(hexc("#1f2b36"), np.float32),
                          shutter_frac=0.0, lit_frac=0.35 if f == 0 else 0.15, ac_frac=0.0, lintel=True)
    weathering(c, rng, 0.05)
    grime_base(c, rng, strength=0.16)
    return c


def tile_indigo_shop(mat):
    """Indigo-painted Rajasthani shop-house front (ground-floor module, not stacked)."""
    tid = "indigo_shop"
    rng = rng_for(tid)
    N = 512
    indigo = hexc("#3f5c8a")
    c = base_plaster_tile(tid, mat, indigo, 0.88)
    stone_courses(c, rng, course_h=32, block_w=64, mortar_dark=0.14, var=0.05, depth=-0.005)
    sun_fade(c, rng, amount=0.07)
    floor_band(c, hexc("#e8e2d2"), band_h=14)
    # Upper floor: indigo lime-wash + cream-framed Indian windows
    for cx in (150 + int(rng.randint(-10, 10)), 362 + int(rng.randint(-10, 10))):
        indian_window(c, cx, 256, rng, w_px=126, h_px=120, shutter_frac=0.25,
                      lit_frac=0.45, frame_col=hexc("#f2ece0"))
    # Ground floor: painted bazaar signboard + striped awning + indigo shutter + stone plinth
    sign_strip(c, rng, rows=(266, 304), cols=(10, 502), n_glyphs=6, glyph_h=24, big=True)
    awning(c, rng, enabled=True)
    rolling_shutter(c, rng, rows=(336, 494))
    # Tint shutter slightly toward deep indigo-slate
    sh_m = Mask(N)
    sh_m.rect([16, 336, N - 16, 494])
    c.albedo = c.albedo * (1 - sh_m.array()[:, :, None] * 0.25) +         np.array(hexc("#2f476e"), np.float32)[None, None, :] * (sh_m.array()[:, :, None] * 0.25)
    plinth(c, rng, rows=(494, 512))
    weathering(c, rng, 0.09)
    grime_base(c, rng, strength=0.24)
    return c


def tile_painted_brick(mat):
    """Lime-washed brick with peeling ochre/cream color-wash exposing raw brick."""
    tid = "painted_brick"
    rng = rng_for(tid)
    N = 512
    c = TileCanvas(N, seed=tid)
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    # Raw warm red-terracotta brick underneath
    raw_brick = _tint(c.albedo, np.array(hexc("#a85842"), np.float32), 0.55)
    # Peeling lime-cream color-wash on top
    lime_wash = _tint(c.albedo, np.array(hexc("#e6d8be"), np.float32), 0.88)
    n1 = spectral_noise(N, rng, beta=2.1, fmin=3, fmax=90)
    n2 = spectral_noise(N, rng, beta=2.6, fmin=8, fmax=140)
    peel = np.clip(((n1 * 0.65 + n2 * 0.35) - 0.52) * 4.5, 0.0, 1.0)
    peel_b = blur(peel, 0.8)
    c.albedo[:] = lime_wash * (1.0 - peel_b[:, :, None]) + raw_brick * peel_b[:, :, None]
    # Peeling edge shadow & height step
    edge = np.clip(blur(peel_b, 2.0) - peel_b, 0.0, 1.0) * 2.5
    c.albedo *= (1.0 - np.clip(edge, 0, 1)[:, :, None] * 0.28)
    c.rough = np.clip(c.rough + 0.06 * peel_b, 0.08, 0.98)
    sun_fade(c, rng, amount=0.05)
    floor_band(c, hexc("#cfc2aa"), band_h=12)
    for f, base_row in ((0, 512), (1, 256)):
        for cx in (152 + int(rng.randint(-10, 10)), 360 + int(rng.randint(-10, 10))):
            indian_window(c, cx, base_row, rng, w_px=128, h_px=118,
                          shutter_frac=0.38, lit_frac=0.32 if f == 0 else 0.18,
                          ac_frac=0.10 if f == 0 else 0.0, frame_col=hexc("#ece2cc"))
    weathering(c, rng, 0.10)
    grime_base(c, rng, strength=0.30)
    return c


def tile_plaster_decay(mat):
    """Patched weathered old-city plaster with cement repairs, cracks, and monsoon stains."""
    tid = "plaster_decay"
    rng = rng_for(tid)
    N = 512
    base_col = hexc("#cfc2ae")
    c = base_plaster_tile(tid, mat, base_col, 0.86)
    # Mismatched grey cement repair patches
    n_patch = spectral_noise(N, rng, beta=1.9, fmin=2, fmax=40)
    patch_m = blur(np.clip((n_patch - 0.58) * 5.0, 0.0, 1.0), 1.2)
    c.paint(patch_m, color=hexc("#9c968c"), rough=0.92, height=0.008, detail=0.55, feather=1.0)
    # Exposed warm-brown mortar/brick scars
    n_scar = spectral_noise(N, rng, beta=2.5, fmin=6, fmax=110)
    scar_m = blur(np.clip((n_scar - 0.70) * 6.0, 0.0, 1.0), 0.8)
    c.paint(scar_m, color=hexc("#8c5e44"), rough=0.96, height=-0.012, detail=0.85, feather=0.6)
    # Damp dark monsoon stains
    n_damp = spectral_noise(N, rng, beta=1.7, fmin=2, aniso_x=1.8, aniso_y=0.9)
    damp = blur(np.clip((n_damp - 0.52) * 3.2, 0.0, 1.0), 2.5)
    c.albedo *= (1.0 - damp[:, :, None] * 0.42)
    c.rough = np.clip(c.rough + damp * 0.06, 0.1, 0.98)
    # Hairline plaster cracks
    for _ in range(6):
        x, y = int(rng.randint(24, N - 24)), int(rng.randint(24, N - 24))
        cm = Mask(N)
        pts = [(x, y)]
        for _s in range(7):
            x += int(rng.randint(-22, 22))
            y += int(rng.randint(-18, 28))
            pts.append((x, y))
        cm.line(pts, width=2, fill=190)
        ca = cm.array()
        c.albedo *= (1.0 - ca[:, :, None] * 0.45)
        c.height = c.height - ca * 0.008
    floor_band(c, hexc("#b8ae9c"), band_h=12)
    for f, base_row in ((0, 512), (1, 256)):
        for cx in (152 + int(rng.randint(-14, 14)), 360 + int(rng.randint(-14, 14))):
            indian_window(c, cx, base_row, rng, w_px=126, h_px=116,
                          shutter_frac=0.45, lit_frac=0.25 if f == 1 else 0.15,
                          ac_frac=0.14 if f == 0 else 0.0, frame_col=hexc("#c6bba6"))
    for _ in range(6):
        streak(c, int(rng.randint(16, 496)), int(rng.choice([12, 268])),
               int(rng.randint(70, 140)), 5, 0.40, rng, tint_brown=True)
    weathering(c, rng, 0.12)
    grime_base(c, rng, strength=0.40)
    return c


def tile_tile_modern(mat):
    """Glazed ceramic/granite tile-clad modern facade (SE Jaipur — Malviya Nagar / C-Scheme)."""
    tid = "tile_modern"
    rng = rng_for(tid)
    N = 512
    c = TileCanvas(N, seed=tid)
    c.set_base(mat["albedo"], mat["rough"], mat["normal"])
    from materials import _tint
    # Warm ivory-taupe glazed ceramic base
    c.albedo[:] = _tint(c.albedo, np.array(hexc("#d6cfc2"), np.float32), 0.85)
    c.rough[:] = 0.28  # glazed ceramic sheen
    # Crisp 64x32 ceramic cladding tiles with subtle per-tile tone variation
    stone_courses(c, rng, course_h=32, block_w=64, mortar_dark=0.24, var=0.04, depth=-0.005)
    # Dark charcoal granite accent band at each floor spandrel
    for row in (0, 256):
        sp = Mask(N)
        sp.rect([-4, row - 18, N + 4, row + 18])
        c.paint(sp.array(), color=hexc("#44484e"), rough=0.32, height=0.014, detail=0.95, feather=0.4)
        # Sleek brushed-aluminum trim strip
        al = Mask(N)
        al.rect([-4, row + 18, N + 4, row + 22])
        al.rect([-4, row - 22, N + 4, row - 18])
        c.paint(al.array(), color=hexc("#9ea4aa"), rough=0.35, height=0.018, detail=0.9)
    # Modern wide dark-aluminum sliding windows + glass balcony rail
    for f, base_row in ((0, 512), (1, 256)):
        wx0, wx1 = 56, 456
        wy1 = base_row - 54
        wy0 = wy1 - 134
        # Dark frame
        fr = Mask(N)
        fr.rect([wx0 - 6, wy0 - 6, wx1 + 6, wy1 + 6])
        inner = Mask(N)
        inner.rect([wx0, wy0, wx1, wy1])
        c.paint(np.clip(fr.array() - inner.array(), 0, 1), color=hexc("#2f343a"), rough=0.38, height=0.015, detail=1.0)
        # 3 sliding glass panes with sky reflection gradient
        gm = inner.array()
        gy = np.linspace(0, 1, wy1 - wy0)[:, None, None]
        g_full = np.zeros((N, N, 3), np.float32)
        g_full[wy0:wy1, wx0:wx1, :] = np.array(hexc("#2a3a48"), np.float32)[None, None, :] * (1.35 - 0.65 * gy)
        c.albedo = c.albedo * (1 - gm[:, :, None]) + g_full * gm[:, :, None]
        c.rough = c.rough * (1 - gm) + 0.08 * gm
        c.height = c.height * (1 - gm) + (-0.05) * gm
        c.detail = np.maximum(c.detail, gm)
        # Vertical aluminum mullions (3 bays)
        mul = Mask(N)
        for bx in (wx0 + 133, wx0 + 266):
            mul.rect([bx - 3, wy0, bx + 3, wy1])
        c.paint(mul.array() * gm, color=hexc("#383e45"), rough=0.38, height=-0.02, detail=1.0)
        # Warm CFL interior glow on one floor (clustered realistic night look)
        if f == 1:
            lit_m = Mask(N)
            lit_m.rect([wx0, wy0, wx0 + 263, wy1])
            lm = lit_m.array() * gm
            cfl = emis_cfl_band(N, wx0, wy0, wx0 + 263, wy1, rng)
            # Subtle horizontal blind slats on left bay
            bl = Mask(N)
            for by in range(wy0 + 8, wy1 - 6, 8):
                bl.rect([wx0, by, wx0 + 130, by + 3], fill=180)
            bm = bl.array() * lm
            c.emissive = c.emissive * (1 - lm[:, :, None]) + (cfl * (1 - 0.65 * bm[:, :, None])) * lm[:, :, None]
        # Balcony steel rail across lower third
        rl = Mask(N)
        rl.rect([wx0 - 6, wy1 - 36, wx1 + 6, wy1 - 31])
        for bx in range(wx0, wx1 + 1, 28):
            rl.rect([bx - 1, wy1 - 31, bx + 1, wy1 + 4])
        c.paint(rl.array(), color=hexc("#687078"), rough=0.40, height=0.04, detail=1.0)
    weathering(c, rng, 0.04)
    return c


# ------------------------------------------------------------------ registry

FACADE_IDS = [
    # Original 16 tiles (backwards-compatible names + coordinates)
    ("pink_plain", 0, 0), ("pink_jharokha", 1, 0), ("plaster_cream", 2, 0), ("plaster_pastel", 3, 0),
    ("shopfront", 0, 1), ("commercial", 1, 1), ("office_glass", 2, 1), ("red_sandstone", 3, 1),
    ("industrial_brick", 0, 2), ("ochre_residential", 1, 2), ("weathered_white", 2, 2), ("tin_shed", 3, 2),
    ("pink_plain_v2", 0, 3), ("shopfront_v2", 1, 3), ("glass_v2", 2, 3), ("brick_v2", 3, 3),
    # W12 Atlas V2: 6 new Jaipur facade families (cols 4..7 in 8x8 4096px grid)
    ("pink_deep", 4, 0), ("marble_inlay", 5, 0), ("indigo_shop", 6, 0), ("painted_brick", 7, 0),
    ("plaster_decay", 4, 1), ("tile_modern", 5, 1),
]


def build_facade(tile_id: str, mats: dict) -> dict:
    """Build one facade tile. mats: kind -> material() dict (pre-loaded)."""
    if tile_id in ("pink_plain", "pink_plain_v2"):
        c = tile_pink_plain(mats["plaster"], v2=(tile_id == "pink_plain_v2"))
    elif tile_id == "pink_jharokha":
        c = tile_pink_jharokha(mats["plaster"])
    elif tile_id == "plaster_cream":
        c = tile_plaster_cream(mats["plaster"])
    elif tile_id == "plaster_pastel":
        c = tile_plaster_pastel(mats["plaster"])
    elif tile_id in ("shopfront", "shopfront_v2"):
        c = tile_shopfront(mats["plaster"], v2=(tile_id == "shopfront_v2"))
    elif tile_id == "commercial":
        c = tile_commercial(mats["plaster"])
    elif tile_id == "office_glass":
        c = tile_office_glass(mats["concrete"])
    elif tile_id == "red_sandstone":
        c = tile_red_sandstone(mats["rock"])
    elif tile_id == "industrial_brick":
        c = tile_industrial_brick(mats["brick"])
    elif tile_id == "ochre_residential":
        c = tile_ochre_residential(mats["plaster"])
    elif tile_id == "weathered_white":
        c = tile_weathered_white(mats["plaster"])
    elif tile_id == "tin_shed":
        c = tile_tin_shed(mats["metal"])
    elif tile_id == "glass_v2":
        c = tile_glass_v2(mats["concrete"])
    elif tile_id == "brick_v2":
        c = tile_brick_v2(mats["brick"])
    elif tile_id == "pink_deep":
        c = tile_pink_deep(mats["plaster"])
    elif tile_id == "marble_inlay":
        c = tile_marble_inlay(mats["plaster"])
    elif tile_id == "indigo_shop":
        c = tile_indigo_shop(mats["plaster"])
    elif tile_id == "painted_brick":
        c = tile_painted_brick(mats["brick"])
    elif tile_id == "plaster_decay":
        c = tile_plaster_decay(mats["plaster"])
    elif tile_id == "tile_modern":
        c = tile_tile_modern(mats["concrete"])
    else:
        raise KeyError(tile_id)
    return c.outputs()
