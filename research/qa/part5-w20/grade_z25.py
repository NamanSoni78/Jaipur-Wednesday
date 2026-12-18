#!/usr/bin/env python3
"""Exact Python port of rust/crates/jw-bake/src/world.rs + jw-height/src/lib.rs
grade checker for z25 (plus z_vibes overlay in z25 chunks).
"""
import json, math, os, struct, sys

LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18

ROOT = "/tmp/w20"
WORLD = os.path.join(ROOT, "public/world/part2")
OBJ_ROOT = os.path.join(ROOT, "public/assets/objects")


class Heightfield:
    def __init__(self):
        with open(os.path.join(ROOT, "public/world/manifest.json")) as f:
            manifest = json.load(f)
        self.n = int(manifest["heightmap"]["res"])
        self.side = float(manifest["sizeM"])
        raw = open(os.path.join(ROOT, "public/world/heightmap.bin"), "rb").read()
        assert len(raw) == self.n * self.n * 2
        self.data = struct.unpack(f"<{self.n * self.n}H", raw)

    def height(self, x: float, z: float) -> float:
        half = self.side / 2.0
        nm1 = self.n - 1
        nm2 = self.n - 2
        fx = ((x + half) / self.side) * nm1
        ix = min(max(int(math.floor(fx)), 0), nm2)
        u = min(max(fx - ix, 0.0), 1.0)
        fz = ((z + half) / self.side) * nm1
        iz = min(max(int(math.floor(fz)), 0), nm2)
        v = min(max(fz - iz, 0.0), 1.0)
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
        count = max(round(self.side / chunk), 1.0)
        step = chunk / (n - 1)
        def axis(val):
            idx = min(max(math.floor((val + half) / chunk), 0.0), count - 1.0)
            start = -half + idx * chunk
            cell = min(max(math.floor((val - start) / step), 0.0), float(n - 2))
            p = start + cell * step
            t = min(max((val - p) / step, 0.0), 1.0)
            return p, t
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
            s, c = math.sin(rad), math.cos(rad)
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


def load_catalog_info():
    with open(os.path.join(OBJ_ROOT, "index.json")) as f:
        idx = json.load(f)["objects"]
    info = {}
    for oid, meta in idx.items():
        cat = meta["category"]
        slab = None
        if oid.startswith("roads.seg."):
            rpath = os.path.join(OBJ_ROOT, "catalog", cat, f"{oid}.json")
            if os.path.exists(rpath):
                with open(rpath) as rf:
                    rec = json.load(rf)
                parts = rec.get("parts", [])
                if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                    p0 = parts[0]
                    slab = [float(p0["size"][0]), float(p0["pos"][1]) + float(p0["size"][1]) * 0.5, float(p0["size"][2])]
        info[oid] = {"category": cat, "slab": slab}
    return info


