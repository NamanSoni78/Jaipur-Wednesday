#!/usr/bin/env python3
"""Diagnostic & visual verification tool for roadWear() 512x512 RGBA textures."""
import json
import sys
import numpy as np
from PIL import Image, ImageDraw

N = 512

def load_rgba(path: str) -> np.ndarray:
    raw = np.fromfile(path, dtype=np.uint8)
    assert raw.size == N * N * 4, f"Expected {N*N*4} bytes, got {raw.size}"
    return raw.reshape((N, N, 4))

def seam_jump_mae(ch: np.ndarray):
    """Mean absolute difference across the wrap boundary vs interior neighbor step."""
    x_seam = float(np.mean(np.abs(ch[:, -1].astype(np.float32) - ch[:, 0].astype(np.float32))))
    x_int = float(np.mean(np.abs(np.diff(ch.astype(np.float32), axis=1))))
    y_seam = float(np.mean(np.abs(ch[-1, :].astype(np.float32) - ch[0, :].astype(np.float32))))
    y_int = float(np.mean(np.abs(np.diff(ch.astype(np.float32), axis=0))))
    return {
        "x_seam_mae": round(x_seam, 3),
        "x_int_mae": round(x_int, 3),
        "x_ratio": round(x_seam / max(x_int, 1e-5), 3),
        "y_seam_mae": round(y_seam, 3),
        "y_int_mae": round(y_int, 3),
        "y_ratio": round(y_seam / max(y_int, 1e-5), 3),
    }

def mip_variance_retention(ch: np.ndarray):
    """Measure normalized std retention at mip 0, 1, 2, 3, 4 (box downsample)."""
    f = ch.astype(np.float32) / 255.0
    stds = []
    cur = f
    for _ in range(5):
        stds.append(round(float(np.std(cur)), 4))
        cur = 0.25 * (cur[0::2, 0::2] + cur[1::2, 0::2] + cur[0::2, 1::2] + cur[1::2, 1::2])
    return stds

def repeat_corr(ch: np.ndarray, shifts=(64, 128, 192, 256)):
    """Circular autocorrelation along X and Y at given pixel shifts."""
    f = ch.astype(np.float32) - float(np.mean(ch))
    denom = float(np.sum(f * f)) + 1e-8
    out = {}
    for s in shifts:
        cx = float(np.sum(f * np.roll(f, s, axis=1)) / denom)
        cy = float(np.sum(f * np.roll(f, s, axis=0)) / denom)
        out[str(s)] = {"x": round(cx, 4), "y": round(cy, 4)}
    return out

