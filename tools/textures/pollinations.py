#!/usr/bin/env python3
"""pollinations.py — AI texture generation via the Pollinations API.

Single texture:
    python3 tools/textures/pollinations.py \
        --prompt "weathered teak wood door panel, flat texture map, ..." \
        --out doors/teak_panel_a --final-size 64 --seed 42

Batch (checkpointed, auto-paced):
    python3 tools/textures/pollinations.py --jobs jobs.json

Two-step pipeline: generate at >= 768 px -> auto-downscale to a power-of-2
final size -> save BOTH the raw image (.cache/raw/, so regeneration is never
needed) and the final PNG (public/assets/objects/tex/{category}/{name}.png).

Model fallback ("--model auto", the default): mai-image-2.7-flash first
(12 req/min, best quality), then flux.2-klein-4b, then z-image-turbo.
Rate limits are enforced client-side by a shared token-bucket file, so
concurrent agents and repeated CLI calls share one budget.

Every generated texture is logged to tools/textures/.cache/manifest.jsonl.

Library use:
    from pollinations import generate_one
    result = generate_one("prompt", "doors/teak_panel_a", final=64, seed=1)
"""

from __future__ import annotations

import argparse
import base64
import fcntl
import io
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
import resize as resize_mod  # noqa: E402

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("error: Pillow is required (pip install Pillow)")


class GenError(Exception):
    """A failed generation (message is safe to print to agents)."""

    def __init__(self, message: str, kind: str = "error"):
        super().__init__(message)
        self.kind = kind  # 'rate' | 'server' | 'client' | 'network' | 'parse'


def _short(model: str) -> str:
    """Short model name for logs ('microsoft/mai-image-2.7-flash' -> 'flash')."""
    tail = model.rsplit("/", 1)[-1]
    return {"mai-image-2.7-flash": "flash",
            "flux.2-klein-4b": "flux",
            "z-image-turbo": "turbo"}.get(tail, tail)


# ---------------------------------------------------------------------------
# Shared token bucket (rate limiter), persisted across processes
# ---------------------------------------------------------------------------

class RateLimiter:
    """Sliding-window token bucket per model, state kept in a JSON file.

    Every CLI invocation (and every concurrent agent) reads and writes the
    same file under an flock, so the per-model budget is shared process-wide.
    """

    def __init__(self, path: Path, lock_path: Path, window: float):
        self.path = path
        self.lock_path = lock_path
        self.window = window
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _with_lock(self, fn):
        with open(self.lock_path, "a+") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            return fn()

    def _load(self) -> dict:
        try:
            return json.loads(self.path.read_text() or "{}")
        except (OSError, ValueError):
            return {}

    def _save(self, state: dict) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(state))
        tmp.replace(self.path)

    def take(self, model: str) -> float:
        """Take a token if one is available.

        Returns 0.0 when a token was taken, otherwise the seconds to wait
        before a token frees up (nothing is taken in that case).
        """
        def op() -> float:
            now = time.time()
            state = self._load()
            stamps = [t for t in state.get(model, []) if now - t < self.window]
            if len(stamps) < config.rpm_for(model):
                stamps.append(now)
                state[model] = stamps
                self._save(state)
                return 0.0
            self._save(state)
            return max(0.0, stamps[0] + self.window - now)
        return self._with_lock(op)

    def wait_time(self, model: str) -> float:
        """Seconds until a token frees up for model (no token taken)."""
        def op() -> float:
            now = time.time()
            state = self._load()
            stamps = [t for t in state.get(model, []) if now - t < self.window]
            if len(stamps) < config.rpm_for(model):
                return 0.0
            return max(0.0, stamps[0] + self.window - now)
        return self._with_lock(op)

    def penalize(self, model: str) -> None:
        """Record an extra token (the server counted a request we did not)."""
        def op() -> None:
            state = self._load()
            state.setdefault(model, []).append(time.time())
            self._save(state)
        self._with_lock(op)


# ---------------------------------------------------------------------------
# HTTP layer
# ---------------------------------------------------------------------------

def _post_generation(payload: dict, key: str) -> dict:
    """POST /v1/images/generations. Raises GenError on failure."""
    req = urllib.request.Request(
        config.API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=config.REQUEST_TIMEOUT_S) as resp:
            body = resp.read()
    except urllib.error.HTTPError as exc:
        try:
            detail = exc.read().decode("utf-8", "replace")[:400]
        except Exception:  # noqa: BLE001
            detail = ""
        kind = ("rate" if exc.code == 429
                else "server" if exc.code >= 500
                else "client")
        raise GenError(
            f"HTTP {exc.code}: {detail or exc.reason}", kind
        ) from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise GenError(f"network error: {exc}", "network") from exc
    try:
        return json.loads(body)
    except ValueError as exc:
        raise GenError(
            f"API returned non-JSON response: {body[:200]!r}", "parse"
        ) from exc


