#!/usr/bin/env python3
"""Exact Python replica of rust/crates/jw-bake grade diagnostics for z27.

Matches rust/crates/jw-height/src/lib.rs (LIFT=0.02, ROAD_LOW=-0.01, ROOT_LOW=-0.12,
HIGH=0.18, 5x5 slab footprint, 51x51 per-400m-chunk triangle-interpolated ground)
and rust/crates/jw-bake/src/world.rs.
"""
import argparse
import json
import math
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18


class Heightfield:
    def __init__(self, path: str, n: int, side: float):
        with open(path, "rb") as f:
            raw = f.read()
        assert len(raw) == n * n * 2, f"bad heightmap size {len(raw)} vs {n*n*2}"
        self.data = struct.unpack(f"<{n*n}H", raw)
        self.n = n
        self.side = side

    def height(self, x: float, z: float) -> float:
        n = self.n
        side = self.side
        half = side * 0.5
        fx = ((x + half) / side) * (n - 1)
        ix = min(max(int(math.floor(fx)), 0), n - 2)
        u = min(max(fx - ix, 0.0), 1.0)
        fz = ((z + half) / side) * (n - 1)
        iz = min(max(int(math.floor(fz)), 0), n - 2)
        v = min(max(fz - iz, 0.0), 1.0)
        i = iz * n + ix
        a = self.data[i]
        b = self.data[i + 1]
        c = self.data[i + n]
        d = self.data[i + n + 1]
        top = a + (b - a) * u
        bottom = c + (d - c) * u
        return (top + (bottom - top) * v) * 0.01

    def surface(self, x: float, z: float, chunk: float = 400.0, n: int = 51) -> float:
        half = self.side * 0.5
        count = max(round(self.side / chunk), 1.0)
        step = chunk / (n - 1)

        def axis(val: float):
            idx = min(max(math.floor((val + half) / chunk), 0.0), count - 1.0)
            start = -half + idx * chunk
            cell = min(max(math.floor((val - start) / step), 0.0), float(n - 2))
            p = start + cell * step
            return p, min(max((val - p) / step, 0.0), 1.0)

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
                u = i * w * 0.25
                for j in range(-2, 3):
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


def load_catalog_slabs():
    idx_path = os.path.join(ROOT, "public/assets/objects/index.json")
    with open(idx_path) as f:
        idx = json.load(f)["objects"]
    slabs = {}
    cats = {}
    for oid, info in idx.items():
        cat = info["category"]
        cats[oid] = cat
        if oid.startswith("roads.seg."):
            rpath = os.path.join(ROOT, f"public/assets/objects/catalog/{cat}/{oid}.json")
            with open(rpath) as f:
                rec = json.load(f)
            parts = rec.get("parts") or []
            if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                p0 = parts[0]
                sz = p0["size"]
                pos = p0.get("pos", [0.0, 0.0, 0.0])
                slabs[oid] = [sz[0], pos[1] + sz[1] * 0.5, sz[2]]
    return slabs, cats


