#!/usr/bin/env python3
"""Exact Python mirror of rust/crates/jw-bake/src/world.rs + jw-height/src/lib.rs."""
import json
import math
import os
import struct
import sys

LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
Z23_DIR = os.path.join(REPO, "public/world/part2/z23/chunks")
CATALOG_ROOT = os.path.join(REPO, "public/assets/objects")


class Heightfield:
    def __init__(self, bin_path, res=1024, side=8000.0):
        with open(bin_path, "rb") as f:
            raw = f.read()
        self.n = res
        self.side = float(side)
        self.data = struct.unpack(f"<{res * res}H", raw)

    def height(self, x, z):
        n = self.n
        half = self.side / 2.0
        fx = ((x + half) / self.side) * (n - 1)
        ix = max(0, min(n - 2, int(math.floor(fx))))
        u = max(0.0, min(1.0, fx - ix))

        fz = ((z + half) / self.side) * (n - 1)
        iz = max(0, min(n - 2, int(math.floor(fz))))
        v = max(0.0, min(1.0, fz - iz))

        i = iz * n + ix
        a = float(self.data[i])
        b = float(self.data[i + 1])
        c = float(self.data[i + n])
        d = float(self.data[i + n + 1])
        top = a + (b - a) * u
        bottom = c + (d - c) * u
        return (top + (bottom - top) * v) / 100.0

    def surface(self, x, z, chunk=400.0, n=51):
        half = self.side / 2.0
        count = max(1.0, round(self.side / chunk))
        step = chunk / float(n - 1)

        def axis(val):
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

    def ground(self, x, z):
        return self.surface(x, z, 400.0, 51)

    def grade(self, pos, degrees, slab):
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
    with open(os.path.join(CATALOG_ROOT, "index.json")) as f:
        idx = json.load(f)["objects"]
    slabs = {}
    cats = {}
    for oid, meta in idx.items():
        cat = meta["category"]
        cats[oid] = cat
        if oid.startswith("roads.seg."):
            rpath = os.path.join(CATALOG_ROOT, "catalog", cat, f"{oid}.json")
            with open(rpath) as rf:
                rec = json.load(rf)
            parts = rec.get("parts") or []
            if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                p0 = parts[0]
                pos = p0.get("pos", [0, 0, 0])
                sz = p0["size"]
                slabs[oid] = (float(sz[0]), float(pos[1]) + float(sz[1]) * 0.5, float(sz[2]))
    return slabs, cats


def grade_zone(zone="z23"):
    with open(os.path.join(REPO, "public/world/manifest.json")) as f:
        man = json.load(f)
    hf = Heightfield(
        os.path.join(REPO, "public/world/heightmap.bin"),
        res=int(man["heightmap"]["res"]),
        side=float(man["sizeM"]),
    )
    slabs, cats = load_catalog_slabs()
    cdir = os.path.join(REPO, "public/world/part2", zone, "chunks")
    row = {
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
    }
    for fname in sorted(os.listdir(cdir)):
        if not fname.endswith(".json"):
            continue
        key = fname[:-5]
        with open(os.path.join(cdir, fname)) as f:
            data = json.load(f)
        for idx_p, p in enumerate(data.get("placements", [])):
            oid = p["ref"]
            pos = p["pos"]
            rot = float(p.get("rotY", 0.0))
            sc = p.get("scale", 1.0)
            if isinstance(sc, (int, float)):
                scale = (float(sc), float(sc), float(sc))
            else:
                scale = (float(sc[0]), float(sc[1]), float(sc[2]))
            if oid in slabs:
                sb = slabs[oid]
                sz = (sb[0] * scale[0], sb[1] * scale[1], sb[2] * scale[2])
                g = hf.grade(pos, rot, sz)
                row["roads"] += 1
                if g["center"] < ROAD_LOW:
                    row["centerBuried"] += 1
                    if row["deepest"] is None or row["deepest"]["clearance"] > g["center"]:
                        row["deepest"] = {"chunk": key, "index": idx_p, "id": oid, "xyz": pos, "clearance": round(g["center"], 4)}
                if g["low"] < ROAD_LOW:
                    row["anyBuried"] += 1
                if g["high"] < ROAD_LOW:
                    row["allBuried"] += 1
                if g["center"] > HIGH:
                    row["centerFloat"] += 1
                    if row["highest"] is None or row["highest"]["clearance"] < g["center"]:
                        row["highest"] = {"chunk": key, "index": idx_p, "id": oid, "xyz": pos, "clearance": round(g["center"], 4)}
                if g["high"] > HIGH:
                    row["anyFloat"] += 1
                if abs(g["base_delta"]) > 0.1:
                    row["pivotOver10cm"] += 1
            else:
                cat = cats.get(oid, "")
                if cat in ("vegetation", "vehicles") or oid.startswith("lights.post.") or oid.startswith(f"handmade_{zone}.bldg."):
                    g = hf.grade(pos, rot, (0.0, 0.0, 0.0))
                    row["roots"] += 1
                    if g["center"] < ROOT_LOW:
                        row["rootBuried"] += 1
                    if g["center"] > HIGH:
                        row["rootFloat"] += 1
    return row


if __name__ == "__main__":
    r = grade_zone("z23")
    if "--json" in sys.argv:
        print(json.dumps(r, indent=2))
    else:
        pct_bm = 100.0 * r["centerBuried"] / max(1, r["roads"])
        pct_ba = 100.0 * r["anyBuried"] / max(1, r["roads"])
        pct_fm = 100.0 * r["centerFloat"] / max(1, r["roads"])
        pct_fa = 100.0 * r["anyFloat"] / max(1, r["roads"])
        pct_rb = 100.0 * r["rootBuried"] / max(1, r["roots"])
        pct_rf = 100.0 * r["rootFloat"] / max(1, r["roots"])
        print(f"zone={r['zone']} roads={r['roads']} Bmid={r['centerBuried']} ({pct_bm:.2f}%) Bany={r['anyBuried']} ({pct_ba:.2f}%) Ball={r['allBuried']} Fmid={r['centerFloat']} ({pct_fm:.2f}%) Fany={r['anyFloat']} ({pct_fa:.2f}%)")
        print(f"roots={r['roots']} rootB={r['rootBuried']} ({pct_rb:.2f}%) rootF={r['rootFloat']} ({pct_rf:.2f}%)")
        print("deepest:", r["deepest"])
        print("highest:", r["highest"])
