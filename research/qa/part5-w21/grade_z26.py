#!/usr/bin/env python3
"""Exact Python mirror of rust/crates/jw-bake/src/world.rs::grade() for z26.

Computes exact buried/floating/slope-clipped metrics for road slabs and rooted
placements in z26 (plus z_vibes overlay inside z26) against public/world/heightmap.bin.
"""
import argparse
import glob
import json
import math
import os
import struct
import sys

LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18
CHUNK_M = 400.0
SEGMENTS = 50
STEPS = SEGMENTS + 1  # 51
STEP_M = CHUNK_M / SEGMENTS  # 8.0


class Heightfield:
    def __init__(self, bin_path: str, n: int, side: float):
        with open(bin_path, "rb") as f:
            raw = f.read()
        expected = n * n * 2
        if len(raw) != expected:
            raise ValueError(f"Expected {expected} bytes, got {len(raw)}")
        self.n = n
        self.side = side
        self.half = side * 0.5
        self.data = struct.unpack(f"<{n*n}H", raw)

    def height(self, x: float, z: float) -> float:
        n = self.n
        fx = (x + self.half) / self.side * (n - 1)
        fz = (z + self.half) / self.side * (n - 1)
        fx = max(0.0, min(float(n - 1), fx))
        fz = max(0.0, min(float(n - 1), fz))
        x0 = int(math.floor(fx))
        z0 = int(math.floor(fz))
        x1 = min(x0 + 1, n - 1)
        z1 = min(z0 + 1, n - 1)
        tx = fx - x0
        tz = fz - z0
        h00 = self.data[z0 * n + x0] * 0.01
        h10 = self.data[z0 * n + x1] * 0.01
        h01 = self.data[z1 * n + x0] * 0.01
        h11 = self.data[z1 * n + x1] * 0.01
        h0 = h00 + (h10 - h00) * tx
        h1 = h01 + (h11 - h01) * tx
        return h0 + (h1 - h0) * tz

    def surface(self, x: float, z: float, tile: float = CHUNK_M, steps: int = STEPS) -> float:
        seg = steps - 1
        step = tile / seg
        cx = math.floor(x / tile) * tile
        cz = math.floor(z / tile) * tile
        lx = max(0.0, min(tile, x - cx))
        lz = max(0.0, min(tile, z - cz))
        ix = min(int(math.floor(lx / step)), seg - 1)
        iz = min(int(math.floor(lz / step)), seg - 1)
        u = (lx - ix * step) / step
        v = (lz - iz * step) / step
        x0 = cx + ix * step
        z0 = cz + iz * step
        x1 = x0 + step
        z1 = z0 + step
        h00 = self.height(x0, z0)
        h10 = self.height(x1, z0)
        h01 = self.height(x0, z1)
        h11 = self.height(x1, z1)
        if u + v <= 1.0:
            h = h00 + (h10 - h00) * u + (h01 - h00) * v
        else:
            h = h11 + (h01 - h11) * (1.0 - u) + (h10 - h11) * (1.0 - v)
        return h + LIFT

    def ground(self, x: float, z: float) -> float:
        return self.surface(x, z, CHUNK_M, STEPS)

    def grade(self, pos, degrees: float, slab):
        x, y, z = pos
        w, top, d = slab
        dem = self.height(x, z)
        surf = self.ground(x, z)
        center = y + top - surf
        low = center
        high = center
        if w > 0.0 or d > 0.0:
            rad = math.radians(degrees)
            s = math.sin(rad)
            c = math.cos(rad)
            for i in range(-2, 3):
                for j in range(-2, 3):
                    u = i * w * 0.25
                    v = j * d * 0.25
                    delta = y + top - self.ground(x + c * u + s * v, z - s * u + c * v)
                    if delta < low:
                        low = delta
                    if delta > high:
                        high = delta
        return {
            "dem": dem,
            "surface": surf,
            "base_delta": y - dem,
            "center": center,
            "low": low,
            "high": high,
        }


def load_slabs(root="public/assets/objects"):
    with open(os.path.join(root, "index.json")) as f:
        idx = json.load(f)
    slabs = {}
    for oid, meta in idx["objects"].items():
        if not oid.startswith("roads.seg."):
            continue
        cat = meta["category"]
        p = os.path.join(root, "catalog", cat, f"{oid}.json")
        with open(p) as f:
            rec = json.load(f)
        parts = rec.get("parts") or []
        if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
            part = parts[0]
            sz = part["size"]
            pos = part.get("pos", [0.0, 0.0, 0.0])
            slabs[oid] = [float(sz[0]), float(pos[1]) + float(sz[1]) * 0.5, float(sz[2])]
    return slabs


def parse_scale(sc):
    if sc is None:
        return [1.0, 1.0, 1.0]
    if isinstance(sc, (int, float)):
        return [float(sc), float(sc), float(sc)]
    if isinstance(sc, list) and len(sc) >= 3:
        return [float(sc[0]), float(sc[1]), float(sc[2])]
    return [1.0, 1.0, 1.0]


