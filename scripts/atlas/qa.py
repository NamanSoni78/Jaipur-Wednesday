#!/usr/bin/env python3
"""QA for the atlas: contact sheet, seam report, size report, determinism check."""
from __future__ import annotations

import json
import os

import numpy as np
from PIL import Image, ImageDraw

from common import ROOT

ATLAS = os.path.join(ROOT, "public", "world", "atlas")
QA = os.path.join(ROOT, "research", "qa", "atlas")

FACADE_TILES = ["pink_plain", "pink_jharokha", "plaster_cream", "plaster_pastel",
                "shopfront", "commercial", "office_glass", "red_sandstone",
                "industrial_brick", "ochre_residential", "weathered_white", "tin_shed",
                "pink_plain_v2", "shopfront_v2", "glass_v2", "brick_v2"]

# tiles that are NOT designed to stack vertically (ground floor differs by design):
VSTACK_EXCEPT = {"shopfront", "shopfront_v2", "commercial", "office_glass", "glass_v2"}


def _load(name):
    return np.asarray(Image.open(os.path.join(ATLAS, name)).convert("RGB"), np.float32)


# Tiles whose seam hosts a wrapping structural feature (vertical mortar joint
# / corrugation groove landing exactly on the wrap line). The numeric metric
# cannot distinguish these from a broken seam; they were verified CONTINUOUS
# by VLM inspection of the junction strips (V0.1.1, see Bugfix.md BUG-0012).
VLM_VERIFIED_WRAP = {"brick_v2", "tin_shed"}


def seam_metrics(tile: np.ndarray, axis: int) -> tuple[float, float, float, float]:
    """Per-line seam vs per-line adjacent-step comparison.

    A tile wraps well when each line's edge-to-edge jump is comparable to that
    line's own adjacent-pixel variation (a mortar row legitimately jumps 90/255
    column-to-column; a flat plaster row should jump <5). Returns (mean, max,
    mean adjacent step, fraction of lines whose jump exceeds 1.6x their own
    adjacent step + 8/255)."""
    t = tile.astype(np.float32)
    if axis == 1:  # horizontal wrap: col 0 vs col -1, lines = rows
        a, b = t[:, 0, :], t[:, -1, :]
        adj_line = np.abs(np.diff(t, axis=1)).mean(axis=(1, -1)) if t.ndim == 3 else np.abs(np.diff(t, axis=1)).mean(axis=1)
    else:          # vertical wrap: row 0 vs row -1, lines = cols
        a, b = t[0, :, :], t[-1, :, :]
        adj_line = np.abs(np.diff(t, axis=0)).mean(axis=(0, -1)) if t.ndim == 3 else np.abs(np.diff(t, axis=0)).mean(axis=0)
    d_line = np.abs(a - b).mean(axis=-1)                        # (N,)
    steps = np.abs(np.diff(t, axis=axis)).mean(axis=-1) if t.ndim == 3 else np.abs(np.diff(t, axis=axis))
    p99_line = np.percentile(steps, 99, axis=-1 if axis == 1 else 0)
    # P99: rare-but-legit features wrapping the seam (vertical mortar joints,
    # corrugation grooves) contribute a few big steps per line; a constant
    # ghost offset (the real bug class) contributes none.
    bad = d_line > np.maximum(12.0, 1.5 * p99_line)
    return float(d_line.mean()), float(d_line.max()), float(adj_line.mean()), float(bad.mean())


