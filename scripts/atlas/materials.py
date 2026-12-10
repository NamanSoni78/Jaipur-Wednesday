#!/usr/bin/env python3
"""Material library: load cached CC0 PBR sources, tint, and expose to tile builders.

Sources (both CC0):
  - ambientCG 1K-JPG sets in research/qa/atlas/raw/acg/<AssetId>/   (via fetch_sources.py)
  - Poly Haven 1k JPGs in research/qa/atlas/raw/ph/<asset>/          (via fetch_sources.py)
If neither is cached, procedural() returns None and callers fall back to pure
procedural generation (never a missing tile).
"""
from __future__ import annotations

import os

import numpy as np
from PIL import Image

from common import RAW, lin_to_srgb, srgb_to_lin

ACG_DIR = os.path.join(RAW, "acg")
PH_DIR = os.path.join(RAW, "ph")

_used_sources: dict[str, dict] = {}


def _record(kind: str, name: str, url: str, license_: str = "CC0"):
    _used_sources[f"{kind}:{name}"] = {"asset": name, "url": url, "license": license_}


def used_sources() -> list[dict]:
    return list(_used_sources.values())


def _load_jpg(path: str, mode: str) -> np.ndarray | None:
    if not os.path.exists(path):
        return None
    im = Image.open(path)
    if mode == "L":
        arr = np.asarray(im.convert("L"), np.float32) / 255.0
    else:
        arr = np.asarray(im.convert("RGB"), np.float32) / 255.0
        if mode == "lin":
            arr = srgb_to_lin(arr)
    return arr


def _acg(aid: str, mapname: str, mode: str, size: int) -> np.ndarray | None:
    d = os.path.join(ACG_DIR, aid)
    if not os.path.isdir(d):
        return None
    for f in os.listdir(d):
        if f.endswith(f"_{mapname}.jpg"):
            arr = _load_jpg(os.path.join(d, f), mode)
            if arr is None:
                return None
            if arr.shape[:2] != (size, size):
                # resize via PIL on uint8 for determinism
                if mode == "L":
                    src = Image.open(os.path.join(d, f)).convert("L").resize((size, size), Image.LANCZOS)
                    return np.asarray(src, np.float32) / 255.0
                src = Image.open(os.path.join(d, f)).convert("RGB").resize((size, size), Image.LANCZOS)
                a = np.asarray(src, np.float32) / 255.0
                return srgb_to_lin(a) if mode == "lin" else a
            return arr
    return None


def _ph(aid: str, suffix: str, mode: str, size: int) -> np.ndarray | None:
    d = os.path.join(PH_DIR, aid)
    if not os.path.isdir(d):
        return None
    for f in sorted(os.listdir(d)):
        if suffix in f and f.endswith(".jpg"):
            arr = _load_jpg(os.path.join(d, f), mode)
            if arr is None:
                return None
            if arr.shape[:2] != (size, size):
                if mode == "L":
                    src = Image.open(os.path.join(d, f)).convert("L").resize((size, size), Image.LANCZOS)
                    return np.asarray(src, np.float32) / 255.0
                src = Image.open(os.path.join(d, f)).convert("RGB").resize((size, size), Image.LANCZOS)
                a = np.asarray(src, np.float32) / 255.0
                return srgb_to_lin(a) if mode == "lin" else a
            return arr
    return None


def procedural_fallback(kind: str, size: int, rng: np.random.RandomState):
    """Decent procedural base for when no CC0 source is cached. Returns
    (albedo_lin, rough, normal_rgb01, height) or None for kinds we cannot fake."""
    from common import height_to_normal, spectral_noise

    n = spectral_noise(size, rng, beta=1.6, fmin=2)
    fine = spectral_noise(size, rng, beta=2.4, fmin=8, fmax=80)
    base = {
        "plaster": ((0.42, 0.38, 0.33), 0.9),
        "concrete": ((0.35, 0.35, 0.34), 0.92),
        "brick": ((0.30, 0.16, 0.12), 0.9),
        "asphalt": ((0.08, 0.08, 0.09), 0.94),
        "metal": ((0.38, 0.40, 0.42), 0.5),
        "gravel": ((0.30, 0.28, 0.25), 0.95),
        "rock": ((0.28, 0.25, 0.22), 0.95),
        "dirt": ((0.32, 0.25, 0.17), 0.93),
        "sand": ((0.45, 0.38, 0.28), 0.92),
        "grass": ((0.28, 0.26, 0.14), 0.9),
        "leaves": ((0.16, 0.12, 0.08), 0.9),
        "paving": ((0.36, 0.36, 0.34), 0.9),
    }.get(kind)
    if base is None:
        return None
    color, rough = base
    alb = np.array(color, np.float32)[None, None, :] * (0.75 + 0.5 * n[:, :, None]) * (0.85 + 0.3 * fine[:, :, None])
    rough_arr = np.full((size, size), rough, np.float32) + 0.08 * (n - 0.5)
    h = (n * 0.35 + fine * 0.65) * 0.02
    mpp = (4.0 / size, 4.0 / size)
    nrm = height_to_normal(h, mpp, strength=0.6)
    return {"albedo": alb, "rough": np.clip(rough_arr, 0.2, 0.98), "normal": nrm, "height": h}


