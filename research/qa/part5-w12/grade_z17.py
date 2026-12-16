#!/usr/bin/env python3
"""Exact V0.21 ground-grade diagnostic for z17 (mirrors jw-height + jw-bake)."""
import json
import math
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18


class Heightfield:
    def __init__(self, bin_path: Path, n: int = 1024, side: float = 8000.0):
        raw = bin_path.read_bytes()
        assert len(raw) == n * n * 2, f"Expected {n*n*2} bytes, got {len(raw)}"
        self.data = struct.unpack(f"<{n*n}H", raw)
        self.n = n
        self.side = side

    def height(self, x: float, z: float) -> float:
        def axis(coord: float):
            f = ((coord + self.side / 2.0) / self.side) * (self.n - 1)
            i = max(0, min(self.n - 2, int(math.floor(f))))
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

    def grade(self, pos, degrees: float, size):
        x, y, z = pos
        w, top, d = size
        dem = self.height(x, z)
        surface = self.ground(x, z)
        center = y + top - surface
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
            "surface": surface,
            "base_delta": y - dem,
            "center": center,
            "low": low,
            "high": high,
        }


_SLAB_CACHE = {}


def get_slab(ref):
    if ref not in _SLAB_CACHE:
        rpath = ROOT / "public/assets/objects/catalog/roads" / f"{ref}.json"
        if not rpath.exists():
            _SLAB_CACHE[ref] = None
        else:
            r = json.loads(rpath.read_text())
            parts = r.get("parts", [])
            if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                pt = parts[0]
                _SLAB_CACHE[ref] = [pt["size"][0], pt["pos"][1] + pt["size"][1] * 0.5, pt["size"][2]]
            else:
                _SLAB_CACHE[ref] = None
    return _SLAB_CACHE[ref]


def main():
    hf = Heightfield(ROOT / "public/world/heightmap.bin")
    idx = json.loads((ROOT / "public/assets/objects/index.json").read_text())["objects"]
    zone_dir = ROOT / "public/world/part2/z17"
    zone_meta = json.loads((zone_dir / "zone.json").read_text())

    totals = {
        "zone": "z17",
        "roads": 0,
        "Bmid": 0,
        "Bany": 0,
        "Ball": 0,
        "Fmid": 0,
        "Fany": 0,
        "pivot_over_10cm": 0,
        "roots": 0,
        "rootB": 0,
        "rootF": 0,
        "deepest": None,
        "highest": None,
        "per_chunk": {},
    }

    for ck in zone_meta["chunks"]:
        cpath = zone_dir / "chunks" / f"{ck}.json"
        data = json.loads(cpath.read_text())
        cr = {
            "roads": 0, "Bmid": 0, "Bany": 0, "Ball": 0,
            "Fmid": 0, "Fany": 0, "roots": 0, "rootB": 0, "rootF": 0,
        }
        for i, p in enumerate(data.get("placements", [])):
            ref = p["ref"]
            pos = p["pos"]
            rot = p.get("rotY", 0.0)
            sc = p.get("scale", [1.0, 1.0, 1.0])
            if isinstance(sc, (int, float)):
                sc = [sc, sc, sc]
            entry = idx.get(ref)
            if not entry:
                continue
            cat = entry.get("category", "")
            if ref.startswith("roads.seg."):
                slab = get_slab(ref)
                if slab is None:
                    continue
                size = [slab[0] * sc[0], slab[1] * sc[1], slab[2] * sc[2]]
                g = hf.grade(pos, rot, size)
                cr["roads"] += 1
                totals["roads"] += 1
                if g["center"] < ROAD_LOW:
                    cr["Bmid"] += 1
                    totals["Bmid"] += 1
                    if totals["deepest"] is None or g["center"] < totals["deepest"]["clearance"]:
                        totals["deepest"] = {"chunk": ck, "index": i, "ref": ref, "pos": pos, "clearance": round(g["center"], 4)}
                if g["low"] < ROAD_LOW:
                    cr["Bany"] += 1
                    totals["Bany"] += 1
                if g["high"] < ROAD_LOW:
                    cr["Ball"] += 1
                    totals["Ball"] += 1
                if g["center"] > HIGH:
                    cr["Fmid"] += 1
                    totals["Fmid"] += 1
                    if totals["highest"] is None or g["center"] > totals["highest"]["clearance"]:
                        totals["highest"] = {"chunk": ck, "index": i, "ref": ref, "pos": pos, "clearance": round(g["center"], 4)}
                if g["high"] > HIGH:
                    cr["Fany"] += 1
                    totals["Fany"] += 1
                if abs(g["base_delta"]) > 0.10:
                    totals["pivot_over_10cm"] += 1
            elif cat in ("vegetation", "vehicles") or ref.startswith("lights.post.") or ref.startswith("handmade_z17.bldg.") or ref.startswith("handmade_p5w12.bldg.") or ref.startswith("walls_gates."):
                g = hf.grade(pos, rot, [0.0, 0.0, 0.0])
                cr["roots"] += 1
                totals["roots"] += 1
                if g["center"] < ROOT_LOW:
                    cr["rootB"] += 1
                    totals["rootB"] += 1
                if g["center"] > HIGH:
                    cr["rootF"] += 1
                    totals["rootF"] += 1
        totals["per_chunk"][ck] = cr

    if "--json" in sys.argv:
        print(json.dumps(totals, indent=2))
    else:
        print(f"z17 Ground Grade: roads={totals['roads']} Bmid={totals['Bmid']} Bany={totals['Bany']} Ball={totals['Ball']} Fmid={totals['Fmid']} Fany={totals['Fany']} pivot>10cm={totals['pivot_over_10cm']}")
        print(f"z17 Roots:        roots={totals['roots']} rootB={totals['rootB']} rootF={totals['rootF']}")
        print(f"  deepest: {totals['deepest']}")
        print(f"  highest: {totals['highest']}")
        for ck, cr in totals["per_chunk"].items():
            print(f"  {ck}: roads={cr['roads']} Bmid={cr['Bmid']} Bany={cr['Bany']} Ball={cr['Ball']} Fmid={cr['Fmid']} Fany={cr['Fany']} | roots={cr['roots']} rootB={cr['rootB']} rootF={cr['rootF']}")


if __name__ == "__main__":
    main()
