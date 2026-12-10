#!/usr/bin/env python3
"""
gen_veg_cutouts.py — W6 vegetation: generates ALL SVG canopy/bush/grass cutout
textures programmatically (512px viewBox, rasterized to 64px by svg2png.py).

Approach mirrors the gold-standard neem_leaves_cutout.svg:
- canopy cards: layered ellipse blobs (dusty Indian greens, alpha gaps at edges)
  + pinnate frond strokes + light leaf ellipses + dark interior holes
- palm fronds: fan of lancelet ellipses along a stalk
- grass tufts: blade paths from base
- flower rows: flower head clusters

Every texture has real alpha (background empty) so alphaTest 0.5 works.
"""
import math
import random
from pathlib import Path

OUT = Path("/home/z/Jaipur-Wednesday/research/qa/part1-vegetation/svg")
OUT.mkdir(parents=True, exist_ok=True)

R = random.Random(20261210)  # deterministic


def save(name, body, comment=""):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" '
        f'width="512" height="512">\n  <!-- {name}.svg — W6 vegetation. {comment} -->\n'
        f"{body}\n</svg>\n"
    )
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    print(f"  {name}.svg")


def canopy_blobs(rng, palette, cx=256, cy=250, rx=150, ry=118, n=13, spread=0.95):
    """Layered ellipse canopy — the neem-sample pattern, parameterized."""
    out = []
    for i in range(n):
        ang = rng.uniform(0, math.tau)
        rad = rng.uniform(0.2, 0.85) * spread
        ex = cx + math.cos(ang) * rad * rx
        ey = cy + math.sin(ang) * rad * ry
        erx = rng.uniform(0.38, 0.78) * rx * (1 - rad * 0.35)
        ery = rng.uniform(0.4, 0.8) * ry * (1 - rad * 0.35)
        col = palette[rng.randrange(len(palette))]
        out.append(
            f'  <ellipse cx="{ex:.1f}" cy="{ey:.1f}" rx="{erx:.1f}" ry="{ery:.1f}" '
            f'fill="{col}" opacity="{rng.uniform(0.9, 1.0):.2f}"/>'
        )
    return out


def dark_holes(rng, cx=256, cy=250, col="#3a4a30", n=5, rx=150, ry=118):
    out = []
    for _ in range(n):
        ang = rng.uniform(0, math.tau)
        rad = rng.uniform(0.0, 0.45)
        ex = cx + math.cos(ang) * rad * rx
        ey = cy + math.sin(ang) * rad * ry
        out.append(
            f'  <circle cx="{ex:.1f}" cy="{ey:.1f}" r="{rng.uniform(18, 42):.1f}" '
            f'fill="{col}" opacity="{rng.uniform(0.5, 0.75):.2f}"/>'
        )
    return out


def frond_strokes(rng, base_pts, leaf_palette, leaf_len=7.2, leaf_w=3.6, steps=11,
                  twig="#5f4a33"):
    """Pinnate frond: twig path + paired rotated leaf ellipses (neem pattern)."""
    out = []
    for (x0, y0, x1, y1) in base_pts:
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(dy, dx))
        out.append(
            f'  <path d="M {x0} {y0} l {dx:.1f} {dy:.1f}" stroke="{twig}" '
            f'stroke-width="2.4" stroke-linecap="round" opacity="0.9"/>'
        )
        for k in range(1, steps + 1):
            t = k / steps
            lx = x0 + dx * t
            ly = y0 + dy * t
            col = leaf_palette[(k + int(x0)) % len(leaf_palette)]
            a1 = ang - 90 + 15 * math.sin(k)
            a2 = ang + 90 - 15 * math.sin(k)
            out.append(
                f'  <ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="{leaf_len}" ry="{leaf_w}" '
                f'fill="{col}" transform="rotate({a1:.0f} {lx:.1f} {ly:.1f})"/>'
            )
            out.append(
                f'  <ellipse cx="{lx + 2:.1f}" cy="{ly + 2:.1f}" rx="{leaf_len}" ry="{leaf_w}" '
                f'fill="{col}" transform="rotate({a2:.0f} {lx + 2:.1f} {ly + 2:.1f})"/>'
            )
    return out


def edge_ellipses(rng, palette, cx=256, cy=250, rx=150, ry=118, n=8):
    """Light leaf ellipses near the edges (rim lighting effect, like sample)."""
    out = []
    for _ in range(n):
        ang = rng.uniform(0, math.tau)
        ex = cx + math.cos(ang) * rx * rng.uniform(0.8, 0.98)
        ey = cy + math.sin(ang) * ry * rng.uniform(0.8, 0.98)
        out.append(
            f'  <ellipse cx="{ex:.1f}" cy="{ey:.1f}" rx="{rng.uniform(20, 28):.0f}" '
            f'ry="{rng.uniform(11, 16):.0f}" fill="{palette[rng.randrange(len(palette))]}" '
            f'opacity="0.75" transform="rotate({rng.uniform(-40, 40):.0f} {ex:.0f} {ey:.0f})"/>'
        )
    return out


