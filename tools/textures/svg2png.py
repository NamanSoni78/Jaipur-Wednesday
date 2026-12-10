#!/usr/bin/env python3
"""svg2png.py — rasterize hand-written SVGs into small object textures.

Rasterizes at a supersampled size (default 4x the final), then downscales
with Lanczos for crisp antialiasing, and saves a power-of-2 PNG under
public/assets/objects/tex/{category}/{name}.png.

Single file:
    python3 tools/textures/svg2png.py --svg tools/textures/examples/jaali_lattice_cutout.svg \
        --out windows/jaali_lattice_cutout --final 64

Batch over a directory (out id = file stem):
    python3 tools/textures/svg2png.py --batch --dir svgdir/ --out-category signage --final 64

Alpha: by default, textures whose name ends in _cutout keep their alpha
channel; everything else is flattened onto white. --keep-alpha overrides.

Library use:
    from svg2png import rasterize
    rasterize("src.svg", "windows/jaali_a", final=64)
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
import resize as resize_mod  # noqa: E402

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("error: Pillow is required (pip install Pillow)")

SUPERSCALE = 4  # rasterize at 4x the final size, then downscale


def _ensure_cairosvg():
    """Import cairosvg; if missing, try to pip-install it once."""
    try:
        import cairosvg  # noqa: F401
        return cairosvg
    except ImportError:
        pass
    print("note: cairosvg not found, attempting 'pip install cairosvg --quiet' ...")
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "cairosvg", "--quiet"],
            check=True, timeout=180,
        )
    except (subprocess.SubprocessError, OSError) as exc:
        sys.exit(
            "error: cairosvg is required but could not be installed "
            f"({exc}).\nInstall it manually:  pip install cairosvg"
        )
    try:
        import cairosvg  # noqa: F401
        return cairosvg
    except ImportError:
        sys.exit(
            "error: cairosvg is required for SVG rasterization.\n"
            "Install it manually:  pip install cairosvg"
        )


def _final_size_arg(value: str) -> int:
    try:
        size = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"final size must be an integer, got {value!r}")
    if not config.final_size_ok(size):
        raise argparse.ArgumentTypeError(
            f"final size must be one of {list(config.ALLOWED_FINAL_SIZES)}, got {size}")
    return size


_VIEWBOX_RE = re.compile(
    rb'<svg\b[^>]*?\bviewBox\s*=\s*["\']\s*([-\d.]+)[\s,]+([-\d.]+)'
    rb'[\s,]+([-\d.]+)[\s,]+([-\d.]+)', re.IGNORECASE | re.DOTALL)
_WH_RE = re.compile(
    rb'<svg\b[^>]*?\b(?:width|height)\s*=\s*["\']\s*([\d.]+)', re.IGNORECASE | re.DOTALL)


def _svg_aspect(svg_path: Path) -> float:
    """Aspect ratio (w/h) of an SVG from its viewBox or width/height attrs."""
    data = svg_path.read_bytes()
    vb = _VIEWBOX_RE.search(data)
    if vb:
        _, _, w, h = (float(g) for g in vb.groups())
        if w > 0 and h > 0:
            return w / h
    wh = _WH_RE.findall(data[:4096])
    if len(wh) >= 2:  # first two matches = width, height of the root svg
        w, h = float(wh[0]), float(wh[1])
        if w > 0 and h > 0:
            return w / h
    return 1.0


def rasterize(
    svg: str | Path,
    out_id: str,
    final: int = 64,
    *,
    ss: int = SUPERSCALE,
    keep_alpha: bool | None = None,
) -> Path:
    """Rasterize an SVG to a final power-of-2 PNG. Returns the output path.

    - renders at ss x final pixels with cairosvg (default ss=4)
    - non-square SVGs are rendered proportionally and center-cropped to a
      square before the downscale (same 'tile' fit as resize.py)
    - keep_alpha=None: auto (True iff the texture name ends in _cutout)
    """
    if not config.final_size_ok(final):
        raise resize_mod.ResizeError(
            f"final size must be one of {list(config.ALLOWED_FINAL_SIZES)}, got {final}")
    if ss < 2:
        raise resize_mod.ResizeError("supersample factor must be >= 2")
    svg_path = Path(svg)
    if not svg_path.is_file():
        raise resize_mod.ResizeError(f"SVG not found: {svg_path}")

    cairosvg = _ensure_cairosvg()
    if keep_alpha is None:
        category, name = config.parse_out_id(out_id)
        keep_alpha = config.QA_CUTOUT_SUFFIX in name

    aspect = _svg_aspect(svg_path)
    target = final * ss
    if aspect >= 1.0:  # wider than tall: fix width, height follows
        png = cairosvg.svg2png(url=str(svg_path), output_width=target)
    else:              # taller than wide: fix height, width follows
        png = cairosvg.svg2png(url=str(svg_path), output_height=target)
    if not png:
        raise resize_mod.ResizeError(f"cairosvg produced no output for {svg_path}")

    import io
    img = Image.open(io.BytesIO(png))
    img.load()

    tmp = resize_mod.center_crop_square(img)          # square crop
    tmp = tmp.resize((final, final), Image.LANCZOS)  # crisp downscale
    if keep_alpha:
        tmp = tmp.convert("RGBA")
    else:
        tmp = resize_mod.flatten_alpha(tmp)

    out_path = config.tex_path(out_id)
    tmp.save(out_path, "PNG")
    return out_path


def _run_batch(args: argparse.Namespace) -> int:
    src_dir = Path(args.dir)
    if not src_dir.is_dir():
        print(f"error: --dir is not a directory: {src_dir}", file=sys.stderr)
        return 2
    if not args.out_category:
        print("error: batch mode needs --out-category", file=sys.stderr)
        return 2
    files = sorted(p for p in src_dir.iterdir()
                   if p.is_file() and p.suffix.lower() == ".svg")
    if not files:
        print(f"error: no .svg files found in {src_dir}", file=sys.stderr)
        return 2
    ok = failed = skipped = 0
    total = len(files)
    for i, f in enumerate(files, 1):
        out_id = f"{args.out_category}/{f.stem}"
        if config.tex_path(out_id).exists():
            skipped += 1
            print(f"[{i}/{total}] {out_id} skipped (final already exists)")
            continue
        try:
            dest = rasterize(f, out_id, final=args.final, ss=args.ss,
                             keep_alpha=args.keep_alpha)
            ok += 1
            print(f"[{i}/{total}] {out_id} -> {dest} ({args.final}px)")
        except (resize_mod.ResizeError, ValueError) as exc:
            failed += 1
            print(f"[{i}/{total}] {out_id} FAILED: {exc}", file=sys.stderr)
    print(f"Batch summary: {ok} ok, {skipped} skipped, {failed} failed")
    return 1 if (failed and ok == 0 and skipped == 0) else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="svg2png.py",
        description=(
            "Rasterize an SVG into a small power-of-2 object texture "
            "(16/32/64/128 px): renders at 4x with cairosvg, then Lanczos "
            "downscale for crisp antialiasing. Writes "
            "public/assets/objects/tex/{category}/{name}.png"
        ),
        epilog=(
            "examples:\n"
            "  python3 tools/textures/svg2png.py \\\n"
            "      --svg tools/textures/examples/jaali_lattice_cutout.svg \\\n"
            "      --out windows/jaali_lattice_cutout --final 64\n\n"
            "  python3 tools/textures/svg2png.py --batch --dir svg/ --out-category signage\n\n"
            "  npm run tex:svg -- --svg road.svg --out roads/zebra_a --final 32"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--svg", metavar="SRC",
                      help="single SVG file to rasterize")
    mode.add_argument("--batch", action="store_true",
                      help="batch mode: rasterize every .svg in --dir")
    parser.add_argument("--dir", metavar="SVGDIR",
                        help="batch mode: directory of .svg files")
    parser.add_argument("--out", metavar="ID",
                        help="texture id 'category/name' (single mode)")
    parser.add_argument("--out-category", metavar="CAT",
                        help="category for batch mode (out id = file stem)")
    parser.add_argument("--final", type=_final_size_arg, default=64,
                        help="final size: 16, 32, 64 or 128 (default: 64)")
    parser.add_argument("--ss", type=int, default=SUPERSCALE, metavar="N",
                        help="supersample factor, raster at N x final "
                             f"(default: {SUPERSCALE})")
    parser.add_argument("--keep-alpha", dest="keep_alpha", action="store_true",
                        default=None,
                        help="force keeping alpha (default: automatic — kept "
                             "iff the texture name ends in _cutout)")
    args = parser.parse_args(argv)

    if args.batch:
        return _run_batch(args)

    if not args.svg:
        parser.error("--svg is required in single mode")
    if not args.out:
        parser.error("--out is required in single mode")
    try:
        out_path = rasterize(args.svg, args.out, final=args.final, ss=args.ss,
                             keep_alpha=args.keep_alpha)
    except (resize_mod.ResizeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {out_path} ({args.final}x{args.final}px)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
