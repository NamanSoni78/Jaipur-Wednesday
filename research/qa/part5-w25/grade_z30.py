#!/usr/bin/env python3
"""Exact Python port of rust/crates/jw-height + jw-bake --grade for Zone z30."""
import json, math, struct, sys
from pathlib import Path

ROOT = Path("/dev/shm/jw/Jaipur-Wednesday")
LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18

class Heightfield:
    def __init__(self, path: Path, n: int = 1025, side: float = 8000.0):
        raw = path.read_bytes()
        # Check manifest for exact n/side if available
        self.n = int(round(math.sqrt(len(raw) // 2)))
        self.side = side
        self.data = struct.unpack(f"<{self.n * self.n}H", raw)

    def height(self, x: float, z: float) -> float:
        def axis(coord):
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

    def surface(self, x: float, z: float, chunk: float = 400.0, n: int = 51) -> float:
        half = self.side / 2.0
        count = max(1.0, round(self.side / chunk))
        step = chunk / (n - 1)
        def axis(v):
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
                for j in range(-2, 3):
                    u = i * w * 0.25
                    v = j * d * 0.25
                    delta = y + top - self.ground(x + c * u + s * v, z - s * u + c * v)
                    if delta < low: low = delta
                    if delta > high: high = delta
        return {
            "dem": dem, "surface": surf, "base_delta": y - dem,
            "center": center, "low": low, "high": high,
        }

def load_catalog_slabs():
    idx = json.loads((ROOT / "public/assets/objects/index.json").read_text())
    entries = idx["objects"] if isinstance(idx, dict) and "objects" in idx else idx
    if isinstance(entries, dict):
        entries = list(entries.values())
    slabs = {}
    cats = {}
    for e in entries:
        oid = e["id"]
        cat = e["category"]
        cats[oid] = cat
        if oid.startswith("roads.seg."):
            rec_path = ROOT / "public/assets/objects/catalog" / cat / f"{oid}.json"
            if rec_path.exists():
                rec = json.loads(rec_path.read_text())
                parts = rec.get("parts", [])
                if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                    p0 = parts[0]
                    sz = p0["size"]
                    pos = p0.get("pos", [0.0, 0.0, 0.0])
                    slabs[oid] = [sz[0], pos[1] + sz[1] * 0.5, sz[2]]
    return slabs, cats

def main():
    manifest = json.loads((ROOT / "public/world/manifest.json").read_text())
    hm_n = manifest.get("heightmapSize", 1025)
    world_side = manifest.get("worldSizeM", 8000.0)
    hf = Heightfield(ROOT / "public/world/heightmap.bin", hm_n, world_side)
    slabs, cats = load_catalog_slabs()

    chunks = [f"c{x}_19" for x in range(10, 17)]
    as_json = "--json" in sys.argv
    rows = []
    tot = {k: 0 for k in ["roads","centerBuried","anyBuried","allBuried","centerFloat","anyFloat","pivotOver10cm","roots","rootBuried","rootFloat"]}
    deepest_all = None
    highest_all = None

    for ck in chunks:
        data = json.loads((ROOT / f"public/world/part2/z30/chunks/{ck}.json").read_text())
        r = {k: 0 for k in tot}
        r["chunk"] = ck
        r["placements"] = len(data["placements"])
        deepest = None
        highest = None
        for idx, p in enumerate(data["placements"]):
            oid = p["ref"]
            pos = p["pos"]
            rot = float(p.get("rotY", 0.0))
            sc = p.get("scale", 1.0)
            sc = [sc, sc, sc] if isinstance(sc, (int, float)) else list(sc)
            if oid in slabs:
                sl = slabs[oid]
                size = [sl[i] * sc[i] for i in range(3)]
                g = hf.grade(pos, rot, size)
                r["roads"] += 1
                if g["center"] < ROAD_LOW: r["centerBuried"] += 1
                if g["low"] < ROAD_LOW: r["anyBuried"] += 1
                if g["high"] < ROAD_LOW: r["allBuried"] += 1
                if g["center"] > HIGH: r["centerFloat"] += 1
                if g["high"] > HIGH: r["anyFloat"] += 1
                if abs(g["base_delta"]) > 0.1: r["pivotOver10cm"] += 1
                ex = {"chunk": ck, "index": idx, "id": oid, "xyz": pos, "clearance": round(g["center"], 4)}
                if g["center"] < ROAD_LOW and (deepest is None or g["center"] < deepest["clearance"]):
                    deepest = ex
                if g["center"] > HIGH and (highest is None or g["center"] > highest["clearance"]):
                    highest = ex
            else:
                cat = cats.get(oid, "")
                if cat in ("vegetation", "vehicles") or oid.startswith("lights.post.") or oid.startswith("handmade_z30.bldg.") or oid.startswith("handmade_p5w25.bldg."):
                    g = hf.grade(pos, rot, [0.0, 0.0, 0.0])
                    r["roots"] += 1
                    if g["center"] < ROOT_LOW: r["rootBuried"] += 1
                    if g["center"] > HIGH: r["rootFloat"] += 1
        r["deepest"] = deepest
        r["highest"] = highest
        rows.append(r)
        for k in tot:
            tot[k] += r[k]
        if deepest and (deepest_all is None or deepest["clearance"] < deepest_all["clearance"]):
            deepest_all = deepest
        if highest and (highest_all is None or highest["clearance"] > highest_all["clearance"]):
            highest_all = highest

    if as_json:
        print(json.dumps({"zone": "z30", "total": tot, "deepest": deepest_all, "highest": highest_all, "chunks": rows}, indent=2))
        return

    print("Road slab vs rendered grade, 5x5 footprint. B < -1 cm, F > +18 cm. Root flags < -12 cm or > +18 cm.")
    print(f"{'chunk':<8} {'plcmts':>6} {'roads':>5} {'Bmid':>5} {'Bany':>5} {'Ball':>5} {'Fmid':>5} {'Fany':>5} {'roots':>5} {'rootB':>5} {'rootF':>5}   worst")
    for r in rows:
        w = ""
        if r["deepest"]:
            e = r["deepest"]
            w = f"B {e['chunk']}[{e['index']}] {e['clearance']:+.3f}m"
        elif r["highest"]:
            e = r["highest"]
            w = f"F {e['chunk']}[{e['index']}] {e['clearance']:+.3f}m"
        print(f"{r['chunk']:<8} {r['placements']:>6} {r['roads']:>5} {r['centerBuried']:>5} {r['anyBuried']:>5} {r['allBuried']:>5} {r['centerFloat']:>5} {r['anyFloat']:>5} {r['roots']:>5} {r['rootBuried']:>5} {r['rootFloat']:>5}   {w}")
    print("-" * 92)
    pct_b = 100.0 * tot["centerBuried"] / max(1, tot["roads"])
    pct_f = 100.0 * tot["centerFloat"] / max(1, tot["roads"])
    pct_any_b = 100.0 * tot["anyBuried"] / max(1, tot["roads"])
    pct_any_f = 100.0 * tot["anyFloat"] / max(1, tot["roads"])
    print(f"{'z30 TOT':<8} {sum(r['placements'] for r in rows):>6} {tot['roads']:>5} {tot['centerBuried']:>5} {tot['anyBuried']:>5} {tot['allBuried']:>5} {tot['centerFloat']:>5} {tot['anyFloat']:>5} {tot['roots']:>5} {tot['rootBuried']:>5} {tot['rootFloat']:>5}")
    print(f"Rates: Bmid={pct_b:.2f}%, Bany={pct_any_b:.2f}%, Fmid={pct_f:.2f}%, Fany={pct_any_f:.2f}%")

if __name__ == "__main__":
    main()
