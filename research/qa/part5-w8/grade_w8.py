#!/usr/bin/env python3
"""Exact Python mirror of rust/crates/jw-bake/src/world.rs --grade for W8 zones (z11, z15, z_vibes-in-rect)."""
import json, math, os, struct, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18

W8_CHUNKS_Z11 = ["c10_5", "c10_6", "c10_7", "c11_5", "c11_6", "c11_7"]
W8_CHUNKS_Z15 = ["c10_8", "c10_9", "c10_10", "c11_8", "c11_9", "c11_10"]
W8_ALL = W8_CHUNKS_Z11 + W8_CHUNKS_Z15


class Heightfield:
    def __init__(self):
        manifest = json.loads((ROOT / "public/world/manifest.json").read_text())
        self.n = int(manifest["heightmap"]["res"])
        self.side = float(manifest["sizeM"])
        raw = (ROOT / "public/world/heightmap.bin").read_bytes()
        assert len(raw) == self.n * self.n * 2, f"Unexpected heightmap size {len(raw)}"
        self.data = struct.unpack(f"<{self.n * self.n}H", raw)

    def height(self, x: float, z: float) -> float:
        n = self.n
        half = self.side * 0.5
        fx = ((x + half) / self.side) * (n - 1)
        ix = max(0, min(n - 2, int(math.floor(fx))))
        u = max(0.0, min(1.0, fx - ix))
        fz = ((z + half) / self.side) * (n - 1)
        iz = max(0, min(n - 2, int(math.floor(fz))))
        v = max(0.0, min(1.0, fz - iz))
        i = iz * n + ix
        a = self.data[i]
        b = self.data[i + 1]
        c = self.data[i + n]
        d = self.data[i + n + 1]
        top = a + (b - a) * u
        bot = c + (d - c) * u
        return (top + (bot - top) * v) / 100.0

    def surface(self, x: float, z: float, chunk: float = 400.0, n: int = 51) -> float:
        half = self.side * 0.5
        count = max(1.0, round(self.side / chunk))
        step = chunk / (n - 1)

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
    idx = json.loads((ROOT / "public/assets/objects/index.json").read_text())["objects"]
    slabs = {}
    cats = {}
    for oid, info in idx.items():
        cat = info["category"]
        cats[oid] = cat
        if oid.startswith("roads.seg."):
            rec_path = ROOT / "public/assets/objects/catalog" / cat / f"{oid}.json"
            if rec_path.exists():
                rec = json.loads(rec_path.read_text())
                parts = rec.get("parts") or []
                if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                    p0 = parts[0]
                    slabs[oid] = [
                        float(p0["size"][0]),
                        float(p0.get("pos", [0, 0, 0])[1]) + float(p0["size"][1]) * 0.5,
                        float(p0["size"][2]),
                    ]
    return slabs, cats


