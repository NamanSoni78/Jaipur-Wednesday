#!/usr/bin/env python3
"""
Exact Python mirror of `rust/crates/jw-bake/src/world.rs` (--grade) and
`src/engine/heightfield.ts` (groundMeshHeightAt + grades) for z19.
"""
from __future__ import annotations

import array
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
WORLD = REPO / "public" / "world"
PART2 = WORLD / "part2"
CATALOG = REPO / "public" / "assets" / "objects"

ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18


class Heightfield:
    def __init__(self) -> None:
        man = json.loads((WORLD / "manifest.json").read_text(encoding="utf-8"))
        self.res = int(man["heightmap"]["res"])
        self.size_m = float(man["sizeM"])
        raw = (WORLD / "heightmap.bin").read_bytes()
        arr = array.array("H")
        arr.frombytes(raw[: self.res * self.res * 2])
        self.data = arr

    def height_at(self, x: float, z: float) -> float:
        res = self.res
        half = self.size_m * 0.5
        fx = ((x + half) / self.size_m) * (res - 1)
        fz = ((z + half) / self.size_m) * (res - 1)
        cx = min(res - 2, max(0, math.floor(fx)))
        cz = min(res - 2, max(0, math.floor(fz)))
        tx = min(1.0, max(0.0, fx - cx))
        tz = min(1.0, max(0.0, fz - cz))
        d = self.data
        i = cz * res + cx
        top = d[i] + (d[i + 1] - d[i]) * tx
        bot = d[i + res] + (d[i + res + 1] - d[i + res]) * tx
        return (top + (bot - top) * tz) / 100.0

    def ground_mesh_height_at(self, x: float, z: float, chunk_size_m: float = 400.0, grid_n: int = 51) -> float:
        half = self.size_m * 0.5
        grid_chunks = max(1, round(self.size_m / chunk_size_m))
        ci = max(0, min(grid_chunks - 1, math.floor((x + half) / chunk_size_m)))
        cj = max(0, min(grid_chunks - 1, math.floor((z + half) / chunk_size_m)))
        x0 = -half + ci * chunk_size_m
        z0 = -half + cj * chunk_size_m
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

    def grade(self, pos: list[float], rot_deg: float, size: list[float]) -> dict[str, float]:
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
        return {
            "dem": dem,
            "mesh": mesh,
            "base_delta": base_delta,
            "center": center,
            "low": low,
            "high": high,
        }


def load_catalog() -> dict[str, dict]:
    idx = json.loads((CATALOG / "index.json").read_text(encoding="utf-8"))
    out = {}
    for oid, meta in idx["objects"].items():
        cat = meta["category"]
        slab = None
        if oid.startswith("roads.seg."):
            rec = json.loads((CATALOG / "catalog" / cat / f"{oid}.json").read_text(encoding="utf-8"))
            parts = rec.get("parts") or []
            if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                p0 = parts[0]
                slab = [p0["size"][0], p0["pos"][1] + p0["size"][1] * 0.5, p0["size"][2]]
        out[oid] = {"category": cat, "slab": slab}
    return out


def parse_scale(val) -> list[float]:
    if val is None:
        return [1.0, 1.0, 1.0]
    if isinstance(val, (int, float)):
        f = float(val)
        return [f, f, f]
    if isinstance(val, list) and len(val) == 3:
        return [float(val[0]), float(val[1]), float(val[2])]
    return [1.0, 1.0, 1.0]


