#!/usr/bin/env python3
"""Exact Python port of rust/crates/jw-height + jw-bake --grade for z03 & z07."""
import json, math, os, struct, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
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
        self.side = float(side)

    def height(self, x: float, z: float) -> float:
        half = self.side / 2.0
        n1 = self.n - 1
        fx = ((x + half) / self.side) * n1
        ix = min(max(int(math.floor(fx)), 0), self.n - 2)
        u = min(max(fx - ix, 0.0), 1.0)
        fz = ((z + half) / self.side) * n1
        iz = min(max(int(math.floor(fz)), 0), self.n - 2)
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

    def grade(self, pos, rot_deg: float, slab):
        x, y, z = pos
        w, top, d = slab
        dem = self.height(x, z)
        surf = self.ground(x, z)
        center = y + top - surf
        low = center
        high = center
        if w > 0.0 or d > 0.0:
            rad = math.radians(rot_deg)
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


def load_catalog():
    idx = json.loads((ROOT / "public/assets/objects/index.json").read_text())
    cat = {}
    for oid, meta in idx["objects"].items():
        category = meta["category"]
        slab = None
        if oid.startswith("roads.seg."):
            rpath = ROOT / "public/assets/objects/catalog" / category / f"{oid}.json"
            if rpath.exists():
                r = json.loads(rpath.read_text())
                parts = r.get("parts") or []
                if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                    p0 = parts[0]
                    slab = [
                        float(p0["size"][0]),
                        float(p0["pos"][1]) + float(p0["size"][1]) * 0.5,
                        float(p0["size"][2]),
                    ]
        cat[oid] = {"category": category, "slab": slab}
    return cat


def grade_zones(zones=("z03", "z07"), as_json=False):
    manifest = json.loads((ROOT / "public/world/manifest.json").read_text())
    hf = Heightfield(
        ROOT / "public/world/heightmap.bin",
        int(manifest["heightmap"]["res"]),
        float(manifest["sizeM"]),
    )
    cat = load_catalog()
    results = []
    for zone in zones:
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
            "chunks": {},
        }
        chunk_dir = ROOT / "public/world/part2" / zone / "chunks"
        for cp in sorted(chunk_dir.glob("*.json")):
            data = json.loads(cp.read_text())
            key = data["chunk"]
            crow = {"roads": 0, "centerBuried": 0, "anyBuried": 0, "centerFloat": 0, "anyFloat": 0, "roots": 0, "rootBuried": 0, "rootFloat": 0}
            for idx, p in enumerate(data.get("placements", [])):
                ref = p["ref"]
                entry = cat.get(ref)
                if not entry:
                    continue
                pos = p["pos"]
                rot = float(p.get("rotY", 0.0))
                sc = p.get("scale", 1.0)
                if isinstance(sc, (int, float)):
                    sc = [float(sc), float(sc), float(sc)]
                else:
                    sc = [float(sc[0]), float(sc[1]), float(sc[2])]
                if entry["slab"] is not None:
                    slab = [entry["slab"][i] * sc[i] for i in range(3)]
                    g = hf.grade(pos, rot, slab)
                    row["roads"] += 1
                    crow["roads"] += 1
                    if g["center"] < ROAD_LOW:
                        row["centerBuried"] += 1
                        crow["centerBuried"] += 1
                        if row["deepest"] is None or row["deepest"]["clearance"] > g["center"]:
                            row["deepest"] = {"chunk": key, "index": idx, "id": ref, "xyz": pos, "clearance": round(g["center"], 4)}
                    if g["low"] < ROAD_LOW:
                        row["anyBuried"] += 1
                        crow["anyBuried"] += 1
                    if g["high"] < ROAD_LOW:
                        row["allBuried"] += 1
                    if g["center"] > HIGH:
                        row["centerFloat"] += 1
                        crow["centerFloat"] += 1
                        if row["highest"] is None or row["highest"]["clearance"] < g["center"]:
                            row["highest"] = {"chunk": key, "index": idx, "id": ref, "xyz": pos, "clearance": round(g["center"], 4)}
                    if g["high"] > HIGH:
                        row["anyFloat"] += 1
                        crow["anyFloat"] += 1
                    if abs(g["base_delta"]) > 0.1:
                        row["pivotOver10cm"] += 1
                elif (
                    entry["category"] in ("vegetation", "vehicles")
                    or ref.startswith("lights.post.")
                    or ref.startswith(f"handmade_{zone}.bldg.")
                    or ref.startswith("handmade_p5w3.bldg.")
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
            row["chunks"][key] = crow
        results.append(row)

    if as_json:
        print(json.dumps(results, indent=2))
    else:
        print("Road slab vs rendered grade, 5x5 footprint. B < -1 cm, F > +18 cm. Root flags < -12 cm or > +18 cm.")
        print(f"{'zone':<6} {'roads':>5} {'Bmid':>6} {'Bany':>6} {'Ball':>6} {'Fmid':>6} {'Fany':>6} {'roots':>6} {'rootB':>6} {'rootF':>6}")
        for r in results:
            print(f"{r['zone']:<6} {r['roads']:5d} {r['centerBuried']:6d} {r['anyBuried']:6d} {r['allBuried']:6d} {r['centerFloat']:6d} {r['anyFloat']:6d} {r['roots']:6d} {r['rootBuried']:6d} {r['rootFloat']:6d}")
            if r["deepest"]:
                d = r["deepest"]
                print(f"  deepest: {d['chunk']}[{d['index']}] {d['id']} {d['clearance']:+.3f}m at {d['xyz'][0]:.1f},{d['xyz'][2]:.1f}")
            if r["highest"]:
                h = r["highest"]
                print(f"  highest: {h['chunk']}[{h['index']}] {h['id']} {h['clearance']:+.3f}m at {h['xyz'][0]:.1f},{h['xyz'][2]:.1f}")


if __name__ == "__main__":
    as_json = "--json" in sys.argv
    zones = [a for a in sys.argv[1:] if not a.startswith("-")] or ["z03", "z07"]
    grade_zones(zones, as_json)
