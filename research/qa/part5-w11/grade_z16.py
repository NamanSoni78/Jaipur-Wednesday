#!/usr/bin/env python3
"""Exact jw-bake --grade ground-war audit for z16 (Bani Park & Subhash Chowk)."""

import json
import math
import struct
from pathlib import Path

ROOT = Path("/dev/shm/jw-w11")
CHUNKS_DIR = ROOT / "public/world/part2/z16/chunks"
INDEX_PATH = ROOT / "public/assets/objects/index.json"
HEIGHTMAP_PATH = ROOT / "public/world/heightmap.bin"
CHUNKS = [f"c{cx}_{cz}" for cx in range(12, 17) for cz in range(9, 12)]

WORLD_MIN = -4000.0
WORLD_SIZE = 8000.0
CHUNK_SIZE = 400.0
HM_N = 1024
GRID_N = 51

HM = struct.unpack(f"<{HM_N * HM_N}H", HEIGHTMAP_PATH.read_bytes())


def bilinear_height_at(x: float, z: float) -> float:
    u = max(0.0, min(HM_N - 1.0001, (x - WORLD_MIN) / WORLD_SIZE * (HM_N - 1)))
    v = max(0.0, min(HM_N - 1.0001, (z - WORLD_MIN) / WORLD_SIZE * (HM_N - 1)))
    ix, iz = int(u), int(v)
    fx, fz = u - ix, v - iz
    h00 = HM[iz * HM_N + ix] * 0.01
    h10 = HM[iz * HM_N + ix + 1] * 0.01
    h01 = HM[(iz + 1) * HM_N + ix] * 0.01
    h11 = HM[(iz + 1) * HM_N + ix + 1] * 0.01
    return (h00 * (1 - fx) + h10 * fx) * (1 - fz) + (h01 * (1 - fx) + h11 * fx) * fz


def ground_mesh_height_at(x: float, z: float) -> float:
    cx = math.floor((x - WORLD_MIN) / CHUNK_SIZE)
    cz = math.floor((z - WORLD_MIN) / CHUNK_SIZE)
    x0 = WORLD_MIN + cx * CHUNK_SIZE
    z0 = WORLD_MIN + cz * CHUNK_SIZE
    segs = GRID_N - 1
    cell = CHUNK_SIZE / segs
    lx = max(0.0, min(CHUNK_SIZE - 1e-4, x - x0))
    lz = max(0.0, min(CHUNK_SIZE - 1e-4, z - z0))
    gx = min(segs - 1, int(lx / cell))
    gz = min(segs - 1, int(lz / cell))
    fx = (lx - gx * cell) / cell
    fz = (lz - gz * cell) / cell
    vx0, vx1 = x0 + gx * cell, x0 + (gx + 1) * cell
    vz0, vz1 = z0 + gz * cell, z0 + (gz + 1) * cell
    h00 = bilinear_height_at(vx0, vz0)
    h10 = bilinear_height_at(vx1, vz0)
    h01 = bilinear_height_at(vx0, vz1)
    h11 = bilinear_height_at(vx1, vz1)
    if fx + fz <= 1.0:
        return h00 + fx * (h10 - h00) + fz * (h01 - h00)
    return h11 + (1.0 - fx) * (h01 - h11) + (1.0 - fz) * (h10 - h11)


def main():
    idx = json.loads(INDEX_PATH.read_text())
    objs = idx["objects"] if isinstance(idx, dict) and "objects" in idx else idx
    bboxes = {}
    iter_items = objs.items() if isinstance(objs, dict) else ((o["id"], o) for o in objs)
    for rid, o in iter_items:
        if o.get("bbox"):
            bboxes[rid] = [float(v) for v in o["bbox"]]

    summary = {
        "total_placements": 0, "road_slabs": 0,
        "road_buried_center": 0, "road_buried_any": 0, "road_wholly_buried": 0,
        "road_floating_center": 0, "road_floating_any": 0,
        "roots_total": 0, "roots_buried": 0, "roots_floating": 0,
        "buildings_total": 0, "buildings_buried": 0, "buildings_floating": 0,
    }
    per_chunk = {}
    for cid in CHUNKS:
        doc = json.loads((CHUNKS_DIR / f"{cid}.json").read_text())
        cstats = {k: 0 for k in summary}
        for p in doc["placements"]:
            ref = p["ref"]
            x, y, z = float(p["pos"][0]), float(p["pos"][1]), float(p["pos"][2])
            sc = p.get("scale", 1.0)
            sx, sy, sz = (float(sc), float(sc), float(sc)) if isinstance(sc, (int, float)) else (float(sc[0]), float(sc[1]), float(sc[2]))
            bb = bboxes.get(ref, [1.0, 1.0, 1.0])
            w, h, d = bb[0] * sx, bb[1] * sy, bb[2] * sz
            hm = ground_mesh_height_at(x, z)
            cstats["total_placements"] += 1
            if ref.startswith("roads."):
                cstats["road_slabs"] += 1
                slab_top = y + min(h, 0.12)
                rad = math.radians(float(p.get("rotY", 0.0)))
                co, si = math.cos(rad), math.sin(rad)
                pts = [(0.0, 0.0)]
                for dx in (-w * 0.48, w * 0.48):
                    for dz in (-d * 0.48, d * 0.48):
                        pts.append((dx * co - dz * si, dx * si + dz * co))
                deltas = [slab_top - ground_mesh_height_at(x + ox, z + oz) for ox, oz in pts]
                if deltas[0] < 0.0: cstats["road_buried_center"] += 1
                if any(dl < 0.0 for dl in deltas): cstats["road_buried_any"] += 1
                if all(dl < 0.0 for dl in deltas): cstats["road_wholly_buried"] += 1
                if deltas[0] > 0.18: cstats["road_floating_center"] += 1
                if any(dl > 0.18 for dl in deltas): cstats["road_floating_any"] += 1
            else:
                cstats["roots_total"] += 1
                dy = y - hm
                is_bldg = ref.startswith("handmade_z16.") or (isinstance(p.get("src"), str) and p["src"].startswith("b"))
                if is_bldg: cstats["buildings_total"] += 1
                if dy < -0.05:
                    cstats["roots_buried"] += 1
                    if is_bldg: cstats["buildings_buried"] += 1
                elif dy > 0.25:
                    cstats["roots_floating"] += 1
                    if is_bldg: cstats["buildings_floating"] += 1
        per_chunk[cid] = cstats
        for k in summary: summary[k] += cstats[k]
    print(json.dumps({"summary": summary, "per_chunk": per_chunk}, indent=2))


if __name__ == "__main__":
    main()
