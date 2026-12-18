#!/usr/bin/env python3
"""
Part 5 W23 — Pass 3 Bespoke Jaipur Architectural Texture Generator.
Creates 6 crisp 128x128 RGB textures in public/assets/objects/tex/handmade_p5w23/
"""
import math, random
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
TEX_DIR = ROOT / "public/assets/objects/tex/handmade_p5w23"
TEX_DIR.mkdir(parents=True, exist_ok=True)


def clamp(v):
    return max(0, min(255, int(v)))


def gen_plaster_ornate():
    """Tintable Jaipur lime-plaster with weathered grain and white chuna top/bottom arch trim."""
    rng = random.Random(2301)
    im = Image.new("RGB", (128, 128))
    px = im.load()
    for y in range(128):
        for x in range(128):
            # Subtle warm stucco grain + vertical monsoon streak
            n1 = math.sin(x * 0.19) * math.cos(y * 0.17) * 7
            n2 = math.sin((x + y) * 0.43) * 4
            grain = rng.randint(-6, 6)
            streak = -6 if (y > 96 and (x % 17 in (0, 1))) else 0
            base = 228 + n1 + n2 + grain + streak
            # White chuna Rajasthani decorative border band near top & bottom
            if y in (4, 5, 11, 12, 118, 119):
                base = 250
            elif 6 <= y <= 10:
                # Scalloped chuna merlon motif
                wave = (x % 16)
                if 4 <= wave <= 12 and y <= 8:
                    base = 248
            # Subtle horizontal masonry course joint
            if y % 32 == 0:
                base -= 12
            px[x, y] = (clamp(base), clamp(base - 4), clamp(base - 9))
    im.save(TEX_DIR / "jaipur_plaster_ornate_a.png", "PNG")


def gen_sandstone_jali():
    """Carved Dholpur sandstone courses with geometric Jaipur jali accent band."""
    rng = random.Random(2302)
    im = Image.new("RGB", (128, 128))
    px = im.load()
    for y in range(128):
        for x in range(128):
            band = math.sin(y * 0.25) * 8 + math.cos(x * 0.15) * 4
            grain = rng.randint(-7, 7)
            r = 216 + band + grain
            g = 178 + band * 0.8 + grain
            b = 148 + band * 0.6 + grain
            # Ashlar stone block joints
            row = y // 16
            offset = (row % 2) * 16
            if y % 16 == 0 or (x + offset) % 32 == 0:
                r -= 28; g -= 26; b -= 24
            # Carved diamond jali band in middle third
            if 48 <= y <= 80:
                dx = abs((x % 16) - 8)
                dy = abs(((y - 48) % 16) - 8)
                if dx + dy <= 4:
                    r -= 55; g -= 48; b -= 42
                elif dx + dy == 5:
                    r += 18; g += 15; b += 12
            px[x, y] = (clamp(r), clamp(g), clamp(b))
    im.save(TEX_DIR / "jaipur_sandstone_jali_a.png", "PNG")


