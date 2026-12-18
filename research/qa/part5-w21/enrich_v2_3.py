import glob
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grade_z26 import Heightfield

manifest = json.load(open("public/world/manifest.json"))
hf = Heightfield(
    "public/world/heightmap.bin",
    int(manifest["heightmap"]["res"]),
    float(manifest["sizeM"]),
)

def max_slope_delta(x, z, half_w=2.5):
    hs = [
        hf.height(x, z),
        hf.height(x - half_w, z - half_w),
        hf.height(x + half_w, z - half_w),
        hf.height(x - half_w, z + half_w),
        hf.height(x + half_w, z + half_w),
    ]
    return max(hs) - min(hs)

total_added = 0
for fn in sorted(glob.glob("public/world/part2/z26/chunks/c*.json")):
    cname = Path(fn).stem
    data = json.load(open(fn))
    pls = data["placements"]

    existing_pools = [(p["pos"][0], p["pos"][2]) for p in pls if p["ref"] == "handmade_p5w21.light.street_pool_warm.a"]
    lamps = [p for p in pls if p["ref"].startswith("lights.post.")]

    added_here = 0
    for idx, lp in enumerate(lamps):
        if added_here >= 18:
            break
        lx, ly, lz = lp["pos"]
        if any(math.hypot(lx - px, lz - pz) < 22.0 for px, pz in existing_pools):
            continue
        if max_slope_delta(lx, lz, 2.5) > 0.14:
            continue
        h = hf.height(lx, lz)
        # Keep strictly inside qa_zones G3b [h+0.015, h+0.24]
        py = round(h + 0.035, 3)
        variant = "sodium_amber" if (idx % 2 == 0) else "led_warm"
        pls.append({
            "ref": "handmade_p5w21.light.street_pool_warm.a",
            "pos": [round(lx, 3), py, round(lz, 3)],
            "rotY": round((idx * 41.0 + added_here * 17.0) % 360.0, 1),
            "scale": [1.0, 1.0, 1.0],
            "src": "new",
            "why": f"V2.3 warm night light pool beneath {lp['ref']} in {cname}",
            "variant": variant,
        })
        existing_pools.append((lx, lz))
        added_here += 1
        total_added += 1

    if added_here > 0:
        data["placements"] = pls
        with open(fn, "w") as f:
            json.dump(data, f, separators=(",", ":"))

print(f"V2.3 night lighting enrichment: added {total_added} warm street light pools across z26.")
