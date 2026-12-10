#!/usr/bin/env python3
"""Generate the title/loading screen art with Pollinations AI and crop the
free-tier watermark strip.

V0.1.1 (BUG-0008 rebuild): the free tier paints a small watermark near the
bottom edge; we crop the bottom + edges by a few percent. Key is read from
/home/z/my-project/.secrets/pollinations.key (never committed).
"""
import io
import os
import sys
import time
import urllib.parse
import urllib.request

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
KEY_PATH = "/home/z/my-project/.secrets/pollinations.key"
OUT = os.path.join(ROOT, "public", "art", "loading.jpg")
MODEL = "microsoft/mai-image-2.7-flash"

PROMPT = (
    "Cinematic video game key art of the pink city of Jaipur, India at golden "
    "hour: Hawa Mahal's ornate pink facade with hundreds of jharokha windows "
    "on the left, Nahargarh Fort on the aravalli hills in the background, "
    "bustling bazaar street with auto-rickshaws and market stalls in the "
    "foreground, warm amber light, long shadows, dust haze, ultra detailed, "
    "AAA open world game aesthetic, dramatic composition, no text, no watermark"
)


def fetch(url: str, timeout: int, tries: int = 3) -> bytes:
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "jaipur-wednesday/0.1"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            print(f"  fetch failed ({e}); retry {attempt + 1}/{tries}")
            time.sleep(3 + attempt * 3)
    raise last


def main() -> int:
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    key = open(KEY_PATH).read().strip()
    w, h = 1280, 720
    url = (f"https://image.pollinations.ai/prompt/{urllib.parse.quote(PROMPT)}"
           f"?model={MODEL}&width={w}&height={h}&token={key}&nologo=false&seed=4271")
    print("requesting art ...")
    blob = fetch(url, 180)
    im = Image.open(io.BytesIO(blob)).convert("RGB")
    print(f"  got {im.size}")
    # crop the free-tier watermark strip (bottom band + a little margin) and
    # trim 2% off every edge so any corner marks go too
    W, H = im.size
    im = im.crop((int(W * 0.02), int(H * 0.02), int(W * 0.98), int(H * 0.94)))
    im.save(OUT, "JPEG", quality=88, optimize=True)
    print(f"saved {OUT} ({os.path.getsize(OUT)} bytes, {im.size})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
