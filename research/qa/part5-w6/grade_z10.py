#!/usr/bin/env python3
"""
Exact replica of rust/crates/jw-bake/src/world.rs::grade() and
src/engine/heightfield.ts::grades() for Zone z10 (and any specified zone).
Computes road slab (5x5 footprint) and root clearance against the rendered
51x51 ground mesh (+0.02 m lift).
"""
import argparse
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WORLD = ROOT / "public" / "world"
PART2 = WORLD / "part2"
CATALOG_DIR = ROOT / "public" / "assets" / "objects" / "catalog"
INDEX_PATH = ROOT / "public" / "assets" / "objects" / "index.json"

ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18


class Heightfield:
    def __init__(self):
        manifest = json.loads((WORLD / "manifest.json").read_text(encoding="utf-8"))
        self.res = int(manifest["heightmap"]["res"])
        self.size_m = float(manifest["sizeM"])
        raw = (WORLD / "heightmap.bin").read_bytes()
        self.data = struct.unpack(f"<{self.res * self.res}H", raw)

    def height_at(self, x: float, z: float) -> float:
        res = self.res
        half = self.size_m * 0.5
        fx = ((x + half) / self.size_m) * (res - 1)
        fz = ((z + half) / self.size_m) * (res - 1)
        cx = min(res - 2, max(0, int(math.floor(fx))))
        cz = min(res - 2, max(0, int(math.floor(fz))))
        tx = min(1.0, max(0.0, fx - cx))
        tz = min(1.0, max(0.0, fz - cz))
        d = self.data
        i = cz * res + cx
        a, b = d[i], d[i + 1]
        c, e = d[i + res], d[i + res + 1]
        top = a + (b - a) * tx
        bottom = c + (e - c) * tx
        return (top + (bottom - top) * tz) / 100.0

    def ground_mesh_height_at(self, x: float, z: float, chunk_size_m: float = 400.0, grid_n: int = 51) -> float:
        half = self.size_m * 0.5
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
        rad = math.radians(rot_deg)
        c, s = math.cos(rad), math.sin(rad)
        dem = self.height_at(x, z)
        mesh = self.ground_mesh_height_at(x, z)
        base_delta = y - dem
        center = y + top - mesh
        low = center
        high = center
        if w > 0.0 or d > 0.0:
            for a in range(-2, 3):
                for b in range(-2, 3):
                    u = a * w * 0.25
                    v = b * d * 0.25
                    delta = y + top - self.ground_mesh_height_at(x + c * u + s * v, z - s * u + c * v)
                    if delta < low:
                        low = delta
                    if delta > high:
                        high = delta
        return {
            "dem": dem,
            "mesh": mesh,
            "base_delta": base_delta,
            "center": center,
            "low": low,
            "high": high,
        }


def load_catalog_slabs():
    """Load catalog index and exact road slab sizes [w, top, d] matching jw-bake/src/catalog.rs."""
    idx = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    entries = {}
    for cat, meta in idx.get("categories", {}).items():
        for oid in meta.get("ids", []):
            entries[oid] = {"category": cat, "slab": None}

    # Exact slab formula from rust/crates/jw-bake/src/catalog.rs lines 108-116
    roads_dir = CATALOG_DIR / "roads"
    if roads_dir.exists():
        for fp in roads_dir.glob("*.json"):
            rec = json.loads(fp.read_text(encoding="utf-8"))
            oid = rec.get("id", "")
            if oid.startswith("roads.seg."):
                parts = rec.get("lod", {}).get("high", [])
                if not parts:
                    parts = rec.get("parts", [])
                if parts:
                    p0 = parts[0]
                    if p0.get("op") == "box" and len(p0.get("size", [])) >= 3:
                        sz = p0["size"]
                        pos = p0.get("pos", [0.0, 0.0, 0.0])
                        slab = [float(sz[0]), float(pos[1]) + float(sz[1]) * 0.5, float(sz[2])]
                        if oid in entries:
                            entries[oid]["slab"] = slab
                        else:
                            entries[oid] = {"category": "roads", "slab": slab}
    return entries


def get_scale(p):
    s = p.get("scale", 1.0)
    if isinstance(s, (int, float)):
        return [float(s), float(s), float(s)]
    if isinstance(s, list) and len(s) == 3:
        return [float(s[0]), float(s[1]), float(s[2])]
    return [1.0, 1.0, 1.0]