def canopy_card(name, palette, holes, leaf_palette, fronds, comment, seed=None,
                rx=150, ry=118):
    """holes = ((cx, cy, col, n), ...) — dark interior gap blobs."""
    rng = R if seed is None else random.Random(seed)
    body = []
    body += canopy_blobs(rng, palette, rx=rx, ry=ry)
    for h in holes:
        body += dark_holes(rng, h[0], h[1], h[2], h[3])
    body += frond_strokes(rng, fronds, leaf_palette)
    body += edge_ellipses(rng, leaf_palette, rx=rx, ry=ry)
    save(name, "\n".join(body), comment)


# ---------------------------------------------------------------- palettes
# India is DUSTY — desaturated olive/dry greens, not rainforest green.
NEEM_P = ["#71845a", "#83955f", "#5d7048", "#7b8d5f", "#67794f", "#6d7f52"]
NEEM_L = ["#9aa065", "#a4ae74", "#93a26b", "#8d9760"]
PEEPAL_P = ["#4a6b3a", "#5d7f47", "#3f5c33", "#527040", "#61754a"]
PEEPAL_L = ["#7c9a5a", "#8aa866", "#6f8f50"]
HEART_P = ["#4f7040", "#5d8049", "#446238", "#617c48"]
GULMOHAR_P = ["#c25a20", "#d4702a", "#e0852f", "#b34e1d", "#cf6a26", "#a34417"]
GULMOHAR_L = ["#7d8a4a", "#8b9755", "#6f7c41", "#e0852f"]
AMALTAS_P = ["#c9a52a", "#dbb83a", "#b8921f", "#d4ad2e", "#e3c24a"]
AMALTAS_L = ["#8b9a4e", "#7d8c46", "#98a758"]
KIKAR_P = ["#6f7d4e", "#7d8a58", "#5f6d43", "#82906a"]
KIKAR_L = ["#99a06a", "#8d9760", "#a4ae74"]
MANGO_P = ["#3f5e33", "#48683a", "#35522c", "#526f43"]
MANGO_L = ["#5f8050", "#68885a", "#557a48"]
JAMUN_P = ["#44603c", "#3a5433", "#4e6a45", "#31492b"]
JAMUN_L = ["#5e7a54", "68885e", "#527048"]
SHEESHAM_P = ["#5e7a46", "#527040", "#688850", "#486238"]
SHEESHAM_L = ["#83955f", "#71845a", "#8d9760"]
PILKHAN_P = ["#5a7345", "#4e663c", "#64804e", "#445834"]
PILKHAN_L = ["#7d8f5c", "#71845a", "#8b9d68"]
ARJUNA_P = ["#55704a", "#4a6340", "#617c54", "#3f5636"]
ARJUNA_L = ["#7c8f5e", "#6f8252", "#889b6a"]
EUC_P = ["#8ba07c", "#97ab87", "#7d926e", "#a3b294", "#8fa682"]
EUC_L = ["#b0c1a0", "#a3b294", "#bccaae"]
SILVER_P = ["#7c8f9c", "#8b9caa", "#6d8090", "#99a8b4", "#8896a4"]
SILVER_L = ["#a8b6c0", "#b4c2cc", "#9caab6"]
DEAD_P = ["#8a7a5e", "#96866a", "#7c6c50", "#a2924e"]
LANTANA_P = ["#c96a2a", "#d4773a", "#b85a24", "#c97a4a", "#a94e1c"]
LANTANA_L = ["#6f7c41", "#7d8a4a", "#5f6c3a"]
BOUG_P = ["#c2248a", "#d43a9c", "#b0187a", "#e04aac", "#cf2f96"]
BOUG_L = ["#5f7c41", "#6b8850", "#527038"]
CROTON_P = ["#8a4a1a", "#b0682a", "#c9a52a", "#7a3a10", "#d4773a"]
CROTON_L = ["#5f7c41", "#6b8850"]
HIBISCUS_P = ["#3f5c33", "#48683a", "#c22a2a", "#d44040", "#527040"]
HIBISCUS_L = ["#5f8050", "#68885a"]
CHANDNI_P = ["#48683a", "#3f5c33", "#f0e8e0", "#ffffff", "#527040"]
CHANDNI_L = ["#5f8050", "#e8e0d8"]
MARIGOLD_P = ["#e08a1a", "#f0a028", "#d47810", "#e8a030", "#f2b040"]
MARIGOLD_L = ["#5f7c41", "#6b8850"]
ROSE_P = ["#b01830", "#c22440", "#d43a50", "#9c1028", "#e04a60"]
ROSE_L = ["#48683a", "#3f5c33"]
WEED_P = ["#7d8a4e", "#8b9758", "#6f7c43", "#99a562"]
BAMBOO_P = ["#7a9a4e", "#8aa85c", "#6b8a43", "#96aa66"]
BANANA_P = ["#4f7c33", "#5a8a3f", "#44702b", "#66964a"]
SUGAR_P = ["#8ba05c", "#99ad68", "#7d9250", "#a5b874"]
LOLLIPOP_P = ["#5d7f47", "#4a6b3a", "#688850", "#527040"]
LOLLIPOP_L = ["#7c9a5a", "#8aa866"]
STORM_P = ["#6f7d4e", "#5f6d43", "#7d8a58", "#8a7a5e"]


