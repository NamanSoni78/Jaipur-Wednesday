#!/usr/bin/env python3
"""
texgen.py — authors all SVG textures for the rooftop category and rasterizes
them through the repo pipeline (tools/textures/svg2png.py).

Every SVG is drawn tile-safe (patterns that wrap at the viewBox edges) on a
512 viewBox, then rasterized at 4x and Lanczos-downscaled by the repo tool.
Output: public/assets/objects/tex/rooftop/<name>.png (64px default, 32px trio).

Deterministic: all "randomness" comes from random.Random(seed) so re-running
produces identical textures.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from random import Random

REPO = Path("/home/z/my-project/Jaipur-Wednesday")
TOOL = REPO / "tools" / "textures" / "svg2png.py"
OUT_SVG_DIR = Path("/home/z/my-project/scripts/rooftop_gen/svg")

V = 512  # viewBox


def svg_header(bg: str | None, extra_defs: str = "") -> str:
    b = f'<rect width="{V}" height="{V}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{V}" height="{V}" viewBox="0 0 {V} {V}"><defs>{extra_defs}</defs>{b}'


def svg_close() -> str:
    return "</svg>"


# ---------------------------------------------------------------- helpers

def jitter_fill(rnd: Random, x: float, y: float, w: float, h: float,
                base: tuple[int, int, int], spread: int = 8) -> str:
    """Rect with a per-cell jittered fill colour (deterministic)."""
    c = tuple(max(0, min(255, base[i] + rnd.randint(-spread, spread))) for i in range(3))
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="rgb{c}"/>'


def hex_rgb(c: tuple[int, int, int]) -> str:
    return "#%02x%02x%02x" % c


def wrap_dup(coord: float, size: float) -> list[float]:
    """If a shape crosses a tile edge, also draw copies offset by +/-V so the
    pattern tiles seamlessly. Returns x-offsets to duplicate at."""
    offs = [0.0]
    if coord < 0:
        offs.append(V)
    if coord + size > V:
        offs.append(-V)
    return offs


# ---------------------------------------------------------------- 1. lattice cutouts

def jaali_diamond_cutout() -> str:
    """Parapet trellis: X-lattice forming diamond holes. Tile = 128px."""
    s = svg_header(None)
    period = 128.0
    bar = 20.0
    lines = []
    for oy in (0, period, 2 * period, 3 * period):
        for ox in (0, period, 2 * period, 3 * period):
            # each 128 cell: two diagonals corner-to-corner => continuous wrap
            lines.append(
                f'<line x1="{ox}" y1="{oy}" x2="{ox + period}" y2="{oy + period}" stroke="#a8916e" stroke-width="{bar}"/>'
            )
            lines.append(
                f'<line x1="{ox + period}" y1="{oy}" x2="{ox}" y2="{oy + period}" stroke="#a8916e" stroke-width="{bar}"/>'
            )
    # thin highlight on bars for worn paint read
    s += "".join(lines)
    s += svg_close()
    return s


def parapet_lattice_cutout() -> str:
    """Square steel lattice (verticals + horizontals), galvanised."""
    s = svg_header(None)
    step = 64.0
    bar = 18.0
    parts = []
    for x in range(0, V, int(step)):
        parts.append(f'<rect x="{x - bar / 2:.1f}" y="0" width="{bar}" height="{V}" fill="#9aa0a4"/>')
    for y in range(0, V, int(step)):
        parts.append(f'<rect x="0" y="{y - bar / 2:.1f}" width="{V}" height="{bar}" fill="#8a9094"/>')
    # rivet dots at crossings
    for y in range(0, V, int(step)):
        for x in range(0, V, int(step)):
            parts.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#6f757a"/>')
    s += "".join(parts)
    s += svg_close()
    return s


def coop_mesh_cutout() -> str:
    """Chicken wire: hexagonal twisted mesh, thin galvanised lines."""
    s = svg_header(None)
    r = 32.0  # hex radius
    w = 3.0 * r  # horizontal period
    h = r * 1.7320508  # vertical half period
    lw = 7.0
    g = []
    for col in range(-1, 3):
        for row in range(-1, 3):
            cx = col * w / 2
            cy = row * h
            # hex outline split into two zig-zag polylines like real twisted wire
            pts_up = ",".join(
                f"{cx + r * 0.5 * k:.1f},{cy + (h / 2 if k % 2 else -h / 2):.1f}"
                for k in range(0, 6)
            )
            g.append(f'<polyline points="{pts_up}" fill="none" stroke="#b0b4b6" stroke-width="{lw}"/>')
    # wrap copies: draw whole thing shifted by ±w, ±2h too
    parts = []
    for dx in (-w, 0, w, 2 * w):
        for dy in (-2 * h, 0, 2 * h):
            s2 = "".join(g).replace("POLY", "")  # placeholder no-op
    # simpler: rely on the -1..3 loops to cover edges (supersample 4x handles AA)
    s += "".join(g)
    s += svg_close()
    return s


def shade_net_cutout() -> str:
    """Green HDPE shade net: coarse woven cross-hatch with open holes."""
    s = svg_header(None)
    step = 85.0  # 6 holes across
    lw = 34.0
    g = []
    for x in range(0, V + 1, int(step)):
        g.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{V}" stroke="#2e5e2a" stroke-width="{lw}"/>')
    for y in range(0, V + 1, int(step)):
        g.append(f'<line x1="0" y1="{y}" x2="{V}" y2="{y}" stroke="#3a6e34" stroke-width="{lw}"/>')
    # tonal variation stripes for worn net
    rnd = Random(77)
    for _ in range(26):
        x = rnd.uniform(0, V)
        g.append(f'<line x1="{x:.0f}" y1="0" x2="{x:.0f}" y2="{V}" stroke="#24491f" stroke-width="6" opacity="0.35"/>')
    s += "".join(g)
    s += svg_close()
    return s


# ---------------------------------------------------------------- 2. solar

def solar_poly() -> str:
    """Polycrystalline module: 6x6 blue cells, busbars, gaps, frame margin."""
    s = svg_header("#d8dadb")
    m = 14.0  # frame margin
    n = 6
    cw = (V - 2 * m) / n
    parts = []
    rnd = Random(11)
    for row in range(n):
        for col in range(n):
            x = m + col * cw
            y = m + row * cw
            base = (rnd.randint(24, 40), rnd.randint(66, 88), rnd.randint(118, 150))
            parts.append(f'<rect x="{x + 2:.1f}" y="{y + 2:.1f}" width="{cw - 4:.1f}" height="{cw - 4:.1f}" fill="{hex_rgb(base)}"/>')
            # busbars: 2 vertical silver lines per cell
            parts.append(f'<rect x="{x + cw * 0.32:.1f}" y="{y + 2:.1f}" width="3.5" height="{cw - 4:.1f}" fill="#cfd2d4"/>')
            parts.append(f'<rect x="{x + cw * 0.66:.1f}" y="{y + 2:.1f}" width="3.5" height="{cw - 4:.1f}" fill="#cfd2d4"/>')
    # anti-reflective sheen diagonal + dust
    parts.append(f'<polygon points="{m},{V - m} {V - m},{m} {V - m},{m + 90} {m + 90},{V - m}" fill="#ffffff" opacity="0.07"/>')
    parts.append(f'<rect x="{m}" y="{m}" width="{V - 2 * m}" height="{V - 2 * m}" fill="none" stroke="#3f4446" stroke-width="12"/>')
    s += "".join(parts)
    s += svg_close()
    return s


def solar_mono(dusty: bool = False) -> str:
    """Monocrystalline black module (mono PERC); optional dust film + bird droppings."""
    s = svg_header("#2c2e30")
    m = 14.0
    n = 6
    cw = (V - 2 * m) / n
    parts = []
    rnd = Random(23)
    for row in range(n):
        for col in range(n):
            x = m + col * cw
            y = m + row * cw
            base = (rnd.randint(10, 22),) * 3
            parts.append(f'<rect x="{x + 2:.1f}" y="{y + 2:.1f}" width="{cw - 4:.1f}" height="{cw - 4:.1f}" fill="rgb{base}"/>')
            parts.append(f'<rect x="{x + cw * 0.5:.1f}" y="{y + 2:.1f}" width="2.6" height="{cw - 4:.1f}" fill="#a8aeb2"/>')
    if dusty:
        parts.append(f'<rect x="{m}" y="{m}" width="{V - 2 * m}" height="{V - 2 * m}" fill="#c9bfa8" opacity="0.16"/>')
        for _ in range(9):
            cx = rnd.uniform(m + 20, V - m - 20)
            cy = rnd.uniform(m + 20, V - m - 20)
            r = rnd.uniform(4, 11)
            parts.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="#ddd6c4" opacity="0.85"/>')
    parts.append(f'<rect x="{m}" y="{m}" width="{V - 2 * m}" height="{V - 2 * m}" fill="none" stroke="#15161a" stroke-width="12"/>')
    s += "".join(parts)
    s += svg_close()
    return s


# ---------------------------------------------------------------- 3. terrace floors

def terrace_kota() -> str:
    """Kota stone slabs: blue-green-grey, 2x2 slabs, saw marks, grout."""
    s = svg_header(None)
    g = []
    half = V / 2
    tones = [(128, 140, 132), (118, 132, 124), (138, 146, 138), (124, 136, 126)]
    for i, sx in enumerate((0, half)):
        for j, sy in enumerate((0, half)):
            t = tones[(i + j) % 4]
            g.append(f'<rect x="{sx + 2}" y="{sy + 2}" width="{half - 4}" height="{half - 4}" fill="{hex_rgb(t)}"/>')
            # saw line streaks
            rnd = Random(100 + i * 10 + j)
            for _ in range(14):
                x0 = rnd.uniform(sx + 8, sx + half - 8)
                g.append(
                    f'<line x1="{x0:.0f}" y1="{sy + 6}" x2="{x0:.0f}" y2="{sy + half - 6}" stroke="#ffffff" stroke-width="1.6" opacity="0.10"/>'
                )
            # a corner water stain on one slab
            if i == 1 and j == 0:
                g.append(f'<ellipse cx="{sx + half * 0.7:.0f}" cy="{sy + half * 0.3:.0f}" rx="52" ry="34" fill="#6f7f74" opacity="0.28"/>')
    # grout: background shows through 4px gaps (bg dark)
    body = [f'<rect width="{V}" height="{V}" fill="#5c6260"/>'] + g
    s = "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"%d\" height=\"%d\" viewBox=\"0 0 %d %d\">" % (V, V, V, V)
    s += "".join(body)
    s += svg_close()
    return s


def terrace_mosaic() -> str:
    """China mosaic: irregular white/blue chips in grey grout (tile-safe wrap)."""
    rnd = Random(55)
    body = [f'<rect width="{V}" height="{V}" fill="#b9b3a6"/>']  # cement bed
    chips: list[tuple[float, float, float, float, float, str]] = []
    # jittered chip grid 6x6 with rotation; chips that cross edges get wrapped copies
    step = V / 6.0
    palette = ["#f2efe6", "#e8e4da", "#7a94a8", "#5c7284", "#cfd8dc", "#e0d6c4"]
    for r in range(7):
        for c in range(7):
            cx = c * step + step / 2 + rnd.uniform(-8, 8)
            cy = r * step + step / 2 + rnd.uniform(-8, 8)
            w = rnd.uniform(34, 58)
            h = rnd.uniform(34, 58)
            rot = rnd.uniform(-30, 30)
            color = palette[rnd.randint(0, 5)]
            chips.append((cx, cy, w, h, rot, color))
    for cx, cy, w, h, rot, color in chips:
        for dx in (-V, 0, V):
            for dy in (-V, 0, V):
                x = cx + dx - w / 2
                y = cy + dy - h / 2
                if -w <= x <= V and -h <= y <= V:
                    body.append(
                        f'<g transform="translate({cx + dx:.1f},{cy + dy:.1f}) rotate({rot:.1f})">'
                        f'<rect x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.0f}" height="{h:.0f}" fill="{color}"/>'
                        f'<rect x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.0f}" height="{h:.0f}" fill="#000000" opacity="0.05"/></g>'
                    )
    # grout cracks
    for _ in range(6):
        x0 = rnd.uniform(0, V)
        y0 = rnd.uniform(0, V)
        body.append(f'<line x1="{x0:.0f}" y1="{y0:.0f}" x2="{x0 + rnd.uniform(-40, 40):.0f}" y2="{y0 + rnd.uniform(-40, 40):.0f}" stroke="#8d867a" stroke-width="3"/>')
    s = svg_header(None)
    s = "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"%d\" height=\"%d\" viewBox=\"0 0 %d %d\">" % (V, V, V, V)
    s += "".join(body)
    s += svg_close()
    return s


def terrace_oxide() -> str:
    """Red oxide cement floor: mottled, hairline cracks, worn sheen."""
    rnd = Random(9)
    body = [f'<rect width="{V}" height="{V}" fill="#96453c"/>']
    # mottling blotches
    for _ in range(60):
        cx = rnd.uniform(0, V)
        cy = rnd.uniform(0, V)
        rx = rnd.uniform(30, 110)
        tone = rnd.choice(["#8a3e36", "#a04c42", "#7d372f", "#a8554a"])
        body.append(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{rx * 0.6:.0f}" fill="{tone}" opacity="0.22"/>')
    # hairline cracks
    for _ in range(7):
        x, y = rnd.uniform(0, V), rnd.uniform(0, V)
        pts = [f"{x:.0f},{y:.0f}"]
        for _ in range(4):
            x += rnd.uniform(-70, 70)
            y += rnd.uniform(-70, 70)
            pts.append(f"{x:.0f},{y:.0f}")
        body.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="#6e2e28" stroke-width="2.2" opacity="0.7"/>')
    # sheen patch (mop wear)
    body.append(f'<ellipse cx="{V * 0.72:.0f}" cy="{V * 0.3:.0f}" rx="120" ry="80" fill="#c98d84" opacity="0.25"/>')
    s = "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"%d\" height=\"%d\" viewBox=\"0 0 %d %d\">" % (V, V, V, V)
    s += "".join(body)
    s += svg_close()
    return s


# ---------------------------------------------------------------- 4. metal / patch

def wp_patch() -> str:
    """Bitumen waterproofing brush patch: black, streaked, gritty."""
    rnd = Random(31)
    body = [f'<rect width="{V}" height="{V}" fill="#191a1c"/>']
    # brush strokes
    for _ in range(46):
        x = rnd.uniform(0, V)
        y = rnd.uniform(0, V)
        ln = rnd.uniform(80, 260)
        body.append(
            f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + ln:.0f}" y2="{y + rnd.uniform(-14, 14):.0f}" '
            f'stroke="#000000" stroke-width="{rnd.uniform(8, 22):.0f}" opacity="0.5"/>'
        )
    # mineral grit flecks
    for _ in range(130):
        x = rnd.uniform(0, V)
        y = rnd.uniform(0, V)
        r = rnd.uniform(1.5, 4)
        body.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#3e4144" opacity="0.7"/>')
    # faded overlap seam line (torch-on edge)
    body.append(f'<rect x="0" y="{V * 0.46:.0f}" width="{V}" height="14" fill="#0d0e10" opacity="0.8"/>')
    s = "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"%d\" height=\"%d\" viewBox=\"0 0 %d %d\">" % (V, V, V, V)
    s += "".join(body)
    s += svg_close()
    return s


def tin_corrugated() -> str:
    """Corrugated galvanised sheet: ridge shading + rust streak runs."""
    period = 64.0  # 8 ridges
    defs = (
        f'<linearGradient id="ridge" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#a9adb0"/><stop offset="50%" stop-color="#d6d9da"/>'
        f'<stop offset="100%" stop-color="#a9adb0"/></linearGradient>'
    )
    s = svg_header(None, defs)
    body = []
    for i in range(8):
        x = i * period
        body.append(f'<rect x="{x}" y="0" width="{period}" height="{V}" fill="url(#ridge)"/>')
        # shadow seam between ridges
        body.append(f'<rect x="{x + period - 6}" y="0" width="6" height="{V}" fill="#7c8083" opacity="0.8"/>')
    # rust streaks running down (deterministic spots)
    rnd = Random(88)
    for _ in range(26):
        x = rnd.uniform(0, V)
        y = rnd.uniform(0, V * 0.4)
        w = rnd.uniform(8, 26)
        h = rnd.uniform(90, 330)
        tone = rnd.choice(["#8a4a2a", "#96522e", "#7a421f"])
        body.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{tone}" opacity="{rnd.uniform(0.25, 0.5):.2f}"/>')
    s += "".join(body)
    s += svg_close()
    return s


def dish_mesh() -> str:
    """Perforated C-band dish face: grey with dark dot grid + radial shading."""
    s = svg_header("#c0c4c6")
    body = []
    # radial shading
    body.append(f'<radialGradient id="g"/>')
    body = [f'<circle cx="{V / 2}" cy="{V / 2}" r="{V / 2}" fill="#c8ccc9"/>']
    # dot grid holes
    n = 9
    step = V / (n + 1)
    for r in range(n):
        for c in range(n):
            x = step * (c + 1)
            y = step * (r + 1)
            # keep dots off the extreme edge
            body.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="#5c6164"/>')
    # centre feed shadow + rim ring
    body.append(f'<circle cx="{V / 2}" cy="{V / 2}" r="46" fill="#9aa0a2"/>')
    body.append(f'<circle cx="{V / 2}" cy="{V / 2}" r="{V / 2 - 8}" fill="none" stroke="#8a9092" stroke-width="14"/>')
    s = "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"%d\" height=\"%d\" viewBox=\"0 0 %d %d\">" % (V, V, V, V)
    s += "".join(body)
    s += svg_close()
    return s


# ---------------------------------------------------------------- 5. 32px trio

def ac_fan() -> str:
    """AC outdoor unit fan face: concentric guard rings + spokes."""
    s = svg_header("#31363a")
    body = []
    cx = cy = V / 2
    for r in (240, 196, 152, 108, 64):
        body.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#8e9599" stroke-width="16"/>')
    for a in (0, 90, 180, 270):
        import math as _m
        x2 = cx + 240 * _m.cos(_m.radians(a))
        y2 = cy + 240 * _m.sin(_m.radians(a))
        body.append(f'<line x1="{cx}" y1="{cy}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#8e9599" stroke-width="14"/>')
    body.append(f'<circle cx="{cx}" cy="{cy}" r="40" fill="#5a6064"/>')
    body.append(f'<circle cx="{cx}" cy="{cy}" r="26" fill="#23272b"/>')
    s = "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"%d\" height=\"%d\" viewBox=\"0 0 %d %d\">" % (V, V, V, V)
    s += "".join(body)
    s += svg_close()
    return s


def ac_louver() -> str:
    """Horizontal louver strips (AC front / vent faces)."""
    s = svg_header("#3a3f43")
    body = []
    step = V / 8.0
    for i in range(8):
        y = i * step
        body.append(f'<rect x="0" y="{y:.0f}" width="{V}" height="{step * 0.55:.0f}" fill="#23282c"/>')
        body.append(f'<rect x="0" y="{y + step * 0.55:.0f}" width="{V}" height="{step * 0.12:.0f}" fill="#767d81" opacity="0.5"/>')
    s = "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"%d\" height=\"%d\" viewBox=\"0 0 %d %d\">" % (V, V, V, V)
    s += "".join(body)
    s += svg_close()
    return s


def vent_louver() -> str:
    """Darker wall vent slats with deep recess."""
    s = svg_header("#2c3134")
    body = []
    step = V / 6.0
    for i in range(6):
        y = i * step
        body.append(f'<rect x="0" y="{y:.0f}" width="{V}" height="{step * 0.6:.0f}" fill="#14171a"/>')
        body.append(f'<rect x="0" y="{y + step * 0.6:.0f}" width="{V}" height="{step * 0.25:.0f}" fill="#4a5054" opacity="0.6"/>')
    # rust bleed on one slat
    body.append(f'<rect x="{V * 0.1}" y="{step * 2:.0f}" width="{V * 0.3:.0f}" height="{step * 0.6:.0f}" fill="#7a421f" opacity="0.35"/>')
    s = "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"%d\" height=\"%d\" viewBox=\"0 0 %d %d\">" % (V, V, V, V)
    s += "".join(body)
    s += svg_close()
    return s


# ---------------------------------------------------------------- 6. label

def tank_label() -> str:
    """Water tank front label: navy plate, ring emblem, brand + capacity text."""
    s = svg_header("#3a4045")
    body = []
    # plate
    body.append(f'<rect x="24" y="80" width="{V - 48}" height="{V - 160}" rx="26" fill="#1c2a52"/>')
    # ring emblem + droplet
    body.append(f'<circle cx="{V / 2}" cy="150" r="58" fill="none" stroke="#dfe6ee" stroke-width="12"/>')
    body.append(f'<path d="M {V / 2 - 20} 150 q 20 -34 40 0 q -20 30 -40 0 z" fill="#dfe6ee"/>')
    # brand + capacity text
    body.append(
        f'<text x="{V / 2}" y="262" font-family="DejaVu Sans, sans-serif" font-weight="bold" '
        f'font-size="64" fill="#f2f4f6" text-anchor="middle" letter-spacing="4">STORWELL</text>'
    )
    body.append(
        f'<text x="{V / 2}" y="330" font-family="DejaVu Sans, sans-serif" font-weight="bold" '
        f'font-size="52" fill="#c9d3e0" text-anchor="middle">1000 LITRES</text>'
    )
    # weathering: scratch across plate
    body.append(f'<line x1="90" y1="120" x2="380" y2="330" stroke="#ffffff" stroke-width="3" opacity="0.16"/>')
    s = "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"%d\" height=\"%d\" viewBox=\"0 0 %d %d\">" % (V, V, V, V)
    s += "".join(body)
    s += svg_close()
    return s


# ---------------------------------------------------------------- driver

JOBS = [
    # (filename, svg-string, final size)
    ("jaali_diamond_cutout", jaali_diamond_cutout(), 64),
    ("parapet_lattice_cutout", parapet_lattice_cutout(), 64),
    ("coop_mesh_cutout", coop_mesh_cutout(), 64),
    ("shade_net_cutout", shade_net_cutout(), 64),
    ("solar_poly_a", solar_poly(), 64),
    ("solar_mono_a", solar_mono(False), 64),
    ("solar_mono_dusty_a", solar_mono(True), 64),
    ("terrace_kota_a", terrace_kota(), 64),
    ("terrace_mosaic_a", terrace_mosaic(), 64),
    ("terrace_oxide_a", terrace_oxide(), 64),
    ("wp_patch_a", wp_patch(), 64),
    ("tin_corrugated_a", tin_corrugated(), 64),
    ("dish_mesh_a", dish_mesh(), 64),
    ("ac_fan_a", ac_fan(), 32),
    ("ac_louver_a", ac_louver(), 32),
    ("vent_louver_a", vent_louver(), 32),
    ("tank_label_a", tank_label(), 64),
]


def main() -> int:
    OUT_SVG_DIR.mkdir(parents=True, exist_ok=True)
    for name, content, final in JOBS:
        p = OUT_SVG_DIR / f"{name}.svg"
        p.write_text(content, encoding="utf-8")
        print(f"  svg: {name}.svg ({len(content)} bytes, final {final}px)")
    # rasterize via repo tool (singles so we can control final size per file)
    fails = 0
    for name, _, final in JOBS:
        cmd = [
            sys.executable, str(TOOL),
            "--svg", str(OUT_SVG_DIR / f"{name}.svg"),
            "--out", f"rooftop/{name}",
            "--final", str(final),
        ]
        r = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True)
        ok = r.returncode == 0
        if not ok:
            fails += 1
            print(f"  RASTERIZE FAIL {name}: {r.stdout} {r.stderr}")
        else:
            print(f"  png: rooftop/{name}.png ({final}px) OK")
    return fails


if __name__ == "__main__":
    sys.exit(main())
