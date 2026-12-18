#!/usr/bin/env python3
"""Exact Python port of rust/crates/jw-bake/src/world.rs + jw-height/src/lib.rs grade check for z28."""
import json
import math
import os
import struct
import sys
from pathlib import Path

LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18

Z28_CHUNKS = [
    f"c{cx}_{cz}" for cx in range(0, 5) for cz in range(17, 20)
]


class Heightfield:
    def __init__(self, root: Path):
        manifest = json.loads((root / "public/world/manifest.json").read_text())
        self.n = int(manifest["heightmap"]["res"])
        self.side = float(manifest["sizeM"])
        raw = (root / "public/world/heightmap.bin").read_bytes()
        assert len(raw) == self.n * self.n * 2
        self.data = struct.unpack(f"<{self.n * self.n}H", raw)

    def height(self, x: float, z: float) -> float:
        half = self.side / 2.0
        n1 = self.n - 1
        fx = ((x + half) / self.side) * n1
        ix = max(0, min(self.n - 2, int(math.floor(fx))))
        u = max(0.0, min(1.0, fx - ix))

        fz = ((z + half) / self.side) * n1
        iz = max(0, min(self.n - 2, int(math.floor(fz))))
        v = max(0.0, min(1.0, fz - iz))

        i = iz * self.n + ix
        a = float(self.data[i])
        b = float(self.data[i + 1])
        c = float(self.data[i + self.n])
        d = float(self.data[i + self.n + 1])
        top = a + (b - a) * u
        bottom = c + (d - c) * u
        return (top + (bottom - top) * v) / 100.0

    def surface(self, x: float, z: float, chunk: float = 400.0, n: int = 51) -> float:
        half = self.side / 2.0
        count = max(1.0, round(self.side / chunk))
        step = chunk / (n - 1)

        def axis(val: float):
            idx = max(0.0, min(count - 1.0, math.floor((val + half) / chunk)))
            start = -half + idx * chunk
            cell = max(0.0, min(float(n - 2), math.floor((val - start) / step)))
            p = start + cell * step
            return p, max(0.0, min(1.0, (val - p) / step))

        x0, u = axis(x)
        z0, v = axis(z)
        b = self.height(x0 + step, z0) + LIFT
        c = self.height(x0, z0 + step) + LIFT
        if u + v <= 1.0:
            a = self.height(x0, z0) + LIFT
            return a + u * (b - a) + v * (c - a)
        else:
            d = self.height(x0 + step, z0 + step) + LIFT
            return d + (1.0 - u) * (c - d) + (1.0 - v) * (b - d)

    def ground(self, x: float, z: float) -> float:
        return self.surface(x, z, 400.0, 51)

    def grade(self, pos, degrees: float, slab):
        x, y, z = float(pos[0]), float(pos[1]), float(pos[2])
        w, top, d = slab
        dem = self.height(x, z)
        surf = self.ground(x, z)
        center = y + top - surf
        low = center
        high = center
        if w > 0.0 or d > 0.0:
            rad = math.radians(degrees)
            s, c = math.sin(rad), math.cos(rad)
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


def load_catalog_slabs(root: Path):
    idx = json.loads((root / "public/assets/objects/index.json").read_text())
    objs = idx["objects"]
    slabs = {}
    cats = {}
    for oid, info in objs.items():
        cat = info["category"]
        cats[oid] = cat
        if oid.startswith("roads.seg."):
            rec_path = root / "public/assets/objects/catalog" / cat / f"{oid}.json"
            if rec_path.exists():
                rec = json.loads(rec_path.read_text())
                parts = rec.get("parts") or []
                if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                    p0 = parts[0]
                    sz = p0["size"]
                    ps = p0.get("pos", [0, 0, 0])
                    slabs[oid] = [float(sz[0]), float(ps[1]) + float(sz[1]) * 0.5, float(sz[2])]
    return slabs, cats


def get_scale(p):
    sc = p.get("scale", 1.0)
    if isinstance(sc, (int, float)):
        return [float(sc), float(sc), float(sc)]
    if isinstance(sc, list) and len(sc) >= 3:
        return [float(sc[0]), float(sc[1]), float(sc[2])]
    return [1.0, 1.0, 1.0]


