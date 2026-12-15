#!/usr/bin/env python3
"""
Exact Python port of rust/crates/jw-bake/src/world.rs + jw-height/src/lib.rs --grade
for Zone z21 (City Palace & Jantar Mantar Core) + z_vibes overlay in rect [12,12,13,14].
"""
import json, math, struct, sys
from pathlib import Path

LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18
CHUNKS = ["c12_12", "c12_13", "c12_14", "c13_12", "c13_13", "c13_14"]


class Heightfield:
    def __init__(self, root: Path):
        manifest = json.loads((root / "public/world/manifest.json").read_text())
        self.n = int(manifest["heightmap"]["res"])
        self.side = float(manifest["sizeM"])
        raw = (root / "public/world/heightmap.bin").read_bytes()
        assert len(raw) == self.n * self.n * 2
        self.data = struct.unpack(f"<{self.n * self.n}H", raw)

    def height(self, x: float, z: float) -> float:
        def axis(coord: float):
            f = ((coord + self.side / 2.0) / self.side) * (self.n - 1)
            i = max(0, min(int(math.floor(f)), self.n - 2))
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
        bot = c + (d - c) * u
        return (top + (bot - top) * v) / 100.0

    def ground(self, x: float, z: float, chunk: float = 400.0, n: int = 51) -> float:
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

    def grade(self, pos, degrees: float, slab):
        x, y, z = float(pos[0]), float(pos[1]), float(pos[2])
        w, top, d = slab
        dem = self.height(x, z)
        surf = self.ground(x, z)
        center = y + top - surf
        low, high = center, center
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


def load_catalog_meta(root: Path):
    idx = json.loads((root / "public/assets/objects/index.json").read_text())
    objs = idx["objects"]
    slabs = {}
    cats = {}
    for oid, info in objs.items():
        cat = info["category"]
        cats[oid] = cat
        if oid.startswith("roads.seg."):
            rec_path = root / f"public/assets/objects/catalog/{cat}/{oid}.json"
            rec = json.loads(rec_path.read_text())
            parts = rec.get("parts", [])
            if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                p0 = parts[0]
                slabs[oid] = [
                    float(p0["size"][0]),
                    float(p0.get("pos", [0, 0, 0])[1]) + float(p0["size"][1]) * 0.5,
                    float(p0["size"][2]),
                ]
    return slabs, cats


def get_scale(p):
    sc = p.get("scale", 1.0)
    if isinstance(sc, (int, float)):
        return [float(sc), float(sc), float(sc)]
    return [float(sc[0]), float(sc[1]), float(sc[2])]


