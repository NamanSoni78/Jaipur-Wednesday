#!/usr/bin/env python3
"""Exact-parity ground grade analyzer for z20 (matches rust/crates/jw-bake/src/world.rs + heightfield.ts)."""
import json, math, struct, sys
from pathlib import Path

ROOT = Path("/tmp/jw15")
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18

class Heightfield:
    def __init__(self):
        manifest = json.loads((ROOT / "public/world/manifest.json").read_text())
        self.res = int(manifest["heightmap"]["res"])
        self.size_m = float(manifest["sizeM"])
        raw = (ROOT / "public/world/heightmap.bin").read_bytes()
        self.data = struct.unpack(f"<{self.res * self.res}H", raw)
        self.half = self.size_m * 0.5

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
        bot = c + (e - c) * tx
        return (top + (bot - top) * tz) / 100.0

    def ground_mesh_height_at(self, x: float, z: float, chunk_size_m: float = 400.0, grid_n: int = 51) -> float:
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
                for b in range(-2, 3):
                    u = a * w * 0.25
                    v = b * d * 0.25
                    delta = y + top - self.ground_mesh_height_at(x + c * u + s * v, z - s * u + c * v)
                    if delta < low:
                        low = delta
                    if delta > high:
                        high = delta
        return dem, mesh, base_delta, center, low, high

def load_catalog_slabs():
    idx = json.loads((ROOT / "public/assets/objects/index.json").read_text())
    slabs = {}
    cats = {}
    for oid, meta in idx["objects"].items():
        cat = meta["category"]
        cats[oid] = cat
        if oid.startswith("roads.seg."):
            rec = json.loads((ROOT / f"public/assets/objects/catalog/{cat}/{oid}.json").read_text())
            parts = rec.get("parts", [])
            if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                p0 = parts[0]
                slabs[oid] = (p0["size"][0], p0["pos"][1] + p0["size"][1] * 0.5, p0["size"][2])
    return slabs, cats

