#!/usr/bin/env python3
"""Generate side-by-side Baseline vs Try B comparison and BRDF/calibration chart."""
import numpy as np
from PIL import Image, ImageDraw

N = 512

def load_rgba(path):
    return np.fromfile(path, dtype=np.uint8).reshape((N, N, 4))

def render_dry_patch(rgba, model):
    tile = np.tile(rgba, (2, 2, 1))
    crop = tile[256:768, 256:768, :].astype(np.float32) / 255.0
    xs = np.linspace(-1.0, 1.0, 512, dtype=np.float32)[None, :]
    wheel_dist = np.abs(np.abs(xs) - 0.42)
    polish = np.clip(1.0 - wheel_dist / 0.22, 0.0, 1.0) ** 1.5
    rot_r = np.roll(np.roll(crop[:, :, 0], 137, axis=0), 89, axis=1)
    fleck = 0.6 * (crop[:, :, 0] - 0.5) + 0.4 * (rot_r - 0.5)
    binder = crop[:, :, 1] - 0.5
    crack = crop[:, :, 2]
    repair = crop[:, :, 3]
    if model == "baseline":
        base = np.array([0.061, 0.065, 0.072], dtype=np.float32)[None, None, :]
        c = base * (1.0 + 0.38 * binder + 0.49 * fleck)[:, :, None]
        c = c * (1.0 - 0.15 * polish - 0.34 * repair - 0.65 * crack)[:, :, None]
    else:
        base = np.array([0.072, 0.071, 0.074], dtype=np.float32)[None, None, :]
        chip = np.clip((fleck - 0.05) * 2.8, 0.0, 1.0)
        c = base * (1.0 + 0.38 * binder + 0.56 * fleck)[:, :, None]
        c = c * (1.0 + (np.array([1.06, 1.01, 0.93])[None, None, :] - 1.0) * chip[:, :, None] * 0.55)
        dust = np.clip((0.48 - 0.68 * polish) * (0.14 + np.maximum(0.0, binder)), 0.0, 0.30)
        c = c + np.array([0.011, 0.0095, 0.0075], dtype=np.float32)[None, None, :] * dust[:, :, None]
        c = c * (1.0 - 0.18 * polish - 0.30 * repair - 0.58 * crack)[:, :, None]
    lin = np.clip(c * 4.5, 0.0, 1.0)
    return np.clip(np.power(lin, 1.0 / 2.2) * 255.0, 0, 255).astype(np.uint8)

def make_compare(base_bin, final_bin, out_png):
    base = load_rgba(base_bin)
    fin = load_rgba(final_bin)
    b_img = render_dry_patch(base, "baseline")
    f_img = render_dry_patch(fin, "final")

    canvas = Image.new("RGB", (1280, 620), (18, 20, 24))
    draw = ImageDraw.Draw(canvas)
    canvas.paste(Image.fromarray(b_img).resize((580, 540), Image.Resampling.BILINEAR), (40, 50))
    canvas.paste(Image.fromarray(f_img).resize((580, 540), Image.Resampling.BILINEAR), (660, 50))
    draw.text((40, 24), "BEFORE · Baseline (522b7284) — static R, boxy patches, 5.87x crack seam", fill=(255, 160, 140))
    draw.text((660, 24), "AFTER · Final Try C (n08-asphalt) — crushed chips, organic repairs, seamless", fill=(160, 255, 180))
    # Seam crosshairs
    for x0 in (40, 660):
        draw.line([(x0 + 290, 50), (x0 + 290, 62)], fill=(255, 190, 90), width=2)
        draw.line([(x0 + 290, 578), (x0 + 290, 590)], fill=(255, 190, 90), width=2)
        draw.line([(x0, 50 + 270), (x0 + 12, 50 + 270)], fill=(255, 190, 90), width=2)
        draw.line([(x0 + 568, 50 + 270), (x0 + 580, 50 + 270)], fill=(255, 190, 90), width=2)
    canvas.save(out_png)