def main():
    root = Path(__file__).resolve().parents[3]
    hf = Heightfield(root)
    slabs, cats = load_catalog_meta(root)
    as_json = "--json" in sys.argv

    per_chunk = {}
    totals = {
        "zone": "z21",
        "roads": 0, "centerBuried": 0, "anyBuried": 0, "allBuried": 0,
        "centerFloat": 0, "anyFloat": 0, "pivotOver10cm": 0,
        "roots": 0, "rootBuried": 0, "rootFloat": 0,
        "deepest": None, "highest": None,
        "footpaths": 0, "fpBuried": 0, "fpFloat": 0,
    }

    for ck in CHUNKS:
        data = json.loads((root / f"public/world/part2/z21/chunks/{ck}.json").read_text())
        row = {
            "chunk": ck,
            "placements": len(data["placements"]),
            "roads": 0, "centerBuried": 0, "anyBuried": 0, "allBuried": 0,
            "centerFloat": 0, "anyFloat": 0, "pivotOver10cm": 0,
            "roots": 0, "rootBuried": 0, "rootFloat": 0,
            "deepest": None, "highest": None,
        }
        for i, p in enumerate(data["placements"]):
            ref = p["ref"]
            pos = p["pos"]
            rot = float(p.get("rotY", 0.0))
            sc = get_scale(p)
            if ref in slabs:
                s = slabs[ref]
                sz = [s[0] * sc[0], s[1] * sc[1], s[2] * sc[2]]
                g = hf.grade(pos, rot, sz)
                row["roads"] += 1
                if g["center"] < ROAD_LOW: row["centerBuried"] += 1
                if g["low"] < ROAD_LOW: row["anyBuried"] += 1
                if g["high"] < ROAD_LOW: row["allBuried"] += 1
                if g["center"] > HIGH: row["centerFloat"] += 1
                if g["high"] > HIGH: row["anyFloat"] += 1
                if abs(g["base_delta"]) > 0.1: row["pivotOver10cm"] += 1
                ex = {"chunk": ck, "index": i, "id": ref, "xyz": pos, "clearance": round(g["center"], 4)}
                if g["center"] < ROAD_LOW:
                    if row["deepest"] is None or g["center"] < row["deepest"]["clearance"]:
                        row["deepest"] = ex
                    if totals["deepest"] is None or g["center"] < totals["deepest"]["clearance"]:
                        totals["deepest"] = ex
                if g["center"] > HIGH:
                    if row["highest"] is None or g["center"] > row["highest"]["clearance"]:
                        row["highest"] = ex
                    if totals["highest"] is None or g["center"] > totals["highest"]["clearance"]:
                        totals["highest"] = ex
            elif cats.get(ref) in ("vegetation", "vehicles") or ref.startswith("lights.post.") or ref.startswith("handmade_z21.bldg.") or ref.startswith("handmade_p5w16.bldg."):
                g = hf.grade(pos, rot, [0.0, 0.0, 0.0])
                row["roots"] += 1
                if g["center"] < ROOT_LOW: row["rootBuried"] += 1
                if g["center"] > HIGH: row["rootFloat"] += 1
        per_chunk[ck] = row
        for k in ("roads", "centerBuried", "anyBuried", "allBuried", "centerFloat", "anyFloat", "pivotOver10cm", "roots", "rootBuried", "rootFloat"):
            totals[k] += row[k]

    if as_json:
        print(json.dumps({"totals": totals, "chunks": per_chunk}, indent=2))
        return

    print("z21 Grade Audit (exact jw-bake --grade semantics: B < -1cm, F > +18cm, Root < -12cm or > +18cm)")
    print(f"{'chunk':<8} {'roads':>5} {'Bmid':>5} {'Bany':>5} {'Ball':>5} {'Fmid':>5} {'Fany':>5} {'roots':>5} {'rootB':>5} {'rootF':>5}  worst")
    for ck in CHUNKS:
        r = per_chunk[ck]
        w = ""
        if r["deepest"]:
            w += f"deep={r['deepest']['clearance']:+.3f}m@{r['deepest']['index']}"
        if r["highest"]:
            w += f" high={r['highest']['clearance']:+.3f}m@{r['highest']['index']}"
        print(f"{ck:<8} {r['roads']:5d} {r['centerBuried']:5d} {r['anyBuried']:5d} {r['allBuried']:5d} {r['centerFloat']:5d} {r['anyFloat']:5d} {r['roots']:5d} {r['rootBuried']:5d} {r['rootFloat']:5d}  {w}")
    t = totals
    b_pct = 100.0 * t["centerBuried"] / max(1, t["roads"])
    f_pct = 100.0 * t["centerFloat"] / max(1, t["roads"])
    print("-" * 82)
    print(f"{'TOTAL':<8} {t['roads']:5d} {t['centerBuried']:5d} {t['anyBuried']:5d} {t['allBuried']:5d} {t['centerFloat']:5d} {t['anyFloat']:5d} {t['roots']:5d} {t['rootBuried']:5d} {t['rootFloat']:5d}  Bmid={b_pct:.2f}% Fmid={f_pct:.2f}%")


if __name__ == "__main__":
    main()
