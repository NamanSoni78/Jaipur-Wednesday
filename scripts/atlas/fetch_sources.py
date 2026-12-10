#!/usr/bin/env python3
"""Fetch CC0 PBR source materials into research/qa/atlas/raw/ (cache for build_atlas).

Two real-data channels (user's law: never a single technique):
  1. ambientCG (CC0): try the canonical https://ambientcg.com/get?file=<Asset>_1K-JPG.zip
     first. If the host is unreachable (as in this sandbox), fall back to the public
     HuggingFace mirror of ambientCG's 1K/8K JPG library (dataset nyuuzyou/ambientcg),
     extracting ONLY the small 1K-JPG map files for the assets we want.
  2. Poly Haven (CC0): direct per-file 1K JPGs via api.polyhaven.com / dl.polyhaven.org.

Everything lands in:
  research/qa/atlas/raw/acg/<AssetId>/<AssetId>_1K-JPG_<Map>.jpg
  research/qa/atlas/raw/ph/<asset>/<asset>_<map>_1k.jpg
Re-runs are cached: files already present are not re-downloaded.
"""
import io
import json
import os
import sys
import tarfile
import time
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "research", "qa", "atlas", "raw")
ACG_DIR = os.path.join(RAW, "acg")
PH_DIR = os.path.join(RAW, "ph")
PH_API = "https://api.polyhaven.com/files/{aid}?res=1k"
UA = {"User-Agent": "jaipur-wednesday-atlas/1.0 (CC0 PBR sourcing)"}

# ambientCG assets we want (id -> why). Names chosen from what the mirror actually
# contains (see metadata.jsonl); equivalent families of the spec suggestions.
ACG_WANT = {
    "Asphalt029A": "road asphalt",
    "Asphalt030": "road asphalt alt",
    "Concrete034": "concrete wall / office",
    "Concrete035": "concrete alt",
    "Plaster007": "plaster wall",
    "PaintedPlaster014": "painted plaster wall",
    "PaintedPlaster015": "painted plaster wall alt",
    "Bricks092": "industrial brick",
    "Bricks094": "brick alt",
    "CorrugatedSteel007A": "corrugated metal (tin)",
    "CorrugatedSteel007B": "corrugated metal alt",
    "Gravel037": "gravel flat roof",
    "Gravel038": "gravel alt",
    "Rock034": "rock / gravel ground",
    "Rock035": "rock alt",
    "Ground081": "dirt track / sand_dirt",
    "Ground082": "dirt alt",
    "Grass003": "grass base",
    "ScatteredLeaves003": "forest floor leaves",
    "PavingStones143": "concrete road / sidewalk",
}

# Poly Haven assets (id -> why)
PH_WANT = {
    "asphalt_01": "road asphalt (PH)",
    "white_stucco": "lime plaster wall",
    "painted_plaster_wall": "painted plaster wall",
    "blue_plaster_weathered": "pastel plaster wall",
    "rusted_shutter": "shop rolling shutter",
    "corrugated_iron": "corrugated tin",
    "rusty_corrugated_iron": "rusted tin roof",
    "gravel_concrete": "gravel roof",
    "rock_face": "red sandstone-ish rock",
    "coast_sand_01": "sand_dirt ground",
    "dirt_floor": "dirt track",
    "sparse_grass": "dry_grass ground",
    "forest_leaves_02": "forest floor",
    "concrete_pavement_02": "concrete road",
    "brick_wall_001": "brick wall",
}


def http_get(url, timeout=90, retries=2):
    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(1.5 * (attempt + 1))
    raise last


def acg_have(aid):
    d = os.path.join(ACG_DIR, aid)
    return os.path.isdir(d) and any(f.endswith("_Color.jpg") for f in os.listdir(d))


def try_acg_direct():
    """Try the canonical ambientCG download endpoint for every wanted asset."""
    got = 0
    for aid in ACG_WANT:
        if acg_have(aid):
            got += 1
            continue
        url = f"https://ambientcg.com/get?file={aid}_1K-JPG.zip"
        try:
            blob = http_get(url, timeout=45)
            if blob[:2] != b"PK":
                raise OSError("not a zip (host blocked or asset missing)")
            import zipfile  # noqa: PLC0415

            zf = zipfile.ZipFile(io.BytesIO(blob))
            out = os.path.join(ACG_DIR, aid)
            os.makedirs(out, exist_ok=True)
            for n in zf.namelist():
                base = os.path.basename(n)
                if n.endswith(".jpg") and base:
                    with open(os.path.join(out, base), "wb") as f:
                        f.write(zf.read(n))
            print(f"  ambientCG direct OK: {aid}")
            got += 1
        except Exception as e:  # noqa: BLE001
            print(f"  ambientCG direct FAILED ({type(e).__name__}: {e}); falling back to mirror")
            return False, 0
    return True, got


