#!/usr/bin/env python3
"""Exact V0.21 grade / burial / floating auditor for Zone z29.
Matches src/engine/terrain.ts (slabDimensions + isRoot), src/engine/heightfield.ts
(groundMeshHeightAt + grades), and src/engine/gradeOverlay.ts thresholds 1-to-1:
  - Road slabs (roads.seg.* where parts[0].op == 'box'):
      slab = [size[0], pos[1] + size[1]*0.5, size[2]]
      center = y + slab[1]*sy - groundMeshHeightAt(x, z)
      low/high over 5x5 grid (a,b in -2..2)
      buried_center: center < -0.01
      buried_worst:  low < -0.01
      wholly_buried: high < -0.01
      floating_center: center > 0.18
  - Roots (vegetation, vehicles, lights.post.*, handmade_z29.*, walls_gates.*):
      center = y - groundMeshHeightAt(x, z)
      buried:   center < -0.12
      floating: center > 0.18
"""
import json, math, os, struct, sys
from pathlib import Path

ROOT = Path(str(Path(__file__).resolve().parents[3]))
HM_PATH = ROOT / "public/world/heightmap.bin"
CAT_DIR = ROOT / "public/assets/objects/catalog"
Z29_DIR = ROOT / "public/world/part2/z29/chunks"

RES = 1024
SIZE_M = 8000.0
HALF = SIZE_M * 0.5

with open(HM_PATH, "rb") as f:
    raw = f.read()
HM = struct.unpack(f"<{RES*RES}H", raw)

def height_at(x: float, z: float) -> float:
    fx = ((x + HALF) / SIZE_M) * (RES - 1)
    fz = ((z + HALF) / SIZE_M) * (RES - 1)
    cx = min(RES - 2, max(0, int(math.floor(fx))))
    cz = min(RES - 2, max(0, int(math.floor(fz))))
    tx = min(1.0, max(0.0, fx - cx))
    tz = min(1.0, max(0.0, fz - cz))
    i = cz * RES + cx
    a = HM[i]
    b = HM[i + 1]
    c = HM[i + RES]
    e = HM[i + RES + 1]
    top = a + (b - a) * tx
    bot = c + (e - c) * tx
    return (top + (bot - top) * tz) / 100.0

def ground_mesh_height_at(x: float, z: float, chunk_size_m: float = 400.0, grid_n: int = 51) -> float:
    grid_chunks = max(1, round(SIZE_M / chunk_size_m))
    ci = max(0, min(grid_chunks - 1, int(math.floor((x + HALF) / chunk_size_m))))
    cj = max(0, min(grid_chunks - 1, int(math.floor((z + HALF) / chunk_size_m))))
    x0 = -HALF + ci * chunk_size_m
    z0 = -HALF + cj * chunk_size_m
    step = chunk_size_m / (grid_n - 1)
    gx = max(0, min(grid_n - 2, int(math.floor((x - x0) / step))))
    gz = max(0, min(grid_n - 2, int(math.floor((z - z0) / step))))
    lx = max(0.0, min(1.0, (x - (x0 + gx * step)) / step))
    lz = max(0.0, min(1.0, (z - (z0 + gz * step)) / step))
    vx0 = x0 + gx * step
    vz0 = z0 + gz * step
    y00 = height_at(vx0, vz0) + 0.02
    y10 = height_at(vx0 + step, vz0) + 0.02
    y01 = height_at(vx0, vz0 + step) + 0.02
    y11 = height_at(vx0 + step, vz0 + step) + 0.02
    if lx + lz <= 1.0:
        return y00 + lx * (y10 - y00) + lz * (y01 - y00)
    return y11 + (1.0 - lx) * (y01 - y11) + (1.0 - lz) * (y10 - y11)

def load_road_slabs():
    slabs = {}
    rdir = CAT_DIR / "roads"
    for p in rdir.glob("roads.seg.*.json"):
        with open(p) as f:
            r = json.load(f)
        parts = r.get("parts", [])
        if parts and parts[0].get("op") == "box" and "size" in parts[0]:
            sz = parts[0]["size"]
            pos = parts[0].get("pos", [0, 0, 0])
            slabs[r["id"]] = [sz[0], pos[1] + sz[1] * 0.5, sz[2]]
    return slabs

def is_root(ref: str) -> bool:
    return (
        ref.startswith("vegetation.")
        or ref.startswith("vehicles.")
        or ref.startswith("lights.post.")
        or ref.startswith("handmade_z29.")
        or ref.startswith("handmade_p5w24.")
        or ref.startswith("walls_gates.")
    )

