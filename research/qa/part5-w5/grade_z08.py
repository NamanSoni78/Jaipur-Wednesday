#!/usr/bin/env python3
"""Exact mirror of rust/crates/jw-bake --grade for z08 (plus per-chunk breakdown)."""
import json, math, os, struct, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
CHUNKS = ["c14_3", "c14_4", "c15_3", "c15_4", "c16_3", "c16_4"]
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18
LIFT = 0.02

with open(f"{ROOT}/public/world/manifest.json") as f:
    manifest = json.load(f)
RES = int(manifest["heightmap"]["res"])
SIZE_M = float(manifest["sizeM"])
with open(f"{ROOT}/public/world/heightmap.bin", "rb") as f:
    H_DATA = struct.unpack(f"<{RES*RES}H", f.read())

def height_at(x, z):
    half = SIZE_M / 2.0
    fx = ((x + half) / SIZE_M) * (RES - 1)
    fz = ((z + half) / SIZE_M) * (RES - 1)
    cx = min(RES - 2, max(0, int(math.floor(fx))))
    cz = min(RES - 2, max(0, int(math.floor(fz))))
    tx = min(1.0, max(0.0, fx - cx))
    tz = min(1.0, max(0.0, fz - cz))
    i = cz * RES + cx
    a, b, c, e = H_DATA[i], H_DATA[i + 1], H_DATA[i + RES], H_DATA[i + RES + 1]
    top = a + (b - a) * tx
    bot = c + (e - c) * tx
    return (top + (bot - top) * tz) / 100.0

def ground_mesh_height_at(x, z, chunk_size=400.0, grid_n=51):
    half = SIZE_M / 2.0
    grid_chunks = max(1, round(SIZE_M / chunk_size))
    ci = max(0, min(grid_chunks - 1, int(math.floor((x + half) / chunk_size))))
    cj = max(0, min(grid_chunks - 1, int(math.floor((z + half) / chunk_size))))
    x0 = -half + ci * chunk_size
    z0 = -half + cj * chunk_size
    step = chunk_size / (grid_n - 1)
    gx = max(0, min(grid_n - 2, int(math.floor((x - x0) / step))))
    gz = max(0, min(grid_n - 2, int(math.floor((z - z0) / step))))
    lx = max(0.0, min(1.0, (x - (x0 + gx * step)) / step))
    lz = max(0.0, min(1.0, (z - (z0 + gz * step)) / step))
    vx0 = x0 + gx * step
    vz0 = z0 + gz * step
    y00 = height_at(vx0, vz0) + LIFT
    y10 = height_at(vx0 + step, vz0) + LIFT
    y01 = height_at(vx0, vz0 + step) + LIFT
    y11 = height_at(vx0 + step, vz0 + step) + LIFT
    if lx + lz <= 1.0:
        return y00 + lx * (y10 - y00) + lz * (y01 - y00)
    return y11 + (1.0 - lx) * (y01 - y11) + (1.0 - lz) * (y10 - y11)

def grade_sample(pos, rot_deg, size):
    x, y, z = pos
    w, top, d = size
    rad = math.radians(rot_deg)
    c, s = math.cos(rad), math.sin(rad)
    dem = height_at(x, z)
    surf = ground_mesh_height_at(x, z)
    base_delta = y - dem
    center = y + top - surf
    low = center
    high = center
    if w > 0 or d > 0:
        for a in range(-2, 3):
            for b in range(-2, 3):
                u = a * w * 0.25
                v = b * d * 0.25
                delta = y + top - ground_mesh_height_at(x + c * u + s * v, z - s * u + c * v)
                if delta < low: low = delta
                if delta > high: high = delta
    return dem, surf, base_delta, center, low, high

with open(f"{ROOT}/public/assets/objects/index.json") as f:
    index = json.load(f)["objects"]

slab_cache = {}
def get_slab(ref):
    if ref in slab_cache:
        return slab_cache[ref]
    info = index.get(ref)
    if not info or not ref.startswith("roads.seg."):
        slab_cache[ref] = None
        return None
    cat = info["category"]
    with open(f"{ROOT}/public/assets/objects/catalog/{cat}/{ref}.json") as f:
        rec = json.load(f)
    p0 = rec["parts"][0] if rec.get("parts") else None
    if p0 and p0.get("op") == "box" and len(p0.get("size", [])) >= 3:
        pos = p0.get("pos", [0, 0, 0])
        sz = p0["size"]
        slab_cache[ref] = [sz[0], pos[1] + sz[1] * 0.5, sz[2]]
    else:
        slab_cache[ref] = None
    return slab_cache[ref]

def get_scale(p):
    sc = p.get("scale", 1.0)
    if isinstance(sc, (int, float)):
        return [float(sc), float(sc), float(sc)]
    return [float(sc[0]), float(sc[1]), float(sc[2])]

