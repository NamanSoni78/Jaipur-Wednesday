"""config.py — shared constants for the object-texture pipeline (Task C).

All texture tools (pollinations.py, resize.py, svg2png.py, qa_textures.py)
import from this module. Keep it stdlib-only.

Texture ids look like "doors/teak_panel_a" (category/name, no extension) and
land at:  public/assets/objects/tex/doors/teak_panel_a.png
"""

from __future__ import annotations

import os
import re
from pathlib import Path

# ---------------------------------------------------------------------------
# Pollinations API
# ---------------------------------------------------------------------------

API_BASE = "https://gen.pollinations.ai"
API_URL = API_BASE + "/v1/images/generations"
MODELS_URL = API_BASE + "/image/models"

# Default key (authorized by the game owner for agent use inside this repo).
# Precedence: --key CLI flag > POLLINATIONS_API_KEY env > this default.
DEFAULT_API_KEY = "sk_FBjarEC2Nu8NN1g7nB8CCOTWmydkFB2V"

# Fallback chain: best quality first. "--model auto" walks this list.
DEFAULT_MODELS = [
    "microsoft/mai-image-2.7-flash",       # 12 req/min, best quality, up to 5 refs
    "black-forest-labs/flux.2-klein-4b",   # 60 req/min, up to 10 refs
    "tongyi-mai/z-image-turbo",            # 60 req/min, last resort
]

# Per-model rate limits (requests per 60 s sliding window), as documented by
# the provider. The token bucket in pollinations.py enforces these client-side.
MODEL_RPM = {
    "microsoft/mai-image-2.7-flash": 12,
    "black-forest-labs/flux.2-klein-4b": 60,
    "tongyi-mai/z-image-turbo": 60,
}
DEFAULT_RPM = 60  # for any model not listed above

# Short aliases agents may type instead of full model names.
MODEL_ALIASES = {
    "flash": "microsoft/mai-image-2.7-flash",
    "flux": "black-forest-labs/flux.2-klein-4b",
    "turbo": "tongyi-mai/z-image-turbo",
}

# Generation request size. The API rejects anything below 768 px, so we
# always generate at >= 768 and downscale locally with PIL.
GEN_SIZE = "768x768"
MIN_GEN_DIM = 768
REQUEST_TIMEOUT_S = 120      # hard timeout per HTTP request
MAX_ATTEMPTS = 3             # attempts per model (retries on 5xx/network)
BACKOFF_BASE_S = 2.0         # exponential backoff: 2s, 4s, ...
RATE_WINDOW_S = 60.0         # sliding rate-limit window
PREFER_FLASH_WAIT_S = 30.0   # in auto mode, wait up to this long for flash
                            # before falling back to a cheaper model

# ---------------------------------------------------------------------------
# Final texture sizes (the QA gate enforces these too)
# ---------------------------------------------------------------------------

ALLOWED_FINAL_SIZES = (16, 32, 64, 128)

# ---------------------------------------------------------------------------
# Filesystem layout
# ---------------------------------------------------------------------------

TOOLS_TEX_DIR = Path(__file__).resolve().parent          # tools/textures
REPO_ROOT = TOOLS_TEX_DIR.parents[1]                     # repo root
TEX_ROOT = REPO_ROOT / "public" / "assets" / "objects" / "tex"

CACHE_DIR = TOOLS_TEX_DIR / ".cache"                     # never committed
RAW_CACHE_DIR = CACHE_DIR / "raw"                        # 768px generations
MANIFEST_PATH = CACHE_DIR / "manifest.jsonl"             # one line per texture
RATELIMIT_PATH = CACHE_DIR / "ratelimit.json"            # shared token buckets
RATELIMIT_LOCK = CACHE_DIR / "ratelimit.lock"

QA_MAX_FILE_BYTES = 200 * 1024      # final PNGs must stay under 200 KB
QA_FLAT_STDDEV = 4.0                # error if every channel's stddev is below
QA_CUTOUT_SUFFIX = "_cutout"        # only *_cutout.png may carry alpha

# slug for categories and names: lowercase snake_case (letters, digits, _)
SLUG_RE = re.compile(r"^[a-z0-9]+(?:_[a-z0-9]+)*$")


def api_key(override: str | None = None) -> str:
    """Resolve the API key: CLI arg > env > embedded default."""
    if override:
        return override
    env = os.environ.get("POLLINATIONS_API_KEY")
    if env:
        return env
    return DEFAULT_API_KEY


def resolve_model(name: str) -> str:
    """Resolve an alias (flash/flux/turbo) or validate a full model name."""
    if name in MODEL_ALIASES:
        return MODEL_ALIASES[name]
    return name


def rpm_for(model: str) -> int:
    """Requests-per-minute for a model (default if unknown)."""
    return MODEL_RPM.get(model, DEFAULT_RPM)


def tex_dir(category: str) -> Path:
    """Category folder under the tex root; created if missing."""
    if not SLUG_RE.match(category):
        raise ValueError(
            f"invalid category '{category}' (use lowercase snake_case, "
            "e.g. 'doors', 'windows', 'furniture')"
        )
    path = TEX_ROOT / category
    path.mkdir(parents=True, exist_ok=True)
    return path


def tex_path(out_id: str) -> Path:
    """Final PNG path for a texture id like 'doors/teak_panel_a'."""
    category, name = parse_out_id(out_id)
    return tex_dir(category) / f"{name}.png"


def raw_path(out_id: str) -> Path:
    """Raw (768 px) cache path for a texture id."""
    category, name = parse_out_id(out_id)
    return RAW_CACHE_DIR / category / f"{name}.png"


def parse_out_id(out_id: str, category: str | None = None) -> tuple[str, str]:
    """Validate a texture id and split it into (category, name).

    Accepts either "category/name" or a bare "name" plus a separate
    --category argument. Raises ValueError with an actionable message.
    """
    out_id = out_id.strip().strip("/")
    if "/" in out_id:
        cat, _, name = out_id.partition("/")
        if "/" in name:
            raise ValueError(
                f"invalid texture id '{out_id}': expected 'category/name', "
                "exactly one slash"
            )
        if category and category != cat:
            raise ValueError(
                f"category mismatch: id says '{cat}' but --category is "
                f"'{category}'"
            )
    else:
        if not category:
            raise ValueError(
                f"texture id '{out_id}' has no category; use "
                "'category/name' or pass --category"
            )
        cat, name = category, out_id

    for part, kind in ((cat, "category"), (name, "name")):
        if not SLUG_RE.match(part):
            raise ValueError(
                f"invalid {kind} '{part}' (lowercase snake_case only: "
                "letters, digits, underscores; no leading/trailing '_')"
            )
    return cat, name


def final_size_ok(size: int) -> bool:
    return size in ALLOWED_FINAL_SIZES
