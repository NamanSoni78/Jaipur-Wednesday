#!/usr/bin/env python3
"""Exact Python mirror of rust/crates/jw-bake/src/world.rs --grade for z12.
Computes road slab burial/float (5x5 footprint vs rendered 51x51 ground mesh + 2cm lift)
and root placement burial/float (vegetation, vehicles, lights.post.*, handmade_z12.bldg.*).
"""
import argparse
import json
import math
import os
import struct
import sys

ROAD_LOW = -0.01   # -1 cm
HIGH = 0.18        # +18 cm
ROOT_LOW = -0.12   # -12 cm


class Heightfield:
    def __init__(self, path="public/world/heightmap.bin", manifest_path="public/world/manifest.json"):
        with open(manifest_path, "r") as f:
            m = json.load(f)
        self.res = int(m["heightmap"]["res"])
        self.size_m = float(m["sizeM"])
        self.half = self.size_m * 0.5
        with open(path, "rb") as f:
            raw = f.read()
        self.data = struct.unpack(f"<{self.res * self.res}H", raw)

    def height_at(self, x: float, z: float) -> float:
        res = self.res
        fx = ((x + self.half) / self.size_m) * (res - 1)
        fz = ((z + self.half) / self.size_m) * (res - 1)
        cx = min(res - 2, max(0, math.floor(fx)))
        cz = min(res - 2, max(0, math.floor(fz)))
        tx = min(1.0, max(0.0, fx - cx))
        tz = min(1.0, max(0.0, fz - cz))
        i = cz * res + cx
        a = self.data[i]
        b = self.data[i + 1]
        c = self.data[i + res]
        e = self.data[i + res + 1]
        top = a + (b - a) * tx
        bottom = c + (e - c) * tx
        return (top + (bottom - top) * tz) / 100.0

    def ground_mesh_height_at(self, x: float, z: float, chunk_size_m=400.0, grid_n=51) -> float:
        grid_chunks = max(1, round(self.size_m / chunk_size_m))
        ci = max(0, min(grid_chunks - 1, math.floor((x + self.half) / chunk_size_m)))
        cj = max(0, min(grid_chunks - 1, math.floor((z + self.half) / chunk_size_m)))
        x0 = -self.half + ci * chunk_size_m
        z0 = -self.half + cj * chunk_size_m
        step = chunk_size_m / (grid_n - 1)
        gx = max(0, min(grid_n - 2, math.floor((x - x0) / step)))
        gz = max(0, min(grid_n - 2, math.floor((z - z0) / step)))
        lx = max(0.0, min(1.0, (x - (x0 + gx * step)) / step))
        lz = max(0.0, min(1.0, (z - (z0 + gz * step)) / step))
        vx0 = x0 + gx * step
        vz0 = z0 + gz * step
        y00 = self.height_at(vx0, vz0) + 0.02
        y10 = self.height_at(vx0 + step, vz0) + 0.02
        y01 = self.height_at(vx0, vz0 + step) + 0.02
        y11 = self.height_at(vx0 + step, vz0 + step) + 0.02
        if lx + lz <= 1.0:
            return y00 + lx * (y10 - y00) + lz * (y01 - y00)
        return y11 + (1.0 - lx) * (y01 - y11) + (1.0 - lz) * (y10 - y11)

    def grade(self, pos, rot_deg: float, size):
        x, y, z = pos
        w, top, d = size
        dem = self.height_at(x, z)
        mesh = self.ground_mesh_height_at(x, z)
        base_delta = y - dem
        center = y + top - mesh
        low = center
        high = center
        if w > 0.0 or d > 0.0:
            rad = math.radians(rot_deg)
            c, s = math.cos(rad), math.sin(rad)
            for a in range(-2, 3):
                u = a * w * 0.25
                for b in range(-2, 3):
                    v = b * d * 0.25
                    delta = y + top - self.ground_mesh_height_at(x + c * u + s * v, z - s * u + c * v)
                    if delta < low:
                        low = delta
                    if delta > high:
                        high = delta
        return dem, mesh, base_delta, center, low, high


def load_catalog_meta():
    with open("public/assets/objects/index.json", "r") as f:
        idx = json.load(f)["objects"]
    slabs = {}
    cats = {}
    for oid, info in idx.items():
        cat = info["category"]
        cats[oid] = cat
        if oid.startswith("roads.seg."):
            rpath = f"public/assets/objects/catalog/{cat}/{oid}.json"
            with open(rpath, "r") as rf:
                rec = json.load(rf)
            parts = rec.get("parts") or []
            if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                p0 = parts[0]
                pos = p0.get("pos", [0.0, 0.0, 0.0])
                sz = p0["size"]
                slabs[oid] = [float(sz[0]), float(pos[1]) + float(sz[1]) * 0.5, float(sz[2])]
    return slabs, cats