def ring_pts(cx, cy, rx, ry, n, jitter=0.15, rmin=0.45):
    """Points around an ellipse ring (for frond bases)."""
    pts = []
    for i in range(n):
        a = math.tau * i / n + R.uniform(-0.18, 0.18)
        r = R.uniform(rmin, 1.0) * (1 + R.uniform(-jitter, jitter))
        pts.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
    return pts


print("== canopy cutout cards ==")

# --- neem (own texture for variety vs sample) — dusty blue-green pinnate
canopy_card(
    "leaves_neem_v2_cutout", NEEM_P, ((256, 250, "#43543c", 5),), NEEM_L,
    [(120, 180, 202, 227), (200, 150, 301, 177), (290, 140, 398, 120),
     (380, 170, 462, 122), (430, 240, 470, 170), (120, 280, 177, 362),
     (210, 240, 328, 256), (300, 220, 422, 194), (390, 280, 453, 209),
     (170, 350, 260, 392), (300, 420, 393, 436), (200, 430, 280, 456)],
    "Neem v2 canopy: dusty blue-green pinnate fronds, alpha gaps", seed=101,
)

# --- peepal: heart leaves, deeper green, glossier
body = canopy_blobs(R, PEEPAL_P, ry=126, rx=160)
body += dark_holes(R, 256, 250, "#2e421f", 6)
body += frond_strokes(R, [(110, 190, 200, 240), (256, 140, 350, 180),
                          (390, 160, 460, 200), (130, 300, 190, 370),
                          (300, 260, 400, 290), (210, 380, 300, 420),
                          (340, 350, 430, 380), (256, 200, 256, 300)],
                      PEEPAL_L, leaf_len=8.5, leaf_w=5.2, steps=9)
# heart-shaped leaves: two arcs + point
for i in range(14):
    ang = R.uniform(0, math.tau)
    ex = 256 + math.cos(ang) * R.uniform(30, 150)
    ey = 250 + math.sin(ang) * R.uniform(25, 122)
    rot = R.uniform(-40, 40)
    body.append(
        f'  <path d="M {ex:.0f} {ey:.0f} c -14 -18 -34 -6 -22 12 c 8 10 18 12 22 6 '
        f'c 4 6 14 4 22 -6 c 12 -18 -8 -30 -22 -12 z" fill="{PEEPAL_L[i % 3]}" '
        f'opacity="0.85" transform="rotate({rot:.0f} {ex:.0f} {ey:.0f}) scale(0.9)"/>'
    )
body += edge_ellipses(R, PEEPAL_L, rx=160, ry=126)
save("leaves_peepal_cutout", "\n".join(body),
     "Peepal canopy: heart-shaped glossy leaves, deep green, aerial-root tree")

# --- gulmohar: FERN-LIKE leaves + FLAMING ORANGE flower clusters
body = canopy_blobs(R, GULMOHAR_P, rx=155, ry=120)
body += dark_holes(R, 256, 250, "#7a2f0e", 6)
body += frond_strokes(R, [(130, 190, 230, 235), (250, 150, 355, 180),
                          (380, 160, 465, 195), (140, 300, 205, 370),
                          (310, 250, 415, 280), (200, 380, 300, 420),
                          (330, 340, 425, 370), (90, 250, 150, 200)],
                      GULMOHAR_L, leaf_len=6.0, leaf_w=2.4, steps=13)
# the flame: big red-orange bloom clusters (crinkled petals)
for i in range(16):
    ang = R.uniform(0, math.tau)
    ex = 256 + math.cos(ang) * R.uniform(20, 148)
    ey = 250 + math.sin(ang) * R.uniform(16, 115)
    col = GULMOHAR_P[i % len(GULMOHAR_P)]
    body.append(
        f'  <circle cx="{ex:.0f}" cy="{ey:.0f}" r="{R.uniform(10, 22):.0f}" '
        f'fill="{col}" opacity="0.92"/>'
    )
    for k in range(4):
        a = R.uniform(0, math.tau)
        body.append(
            f'  <ellipse cx="{ex + math.cos(a) * 14:.0f}" cy="{ey + math.sin(a) * 12:.0f}" '
            f'rx="{R.uniform(5, 10):.0f}" ry="{R.uniform(4, 8):.0f}" fill="{col}" '
            f'opacity="0.75" transform="rotate({R.uniform(0, 360):.0f} {ex:.0f} {ey:.0f})"/>'
        )
save("leaves_gulmohar_cutout", "\n".join(body),
     "Gulmohar canopy: fern-like foliage + FLAMING orange-red bloom clusters")

# --- amaltas: pinnate leaves + hanging YELLOW cascades
body = canopy_blobs(R, ["#7d8c46", "#8b9a4e", "#6f7e3e", "#98a758"], rx=140, ry=110)
body += dark_holes(R, 256, 255, "#4f5c28", 5)
body += frond_strokes(R, [(140, 200, 235, 245), (265, 165, 360, 200),
                          (150, 310, 215, 380), (320, 270, 420, 305)],
                      AMALTAS_L, leaf_len=6.5, leaf_w=3.0, steps=11)