def _download_url(url: str) -> bytes:
    """Fallback download when the API answers with a URL instead of b64."""
    try:
        with urllib.request.urlopen(url, timeout=config.REQUEST_TIMEOUT_S) as resp:
            return resp.read()
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise GenError(f"failed to download media URL {url}: {exc}", "network") from exc


def _decode_media(resp: dict) -> tuple[bytes, str]:
    """Extract (image_bytes, revised_prompt) from a generation response."""
    try:
        entry = resp["data"][0]
    except (KeyError, IndexError, TypeError):
        raise GenError(f"unexpected response shape: {str(resp)[:200]}", "parse")
    revised = str(entry.get("revised_prompt", ""))
    if entry.get("b64_json"):
        try:
            return base64.b64decode(entry["b64_json"]), revised
        except (ValueError, TypeError) as exc:
            raise GenError(f"invalid base64 payload: {exc}", "parse")
    if entry.get("url"):
        return _download_url(str(entry["url"])), revised
    raise GenError("response has neither b64_json nor url", "parse")


def _ref_to_payload(ref: str) -> str:
    """Turn a --ref argument into an API 'image' entry.

    Per the OpenAPI spec, /v1/images/generations accepts
    "image": string | array of strings — the Pollinations extension for
    reference images (image-to-image). Local files are embedded as base64
    data URIs; http(s) URLs pass through unchanged.
    """
    p = Path(ref)
    if p.is_file():
        mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg",
                "webp": "image/webp"}.get(p.suffix.lower().lstrip("."), "image/png")
        raw = p.read_bytes()
        return f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")
    if ref.startswith(("http://", "https://")):
        return ref
    raise GenError(f"reference image not found and not a URL: {ref}", "client")


def _parse_size(size: str) -> tuple[int, int]:
    try:
        w_s, _, h_s = size.lower().partition("x")
        w, h = int(w_s), int(h_s)
        if w <= 0 or h <= 0:
            raise ValueError
    except ValueError:
        raise GenError(f"invalid size {size!r} (expected e.g. '768x768')", "client")
    return w, h


# ---------------------------------------------------------------------------
# Generation pipeline
# ---------------------------------------------------------------------------

def _acquire(available: list[str], auto: bool, limiter: RateLimiter,
             log) -> str:
    """Return a model with one token already taken (may sleep to wait).

    - auto with several options: first model whose bucket has a token right
      now (preference order = list order, flash first); if every bucket is
      busy, wait for the head model while its wait is short, else the
      earliest-free bucket.
    - single option (explicit model, --no-fallback, or last one): always
      wait for that model's own bucket.
    """
    if not auto or len(available) == 1:
        m = available[0]
        wait = limiter.take(m)
        while wait > 0:
            log(f"  [{_short(m)}] bucket full, waiting {wait:.1f}s")
            time.sleep(wait)
            wait = limiter.take(m)
        return m
    for m in available:
        if limiter.take(m) == 0.0:
            return m
    waits = {m: limiter.wait_time(m) for m in available}
    head = available[0]
    choice = (head if waits[head] <= config.PREFER_FLASH_WAIT_S
              else min(waits, key=waits.get))
    wait = limiter.take(choice)
    while wait > 0:
        log(f"  [{_short(choice)}] all buckets full, waiting {wait:.1f}s")
        time.sleep(wait)
        wait = limiter.take(choice)
    return choice


