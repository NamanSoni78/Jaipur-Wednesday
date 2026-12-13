#!/usr/bin/env python3
"""
make_sheets.py — Build crisp 2x2 (or 4x2) inspection sheets from raw 1280x800 /objectlab renders,
cropping out the static left sidebar (x=296..1280) so the 3D viewport is large and clear.
"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw

def build_sheets(in_dir, out_dir, cols=2, rows=2, prefix="sheet"):
    in_dir = Path(in_dir)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    imgs = sorted(p for p in in_dir.glob("*.png") if not p.name.startswith("sheet"))
    per_sheet = cols * rows
    # Crop box: remove left sidebar (0..296)
    cw, ch = 984, 800
    tw, th = 720, 585
    sheets = []
    for idx in range(0, len(imgs), per_sheet):
        chunk = imgs[idx : idx + per_sheet]
        canvas = Image.new("RGB", (cols * tw, rows * th), (18, 18, 22))
        draw = ImageDraw.Draw(canvas)
        for i, p in enumerate(chunk):
            r, c = divmod(i, cols)
            im = Image.open(p).convert("RGB")
            if im.size == (1280, 800):
                im = im.crop((296, 0, 1280, 800))
            im = im.resize((tw, th), Image.Resampling.LANCZOS)
            canvas.paste(im, (c * tw, r * th))
            # Label banner
            draw.rectangle([c * tw, r * th, c * tw + tw, r * th + 24], fill=(10, 12, 16))
            draw.text((c * tw + 8, r * th + 6), p.name, fill=(255, 220, 120))
        s_path = out_dir / f"{prefix}_{idx // per_sheet + 1:02d}.png"
        canvas.save(s_path, optimize=True)
        sheets.append(str(s_path))
    print(f"Built {len(sheets)} sheets in {out_dir} from {len(imgs)} frames")
    return sheets

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--in-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--cols", type=int, default=2)
    ap.add_argument("--rows", type=int, default=2)
    ap.add_argument("--prefix", default="sheet")
    args = ap.parse_args()
    build_sheets(args.in_dir, args.out_dir, args.cols, args.rows, args.prefix)
