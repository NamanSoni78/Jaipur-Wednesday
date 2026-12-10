#!/usr/bin/env python3
"""Shared helpers for the Jaipur Wednesday texture atlas generator.

Deterministic by construction: every RNG is seeded from a fixed string id, all
noise is periodic (tileable) spectral noise, PNGs are written with PIL defaults.
"""
from __future__ import annotations

import hashlib
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

GAMMA = 2.2
TILE = 512  # facade/roof/road/ground tile size in px
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "research", "qa", "atlas", "raw")


# ---------------------------------------------------------------- RNG / noise

def rng_for(seed: str) -> np.random.RandomState:
    h = hashlib.sha256(("jaipur-atlas-v1|" + seed).encode()).digest()
    return np.random.RandomState(int.from_bytes(h[:4], "little"))


def srgb_to_lin(x):
    x = np.asarray(x, np.float32)
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** GAMMA).astype(np.float32)


def lin_to_srgb(x):
    x = np.asarray(x, np.float32)
    x = np.maximum(x, 0.0)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1.0 / GAMMA) - 0.055).astype(np.float32)


def hexc(s: str) -> tuple[float, float, float]:
    """'#rrggbb' -> linear rgb triple in 0..1"""
    v = int(s[1:], 16)
    return srgb_to_lin(np.array([(v >> 16) & 255, (v >> 8) & 255, v & 255], np.float32) / 255.0).tolist()


def spectral_noise(size: int, rng: np.random.RandomState, beta: float = 1.7,
                   fmin: float = 1.0, fmax: float | None = None,
                   aniso_x: float = 1.0, aniso_y: float = 1.0) -> np.ndarray:
    """Periodic (perfectly tileable) random-phase noise, roughly 1/f^beta.

    aniso_x/aniso_y stretch the frequency metric per axis (anisotropic_x > 1
    suppresses x-frequencies -> vertical streaks). Returns float32 [0,1].
    """
    f = np.fft.fftfreq(size) * size
    FX, FY = np.meshgrid(f, f)
    r = np.sqrt((FX * aniso_x) ** 2 + (FY * aniso_y) ** 2)
    amp = 1.0 / np.maximum(r, 1.0) ** (beta / 2.0)
    amp = np.where(r >= fmin, amp, 0.0)
    if fmax is not None:
        amp = np.where(r <= fmax, amp, 0.0)
    phase = rng.uniform(0, 2 * np.pi, (size, size)).astype(np.float32)
    img = np.fft.ifft2(amp * np.exp(1j * phase.astype(np.complex64))).real.astype(np.float32)
    img -= img.mean()
    img /= img.std() + 1e-9
    return np.clip(img * 0.22 + 0.5, 0, 1).astype(np.float32)


def blur(arr: np.ndarray, radius: float) -> np.ndarray:
    """Gaussian blur of a float [0,1] array via PIL (deterministic).

    Periodic: pad with wrap (roll) before blurring and crop after, so masks that
    tile stay tileable (PIL's box-blur edge handling would otherwise bias the
    borders and break every tile's seam)."""
    if radius <= 0:
        return arr
    h, w = arr.shape[:2]
    r = int(radius * 3) + 2
    pad = Image.fromarray(np.pad((np.clip(arr, 0, 1) * 255).astype(np.uint8), r, mode="wrap"), "L")
    out = pad.filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(out, np.float32)[r:r + h, r:r + w] / 255.0


def shift(arr: np.ndarray, dy: int, dx: int) -> np.ndarray:
    """Integer shift with wrap (both axes)."""
    return np.roll(np.roll(arr, dy, 0), dx, 1)


# ---------------------------------------------------------------- masks / draw

class Mask:
    """PIL 'L' mask drawing with wrap-around. All coords are pixel-space.

    Shapes crossing the tile edge are drawn again translated so the mask tiles
    in x (always) and y (if wrap_y)."""

    def __init__(self, size: int = TILE, wrap_y: bool = True, value: int = 255):
        self.N = size
        self.wrap_y = wrap_y
        self.value = value
        self.img = Image.new("L", (size, size), 0)
        self.d = ImageDraw.Draw(self.img)

    def _spots(self, x0, y0, x1, y1):
        N = self.N
        offs = [(0, 0)]
        if x0 < 0 or x1 > N:
            offs += [(N, 0), (-N, 0)]
        if self.wrap_y and (y0 < 0 or y1 > N):
            offs += [(0, N), (0, -N)]
        for dx, dy in offs:
            if dx and (x1 + dx < 0 or x0 + dx > N):
                continue
            if dy and (y1 + dy < 0 or y0 + dy > N):
                continue
            yield dx, dy

    def rect(self, box, fill=None):
        f = self.value if fill is None else fill
        for dx, dy in self._spots(*box):
            self.d.rectangle([box[0] + dx, box[1] + dy, box[2] + dx, box[3] + dy], fill=f)

    def ellipse(self, box, fill=None):
        f = self.value if fill is None else fill
        for dx, dy in self._spots(*box):
            self.d.ellipse([box[0] + dx, box[1] + dy, box[2] + dx, box[3] + dy], fill=f)

    def polygon(self, pts, fill=None):
        f = self.value if fill is None else fill
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        for dx, dy in self._spots(min(xs), min(ys), max(xs), max(ys)):
            self.d.polygon([(x + dx, y + dy) for x, y in pts], fill=f)

    def line(self, pts, width=1, fill=None):
        f = self.value if fill is None else fill
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        for dx, dy in self._spots(min(xs), min(ys), max(xs), max(ys)):
            self.d.line([(x + dx, y + dy) for x, y in pts], fill=f, width=width)

    def array(self) -> np.ndarray:
        return np.asarray(self.img, np.float32) / 255.0