def render_panel(rgba: np.ndarray, label: str, out_png: str, params=None):
    """Render 4 channels + 2x2 tiled dry-asphalt preview (1280x800)."""
    canvas = Image.new("RGB", (1280, 800), (20, 22, 26))
    draw = ImageDraw.Draw(canvas)
    names = ["R: Aggregate Grain", "G: Binder Field", "B: Sealant Cracks", "A: Tar Repairs"]
    # 2x2 grid of 360x360 raw channels on left
    for idx in range(4):
        row, col = divmod(idx, 2)
        x0 = 20 + col * 372
        y0 = 36 + row * 376
        ch = rgba[:, :, idx]
        img = Image.fromarray(ch, mode="L").resize((352, 352), Image.Resampling.NEAREST)
        canvas.paste(img.convert("RGB"), (x0, y0))
        draw.text((x0 + 4, y0 - 16), f"{names[idx]}  mean={ch.mean():.1f} nz={100*(ch>0).mean():.1f}%", fill=(230, 232, 238))

    # Right side: simulated 2x2 tiled dry asphalt (top) & golden grazing sheen strip (bottom)
    def asphalt_rgb(wear_u8, wet=0.0, polish=0.0, detail=1.0, model="baseline"):
        w = wear_u8.astype(np.float32) / 255.0
        binder = w[:, :, 1] - 0.5
        crack = w[:, :, 2]
        repair = w[:, :, 3]
        # Approximate rotated aggregate sample like roadGrid.ts (0.6*wear.r + 0.4*rot.r)
        rot_r = np.roll(np.roll(w[:, :, 0], 137, axis=0), 89, axis=1)
        fleck = 0.6 * (w[:, :, 0] - 0.5) + 0.4 * (rot_r - 0.5)
        if model == "baseline":
            base = np.array([0.061, 0.065, 0.072], dtype=np.float32)[None, None, :]
            c = base * (1.0 + 0.38 * binder + 0.49 * fleck)[:, :, None]
            c = c * (1.0 - 0.15 * polish - 0.34 * repair - 0.65 * crack * detail)[:, :, None] * (1.0 - 0.34 * wet)
        else:
            # Refined warm-neutral dry Jaipur bitumen with aggregate & restrained repair/crack darkening
            base = np.array([0.074, 0.073, 0.075], dtype=np.float32)[None, None, :]
            stone_tint = np.array([1.05, 1.01, 0.94], dtype=np.float32)[None, None, :]
            agg_mask = np.clip((fleck - 0.06) * 3.0, 0.0, 1.0)
            c = base * (1.0 + 0.42 * binder + 0.54 * fleck)[:, :, None]
            c = c * (1.0 + (stone_tint - 1.0) * agg_mask[:, :, None] * 0.65)
            # Subtle dust lift on unpolished, oxidized binder areas
            ox = np.clip(0.5 - polish * 0.7, 0.0, 1.0) * np.clip(binder + 0.15, 0.0, 0.4)
            c = c + np.array([0.012, 0.010, 0.008], dtype=np.float32)[None, None, :] * ox[:, :, None] * (1.0 - wet)
            c = c * (1.0 - 0.18 * polish - 0.30 * repair - 0.58 * crack * detail)[:, :, None] * (1.0 - 0.36 * wet)
        return np.clip(c, 0.0, 1.0)

    model_kind = "baseline" if "base" in label.lower() else "refined"
    # Build 2x2 tiled preview with lane polish tracks running vertically
    tile = np.tile(rgba, (2, 2, 1))
    # Crop 512x512 centered on tile boundary (256..768) so the wrap seam is right down the middle!
    seam_crop = tile[256:768, 256:768, :]
    xs = np.linspace(-1.0, 1.0, 512, dtype=np.float32)[None, :]
    wheel_dist = np.abs(np.abs(xs) - 0.42)
    polish = np.clip(1.0 - wheel_dist / 0.22, 0.0, 1.0) ** 1.5
    # Apply subtle display exposure (linear -> sRGB with +2.0 EV boost for visibility on dark asphalt)
    lin = asphalt_rgb(seam_crop, wet=0.0, polish=polish, detail=1.0, model=model_kind) * 4.5
    srgb = np.clip(np.power(np.clip(lin, 0.0, 1.0), 1.0 / 2.2) * 255.0, 0, 255).astype(np.uint8)
    prev = Image.fromarray(srgb, mode="RGB").resize((480, 480), Image.Resampling.BILINEAR)
    canvas.paste(prev, (776, 36))
    draw.text((776, 20), f"2x2 Seam-Centered Dry Asphalt (+2.17 EV) · {label}", fill=(255, 220, 150))
    # Mark subtle ticks at seam midpoint
    draw.line([(776 + 240, 36), (776 + 240, 48)], fill=(255, 180, 80), width=1)
    draw.line([(776 + 240, 504), (776 + 240, 516)], fill=(255, 180, 80), width=1)
    draw.line([(776, 36 + 240), (788, 36 + 240)], fill=(255, 180, 80), width=1)
    draw.line([(1244, 36 + 240), (1256, 36 + 240)], fill=(255, 180, 80), width=1)

    # Bottom right: Grazing-angle GGX dry sheen preview across polish=0..1 and wet=0..1
    bar_w, bar_h = 480, 220
    bar = np.zeros((bar_h, bar_w, 3), dtype=np.float32)
    u = np.linspace(0.0, 1.0, bar_w, dtype=np.float32)[None, :]
    v = np.linspace(0.0, 1.0, bar_h, dtype=np.float32)[:, None]
    # Show grazing sun highlight strip (top half: dry, bottom half: wet)
    # Using Schlick Fresnel + GGX approximation for NdotV from 0.08 (grazing) to 0.85 (steep)
    ndotv = 0.08 + 0.77 * (1.0 - np.abs((v * 2.0) % 1.0 - 0.5) * 2.0)
    is_wet = (v >= 0.5).astype(np.float32)
    pol = np.clip(np.sin(u * np.pi * 2.0) * 0.5 + 0.5, 0.0, 1.0)
    b_val = seam_crop[:bar_h, :bar_w, 1].astype(np.float32) / 255.0
    if model_kind == "baseline":
        dry_r = 0.61 + 0.13 * (b_val - 0.5) - 0.205 * pol
        rough = np.clip(dry_r * (1.0 - is_wet) + (0.255 - 0.09 * pol) * is_wet, 0.16, 0.78)
    else:
        dry_r = 0.84 + 0.12 * (b_val - 0.5) - 0.22 * pol
        rough = np.clip(dry_r * (1.0 - is_wet) + (0.24 - 0.09 * pol) * is_wet, 0.15, 0.94)
    a2 = np.power(rough, 4.0)
    fres = 0.04 + 0.96 * np.power(1.0 - ndotv, 5.0)
    ndoth = np.clip(0.96 - 0.15 * np.abs(u - 0.5), 0.0, 1.0)
    denom = np.pi * np.power((ndoth * ndoth) * (a2 - 1.0) + 1.0, 2.0)
    spec = (a2 / np.maximum(denom, 1e-5)) * fres * 0.22
    sun_col = np.array([1.0, 0.82, 0.56], dtype=np.float32)[None, None, :]
    base_col = np.array([0.07, 0.07, 0.072], dtype=np.float32)[None, None, :] * (1.0 - 0.34 * is_wet[:, :, None])
    bar = np.clip(base_col * 3.5 + spec[:, :, None] * sun_col, 0.0, 1.0)
    bar_srgb = np.clip(np.power(bar, 1.0 / 2.2) * 255.0, 0, 255).astype(np.uint8)
    canvas.paste(Image.fromarray(bar_srgb, mode="RGB"), (776, 550))
    draw.text((776, 534), "Grazing Sheen: Top=Dry (polish wave) · Bottom=Wet control", fill=(230, 232, 238))
    draw.line([(776, 660), (1256, 660)], fill=(255, 255, 255), width=1)
    draw.text((776, 774), f"label={label}", fill=(160, 165, 175))

    canvas.save(out_png)

def main():
    bin_path, out_png, label = sys.argv[1], sys.argv[2], sys.argv[3]
    rgba = load_rgba(bin_path)
    metrics = {
        "label": label,
        "channels": {},
        "seams": {},
        "mip_std": {},
        "repeat_corr_g": repeat_corr(rgba[:, :, 1]),
    }
    for ci, name in enumerate(["R", "G", "B", "A"]):
        ch = rgba[:, :, ci]
        metrics["channels"][name] = {
            "min": int(ch.min()),
            "max": int(ch.max()),
            "mean": round(float(ch.mean()), 2),
            "std": round(float(ch.std()), 2),
            "nonzero": int((ch > 0).sum()),
            "nonzero_pct": round(100.0 * float((ch > 0).mean()), 3),
        }
        metrics["seams"][name] = seam_jump_mae(ch)
        metrics["mip_std"][name] = mip_variance_retention(ch)
    render_panel(rgba, label, out_png)
    print(json.dumps(metrics, indent=2))

if __name__ == "__main__":
    main()