# hanging yellow racemes: long drooping chains of yellow blooms
for cx0 in (120, 200, 280, 360, 430):
    x, y = cx0, R.uniform(280, 340)
    n = R.randint(5, 9)
    pts = []
    for k in range(n):
        x += R.uniform(-14, 14)
        y += R.uniform(16, 26)
        pts.append((x, y))
    d = f"M {cx0} {y - n * 22} " + " ".join(f"L {px:.0f} {py:.0f}" for px, py in pts)
    body.append(f'  <path d="{d}" stroke="#8b7a1e" stroke-width="2.2" fill="none" opacity="0.8"/>')
    for px, py in pts:
        col = AMALTAS_P[R.randrange(len(AMALTAS_P))]
        body.append(f'  <circle cx="{px:.0f}" cy="{py:.0f}" r="{R.uniform(7, 11):.0f}" fill="{col}" opacity="0.95"/>')
        body.append(
            f'  <circle cx="{px + 3:.0f}" cy="{py + 4:.0f}" r="{R.uniform(3, 5):.0f}" '
            f'fill="#e3c24a" opacity="0.8"/>'
        )
save("leaves_amaltas_cutout", "\n".join(body),
     "Amaltas canopy: pinnate leaves + hanging yellow flower cascades (May-June Jaipur)")

# --- kikar/babul: fine feathery leaves + thorn pairs
body = canopy_blobs(R, KIKAR_P, rx=135, ry=100)
body += dark_holes(R, 256, 255, "#3f4a2a", 5)
body += frond_strokes(R, [(140, 210, 230, 250), (270, 170, 370, 205),
                          (150, 300, 220, 360), (330, 260, 425, 290),
                          (200, 380, 290, 410)],
                      KIKAR_L, leaf_len=4.6, leaf_w=1.8, steps=15)
# thorns: white paired spines at branch tips
for i in range(18):
    ang = R.uniform(0, math.tau)
    ex = 256 + math.cos(ang) * R.uniform(40, 140)
    ey = 250 + math.sin(ang) * R.uniform(30, 105)
    rot = R.uniform(0, 360)
    body.append(
        f'  <path d="M {ex:.0f} {ey:.0f} l 16 -3 M {ex:.0f} {ey:.0f} l 15 6" '
        f'stroke="#d8cfa8" stroke-width="2.6" stroke-linecap="round" '
        f'opacity="0.9" transform="rotate({rot:.0f} {ex:.0f} {ey:.0f})"/>'
    )
save("leaves_kikar_cutout", "\n".join(body),
     "Kikar/babul canopy: fine feathery bipinnate leaves + paired white thorns")

# --- mango: dense dark leathery canopy
body = canopy_blobs(R, MANGO_P, rx=150, ry=115, n=15)
body += dark_holes(R, 256, 250, "#24391b", 6)
body += frond_strokes(R, [(130, 200, 240, 240), (260, 160, 370, 195),
                          (150, 310, 230, 375), (320, 260, 430, 295),
                          (210, 390, 310, 425), (350, 330, 445, 355)],
                      MANGO_L, leaf_len=9.5, leaf_w=4.4, steps=9)
# a few mango fruits (yellow-green ellipses hanging)
for i in range(7):
    ex = R.uniform(120, 390)
    ey = R.uniform(300, 430)
    body.append(f'  <ellipse cx="{ex:.0f}" cy="{ey:.0f}" rx="7" ry="10" fill="#b8a03a" opacity="0.9"/>')
    body.append(f'  <ellipse cx="{ex - 2:.0f}" cy="{ey - 3:.0f}" rx="3" ry="4" fill="#d4bc50" opacity="0.8"/>')
save("leaves_mango_cutout", "\n".join(body),
     "Mango canopy: dense dark leathery leaves + few green-yellow fruit")

# --- jamun: glossy dark, purple fruit dots
body = canopy_blobs(R, JAMUN_P, rx=145, ry=112, n=14)
body += dark_holes(R, 256, 250, "#22361c", 6)
body += frond_strokes(R, [(140, 205, 245, 245), (265, 165, 372, 200),
                          (155, 305, 235, 372), (325, 258, 432, 292)],
                      JAMUN_L, leaf_len=8.8, leaf_w=4.2, steps=10)
for i in range(9):
    ex = R.uniform(130, 380)
    ey = R.uniform(290, 420)
    body.append(f'  <ellipse cx="{ex:.0f}" cy="{ey:.0f}" rx="5.5" ry="7" fill="#4a2a5e" opacity="0.95"/>')
    body.append(f'  <circle cx="{ex - 2:.0f}" cy="{ey - 3:.0f}" r="2" fill="#7a4a9e" opacity="0.7"/>')
save("leaves_jamun_cutout", "\n".join(body),
     "Jamun canopy: glossy dark leaves + purple oblong fruit")

# --- sheesham: fine feathery, lighter
body = canopy_blobs(R, SHEESHAM_P, rx=140, ry=108, n=13)
body += dark_holes(R, 256, 250, "#33491f", 5)
body += frond_strokes(R, [(135, 205, 240, 248), (258, 168, 362, 205),
                          (150, 305, 228, 370), (318, 258, 420, 295)],
                      SHEESHAM_L, leaf_len=5.4, leaf_w=2.2, steps=13)