def main():
    hf = Heightfield()
    cat = load_catalog_info()
    with open(os.path.join(WORLD, "z25/zone.json")) as f:
        zone = json.load(f)
    chunks = zone["chunks"]

    tot = {
        "zone": "z25",
        "roads": 0, "centerBuried": 0, "anyBuried": 0, "allBuried": 0,
        "centerFloat": 0, "anyFloat": 0, "pivotOver10cm": 0,
        "roots": 0, "rootBuried": 0, "rootFloat": 0,
        "deepest": None, "highest": None,
        "chunks": {}
    }

    for ck in chunks:
        cpath = os.path.join(WORLD, "z25/chunks", f"{ck}.json")
        with open(cpath) as f:
            data = json.load(f)
        cs = {
            "placements": len(data["placements"]),
            "roads": 0, "centerBuried": 0, "anyBuried": 0, "allBuried": 0,
            "centerFloat": 0, "anyFloat": 0, "pivotOver10cm": 0,
            "roots": 0, "rootBuried": 0, "rootFloat": 0,
        }
        for i, p in enumerate(data["placements"]):
            oid = p.get("id") or p.get("ref")
            meta = cat.get(oid)
            if not meta:
                continue
            pos = p["pos"]
            rot = float(p.get("rotY", p.get("rotation", 0.0)) or 0.0)
            sc = p.get("scale", 1.0)
            if isinstance(sc, (int, float)):
                scale = [float(sc), float(sc), float(sc)]
            else:
                scale = [float(sc[0]), float(sc[1]), float(sc[2])]
            slab = meta["slab"]
            if slab is not None:
                size = [slab[0] * scale[0], slab[1] * scale[1], slab[2] * scale[2]]
                g = hf.grade(pos, rot, size)
                for d in (tot, cs):
                    d["roads"] += 1
                    d["centerBuried"] += int(g["center"] < ROAD_LOW)
                    d["anyBuried"] += int(g["low"] < ROAD_LOW)
                    d["allBuried"] += int(g["high"] < ROAD_LOW)
                    d["centerFloat"] += int(g["center"] > HIGH)
                    d["anyFloat"] += int(g["high"] > HIGH)
                    d["pivotOver10cm"] += int(abs(g["base_delta"]) > 0.1)
                if g["center"] < ROAD_LOW and (tot["deepest"] is None or tot["deepest"]["clearance"] > g["center"]):
                    tot["deepest"] = {"chunk": ck, "index": i, "id": oid, "xyz": pos, "clearance": round(g["center"], 4)}
                if g["center"] > HIGH and (tot["highest"] is None or tot["highest"]["clearance"] < g["center"]):
                    tot["highest"] = {"chunk": ck, "index": i, "id": oid, "xyz": pos, "clearance": round(g["center"], 4)}
            elif meta["category"] in ("vegetation", "vehicles") or oid.startswith("lights.post.") or oid.startswith("handmade_z25.bldg.") or oid.startswith("handmade_p5w20.bldg."):
                g = hf.grade(pos, rot, [0.0, 0.0, 0.0])
                for d in (tot, cs):
                    d["roots"] += 1
                    d["rootBuried"] += int(g["center"] < ROOT_LOW)
                    d["rootFloat"] += int(g["center"] > HIGH)
        tot["chunks"][ck] = cs

    if "--json" in sys.argv:
        print(json.dumps(tot, indent=2))
    else:
        print("Road slab vs rendered grade, 5x5 footprint. B < -1 cm, F > +18 cm. Root flags < -12 cm or > +18 cm.")
        print(f"z25 TOTAL: roads={tot['roads']} Bmid={tot['centerBuried']} ({100*tot['centerBuried']/max(tot['roads'],1):.2f}%) "
              f"Bany={tot['anyBuried']} Ball={tot['allBuried']} Fmid={tot['centerFloat']} ({100*tot['centerFloat']/max(tot['roads'],1):.2f}%) "
              f"Fany={tot['anyFloat']} piv>10cm={tot['pivotOver10cm']} | "
              f"roots={tot['roots']} rootB={tot['rootBuried']} ({100*tot['rootBuried']/max(tot['roots'],1):.2f}%) "
              f"rootF={tot['rootFloat']} ({100*tot['rootFloat']/max(tot['roots'],1):.2f}%)")
        print(f"  deepest: {tot['deepest']}")
        print(f"  highest: {tot['highest']}")
        print("\nPer-chunk:")
        print(f"{'chunk':<7} {'plcs':>6} {'roads':>5} {'Bmid':>5} {'Bany':>5} {'Ball':>5} {'Fmid':>5} {'Fany':>5} {'roots':>6} {'rootB':>5} {'rootF':>5}")
        for ck, cs in tot["chunks"].items():
            print(f"{ck:<7} {cs['placements']:>6} {cs['roads']:>5} {cs['centerBuried']:>5} {cs['anyBuried']:>5} {cs['allBuried']:>5} "
                  f"{cs['centerFloat']:>5} {cs['anyFloat']:>5} {cs['roots']:>6} {cs['rootBuried']:>5} {cs['rootFloat']:>5}")


if __name__ == "__main__":
    main()