# ---------------------------------------------------------------- normal maps

def height_to_normal(height: np.ndarray, m_per_px: tuple[float, float],
                      strength: float = 1.0) -> np.ndarray:
    """OpenGL-convention tangent normal (green up) from a height field.

    height: (N,N) float meters. m_per_px: (x, y) meters per pixel.
    Returns (N,N,3) float32 in 0..1 (encoded).
    Convention verified against ambientCG Displacement/NormalDX pairs.
    """
    h = height.astype(np.float32)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 / m_per_px[0]
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 / m_per_px[1]
    nx = -gx * strength
    ny = gy * strength
    z = np.ones_like(nx)
    n = np.stack([nx, ny, z], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    return (n * 0.5 + 0.5).astype(np.float32)


def blend_normals(base_rgb01: np.ndarray, proc_rgb01: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Vector-blend two encoded tangent normals by a soft mask.

    mask must be 2-D (H,W). A 3-D (H,W,1)/(H,W,3) mask would broadcast to
    (H,W,W,3) here (~1.6 GB temporaries) and OOM the sandbox — squeeze it.
    """
    if mask.ndim == 3:
        mask = mask[:, :, 0]
    a = base_rgb01 * 2 - 1
    b = proc_rgb01 * 2 - 1
    xy = a[:, :, :2] * (1 - mask[:, :, None]) + b[:, :, :2] * mask[:, :, None]
    z = np.sqrt(np.maximum(1e-6, 1 - np.sum(xy * xy, axis=2, keepdims=True)))
    n = np.concatenate([xy, z], axis=2)
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    return (n * 0.5 + 0.5).astype(np.float32)


def make_tileable(a: np.ndarray, b: int = 40) -> np.ndarray:
    """Force tileability on an (H,W) or (H,W,C) float array via the classic
    half-roll cross-fade: the wrap seam region becomes a smooth blend of the
    array with a half-shifted copy (whose seam lies elsewhere), so edge meets
    edge continuously. Band = 2*b px centered on the seam (ghosted mix)."""
    a = np.asarray(a, np.float32)
    n0, n1 = a.shape[0], a.shape[1]
    ramp = 0.5 - 0.5 * np.cos(np.linspace(0.0, np.pi, b, dtype=np.float32))  # 0..1
    for axis, n in ((0, n0), (1, n1)):
        w = np.zeros(n, np.float32)
        w[:b] = ramp[::-1]   # w[0]=1 -> seam weight 1 at the seam
        w[-b:] = ramp        # w[-1]=1
        rolled = np.roll(a, n // 2, axis=axis)
        if a.ndim == 2:
            ws = w[:, None] if axis == 0 else w[None, :]
        else:  # (H,W,C)
            ws = w[:, None, None] if axis == 0 else w[None, :, None]
        a = a * (1 - ws) + rolled * ws
    return a


def detrend_tileable(a: np.ndarray, radius: int = 40) -> np.ndarray:
    """Remove the baked low-frequency lighting gradient of a source texture
    while keeping its structure intact (unlike make_tileable, no ghost band:
    brick courses/corrugation stay crisp). Subtracting the periodic-blur trend
    makes both edges converge to the same low-frequency value, so the wrap
    has no tonal jump. Use for structured patterns; organic noise is fine
    with make_tileable."""
    a = np.asarray(a, np.float32)
    if a.ndim == 3:  # luminance trend, applied to all channels
        trend = blur(a.mean(axis=-1), radius)
        return np.clip(a - trend[:, :, None] + float(trend.mean()), 0.0, 1.0)
    trend = blur(a, radius)
    return np.clip(a - trend + float(trend.mean()), 0.0, 1.0)


def ao_under(mask: np.ndarray, dy: int, blur_r: float, size: int) -> np.ndarray:
    """Baked AO band under a shape: shift mask down dy px, blur, fade."""
    m = np.roll(blur(mask, blur_r), dy, 0)
    return np.clip(m, 0, 1)


# ---------------------------------------------------------------- tile canvas

class TileCanvas:
    """Accumulates albedo (linear), roughness, height, emissive, masks for one tile."""

    def __init__(self, size: int = TILE, seed: str = "tile", mpp=(4.0 / TILE, 6.4 / TILE)):
        self.N = size
        self.rng = rng_for(seed)
        self.mpp = mpp
        self.albedo = np.zeros((size, size, 3), np.float32)   # linear
        self.rough = np.full((size, size), 0.8, np.float32)
        self.height = np.zeros((size, size), np.float32)      # meters
        self.emissive = np.zeros((size, size, 3), np.float32)  # display-space
        self.detail = np.zeros((size, size), np.float32)     # procedural-geometry mask
        self.base_normal = None                               # (N,N,3) float 0..1
        self.base_rough = np.full((size, size), 0.8, np.float32)

    # ---- base material ------------------------------------------------
    def set_base(self, albedo_lin: np.ndarray, rough: np.ndarray, normal_rgb01: np.ndarray):
        self.albedo[:] = albedo_lin
        self.base_rough[:] = rough
        self.rough[:] = rough
        self.base_normal = normal_rgb01

    def set_base_flat(self, color_lin, rough: float):
        self.albedo[:] = np.array(color_lin, np.float32)
        self.rough[:] = rough
        self.base_rough[:] = rough
        self.base_normal = np.full((self.N, self.N, 3), (0.5, 0.5, 1.0), np.float32)

    # ---- overlays -----------------------------------------------------
    def mult_albedo(self, factor):
        self.albedo *= factor[:, :, None] if factor.ndim == 2 else factor

    def add_grime(self, mask, strength=0.3, rough_delta=0.05):
        self.albedo *= (1 - strength * mask)[:, :, None]
        self.rough = np.clip(self.rough + rough_delta * mask, 0.03, 0.98)

    def add_rough(self, delta, mask):
        self.rough = np.clip(self.rough + delta * mask, 0.03, 0.98)

    # ---- painting -----------------------------------------------------
    def paint(self, mask: np.ndarray, color=None, rough=None, height=None,
              emissive=None, detail=None, feather=0.0):
        """Composite a [0,1] mask region onto the tile layers."""
        m = blur(np.asarray(mask, np.float32), feather) if feather > 0 else np.asarray(mask, np.float32)
        if color is not None:
            c = np.asarray(color, np.float32)
            self.albedo = self.albedo * (1 - m[:, :, None]) + c[None, None, :] * m[:, :, None]
        if rough is not None:
            self.rough = self.rough * (1 - m) + np.float32(rough) * m
        if height is not None:
            self.height = self.height * (1 - m) + np.float32(height) * m
        if emissive is not None:
            e = np.asarray(emissive, np.float32)
            self.emissive = self.emissive * (1 - m[:, :, None]) + e[None, None, :] * m[:, :, None]
        if detail is not None:
            self.detail = np.maximum(self.detail, np.float32(detail) * m)

    # ---- output ---------------------------------------------------------
    def apply_ao(self, ao_mask, strength=0.35):
        self.ao = 1 - strength * ao_mask

    def outputs(self, ao_strength=0.35) -> dict:
        ao = getattr(self, "ao", np.ones((self.N, self.N), np.float32))
        alb = np.clip(self.albedo * ao[:, :, None], 0, 1)
        alb_srgb = lin_to_srgb(alb)
        albedo_u8 = np.round(alb_srgb * 255).astype(np.uint8)
        rough_u8 = np.round(np.clip(self.rough, 0, 1) * 255).astype(np.uint8)
        emis_u8 = np.round(np.clip(self.emissive, 0, 1) * 255).astype(np.uint8)
        proc = height_to_normal(self.height, self.mpp)
        base = self.base_normal if self.base_normal is not None else \
            np.full((self.N, self.N, 3), (0.5, 0.5, 1.0), np.float32)
        detail = blur(self.detail, 1.0)
        normal = blend_normals(base, proc, detail)
        normal_u8 = np.round(np.clip(normal, 0, 1) * 255).astype(np.uint8)
        return {"albedo": albedo_u8, "normal": normal_u8,
                "rough": rough_u8, "emissive": emis_u8, "normal_f": normal, "albedo_f": alb}


# ---------------------------------------------------------------- png helpers

def save_png_u8(path: str, arr: np.ndarray):
    Image.fromarray(arr).save(path, optimize=True)


def rough_to_rgb(rough_u8_2d: np.ndarray) -> np.ndarray:
    n = rough_u8_2d.shape[0]
    out = np.zeros((n, n, 3), np.uint8)
    out[:, :, 0] = 255
    out[:, :, 1] = rough_u8_2d
    out[:, :, 2] = 0
    return out