save("leaves_sheesham_cutout", "\n".join(body),
     "Sheesham (Indian rosewood) canopy: fine feathery leaves, rounded crown")

# --- pilkhan: rough oval leaves, broad
body = canopy_blobs(R, PILKHAN_P, rx=158, ry=120, n=14)
body += dark_holes(R, 256, 250, "#2c3d20", 6)
body += frond_strokes(R, [(120, 195, 235, 240), (250, 155, 365, 190),
                          (140, 305, 225, 375), (310, 255, 435, 292),
                          (200, 390, 310, 428)],
                      PILKHAN_L, leaf_len=10, leaf_w=5.0, steps=9)
save("leaves_pilkhan_cutout", "\n".join(body),
     "Pilkhan (Ficus virens) canopy: rough oval leaves, very broad street shade tree")

# --- arjuna: large dull leaves
body = canopy_blobs(R, ARJUNA_P, rx=152, ry=116, n=14)
body += dark_holes(R, 256, 250, "#2a3d22", 6)
body += frond_strokes(R, [(130, 200, 245, 244), (255, 158, 368, 195),
                          (148, 308, 230, 378), (315, 258, 432, 295),
                          (205, 388, 312, 424)],
                      ARJUNA_L, leaf_len=11, leaf_w=5.4, steps=8)
# smooth pale bark patch color hint (pale green-white trunk in notes)
save("leaves_arjuna_cutout", "\n".join(body),
     "Arjuna tree canopy: large dull green leaves, broad crown, pale smooth bark")

# --- eucalyptus: airy pale sickle leaves, sparse
body = canopy_blobs(R, EUC_P, rx=120, ry=150, n=10)
body += dark_holes(R, 256, 250, "#5c6e50", 4)
# sickle leaves hanging in pairs along drooping branchlets
for i in range(26):
    ex = R.uniform(100, 410)
    ey = R.uniform(120, 400)
    rot = R.uniform(-30, 30)
    body.append(
        f'  <path d="M {ex:.0f} {ey:.0f} q -6 26 -20 38 q 18 -10 24 -38 z" '
        f'fill="{EUC_P[i % 5]}" opacity="0.9"/>'
    )
body += edge_ellipses(R, EUC_L, rx=120, ry=150)
save("leaves_eucalyptus_cutout", "\n".join(body),
     "Eucalyptus canopy: pale sickle leaves, sparse airy, tall fast growers")

# --- silver oak: silvery divided leaves + orange brush blooms
body = canopy_blobs(R, SILVER_P, rx=120, ry=150, n=12)
body += dark_holes(R, 256, 250, "#4a5a6a", 4)
body += frond_strokes(R, [(150, 220, 240, 260), (270, 180, 355, 215),
                          (160, 320, 235, 385), (320, 280, 410, 315)],
                      SILVER_L, leaf_len=6.5, leaf_w=2.6, steps=12)
# orange brush blooms at top
for i in range(8):
    ex = R.uniform(180, 330)
    ey = R.uniform(90, 160)
    body.append(
        f'  <ellipse cx="{ex:.0f}" cy="{ey:.0f}" rx="{R.uniform(8, 14):.0f}" '
        f'ry="{R.uniform(14, 24):.0f}" fill="#e0852f" opacity="0.9"/>'
    )
save("leaves_silveroak_cutout", "\n".join(body),
     "Silver oak (Grevillea robusta) canopy: silvery fern leaves + orange brush blooms, avenue tree")

# --- lollipop (roadside-pruned): dense rounded top
body = canopy_blobs(R, LOLLIPOP_P, rx=120, ry=100, n=16)
body += dark_holes(R, 256, 250, "#35491f", 4)
body += edge_ellipses(R, LOLLIPOP_L, rx=120, ry=100, n=12)
body += frond_strokes(R, [(180, 230, 260, 265), (250, 200, 330, 235),
                          (190, 300, 265, 330), (300, 270, 370, 300)],
                      LOLLIPOP_L, leaf_len=6.8, leaf_w=3.2, steps=10)
save("leaves_lollipop_cutout", "\n".join(body),
     "Roadside-pruned lollipop tree: dense rounded crown, harsh municipality cut")

# --- dead/dry tree: bare twigs only
body = []
for i in range(30):
    ang = R.uniform(0, math.tau)
    ex = 256 + math.cos(ang) * R.uniform(0, 120)
    ey = 250 + math.sin(ang) * R.uniform(0, 95)
    rot = R.uniform(0, 360)
    ln = R.uniform(40, 110)
    body.append(
        f'  <path d="M {ex:.0f} {ey:.0f} q {ln * 0.3:.0f} {-ln * 0.4:.0f} '
        f'{ln:.0f} {-ln * 0.6:.0f}" stroke="#96866a" stroke-width="6" '
        f'fill="none" stroke-linecap="round" opacity="{R.uniform(0.75, 0.95):.2f}"/>'
    )
