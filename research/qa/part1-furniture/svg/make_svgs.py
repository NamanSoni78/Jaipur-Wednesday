#!/usr/bin/env python3
"""W7 furniture — generate the 8 geometric SVG textures (512x512, seamless).

Design notes: every pattern either uses <pattern> tiles that wrap, or places
features on exact multiples of the tile so left/right edges match. Stains and
speckles are seeded (deterministic) and wrapped across edges where needed.
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent
random.seed(7)

W = H = 512

HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" '
        'viewBox="0 0 512 512">')
FOOT = "</svg>"

CREAM = "#e8e2d0"
INDIGO = "#33527a"
MADDER = "#8a3a34"
MARIGOLD = "#d9a521"


def wrap_dot(x, y, r, fill, op=1.0):
    """Circle that also appears wrapped on the opposite edge when it crosses."""
    out = []
    for ox in (-512, 0, 512):
        for oy in (-512, 0, 512):
            cx, cy = x + ox, y + oy
            if -r <= cx <= 512 + r and -r <= cy <= 512 + r:
                out.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" opacity="{op}"/>'
                )
    return "".join(out)


# ---------------------------------------------------------------- 1. ticking
def mattress_tick():
    s = [HEAD, f'<rect width="512" height="512" fill="#f2eee2"/>']
    for y in range(0, 512, 4):  # cotton weave
        s.append(f'<line x1="0" y1="{y}" x2="512" y2="{y}" stroke="#000000" stroke-width="0.6" opacity="0.035"/>')
    for x in range(0, 512, 64):  # classic double pinstripe ticking
        s.append(f'<rect x="{x}" y="0" width="5" height="512" fill="#3f5a80"/>')
        s.append(f'<rect x="{x+11}" y="0" width="2" height="512" fill="#8195b0"/>')
    # faint use-stains (interior only)
    s.append('<ellipse cx="380" cy="150" rx="46" ry="30" fill="#8a7a5a" opacity="0.07"/>')
    s.append('<ellipse cx="130" cy="392" rx="34" ry="24" fill="#7a6a4a" opacity="0.06"/>')
    s.append('<ellipse cx="260" cy="270" rx="20" ry="14" fill="#9a8a6a" opacity="0.05"/>')
    s.append(FOOT)
    return "".join(s)


# ------------------------------------------------------------- 2. book rows
def book_rows():
    s = [HEAD]
    palette = ["#7a2e2e", "#33527a", "#c9973a", "#3f7f86", "#8a3a34", "#556b2f",
               "#8b6f47", "#d97b8f", "#4a4a4a", "#6b4a6e", "#a86a32", "#2f5d52"]
    band_titles = ["#e8e2d0", "#d9c9a0", "#c9d8d8"]
    rng = random.Random(11)
    for row in range(3):
        y0 = row * 170
        # shelf cavity back + wooden shelf lip
        s.append(f'<rect x="0" y="{y0}" width="512" height="154" fill="#241c14"/>')
        s.append(f'<rect x="0" y="{y0+152}" width="512" height="18" fill="#4a3826"/>')
        s.append(f'<rect x="0" y="{y0+152}" width="512" height="3" fill="#6b5236"/>')
        x = rng.randint(4, 14)
        while x < 470:
            w = rng.randint(16, 40)
            h = rng.randint(124, 146)
            c = rng.choice(palette)
            lean = rng.choice([0, 0, 0, 0, 7, -7])
            top = y0 + 152 - h
            if lean:
                s.append(f'<g transform="rotate({lean} {x+w/2:.0f} {y0+152})">')
            s.append(f'<rect x="{x}" y="{top}" width="{w}" height="{h}" fill="{c}"/>')
            # spine bands
            if rng.random() < 0.7:
                tb = rng.choice(band_titles)
                s.append(f'<rect x="{x}" y="{top+18}" width="{w}" height="{rng.randint(10,20)}" fill="{tb}" opacity="0.85"/>')
            if rng.random() < 0.4:
                s.append(f'<rect x="{x+3}" y="{top+52}" width="{max(2,w-6)}" height="2.5" fill="#d9c9a0" opacity="0.7"/>')
            if rng.random() < 0.35:
                s.append(f'<rect x="{x+3}" y="{top+h-40}" width="{max(2,w-6)}" height="2.5" fill="#d9c9a0" opacity="0.6"/>')
            # worn bottom edge
            s.append(f'<rect x="{x}" y="{y0+148}" width="{w}" height="4" fill="#000" opacity="0.28"/>')
            if lean:
                s.append("</g>")
            x += w + rng.randint(1, 6)
        # a small stack of flat books at the end of every other row
        if row != 1:
            sx, sy = rng.randint(395, 425), y0 + 152
            for i in range(3):
                bw = rng.randint(58, 78)
                bh = rng.randint(12, 16)
                sy -= bh
                s.append(f'<rect x="{sx+i*3}" y="{sy}" width="{bw}" height="{bh}" fill="{rng.choice(palette)}"/>')
                s.append(f'<rect x="{sx+i*3}" y="{sy}" width="{bw}" height="2" fill="#efe6d0" opacity="0.5"/>')
    s.append(FOOT)
    return "".join(s)


# ---------------------------------------------------------- 3. dhurrie bands
def dhurrie_stripe():
    bands = [
        (26, CREAM), (6, INDIGO), (26, CREAM), (12, MADDER), (6, CREAM),
        (12, MADDER), (34, MARIGOLD), (6, INDIGO), (26, CREAM), (12, MADDER),
        (40, INDIGO), (6, CREAM), (12, MADDER), (26, CREAM), (6, INDIGO),
        (26, CREAM), (12, MADDER), (34, MARIGOLD), (26, CREAM), (26, INDIGO),
        (26, CREAM), (6, MADDER), (18, CREAM),
    ]
    total = sum(b[0] for b in bands)
    bands[-1] = (bands[-1][0] + (512 - total), bands[-1][1])  # absorb rounding
    s = [HEAD]
    y = 0
    for h, c in bands:
        s.append(f'<rect x="0" y="{y}" width="512" height="{h}" fill="{c}"/>')
        y += h
    for yy in range(0, 512, 3):  # flatweave texture
        s.append(f'<line x1="0" y1="{yy}" x2="512" y2="{yy}" stroke="#000" stroke-width="0.5" opacity="0.05"/>')
    # a few worn/faded patches
    rng = random.Random(3)
    for _ in range(5):
        cx, cy = rng.randint(60, 450), rng.randint(60, 450)
        s.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rng.randint(20,44)}" ry="{rng.randint(12,22)}" fill="#8a7a5a" opacity="0.06"/>')
    s.append(FOOT)
    return "".join(s)


# -------------------------------------------------------- 4. dhurrie diamond
def dhurrie_diamond():
    cell = """<pattern id="dm" width="128" height="128" patternUnits="userSpaceOnUse">
      <rect width="128" height="128" fill="#e8e2d0"/>
      <path d="M64 8 L120 64 L64 120 L8 64 Z" fill="none" stroke="#33527a" stroke-width="5"/>
      <path d="M64 34 L94 64 L64 94 L34 64 Z" fill="#8a3a34"/>
      <circle cx="64" cy="64" r="9" fill="#d9a521"/>
      <path d="M0 64 L20 64 M108 64 L128 64 M64 0 L64 20 M64 108 L64 128" stroke="#33527a" stroke-width="4"/>
      <line x1="0" y1="0" x2="128" y2="0" stroke="#000" stroke-width="0.5" opacity="0.05"/>
    </pattern>"""
    s = [HEAD, f"<defs>{cell}</defs>", '<rect width="512" height="512" fill="url(#dm)"/>']
    rng = random.Random(5)
    for _ in range(4):
        s.append(f'<ellipse cx="{rng.randint(70,440)}" cy="{rng.randint(70,440)}" rx="{rng.randint(24,40)}" ry="{rng.randint(14,22)}" fill="#8a7a5a" opacity="0.06"/>')
    s.append(FOOT)
    return "".join(s)


# --------------------------------------------------------- 5. charpai weave
def charpai_weave():
    s = [HEAD, '<rect width="512" height="512" fill="#c4a87c"/>']
    # subtle fiber noise
    rng = random.Random(21)
    for _ in range(220):
        s.append(wrap_dot(rng.randint(0, 511), rng.randint(0, 511), rng.uniform(0.6, 1.6),
                          rng.choice(["#b09268", "#d4bc90"]), 0.5))
    # family A: +45 deg red ropes (drawn first = under)
    for k in range(-8, 9):
        off = k * 64
        s.append(f'<line x1="{off-40}" y1="-40" x2="{off+552}" y2="552" stroke="#8f2b20" stroke-width="12"/>')
        s.append(f'<line x1="{off-40}" y1="-40" x2="{off+552}" y2="552" stroke="#b0392e" stroke-width="9"/>')
    # family B: -45 deg blue ropes pass over (shadow line then rope)
    for k in range(-8, 9):
        off = k * 64 + 512
        s.append(f'<line x1="{off+40}" y1="-40" x2="{off-552+3}" y2="552" stroke="#000" stroke-width="13" opacity="0.18"/>')
        s.append(f'<line x1="{off+40}" y1="-40" x2="{off-552}" y2="552" stroke="#24466e" stroke-width="12"/>')
        s.append(f'<line x1="{off+40}" y1="-40" x2="{off-552}" y2="552" stroke="#2e5a8f" stroke-width="9"/>')
    s.append(FOOT)
    return "".join(s)


# ------------------------------------------------------- 6. tufted diamond
def tufted_diamond():
    s = [HEAD, '<rect width="512" height="512" fill="#ddd2c2"/>']
    # soft per-cell shading (4 triangles) + diamond creases
    for cy in range(4):
        for cx in range(4):
            x0, y0 = cx * 128, cy * 128
            s.append(f'<path d="M{x0} {y0+64} L{x0+64} {y0} L{x0+128} {y0+64} L{x0+64} {y0+128} Z" fill="#000" opacity="0.045"/>')
            s.append(f'<path d="M{x0+64} {y0+22} L{x0+106} {y0+64} L{x0+64} {y0+106} L{x0+22} {y0+64} Z" fill="#fff" opacity="0.05"/>')
            s.append(f'<path d="M{x0} {y0+64} L{x0+64} {y0} L{x0+128} {y0+64} L{x0+64} {y0+128} Z" fill="none" stroke="#b6a894" stroke-width="3.5"/>')
    # buttons at lattice intersections
    for gy in range(5):
        for gx in range(5):
            bx, by = gx * 128, gy * 128
            s.append(f'<circle cx="{bx}" cy="{by}" r="11" fill="#c3b5a2"/>')
            s.append(f'<circle cx="{bx}" cy="{by}" r="11" fill="none" stroke="#9c8c74" stroke-width="2.5"/>')
            s.append(f'<circle cx="{bx-3}" cy="{by-3}" r="3" fill="#eee6d8" opacity="0.8"/>')
    s.append(FOOT)
    return "".join(s)


# ------------------------------------------------------------- 7. formica
def formica():
    s = [HEAD, '<rect width="512" height="512" fill="#d8d0bf"/>']
    rng = random.Random(33)
    cols = ["#3a2e22", "#6b5236", "#8a7a62", "#2a2a2a", "#a58f6f", "#52412e"]
    for _ in range(900):
        s.append(wrap_dot(rng.randint(0, 511), rng.randint(0, 511),
                          rng.uniform(0.8, 2.6), rng.choice(cols), rng.uniform(0.5, 0.95)))
    for _ in range(7):  # hairline scratches
        x, y = rng.randint(0, 511), rng.randint(0, 511)
        dx, dy = rng.randint(-40, 40), rng.randint(-8, 8)
        s.append(f'<line x1="{x}" y1="{y}" x2="{x+dx}" y2="{y+dy}" stroke="#fff" stroke-width="1" opacity="0.25"/>')
    s.append(FOOT)
    return "".join(s)


# --------------------------------------------------------- 8. jaipur carpet
def carpet_jaipur():
    s = [HEAD]
    # field
    s.append(f'<rect width="512" height="512" fill="#7a2e2e"/>')
    # borders
    s.append(f'<rect x="14" y="14" width="484" height="484" fill="none" stroke="{INDIGO}" stroke-width="10"/>')
    s.append(f'<rect x="30" y="30" width="452" height="452" fill="none" stroke="{CREAM}" stroke-width="4"/>')
    s.append(f'<rect x="44" y="44" width="424" height="424" fill="none" stroke="{MADDER}" stroke-width="8"/>')
    s.append(f'<rect x="58" y="58" width="396" height="396" fill="none" stroke="{CREAM}" stroke-width="2"/>')
    # guard dots on the indigo band
    for t in range(14, 500, 36):
        for (dx, dy) in [(t, 19), (t, 493), (19, t), (493, t)]:
            s.append(f'<circle cx="{dx}" cy="{dy}" r="3.2" fill="{CREAM}"/>')
    # center medallion (stepped octagon)
    cx, cy = 256, 256
    s.append(f'<circle cx="{cx}" cy="{cy}" r="108" fill="none" stroke="{CREAM}" stroke-width="5"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="96" fill="{INDIGO}"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="96" fill="none" stroke="{MARIGOLD}" stroke-width="4"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="60" fill="{MARIGOLD}" opacity="0.92"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="{CREAM}"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="16" fill="{MADDER}"/>')
    for a in range(0, 360, 45):  # petals around medallion
        px, py = cx + 122 * math.cos(math.radians(a)), cy + 122 * math.sin(math.radians(a))
        s.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="9" fill="{MARIGOLD}"/>')
        s.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="4" fill="{CREAM}"/>')
    # corner quarter-fans
    for (qx, qy) in [(74, 74), (438, 74), (74, 438), (438, 438)]:
        s.append(f'<circle cx="{qx}" cy="{qy}" r="26" fill="{INDIGO}"/>')
        s.append(f'<circle cx="{qx}" cy="{qy}" r="26" fill="none" stroke="{CREAM}" stroke-width="3"/>')
        s.append(f'<circle cx="{qx}" cy="{qy}" r="12" fill="{MARIGOLD}"/>')
    # scattered gul motifs in field (seeded, interior)
    rng = random.Random(17)
    for _ in range(8):
        gx = rng.randint(110, 400)
        gy = rng.randint(110, 400)
        if abs(gx - 256) < 150 and abs(gy - 256) < 150:
            continue
        s.append(f'<g transform="translate({gx} {gy}) rotate(22.5)">')
        s.append('<rect x="-14" y="-14" width="28" height="28" fill="none" stroke="#e8e2d0" stroke-width="3"/>')
        s.append('<rect x="-7" y="-7" width="14" height="14" fill="#d9a521"/>')
        s.append('</g>')
    # worn patch
    s.append('<ellipse cx="180" cy="330" rx="38" ry="24" fill="#5a2020" opacity="0.35"/>')
    s.append(FOOT)
    return "".join(s)


FILES = {
    "mattress_tick_a.svg": mattress_tick,
    "book_rows_a.svg": book_rows,
    "dhurrie_stripe_a.svg": dhurrie_stripe,
    "dhurrie_diamond_a.svg": dhurrie_diamond,
    "charpai_weave_a.svg": charpai_weave,
    "tufted_diamond_a.svg": tufted_diamond,
    "formica_a.svg": formica,
    "carpet_jaipur_a.svg": carpet_jaipur,
}

if __name__ == "__main__":
    for name, fn in FILES.items():
        p = OUT / name
        p.write_text(fn(), encoding="utf-8")
        print(f"wrote {p.name} ({len(fn())} bytes)")