def audit_zone(hf: Heightfield, slabs, cats, zone: str, chunks):
    row = {
        "zone": zone,
        "chunks": {},
        "total_placements": 0,
        "roads": 0,
        "center_buried": 0,
        "any_buried": 0,
        "all_buried": 0,
        "center_float": 0,
        "any_float": 0,
        "pivot_over_10cm": 0,
        "roots": 0,
        "root_buried": 0,
        "root_float": 0,
        "deepest": None,
        "highest": None,
    }
    for ck in chunks:
        cpath = ROOT / "public/world/part2" / zone / "chunks" / f"{ck}.json"
        if not cpath.exists():
            continue
        data = json.loads(cpath.read_text())
        pls = data.get("placements", [])
        crow = {
            "placements": len(pls),
            "roads": 0, "Bmid": 0, "Bany": 0, "Ball": 0, "Fmid": 0, "Fany": 0,
            "roots": 0, "rootB": 0, "rootF": 0,
        }
        row["total_placements"] += len(pls)
        for idx_i, p in enumerate(pls):
            oid = p.get("ref") or p.get("id")
            pos = p["pos"]
            rot = float(p.get("rotY", p.get("rotation", 0.0)))
            sc = p.get("scale", 1.0)
            if isinstance(sc, (int, float)):
                scale = [float(sc), float(sc), float(sc)]
            else:
                scale = [float(sc[0]), float(sc[1]), float(sc[2])]
            slab = slabs.get(oid)
            if slab is not None:
                sz = [slab[0] * scale[0], slab[1] * scale[1], slab[2] * scale[2]]
                g = hf.grade(pos, rot, sz)
                row["roads"] += 1
                crow["roads"] += 1
                if g["center"] < ROAD_LOW:
                    row["center_buried"] += 1
                    crow["Bmid"] += 1
                    if row["deepest"] is None or g["center"] < row["deepest"]["clearance"]:
                        row["deepest"] = {"chunk": ck, "index": idx_i, "id": oid, "xyz": pos, "clearance": round(g["center"], 4)}
                if g["low"] < ROAD_LOW:
                    row["any_buried"] += 1
                    crow["Bany"] += 1
                if g["high"] < ROAD_LOW:
                    row["all_buried"] += 1
                    crow["Ball"] += 1
                if g["center"] > HIGH:
                    row["center_float"] += 1
                    crow["Fmid"] += 1
                    if row["highest"] is None or g["center"] > row["highest"]["clearance"]:
                        row["highest"] = {"chunk": ck, "index": idx_i, "id": oid, "xyz": pos, "clearance": round(g["center"], 4)}
                if g["high"] > HIGH:
                    row["any_float"] += 1
                    crow["Fany"] += 1
                if abs(g["base_delta"]) > 0.1:
                    row["pivot_over_10cm"] += 1
            else:
                cat = cats.get(oid, "")
                if cat in ("vegetation", "vehicles") or oid.startswith("lights.post.") or oid.startswith(f"handmade_{zone}.bldg."):
                    g = hf.grade(pos, rot, [0.0, 0.0, 0.0])
                    row["roots"] += 1
                    crow["roots"] += 1
                    if g["center"] < ROOT_LOW:
                        row["root_buried"] += 1
                        crow["rootB"] += 1
                    if g["center"] > HIGH:
                        row["root_float"] += 1
                        crow["rootF"] += 1
        row["chunks"][ck] = crow
    return row


def main():
    as_json = "--json" in sys.argv
    hf = Heightfield()
    slabs, cats = load_catalog_slabs()
    res = [
        audit_zone(hf, slabs, cats, "z11", W8_CHUNKS_Z11),
        audit_zone(hf, slabs, cats, "z15", W8_CHUNKS_Z15),
        audit_zone(hf, slabs, cats, "z_vibes", W8_ALL),
    ]
    if as_json:
        print(json.dumps(res, indent=2))
        return
    print("W8 Grade Audit (exact mirror of jw-bake --grade: B < -1 cm, F > +18 cm, root < -12 cm / > +18 cm)")
    print(f"{'zone':<9} {'roads':>6} {'Bmid':>6} {'Bany':>6} {'Ball':>6} {'Fmid':>6} {'Fany':>6} {'roots':>7} {'rootB':>7} {'rootF':>7}  worst")
    for r in res:
        b_pct = (100.0 * r["center_buried"] / r["roads"]) if r["roads"] else 0.0
        f_pct = (100.0 * r["center_float"] / r["roads"]) if r["roads"] else 0.0
        rb_pct = (100.0 * r["root_buried"] / r["roots"]) if r["roots"] else 0.0
        rf_pct = (100.0 * r["root_float"] / r["roots"]) if r["roots"] else 0.0
        worst = ""
        if r["deepest"]:
            d = r["deepest"]
            worst += f"deep={d['chunk']}[{d['index']}] {d['clearance']:+.3f}m"
        if r["highest"]:
            h = r["highest"]
            worst += f" high={h['chunk']}[{h['index']}] {h['clearance']:+.3f}m"
        print(f"{r['zone']:<9} {r['roads']:>6} {r['center_buried']:>6} {r['any_buried']:>6} {r['all_buried']:>6} {r['center_float']:>6} {r['any_float']:>6} {r['roots']:>7} {r['root_buried']:>7} {r['root_float']:>7}  {worst}")
        print(f"          pct: Bmid={b_pct:.2f}% Fmid={f_pct:.2f}% rootB={rb_pct:.2f}% rootF={rf_pct:.2f}%")
        for ck, cr in r["chunks"].items():
            print(f"  {ck:<7} {cr['roads']:>6} {cr['Bmid']:>6} {cr['Bany']:>6} {cr['Ball']:>6} {cr['Fmid']:>6} {cr['Fany']:>6} {cr['roots']:>7} {cr['rootB']:>7} {cr['rootF']:>7}")


if __name__ == "__main__":
    main()
