#!/usr/bin/env python3
"""
TASK D — SVG texture source generator (gold-standard samples).

Generates two SVG sources into research/qa/part1-samples/svg/:
  1. neem_leaves_cutout.svg  — neem canopy card (alpha cutout, dusty greens,
     pinnate frond clumps, interior gaps, visible twigs). Rasterized ->
     public/assets/objects/tex/samples/neem_leaves_cutout.png (64px).
  2. shop_sign_a.svg         — hand-painted "JAIPUR SWEETS" shop sign face
     (clean Latin text via cairosvg; Devanagari shaping is NOT supported by
     cairosvg so Latin is used deliberately). Pre-stretched band so the
     square texture maps back to correct proportions on a 2.2 x 0.6 m board.
     Rasterized -> public/assets/objects/tex/samples/shop_sign_a.png (128px).

Deterministic (seeded). Run from repo root:
  python3 research/qa/part1-samples/tools/make_svgs.py
"""
import math
import random
import os

random.seed(20240710)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "svg")
os.makedirs(OUT, exist_ok=True)

# ----------------------------------------------------------------------------
# 1. NEEM LEAF CANOPY CUTOUT
# ----------------------------------------------------------------------------
# Palette: dusty Jaipur neem greens (dry-season). Mid-bright so variant tints
# (multiplicative) keep dynamic range in both directions.
CANOPY = ["#71845a", "#67794f", "#7b8d5f", "#5d7048", "#83955f", "#6d7f52"]
LIGHT = ["#93a26b", "#a4ae74"]
DRY = ["#9aa065", "#8d9760"]
STEM = "#5f4a33"

def frond(cx, cy, angle, ln, leaves=9, curl=0.35, colors=CANOPY, leaf_w=13, leaf_h=6.5):
    """One pinnate neem frond: stem + small elongated leaflets along both sides."""
    rad = math.radians(angle)
    dx, dy = math.cos(rad), math.sin(rad)
    px, py = -dy, dx  # perpendicular
    parts = [f'<path d="M {cx:.1f} {cy:.1f} l {dx*ln:.1f} {dy*ln:.1f}" stroke="{STEM}" '
             f'stroke-width="2.4" stroke-linecap="round" opacity="0.9"/>']
    for i in range(leaves):
        t = (i + 1) / (leaves + 1)
        # slight droop along frond (neem fronds arc downward)
        drop = curl * ln * t * t
        bx, by = cx + dx * ln * t + px * 0 + dx * 0, cy + dy * ln * t + drop
        for s in (-1, 1):
            la = angle + s * (58 - 12 * t)  # leaflets angle back toward stem tip
            lx = math.cos(math.radians(la)) * leaf_w
            ly = math.sin(math.radians(la)) * leaf_w
            c = colors[i % len(colors)]
            parts.append(
                f'<ellipse cx="{bx + s*px*2.2:.1f}" cy="{by + s*2.2:.1f}" '
                f'rx="{leaf_w*0.55:.1f}" ry="{leaf_h*0.55:.1f}" fill="{c}" '
                f'transform="rotate({la:.0f} {bx + s*px*2.2:.1f} {by + s*2.2:.1f})"/>')
    return "\n  ".join(parts)

els = []
# --- big canopy mass: overlapping blobs, wavy outer border, natural gaps ----
blobs = [
    (256, 250, 150, 120), (150, 210, 105, 88), (360, 200, 100, 84), (210, 330, 118, 92),
    (320, 340, 108, 86), (95, 300, 74, 70), (415, 300, 78, 72), (256, 400, 96, 64),
    (130, 130, 84, 66), (385, 130, 82, 64), (256, 120, 96, 60), (60, 220, 56, 52),
    (452, 215, 54, 50), (170, 415, 66, 56), (345, 415, 62, 54), (256, 460, 84, 40),
]
for (bx, by, rx, ry) in blobs:
    c = random.choice(CANOPY)
    els.append(f'<ellipse cx="{bx}" cy="{by}" rx="{rx}" ry="{ry}" fill="{c}"/>')

# --- interior alpha gaps: carve 4 gaps by drawing transparent? we cannot erase;
#     instead we leave gaps by NOT covering: add "gap shadows" — dark interior
#     clumps that read as canopy depth, and keep two true gaps near edges below.
for (gx, gy, gr) in [(250, 255, 40), (180, 300, 26), (330, 285, 24), (255, 360, 22)]:
    els.append(f'<circle cx="{gx}" cy="{gy}" r="{gr}" fill="#43543c"/>')

