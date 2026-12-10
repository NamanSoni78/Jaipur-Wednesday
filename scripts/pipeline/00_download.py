#!/usr/bin/env python3
"""Step 00 — download raw geodata into scripts/pipeline/cache/ (idempotent).

Sources:
  - Overture Maps themes via the `overturemaps` CLI: building, segment, water,
    land_cover, land_use, place (+ optional building_part), bbox = outer envelope
    of the tilted square. 3 retries with backoff. If land_cover/land_use are not
    available as separate tables in the current release, fall back to the merged
    `land` theme (split later in 01).
  - Copernicus GLO-30 DEM (30 m) via rasterio /vsicurl windowed read; fallback:
    curl the full tile then clip locally.

Writes:  cache/{theme}.parquet, cache/dem_window.tif, cache/schema_{theme}.json,
cache/meta.json (raw counts for the mapping tables logged in 01).
"""
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

DEM_URL = ("https://copernicus-dem-30m.s3.amazonaws.com/"
           "Copernicus_DSM_COG_10_N26_00_E075_00_DEM/"
           "Copernicus_DSM_COG_10_N26_00_E075_00_DEM.tif")

REQUIRED_THEMES = ["building", "segment", "water", "place"]
GEO_TRY = ["land_cover", "land_use"]      # merged into `land` in newer releases
OPTIONAL_THEMES = ["building_part"]      # tolerated failure


def run_cli(cmd):
    """Run a command; return (ok, stdout+stderr)."""
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode == 0, (p.stdout or "") + (p.stderr or "")


def download_theme(theme, out_path):
    cli = os.path.join(os.path.dirname(sys.executable), "overturemaps")
    cmd = [cli, "download", "--bbox=%s" % ",".join(str(v) for v in common.BBOX_WSEN),
           "-f", "geoparquet", "--type", theme, "-o", out_path]
    for attempt in range(3):
        ok, log = run_cli(cmd)
        if ok and os.path.exists(out_path) and os.path.getsize(out_path) > 0:
            return True, log
        print(f"  retry {attempt + 1}/3 for {theme}: rc!=0/missing file. log tail:\n{log[-600:]}", flush=True)
        time.sleep(5 * (attempt + 1))
    return False, log


def parquet_rowcount(path):
    import pyarrow.parquet as pq
    pf = pq.ParquetFile(path)
    return pf.metadata.num_rows, [f"{f.name}:{f.type}" for f in pf.schema_arrow]


def main():
    os.makedirs(common.CACHE, exist_ok=True)
    raw_counts, schemas, failures = {}, {}, []

    all_themes = list(REQUIRED_THEMES) + list(GEO_TRY) + list(OPTIONAL_THEMES)
    themes, land_fallback = [], False
    for t in all_themes:
        out = os.path.join(common.CACHE, f"{t}.parquet")
        if os.path.exists(out):
            themes.append(t)
            continue
        ok, log = download_theme(t, out)
        if ok:
            themes.append(t)
        elif t in GEO_TRY:
            land_fallback = True
            print(f"[00] {t} failed -> will try merged 'land' theme")
        else:
            failures.append(t)

    if land_fallback:
        out = os.path.join(common.CACHE, "land.parquet")
        if not os.path.exists(out):
            ok, log = download_theme("land", out)
            if ok:
                themes.append("land")
            else:
                failures.append("land")

    for t in themes:
        out = os.path.join(common.CACHE, f"{t}.parquet")
        try:
            n, cols = parquet_rowcount(out)
        except Exception as e:  # noqa: BLE001
            print(f"[00] {t}: unreadable ({e})")
            failures.append(t)
            continue
        raw_counts[t] = n
        schemas[t] = cols
        with open(os.path.join(common.CACHE, f"schema_{t}.json"), "w") as f:
            json.dump(cols, f, indent=1)
        print(f"[00] {t}: {n} features, {len(cols)} cols")
        print(f"     cols: {', '.join(c.split(':')[0] for c in cols)}")

    # ---------------- DEM ----------------
    dem_path = os.path.join(common.CACHE, "dem_window.tif")
    if os.path.exists(dem_path):
        print("[00] dem_window.tif cached")
    else:
        ok = False
        try:
            import rasterio
            from rasterio.windows import Window, from_bounds, transform as win_tf
            w, s, e, n = common.BBOX_WSEN
            pad = 0.005
            with rasterio.open(f"/vsicurl/{DEM_URL}") as ds:
                win = from_bounds(w - pad, s - pad, e + pad, n + pad, ds.transform)
                win = Window(int(win.col_off) - 1, int(win.row_off) - 1,
                             int(win.width) + 2, int(win.height) + 2).intersection(
                    Window(0, 0, ds.width, ds.height))
                arr = ds.read(1, window=win)
                profile = dict(driver="GTiff", height=win.height, width=win.width,
                               count=1, dtype=arr.dtype, crs=ds.crs,
                               transform=win_tf(win, ds.transform), compress="deflate")
                with rasterio.open(dem_path, "w", **profile) as dst:
                    dst.write(arr, 1)
                ok = True
                print(f"[00] DEM window {win.width}x{win.height}px @ "
                      f"{abs(ds.transform.a):.2f} m/px from /vsicurl")
        except Exception as e:  # noqa: BLE001
            print(f"[00] /vsicurl DEM failed ({e}); falling back to curl tile")
        if not ok:
            tile = os.path.join(common.CACHE, "dem_tile.tif")
            if not os.path.exists(tile):
                for attempt in range(3):
                    p = subprocess.run(["curl", "-sSf", "--retry", "3", "-o", tile, DEM_URL],
                                       capture_output=True, text=True)
                    if p.returncode == 0:
                        break
                    print(f"  curl retry {attempt + 1}: {p.stderr[-200:]}")
                    time.sleep(5 * (attempt + 1))
            import rasterio
            from rasterio.windows import Window, from_bounds, transform as win_tf
            w, s, e, n = common.BBOX_WSEN
            pad = 0.005
            with rasterio.open(tile) as ds:
                win = from_bounds(w - pad, s - pad, e + pad, n + pad, ds.transform)
                win = Window(int(win.col_off) - 1, int(win.row_off) - 1,
                             int(win.width) + 2, int(win.height) + 2).intersection(
                    Window(0, 0, ds.width, ds.height))
                arr = ds.read(1, window=win)
                with rasterio.open(dem_path, "w", driver="GTiff",
                                   height=win.height, width=win.width, count=1,
                                   dtype=arr.dtype, crs=ds.crs,
                                   transform=win_tf(win, ds.transform),
                                   compress="deflate") as dst:
                    dst.write(arr, 1)

    if not os.path.exists(dem_path):
        failures.append("dem")
        print("[00] FATAL: no DEM available")
        sys.exit(2)

    # quick DEM sanity
    import rasterio
    import numpy as np
    with rasterio.open(dem_path) as ds:
        a = ds.read(1)
    a = a[np.isfinite(a)]
    print(f"[00] DEM abs range in window: {a.min():.1f} .. {a.max():.1f} m")

    meta = common.read_meta()
    meta["rawCounts"] = raw_counts
    meta["failures"] = failures
    meta["themes"] = themes
    common.write_meta(meta)
    print(f"[00] DONE. failures={failures}")
    if failures and any(t in failures for t in REQUIRED_THEMES + ["land", "dem"]):
        sys.exit(1)


if __name__ == "__main__":
    main()