for i in range(14):
    ex = R.uniform(150, 360)
    ey = R.uniform(180, 320)
    body.append(
        f'  <path d="M {ex:.0f} {ey:.0f} l {R.uniform(-50, 50):.0f} {R.uniform(-60, -20):.0f} '
        f'l {R.uniform(-20, 20):.0f} {R.uniform(-50, -10):.0f}" stroke="#7c6c50" '
        f'stroke-width="4" fill="none" stroke-linecap="round" opacity="0.9"/>'
    )
save("leaves_dead_cutout", "\n".join(body),
     "Dead tree crown: bare twisted dry twigs, no foliage (drought/kikar dieback)")

# --- storm-broken: half canopy torn + snapped branches
body = canopy_blobs(R, STORM_P, cx=310, cy=270, rx=120, ry=95, n=10)
body += dark_holes(R, 310, 270, "#3f4a2a", 4)
body += frond_strokes(R, [(330, 230, 410, 265), (250, 290, 320, 330),
                          (340, 300, 415, 330)], STORM_P, leaf_len=6, leaf_w=2.8, steps=10)
# jagged tear edge + snapped stubs on left
for i in range(9):
    ex = R.uniform(110, 210)
    ey = R.uniform(180, 380)
    body.append(
        f'  <path d="M {ex:.0f} {ey:.0f} l {R.uniform(15, 40):.0f} {R.uniform(-40, 10):.0f}" '
        f'stroke="#8a7a5e" stroke-width="5" stroke-linecap="round" opacity="0.9"/>'
    )
body.append('  <path d="M 210 190 L 260 240 L 215 290 L 265 350 L 205 400" '
            'stroke="#6f5f43" stroke-width="7" fill="none" opacity="0.7"/>')
save("leaves_storm_broken_cutout", "\n".join(body),
     "Storm-broken tree: torn half canopy + snapped branch stubs (monsoon damage)")

# ------------------------------------------------------------- palm fronds
def palm_frond(name, palette, stalk, lance_len, lance_w, comment, droop=18, n=16):
    """One palm frond radiating: stalk from base to tip, lancelets along both sides."""
    body = [f'  <path d="M 256 460 Q 256 {260 + droop} 256 60" stroke="{stalk}" '
            f'stroke-width="7" fill="none" stroke-linecap="round" opacity="0.95"/>']
    for k in range(n):
        t = (k + 1) / (n + 1)
        y = 460 - t * 390
        spread = lance_len * math.sin(math.pi * min(1.0, t * 1.25)) + lance_len * 0.4
        droopx = math.sin(t * math.pi * 0.5) * droop * 2
        for sgn in (-1, 1):
            ex = 256 + sgn * spread
            ey = y + droopx * 0.4
            ang = -90 + sgn * (35 + 25 * t)
            col = palette[(k + (3 if sgn > 0 else 0)) % len(palette)]
            body.append(
                f'  <ellipse cx="{ex:.0f}" cy="{ey:.0f}" rx="{spread * 0.82:.0f}" '
                f'ry="{lance_w:.1f}" fill="{col}" opacity="{0.88 + 0.1 * (k % 2):.2f}" '
                f'transform="rotate({ang - 90:.0f} {ex:.0f} {ey:.0f})"/>'
            )
    save(name, "\n".join(body), comment)

print("== palm fronds ==")
palm_frond("leaves_palm_cutout",
           ["#5a8a3f", "#4f7c36", "#66964a", "#446c2c", "#6b9e52"], "#8a7a4e",
           78, 7.5, "Indian palm frond: fan of lancelets on arched stalk (single-card)")
palm_frond("leaves_datepalm_cutout",
           ["#6f8f5c", "#7a9c68", "#5f8050", "#87a878", "#557a48"], "#a89a6a",
           84, 6.2, "Date palm frond: bluish-green spiky lancelets", droop=26, n=18)

# ------------------------------------------------------------- bamboo / banana
def bamboo_leaf_card(name, comment):
    body = []
    # vertical bamboo culm strip + leaf fans at nodes
    for cx0 in (150, 256, 362):
        body.append(
            f'  <path d="M {cx0} 480 L {cx0 + R.uniform(-20, 20):.0f} 40" '
            f'stroke="#8aa85c" stroke-width="10" stroke-linecap="round" opacity="0.85"/>'
        )
        for node_y in range(90, 460, 55):
            for sgn in (-1, 1):
                for k in range(3):
                    ex = cx0 + sgn * R.uniform(18, 80)
                    ey = node_y + R.uniform(-12, 12)
                    rot = sgn * R.uniform(10, 50)
                    body.append(
                        f'  <ellipse cx="{ex:.0f}" cy="{ey:.0f}" rx="{R.uniform(14, 22):.0f}" '
                        f'ry="4.5" fill="{BAMBOO_P[(k + node_y) % 4]}" opacity="0.9" '
                        f'transform="rotate({rot:.0f} {ex:.0f} {ey:.0f})"/>'
                    )
    save(name, "\n".join(body), comment)

print("== bamboo / banana / sugarcane ==")
bamboo_leaf_card("leaves_bamboo_cutout", "Bamboo clump: green culms + drooping leaf fans at nodes")

