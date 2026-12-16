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
chunks = sorted(glob.glob("public/world/part2/z26/chunks/c*.json"))

moved_mithai = 0
fixed_g6a = 0
removed_sloped_aprons = 0
removed_low_fascias = 0
paver_variants = [f"handmade_p5w21.paving.sidewalk_paver_10m.{c}" for c in "abcdef"]

def max_slope_delta(x, z, half_w=4.0):
    hs = [
        hf.height(x, z),
        hf.height(x - half_w, z - half_w),
        hf.height(x + half_w, z - half_w),
        hf.height(x - half_w, z + half_w),
        hf.height(x + half_w, z + half_w),
    ]
    return max(hs) - min(hs)

for fn in chunks:
    cname = Path(fn).stem
    data = json.load(open(fn))
    pls = data["placements"]
    new_pls = []
    changed = False

    bldgs = [(p["pos"][0], p["pos"][2]) for p in pls if p.get("src", "").startswith("b")]

    wall_i = 0
    light_i = 0
    pv_i = 0

    for p in pls:
        ref = p["ref"]
        x, y, z = p["pos"]

        # 1. Remove flat urban_apron_8m on slopes > 0.08m (eliminates grey triangle edge poke-out)
        if ref.startswith("handmade_p5w21.paving.urban_apron_8m"):
            if max_slope_delta(x, z, 4.0) > 0.08:
                removed_sloped_aprons += 1
                changed = True
                continue

        # 2. Remove ground-level stray shopfront_fascia_6m not mounted on a building facade
        if ref.startswith("handmade_p5w21.light.shopfront_fascia_6m"):
            h = hf.height(x, z)
            near_bldg = any(math.hypot(x - bx, z - bz) < 9.0 for bx, bz in bldgs)
            if (y - h < 1.8) or (not near_bldg):
                removed_low_fascias += 1
                changed = True
                continue

        # 3. Move stray mithai counter off 4-lane road centerline in c3_15 onto north sidewalk
        if cname == "c3_15" and ref == "market.shop.counter.marble.a":
            if -2566 <= x <= -2558 and 2234 <= z <= 2241:
                nx, nz = x, 2228.5
                ny = round(hf.height(nx, nz) + 0.02, 3)
                p["pos"] = [round(nx, 3), ny, nz]
                moved_mithai += 1
                changed = True

        # 4. Fix G6a uniform-repetition warnings cleanly with zero overlaps
        if cname == "c0_14":
            if ref == "handmade_p5w21.wall.colony_compound_10m.a":
                if wall_i % 3 == 1:
                    p["rotY"] = round((p["rotY"] + 180.0) % 360.0, 1)
                elif wall_i % 3 == 2:
                    p["ref"] = "handmade_p5w21.wall.temple_compound_10m.a"
                    p["variant"] = "heritage_ochre"
                wall_i += 1
                fixed_g6a += 1
                changed = True
            elif ref == "lights.post.twin.highway.warm.a":
                offset = ((light_i % 7) - 3) * 2.5
                p["rotY"] = round((p["rotY"] + offset) % 360.0, 1)
                light_i += 1
                fixed_g6a += 1
                changed = True

        if cname in ("c4_15", "c4_16") and ref.startswith("handmade_p5w21.paving.sidewalk_paver_10m."):
            p["ref"] = paver_variants[pv_i % len(paver_variants)]
            pv_i += 1
            fixed_g6a += 1
            changed = True

        new_pls.append(p)

    if changed:
        data["placements"] = new_pls
        with open(fn, "w") as f:
            json.dump(data, f, separators=(",", ":"))

print(
    f"V2.2 polish complete: moved_mithai={moved_mithai}, fixed_g6a={fixed_g6a}, "
    f"removed_sloped_aprons={removed_sloped_aprons}, removed_low_fascias={removed_low_fascias}"
)