def grade_zone(zone_id="z10"):
    hf = Heightfield()
    catalog = load_catalog_slabs()
    zjson = json.loads((PART2 / zone_id / "zone.json").read_text(encoding="utf-8"))
    chunks = zjson["chunks"]

    row = {
        "zone": zone_id,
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
        "deepest": None,
        "highest": None,
        "byChunk": {},
    }

    for key in chunks:
        cpath = PART2 / zone_id / "chunks" / f"{key}.json"
        cdata = json.loads(cpath.read_text(encoding="utf-8"))
        crow = {
            "roads": 0,
            "centerBuried": 0,
            "anyBuried": 0,
            "allBuried": 0,
            "centerFloat": 0,
            "anyFloat": 0,
            "roots": 0,
            "rootBuried": 0,
            "rootFloat": 0,
        }
        for idx_i, p in enumerate(cdata.get("placements", [])):
            oid = p.get("ref") or p.get("id")
            entry = catalog.get(oid)
            if entry is None:
                row["unknownIds"] += 1
                continue
            pos = p["pos"]
            rot = float(p.get("rotY", p.get("rotation", 0.0)))
            if entry["slab"] is not None:
                sc = get_scale(p)
                size = [entry["slab"][i] * sc[i] for i in range(3)]
                g = hf.grade(pos, rot, size)
                row["roads"] += 1
                crow["roads"] += 1
                if g["center"] < ROAD_LOW:
                    row["centerBuried"] += 1
                    crow["centerBuried"] += 1
                    if row["deepest"] is None or g["center"] < row["deepest"]["clearance"]:
                        row["deepest"] = {"chunk": key, "index": idx_i, "id": oid, "xyz": pos, "clearance": round(g["center"], 4)}
                if g["low"] < ROAD_LOW:
                    row["anyBuried"] += 1
                    crow["anyBuried"] += 1
                if g["high"] < ROAD_LOW:
                    row["allBuried"] += 1
                    crow["allBuried"] += 1
                if g["center"] > HIGH:
                    row["centerFloat"] += 1
                    crow["centerFloat"] += 1
                    if row["highest"] is None or g["center"] > row["highest"]["clearance"]:
                        row["highest"] = {"chunk": key, "index": idx_i, "id": oid, "xyz": pos, "clearance": round(g["center"], 4)}
                if g["high"] > HIGH:
                    row["anyFloat"] += 1
                    crow["anyFloat"] += 1
                if abs(g["base_delta"]) > 0.1:
                    row["pivotOver10cm"] += 1
            elif (
                entry["category"] in ("vegetation", "vehicles")
                or oid.startswith("lights.post.")
                or oid.startswith(f"handmade_{zone_id}.bldg.")
            ):
                g = hf.grade(pos, rot, [0.0, 0.0, 0.0])
                row["roots"] += 1
                crow["roots"] += 1
                if g["center"] < ROOT_LOW:
                    row["rootBuried"] += 1
                    crow["rootBuried"] += 1
                if g["center"] > HIGH:
                    row["rootFloat"] += 1
                    crow["rootFloat"] += 1
        row["byChunk"][key] = crow
    return row


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--zone", default="z10")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = grade_zone(args.zone)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        r = res
        print(f"Zone {r['zone']}: roads={r['roads']} Bmid={r['centerBuried']} Bany={r['anyBuried']} Ball={r['allBuried']} Fmid={r['centerFloat']} Fany={r['anyFloat']} pivot>10cm={r['pivotOver10cm']}")
        print(f"          roots={r['roots']} rootB={r['rootBuried']} rootF={r['rootFloat']} unknownIds={r['unknownIds']}")
        if r["deepest"]:
            print(f"  deepest: {r['deepest']}")
        if r["highest"]:
            print(f"  highest: {r['highest']}")
        print("\nPer-chunk breakdown:")
        print(f"{'chunk':<7} {'roads':>5} {'Bmid':>5} {'Bany':>5} {'Fmid':>5} {'Fany':>5} {'roots':>6} {'rootB':>6} {'rootF':>6}")
        for ck, c in r["byChunk"].items():
            if c["roads"] or c["roots"]:
                print(f"{ck:<7} {c['roads']:>5} {c['centerBuried']:>5} {c['anyBuried']:>5} {c['centerFloat']:>5} {c['anyFloat']:>5} {c['roots']:>6} {c['rootBuried']:>6} {c['rootFloat']:>6}")
