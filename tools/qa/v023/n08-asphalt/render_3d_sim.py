#!/usr/bin/env python3
"""
Offline 1280x800 perspective PBR shader verifier for roadWear.ts + roadGrid.ts.
Executes the exact world-space UVs (p/12. and rotated mat2(.8,.6,-.6,.8)*p/3.7),
trilinear mipmap pyramid, lane trackPolish, gutter sand dust, asphaltAt(),
asphaltRoughness(), Cook-Torrance GGX specular + Schlick Fresnel, ACES filmic
tone mapping, Jaipur sandstone kerbs, faded lime lane paint, and street-lamp pools.

NOTE: This is a deterministic offline shader verifier, NOT a live Chromium WebGL
capture of the full Jaipur city.
"""
import json
import sys
import numpy as np
from PIL import Image, ImageDraw

W, H = 1280, 800
N = 512

def build_mip_chain(rgba_u8: np.ndarray):
    """Build 512..4 box-filtered float32 mipmap pyramid in [0, 1]."""
    cur = rgba_u8.astype(np.float32) / 255.0
    mips = [cur]
    while cur.shape[0] > 4:
        cur = 0.25 * (cur[0::2, 0::2] + cur[1::2, 0::2] + cur[0::2, 1::2] + cur[1::2, 1::2])
        mips.append(cur)
    return mips

def sample_mip_bilinear(mip: np.ndarray, u: np.ndarray, v: np.ndarray):
    s = mip.shape[0]
    fx = (u % 1.0) * s - 0.5
    fy = (v % 1.0) * s - 0.5
    x0 = np.floor(fx).astype(np.int32)
    y0 = np.floor(fy).astype(np.int32)
    tx = (fx - x0)[:, :, None]
    ty = (fy - y0)[:, :, None]
    x0m = x0 & (s - 1)
    y0m = y0 & (s - 1)
    x1m = (x0 + 1) & (s - 1)
    y1m = (y0 + 1) & (s - 1)
    c00 = mip[y0m, x0m]
    c10 = mip[y0m, x1m]
    c01 = mip[y1m, x0m]
    c11 = mip[y1m, x1m]
    return (1.0 - ty) * ((1.0 - tx) * c00 + tx * c10) + ty * ((1.0 - tx) * c01 + tx * c11)

def sample_trilinear(mips, u: np.ndarray, v: np.ndarray, lod: np.ndarray):
    max_lod = len(mips) - 1
    lod_c = np.clip(lod, 0.0, float(max_lod))
    l0 = np.floor(lod_c).astype(np.int32)
    l1 = np.minimum(l0 + 1, max_lod)
    frac = (lod_c - l0)
    out = np.zeros(u.shape + (4,), dtype=np.float32)
    for lvl in range(len(mips)):
        m0 = l0 == lvl
        if np.any(m0):
            s0 = sample_mip_bilinear(mips[lvl], u[m0][:, None], v[m0][:, None])[:, 0, :]
            out[m0] += s0 * (1.0 - frac[m0][:, None])
        m1 = l1 == lvl
        if np.any(m1):
            s1 = sample_mip_bilinear(mips[lvl], u[m1][:, None], v[m1][:, None])[:, 0, :]
            out[m1] += s1 * frac[m1][:, None]
    return out

def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def aces_tonemap(x):
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0)

