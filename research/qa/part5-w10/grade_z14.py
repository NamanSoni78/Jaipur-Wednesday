#!/usr/bin/env python3
"""Exact Python port of rust/crates/jw-bake/src/world.rs grade audit for zone z14."""
import json
import math
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18


class Heightfield:
    def __init__(self, bin_path, res, size_m):
        with open(bin_path, "rb") as f:
            raw = f.read()
        self.res = res
        self.size_m = float(size_m)
        self.half = self.size_m * 0.5
        self.data = struct.unpack(f"<{res * res}H", raw)

    def height_at(self, x, z):
        res = self.res
        fx = ((x + self.half) / self.size_m) * (res - 1)
        fz = ((z + self.half) / self.size_m) * (res - 1)
        cx = min(res - 2, max(0, int(math.floor(fx))))
        cz = min(res - 2, max(0, int(math.floor(fz))))
        tx = min(1.0, max(0.0, fx - cx))
        tz = min(1.0, max(0.0, fz - cz))
        d = self.data
        i = cz * res + cx
        a, b = d[i], d[i + 1]
        c, e = d[i + res], d[i + res + 1]
        top = a + (b - a) * tx
        bot = c + (e - c) * tx
        return (top + (bot - top) * tz) / 100.0

    def ground_mesh_height_at(self, x, z, chunk_size_m=400.0, grid_n=51):
        half = self.half
        grid_chunks = max(1, round(self.size_m / chunk_size_m))
        ci = max(0, min(grid_chunks - 1, int(math.floor((x + half) / chunk_size_m))))
        cj = max(0, min(grid_chunks - 1, int(math.floor((z + half) / chunk_size_m))))
        x0 = -half + ci * chunk_size_m
        z0 = -half + cj * chunk_size_m
        step = chunk_size_m / (grid_n - 1)
        gx = max(0, min(grid_n - 2, int(math.floor((x - x0) / step))))
        gz = max(0, min(grid_n - 2, int(math.floor((z - z0) / step))))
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

    def grade(self, pos, rot_deg, size):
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
                for b in range(-2, 3):
                    u = a * w * 0.25
                    v = b * d * 0.25
                    delta = y + top - self.ground_mesh_height_at(x + c * u + s * v, z - s * u + c * v)
                    if delta < low:
                        low = delta
                    if delta > high:
                        high = delta
        return dem, mesh, base_delta, center, low, high


def load_catalog():
    idx_path = os.path.join(ROOT, "public/assets/objects/index.json")
    with open(idx_path) as f:
        idx = json.load(f)
    cat = {}
    for oid, entry in idx["objects"].items():
        cat_name = entry.get("category", "")
        slab = None
        if oid.startswith("roads.seg."):
            rec_path = os.path.join(ROOT, "public/assets/objects/catalog", cat_name, f"{oid}.json")
            if os.path.exists(rec_path):
                with open(rec_path) as rf:
                    rec = json.load(rf)
                parts = rec.get("parts", [])
                if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                    p0 = parts[0]
                    pos0 = p0.get("pos", [0, 0, 0])
                    sz0 = p0["size"]
                    slab = [sz0[0], pos0[1] + sz0[1] * 0.5, sz0[2]]
        cat[oid] = {"category": cat_name, "slab": slab}
    return cat


