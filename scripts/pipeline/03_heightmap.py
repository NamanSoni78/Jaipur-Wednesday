#!/usr/bin/env python3
"""Step 03 — write public/world/heightmap.bin (uint16 LE 1024x1024, cm,
row 0 = north edge, min terrain = 0) from the cached resampled DEM grid
(exactly the grid that defined the relative datum in step 01).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402


def main():
    meta = common.read_meta()
    grid = np.load(os.path.join(common.CACHE, "heightgrid_abs.npy")).astype(np.float64)
    assert grid.shape == (common.HM_RES, common.HM_RES), "bad grid shape"
    rel = grid - grid.min()                       # min terrain = 0
    hmin_abs = float(grid.min())
    hmax_rel = float(rel.max())
    cm = np.round(rel * 100.0).astype(np.uint16)  # row 0 = north (grid built that way)
    out = os.path.join(common.WORLD, "heightmap.bin")
    cm.tofile(out)
    size = os.path.getsize(out)
    assert size == common.HM_RES * common.HM_RES * 2, "bad heightmap size"
    # keep manifest in sync (values already written by 02; rewrite idempotently)
    m = common.read_manifest()
    m["heightmap"]["hMinAbsM"] = round(hmin_abs, 2)
    m["heightmap"]["hMaxRelM"] = round(hmax_rel, 1)
    m["heightmap"]["res"] = common.HM_RES
    m["heightmap"]["unit"] = "cm"
    m["heightmap"]["row0"] = "north"
    common.write_manifest(m)
    print(f"[03] heightmap.bin: {size} bytes (expected {2 * 1024 * 1024}), "
          f"range 0..{int(cm.max())} cm rel; hMinAbs={hmin_abs:.2f} m, "
          f"hMaxRel={hmax_rel:.2f} m (abs {hmin_abs:.1f}..{hmin_abs + hmax_rel:.1f} m)")


if __name__ == "__main__":
    main()
