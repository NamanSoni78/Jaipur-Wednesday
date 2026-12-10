#!/usr/bin/env python3
"""contact_sheet.py — tile screenshots into one contact sheet for visual review."""
import sys
from pathlib import Path
from PIL import Image

SHOTS = Path(__file__).resolve().parent / "shots"
cols = 4
thumb_w, thumb_h = 480, 365


def main(prefix=""):
    files = sorted(SHOTS.glob(f"{prefix}*.jpg"))
    files = [f for f in files if not f.name.startswith("sheet")]
    if not files:
        print("no shots found")
        return
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * thumb_h), "#202020")
    for i, f in enumerate(files):
        im = Image.open(f)
        im.thumbnail((thumb_w, thumb_h - 18))
        x = (i % cols) * thumb_w
        y = (i // cols) * thumb_h
        sheet.paste(im, (x + (thumb_w - im.width) // 2, y + 18))
        # label
        from PIL import ImageDraw
        d = ImageDraw.Draw(sheet)
        d.text((x + 6, y + 3), f.name.replace(prefix, ""), fill="#ffd166")
    out = SHOTS / f"sheet{prefix.rstrip('x') or '_all'}.jpg"
    sheet.save(out, quality=80)
    print(f"{len(files)} shots -> {out} ({sheet.size[0]}x{sheet.size[1]})")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