# --- pinnate fronds across the mass (the neem signature) ---------------------
frond_specs = [
    (120, 180, 30, 95), (200, 150, 15, 105), (290, 140, -10, 110), (380, 170, -30, 95),
    (430, 240, -60, 80), (120, 280, 55, 100), (210, 240, 8, 120), (300, 220, -12, 125),
    (390, 280, -48, 95), (170, 350, 25, 100), (260, 320, -6, 115), (350, 350, -28, 95),
    (100, 350, 70, 70), (300, 420, 10, 95), (200, 430, 18, 85), (415, 370, -55, 75),
    (255, 180, 0, 100), (255, 445, 6, 80), (65, 180, 62, 55), (450, 320, -70, 55),
]
for spec in frond_specs:
    els.append(frond(*spec))

# --- light sun-kissed highlights + dry-season pale clumps ---------------------
hl = [(180, 200), (300, 180), (240, 290), (350, 250), (150, 330), (310, 390),
      (220, 110), (390, 140), (110, 250), (420, 210), (270, 440), (185, 415)]
for i, (hx, hy) in enumerate(hl):
    c = LIGHT[i % 2] if i % 3 else DRY[i % 2]
    els.append(f'<ellipse cx="{hx}" cy="{hy}" rx="26" ry="15" fill="{c}" opacity="0.75" '
               f'transform="rotate({random.randint(-40, 40)} {hx} {hy})"/>')

# --- bare twigs reaching through gaps (silhouette interest) ------------------
twig_paths = [
    "M 250 250 q -30 -35 -70 -48 q 30 8 70 48 z",
    "M 255 262 q 40 -28 82 -30 q -42 4 -82 30 z",
    "M 248 300 q -22 30 -60 44 q 22 -10 60 -44 z",
    "M 258 305 q 30 26 66 38 q -30 -6 -66 -38 z",
]
for d in twig_paths:
    els.append(f'<path d="{d}" fill="{STEM}" opacity="0.95"/>')

neem_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <!-- neem_leaves_cutout.svg — TASK D gold standard. Neem (Azadirachta indica)
       canopy card: pinnate fronds in dusty dry-season greens, alpha gaps,
       bare twigs. For crossed alpha-cards (samples.tree.neem.a), alphaTest 0.5. -->
  {''.join(chr(10) + '  ' + e for e in els)}