def _request_with_fallback(
    payload_base: dict,
    key: str,
    model_arg: str,
    no_fallback: bool,
    limiter: RateLimiter,
    log,
) -> tuple[str, dict]:
    """Send one generation request, handling rate limits and model fallback.

    Token-bucket policy: see _acquire. Retry policy: up to MAX_ATTEMPTS per
    model with exponential backoff on server/network/parse errors; a 429
    records a penalty token and falls back (auto) or waits (explicit, max 3
    rate-wait rounds); other 4xx errors are fatal for that model.
    """
    chain = ([config.resolve_model(model_arg)]
             if model_arg != "auto" else list(config.DEFAULT_MODELS))
    auto = model_arg == "auto" and not no_fallback
    available = list(chain)
    last_error: GenError | None = None

    while available:
        m = _acquire(available, auto, limiter, log)
        attempt = 0
        rate_waits = 0
        give_up_model = False
        fell_back = False

        while attempt < config.MAX_ATTEMPTS:
            attempt += 1
            try:
                resp = _post_generation(dict(payload_base, model=m), key)
                return m, resp
            except GenError as exc:
                last_error = exc
                if exc.kind == "rate":
                    limiter.penalize(m)
                    if len(available) > 1:
                        log(f"  [{_short(m)}] 429 rate-limited, falling back to "
                            f"{_short(available[1])}")
                        fell_back = True
                        break
                    if rate_waits >= 3:
                        give_up_model = True
                        break
                    rate_waits += 1
                    wait = limiter.wait_time(m) or 10.0
                    log(f"  [{_short(m)}] 429 rate-limited, waiting {wait:.1f}s")
                    time.sleep(wait)
                    attempt -= 1  # a 429 does not consume an attempt
                elif exc.kind in ("server", "network", "parse"):
                    if attempt >= config.MAX_ATTEMPTS:
                        log(f"  [{_short(m)}] {exc.kind} error persisted after "
                            f"{config.MAX_ATTEMPTS} attempts: {exc}")
                        give_up_model = True
                        break
                    backoff = config.BACKOFF_BASE_S * (2 ** (attempt - 1))
                    log(f"  [{_short(m)}] {exc.kind} error ({exc}), retry in "
                        f"{backoff:.0f}s (attempt {attempt + 1}/"
                        f"{config.MAX_ATTEMPTS})")
                    time.sleep(backoff)
                else:  # 4xx client error: no point retrying this model
                    log(f"  [{_short(m)}] client error ({exc})")
                    give_up_model = True
                    break

        if give_up_model or fell_back:
            if m in available:
                available.remove(m)
            if not available:
                break
            continue

        break  # unreachable in practice; explicit models never fall back

    raise last_error or GenError("no model available", "client")


def generate_one(
    prompt: str,
    out_id: str,
    *,
    final: int = 64,
    size: str = config.GEN_SIZE,
    model: str = "auto",
    seed: int | None = None,
    refs: list[str] | None = None,
    key: str | None = None,
    keep_alpha: bool = False,
    transparent: bool = False,
    fit: str = "tile",
    use_cache: bool = False,
    no_fallback: bool = False,
    log=print,
) -> dict:
    """Generate + finalize one texture. Returns a result dict:

        {ok, out, path, raw, model, elapsed_s, error, revised_prompt}

    Does not raise on generation failures (ok=False carries the message);
    raises ValueError for invalid ids/sizes (fix your code/args).
    """
    started = time.time()
    config.parse_out_id(out_id)  # validates
    if not config.final_size_ok(final):
        raise ValueError(f"final size must be one of {list(config.ALLOWED_FINAL_SIZES)}")
    w, h = _parse_size(size)
    if w < config.MIN_GEN_DIM or h < config.MIN_GEN_DIM:
        raise ValueError(
            f"generation size must be >= {config.MIN_GEN_DIM}px on both axes "
            f"(API minimum); got {size}"
        )

    raw_file = config.raw_path(out_id)
    final_file = config.tex_path(out_id)
    model_used: str | None = None
    revised = ""

    def result(ok: bool, error: str = "") -> dict:
        return {
            "ok": ok,
            "out": out_id,
            "path": str(final_file) if ok else None,
            "raw": str(raw_file),
            "model": model_used,
            "elapsed_s": round(time.time() - started, 1),
            "skipped": False,
            "error": error,
            "revised_prompt": revised,
        }

    # ---- step 1: get a 768px raw image (API or cache) ----------------------
    if use_cache and raw_file.exists():
        log(f"  {out_id}: reusing cached raw {raw_file.name}")
    else:
        limiter = RateLimiter(config.RATELIMIT_PATH, config.RATELIMIT_LOCK,
                              config.RATE_WINDOW_S)
        payload: dict = {
            "prompt": prompt,
            "size": f"{w}x{h}",
            "n": 1,
            "response_format": "b64_json",
        }
        if seed is not None:
            payload["seed"] = int(seed)
        try:
            if refs:
                payload["image"] = [_ref_to_payload(r) for r in refs]
            if transparent:
                payload["background"] = "transparent"
            model_used, resp = _request_with_fallback(
                payload, config.api_key(key), model, no_fallback, limiter, log
            )
            img_bytes, revised = _decode_media(resp)
            img = Image.open(io.BytesIO(img_bytes))
            img.load()
        except GenError as exc:
            return result(False, f"{exc}")

        raw_file.parent.mkdir(parents=True, exist_ok=True)
        img.save(raw_file, "PNG")

        # manifest line (one per successfully generated texture)
        config.MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
        with config.MANIFEST_PATH.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({
                "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "out": out_id,
                "prompt": prompt,
                "revised_prompt": revised,
                "model": model_used,
                "seed": seed,
                "size": f"{w}x{h}",
                "final": final,
                "refs": refs or [],
                "file": str(final_file),
                "raw": str(raw_file),
                "elapsed_s": round(time.time() - started, 1),
            }, ensure_ascii=False) + "\n")

    # ---- step 2: downscale to the final power-of-2 PNG --------------------
    try:
        resize_mod.finalize(raw_file, out_id, final=final, fit=fit,
                            keep_alpha=keep_alpha)
    except resize_mod.ResizeError as exc:
        return result(False, f"finalize failed: {exc}")
    return result(True)