def grade_zone(root: Path, zone: str = "z28"):
    h = Heightfield(root)
    slabs, cats = load_catalog_slabs(root)
    summary = {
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
    for ck in Z28_CHUNKS:
        cp = root / f"public/world/part2/{zone}/chunks/{ck}.json"
        if not cp.exists():
            continue
        data = json.loads(cp.read_text())
        cs = {
            "placements": len(data["placements"]),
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
        for idx, p in enumerate(data["placements"]):
            ref = p.get("ref") or p.get("id")
            pos = p["pos"]
            rot = float(p.get("rotY", p.get("rotation", 0.0)))
            if ref in slabs:
                sc = get_scale(p)
                sl = slabs[ref]
                size = [sl[0] * sc[0], sl[1] * sc[1], sl[2] * sc[2]]
                g = h.grade(pos, rot, size)
                for d in (summary, cs):
                    d["roads"] += 1
                    d["centerBuried"] += int(g["center"] < ROAD_LOW)
                    d["anyBuried"] += int(g["low"] < ROAD_LOW)
                    d["allBuried"] += int(g["high"] < ROAD_LOW)
                    d["centerFloat"] += int(g["center"] > HIGH)
                    d["anyFloat"] += int(g["high"] > HIGH)
                summary["pivotOver10cm"] += int(abs(g["base_delta"]) > 0.1)
                if g["center"] < ROAD_LOW:
                    if summary["deepest"] is None or g["center"] < summary["deepest"]["clearance"]:
                        summary["deepest"] = {"chunk": ck, "index": idx, "id": ref, "xyz": pos, "clearance": round(g["center"], 4)}
                if g["center"] > HIGH:
                    if summary["highest"] is None or g["center"] > summary["highest"]["clearance"]:
                        summary["highest"] = {"chunk": ck, "index": idx, "id": ref, "xyz": pos, "clearance": round(g["center"], 4)}
            else:
                cat = cats.get(ref)
                if cat in ("vegetation", "vehicles") or (ref and (ref.startswith("lights.post.") or ref.startswith(f"handmade_{zone}.bldg.") or ref.startswith("handmade_p5w23.bldg."))):
                    g = h.grade(pos, rot, [0.0, 0.0, 0.0])
                    for d in (summary, cs):
                        d["roots"] += 1
                        d["rootBuried"] += int(g["center"] < ROOT_LOW)
                        d["rootFloat"] += int(g["center"] > HIGH)
        summary["perChunk"][ck] = cs
    return summary


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    res = grade_zone(root, "z28")
    if "--json" in sys.argv:
        print(json.dumps(res, indent=2))
    else:
        print(f"Zone z28 Grade Audit (exact jw-bake formula):")
        print(f"  Roads: {res['roads']} | centerBuried: {res['centerBuried']} ({100*res['centerBuried']/max(1,res['roads']):.2f}%) | anyBuried: {res['anyBuried']} | allBuried: {res['allBuried']}")
        print(f"         centerFloat: {res['centerFloat']} ({100*res['centerFloat']/max(1,res['roads']):.2f}%) | anyFloat: {res['anyFloat']} | pivotOver10cm: {res['pivotOver10cm']}")
        print(f"  Roots: {res['roots']} | rootBuried: {res['rootBuried']} ({100*res['rootBuried']/max(1,res['roots']):.2f}%) | rootFloat: {res['rootFloat']} ({100*res['rootFloat']/max(1,res['roots']):.2f}%)")
        print(f"  Deepest road: {res['deepest']}")
        print(f"  Highest road: {res['highest']}")
        print("\nPer-chunk breakdown:")
        print(f"{'Chunk':<7} {'Tot':>5} {'Roads':>5} {'Bmid':>5} {'Bany':>5} {'Ball':>5} {'Fmid':>5} {'Fany':>5} {'Roots':>5} {'rootB':>5} {'rootF':>5}")
        for ck, cs in res["perChunk"].items():
            print(f"{ck:<7} {cs['placements']:>5} {cs['roads']:>5} {cs['centerBuried']:>5} {cs['anyBuried']:>5} {cs['allBuried']:>5} {cs['centerFloat']:>5} {cs['anyFloat']:>5} {cs['roots']:>5} {cs['rootBuried']:>5} {cs['rootFloat']:>5}")
