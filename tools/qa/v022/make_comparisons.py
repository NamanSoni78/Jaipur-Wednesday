#!/usr/bin/env python3
"""Generate side-by-side 1280x800-per-panel BEFORE (V0.22) vs AFTER (V0.23 Fidelity Pass) sheets."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BEFORE_DIR = Path("research/qa/plan6/before_v022")
AFTER_DIRS = [Path("tools/qa/ledger-v022/frames"), Path("research/qa/plan6/iter2_test")]
OUT_DIR = Path("research/qa/plan6/before_after")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_font(size: int):
    for p in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def fmt_meta(j: dict) -> str:
    m = j.get("metrics", {})
    return (
        f"L10={m.get('l10')} L50={m.get('l50')} L90={m.get('l90')} | "
        f"dark={m.get('darkPct')}% warmRG={m.get('warmthRG')} | "
        f"draws={j.get('drawCalls')} tris={j.get('triangles')}"
    )


def main():
    font_h = load_font(22)
    font_s = load_font(16)
    created = 0
    for before_png in sorted(BEFORE_DIR.glob("*.png")):
        stem = before_png.stem
        after_png = None
        for d in AFTER_DIRS:
            cand = d / f"{stem}.png"
            if cand.exists():
                after_png = cand
                break
        if not after_png:
            continue
        b_img = Image.open(before_png).convert("RGB")
        a_img = Image.open(after_png).convert("RGB")
        assert b_img.size == (1280, 800) and a_img.size == (1280, 800), (
            f"Expected 1280x800, got {b_img.size} / {a_img.size}"
        )
        b_meta = json.loads(before_png.with_suffix(".json").read_text())
        a_meta = json.loads(after_png.with_suffix(".json").read_text())

        bar = 64
        gap = 8
        sheet = Image.new("RGB", (1280 * 2 + gap, 800 + bar), (18, 18, 22))
        sheet.paste(b_img, (0, bar))
        sheet.paste(a_img, (1280 + gap, bar))

        draw = ImageDraw.Draw(sheet)
        loc = b_meta.get("locationLabel", b_meta.get("location"))
        slot = b_meta.get("slot", "").upper()
        draw.text((16, 8), f"BEFORE — V0.22 main ({loc} | {slot} | high 1280x800)", fill=(255, 145, 130), font=font_h)
        draw.text((16, 38), fmt_meta(b_meta), fill=(210, 210, 220), font=font_s)

        draw.text((1280 + gap + 16, 8), f"AFTER — V0.23 Fidelity Pass ({loc} | {slot} | high 1280x800)", fill=(135, 240, 165), font=font_h)
        draw.text((1280 + gap + 16, 38), fmt_meta(a_meta), fill=(210, 210, 220), font=font_s)

        out_path = OUT_DIR / f"compare__{stem}.png"
        sheet.save(out_path, optimize=True)
        created += 1
        print(f"Wrote {out_path}")

    print(f"Generated {created} side-by-side before/after comparison sheets in {OUT_DIR}")


if __name__ == "__main__":
    main()
