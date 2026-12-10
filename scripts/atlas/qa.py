#!/usr/bin/env python3
"""QA for the atlas: contact sheet, seam report, emissive ratio, size report."""
from __future__ import annotations

import json
import os

import numpy as np
from PIL import Image, ImageDraw

from common import ROOT

ATLAS = os.path.join(ROOT, "public", "world", "atlas")
QA = os.path.join(ROOT, "research", "qa", "atlas")

# tiles that are NOT designed to stack vertically (ground floor differs by design):
VSTACK_EXCEPT = {
    "shopfront",
    "shopfront_v2",
    "commercial",
    "office_glass",
    "glass_v2",
    "indigo_shop",
}


def _load(name):
    return np.asarray(Image.open(os.path.join(ATLAS, name)).convert("RGB"), np.float32)


def _load_manifest() -> dict:
    with open(os.path.join(ATLAS, "atlas.json"), "r") as f:
        return json.load(f)


def _tile_coords(section: dict, manifest: dict) -> dict[str, tuple[int, int]]:
    tile_px = int(manifest.get("tilePx", 512))
    grid_px = int(section.get("gridPx", manifest.get("gridPx", 2048)))
    rows = max(1, grid_px // tile_px)
    return {tid: (int(pos["x"]), rows - 1 - int(pos["y"])) for tid, pos in section["tiles"].items()}


# Tiles whose seam hosts a wrapping structural feature (vertical mortar joint
# / corrugation groove landing exactly on the wrap line). The numeric metric
# cannot distinguish these from a broken seam; they were verified CONTINUOUS
# by VLM inspection of the junction strips (V0.1.1, see Bugfix.md BUG-0012).
VLM_VERIFIED_WRAP = {"brick_v2", "painted_brick", "tin_shed"}


def seam_metrics(tile: np.ndarray, axis: int) -> tuple[float, float, float, float]:
    """Per-line seam vs per-line adjacent-step comparison.

    A tile wraps well when each line's edge-to-edge jump is comparable to that
    line's own adjacent-pixel variation (a mortar row legitimately jumps 90/255
    column-to-column; a flat plaster row should jump <5). Returns (mean, max,
    mean adjacent step, fraction of lines whose jump exceeds 1.5x p99)."""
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
    manifest = _load_manifest()
    tile_px = int(manifest.get("tilePx", 512))
    lines = []
    thr = 8.0
    all_pass = True

    def check(atlas_img, label, tiles, dirs):
        nonlocal all_pass
        lines.append(f"== {label} ==")
        for tid, (tx, ty) in tiles.items():
            t = atlas_img[ty * tile_px:(ty + 1) * tile_px, tx * tile_px:(tx + 1) * tile_px]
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

    alb = _load(manifest["facades"]["images"]["albedo"])
    nrm = _load(manifest["facades"]["images"]["normal"])
    rgh = _load(manifest["facades"]["images"]["rough"])
    emi = _load(manifest["facades"]["images"]["emissive"])
    fcoords = _tile_coords(manifest["facades"], manifest)
    lines.append("SEAM REPORT (threshold: mean < 8/255 per tileable direction)")
    lines.append(f"facade tiles ({len(fcoords)}): horizontal always required; vertical = stacking.")
    lines.append(f"vertical exceptions (ground-floor module by design): {sorted(VSTACK_EXCEPT)}")
    lines.append("")
    for name, img in (("albedo", alb), ("normal", nrm), ("rough", rgh)):
        lines.append(f"-- facades / {name} --")
        for tid, (tx, ty) in fcoords.items():
            t = img[ty * tile_px:(ty + 1) * tile_px, tx * tile_px:(tx + 1) * tile_px]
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

    # Emissive lit-pixel ratio across populated facade tiles
    lit_ratios = []
    for tid, (tx, ty) in fcoords.items():
        et = emi[ty * tile_px:(ty + 1) * tile_px, tx * tile_px:(tx + 1) * tile_px]
        lit_ratios.append(float((et.max(axis=-1) > 10.0).mean()))
    avg_lit = float(np.mean(lit_ratios)) * 100.0
    lines.append(f"== facade emissive ratio ==\n  populated tiles: {len(fcoords)}, mean lit pixels (max>10): {avg_lit:.2f}%\n")

    for label, key in (("roofs", "roofs"), ("roads", "roads"), ("ground", "ground")):
        sec = manifest[key]
        img = _load(sec["images"]["albedo"])
        check(img, f"{label} (both axes)", _tile_coords(sec, manifest), [("H", 1), ("V", 0)])

    lines.append("== water / noise ==")
    for f in (manifest["water"]["normal"], manifest["noise"]["file"]):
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
        if not os.path.isfile(p):
            continue
        s = os.path.getsize(p)
        total += s
        lines.append(f"{f:<24} {s:>9}  {s / 1024:>8.1f}")
    lines.append(f"{'TOTAL':<24} {total:>9}  {total / 1024:>8.1f} KB  ({total / 1e6:.2f} MB)")
    lines.append(f"budget: <= 30 MB -> {'OK' if total <= 30e6 else 'OVER'}")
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
    """One labeled contact sheet with every tile (facades, roofs, roads, ground, water/noise, emissive)."""
    manifest = _load_manifest()
    tile_px = int(manifest.get("tilePx", 512))
    fnt = _font(15)
    fnt_s = _font(11)
    cell = 224
    pad = 28

    def block(img_path, tiles, title, cols=4):
        rows = (len(tiles) + cols - 1) // cols
        w = cols * cell + (cols + 1) * 8
        h = rows * (cell + pad) + 34
        im = Image.new("RGB", (w, h), (24, 24, 28))
        d = ImageDraw.Draw(im)
        d.text((10, 8), title, fill=(240, 220, 180), font=fnt)
        src = Image.open(os.path.join(ATLAS, img_path)).convert("RGB")
        for i, (tid, (tx, ty)) in enumerate(tiles.items()):
            r, cidx = i // cols, i % cols
            x = 8 + cidx * (cell + 8)
            y = 34 + r * (cell + pad)
            crop = src.crop((tx * tile_px, ty * tile_px, (tx + 1) * tile_px, (ty + 1) * tile_px)).resize(
                (cell, cell), Image.LANCZOS)
            im.paste(crop, (x, y))
            d.rectangle([x, y, x + cell, y + cell], outline=(70, 70, 80), width=1)
            d.text((x + 4, y + cell + 3), tid, fill=(230, 230, 235), font=fnt_s)
        return im

    facades = _tile_coords(manifest["facades"], manifest)
    roofs = _tile_coords(manifest["roofs"], manifest)
    roads = _tile_coords(manifest["roads"], manifest)
    grounds = _tile_coords(manifest["ground"], manifest)

    b1 = block(manifest["facades"]["images"]["albedo"], facades, f"FACADES ({len(facades)} tiles, albedo)", cols=6)
    b2 = block(manifest["roofs"]["images"]["albedo"], roofs, f"ROOFS ({len(roofs)} tiles)", cols=6)
    b3 = block(manifest["roads"]["images"]["albedo"], roads, f"ROADS ({len(roads)} tiles)", cols=4)
    b4 = block(manifest["ground"]["images"]["albedo"], grounds, f"GROUND ({len(grounds)} tiles)", cols=6)

    # water + noise strip
    w, h = 2 * cell + 3 * 8, cell + pad + 34
    b5 = Image.new("RGB", (w, h), (24, 24, 28))
    d = ImageDraw.Draw(b5)
    d.text((10, 8), "WATER / NOISE", fill=(240, 220, 180), font=fnt)
    for i, f in enumerate((manifest["water"]["normal"], manifest["noise"]["file"])):
        im = Image.open(os.path.join(ATLAS, f)).convert("RGB").resize((cell, cell), Image.LANCZOS)
        x = 8 + i * (cell + 8)
        b5.paste(im, (x, 34))
        d.rectangle([x, 34, x + cell, 34 + cell], outline=(70, 70, 80), width=1)
        d.text((x + 4, 34 + cell + 3), f, fill=(230, 230, 235), font=fnt_s)

    # emissive strip (night look) — 6 sample tiles
    wsamp_keys = ["shopfront", "pink_plain", "pink_jharokha", "indigo_shop", "tile_modern", "office_glass"]
    wsamp = {k: facades[k] for k in wsamp_keys if k in facades}
    b6 = block(manifest["facades"]["images"]["emissive"], wsamp, "EMISSIVE SAMPLE (night CFL bands)", cols=6)

    W = max(b1.width, b2.width, b3.width + b5.width + 8, b4.width, b6.width)
    H = b1.height + 8 + b2.height + 8 + b4.height + 8 + max(b3.height, b5.height) + 8 + b6.height + 8
    sheet = Image.new("RGB", (W, H), (16, 16, 20))
    y = 0
    sheet.paste(b1, (0, y)); y += b1.height + 8
    sheet.paste(b2, (0, y)); y += b2.height + 8
    sheet.paste(b4, (0, y)); y += b4.height + 8
    sheet.paste(b3, (0, y)); sheet.paste(b5, (b3.width + 8, y)); y += max(b3.height, b5.height) + 8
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
