#!/usr/bin/env python3
"""Exact Python mirror of rust/crates/jw-bake/src/world.rs --grade for z22."""
import json
import math
import struct
import sys
from collections import Counter
from pathlib import Path

REPO = Path("/tmp/p5w17_repo")
LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18


class Heightfield:
    def __init__(self, bin_path: Path, n: int, side: float):
        raw = bin_path.read_bytes()
        assert len(raw) == n * n * 2, f"Expected {n*n*2} bytes, got {len(raw)}"
        self.data = struct.unpack(f"<{n*n}H", raw)
        self.n = n
        self.side = side

    def height(self, x: float, z: float) -> float:
        def axis(coord: float):
            f = ((coord + self.side / 2.0) / self.side) * (self.n - 1)
            i = max(0, min(self.n - 2, math.floor(f)))
            u = max(0.0, min(1.0, f - i))
            return i, u

        ix, u = axis(x)
        iz, v = axis(z)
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

        def axis(v: float):
            idx = max(0.0, min(count - 1.0, math.floor((v + half) / chunk)))
            start = -half + idx * chunk
            cell = max(0.0, min(float(n - 2), math.floor((v - start) / step)))
            p = start + cell * step
            return p, max(0.0, min(1.0, (v - p) / step))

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
        w, top, d = float(slab[0]), float(slab[1]), float(slab[2])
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


def load_catalog_slabs():
    index = json.loads((REPO / "public/assets/objects/index.json").read_text())
    slabs = {}
    categories = {}
    for oid, item in index.get("objects", {}).items():
        cat = item.get("category", "")
        categories[oid] = cat
        if oid.startswith("roads.seg."):
            recipe_path = REPO / "public/assets/objects/catalog" / cat / f"{oid}.json"
            if recipe_path.exists():
                rec = json.loads(recipe_path.read_text())
                parts = rec.get("parts", [])
                if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                    p0 = parts[0]
                    sz = p0["size"]
                    ps = p0.get("pos", [0, 0, 0])
                    slabs[oid] = [float(sz[0]), float(ps[1]) + float(sz[1]) * 0.5, float(sz[2])]
    return slabs, categories


def main():
    manifest = json.loads((REPO / "public/world/manifest.json").read_text())
    h = Heightfield(
        REPO / "public/world/heightmap.bin",
        int(manifest["heightmap"]["res"]),
        float(manifest["sizeM"]),
    )
    slabs, categories = load_catalog_slabs()
    chunks = ["c14_12", "c14_13", "c14_14", "c15_12", "c15_13", "c15_14", "c16_12", "c16_13", "c16_14"]

    totals = Counter()
    deepest = None
    highest = None
    per_chunk = {}
    fam_counts = Counter()
    unique_refs = set()

    for cid in chunks:
        cpath = REPO / f"public/world/part2/z22/chunks/{cid}.json"
        data = json.loads(cpath.read_text())
        cr = Counter()
        for idx, p in enumerate(data["placements"]):
            ref = p["ref"]
            unique_refs.add(ref)
            fam_counts[ref.split(".")[0]] += 1
            pos = p["pos"]
            rot = float(p.get("rotY", 0.0))
            sc = p.get("scale", 1.0)
            if isinstance(sc, (int, float)):
                scale = [float(sc)] * 3
            else:
                scale = [float(sc[0]), float(sc[1]), float(sc[2])]

            if ref in slabs:
                slab = [slabs[ref][i] * scale[i] for i in range(3)]
                g = h.grade(pos, rot, slab)
                cr["roads"] += 1
                if g["center"] < ROAD_LOW:
                    cr["center_buried"] += 1
                    if deepest is None or g["center"] < deepest["clearance"]:
                        deepest = {"chunk": cid, "index": idx, "id": ref, "xyz": pos, "clearance": g["center"]}
                if g["low"] < ROAD_LOW:
                    cr["any_buried"] += 1
                if g["high"] < ROAD_LOW:
                    cr["all_buried"] += 1
                if g["center"] > HIGH:
                    cr["center_float"] += 1
                    if highest is None or g["center"] > highest["clearance"]:
                        highest = {"chunk": cid, "index": idx, "id": ref, "xyz": pos, "clearance": g["center"]}
                if g["high"] > HIGH:
                    cr["any_float"] += 1
                if abs(g["base_delta"]) > 0.1:
                    cr["pivot_over_10cm"] += 1
            else:
                cat = categories.get(ref, "")
                if cat in ("vegetation", "vehicles") or ref.startswith("lights.post.") or ref.startswith("handmade_z22.bldg."):
                    g = h.grade(pos, rot, [0.0, 0.0, 0.0])
                    cr["roots"] += 1
                    if g["center"] < ROOT_LOW:
                        cr["root_buried"] += 1
                    if g["center"] > HIGH:
                        cr["root_float"] += 1
        per_chunk[cid] = dict(cr)
        totals.update(cr)

    out = {
        "zone": "z22",
        "unique_refs": len(unique_refs),
        "totals": dict(totals),
        "per_chunk": per_chunk,
        "deepest": deepest,
        "highest": highest,
        "families": dict(fam_counts.most_common(25)),
    }
    if "--json" in sys.argv:
        print(json.dumps(out, indent=2))
    else:
        t = totals
        roads = max(1, t["roads"])
        print(f"z22 GRADE SUMMARY (unique refs: {len(unique_refs)} / 512, road slab recipes: {len(slabs)})")
        print(f"  Roads: {t['roads']} | Bmid: {t['center_buried']} ({100*t['center_buried']/roads:.2f}%) | Bany: {t['any_buried']} ({100*t['any_buried']/roads:.2f}%) | Ball: {t['all_buried']} | Fmid: {t['center_float']} ({100*t['center_float']/roads:.2f}%) | Fany: {t['any_float']} ({100*t['any_float']/roads:.2f}%)")
        print(f"  Roots: {t['roots']} | rootB: {t['root_buried']} | rootF: {t['root_float']}")
        if deepest:
            print(f"  Deepest road: {deepest['chunk']}[{deepest['index']}] {deepest['id']} {deepest['clearance']:+.3f}m at ({deepest['xyz'][0]:.1f}, {deepest['xyz'][2]:.1f})")
        if highest:
            print(f"  Highest road: {highest['chunk']}[{highest['index']}] {highest['id']} {highest['clearance']:+.3f}m at ({highest['xyz'][0]:.1f}, {highest['xyz'][2]:.1f})")
        print("\nPer-chunk:")
        print(f"{'chunk':<8} {'roads':>5} {'Bmid':>5} {'Bany':>5} {'Ball':>5} {'Fmid':>5} {'Fany':>5} {'roots':>6} {'rootB':>5} {'rootF':>5}")
        for cid in chunks:
            c = per_chunk[cid]
            print(f"{cid:<8} {c.get('roads',0):>5} {c.get('center_buried',0):>5} {c.get('any_buried',0):>5} {c.get('all_buried',0):>5} {c.get('center_float',0):>5} {c.get('any_float',0):>5} {c.get('roots',0):>6} {c.get('root_buried',0):>5} {c.get('root_float',0):>5}")


if __name__ == "__main__":
    main()