def grade_zone(zone: str = "z19") -> dict:
    hf = Heightfield()
    cat = load_catalog()
    zdata = json.loads((PART2 / zone / "zone.json").read_text(encoding="utf-8"))
    chunks = zdata["chunks"]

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
        "deepest": None,
        "highest": None,
        "perChunk": {},
    }

    for cid in chunks:
        cdata = json.loads((PART2 / zone / "chunks" / f"{cid}.json").read_text(encoding="utf-8"))
        row = {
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
            "deepest": None,
            "highest": None,
        }
        for idx, p in enumerate(cdata["placements"]):
            ref = p["ref"]
            entry = cat.get(ref)
            if not entry:
                continue
            pos = p["pos"]
            rot = float(p.get("rotY", 0.0))
            if entry["slab"] is not None:
                sc = parse_scale(p.get("scale"))
                slab = entry["slab"]
                size = [slab[0] * sc[0], slab[1] * sc[1], slab[2] * sc[2]]
                g = hf.grade(pos, rot, size)
                row["roads"] += 1
                row["centerBuried"] += int(g["center"] < ROAD_LOW)
                row["anyBuried"] += int(g["low"] < ROAD_LOW)
                row["allBuried"] += int(g["high"] < ROAD_LOW)
                row["centerFloat"] += int(g["center"] > HIGH)
                row["anyFloat"] += int(g["high"] > HIGH)
                row["pivotOver10cm"] += int(abs(g["base_delta"]) > 0.1)
                ex = {"chunk": cid, "index": idx, "id": ref, "xyz": pos, "clearance": round(g["center"], 4)}
                if g["center"] < ROAD_LOW and (row["deepest"] is None or g["center"] < row["deepest"]["clearance"]):
                    row["deepest"] = ex
                if g["center"] > HIGH and (row["highest"] is None or g["center"] > row["highest"]["clearance"]):
                    row["highest"] = ex
            elif (
                entry["category"] in ("vegetation", "vehicles")
                or ref.startswith("lights.post.")
                or ref.startswith(f"handmade_{zone}.bldg.")
                or ref.startswith("handmade_p5w14.bldg.")
            ):
                g = hf.grade(pos, rot, [0.0, 0.0, 0.0])
                row["roots"] += 1
                row["rootBuried"] += int(g["center"] < ROOT_LOW)
                row["rootFloat"] += int(g["center"] > HIGH)

        totals["perChunk"][cid] = row
        for k in ("roads", "centerBuried", "anyBuried", "allBuried", "centerFloat", "anyFloat", "pivotOver10cm", "roots", "rootBuried", "rootFloat"):
            totals[k] += row[k]
        if row["deepest"] and (totals["deepest"] is None or row["deepest"]["clearance"] < totals["deepest"]["clearance"]):
            totals["deepest"] = row["deepest"]
        if row["highest"] and (totals["highest"] is None or row["highest"]["clearance"] > totals["highest"]["clearance"]):
            totals["highest"] = row["highest"]

    return totals


def main() -> None:
    as_json = "--json" in sys.argv
    res = grade_zone("z19")
    if as_json:
        print(json.dumps(res, indent=2))
        return
    print("z19 Ground Grade (exact mirror of jw-bake --grade, 5x5 on 51x51 ground mesh)")
    print(f"{'chunk':<7} {'roads':>5} {'Bmid':>5} {'Bany':>5} {'Ball':>5} {'Fmid':>5} {'Fany':>5} {'roots':>6} {'rootB':>5} {'rootF':>5}")
    for cid, r in res["perChunk"].items():
        print(f"{cid:<7} {r['roads']:>5} {r['centerBuried']:>5} {r['anyBuried']:>5} {r['allBuried']:>5} {r['centerFloat']:>5} {r['anyFloat']:>5} {r['roots']:>6} {r['rootBuried']:>5} {r['rootFloat']:>5}")
    print("-" * 66)
    r = res
    b_pct = 100.0 * r["centerBuried"] / max(1, r["roads"])
    f_pct = 100.0 * r["centerFloat"] / max(1, r["roads"])
    print(f"{'TOTAL':<7} {r['roads']:>5} {r['centerBuried']:>5} {r['anyBuried']:>5} {r['allBuried']:>5} {r['centerFloat']:>5} {r['anyFloat']:>5} {r['roots']:>6} {r['rootBuried']:>5} {r['rootFloat']:>5}")
    print(f"Center Buried: {b_pct:.2f}% | Center Float: {f_pct:.2f}%")
    if r["deepest"]:
        print(f"Deepest: {r['deepest']}")
    if r["highest"]:
        print(f"Highest: {r['highest']}")


if __name__ == "__main__":
    main()