def get_scale(p):
    s = p.get("scale", 1.0)
    if isinstance(s, (int, float)):
        return [float(s), float(s), float(s)]
    return [float(s[0]), float(s[1]), float(s[2])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zone", default="z12")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--per-chunk", action="store_true")
    args = ap.parse_args()

    hf = Heightfield()
    slabs, cats = load_catalog_meta()

    with open(f"public/world/part2/{args.zone}/zone.json", "r") as f:
        zmeta = json.load(f)

    totals = {
        "zone": args.zone,
        "roads": 0, "centerBuried": 0, "anyBuried": 0, "allBuried": 0,
        "centerFloat": 0, "anyFloat": 0, "pivotOver10cm": 0,
        "roots": 0, "rootBuried": 0, "rootFloat": 0,
        "deepest": None, "highest": None,
        "chunks": {}
    }

    for ck in zmeta["chunks"]:
        cpath = f"public/world/part2/{args.zone}/chunks/{ck}.json"
        with open(cpath, "r") as f:
            cdata = json.load(f)
        cs = {
            "roads": 0, "centerBuried": 0, "anyBuried": 0, "allBuried": 0,
            "centerFloat": 0, "anyFloat": 0, "pivotOver10cm": 0,
            "roots": 0, "rootBuried": 0, "rootFloat": 0,
            "placements": len(cdata["placements"])
        }
        for idx, p in enumerate(cdata["placements"]):
            oid = p["ref"]
            pos = p["pos"]
            rot = float(p.get("rotY", 0.0))
            if oid in slabs:
                sc = get_scale(p)
                sl = slabs[oid]
                size = [sl[0] * sc[0], sl[1] * sc[1], sl[2] * sc[2]]
                dem, mesh, base_delta, center, low, high = hf.grade(pos, rot, size)
                for d in (totals, cs):
                    d["roads"] += 1
                    d["centerBuried"] += int(center < ROAD_LOW)
                    d["anyBuried"] += int(low < ROAD_LOW)
                    d["allBuried"] += int(high < ROAD_LOW)
                    d["centerFloat"] += int(center > HIGH)
                    d["anyFloat"] += int(high > HIGH)
                    d["pivotOver10cm"] += int(abs(base_delta) > 0.1)
                if center < ROAD_LOW and (totals["deepest"] is None or center < totals["deepest"]["clearance"]):
                    totals["deepest"] = {"chunk": ck, "index": idx, "id": oid, "xyz": pos, "clearance": round(center, 4)}
                if center > HIGH and (totals["highest"] is None or center > totals["highest"]["clearance"]):
                    totals["highest"] = {"chunk": ck, "index": idx, "id": oid, "xyz": pos, "clearance": round(center, 4)}
            else:
                cat = cats.get(oid, "")
                if cat in ("vegetation", "vehicles") or oid.startswith("lights.post.") or oid.startswith(f"handmade_{args.zone}.bldg."):
                    dem, mesh, base_delta, center, low, high = hf.grade(pos, rot, [0.0, 0.0, 0.0])
                    for d in (totals, cs):
                        d["roots"] += 1
                        d["rootBuried"] += int(center < ROOT_LOW)
                        d["rootFloat"] += int(center > HIGH)
        totals["chunks"][ck] = cs

    if args.json:
        print(json.dumps(totals, indent=2))
        return

    print(f"=== GRADE AUDIT: {args.zone} (exact jw-bake mirror) ===")
    print("Road slab vs rendered grade (5x5): B < -1 cm, F > +18 cm. Roots: < -12 cm or > +18 cm.")
    r = totals["roads"] or 1
    print(f"TOTAL: roads={totals['roads']}, Bmid={totals['centerBuried']} ({100*totals['centerBuried']/r:.2f}%), "
          f"Bany={totals['anyBuried']} ({100*totals['anyBuried']/r:.2f}%), Ball={totals['allBuried']}, "
          f"Fmid={totals['centerFloat']} ({100*totals['centerFloat']/r:.2f}%), Fany={totals['anyFloat']}, "
          f"roots={totals['roots']}, rootB={totals['rootBuried']}, rootF={totals['rootFloat']}")
    if totals["deepest"]:
        print("Deepest:", totals["deepest"])
    if totals["highest"]:
        print("Highest:", totals["highest"])
    if args.per_chunk:
        print(f"\n{'chunk':<7} {'plcs':>6} {'roads':>6} {'Bmid':>5} {'Bany':>5} {'Ball':>5} {'Fmid':>5} {'Fany':>5} {'roots':>6} {'rootB':>5} {'rootF':>5}")
        for ck, cs in totals["chunks"].items():
            print(f"{ck:<7} {cs['placements']:>6} {cs['roads']:>6} {cs['centerBuried']:>5} {cs['anyBuried']:>5} {cs['allBuried']:>5} "
                  f"{cs['centerFloat']:>5} {cs['anyFloat']:>5} {cs['roots']:>6} {cs['rootBuried']:>5} {cs['rootFloat']:>5}")


if __name__ == "__main__":
    main()
