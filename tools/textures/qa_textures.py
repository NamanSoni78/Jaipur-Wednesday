#!/usr/bin/env python3
"""qa_textures.py — QA gate for public/assets/objects/tex/**.

    python3 tools/textures/qa_textures.py [--category doors] [--fix-warn]

Checks per texture:
  size      each dimension must be a power of two in {16,32,64,128};
            128px is a warning (prefer 64 for most maps); 256px+ is an
            error unless --allow-large (then a warning)
  weight    file must be < 200 KB
  flatness  per-channel stddev; error when EVERY channel stddev < 4.0
            (catches failed/blank generations)
  alpha     a real alpha channel is allowed iff the name ends in _cutout
            (warn otherwise)
  naming    {category}/{name}.png must sit directly in a lowercase
            snake_case category folder (error on mismatch)

--fix-warn applies the safe fixes (downscale oversize to a power of two <=
128, flatten alpha on non-cutout files, re-optimize oversized files) and
re-scans. Exit code: 0 = clean or warnings only, 1 = errors remain, 2 = usage.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

try:
    from PIL import Image, ImageStat
except ImportError:  # pragma: no cover
    sys.exit("error: Pillow is required (pip install Pillow)")

ALLOWED = set(config.ALLOWED_FINAL_SIZES)


# ---------------------------------------------------------------------------
# ANSI helpers (auto-disabled when not a tty)
# ---------------------------------------------------------------------------

_TTY = sys.stdout.isatty()


def _c(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if _TTY else text


def green(t): return _c("32", t)


def yellow(t): return _c("33", t)


def red(t): return _c("31", t)


def bold(t): return _c("1", t)


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def _is_pow2(n: int) -> bool:
    return n > 0 and (n & (n - 1)) == 0


def has_real_alpha(img: Image.Image) -> bool:
    """True when the image carries a usable (non-fully-opaque) alpha channel."""
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        lo, hi = rgba.getchannel("A").getextrema()
        return lo != 255 or hi != 255
    return False


def channel_stddevs(img: Image.Image) -> dict[str, float]:
    rgba = img.convert("RGBA")
    stat = ImageStat.Stat(rgba)
    bands = rgba.getbands()
    return dict(zip(bands, (round(s, 1) for s in stat.stddev)))


def inspect_file(path: Path, allow_large: bool) -> tuple[list[str], list[str], dict]:
    """Return (errors, warnings, info) for one texture file."""
    errors: list[str] = []
    warnings: list[str] = []
    info: dict = {"px": "?", "kb": 0.0, "mode": "?", "std": "?", "alpha": "-"}

    try:
        img = Image.open(path)
        img.load()
    except Exception as exc:  # noqa: BLE001 — PIL raises many things
        return ([f"E-READ cannot open: {exc}"], warnings, info)

    w, h = img.size
    info["px"] = f"{w}x{h}"
    info["kb"] = path.stat().st_size / 1024
    info["mode"] = img.mode if not has_real_alpha(img) else f"{img.mode}+A"
    std = channel_stddevs(img)
    info["std"] = "/".join(f"{v:g}" for k, v in std.items() if k != "A")
    info["alpha"] = "yes" if has_real_alpha(img) else "-"

    # --- size checks ------------------------------------------------------
    bad_dims = [d for d in (w, h) if not _is_pow2(d) or d < 16]
    if bad_dims:
        errors.append(
            f"E-POW2 non-power-of-2 or <16px size {w}x{h} "
            f"(allowed: {sorted(ALLOWED)})"
        )
    elif max(w, h) > 128:
        if allow_large:
            warnings.append(f"W-HUGE {max(w, h)}px exceeds 128px (--allow-large)")
        else:
            errors.append(
                f"E-HUGE {max(w, h)}px exceeds 128px (use 64 for most maps; "
                "pass --allow-large only for atlas pages)"
            )
    elif max(w, h) == 128:
        warnings.append("W-128 128px is heavy for most maps — prefer 64")

    # --- weight -----------------------------------------------------------
    if path.stat().st_size >= config.QA_MAX_FILE_BYTES:
        errors.append(f"E-BIGFILE {path.stat().st_size // 1024}KB >= "
                      f"{config.QA_MAX_FILE_BYTES // 1024}KB")

    # --- flatness ----------------------------------------------------------
    std_all = [v for v in std.values()]
    if std_all and all(v < config.QA_FLAT_STDDEV for v in std_all):
        errors.append(
            f"E-FLAT all channels stddev < {config.QA_FLAT_STDDEV:g} "
            f"({', '.join(f'{k}:{v:g}' for k, v in std.items())}) — "
            "looks like a failed/blank generation"
        )

    # --- alpha iff _cutout --------------------------------------------------
    name = path.stem
    cutout = config.QA_CUTOUT_SUFFIX in name
    alpha = has_real_alpha(img)
    if cutout and not alpha:
        warnings.append(f"W-ALPHA name has {config.QA_CUTOUT_SUFFIX} but no "
                        "real alpha channel")
    elif alpha and not cutout:
        warnings.append(f"W-ALPHA alpha present but name lacks "
                        f"{config.QA_CUTOUT_SUFFIX}")

    # --- naming / nesting (only for well-formed paths) ----------------------
    parts = path.relative_to(config.TEX_ROOT).parts
    if len(parts) != 2 or path.suffix.lower() != ".png":
        if path.suffix.lower() != ".png":
            errors.append(f"E-TYPE non-png file in texture tree")
        else:
            errors.append(f"E-NEST must sit directly in one category folder "
                          f"(got {'/'.join(parts)})")
    else:
        category, fname = parts
        for part, kind in ((category, "category"), (name, "name")):
            if not config.SLUG_RE.match(part):
                errors.append(f"E-NAME invalid {kind} '{part}' "
                              "(lowercase snake_case)")

    return errors, warnings, info


# ---------------------------------------------------------------------------
# Safe fixes (--fix-warn)
# ---------------------------------------------------------------------------

def _pow2_floor(n: int) -> int:
    p = 1
    while p * 2 <= n:
        p *= 2
    return p


def try_fix(path: Path, errors: list[str], warnings: list[str]) -> str | None:
    """Apply safe fixes in place. Returns a description or None."""
    fixed: list[str] = []
    try:
        img = Image.open(path)
        img.load()
    except Exception:  # noqa: BLE001
        return None
    w, h = img.size

    # 1) resize to power-of-2 <= 128 (both for E-POW2 and E-HUGE/W-HUGE)
    if not _is_pow2(w) or not _is_pow2(h) or min(w, h) < 16 or max(w, h) > 128:
        tw = min(128, _pow2_floor(w))
        th = min(128, _pow2_floor(h))
        keep_alpha = has_real_alpha(img)
        src = img.resize((tw, th), Image.LANCZOS) if (tw, th) != (w, h) else img
        if keep_alpha:
            src = src.convert("RGBA")
        else:
            base = Image.new("RGB", src.size, (255, 255, 255))
            base.paste(src, mask=(src.getchannel("A")
                                  if src.mode in ("RGBA", "LA") else None))
            src = base
        src.save(path, "PNG")
        fixed.append(f"resized {w}x{h}->{tw}x{th}")
        w, h = tw, th

    # 2) flatten alpha on non-cutout textures
    if has_real_alpha(Image.open(path)) and config.QA_CUTOUT_SUFFIX not in path.stem:
        img2 = Image.open(path).convert("RGBA")
        base = Image.new("RGB", img2.size, (255, 255, 255))
        base.paste(img2, mask=img2.getchannel("A"))
        base.save(path, "PNG")
        fixed.append("flattened alpha (not a _cutout)")

    # 3) re-optimize oversized files
    if path.stat().st_size >= config.QA_MAX_FILE_BYTES:
        Image.open(path).save(path, "PNG", optimize=True)
        if path.stat().st_size >= config.QA_MAX_FILE_BYTES and not has_real_alpha(Image.open(path)):
            Image.open(path).convert("RGB").quantize(256).save(path, "PNG")
        fixed.append(f"recompressed to {path.stat().st_size // 1024}KB")

    return "; ".join(fixed) if fixed else None


# ---------------------------------------------------------------------------
# Scan
# ---------------------------------------------------------------------------

def scan(category: str | None = None, allow_large: bool = False,
         fix: bool = False, log=print) -> tuple[int, int, int]:
    """Scan the tex tree. Returns (files, error_count, warning_count)."""
    if not config.TEX_ROOT.is_dir():
        log(red(f"error: texture root not found: {config.TEX_ROOT}"))
        return 0, 1, 0

    paths = sorted(p for p in config.TEX_ROOT.rglob("*") if p.is_file())
    if category:
        paths = [p for p in paths
                 if p.relative_to(config.TEX_ROOT).parts[:1] == (category,)]
        if not paths:
            log(yellow(f"no files under {config.TEX_ROOT / category}"))
            return 0, 0, 0

    rows: list[tuple[str, list[str], list[str], dict]] = []
    for p in paths:
        rel = str(p.relative_to(config.TEX_ROOT))
        errors, warnings, info = inspect_file(p, allow_large)
        if fix and (errors or warnings):
            desc = try_fix(p, errors, warnings)
            if desc:
                log(f"  fixed {rel}: {desc}")
                errors, warnings, info = inspect_file(p, allow_large)
        rows.append((rel, errors, warnings, info))

    name_w = min(46, max((len(r[0]) for r in rows), default=20))
    header = (f"{'TEXTURE':<{name_w}} {'PX':>9} {'KB':>7} {'MODE':>6} "
              f"{'STD(RGBA)':>11} {'A':>3}  ISSUES")
    log(bold(header))
    log("-" * len(header))
    n_err = n_warn = 0
    for rel, errors, warnings, info in rows:
        issues = errors + warnings
        status = red("; ".join(issues)) if errors else (
            yellow("; ".join(warnings)) if warnings else green("ok"))
        n_err += len(errors)
        n_warn += len(warnings)
        log(f"{rel:<{name_w}} {info['px']:>9} {info['kb']:>7.1f} "
            f"{info['mode']:>6} {info['std']:>11} {info['alpha']:>3}  {status}")
    log("-" * len(header))
    verdict = (red(f"{n_err} error(s)") if n_err else green("0 errors"))
    log(f"Summary: {len(rows)} file(s), {verdict}, "
        f"{yellow(f'{n_warn} warning(s)') if n_warn else '0 warnings'}")
    return len(rows), n_err, n_warn


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="qa_textures.py",
        description=(
            "QA gate for object textures under public/assets/objects/tex/. "
            "Enforces power-of-2 sizes (16/32/64/128; 128 warns, 256+ errors), "
            "<200KB files, non-flat pixels (stddev), alpha iff *_cutout naming, "
            "and category/name snake_case layout. Non-zero exit on errors."
        ),
        epilog=(
            "examples:\n"
            "  python3 tools/textures/qa_textures.py\n"
            "  python3 tools/textures/qa_textures.py --category doors\n"
            "  python3 tools/textures/qa_textures.py --fix-warn\n"
            "  npm run tex:qa -- --category windows"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--category", help="only scan one category folder "
                        "(e.g. doors); structural errors are still checked")
    parser.add_argument("--fix-warn", action="store_true",
                        help="apply safe auto-fixes (downscale oversize to "
                             "<=128 power-of-2, flatten alpha on non-cutout, "
                             "recompress big files), then re-scan")
    parser.add_argument("--allow-large", action="store_true",
                        help="accept 256px+ textures (warning instead of "
                             "error; for atlas pages only)")
    args = parser.parse_args(argv)

    files, n_err, _ = scan(args.category, allow_large=args.allow_large,
                           fix=args.fix_warn)
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main())