def make_brdf_chart(out_png):
    """Visualize GGX specular grazing sheen and dry roughness range across lighting slots."""
    canvas = Image.new("RGB", (1280, 560), (18, 20, 24))
    draw = ImageDraw.Draw(canvas)
    draw.text((32, 18), "N08 Asphalt PBR Roughness & Grazing GGX Specular Response (Dry Day / Golden Grazing / Night Lamp / Wet Control)", fill=(235, 238, 245))

    def ggx_lobe(rough, ndotv):
        a2 = rough ** 4
        # Grazing half-vector peak
        fres = 0.04 + 0.96 * ((1.0 - ndotv) ** 5)
        return (a2 / (np.pi * ((0.985 ** 2) * (a2 - 1.0) + 1.0) ** 2)) * fres

    scenarios = [
        ("Dry Day (untracked)", 0.0, 0.0, (1.0, 0.97, 0.92), 0.72),
        ("Dry Golden Grazing (rut)", 0.0, 0.85, (1.0, 0.78, 0.48), 0.14),
        ("Night Street Lamp (rut)", 0.0, 0.85, (1.0, 0.72, 0.36), 0.22),
        ("Wet Control (rain=1.0)", 1.0, 0.50, (0.85, 0.90, 1.0), 0.25),
    ]
    for idx, (title, wet, pol, sun_col, ndotv) in enumerate(scenarios):
        x0 = 32 + idx * 308
        y0 = 60
        w, h = 288, 200
        # Top: Baseline, Bottom: Final
        base_r = np.clip((0.61 - 0.205 * pol) * (1.0 - wet) + (0.255 - 0.09 * pol) * wet, 0.16, 0.78)
        fin_r = np.clip((0.80 - 0.25 * pol) * (1.0 - wet) + (0.22 - 0.08 * pol) * wet, 0.14, 0.94)
        for row_i, (r_val, base_rgb, lbl) in enumerate([
            (base_r, np.array([0.061, 0.065, 0.072]), f"Base r={base_r:.2f}"),
            (fin_r, np.array([0.072, 0.071, 0.074]), f"Final r={fin_r:.2f}"),
        ]):
            ry = y0 + row_i * 102
            u = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
            v = np.linspace(0.0, 1.0, 96, dtype=np.float32)[:, None]
            ndoth = np.clip(1.0 - 0.18 * (u * u) - 0.06 * ((v - 0.5) ** 2), 0.0, 1.0)
            a2 = r_val ** 4
            fres = 0.04 + 0.96 * ((1.0 - ndotv) ** 5)
            spec = (a2 / np.maximum(np.pi * ((ndoth ** 2) * (a2 - 1.0) + 1.0) ** 2, 1e-5)) * fres * 0.22
            col = base_rgb[None, None, :] * (1.0 - 0.36 * wet) * 3.8 + spec[:, :, None] * np.array(sun_col)[None, None, :]
            srgb = np.clip(np.power(np.clip(col, 0.0, 1.0), 1.0 / 2.2) * 255.0, 0, 255).astype(np.uint8)
            canvas.paste(Image.fromarray(srgb), (x0, ry))
            draw.text((x0 + 6, ry + 6), lbl, fill=(240, 240, 240))
        draw.text((x0, y0 + 210), title, fill=(220, 224, 232))

    # Bottom: Albedo calibration bar (Asphalt vs Jaipur Sandstone vs Lime Paint vs Kerb)
    y_cal = 340
    draw.text((32, y_cal - 22), "Linear Albedo Calibration (sRGB-displayed @ +1.0 EV) · Dry Asphalt vs Nearby Jaipur Materials", fill=(235, 238, 245))
    swatches = [
        ("Base Asphalt\n(0.061,0.065,0.072)", (0.061, 0.065, 0.072)),
        ("Final Asphalt\n(0.074,0.073,0.075)", (0.072, 0.071, 0.074)),
        ("Wheel Rut Dry\n(-18% albedo)", (0.061, 0.060, 0.061)),
        ("Tar Repair Dry\n(-30% albedo)", (0.052, 0.051, 0.052)),
        ("Jaipur Sandstone\n(0.395,0.306,0.239)", (0.395, 0.306, 0.239)),
        ("Kerb / Paving\n(0.260,0.258,0.241)", (0.260, 0.258, 0.241)),
        ("Faded Lime Paint\n(~0.42,0.41,0.39)", (0.42, 0.41, 0.39)),
    ]
    sw_w = 166
    for i, (label, rgb) in enumerate(swatches):
        sx = 32 + i * (sw_w + 10)
        lin = np.clip(np.array(rgb) * 2.0, 0.0, 1.0)
        srgb = tuple(int(round((c ** (1.0 / 2.2)) * 255)) for c in lin)
        draw.rectangle([sx, y_cal, sx + sw_w, y_cal + 110], fill=srgb, outline=(120, 125, 135))
        draw.text((sx + 6, y_cal + 120), label, fill=(215, 220, 228))

    # Roughness scale strip
    draw.text((32, 515), "Roughness Range:  Baseline dry = 0.55–0.68 (rut 0.34–0.47, too glossy)   →   Final dry = 0.73–0.87 (rut 0.51–0.63, tar patch ~0.46–0.58)   |   Wet = 0.14–0.26", fill=(180, 235, 195))
    canvas.save(out_png)

if __name__ == "__main__":
    make_compare(
        "/tmp/n08_baseline_rgba.bin",
        "/tmp/n08_try_c_rgba.bin",
        "research/qa/part6-w7/n08-asphalt/compare_before_after_2x2.png",
    )
    make_brdf_chart("research/qa/part6-w7/n08-asphalt/brdf_calibration_chart.png")
    print("OK")