def main():
    as_json = "--json" in sys.argv
    hf = Heightfield()
    slabs, cats = load_catalog_slabs()
    chunks = ["c10_11", "c10_12", "c10_13", "c10_14", "c11_11", "c11_12", "c11_13", "c11_14"]
    tot = {
        "zone": "z20", "roads": 0, "centerBuried": 0, "anyBuried": 0, "allBuried": 0,
        "centerFloat": 0, "anyFloat": 0, "pivotOver10cm": 0,
        "roots": 0, "rootBuried": 0, "rootFloat": 0,
        "bldgTotal": 0, "bldgBuried": 0, "bldgFloat": 0,
        "deepest": None, "highest": None, "perChunk": {}
    }
    for ck in chunks:
        data = json.loads((ROOT / f"public/world/part2/z20/chunks/{ck}.json").read_text())
        cr = {"roads": 0, "centerBuried": 0, "anyBuried": 0, "allBuried": 0,
              "centerFloat": 0, "anyFloat": 0, "roots": 0, "rootBuried": 0, "rootFloat": 0,
              "bldgTotal": 0, "bldgBuried": 0, "bldgFloat": 0}
        for i, p in enumerate(data["placements"]):
            ref = p["ref"]
            pos = p["pos"]
            rot = float(p.get("rotY", 0.0))
            sc = p.get("scale", 1.0)
            if isinstance(sc, (int, float)):
                sx = sy = sz = float(sc)
            else:
                sx, sy, sz = float(sc[0]), float(sc[1]), float(sc[2])
            if ref in slabs:
                s0 = slabs[ref]
                sz3 = (s0[0] * sx, s0[1] * sy, s0[2] * sz)
                dem, mesh, bd, ctr, lo, hi = hf.grade(pos, rot, sz3)
                cr["roads"] += 1; tot["roads"] += 1
                if ctr < ROAD_LOW:
                    cr["centerBuried"] += 1; tot["centerBuried"] += 1
                    if tot["deepest"] is None or ctr < tot["deepest"]["clearance"]:
                        tot["deepest"] = {"chunk": ck, "index": i, "id": ref, "xyz": pos, "clearance": round(ctr, 4)}
                if lo < ROAD_LOW: cr["anyBuried"] += 1; tot["anyBuried"] += 1
                if hi < ROAD_LOW: cr["allBuried"] += 1; tot["allBuried"] += 1
                if ctr > HIGH:
                    cr["centerFloat"] += 1; tot["centerFloat"] += 1
                    if tot["highest"] is None or ctr > tot["highest"]["clearance"]:
                        tot["highest"] = {"chunk": ck, "index": i, "id": ref, "xyz": pos, "clearance": round(ctr, 4)}
                if hi > HIGH: cr["anyFloat"] += 1; tot["anyFloat"] += 1
                if abs(bd) > 0.1: tot["pivotOver10cm"] += 1
            else:
                cat = cats.get(ref, "")
                is_root = cat in ("vegetation", "vehicles") or ref.startswith("lights.post.") or ref.startswith("handmade_z20.bldg.")
                is_bldg = cat in ("buildings", "heritage", "civic") or ref.startswith("handmade_z20.bldg.")
                if is_root or is_bldg:
                    _, _, _, ctr, _, _ = hf.grade(pos, rot, (0.0, 0.0, 0.0))
                    if is_root:
                        cr["roots"] += 1; tot["roots"] += 1
                        if ctr < ROOT_LOW: cr["rootBuried"] += 1; tot["rootBuried"] += 1
                        if ctr > HIGH: cr["rootFloat"] += 1; tot["rootFloat"] += 1
                    if is_bldg:
                        cr["bldgTotal"] += 1; tot["bldgTotal"] += 1
                        if ctr < ROOT_LOW: cr["bldgBuried"] += 1; tot["bldgBuried"] += 1
                        if ctr > HIGH: cr["bldgFloat"] += 1; tot["bldgFloat"] += 1
        tot["perChunk"][ck] = cr
    if as_json:
        print(json.dumps(tot, indent=2))
    else:
        print("Road slab vs rendered grade, 5x5 footprint. B < -1 cm, F > +18 cm. Root/Bldg flags < -12 cm or > +18 cm.")
        print(f"{'chunk':<8} {'roads':>6} {'Bmid':>6} {'Bany':>6} {'Ball':>5} {'Fmid':>6} {'Fany':>6} | {'roots':>6} {'rootB':>6} {'rootF':>6} | {'bldg':>5} {'bldgB':>5} {'bldgF':>5}")
        for ck, cr in tot["perChunk"].items():
            print(f"{ck:<8} {cr['roads']:>6} {cr['centerBuried']:>6} {cr['anyBuried']:>6} {cr['allBuried']:>5} {cr['centerFloat']:>6} {cr['anyFloat']:>6} | {cr['roots']:>6} {cr['rootBuried']:>6} {cr['rootFloat']:>6} | {cr['bldgTotal']:>5} {cr['bldgBuried']:>5} {cr['bldgFloat']:>5}")
        print("-" * 98)
        r_pct_b = 100.0 * tot["centerBuried"] / max(1, tot["roads"])
        r_pct_f = 100.0 * tot["centerFloat"] / max(1, tot["roads"])
        rt_pct_b = 100.0 * tot["rootBuried"] / max(1, tot["roots"])
        rt_pct_f = 100.0 * tot["rootFloat"] / max(1, tot["roots"])
        print(f"{'TOTAL':<8} {tot['roads']:>6} {tot['centerBuried']:>6} {tot['anyBuried']:>6} {tot['allBuried']:>5} {tot['centerFloat']:>6} {tot['anyFloat']:>6} | {tot['roots']:>6} {tot['rootBuried']:>6} {tot['rootFloat']:>6} | {tot['bldgTotal']:>5} {tot['bldgBuried']:>5} {tot['bldgFloat']:>5}")
        print(f"Rates: road Bmid={r_pct_b:.2f}% Fmid={r_pct_f:.2f}% | root B={rt_pct_b:.2f}% F={rt_pct_f:.2f}%")
        if tot["deepest"]: print("Deepest road:", tot["deepest"])
        if tot["highest"]: print("Highest road:", tot["highest"])

if __name__ == "__main__":
    main()