def gen_awning_festive():
    """Vivid Jaipur bazaar striped cloth awning (marigold, crimson, cream) with fabric fold shading."""
    rng = random.Random(2303)
    im = Image.new("RGB", (128, 128))
    px = im.load()
    stripes = [
        (206, 48, 42),   # Jaipur crimson
        (244, 234, 212), # chuna cream
        (236, 154, 34),  # marigold saffron
        (244, 234, 212), # chuna cream
    ]
    for y in range(128):
        for x in range(128):
            si = (x // 16) % len(stripes)
            r, g, b = stripes[si]
            # Cloth sag shading & weave texture
            fold = math.sin((x % 16) / 16.0 * math.pi) * 14 - 7
            weave = ((x + y) % 2) * 4 - 2 + rng.randint(-3, 3)
            # Scalloped valance dark fringe at bottom
            if y > 114:
                r *= 0.72; g *= 0.72; b *= 0.72
            px[x, y] = (clamp(r + fold + weave), clamp(g + fold + weave), clamp(b + fold + weave))
    im.save(TEX_DIR / "jaipur_awning_festive_a.png", "PNG")


def gen_sign_bazaar():
    """High-contrast backlit Jaipur bazaar signboard (indigo, crimson, marigold gold)."""
    im = Image.new("RGB", (128, 128), (22, 46, 86))
    draw = ImageDraw.Draw(im)
    # Outer marigold gold frame
    draw.rectangle([2, 2, 125, 125], outline=(246, 198, 66), width=4)
    # Top crimson header ribbon
    draw.rectangle([8, 8, 119, 36], fill=(184, 38, 42))
    # Stylized bright cream Hindi/Devanagari top shirorekha + glyph bars
    draw.rectangle([16, 16, 111, 19], fill=(255, 242, 198))
    for x in range(18, 108, 9):
        draw.rectangle([x, 19, x + 5, 30], fill=(255, 238, 186))
    # Main luminous center title block
    draw.rectangle([12, 44, 115, 86], fill=(252, 244, 220))
    for x in range(18, 110, 11):
        draw.rectangle([x, 52, x + 7, 78], fill=(176, 32, 38))
    # Bottom teal sub-banner
    draw.rectangle([8, 94, 119, 119], fill=(28, 112, 116))
    for x in range(16, 110, 8):
        draw.rectangle([x, 102, x + 5, 111], fill=(255, 224, 128))
    im.save(TEX_DIR / "jaipur_sign_bazaar_a.png", "PNG")


def gen_sign_station():
    """Authentic Indian Railways golden-yellow & deep navy station board."""
    im = Image.new("RGB", (128, 128), (242, 192, 44))
    draw = ImageDraw.Draw(im)
    # Deep railway navy border
    draw.rectangle([2, 2, 125, 125], outline=(20, 34, 62), width=6)
    draw.rectangle([10, 10, 117, 117], outline=(168, 42, 38), width=2)
    # Top Hindi Devanagari title bar
    draw.rectangle([22, 24, 105, 28], fill=(20, 34, 62))
    for x in range(24, 102, 8):
        draw.rectangle([x, 28, x + 4, 46], fill=(20, 34, 62))
    # Center bold English title bar
    for x in range(18, 110, 9):
        draw.rectangle([x, 58, x + 6, 84], fill=(20, 34, 62))
    # Bottom NWR red-crimson stripe
    draw.rectangle([16, 98, 111, 108], fill=(168, 42, 38))
    im.save(TEX_DIR / "jaipur_sign_station_a.png", "PNG")


def gen_shutter_painted():
    """Corrugated Indian rolling shop shutter with weathered horizontal slats & central lock."""
    rng = random.Random(2306)
    im = Image.new("RGB", (128, 128))
    px = im.load()
    for y in range(128):
        slat = math.sin((y % 8) / 8.0 * math.pi * 2.0) * 22
        for x in range(128):
            g = rng.randint(-5, 5)
            # Vertical side guide channels
            if x < 6 or x > 121:
                v = 115 + g
            elif 58 <= x <= 70 and 92 <= y <= 112:
                # Central padlock handle recess
                v = 85 + g
            else:
                v = 178 + slat + g
            # Bottom rust dust band
            rust = max(0, (y - 108) * 1.4)
            px[x, y] = (clamp(v + rust * 0.6), clamp(v - rust * 0.2), clamp(v - rust * 0.6))
    im.save(TEX_DIR / "jaipur_shutter_painted_a.png", "PNG")


def main():
    gen_plaster_ornate()
    gen_sandstone_jali()
    gen_awning_festive()
    gen_sign_bazaar()
    gen_sign_station()
    gen_shutter_painted()
    print(f"Generated 6 bespoke 128x128 Jaipur textures in {TEX_DIR}")


if __name__ == "__main__":
    main()