def main():
    as_json = "--json" in sys.argv
    slabs = load_road_slabs()
    chunks = sorted(Z29_DIR.glob("c*.json"))
    totals = {
        "chunks": {},
        "total_placements": 0,
        "road_slabs": 0,
        "road_buried_center": 0,
        "road_buried_worst": 0,
        "road_wholly_buried": 0,
        "road_floating_center": 0,
        "road_floating_worst": 0,
        "roots": 0,
        "root_buried": 0,
        "root_floating": 0,
    }
    for cf in chunks:
        cname = cf.stem
        with open(cf) as f:
            data = json.load(f)
        pls = data.get("placements", [])
        st = {
            "placements": len(pls),
            "road_slabs": 0,
            "road_buried_center": 0,
            "road_buried_worst": 0,
            "road_wholly_buried": 0,
            "road_floating_center": 0,
            "road_floating_worst": 0,
            "roots": 0,
            "root_buried": 0,
            "root_floating": 0,
        }
        for p in pls:
            ref = p["ref"]
            x, y, z = p["pos"]
            rot = math.radians(p.get("rotY", 0.0))
            sc = p.get("scale", 1.0)
            if isinstance(sc, list):
                sx, sy, sz = sc
            else:
                sx = sy = sz = float(sc)
            if ref in slabs:
                slab = slabs[ref]
                w, top, d = slab[0] * sx, slab[1] * sy, slab[2] * sz
                st["road_slabs"] += 1
                gm_c = ground_mesh_height_at(x, z)
                center = y + top - gm_c
                low = center
                high = center
                c_ang, s_ang = math.cos(rot), math.sin(rot)
                for a in range(-2, 3):
                    for b in range(-2, 3):
                        u = a * w * 0.25
                        v = b * d * 0.25
                        delta = y + top - ground_mesh_height_at(x + c_ang * u + s_ang * v, z - s_ang * u + c_ang * v)
                        if delta < low: low = delta
                        if delta > high: high = delta
                if center < -0.01: st["road_buried_center"] += 1
                if low < -0.01: st["road_buried_worst"] += 1
                if high < -0.01: st["road_wholly_buried"] += 1
                if center > 0.18: st["road_floating_center"] += 1
                if high > 0.18: st["road_floating_worst"] += 1
            elif is_root(ref):
                st["roots"] += 1
                gm_c = ground_mesh_height_at(x, z)
                center = y - gm_c
                if center < -0.12: st["root_buried"] += 1
                if center > 0.18: st["root_floating"] += 1
        totals["chunks"][cname] = st
        totals["total_placements"] += st["placements"]
        for k in ["road_slabs","road_buried_center","road_buried_worst","road_wholly_buried","road_floating_center","road_floating_worst","roots","root_buried","root_floating"]:
            totals[k] += st[k]

    if as_json:
        print(json.dumps(totals, indent=2))
    else:
        print(f"{'Chunk':<7} {'Total':>6} {'Slabs':>6} {'BurC':>5} {'BurW':>5} {'WhBur':>5} {'FltC':>5} {'Roots':>6} {'RtBur':>5} {'RtFlt':>5}")
        print("-" * 68)
        for cn, st in totals["chunks"].items():
            print(f"{cn:<7} {st['placements']:>6} {st['road_slabs']:>6} {st['road_buried_center']:>5} {st['road_buried_worst']:>5} {st['road_wholly_buried']:>5} {st['road_floating_center']:>5} {st['roots']:>6} {st['root_buried']:>5} {st['root_floating']:>5}")
        print("-" * 68)
        t = totals
        pct_bc = (t["road_buried_center"] / max(1, t["road_slabs"])) * 100
        pct_fc = (t["road_floating_center"] / max(1, t["road_slabs"])) * 100
        pct_bw = (t["road_buried_worst"] / max(1, t["road_slabs"])) * 100
        print(f"{'TOTAL':<7} {t['total_placements']:>6} {t['road_slabs']:>6} {t['road_buried_center']:>5} {t['road_buried_worst']:>5} {t['road_wholly_buried']:>5} {t['road_floating_center']:>5} {t['roots']:>6} {t['root_buried']:>5} {t['root_floating']:>5}")
        print(f"\nSlab buried_center: {t['road_buried_center']}/{t['road_slabs']} ({pct_bc:.2f}%) | buried_worst: {t['road_buried_worst']} ({pct_bw:.2f}%) | floating_center: {t['road_floating_center']} ({pct_fc:.2f}%)")
        print(f"Root buried (<-12cm): {t['root_buried']}/{t['roots']} | Root floating (>+18cm): {t['root_floating']}/{t['roots']}")

if __name__ == "__main__":
    main()