def audit():
    totals = {
        "zone": "z08", "roads": 0, "centerBuried": 0, "anyBuried": 0, "allBuried": 0,
        "centerFloat": 0, "anyFloat": 0, "pivotOver10cm": 0,
        "roots": 0, "rootBuried": 0, "rootFloat": 0,
        "footpaths": 0, "fpBuried": 0, "fpFloat": 0,
        "chunks": {}
    }
    worst_roads = []
    worst_roots = []
    for ck in CHUNKS:
        path = f"{ROOT}/public/world/part2/z08/chunks/{ck}.json"
        with open(path) as f:
            data = json.load(f)
        pls = data["placements"]
        row = {
            "placements": len(pls), "roads": 0, "centerBuried": 0, "anyBuried": 0, "allBuried": 0,
            "centerFloat": 0, "anyFloat": 0, "roots": 0, "rootBuried": 0, "rootFloat": 0,
            "footpaths": 0, "fpBuried": 0, "fpFloat": 0,
        }
        for idx, p in enumerate(pls):
            ref = p["ref"]
            pos = p["pos"]
            rot = float(p.get("rotY", 0.0))
            sc = get_scale(p)
            slab = get_slab(ref)
            info = index.get(ref, {})
            cat = info.get("category", "")
            if slab is not None:
                sz = [slab[0]*sc[0], slab[1]*sc[1], slab[2]*sc[2]]
                dem, surf, bd, center, low, high = grade_sample(pos, rot, sz)
                row["roads"] += 1
                if center < ROAD_LOW: row["centerBuried"] += 1
                if low < ROAD_LOW: row["anyBuried"] += 1
                if high < ROAD_LOW: row["allBuried"] += 1
                if center > HIGH: row["centerFloat"] += 1
                if high > HIGH: row["anyFloat"] += 1
                if abs(bd) > 0.1: totals["pivotOver10cm"] += 1
                if center < ROAD_LOW or low < ROAD_LOW or center > HIGH or high > HIGH:
                    worst_roads.append((ck, idx, ref, round(center, 3), round(low, 3), round(high, 3), round(pos[0],1), round(pos[2],1)))
            elif ref.startswith("roads.footpath."):
                bbox = info.get("bbox", [2, 0.12, 5])
                sz = [bbox[0]*sc[0], bbox[1]*sc[1], bbox[2]*sc[2]]
                dem, surf, bd, center, low, high = grade_sample(pos, rot, sz)
                row["footpaths"] += 1
                if center < ROAD_LOW: row["fpBuried"] += 1
                if center > HIGH: row["fpFloat"] += 1
            elif cat in ("vegetation", "vehicles") or ref.startswith("lights.post.") or ref.startswith("handmade_z08.bldg."):
                dem, surf, bd, center, low, high = grade_sample(pos, rot, [0.0, 0.0, 0.0])
                row["roots"] += 1
                if center < ROOT_LOW:
                    row["rootBuried"] += 1
                    worst_roots.append((ck, idx, ref, round(center, 3), round(pos[0],1), round(pos[2],1)))
                if center > HIGH:
                    row["rootFloat"] += 1
                    worst_roots.append((ck, idx, ref, round(center, 3), round(pos[0],1), round(pos[2],1)))
        totals["chunks"][ck] = row
        for k in ("roads","centerBuried","anyBuried","allBuried","centerFloat","anyFloat","roots","rootBuried","rootFloat","footpaths","fpBuried","fpFloat"):
            totals[k] += row[k]
    if "--json" in sys.argv:
        print(json.dumps(totals, indent=2))
    else:
        print("z08 Grade Audit (exact mirror of jw-bake --grade: B < -1cm, F > +18cm, rootB < -12cm, rootF > +18cm)")
        print(f"{'chunk':<7} {'total':>6} {'roads':>5} {'Bmid':>5} {'Bany':>5} {'Ball':>5} {'Fmid':>5} {'Fany':>5} | {'roots':>5} {'rootB':>5} {'rootF':>5} | {'fp':>4} {'fpB':>4} {'fpF':>4}")
        for ck in CHUNKS:
            r = totals["chunks"][ck]
            print(f"{ck:<7} {r['placements']:>6} {r['roads']:>5} {r['centerBuried']:>5} {r['anyBuried']:>5} {r['allBuried']:>5} {r['centerFloat']:>5} {r['anyFloat']:>5} | {r['roots']:>5} {r['rootBuried']:>5} {r['rootFloat']:>5} | {r['footpaths']:>4} {r['fpBuried']:>4} {r['fpFloat']:>4}")
        t = totals
        print("-" * 92)
        print(f"{'TOTAL':<7} {sum(c['placements'] for c in t['chunks'].values()):>6} {t['roads']:>5} {t['centerBuried']:>5} {t['anyBuried']:>5} {t['allBuried']:>5} {t['centerFloat']:>5} {t['anyFloat']:>5} | {t['roots']:>5} {t['rootBuried']:>5} {t['rootFloat']:>5} | {t['footpaths']:>4} {t['fpBuried']:>4} {t['fpFloat']:>4}")
        if worst_roads:
            print(f"\nSample road issues ({len(worst_roads)} total):")
            for w in sorted(worst_roads, key=lambda x: x[4])[:12]:
                print(" ", w)
        if worst_roots:
            print(f"\nSample root issues ({len(worst_roots)} total):")
            for w in sorted(worst_roots, key=lambda x: abs(x[3]), reverse=True)[:12]:
                print(" ", w)

if __name__ == "__main__":
    audit()