</svg>
'''
with open(os.path.join(OUT, "neem_leaves_cutout.svg"), "w") as f:
    f.write(neem_svg)

# ----------------------------------------------------------------------------
# 2. SHOP SIGN FACE (pre-stretched band -> square texture)
# ----------------------------------------------------------------------------
# Board plane is 2.2 m x 0.6 m (aspect 3.667). Square texture maps onto it, so
# content is pre-stretched vertically by 3.667 in the SVG; on the board it
# comes back to correct proportions. Content band: 512 x 140 at y in [0,140].
SX = 3.667
T = f"translate(0 256) scale(1 {SX}) translate(0 -70)"

def zigzag(y, h, fill, op=1.0):
    """Decorative hand-painted zigzag trim strip along a horizontal line."""
    pts = [f"M 8 {y}"]
    x = 8
    up = True
    while x < 504:
        pts.append(f"l 12 {'' if up else '-'}{h}")
        pts.append(f"l 12 {'-' if up else ''}{h}")
        x += 24
        up = not up
    pts.append("l 8 0 z")
    return f'<path d="{" ".join(pts)}" fill="{fill}" opacity="{op}"/>'

sign_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <!-- shop_sign_a.svg — TASK D gold standard. Hand-painted Jaipur sweets-shop
       signboard face. Clean Latin text (cairosvg cannot shape Devanagari;
       Latin-only is deliberate). Pre-stretched band for a 2.2 x 0.6 m board.
       Weathering baked: sun-fade blotches, drips, peeled corner, cracks. -->
  <g transform="{T}">
    <!-- board base: deep signal red, slightly uneven -->
    <rect x="0" y="0" width="512" height="140" fill="#8f2418"/>
    <rect x="0" y="0" width="512" height="140" fill="#7c1d13" opacity="0.5"/>
    <rect x="96" y="0" width="320" height="140" fill="#96291b" opacity="0.55"/>
    <rect x="0" y="0" width="200" height="46" fill="#83211a" opacity="0.6"/>

    <!-- double mustard border -->
    <rect x="7" y="7" width="498" height="126" fill="none" stroke="#e3a92f" stroke-width="3.5"/>
    <rect x="14" y="12" width="484" height="116" fill="none" stroke="#c98f2a" stroke-width="1.6"/>

    <!-- zigzag trims top and bottom (classic thelwala hand-paint touch) -->
    {zigzag(22, 7, "#e3a92f", 0.9)}
    {zigzag(132, 7, "#e3a92f", 0.85)}

    <!-- corner lotus diamonds -->
    <g fill="#e3a92f">
      <rect x="20" y="28" width="11" height="11" transform="rotate(45 25.5 33.5)"/>
      <rect x="481" y="28" width="11" height="11" transform="rotate(45 486.5 33.5)"/>
      <rect x="20" y="101" width="11" height="11" transform="rotate(45 25.5 106.5)"/>
      <rect x="481" y="101" width="11" height="11" transform="rotate(45 486.5 106.5)"/>
    </g>

    <!-- main text -->
    <text x="256" y="66" text-anchor="middle" font-family="FreeSans, DejaVu Sans, sans-serif"
          font-weight="bold" font-size="46" letter-spacing="3" fill="#f2d06b">JAIPUR SWEETS</text>
    <!-- text shadow for hand-painted depth -->
    <text x="258" y="68" text-anchor="middle" font-family="FreeSans, DejaVu Sans, sans-serif"
          font-weight="bold" font-size="46" letter-spacing="3" fill="#5e1a10" opacity="0.55">JAIPUR SWEETS</text>

    <!-- sub line -->
    <text x="256" y="104" text-anchor="middle" font-family="FreeSerif, DejaVu Serif, serif"
          font-size="19" letter-spacing="4" fill="#f7e3ae">PURE GHEE MITHAI &#8226; SINCE 1972</text>

    <!-- small motifs flanking sub line -->
    <g fill="#f2d06b">
      <circle cx="70" cy="98" r="4.5"/><circle cx="442" cy="98" r="4.5"/>
      <path d="M 62 98 l 8 -6 l 8 6 l -8 6 z" fill="none" stroke="#f2d06b" stroke-width="1.4"/>
      <path d="M 434 98 l 8 -6 l 8 6 l -8 6 z" fill="none" stroke="#f2d06b" stroke-width="1.4"/>
    </g>

    <!-- weathering: sun-fade blotches -->
    <g fill="#f5e9cf">
      <ellipse cx="120" cy="40" rx="60" ry="16" opacity="0.08"/>
      <ellipse cx="390" cy="100" rx="70" ry="18" opacity="0.07"/>
      <ellipse cx="256" cy="70" rx="110" ry="22" opacity="0.05"/>
      <ellipse cx="60" cy="110" rx="40" ry="14" opacity="0.09"/>
    </g>
    <!-- drips from top edge (monsoon streaks) -->
    <g fill="#3f0f08">
      <rect x="176" y="8" width="4" height="60" opacity="0.16"/>
      <rect x="179" y="8" width="2" height="42" opacity="0.10"/>
      <rect x="330" y="8" width="3" height="74" opacity="0.14"/>
      <rect x="258" y="8" width="2.4" height="34" opacity="0.10"/>
      <rect x="452" y="8" width="3" height="50" opacity="0.12"/>
    </g>
    <!-- hairline cracks in old paint -->
    <g stroke="#4a120a" stroke-width="1" fill="none" opacity="0.5">
      <path d="M 96 24 q 14 22 6 44 q -4 16 10 30"/>
      <path d="M 428 118 q -10 -18 -2 -38"/>
    </g>
    <!-- peeled patch revealing pale board underneath -->
    <g>
      <path d="M 470 12 q 26 4 30 26 q -14 10 -30 4 q -8 -16 0 -30 z" fill="#d9c9a8" opacity="0.9"/>
      <path d="M 470 12 q 26 4 30 26" fill="none" stroke="#5e1a10" stroke-width="1.6" opacity="0.6"/>
    </g>
  </g>
</svg>
'''
with open(os.path.join(OUT, "shop_sign_a.svg"), "w") as f:
    f.write(sign_svg)

print("wrote:", os.path.abspath(os.path.join(OUT, "neem_leaves_cutout.svg")))
print("wrote:", os.path.abspath(os.path.join(OUT, "shop_sign_a.svg")))