def main():
    zone = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "z14"
    with open(os.path.join(ROOT, "public/world/manifest.json")) as f:
        manifest = json.load(f)
    hf = Heightfield(
        os.path.join(ROOT, "public/world/heightmap.bin"),
        manifest["heightmap"]["res"],
        manifest["sizeM"],
    )
    cat = load_catalog()
    with open(os.path.join(ROOT, f"public/world/part2/{zone}/zone.json")) as f:
        zmeta = json.load(f)

    totals = {
        "zone": zone,
        "roads": 0,
        "centerBuried": 0,
        "anyBuried": 0,
        "allBuried": 0,
        "centerFloat": 0,
        "anyFloat": 0,
        "pivotOver10cm": 0,
        "roots": 0,
        "rootBuried": 0,
        "rootFloat": 0,
        "unknownIds": 0,
        "chunks": {},
    }
    deepest = None
    highest = None

    for ck in zmeta["chunks"]:
        cpath = os.path.join(ROOT, f"public/world/part2/{zone}/chunks/{ck}.json")
        with open(cpath) as f:
            cdata = json.load(f)
        cs = {
            "total": len(cdata["placements"]),
            "roads": 0,
            "Bmid": 0,
            "Bany": 0,
            "Ball": 0,
            "Fmid": 0,
            "Fany": 0,
            "roots": 0,
            "rootB": 0,
            "rootF": 0,
            "unknown": 0,
        }
        for idx_p, p in enumerate(cdata["placements"]):
            oid = p["ref"]
            info = cat.get(oid)
            if not info:
                cs["unknown"] += 1
                totals["unknownIds"] += 1
                continue
            sc = p.get("scale", 1.0)
            if isinstance(sc, (int, float)):
                scale = [float(sc), float(sc), float(sc)]
            else:
                scale = [float(sc[0]), float(sc[1]), float(sc[2])]
            rot = float(p.get("rotY", 0.0))
            pos = p["pos"]
            if info["slab"] is not None:
                slab = info["slab"]
                size = [slab[0] * scale[0], slab[1] * scale[1], slab[2] * scale[2]]
                dem, mesh, base_delta, center, low, high = hf.grade(pos, rot, size)
                cs["roads"] += 1
                totals["roads"] += 1
                if center < ROAD_LOW:
                    cs["Bmid"] += 1
                    totals["centerBuried"] += 1
                    if deepest is None or center < deepest["clearance"]:
                        deepest = {"chunk": ck, "index": idx_p, "id": oid, "xyz": pos, "clearance": round(center, 4)}
                if low < ROAD_LOW:
                    cs["Bany"] += 1
                    totals["anyBuried"] += 1
                if high < ROAD_LOW:
                    cs["Ball"] += 1
                    totals["allBuried"] += 1
                if center > HIGH:
                    cs["Fmid"] += 1
                    totals["centerFloat"] += 1
                    if highest is None or center > highest["clearance"]:
                        highest = {"chunk": ck, "index": idx_p, "id": oid, "xyz": pos, "clearance": round(center, 4)}
                if high > HIGH:
                    cs["Fany"] += 1
                    totals["anyFloat"] += 1
                if abs(base_delta) > 0.1:
                    totals["pivotOver10cm"] += 1
            elif (
                info["category"] in ("vegetation", "vehicles")
                or oid.startswith("lights.post.")
                or oid.startswith(f"handmade_{zone}.bldg.")
            ):
                dem, mesh, base_delta, center, low, high = hf.grade(pos, rot, [0.0, 0.0, 0.0])
                cs["roots"] += 1
                totals["roots"] += 1
                if center < ROOT_LOW:
                    cs["rootB"] += 1
                    totals["rootBuried"] += 1
                if center > HIGH:
                    cs["rootF"] += 1
                    totals["rootFloat"] += 1
        totals["chunks"][ck] = cs

    totals["deepest"] = deepest
    totals["highest"] = highest
    if "--json" in sys.argv:
        print(json.dumps(totals, indent=2))
    else:
        print(f"Zone {zone} Grade Audit (5x5 road footprint: B < -1cm, F > +18cm; roots: B < -12cm, F > +18cm)")
        print(f"{'chunk':<7} {'total':>6} {'roads':>5} {'Bmid':>5} {'Bany':>5} {'Ball':>5} {'Fmid':>5} {'Fany':>5} {'roots':>6} {'rootB':>6} {'rootF':>6} {'unk':>5}")
        for ck, cs in totals["chunks"].items():
            print(
                f"{ck:<7} {cs['total']:>6} {cs['roads']:>5} {cs['Bmid']:>5} {cs['Bany']:>5} {cs['Ball']:>5} "
                f"{cs['Fmid']:>5} {cs['Fany']:>5} {cs['roots']:>6} {cs['rootB']:>6} {cs['rootF']:>6} {cs['unknown']:>5}"
            )
        r = max(1, totals["roads"])
        rt = max(1, totals["roots"])
        print("-" * 82)
        print(
            f"TOTAL   {sum(c['total'] for c in totals['chunks'].values()):>6} {totals['roads']:>5} "
            f"{totals['centerBuried']:>5} ({100*totals['centerBuried']/r:.1f}%) "
            f"Bany={totals['anyBuried']} Ball={totals['allBuried']} "
            f"Fmid={totals['centerFloat']} ({100*totals['centerFloat']/r:.1f}%) Fany={totals['anyFloat']} "
            f"roots={totals['roots']} rootB={totals['rootBuried']} ({100*totals['rootBuried']/rt:.1f}%) "
            f"rootF={totals['rootFloat']} ({100*totals['rootFloat']/rt:.1f}%) unk={totals['unknownIds']}"
        )
        print("Deepest:", deepest)
        print("Highest:", highest)


if __name__ == "__main__":
    main()