def try_acg_mirror():
    """Stream the HF mirror tars, extract 1K-JPG maps of wanted assets."""
    total = sum(acg_have(a) for a in ACG_WANT)
    if total == len(ACG_WANT):
        print("  mirror cache complete, nothing to do")
        return
    import tempfile  # noqa: PLC0415

    for i in range(8):
        name = f"dataset_{i:02d}.tar"
        url = f"https://huggingface.co/datasets/nyuuzyou/ambientcg/resolve/main/{name}"
        print(f"  [mirror] streaming {name} ...")
        fd, local = tempfile.mkstemp(suffix=".tar", dir=RAW)
        os.close(fd)
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=900) as r, open(local, "wb") as f:
                while True:
                    chunk = r.read(1 << 22)
                    if not chunk:
                        break
                    f.write(chunk)
            with tarfile.open(local, mode="r") as tf:
                for m in tf:
                    if not m.isfile() or not m.name.endswith(".jpg"):
                        continue
                    base = m.name.split("_", 1)[0]
                    if base in ACG_WANT and "_1K-JPG_" in m.name:
                        out = os.path.join(ACG_DIR, base)
                        os.makedirs(out, exist_ok=True)
                        dst = os.path.join(out, os.path.basename(m.name))
                        if not os.path.exists(dst):
                            with tf.extractfile(m) as src, open(dst, "wb") as fo:
                                fo.write(src.read())
        except Exception as e:  # noqa: BLE001
            print(f"  [mirror] {name} failed: {e}")
        finally:
            if os.path.exists(local):
                os.remove(local)
        have = sum(acg_have(a) for a in ACG_WANT)
        print(f"  [mirror] progress: {have}/{len(ACG_WANT)} assets cached")
        if have == len(ACG_WANT):
            break


def fetch_polyhaven():
    """Fetch 1K JPGs (diffuse, nor_gl, rough, ao, disp) for each Poly Haven asset."""
    for aid in PH_WANT:
        out = os.path.join(PH_DIR, aid)
        have = os.path.isdir(out) and any("diff" in f for f in os.listdir(out))
        if have:
            continue
        try:
            info = json.loads(http_get(PH_API.format(aid=aid), timeout=45))
            os.makedirs(out, exist_ok=True)
            for map_key in ("Diffuse", "nor_gl", "Rough", "AO", "Displacement"):
                node = info.get(map_key, {}).get("1k", {}).get("jpg")
                if not node:
                    continue
                url = node["url"].replace("jpg/2k/", "jpg/1k/").replace("_2k.jpg", "_1k.jpg")
                blob = http_get(url, timeout=120)
                fn = url.rsplit("/", 1)[-1]
                with open(os.path.join(out, fn), "wb") as f:
                    f.write(blob)
            print(f"  Poly Haven OK: {aid}")
        except Exception as e:  # noqa: BLE001
            print(f"  Poly Haven FAILED: {aid} ({e})")


def main():
    print("== fetching CC0 PBR sources (ambientCG + Poly Haven) ==")
    os.makedirs(ACG_DIR, exist_ok=True)
    os.makedirs(PH_DIR, exist_ok=True)
    # SKIP_ACG=1 -> skip the ambientCG stage entirely (host unreachable in this
    # sandbox; HF mirror tars are multi-GB streams). Cached ACG assets are still
    # used by build_atlas; missing slots fall back to Poly Haven / procedural.
    skip_acg = os.environ.get("SKIP_ACG") == "1"
    if skip_acg:
        print("[1/2] ambientCG ... SKIPPED (SKIP_ACG=1)")
    else:
        print("[1/2] ambientCG ...")
        ok, _ = try_acg_direct()
        if not ok:
            try_acg_mirror()
    n_acg = sum(acg_have(a) for a in ACG_WANT)
    print(f"  ambientCG cached: {n_acg}/{len(ACG_WANT)}")
    print("[2/2] Poly Haven ...")
    fetch_polyhaven()
    n_ph = len([d for d in os.listdir(PH_DIR) if os.path.isdir(os.path.join(PH_DIR, d))])
    print(f"  Poly Haven cached: {n_ph}/{len(PH_WANT)}")
    print("source fetch done (missing slots will fall back to procedural in build_atlas)")


if __name__ == "__main__":
    sys.exit(main())