# ---------------------------------------------------------------------------
# Batch mode
# ---------------------------------------------------------------------------

def run_jobs(jobs_path: str | Path, *, key: str | None = None,
             use_cache: bool = False, log=print) -> int:
    """Process a jobs.json batch. Returns a process exit code.

    Job schema (only 'prompt' and 'out' are required):
      {"prompt": "...", "out": "doors/teak_panel_b", "category": "doors",
       "size": "768x768", "final": 64, "model": "auto", "seed": 7,
       "refs": ["ref.png"], "keep_alpha": false, "fit": "tile",
       "transparent": false, "use_cache": false}

    Checkpoints: entries whose final PNG already exists are skipped.
    Continues after individual failures; the exit code is 1 only when ALL
    jobs in the file failed (skipped and ok jobs count as survivors).
    """
    path = Path(jobs_path)
    try:
        jobs = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        print(f"error: cannot read jobs file {path}: {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"error: jobs file is not valid JSON: {exc}", file=sys.stderr)
        return 2
    if not isinstance(jobs, list) or not jobs:
        print("error: jobs file must be a non-empty JSON array", file=sys.stderr)
        return 2

    # validate up-front so malformed jobs fail fast
    for i, job in enumerate(jobs):
        if not isinstance(job, dict) or "prompt" not in job or "out" not in job:
            print(f"error: job #{i + 1} must be an object with 'prompt' and 'out'",
                  file=sys.stderr)
            return 2
        try:
            config.parse_out_id(str(job["out"]), job.get("category"))
            final = int(job.get("final", 64))
            if not config.final_size_ok(final):
                raise ValueError(f"'final' must be one of "
                                 f"{list(config.ALLOWED_FINAL_SIZES)}, got {final}")
        except ValueError as exc:
            print(f"error: job #{i + 1} ({job.get('out')}): {exc}", file=sys.stderr)
            return 2

    total = len(jobs)
    ok = failed = skipped = 0
    failures: list[tuple[str, str]] = []
    log(f"batch: {total} jobs from {path}")

    for i, job in enumerate(jobs, 1):
        out_id = str(job["out"])
        if config.tex_path(out_id).exists():
            skipped += 1
            log(f"[{i}/{total}] {out_id} skipped (final already exists)")
            continue

        res = generate_one(
            str(job["prompt"]),
            out_id,
            final=int(job.get("final", 64)),
            size=str(job.get("size", config.GEN_SIZE)),
            model=str(job.get("model", "auto")),
            seed=job.get("seed"),
            refs=job.get("refs") or None,
            key=key,
            keep_alpha=bool(job.get("keep_alpha", False)),
            transparent=bool(job.get("transparent", False)),
            fit=str(job.get("fit", "tile")),
            use_cache=use_cache or bool(job.get("use_cache", False)),
            log=log,
        )
        if res["ok"]:
            ok += 1
            tag = _short(res["model"]) if res["model"] else "cache"
            log(f"[{i}/{total}] {out_id} OK ({tag}, {res['elapsed_s']}s, "
                f"final {job.get('final', 64)}px)")
        else:
            failed += 1
            failures.append((out_id, res["error"]))
            log(f"[{i}/{total}] {out_id} FAILED: {res['error']}")

    log(f"Batch summary: {ok} ok, {skipped} skipped, {failed} failed / {total} total")
    if failures:
        log("Failures:")
        for out_id, err in failures:
            log(f"  - {out_id}: {err}")
    # exit code 1 only if ALL jobs failed (skipped/ok jobs count as survivors)
    if failed == total and failed > 0:
        return 1
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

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


def _seed_arg(value: str) -> int:
    try:
        seed = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"seed must be an integer, got {value!r}")
    if not -1 <= seed <= 2147483647:
        raise argparse.ArgumentTypeError("seed must be in [-1, 2147483647]")
    return seed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pollinations.py",
        description=(
            "Generate object textures with the Pollinations API (>=768px), "
            "then auto-downscale to a power-of-2 final PNG and cache the raw "
            "image so regeneration is never needed. Default model 'auto' uses "
            "mai-image-2.7-flash first and falls back to flux.2-klein-4b and "
            "z-image-turbo on rate limits / server errors."
        ),
        epilog=(
            "examples:\n"
            "  python3 tools/textures/pollinations.py \\\n"
            "      --prompt 'weathered teak wood door panel, flat texture map, "
            "front view, even lighting, seamless tileable, photorealistic' \\\n"
            "      --out doors/teak_panel_a --final-size 64 --seed 42\n\n"
            "  python3 tools/textures/pollinations.py --jobs tools/textures/jobs.json\n\n"
            "  npm run tex:gen -- --prompt '...' --out furniture/sofa_fabric_a "
            "--final-size 32\n\n"
            "jobs.json schema:\n"
            '  [{"prompt": "...", "out": "doors/teak_panel_b", "size": "768x768",\n'
            '    "final": 64, "model": "auto", "seed": 7, "refs": ["ref.png"]}]'
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--prompt", help="image prompt (see README.md for the "
                        "tileable-texture boilerplate)")
    parser.add_argument("--out", metavar="ID",
                        help="texture id 'category/name', e.g. doors/teak_panel_a")
    parser.add_argument("--category", help="category when --out has no slash "
                        "(e.g. 'doors'); must match when it has one")
    parser.add_argument("--model", default="auto",
                        help="'auto' (default) | flash | flux | turbo | full "
                             "model name. Explicit models wait for their own "
                             "bucket instead of falling back.")
    parser.add_argument("--size", default=config.GEN_SIZE,
                        help=f"generation size WxH, minimum {config.MIN_GEN_DIM}px "
                             f"per axis (default: {config.GEN_SIZE})")
    parser.add_argument("--final-size", "--final", dest="final_size",
                        type=_final_size_arg, default=64,
                        help="final power-of-2 size: 16, 32, 64 or 128 "
                             "(default: 64)")
    parser.add_argument("--seed", type=_seed_arg, default=None,
                        help="seed for reproducible results (-1..2147483647)")
    parser.add_argument("--ref", action="append", metavar="PATH_OR_URL", default=[],
                        help="reference image (local file or URL) for style "
                             "consistency; repeatable (max 5 on flash, 10 on flux)")
    parser.add_argument("--fit", choices=("tile", "stretch"), default="tile",
                        help="tile = center-crop to square before downscale "
                             "(default); stretch = map the whole image onto final")
    parser.add_argument("--keep-alpha", action="store_true",
                        help="keep alpha in the final PNG (only for *_cutout)")
    parser.add_argument("--transparent", action="store_true",
                        help="request a transparent background (implies "
                             "--keep-alpha; not honored by all models)")
    parser.add_argument("--use-cache", action="store_true",
                        help="reuse the cached 768px raw image if present "
                             "instead of calling the API")
    parser.add_argument("--no-fallback", action="store_true",
                        help="never fall back to other models; wait for the "
                             "selected model's bucket instead")
    parser.add_argument("--key", help="API key override (default: env "
                        "POLLINATIONS_API_KEY, then the embedded repo key)")
    parser.add_argument("--jobs", metavar="JOBS_JSON",
                        help="batch mode: process a JSON array of jobs "
                             "(ignores --prompt/--out)")
    args = parser.parse_args(argv)

    if args.transparent:
        args.keep_alpha = True

    if args.jobs:
        return run_jobs(args.jobs, key=args.key, use_cache=args.use_cache)

    if not args.prompt or not args.out:
        parser.error("--prompt and --out are required (or use --jobs)")

    try:
        res = generate_one(
            args.prompt,
            args.out,
            final=args.final_size,
            size=args.size,
            model=args.model,
            seed=args.seed,
            refs=args.ref or None,
            key=args.key,
            keep_alpha=args.keep_alpha,
            transparent=args.transparent,
            fit=args.fit,
            use_cache=args.use_cache,
            no_fallback=args.no_fallback,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except GenError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if not res["ok"]:
        print(f"error: generation failed: {res['error']}", file=sys.stderr)
        return 1
    tag = _short(res["model"]) if res["model"] else "cache"
    print(f"wrote {res['path']} ({args.final_size}px, {tag}, {res['elapsed_s']}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