def get_scale(p):
    s = p.get("scale", 1.0)
    if isinstance(s, (int, float)):
        return [float(s), float(s), float(s)]
    return [float(s[0]), float(s[1]), float(s[2])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zone", default="z27")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    manifest = json.load(open(os.path.join(ROOT, "public/world/manifest.json")))
    hf = Heightfield(
        os.path.join(ROOT, "public/world/heightmap.bin"),
        int(manifest["heightmap"]["res"]),
        float(manifest["sizeM"]),
    )
    slabs, cats = load_catalog_slabs()

    zdir = os.path.join(ROOT, f"public/world/part2/{args.zone}")
    zjson = json.load(open(os.path.join(zdir, "zone.json")))
    chunks = sorted(zjson["chunks"])

    totals = {
        "zone": args.zone,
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

    for ck in chunks:
        cpath = os.path.join(zdir, "chunks", f"{ck}.json")
        cdata = json.load(open(cpath))
        row = {
            "placements": len(cdata["placements"]),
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
        for idx_p, p in enumerate(cdata["placements"]):
            oid = p.get("ref") or p.get("id")
            pos = p["pos"]
            rot = float(p.get("rotY", p.get("rotation", 0.0)))
            if oid in slabs:
                sc = get_scale(p)
                sl = slabs[oid]
                size = [sl[0] * sc[0], sl[1] * sc[1], sl[2] * sc[2]]
                g = hf.grade(pos, rot, size)
                row["roads"] += 1
                totals["roads"] += 1
                if g["center"] < ROAD_LOW:
                    row["centerBuried"] += 1
                    totals["centerBuried"] += 1
                    if totals["deepest"] is None or g["center"] < totals["deepest"]["clearance"]:
                        totals["deepest"] = {"chunk": ck, "index": idx_p, "id": oid, "xyz": pos, "clearance": round(g["center"], 4)}
                if g["low"] < ROAD_LOW:
                    row["anyBuried"] += 1
                    totals["anyBuried"] += 1
                if g["high"] < ROAD_LOW:
                    row["allBuried"] += 1
                    totals["allBuried"] += 1
                if g["center"] > HIGH:
                    row["centerFloat"] += 1
                    totals["centerFloat"] += 1
                    if totals["highest"] is None or g["center"] > totals["highest"]["clearance"]:
                        totals["highest"] = {"chunk": ck, "index": idx_p, "id": oid, "xyz": pos, "clearance": round(g["center"], 4)}
                if g["high"] > HIGH:
                    row["anyFloat"] += 1
                    totals["anyFloat"] += 1
                if abs(g["base_delta"]) > 0.1:
                    totals["pivotOver10cm"] += 1
            elif (
                cats.get(oid) in ("vegetation", "vehicles")
                or oid.startswith("lights.post.")
                or oid.startswith(f"handmade_{args.zone}.bldg.")
            ):
                g = hf.grade(pos, rot, [0.0, 0.0, 0.0])
                row["roots"] += 1
                totals["roots"] += 1
                if g["center"] < ROOT_LOW:
                    row["rootBuried"] += 1
                    totals["rootBuried"] += 1
                if g["center"] > HIGH:
                    row["rootFloat"] += 1
                    totals["rootFloat"] += 1
        totals["perChunk"][ck] = row

    if args.json:
        print(json.dumps(totals, indent=2))
        return

    print(f"=== GRADE AUDIT: {args.zone} (exact jw-bake rules: road B<-1cm F>+18cm, root B<-12cm F>+18cm) ===")
    print(f"{'chunk':<7} {'total':>6} {'roads':>5} {'Bmid':>5} {'Bany':>5} {'Ball':>5} {'Fmid':>5} {'Fany':>5} {'roots':>5} {'rootB':>5} {'rootF':>5}")
    for ck in chunks:
        r = totals["perChunk"][ck]
        print(f"{ck:<7} {r['placements']:>6} {r['roads']:>5} {r['centerBuried']:>5} {r['anyBuried']:>5} {r['allBuried']:>5} {r['centerFloat']:>5} {r['anyFloat']:>5} {r['roots']:>5} {r['rootBuried']:>5} {r['rootFloat']:>5}")
    print("-" * 78)
    print(f"{'TOTAL':<7} {sum(r['placements'] for r in totals['perChunk'].values()):>6} {totals['roads']:>5} {totals['centerBuried']:>5} {totals['anyBuried']:>5} {totals['allBuried']:>5} {totals['centerFloat']:>5} {totals['anyFloat']:>5} {totals['roots']:>5} {totals['rootBuried']:>5} {totals['rootFloat']:>5}")
    if totals["roads"]:
        pct_b = 100.0 * totals["centerBuried"] / totals["roads"]
        pct_f = 100.0 * totals["centerFloat"] / totals["roads"]
        pct_ab = 100.0 * totals["anyBuried"] / totals["roads"]
        pct_af = 100.0 * totals["anyFloat"] / totals["roads"]
        print(f"Road rates: Bmid={pct_b:.2f}% Bany={pct_ab:.2f}% Fmid={pct_f:.2f}% Fany={pct_af:.2f}%")
    if totals["deepest"]:
        d = totals["deepest"]
        print(f"Deepest: {d['chunk']}[{d['index']}] {d['id']} {d['clearance']:+.3f}m at {d['xyz'][0]:.1f},{d['xyz'][2]:.1f}")
    if totals["highest"]:
        h = totals["highest"]
        print(f"Highest: {h['chunk']}[{h['index']}] {h['id']} {h['clearance']:+.3f}m at {h['xyz'][0]:.1f},{h['xyz'][2]:.1f}")


if __name__ == "__main__":
    main()