def material(kind: str, size: int, rng: np.random.RandomState, tint=None,
             tint_strength: float = 0.8, slot: str | None = None):
    """Get a base material dict: {albedo (linear), rough, normal (rgb01), height}.

    kind: one of the keys above. tint: linear rgb target. Returns dict; the
    'source' key names the CC0 asset actually used (or 'procedural').
    """
    # brick: structured pattern -> period-aligned crop path (mortar lines must
    # wrap without phase error; roll-blend alone would smear the ghost band)
    if kind == "brick":
        for src, aid in (("acg", "Bricks092"), ("acg", "Bricks094"),
                         ("ph", "brick_wall_001")):
            bm = _brick_material(size, aid, src == "acg",
                                 ("diff", "rough", "nor_gl", "disp"))
            if bm is not None:
                alb, rgh, nrm, disp = bm
                _record(src, aid, f"https://ambientcg.com/get?file={aid}_1K-JPG.zip"
                        if src == "acg" else f"https://polyhaven.com/a/{aid}")
                return _finish(alb, rgh, nrm, disp, tint, tint_strength,
                               f"{'ambientCG' if src == 'acg' else 'PolyHaven'}:{aid}:period",
                               pre_tiled=True)
        # fall through to generic path if no brick source cached
    slots = {
        "plaster": [("acg", "Plaster007", "Color", "Roughness", "NormalGL"),
                    ("acg", "PaintedPlaster014", "Color", "Roughness", "NormalGL"),
                    ("ph", "white_stucco", "diff", "rough", "nor_gl"),
                    ("ph", "painted_plaster_wall", "diff", "rough", "nor_gl")],
        "concrete": [("acg", "Concrete034", "Color", "Roughness", "NormalGL"),
                     ("acg", "Concrete035", "Color", "Roughness", "NormalGL"),
                     ("ph", "concrete_pavement_02", "diff", "rough", "nor_gl")],
        "brick": [("acg", "Bricks092", "Color", "Roughness", "NormalGL"),
                  ("acg", "Bricks094", "Color", "Roughness", "NormalGL"),
                  ("acg", "Bricks096", "Color", "Roughness", "NormalGL"),
                  ("acg", "Bricks097", "Color", "Roughness", "NormalGL"),
                  ("acg", "Bricks099", "Color", "Roughness", "NormalGL"),
                  ("ph", "brick_wall_001", "diff", "rough", "nor_gl")],
        "asphalt": [("acg", "Asphalt029A", "Color", "Roughness", "NormalGL"),
                    ("acg", "Asphalt030", "Color", "Roughness", "NormalGL"),
                    ("acg", "Asphalt031", "Color", "Roughness", "NormalGL"),
                    ("acg", "Asphalt029B", "Color", "Roughness", "NormalGL"),
                    ("ph", "asphalt_01", "diff", "rough", "nor_gl")],
        "metal": [("acg", "CorrugatedSteel007A", "Color", "Roughness", "NormalGL"),
                  ("acg", "CorrugatedSteel007B", "Color", "Roughness", "NormalGL"),
                  ("acg", "CorrugatedSteel008C", "Color", "Roughness", "NormalGL"),
                  ("ph", "corrugated_iron", "diff", "rough", "nor_gl")],
        "rusted_metal": [("ph", "rusty_corrugated_iron", "diff", "rough", "nor_gl"),
                         ("acg", "CorrugatedSteel007B", "Color", "Roughness", "NormalGL")],
        "shutter": [("ph", "rusted_shutter", "diff", "rough", "nor_gl"),
                    ("acg", "CorrugatedSteel007A", "Color", "Roughness", "NormalGL")],
        "gravel": [("acg", "Gravel037", "Color", "Roughness", "NormalGL"),
                   ("acg", "Gravel038", "Color", "Roughness", "NormalGL"),
                   ("acg", "Gravel039", "Color", "Roughness", "NormalGL"),
                   ("ph", "gravel_concrete", "diff", "rough", "nor_gl")],
        "rock": [("acg", "Rock034", "Color", "Roughness", "NormalGL"),
                 ("acg", "Rock035", "Color", "Roughness", "NormalGL"),
                 ("acg", "Rock036", "Color", "Roughness", "NormalGL"),
                 ("acg", "Rock037", "Color", "Roughness", "NormalGL"),
                 ("ph", "rock_face", "diff", "rough", "nor_gl")],
        "dirt": [("acg", "Ground081", "Color", "Roughness", "NormalGL"),
                 ("acg", "Ground085", "Color", "Roughness", "NormalGL"),
                 ("ph", "dirt_floor", "diff", "rough", "nor_gl")],
        "sand": [("ph", "coast_sand_01", "diff", "rough", "nor_gl"),
                 ("acg", "Ground085", "Color", "Roughness", "NormalGL")],
        "grass": [("acg", "Grass003", "Color", "Roughness", "NormalGL"),
                  ("ph", "sparse_grass", "diff", "rough", "nor_gl")],
        "leaves": [("acg", "ScatteredLeaves003", "Color", "Roughness", "NormalGL"),
                   ("acg", "ScatteredLeaves005", "Color", "Roughness", "NormalGL"),
                   ("ph", "forest_leaves_02", "diff", "rough", "nor_gl")],
        "paving": [("acg", "PavingStones143", "Color", "Roughness", "NormalGL"),
                   ("ph", "concrete_pavement_02", "diff", "rough", "nor_gl")],
    }
    for src, aid, albedo_map, rough_map, normal_map in slots.get(kind, []):
        if src == "acg":
            alb = _acg(aid, albedo_map, "lin", size)
            rgh = _acg(aid, rough_map, "L", size)
            nrm = _acg(aid, normal_map, "raw", size)
            disp = _acg(aid, "Displacement", "L", size)
            if alb is not None and nrm is not None:
                if rgh is None:
                    rgh = np.full((size, size), 0.85, np.float32)
                if disp is None:
                    disp = np.full((size, size), 0.5, np.float32)
                _record("acg", aid, f"https://ambientcg.com/get?file={aid}_1K-JPG.zip")
                return _finish(alb, rgh, nrm, disp, tint, tint_strength, f"ambientCG:{aid}")
        else:
            alb = _ph(aid, albedo_map, "lin", size)
            rgh = _ph(aid, rough_map, "L", size)
            nrm = _ph(aid, normal_map, "raw", size)
            disp = _ph(aid, "disp", "L", size)
            if alb is not None and nrm is not None:
                if rgh is None:
                    rgh = np.full((size, size), 0.85, np.float32)
                if disp is None:
                    disp = np.full((size, size), 0.5, np.float32)
                _record("ph", aid, f"https://polyhaven.com/a/{aid}")
                return _finish(alb, rgh, nrm, disp, tint, tint_strength, f"PolyHaven:{aid}")
    fb = procedural_fallback(kind, size, rng)
    if fb is None:
        return None
    if tint is not None and tint_strength > 0:
        fb["albedo"] = _tint(fb["albedo"], np.array(tint, np.float32), tint_strength)
    fb["source"] = f"procedural:{kind}"
    return fb