def render_corridor(mips, model: str, road_half_width: float, slot: str, wet: float = 0.0, cam_h: float = 1.65, pitch_deg: float = -6.5):
    """Render 1280x800 perspective view down a Jaipur road corridor."""
    # Camera at (0, cam_h, 0) looking +Z with slight downward pitch
    fov_y = np.deg2rad(48.0)
    fy = 1.0 / np.tan(fov_y * 0.5)
    fx = fy * (H / W)
    pitch = np.deg2rad(pitch_deg)
    cp, sp = np.cos(pitch), np.sin(pitch)

    px = (np.arange(W, dtype=np.float32) + 0.5) / W * 2.0 - 1.0
    py = 1.0 - (np.arange(H, dtype=np.float32) + 0.5) / H * 2.0
    gx, gy = np.meshgrid(px, py)

    # Ray in camera space -> world space
    dx_c = gx / fx
    dy_c = gy / fy
    dz_c = np.ones_like(gx)
    inv_len = 1.0 / np.sqrt(dx_c * dx_c + dy_c * dy_c + dz_c * dz_c)
    dx_c *= inv_len
    dy_c *= inv_len
    dz_c *= inv_len

    # Pitch around X: y' = y*cp + z*sp, z' = -y*sp + z*cp
    rx = dx_c
    ry = dy_c * cp + dz_c * sp
    rz = -dy_c * sp + dz_c * cp

    # Sky gradient by time slot
    if slot == "day":
        sky_top = np.array([0.18, 0.42, 0.78], dtype=np.float32)
        sky_hor = np.array([0.62, 0.74, 0.86], dtype=np.float32)
        sun_dir = np.array([0.28, 0.78, 0.56], dtype=np.float32)
        sun_col = np.array([3.6, 3.45, 3.15], dtype=np.float32)
        amb_col = np.array([0.62, 0.70, 0.82], dtype=np.float32)
        exposure = 0.95
    elif slot == "golden":
        sky_top = np.array([0.16, 0.24, 0.46], dtype=np.float32)
        sky_hor = np.array([0.96, 0.58, 0.28], dtype=np.float32)
        sun_dir = np.array([0.06, 0.14, 0.988], dtype=np.float32)  # Low grazing ahead
        sun_col = np.array([4.6, 2.55, 1.05], dtype=np.float32)
        amb_col = np.array([0.46, 0.34, 0.26], dtype=np.float32)
        exposure = 1.05
    else:  # night
        sky_top = np.array([0.012, 0.018, 0.036], dtype=np.float32)
        sky_hor = np.array([0.045, 0.038, 0.048], dtype=np.float32)
        sun_dir = np.array([0.2, 0.5, 0.84], dtype=np.float32)
        sun_col = np.array([0.06, 0.08, 0.14], dtype=np.float32)  # Moonlight
        amb_col = np.array([0.035, 0.042, 0.065], dtype=np.float32)
        exposure = 1.45
    sun_dir = sun_dir / np.linalg.norm(sun_dir)

    sky_t = np.clip(ry * 2.4, 0.0, 1.0)[:, :, None]
    img_lin = sky_hor[None, None, :] * (1.0 - sky_t) + sky_top[None, None, :] * sky_t
    # Sun disc in sky
    sun_dot = np.clip(rx * sun_dir[0] + ry * sun_dir[1] + rz * sun_dir[2], 0.0, 1.0)
    if slot != "night":
        img_lin += sun_col[None, None, :] * (np.power(sun_dot, 220.0)[:, :, None] * 1.4 + np.power(sun_dot, 16.0)[:, :, None] * 0.18)

    # Intersect ground plane y = 0
    ground = ry < -1e-4
    t_hit = np.where(ground, -cam_h / np.minimum(ry, -1e-4), 1e5)
    valid = ground & (t_hit > 0.2) & (t_hit < 180.0)

    wx = rx * t_hit
    wz = rz * t_hit
    view_m = t_hit

    # Compute screen-space UV footprint for mipmap LOD (world / 12m, 512px)
    # Approximate d(wx,wz)/d(screen_y) along grazing rays
    du_px = (t_hit / (W * 0.5 * fx)) * (N / 12.0)
    dv_px = (t_hit * t_hit / (cam_h * H * 0.5 * fy)) * (N / 12.0)
    # Use anisotropic-ish geometric mean capped for realistic WebGL mip behavior
    footprint = np.sqrt(np.maximum(du_px * dv_px, 1e-6))
    lod_wear = np.log2(np.maximum(footprint, 1.0))
    lod_agg = np.log2(np.maximum(footprint * (12.0 / 3.7), 1.0))

    # Sample uRoadWear at exact roadGrid.ts UVs
    u1, v1 = wx / 12.0, wz / 12.0
    u2 = (0.8 * wx - 0.6 * wz) / 3.7
    v2 = (0.6 * wx + 0.8 * wz) / 3.7
    wear = sample_trilinear(mips, u1, v1, lod_wear)
    agg = sample_trilinear(mips, u2, v2, lod_agg)

    fleck = 0.6 * (wear[:, :, 0] - 0.5) + 0.4 * (agg[:, :, 0] - 0.5)
    road_var = wear[:, :, 1]
    binder = road_var - 0.5
    detail = 1.0 - smoothstep(14.0, 65.0, view_m)

    # Exact roadGrid.ts lane polish & gutter dust
    gutter = road_half_width - np.abs(wx)
    sand = 1.0 - smoothstep(0.02, 0.78, gutter + 0.46 * binder + 0.11 * fleck)
    width = max(2.0, road_half_width * 2.0)
    pitch_lane = width / max(1.0, np.floor(width / 3.35 + 0.5))
    lateral = np.mod(wx + road_half_width, pitch_lane) - pitch_lane * 0.5
    wheel = np.abs(np.abs(lateral + 0.11 * binder) - 0.78)
    track_polish = (1.0 - smoothstep(0.08, 0.47, wheel)) * (0.78 + 0.42 * binder)

    # Exact asphaltAt() & asphaltRoughness()
    if model == "baseline":
        base = np.array([0.061, 0.065, 0.072], dtype=np.float32)[None, None, :] * (1.0 + 0.38 * binder + 0.49 * fleck)[:, :, None]
        tar = base * (1.0 - 0.15 * track_polish - 0.34 * wear[:, :, 3] - 0.65 * wear[:, :, 2] * detail)[:, :, None] * (1.0 - 0.34 * wet)
        dry_r = 0.61 + 0.13 * (road_var - 0.5) - 0.205 * track_polish
        rough = np.clip(dry_r * (1.0 - wet) + (0.255 - 0.09 * track_polish) * wet, 0.16, 0.78)
    else:
        grain = (0.26 + (0.58 - 0.26) * detail) * fleck
        base = np.array([0.072, 0.071, 0.074], dtype=np.float32)[None, None, :] * (1.0 + 0.36 * binder + grain)[:, :, None]
        chip = np.clip((fleck - 0.05) * 2.8, 0.0, 1.0)
        stone_tint = np.array([1.06, 1.01, 0.93], dtype=np.float32)[None, None, :]
        base = base * (1.0 + (stone_tint - 1.0) * (chip * 0.55 * detail)[:, :, None])
        dust = np.clip((0.46 - 0.68 * track_polish) * (0.14 + np.maximum(0.0, binder)), 0.0, 0.28) * (1.0 - wet)
        base = base + np.array([0.011, 0.0095, 0.0075], dtype=np.float32)[None, None, :] * dust[:, :, None]
        tar = base * (1.0 - 0.18 * track_polish - 0.30 * wear[:, :, 3] - 0.58 * wear[:, :, 2] * detail)[:, :, None] * (1.0 - 0.36 * wet)
        dry_r = 0.80 + 0.24 * (road_var - 0.5) - 0.25 * track_polish
        rough = np.clip(dry_r * (1.0 - wet) + (0.22 - 0.08 * track_polish) * wet, 0.14, 0.94)

    # Apply roadGrid.ts kerb sand & gutter darkening + part2Atlas p2Wear modulation
    sand_col = np.array([0.28, 0.195, 0.123], dtype=np.float32)[None, None, :] * (0.91 + fleck)[:, :, None]
    tar = tar * (1.0 - sand[:, :, None] * 0.58) + sand_col * (sand[:, :, None] * 0.58)
    tar *= (0.62 + 0.38 * smoothstep(0.0, 0.095, gutter))[:, :, None]
    tar *= (0.93 + 0.12 * road_var)[:, :, None]

    # Dashed center lane paint (roadGrid.ts vRoad.w==4 faded lime paint)
    dash = (np.mod(wz, 6.0) < 2.6) & (np.abs(wx) < 0.085)
    edge_line = np.abs(np.abs(wx) - (road_half_width - 0.32)) < 0.065
    is_paint = dash | edge_line
    intact = smoothstep(-0.32, 0.06, binder + 0.72 * fleck)
    paint_rgb = np.array([0.073, 0.073, 0.073])[None, None, :] * (1.0 - (0.24 + 0.72 * intact))[:, :, None] + \
                np.array([0.52, 0.50, 0.46])[None, None, :] * 0.81 * (0.24 + 0.72 * intact)[:, :, None]
    albedo = np.where(is_paint[:, :, None], paint_rgb, tar)
    rough = np.where(is_paint, 0.48 * (1.0 - wet) + 0.24 * wet, rough)

    # Jaipur sandstone kerb + footpath outside road_half_width
    is_kerb = (np.abs(wx) >= road_half_width) & (np.abs(wx) < road_half_width + 0.35)
    is_foot = np.abs(wx) >= road_half_width + 0.35
    kerb_rgb = np.array([0.26, 0.258, 0.241], dtype=np.float32)[None, None, :] * (0.93 + 0.25 * binder + 0.22 * fleck)[:, :, None]
    foot_rgb = np.array([0.395, 0.306, 0.239], dtype=np.float32)[None, None, :] * (0.85 + 0.22 * binder + 0.18 * fleck)[:, :, None]
    albedo = np.where(is_kerb[:, :, None], kerb_rgb, np.where(is_foot[:, :, None], foot_rgb, albedo))
    rough = np.where(is_kerb | is_foot, 0.88 * (1.0 - wet * 0.45), rough)

    # Cook-Torrance GGX PBR shading (N = (0, 1, 0), V = (-rx, -ry, -rz))
    vx, vy, vz = -rx, -ry, -rz
    ndotv = np.clip(vy, 0.001, 1.0)

    def eval_light(lx, ly, lz, l_col):
        ndotl = np.broadcast_to(np.clip(ly, 0.0, 1.0), vx.shape)
        hx, hy, hz = lx + vx, ly + vy, lz + vz
        hlen = np.sqrt(np.maximum(hx * hx + hy * hy + hz * hz, 1e-8))
        ndoth = np.clip(hy / hlen, 0.0, 1.0)
        vdoth = np.clip((vx * hx + vy * hy + vz * hz) / hlen, 0.0, 1.0)
        a = rough * rough
        a2 = a * a
        denom = (ndoth * ndoth) * (a2 - 1.0) + 1.0
        D = a2 / np.maximum(np.pi * denom * denom, 1e-6)
        k = (rough + 1.0) ** 2 / 8.0
        G = (ndotv / (ndotv * (1.0 - k) + k)) * (ndotl / (ndotl * (1.0 - k) + k))
        F = 0.04 + 0.96 * np.power(1.0 - vdoth, 5.0)
        spec = (D * G * F) / np.maximum(4.0 * ndotv * ndotl, 1e-4)
        diff = albedo / np.pi
        return (diff * (1.0 - F)[:, :, None] + spec[:, :, None]) * (ndotl[:, :, None] * l_col)

    lit = eval_light(sun_dir[0], sun_dir[1], sun_dir[2], sun_col[None, None, :])
    # Hemisphere sky ambient + Fresnel IBL grazing sheen
    f_ibl = 0.04 + (np.maximum(1.0 - rough, 0.04) - 0.04) * np.power(1.0 - ndotv, 5.0)
    lit += albedo * amb_col[None, None, :] * 0.55 + sky_hor[None, None, :] * (f_ibl * (0.38 if slot != "night" else 0.25))[:, :, None]

    # Street lamps at night (paired sodium/warm-LED poles every 24m on both kerbs)
    if slot == "night":
        lamp_col = np.array([2.8, 1.72, 0.72], dtype=np.float32) * 32.0
        for z_lamp in (14.0, 38.0, 62.0, 86.0):
            for side in (-1.0, 1.0):
                lx_p = side * (road_half_width + 0.6) - wx
                ly_p = np.full_like(wx, 6.8)
                lz_p = z_lamp - wz
                d2 = lx_p * lx_p + ly_p * ly_p + lz_p * lz_p
                inv_d = 1.0 / np.sqrt(np.maximum(d2, 1.0))
                atten = 1.0 / (d2 + 18.0)
                lit += eval_light(lx_p * inv_d, ly_p * inv_d, lz_p * inv_d, lamp_col[None, None, :] * atten[:, :, None])

    # Atmospheric perspective haze
    fog = 1.0 - np.exp(-view_m / (220.0 if slot != "golden" else 160.0))
    ground_col = lit * (1.0 - fog[:, :, None]) + sky_hor[None, None, :] * 0.45 * fog[:, :, None]
    final_lin = np.where(valid[:, :, None], ground_col, img_lin)
    tone = aces_tonemap(final_lin * exposure)
    srgb = np.clip(np.power(tone, 1.0 / 2.2) * 255.0, 0, 255).astype(np.uint8)

    # Compute quantitative metrics on the carriageway region (valid & |wx| < road_half_width)
    road_mask = valid & (np.abs(wx) < road_half_width - 0.4) & (wz > 3.0) & (wz < 70.0)
    luma = 0.2126 * srgb[:, :, 0] + 0.7152 * srgb[:, :, 1] + 0.0722 * srgb[:, :, 2]
    road_luma = luma[road_mask]
    paint_mask = valid & is_paint & (wz > 4.0) & (wz < 40.0)
    paint_luma = float(np.mean(luma[paint_mask])) if np.any(paint_mask) else 0.0
    asph_luma = float(np.mean(road_luma)) if road_luma.size else 1.0

    # Measure 6 world-space slab seam transects (z = 10, 20, 30, 40, 50, 60 m)
    seam_jumps = []
    for z_seam in (10.0, 20.0, 30.0, 40.0, 50.0, 60.0):
        # Find image row closest to z_seam along center lane
        col_c = W // 2
        zs = wz[:, col_c]
        ok = valid[:, col_c]
        if np.any(ok):
            row_i = int(np.argmin(np.where(ok, np.abs(zs - z_seam), 1e9)))
            if 2 < row_i < H - 3:
                span = slice(W // 2 - 80, W // 2 + 80)
                jump = float(np.mean(np.abs(luma[row_i, span] - luma[row_i - 1, span])))
                seam_jumps.append(round(jump, 3))

    metrics = {
        "road_luma_mean": round(asph_luma, 2),
        "road_luma_p90": round(float(np.percentile(road_luma, 90)), 2) if road_luma.size else 0.0,
        "clip_pct": round(100.0 * float(np.mean(road_luma > 245.0)), 3) if road_luma.size else 0.0,
        "paint_contrast": round(paint_luma / max(asph_luma, 1.0), 2),
        "seam_transect_jumps_6": seam_jumps,
        "seam_jump_max": round(max(seam_jumps), 3) if seam_jumps else 0.0,
    }
    return srgb, metrics

def make_split_pair(base_img, fin_img, title, subtitle_l, subtitle_r, out_png):
    """Create 1280x800 split-screen (left=before, right=after) with identical camera."""
    out = np.zeros((H, W, 3), dtype=np.uint8)
    out[:, :W // 2, :] = base_img[:, :W // 2, :]
    out[:, W // 2:, :] = fin_img[:, W // 2:, :]
    im = Image.fromarray(out)
    draw = ImageDraw.Draw(im)
    draw.line([(W // 2, 0), (W // 2, H)], fill=(255, 220, 120), width=2)
    draw.rectangle([0, 0, W, 36], fill=(16, 18, 22))
    draw.text((16, 10), f"{title}   |   LEFT: {subtitle_l}", fill=(255, 175, 150))
    draw.text((W // 2 + 16, 10), f"RIGHT: {subtitle_r}", fill=(165, 255, 185))
    im.save(out_png)

def main():
    base_rgba = np.fromfile("/tmp/n08_baseline_rgba.bin", dtype=np.uint8).reshape((N, N, 4))
    fin_rgba = np.fromfile("/tmp/n08_try_c_rgba.bin", dtype=np.uint8).reshape((N, N, 4))
    m_base = build_mip_chain(base_rgba)
    m_fin = build_mip_chain(fin_rgba)

    cases = [
        ("urban_day", 3.5, "day", 0.0, "Urban 2-Lane (7m) · Dry Day"),
        ("urban_golden", 3.5, "golden", 0.0, "Urban 2-Lane (7m) · Golden Grazing"),
        ("urban_night", 3.5, "night", 0.0, "Urban 2-Lane (7m) · Night Street Lamps"),
        ("highway_day", 7.0, "day", 0.0, "Highway 4-Lane (14m) · Dry Day"),
        ("highway_golden", 7.0, "golden", 0.0, "Highway 4-Lane (14m) · Golden Grazing"),
        ("highway_night", 7.0, "night", 0.0, "Highway 4-Lane (14m) · Night Street Lamps"),
        ("highway_wet_control", 7.0, "golden", 1.0, "Highway 4-Lane (14m) · WET CONTROL (rain=1.0)"),
    ]

    summary = {}
    for key, hw, slot, wet, label in cases:
        b_img, b_m = render_corridor(m_base, "baseline", hw, slot, wet=wet)
        f_img, f_m = render_corridor(m_fin, "final", hw, slot, wet=wet)
        out_path = f"research/qa/part6-w7/n08-asphalt/sim_{key}_split.png"
        make_split_pair(
            b_img, f_img, label,
            f"Baseline (L={b_m['road_luma_mean']} p90={b_m['road_luma_p90']} clip={b_m['clip_pct']}%)",
            f"Final Try C (L={f_m['road_luma_mean']} p90={f_m['road_luma_p90']} clip={f_m['clip_pct']}%)",
            out_path,
        )
        summary[key] = {"baseline": b_m, "final": f_m, "path": out_path}
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
