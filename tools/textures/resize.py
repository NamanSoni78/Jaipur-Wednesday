#!/usr/bin/env python3
"""resize.py — downscale raw images to final power-of-2 object textures.

Pipeline: load -> (fit) -> Lanczos downscale -> gentle unsharp -> save PNG
under public/assets/objects/tex/{category}/{name}.png

Single file:
    python3 tools/textures/resize.py --in raw.png --out doors/teak_panel_a --final 64

Batch over a directory (out id = file stem):
    python3 tools/textures/resize.py --dir rawdir/ --final 32 --out-category doors

Library:
    from resize import finalize
    finalize("raw.png", "doors/teak_panel_a", final=64)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

try:
    from PIL import Image, ImageFilter, ImageOps
except ImportError:  # pragma: no cover
    sys.exit("error: Pillow is required (pip install Pillow)")


# Gentle sharpening after a big downscale: subtle, do not crank up.
UNSHARP_RADIUS = 1.0
UNSHARP_PERCENT = 60
UNSHARP_THRESHOLD = 2


class ResizeError(Exception):
    """Raised for any invalid resize input."""


def _final_size_arg(value: str) -> int:
    try:
        size = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"final size must be an integer, got {value!r}")
    if not config.final_size_ok(size):
        raise argparse.ArgumentTypeError(
            f"final size must be one of {list(config.ALLOWED_FINAL_SIZES)}, got {size}"
        )
    return size


def center_crop_square(img: Image.Image) -> Image.Image:
    """Center-crop to a square (the largest inscribed square)."""
    w, h = img.size
    if w == h:
        return img
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    return img.crop((left, top, left + side, top + side))


def flatten_alpha(img: Image.Image, background=(255, 255, 255)) -> Image.Image:
    """Composite alpha onto white and return RGB."""
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        base = Image.new("RGB", rgba.size, background)
        base.paste(rgba, mask=rgba.getchannel("A"))
        return base
    return img.convert("RGB")


def downscale(img: Image.Image, final: int, fit: str = "tile") -> Image.Image:
    """Fit + Lanczos-downscale an image to final x final. No file I/O."""
    if fit == "tile":
        img = center_crop_square(img)
    elif fit == "stretch":
        pass  # resize maps both axes independently
    else:
        raise ResizeError(f"unknown fit mode {fit!r} (use 'tile' or 'stretch')")
    if img.size[0] < final or img.size[1] < final:
        raise ResizeError(
            f"input {img.size[0]}x{img.size[1]} is smaller than the requested "
            f"final size {final}px (upscaling is not allowed)"
        )
    if img.size == (final, final):
        return img
    return img.resize((final, final), Image.LANCZOS)


def finalize(
    src: str | Path,
    out_id: str,
    final: int = 64,
    fit: str = "tile",
    keep_alpha: bool = False,
) -> Path:
    """Full finalize step. Returns the written PNG path.

    - enforces power-of-2 final size
    - fit='tile'  : center-crop to square before downscale (default, use for tiles)
      fit='stretch': map the whole image onto final x final
    - keep_alpha=False flattens any alpha onto white (default; alpha belongs
      only on *_cutout textures)
    - applies a gentle unsharp mask only when an actual downscale happened
    """
    if not config.final_size_ok(final):
        raise ResizeError(
            f"final size must be one of {list(config.ALLOWED_FINAL_SIZES)}, got {final}"
        )
    src_path = Path(src)
    if not src_path.is_file():
        raise ResizeError(f"input image not found: {src_path}")

    img = Image.open(src_path)
    img = ImageOps.exif_transpose(img)  # honor rotation metadata, if any

    downscaled = downscale(img, final, fit)

    if "A" in downscaled.getbands() or downscaled.mode == "P":
        if keep_alpha:
            result = downscaled.convert("RGBA")
        else:
            result = flatten_alpha(downscaled)
    else:
        result = downscaled.convert("RGB")

    # Sharpen only when we actually shrank the image.
    if img.size[0] > final or img.size[1] > final:
        result = result.filter(
            ImageFilter.UnsharpMask(
                radius=UNSHARP_RADIUS, percent=UNSHARP_PERCENT, threshold=UNSHARP_THRESHOLD
            )
        )

    out_path = config.tex_path(out_id)
    result.save(out_path, "PNG")
    return out_path


def _run_batch(args: argparse.Namespace) -> int:
    src_dir = Path(args.dir)
    if not src_dir.is_dir():
        print(f"error: --dir is not a directory: {src_dir}", file=sys.stderr)
        return 2
    if not args.out_category:
        print("error: batch mode needs --out-category", file=sys.stderr)
        return 2
    files = sorted(
        p for p in src_dir.iterdir()
        if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
    )
    if not files:
        print(f"error: no images found in {src_dir}", file=sys.stderr)
        return 2
    ok = failed = skipped = 0
    total = len(files)
    for i, f in enumerate(files, 1):
        out_id = f"{args.out_category}/{f.stem}"
        dest = config.tex_path(out_id)
        if dest.exists():
            skipped += 1
            print(f"[{i}/{total}] {out_id} skipped (final already exists)")
            continue
        try:
            dest = finalize(f, out_id, final=args.final, fit=args.fit,
                            keep_alpha=args.keep_alpha)
            ok += 1
            print(f"[{i}/{total}] {out_id} -> {dest} ({args.final}px)")
        except (ResizeError, ValueError) as exc:
            failed += 1
            print(f"[{i}/{total}] {out_id} FAILED: {exc}", file=sys.stderr)
    print(f"Batch summary: {ok} ok, {skipped} skipped, {failed} failed")
    if failed and ok == 0 and skipped == 0:
        return 1
    return 0 if failed == 0 else (0 if ok else 1)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="resize.py",
        description=(
            "Downscale a raw image to a final power-of-2 object texture "
            "(16/32/64/128 px) with Lanczos + gentle unsharp. "
            "Writes public/assets/objects/tex/{category}/{name}.png"
        ),
        epilog=(
            "examples:\n"
            "  python3 tools/textures/resize.py --in raw.png --out doors/teak_panel_a --final 64\n"
            "  python3 tools/textures/resize.py --dir .cache/raw/doors/ --final 32 --out-category doors\n"
            "  npm run tex:resize -- --in raw.png --out roads/asphalt_a --final 32 --fit stretch"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--in", dest="input", metavar="RAW",
                      help="single raw image to finalize (png/jpg/webp)")
    mode.add_argument("--dir", metavar="RAWDIR",
                      help="batch: process every image in this directory")
    parser.add_argument("--out", metavar="ID",
                        help="texture id 'category/name' (single mode)")
    parser.add_argument("--out-category", metavar="CAT",
                        help="category for batch mode (out id = file stem)")
    parser.add_argument("--final", type=_final_size_arg, default=64,
                        help="final size: 16, 32, 64 or 128 (default: 64)")
    parser.add_argument("--fit", choices=("tile", "stretch"), default="tile",
                        help="tile = center-crop to square before downscale "
                             "(default); stretch = map whole image onto final")
    parser.add_argument("--keep-alpha", action="store_true",
                        help="keep an alpha channel instead of flattening onto "
                             "white (only for *_cutout textures)")
    args = parser.parse_args(argv)

    if args.dir:
        return _run_batch(args)

    if not args.input:
        parser.error("--in is required in single mode")
    if not args.out:
        parser.error("--out is required in single mode")
    try:
        out_path = finalize(args.input, args.out, final=args.final,
                            fit=args.fit, keep_alpha=args.keep_alpha)
    except (ResizeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {out_path} ({args.final}x{args.final}px, fit={args.fit})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