def _period_align_crop(arrs):
    """Crop a structured-pattern source (brick, tile courses) to an EVEN
    integer number of pattern periods in each axis, so that (a) the pattern
    itself wraps with zero phase error and (b) make_tileable's half-roll
    (n//2) lands on whole periods -> the cross-fade ghost is pattern-aligned
    (no smeared mortar). Returns cropped list (same order)."""
    import numpy as np
    a = arrs[0]

    def best_period(profile, lo=48, hi=None):
        p = profile - profile.mean()
        if p.std() < 1e-6:
            return None
        ac = np.correlate(p, p, "full")[len(p):len(p) + len(p) // 2]  # lags 0..N/2
        ac = ac / (ac[0] + 1e-9)
        lo = max(lo, 2)
        hi = min(hi or len(ac), len(ac))
        if hi <= lo:
            return None
        lag = lo + int(np.argmax(ac[lo:hi]))
        return lag if ac[lag] >= 0.25 else None

    cp = best_period(a.mean(axis=tuple(range(a.ndim - 1))))     # column period
    rp = best_period(a.mean(axis=(1, 2)) if a.ndim == 3 else a.mean(axis=1))
    H, W = a.shape[:2]
    if cp and W // cp >= 4:
        k = (W // cp) - ((W // cp) % 2)      # even number of periods
        W2 = k * cp
    else:
        W2 = W
    if rp and H // rp >= 4:
        k = (H // rp) - ((H // rp) % 2)
        H2 = k * rp
    else:
        H2 = H
    if (W2, H2) == (W, H) or W2 < W * 0.6 or H2 < H * 0.6:
        return arrs
    return [m[:H2, :W2] for m in arrs]


def _brick_material(size, aid, acg, ph_maps):
    """Load brick maps at SOURCE resolution, period-crop, make tileable,
    then rescale to size. Pattern phase wraps perfectly; the roll-blend only
    smooths the baked lighting gradient."""
    import numpy as np
    from PIL import Image
    from common import make_tileable

    if acg:
        d = os.path.join(ACG_DIR, aid)
        pairs = [("Color", "lin"), ("Roughness", "L"), ("NormalGL", "raw"), ("Displacement", "L")]
        found = []
        for mapname, mode in pairs:
            hit = None
            for f in os.listdir(d):
                if f.endswith(f"_{mapname}.jpg"):
                    hit = _load_jpg(os.path.join(d, f), mode)
                    break
            found.append(hit)
    else:
        d = os.path.join(PH_DIR, aid)
        found = []
        for suffix, mode in zip(ph_maps, ("lin", "L", "raw", "L")):
            hit = None
            for f in sorted(os.listdir(d)):
                if suffix in f and f.endswith(".jpg"):
                    hit = _load_jpg(os.path.join(d, f), mode)
                    break
            found.append(hit)

    if found[0] is None or found[2] is None:
        return None
    n0 = found[0].shape[0]
    maps = [m if m is not None else np.full((n0, n0), 0.5, np.float32) for m in found]
    maps = _period_align_crop(maps)
    # structured pattern: period-crop fixes the phase; detrend removes the
    # baked lighting gradient WITHOUT a ghost band (roll-blend smears courses)
    from common import detrend_tileable
    maps = [detrend_tileable(m) for m in maps]

    def rs(m):
        if m.ndim == 3:
            im = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8), "RGB")
        else:
            im = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8), "L")
        return np.asarray(im.resize((size, size), Image.LANCZOS), np.float32) / 255.0

    alb, rgh, nrm, disp = (rs(m) for m in maps)
    return alb, rgh, nrm, disp