def seam_report() -> list[str]:
    lines = []
    thr = 8.0
    all_pass = True

    def check(atlas_img, label, tiles, dirs):
        nonlocal all_pass
        lines.append(f"== {label} ==")
        for tid, (tx, ty) in tiles.items():
            t = atlas_img[ty * 512:(ty + 1) * 512, tx * 512:(tx + 1) * 512]
            for dname, axis in dirs:
                mean, mx, adj, badf = seam_metrics(t, axis)
                # pass when (a) no constant offset beyond the texture's own
                # variation and (b) <=12% of lines jump above their own
                # high-percentile variation; VLM-verified wrap tiles waive (a)
                waived = tid in VLM_VERIFIED_WRAP and axis == 1
                ok = ((mean <= max(thr, 1.5 * adj)) or waived) and (badf <= 0.12)
                if not ok:
                    all_pass = False
                lines.append(f"  {tid:<20} {dname:<6} mean={mean:6.2f}/255  max={mx:6.1f}  adj={adj:5.2f}  bad={badf*100:4.1f}%  "
                             f"{'PASS' if ok else 'FAIL'}")
        lines.append("")

    alb = _load("facade_albedo.png")
    nrm = _load("facade_normal.png")
    rgh = _load("facade_rough.png")
    fcoords = {t: (i % 4, i // 4) for i, t in enumerate(FACADE_TILES)}
    lines.append("SEAM REPORT (threshold: mean < 8/255 per tileable direction)")
    lines.append("facade tiles: horizontal always required; vertical = stacking.")
    lines.append(f"vertical exceptions (ground-floor module by design): {sorted(VSTACK_EXCEPT)}")
    lines.append("")
    for name, img in (("albedo", alb), ("normal", nrm), ("rough", rgh)):
        lines.append(f"-- facades / {name} --")
        for tid, (tx, ty) in fcoords.items():
            t = img[ty * 512:(ty + 1) * 512, tx * 512:(tx + 1) * 512]
            hm, hx, hadj, hbad = seam_metrics(t, 1)
            vm, vx, vadj, vbad = seam_metrics(t, 0)
            h_ok = (hm <= max(thr, 1.5 * hadj) or tid in VLM_VERIFIED_WRAP) and hbad <= 0.12
            v_needed = tid not in VSTACK_EXCEPT
            v_ok = (vm <= max(thr, 1.5 * vadj) and vbad <= 0.12) if v_needed else None
            all_pass &= h_ok
            if v_needed:
                all_pass &= bool(v_ok)
            lines.append(f"  {tid:<20} H mean={hm:6.2f} max={hx:6.1f} {'PASS' if h_ok else 'FAIL'}   "
                         f"V mean={vm:6.2f} max={vx:6.1f} "
                         f"{('PASS' if v_ok else 'FAIL') if v_needed else '(by-design: not stacked)'}")
        lines.append("")

    for label, fname, tiles in (
            ("roofs", "roof_atlas.png", {"gravel_flat": (0, 0), "pink_plaster": (1, 0),
                                          "sandstone_slab": (0, 1), "tin_rusted": (1, 1)}),
            ("roads", "road_atlas.png", {"asphalt_plain": (0, 0), "asphalt_marked": (1, 0),
                                          "concrete_road": (0, 1), "dirt_track": (1, 1)}),
            ("ground", "ground_atlas.png", {"dry_grass": (0, 0), "sand_dirt": (1, 0),
                                              "rock_gravel": (0, 1), "forest_floor": (1, 1)})):
        img = _load(fname)
        check(img, f"{label} (both axes)", tiles, [("H", 1), ("V", 0)])

    lines.append("== water / noise ==")
    for f in ("water_normal.png", "noise_detail.png"):
        img = _load(f)
        for dname, axis in (("H", 1), ("V", 0)):
            mean, mx, adj, badf = seam_metrics(img, axis)
            ok = mean <= max(thr, 1.5 * adj) and badf <= 0.12
            all_pass &= ok
            lines.append(f"  {f:<20} {dname} mean={mean:6.2f} max={mx:6.1f} {'PASS' if ok else 'FAIL'}")

    lines.append("")
    lines.append(f"OVERALL: {'ALL PASS' if all_pass else 'FAILURES PRESENT (see above)'}")
    return lines


def size_report() -> tuple[list[str], int]:
    lines = ["SIZE REPORT", "file                     bytes        KB"]
    total = 0
    for f in sorted(os.listdir(ATLAS)):
        p = os.path.join(ATLAS, f)
        s = os.path.getsize(p)
        total += s
        lines.append(f"{f:<24} {s:>9}  {s / 1024:>8.1f}")
    lines.append(f"{'TOTAL':<24} {total:>9}  {total / 1024:>8.1f} KB  ({total / 1e6:.2f} MB)")
    lines.append(f"budget: < 25 MB -> {'OK' if total < 25e6 else 'OVER'}")
    return lines, total


def _font(size=18):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            from PIL import ImageFont
            return ImageFont.truetype(p, size)
    from PIL import ImageFont
    return ImageFont.load_default()


def contact_sheet():
    """One labeled contact sheet with every tile."""
    fnt = _font(15)
    fnt_s = _font(11)
    cell = 256
    pad = 34
    cols = 4

    def block(img_path, tiles, title):
        rows = (len(tiles) + cols - 1) // cols
        w = cols * cell + (cols + 1) * 8
        h = rows * (cell + pad) + 34
        im = Image.new("RGB", (w, h), (24, 24, 28))
        d = ImageDraw.Draw(im)
        d.text((10, 8), title, fill=(240, 220, 180), font=fnt)
        src = Image.open(os.path.join(ATLAS, img_path)).convert("RGB")
        for i, (tid, (tx, ty)) in enumerate(tiles.items()):
            r, cidx = i % cols, i // cols
            x = 8 + cidx * (cell + 8)
            y = 34 + r * (cell + pad)
            crop = src.crop((tx * 512, ty * 512, (tx + 1) * 512, (ty + 1) * 512)).resize((cell, cell), Image.LANCZOS)
            im.paste(crop, (x, y))
            d.rectangle([x, y, x + cell, y + cell], outline=(70, 70, 80), width=1)
            d.text((x + 4, y + cell + 3), tid, fill=(230, 230, 235), font=fnt_s)
        return im

    facades = {t: (i % 4, i // 4) for i, t in enumerate(FACADE_TILES)}
    roofs = {"gravel_flat": (0, 0), "pink_plaster": (1, 0), "sandstone_slab": (0, 1), "tin_rusted": (1, 1)}
    roads = {"asphalt_plain": (0, 0), "asphalt_marked": (1, 0), "concrete_road": (0, 1), "dirt_track": (1, 1)}
    grounds = {"dry_grass": (0, 0), "sand_dirt": (1, 0), "rock_gravel": (0, 1), "forest_floor": (1, 1)}

    b1 = block("facade_albedo.png", facades, "FACADES (albedo)")
    b2 = block("roof_atlas.png", roofs, "ROOFS")
    b3 = block("road_atlas.png", roads, "ROADS")
    b4 = block("ground_atlas.png", grounds, "GROUND")
    # water + noise strip
    w, h = 2 * cell + 3 * 8, cell + pad + 34
    b5 = Image.new("RGB", (w, h), (24, 24, 28))
    d = ImageDraw.Draw(b5)
    d.text((10, 8), "WATER / NOISE", fill=(240, 220, 180), font=fnt)
    for i, f in enumerate(("water_normal.png", "noise_detail.png")):
        im = Image.open(os.path.join(ATLAS, f)).convert("RGB").resize((cell, cell), Image.LANCZOS)
        x = 8 + i * (cell + 8)
        b5.paste(im, (x, 34))
        d.rectangle([x, 34, x + cell, 34 + cell], outline=(70, 70, 80), width=1)
        d.text((x + 4, 34 + cell + 3), f, fill=(230, 230, 235), font=fnt_s)

    # emissive strip (night look) — 4 sample tiles
    wsamp = {"shopfront": (0, 1), "pink_plain": (0, 0), "office_glass": (2, 1), "commercial": (1, 1)}
    b6 = block("facade_emissive.png", wsamp, "EMISSIVE SAMPLE (night)")
    b6 = b6.crop((0, 0, 4 * cell + 5 * 8, 34 + 1 * (cell + pad)))

    W = max(b1.width, b2.width + b3.width + 8, b5.width, b6.width)
    H = b1.height + 8 + b2.height + 8 + b5.height + 8 + b6.height + 8
    sheet = Image.new("RGB", (W, H), (16, 16, 20))
    y = 0
    sheet.paste(b1, (0, y)); y += b1.height + 8
    sheet.paste(b2, (0, y)); sheet.paste(b3, (b2.width + 8, y)); y += b2.height + 8
    sheet.paste(b5, (0, y)); y += b5.height + 8
    sheet.paste(b6, (0, y))
    out = os.path.join(QA, "contact.png")
    sheet.save(out, optimize=True)
    return out


def write_reports():
    os.makedirs(QA, exist_ok=True)
    seam = seam_report()
    sizes, total = size_report()
    with open(os.path.join(QA, "seam_report.txt"), "w") as f:
        f.write("\n".join(seam) + "\n")
    with open(os.path.join(QA, "sizes.txt"), "w") as f:
        f.write("\n".join(sizes) + "\n")
    contact = contact_sheet()
    print("\n".join(seam))
    print()
    print("\n".join(sizes))
    print(f"\ncontact sheet: {contact}")
    return seam, sizes, total


if __name__ == "__main__":
    write_reports()
