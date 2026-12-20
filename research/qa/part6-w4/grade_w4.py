#!/usr/bin/env python3
"""
Exact Python port of rust/crates/jw-bake/src/world.rs + jw-height/src/lib.rs --grade
for all 6 Part-6 W4 (Walled City & Core) territories: z19, z20, z21, z22, z23, z27.
"""
import json, math, struct, sys
from pathlib import Path

LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18

ZONES = [
    ("p5w14", "z19", "Civil Lines & Sindhi Camp Approach"),
    ("p5w15", "z20", "Chandpole & West Walled City"),
    ("p5w16", "z21", "City Palace & Jantar Mantar Core"),
    ("p5w17", "z22", "MI Road & Ram Niwas East"),
    ("p5w18", "z23", "Johari, Bapu & Walled City South"),
    ("p5w22", "z27", "Ganga Jamuna & C-Scheme South"),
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
        return {"dem": dem, "surface": surf, "center": center, "low": low, "high": high}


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
            if rec_path.exists():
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


def grade_zone(root: Path, hf: Heightfield, slabs: dict, cats: dict, terr: str, zone: str, name: str):
    zdir = root / "public/world/part2" / zone / "chunks"
    chunks = sorted(p.stem for p in zdir.glob("c*.json"))
    tot = {
        "territory": terr, "zone": zone, "name": name, "chunks": len(chunks),
        "placements": 0, "roads": 0, "Bmid": 0, "Ball": 0, "Fmid": 0,
        "roots": 0, "rootB": 0, "rootF": 0, "deepest": None, "highest": None,
    }
    for ck in chunks:
        data = json.loads((zdir / f"{ck}.json").read_text())
        tot["placements"] += len(data["placements"])
        for i, p in enumerate(data["placements"]):
            ref = p["ref"]
            pos = p["pos"]
            rot = float(p.get("rotY", 0.0))
            sc = get_scale(p)
            if ref in slabs:
                s = slabs[ref]
                sz = [s[0] * sc[0], s[1] * sc[1], s[2] * sc[2]]
                g = hf.grade(pos, rot, sz)
                tot["roads"] += 1
                if g["center"] < ROAD_LOW:
                    tot["Bmid"] += 1
                    if tot["deepest"] is None or g["center"] < tot["deepest"]["clearance"]:
                        tot["deepest"] = {"chunk": ck, "idx": i, "ref": ref, "clearance": round(g["center"], 4)}
                if g["high"] < ROAD_LOW:
                    tot["Ball"] += 1
                if g["center"] > HIGH:
                    tot["Fmid"] += 1
                    if tot["highest"] is None or g["center"] > tot["highest"]["clearance"]:
                        tot["highest"] = {"chunk": ck, "idx": i, "ref": ref, "clearance": round(g["center"], 4)}
            elif cats.get(ref, "").startswith("handmade_") or ref.startswith(("buildings.", "heritage.", "walls_gates.")):
                if ".ground." in ref or ".plinth." in ref or ".road." in ref:
                    continue
                surf = hf.ground(float(pos[0]), float(pos[2]))
                delta = float(pos[1]) - surf
                tot["roots"] += 1
                if delta < ROOT_LOW:
                    tot["rootB"] += 1
                elif delta > HIGH:
                    tot["rootF"] += 1
    tot["Bmid_pct"] = round(100.0 * tot["Bmid"] / max(1, tot["roads"]), 3)
    tot["Fmid_pct"] = round(100.0 * tot["Fmid"] / max(1, tot["roads"]), 3)
    return tot


def main():
    root = Path(__file__).resolve().parents[3]
    hf = Heightfield(root)
    slabs, cats = load_catalog_meta(root)
    as_json = "--json" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("-")]
    results = []
    for terr, zone, name in ZONES:
        if only and zone not in only and terr not in only:
            continue
        results.append(grade_zone(root, hf, slabs, cats, terr, zone, name))
    if as_json:
        print(json.dumps(results, indent=2))
        return
    print(f"{'Terr':6s} {'Zone':4s} {'Chks':4s} {'Place':7s} {'Roads':6s} {'Bmid':6s} {'B%':6s} {'Ball':4s} {'Fmid':6s} {'F%':6s} {'Roots':6s} {'rB':4s} {'rF':4s}")
    print("-" * 82)
    t_roads = t_bmid = t_ball = t_fmid = t_roots = t_rb = t_rf = t_pl = 0
    for r in results:
        t_pl += r["placements"]; t_roads += r["roads"]; t_bmid += r["Bmid"]; t_ball += r["Ball"]
        t_fmid += r["Fmid"]; t_roots += r["roots"]; t_rb += r["rootB"]; t_rf += r["rootF"]
        print(f"{r['territory']:6s} {r['zone']:4s} {r['chunks']:4d} {r['placements']:7d} {r['roads']:6d} "
              f"{r['Bmid']:6d} {r['Bmid_pct']:5.2f}% {r['Ball']:4d} {r['Fmid']:6d} {r['Fmid_pct']:5.2f}% "
              f"{r['roots']:6d} {r['rootB']:4d} {r['rootF']:4d}")
    print("-" * 82)
    print(f"{'TOTAL':6s} {'6z':4s} {sum(r['chunks'] for r in results):4d} {t_pl:7d} {t_roads:6d} "
          f"{t_bmid:6d} {100.0*t_bmid/max(1,t_roads):5.2f}% {t_ball:4d} {t_fmid:6d} {100.0*t_fmid/max(1,t_roads):5.2f}% "
          f"{t_roots:6d} {t_rb:4d} {t_rf:4d}")


if __name__ == "__main__":
    main()