def _tint(alb_lin: np.ndarray, target_lin: np.ndarray, strength: float) -> np.ndarray:
    """Shift a linear albedo toward a target color keeping texture detail."""
    src_mean = np.array([alb_lin[..., c].mean() for c in range(3)], np.float32) + 1e-5
    scale = target_lin / src_mean
    scale = np.clip(scale, 0.25, 4.0)
    tinted = alb_lin * scale[None, None, :]
    mean = tinted.mean(axis=(0, 1)) + 1e-5
    tinted *= (target_lin / mean)[None, None, :]
    return alb_lin * (1 - strength) + tinted * strength


def _finish(alb, rgh, nrm, disp, tint, tint_strength, source, pre_tiled=False):
    if not pre_tiled:
        from common import make_tileable
        # ambientCG/PolyHaven sources often carry baked lighting that does not
        # tile (Plaster007 H=9.5/255) -> force-tileable all maps.
        alb = make_tileable(alb)
        rgh = make_tileable(rgh)
        nrm = make_tileable(nrm)
        disp = make_tileable(disp)
    if tint is not None and tint_strength > 0:
        alb = _tint(alb, np.array(tint, np.float32), tint_strength)
    return {
        "albedo": np.clip(alb, 0, 1).astype(np.float32),
        "rough": np.clip(rgh, 0.05, 0.98).astype(np.float32),
        "normal": nrm.astype(np.float32),
        "height": disp.astype(np.float32),
        "source": source,
    }
