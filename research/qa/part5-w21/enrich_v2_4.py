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

TARGET_CHUNKS = {"c0_14", "c0_16", "c2_14", "c2_15", "c3_15", "c3_16", "c4_14", "c4_16"}

FLOWERBEDS = [
    ("vegetation.flowerbed.marigold_corner", "auto"),
    ("vegetation.flowerbed.hibiscus_bed_2m", "auto"),
    ("vegetation.flowerbed.canna_lily_2m", "auto"),
    ("vegetation.flowerbed.lantana_1m", "auto"),
    ("vegetation.flowerbed.petunia_1m", "auto"),
    ("vegetation.flowerbed.sadabahar_1m", "auto"),
]

BENCHES = [
    ("street.bench.castiron.garden.a", "heritage_bottle_green"),
    ("street.bench.castiron.garden.a", "gunmetal_teak"),
    ("street.bench.castiron.garden.a", "royal_maroon"),
    ("street.bench.castiron.garden.a", "verdigris_aged"),
]

MICROS = [
    ("micro_details.ground.bollard.steel_chipped.upright", "traffic_yellow"),
    ("micro_details.ground.drain_cover.nali_slab.a", "mossy_grey"),
    ("micro_details.ground.curb_ramp.steel_plate.a", "auto"),
    ("micro_details.bundle.bazaar_entrance_fixtures.a", "auto"),
]

TREES = [
    ("vegetation.tree.date_palm.single", "auto"),
    ("vegetation.tree.amaltas.park", "auto"),
    ("vegetation.tree.arjuna.avenue", "auto"),
    ("vegetation.tree.neem.mature", "auto"),
]

def max_slope_delta(x, z, half_w=2.0):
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
    if cname not in TARGET_CHUNKS:
        continue
    data = json.load(open(fn))
    pls = data["placements"]

    cx_i, cz_i = [int(v) for v in cname[1:].split("_")]
    x_min, x_max = -4000.0 + cx_i * 400.0 + 14.0, -4000.0 + (cx_i + 1) * 400.0 - 14.0
    z_min, z_max = -4000.0 + cz_i * 400.0 + 14.0, -4000.0 + (cz_i + 1) * 400.0 - 14.0

    bldgs = [(p["pos"][0], p["pos"][2]) for p in pls if p.get("src", "").startswith("b")]
    roads_4l = [(p["pos"][0], p["pos"][2]) for p in pls if "4l_" in p["ref"]]
    roads_other = [(p["pos"][0], p["pos"][2]) for p in pls if p["ref"].startswith("roads.") and "4l_" not in p["ref"]]
    solids = [
        (p["pos"][0], p["pos"][2])
        for p in pls
        if not p["ref"].startswith(("handmade_p5w21.paving", "handmade_p5w21.light.street_pool", "roads."))
    ]

    anchors = [p for p in pls if p["ref"].startswith(("roads.seg.", "roads.mark."))]
    added_here = 0
    max_per_chunk = 32

    for idx, rd in enumerate(anchors):
        if added_here >= max_per_chunk:
            break
        rx, ry, rz = rd["pos"]
        ang = math.radians(rd.get("rotY", 0.0))
        px_u, pz_u = math.cos(ang), -math.sin(ang)
        side = 1.0 if (idx % 2 == 0) else -1.0

        slot = added_here % 4
        is_tree = (slot == 3)
        dist = (12.5 if "4l_" in rd["ref"] else 9.0) if is_tree else (10.5 if "4l_" in rd["ref"] else 7.2)
        nx = rx + side * px_u * dist
        nz = rz + side * pz_u * dist

        if not (x_min <= nx <= x_max and z_min <= nz <= z_max):
            continue
        if max_slope_delta(nx, nz, 2.0) > 0.14:
            continue

        b_clr = 12.5 if is_tree else 9.5
        r4_clr = 11.5 if is_tree else 9.5
        r2_clr = 9.0 if is_tree else 6.8
        s_clr = 7.5 if is_tree else 5.5

        if any(math.hypot(nx - bx, nz - bz) < b_clr for bx, bz in bldgs):
            continue
        if any(math.hypot(nx - r4x, nz - r4z) < r4_clr for r4x, r4z in roads_4l):
            continue
        if any(math.hypot(nx - r2x, nz - r2z) < r2_clr for r2x, r2z in roads_other):
            continue
        if any(math.hypot(nx - sx, nz - sz) < s_clr for sx, sz in solids):
            continue

        if slot == 0:
            ref, var = FLOWERBEDS[(idx + added_here) % len(FLOWERBEDS)]
            why = f"V2.4 kerbside flowering bed along {cname} footpath"
        elif slot == 1:
            ref, var = BENCHES[(idx + added_here) % len(BENCHES)]
            why = f"V2.4 pedestrian cast-iron bench along {cname} avenue"
        elif slot == 2:
            ref, var = MICROS[(idx + added_here) % len(MICROS)]
            why = f"V2.4 Jaipur street micro-detail along {cname} kerb"
        else:
            ref, var = TREES[(idx + added_here) % len(TREES)]
            why = f"V2.4 roadside avenue shade tree along {cname} corridor"

        ny = round(hf.height(nx, nz), 3)
        rot = round((rd.get("rotY", 0.0) + (added_here * 37.0)) % 360.0, 1)
        pls.append({
            "ref": ref,
            "pos": [round(nx, 3), ny, round(nz, 3)],
            "rotY": rot,
            "scale": [1.0, 1.0, 1.0],
            "src": "new",
            "why": why,
            "variant": var,
        })
        solids.append((nx, nz))
        added_here += 1
        total_added += 1

    if added_here > 0:
        data["placements"] = pls
        with open(fn, "w") as f:
            json.dump(data, f, separators=(",", ":"))
    print(f"{cname}: +{added_here} street-life items")

print(f"V2.4 street-life enrichment complete: +{total_added} items across {len(TARGET_CHUNKS)} chunks.")
