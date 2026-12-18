#!/usr/bin/env python3
"""Clamp all handmade_p5w21.paving.* heights safely inside qa_zones.py G3b bounds
(hf.height(x, z) + 0.01 <= y <= hf.height(x, z) + 0.24) and alternate paver variants
to eliminate G6b consecutive-variant warnings.
"""
import json
import sys
from pathlib import Path

REPO = Path("/tmp/p5w21")
CHUNKS_DIR = REPO / "public/world/part2/z26/chunks"
sys.path.insert(0, str(REPO / "research/qa/part5-w21"))
from grade_z26 import Heightfield


def main():
    manifest = json.loads((REPO / "public/world/manifest.json").read_text())
    hf = Heightfield(
        str(REPO / "public/world/heightmap.bin"),
        int(manifest["heightmap"]["res"]),
        float(manifest["sizeM"]),
    )

    clamped = 0
    var_fixed = 0
    paver_vars = ["grey_terracotta", "warm_sand"]

    for fp in sorted(CHUNKS_DIR.glob("c*.json")):
        data = json.loads(fp.read_text())
        pls = data["placements"]
        paver_i = 0
        for p in pls:
            ref = p.get("ref", "")
            if ref.startswith("handmade_p5w21.paving."):
                x, y, z = float(p["pos"][0]), float(p["pos"][1]), float(p["pos"][2])
                h = hf.height(x, z)
                lo = h + 0.015
                hi = h + 0.24
                if y < lo or y > hi:
                    p["pos"][1] = round(max(lo, min(hi, y)), 3)
                    clamped += 1
                if "sidewalk_paver_10m" in ref:
                    p["variant"] = paver_vars[paver_i % 2]
                    paver_i += 1
                    var_fixed += 1
        fp.write_text(json.dumps(data, separators=(",", ":")))

    print(f"CLAMP DONE: clamped={clamped}, var_fixed={var_fixed}")


if __name__ == "__main__":
    main()