def banana_leaf_card(name, comment):
    body = []
    for ang, cx0, cy0 in ((-25, 190, 330), (0, 256, 300), (25, 322, 330), (-12, 225, 400), (12, 287, 400)):
        # big paddle leaf from center
        ex, ey = 256 + (cx0 - 256) * 0.4, cy0
        body.append(
            f'  <ellipse cx="{cx0:.0f}" cy="{cy0 - 60:.0f}" rx="46" ry="95" '
            f'fill="{BANANA_P[(int(cx0)) % 4]}" opacity="0.92" transform="rotate({ang} {cx0:.0f} {cy0:.0f})"/>'
        )
        # midrib
        body.append(
            f'  <path d="M {cx0:.0f} {cy0 + 30:.0f} L {cx0:.0f} {cy0 - 150:.0f}" '
            f'stroke="#44702b" stroke-width="4" opacity="0.6" transform="rotate({ang} {cx0:.0f} {cy0:.0f})"/>'
        )
        # torn notches on the leaf edge
        for k in range(4):
            ty = cy0 - 40 - k * 32
            tx = cx0 + 40
            body.append(
                f'  <path d="M {tx:.0f} {ty:.0f} l -18 -6 l 14 -10 z" fill="#4f7c33" '
                f'opacity="0.5" transform="rotate({ang} {cx0:.0f} {cy0:.0f})"/>'
            )
    save(name, "\n".join(body), comment)

banana_leaf_card("leaves_banana_cutout", "Banana plant: big paddle leaves with torn wind-split edges")

def sugarcane_card(name, comment):
    body = []
    for cx0 in (140, 210, 280, 350, 420):
        body.append(
            f'  <path d="M {cx0} 490 L {cx0 + R.uniform(-14, 14):.0f} 60" stroke="#9aad68" '
            f'stroke-width="8" opacity="0.85" stroke-linecap="round"/>'
        )
        for y in range(100, 470, 30):
            for sgn in (-1, 1):
                ex = cx0 + sgn * R.uniform(16, 50)
                body.append(
                    f'  <ellipse cx="{ex:.0f}" cy="{y:.0f}" rx="{R.uniform(18, 30):.0f}" '
                    f'ry="4" fill="{SUGAR_P[(y + cx0) % 4]}" opacity="0.88" '
                    f'transform="rotate({sgn * R.uniform(8, 38):.0f} {ex:.0f} {y:.0f})"/>'
                )
    save(name, "\n".join(body), comment)

sugarcane_card("leaves_sugarcane_cutout", "Sugarcane patch: tall cane stalks + arching blades")

# ------------------------------------------------------------- bushes
print("== bushes ==")
def bush_card(name, palette, flower_pal, flowers_n, comment, flower_r=(7, 13), rx=150, ry=95):
    body = canopy_blobs(R, palette, cy=300, rx=rx, ry=ry, n=11)
    body += dark_holes(R, 256, 300, "#2c3d20", 4)
    body += frond_strokes(R, [(120, 300, 220, 340), (250, 270, 360, 310),
                              (150, 350, 240, 395), (300, 330, 400, 370)],
                          [palette[0], palette[1], palette[3 % len(palette)]],
                          leaf_len=7, leaf_w=3.4, steps=9)
    for i in range(flowers_n):
        ang = R.uniform(0, math.tau)
        ex = 256 + math.cos(ang) * R.uniform(20, rx * 0.9)
        ey = 300 + math.sin(ang) * R.uniform(15, ry * 0.9)
        col = flower_pal[i % len(flower_pal)]
        r = R.uniform(*flower_r)
        body.append(f'  <circle cx="{ex:.0f}" cy="{ey:.0f}" r="{r:.0f}" fill="{col}" opacity="0.95"/>')
        if r > 8:  # petal ring for bigger blooms
            for k in range(5):
                a = math.tau * k / 5 + R.uniform(0, 0.5)
                body.append(
                    f'  <ellipse cx="{ex + math.cos(a) * r * 1.2:.0f}" '
                    f'cy="{ey + math.sin(a) * r * 1.2:.0f}" rx="{r * 0.7:.0f}" ry="{r * 0.45:.0f}" '
                    f'fill="{col}" opacity="0.75" transform="rotate({math.degrees(a):.0f} {ex:.0f} {ey:.0f})"/>'
                )
    save(name, "\n".join(body), comment)

bush_card("bush_bougainvillea_cutout", BOUG_L, BOUG_P, 26,
          "Bougainvillea: MAGENTA bract clusters over green — the Jaipur fence climber",
          flower_r=(9, 18))
bush_card("bush_lantana_cutout", LANTANA_L, LANTANA_P, 22,
          "Lantana weed bush: orange-pink flower heads, scrub leaves", flower_r=(5, 9))
bush_card("bush_hibiscus_cutout", ["#3f5c33", "#48683a", "#527040", "#446238"],
          ["#c22a2a", "#d44040", "#b01830"], 10,
          "Hibiscus bush: big leaves + red blooms (gudhal)", flower_r=(9, 14))
bush_card("bush_chandni_cutout", ["#48683a", "#3f5c33", "#527040"],
          ["#f0e8e0", "#ffffff", "#e8e0d8"], 14,
          "Chandni (Tabernaemontana): dark small leaves + white pinwheel flowers",
          flower_r=(6, 10))