def is_rooted(ref: str) -> bool:
    if ref.startswith("vegetation.") or ref.startswith("vehicles.") or ref.startswith("lights.post."):
        return True
    if ref.startswith("handmade_") and ".bldg." in ref:
        return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zone", default="z26")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    with open("public/world/manifest.json") as f:
        manifest = json.load(f)
    hf = Heightfield(
        "public/world/heightmap.bin",
        int(manifest["heightmap"]["res"]),
        float(manifest["sizeM"]),
    )
    slabs = load_slabs()

    chunk_files = sorted(glob.glob(f"public/world/part2/{args.zone}/chunks/c*.json"))
    totals = {
        "placements": 0,
        "road_slabs": 0,
        "road_buried_center": 0,
        "road_buried_edge": 0,
        "road_floating": 0,
        "road_bad": 0,
        "roots": 0,
        "root_buried": 0,
        "root_floating": 0,
        "root_bad": 0,
        "min_road_low": 999.0,
        "max_road_high": -999.0,
        "min_root": 999.0,
        "max_root": -999.0,
    }
    per_chunk = []
    worst_roads = []
    worst_roots = []

    for cf in chunk_files:
        with open(cf) as f:
            data = json.load(f)
        ck = data["chunk"]
        cstats = {
            "chunk": ck,
            "placements": len(data["placements"]),
            "road_slabs": 0,
            "road_buried_center": 0,
            "road_buried_edge": 0,
            "road_floating": 0,
            "road_bad": 0,
            "roots": 0,
            "root_buried": 0,
            "root_floating": 0,
            "root_bad": 0,
        }
        totals["placements"] += len(data["placements"])
        for p in data["placements"]:
            ref = p["ref"]
            pos = p["pos"]
            rotY = float(p.get("rotY", 0.0))
            sc = parse_scale(p.get("scale"))
            if ref in slabs:
                sb = slabs[ref]
                slab = [sb[0] * sc[0], sb[1] * sc[1], sb[2] * sc[2]]
                g = hf.grade(pos, rotY, slab)
                cstats["road_slabs"] += 1
                totals["road_slabs"] += 1
                if g["low"] < totals["min_road_low"]:
                    totals["min_road_low"] = g["low"]
                if g["high"] > totals["max_road_high"]:
                    totals["max_road_high"] = g["high"]
                buried_c = g["center"] < ROAD_LOW
                buried_e = g["low"] < ROAD_LOW
                flt = g["high"] > HIGH
                if buried_c:
                    cstats["road_buried_center"] += 1
                    totals["road_buried_center"] += 1
                if buried_e:
                    cstats["road_buried_edge"] += 1
                    totals["road_buried_edge"] += 1
                if flt:
                    cstats["road_floating"] += 1
                    totals["road_floating"] += 1
                if buried_e or flt:
                    cstats["road_bad"] += 1
                    totals["road_bad"] += 1
                    worst_roads.append((min(g["low"], HIGH - g["high"]), ck, ref, pos, round(g["low"], 3), round(g["center"], 3), round(g["high"], 3)))
            elif is_rooted(ref):
                g = hf.grade(pos, rotY, [0.0, 0.0, 0.0])
                cstats["roots"] += 1
                totals["roots"] += 1
                if g["center"] < totals["min_root"]:
                    totals["min_root"] = g["center"]
                if g["center"] > totals["max_root"]:
                    totals["max_root"] = g["center"]
                buried = g["center"] < ROOT_LOW
                flt = g["center"] > HIGH
                if buried:
                    cstats["root_buried"] += 1
                    totals["root_buried"] += 1
                if flt:
                    cstats["root_floating"] += 1
                    totals["root_floating"] += 1
                if buried or flt:
                    cstats["root_bad"] += 1
                    totals["root_bad"] += 1
                    worst_roots.append((abs(g["center"]), ck, ref, pos, round(g["center"], 3)))
        per_chunk.append(cstats)

    worst_roads.sort(key=lambda x: x[0])
    worst_roots.sort(key=lambda x: -x[0])

    road_pct = 100.0 * totals["road_bad"] / max(1, totals["road_slabs"])
    root_pct = 100.0 * totals["root_bad"] / max(1, totals["roots"])
    out = {
        "zone": args.zone,
        "totals": totals,
        "road_bad_pct": round(road_pct, 2),
        "root_bad_pct": round(root_pct, 2),
        "per_chunk": per_chunk,
        "worst_roads_top10": worst_roads[:10],
        "worst_roots_top10": worst_roots[:10],
    }
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"=== GRADE REPORT: {args.zone} ===")
        print(f"Placements: {totals['placements']}")
        print(f"Road slabs: {totals['road_slabs']} | buried_center={totals['road_buried_center']} buried_edge={totals['road_buried_edge']} floating={totals['road_floating']} bad={totals['road_bad']} ({road_pct:.2f}%) | range=[{totals['min_road_low']:.3f}, {totals['max_road_high']:.3f}]")
        print(f"Rooted:     {totals['roots']} | buried={totals['root_buried']} floating={totals['root_floating']} bad={totals['root_bad']} ({root_pct:.2f}%) | range=[{totals['min_root']:.3f}, {totals['max_root']:.3f}]")
        print("\nPer-chunk breakdown:")
        print(f"{'Chunk':<8} {'Total':>6} {'RdSlb':>6} {'RdBurC':>6} {'RdBurE':>6} {'RdFlt':>6} {'RdBad':>6} {'Roots':>6} {'RtBur':>6} {'RtFlt':>6}")
        for c in per_chunk:
            print(f"{c['chunk']:<8} {c['placements']:>6} {c['road_slabs']:>6} {c['road_buried_center']:>6} {c['road_buried_edge']:>6} {c['road_floating']:>6} {c['road_bad']:>6} {c['roots']:>6} {c['root_buried']:>6} {c['root_floating']:>6}")
        if worst_roads:
            print("\nWorst 5 road slabs:")
            for r in worst_roads[:5]:
                print(" ", r[1:])
        if worst_roots:
            print("\nWorst 5 rooted placements:")
            for r in worst_roots[:5]:
                print(" ", r[1:])


if __name__ == "__main__":
    main()