bush_card("bush_croton_cutout", ["#5f7c41", "#6b8850", "#527038"],
          ["#c9a52a", "#d4773a", "#8a4a1a", "#b0682a"], 16,
          "Croton: red-yellow spotted leaves (potted garden favorite)", flower_r=(5, 8))
bush_card("bush_leafy_cutout", ["#6f7c4e", "#7d8a58", "#5f6d43", "#82906a"],
          ["#8d9760", "#99a06a"], 8,
          "Untrimmed leafy bush: mixed scrub foliage, roadside weed look", flower_r=(4, 6))
bush_card("bush_jaswandi_cutout", ["#48683a", "#3f5c33", "#527040"],
          ["#c2248a", "#d43a9c", "#e04aac"], 10,
          "Jaswandi (shoe flower): green hedge + pink-magenta blooms", flower_r=(8, 13))

# rose bed / marigold row cutouts (for flower beds)
def flower_bed(name, palette, flower_pal, comment):
    body = []
    for i in range(24):
        ex = R.uniform(60, 452)
        ey = R.uniform(260, 460)
        col = flower_pal[i % len(flower_pal)]
        r = R.uniform(9, 15)
        body.append(f'  <circle cx="{ex:.0f}" cy="{ey:.0f}" r="{r:.0f}" fill="{col}" opacity="0.95"/>')
        for k in range(6):
            a = math.tau * k / 6
            body.append(
                f'  <ellipse cx="{ex + math.cos(a) * r:.0f}" cy="{ey + math.sin(a) * r:.0f}" '
                f'rx="{r * 0.55:.0f}" ry="{r * 0.38:.0f}" fill="{col}" opacity="0.8" '
                f'transform="rotate({math.degrees(a):.0f} {ex:.0f} {ey:.0f})"/>'
            )
        # small leaves
        if i % 2:
            body.append(
                f'  <ellipse cx="{ex + R.uniform(-24, 24):.0f}" cy="{ey + R.uniform(-20, 20):.0f}" '
                f'rx="12" ry="5" fill="{palette[i % len(palette)]}" opacity="0.8"/>'
            )
    save(name, "\n".join(body), comment)

flower_bed("marigold_row_cutout", ["#5f7c41", "#6b8850"],
           ["#e08a1a", "#f0a028", "#d47810", "#f2b040"],
           "Marigold row: orange genda phool heads — temple/street beds")
flower_bed("rose_bed_cutout", ["#48683a", "#3f5c33"],
           ["#b01830", "#c22440", "#d43a50", "#e04a60"],
           "Rose bed: red/pink gulab blooms over dark foliage")

# ------------------------------------------------------------- grass / weeds
print("== grass tufts ==")
def grass_card(name, palette, comment, blades=34, h_lo=140, h_hi=330, w=420, dry=False):
    body = []
    for i in range(blades):
        bx = 256 + R.uniform(-w / 2, w / 2)
        bh = R.uniform(h_lo, h_hi)
        curve = R.uniform(-40, 40)
        tipx = bx + curve
        wid = R.uniform(2.5, 5.5)
        col = palette[(i * 7 + int(bx)) % len(palette)]
        if dry:
            d = f"M {bx:.0f} 480 Q {bx + curve * 0.3:.0f} {480 - bh * 0.55:.0f} {tipx:.0f} {480 - bh:.0f}"
            body.append(f'  <path d="{d}" stroke="{col}" stroke-width="{wid:.1f}" fill="none" '
                        f'stroke-linecap="round" opacity="{R.uniform(0.75, 0.95):.2f}"/>')
        else:
            d = f"M {bx - wid:.0f} 480 Q {bx + curve * 0.4:.0f} {480 - bh * 0.6:.0f} {tipx:.0f} {480 - bh:.0f} " \
                f"Q {bx + curve * 0.4:.0f} {480 - bh * 0.6:.0f} {bx + wid:.0f} 480 z"
            body.append(f'  <path d="{d}" fill="{col}" opacity="{R.uniform(0.85, 1.0):.2f}"/>')
    save(name, "\n".join(body), comment)

grass_card("grass_dry_cutout",
           ["#c9b060", "#d4bc70", "#b89a4e", "#e0c878", "#a88a42"],
           "Dry grass tuft: pale golden blades, pre-monsoon Jaipur", dry=True)
grass_card("grass_green_cutout",
           ["#5f8050", "#6b8a58", "#4f7040", "#7c9a5e", "#6f9058"],
           "Green grass tuft: watered lawn/park grass", blades=52, w=380)
grass_card("grass_mixed_cutout",
           ["#8b9a58", "#c9b060", "#6b8a50", "#b89a4e", "#7c9a5e"],
           "Mixed grass tuft: green + dry blades, realistic Indian roadside")
grass_card("weeds_crack_cutout",
           ["#8b9a4e", "#7d8a43", "#99a562", "#a88a42"],
           "Weeds in cracks: sparse scraggly blades (place along wall bases)",
           blades=30, h_lo=100, h_hi=240, w=360)

print("ALL CUTOUTS DONE ->", OUT)
