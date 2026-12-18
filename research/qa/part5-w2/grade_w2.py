#!/usr/bin/env python3
"""
Exact 1:1 Python mirror of rust/crates/jw-bake/src/world.rs (--grade) + catalog.rs + jw-height/src/lib.rs
for Part 5 Work Order 2 (z02 + z06).

Measures road.seg.* slab burial/float (5x5 footprint grid) and root placement burial/float
against the exact 51x51 per-chunk piecewise-linear terrain mesh with +0.02m lift.
"""
import json
import math
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HEIGHTMAP_PATH = ROOT / "public/world/heightmap.bin"
CATALOG_DIR = ROOT / "public/assets/objects/catalog"
PART2_DIR = ROOT / "public/world/part2"

LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18
SIDE = 8000.0
HALF = 4000.0
CHUNK_SIZE = 400.0
SEGS = 50
STEP = CHUNK_SIZE / SEGS  # 8.0m


class Heightfield:
    def __init__(self, path: Path):
        raw = path.read_bytes()
        count = len(raw) // 2
        self.n = int(round(math.sqrt(count)))
        assert self.n * self.n == count, f"Unexpected heightmap size {len(raw)}"
        self.data = struct.unpack(f"<{count}H", raw)
        self.inv_side = 1.0 / SIDE

    def sample(self, x: float, z: float) -> float:
        u = max(0.0, min(1.0, (x + HALF) * self.inv_side))
        v = max(0.0, min(1.0, (z + HALF) * self.inv_side))
        fx = u * (self.n - 1)
        fz = v * (self.n - 1)
        ix = min(self.n - 2, int(math.floor(fx)))
        iz = min(self.n - 2, int(math.floor(fz)))
        tx = fx - ix
        tz = fz - iz
        n = self.n
        h00 = self.data[iz * n + ix] * 0.01
        h10 = self.data[iz * n + ix + 1] * 0.01
        h01 = self.data[(iz + 1) * n + ix] * 0.01
        h11 = self.data[(iz + 1) * n + ix + 1] * 0.01
        h0 = h00 + (h10 - h00) * tx
        h1 = h01 + (h11 - h01) * tx
        return h0 + (h1 - h0) * tz

    def ground(self, x: float, z: float) -> float:
        ci = math.floor((x + HALF) / CHUNK_SIZE)
        cj = math.floor((z + HALF) / CHUNK_SIZE)
        x0 = ci * CHUNK_SIZE - HALF
        z0 = cj * CHUNK_SIZE - HALF
        lx = x - x0
        lz = z - z0
        gx = min(SEGS - 1, max(0, int(math.floor(lx / STEP))))
        gz = min(SEGS - 1, max(0, int(math.floor(lz / STEP))))
        u = (lx - gx * STEP) / STEP
        v = (lz - gz * STEP) / STEP
        vx0 = x0 + gx * STEP
        vz0 = z0 + gz * STEP
        h00 = self.sample(vx0, vz0) + LIFT
        h10 = self.sample(vx0 + STEP, vz0) + LIFT
        h01 = self.sample(vx0, vz0 + STEP) + LIFT
        h11 = self.sample(vx0 + STEP, vz0 + STEP) + LIFT
        if u + v <= 1.0:
            return h00 + u * (h10 - h00) + v * (h01 - h00)
        else:
            return h11 + (1.0 - u) * (h01 - h11) + (1.0 - v) * (h10 - h11)


def load_catalog():
    """Exact mirror of jw-bake catalog.rs slab & category lookup."""
    slabs = {}
    cats = {}
    for p in CATALOG_DIR.rglob("*.json"):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        items = data if isinstance(data, list) else (data.get("objects") or data.get("recipes") or [data])
        for rec in items:
            if not isinstance(rec, dict) or "id" not in rec:
                continue
            rid = rec["id"]
            cat = rec.get("category") or rid.split(".")[0]
            cats[rid] = cat
            if rid.startswith("roads.seg."):
                parts = rec.get("parts") or []
                if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                    p0 = parts[0]
                    pos0 = p0.get("pos", [0.0, 0.0, 0.0])
                    sz0 = p0["size"]
                    slabs[rid] = (float(sz0[0]), float(pos0[1]) + float(sz0[1]) * 0.5, float(sz0[2]))
    return slabs, cats


def grade_zone(hf: Heightfield, slabs: dict, cats: dict, zone: str):
    zdir = PART2_DIR / zone / "chunks"
    stats = {
        "zone": zone,
        "chunks": 0,
        "placements": 0,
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
        "worst_roads": [],
        "worst_roots": [],
    }

    for cf in sorted(zdir.glob("c*.json")):
        cname = cf.stem
        data = json.loads(cf.read_text(encoding="utf-8"))
        pls = data.get("placements", [])
        stats["chunks"] += 1
        stats["placements"] += len(pls)

        for idx, p in enumerate(pls):
            ref = p["ref"]
            x, y, z = [float(v) for v in p["pos"]]
            rot_y = float(p.get("rotY", 0.0))
            sc = p.get("scale", 1.0)
            if isinstance(sc, list):
                sx, sy, sz = float(sc[0]), float(sc[1]), float(sc[2])
            else:
                sx = sy = sz = float(sc)

            if ref in slabs:
                bw, top_base, bd = slabs[ref]
                stats["roads"] += 1
                top = top_base * sy
                w = bw * sx
                d = bd * sz
                c_ang = math.cos(rot_y)
                s_ang = math.sin(rot_y)
                low = 1e9
                high = -1e9
                center = 0.0
                for ii in range(-2, 3):
                    for jj in range(-2, 3):
                        u = ii * w * 0.25
                        v = jj * d * 0.25
                        wx = x + c_ang * u + s_ang * v
                        wz = z - s_ang * u + c_ang * v
                        delta = y + top - hf.ground(wx, wz)
                        if ii == 0 and jj == 0:
                            center = delta
                        if delta < low:
                            low = delta
                        if delta > high:
                            high = delta
                dem = hf.sample(x, z)
                if center < ROAD_LOW:
                    stats["center_buried"] += 1
                if low < ROAD_LOW:
                    stats["any_buried"] += 1
                if high < ROAD_LOW:
                    stats["all_buried"] += 1
                if center > HIGH:
                    stats["center_float"] += 1
                if high > HIGH:
                    stats["any_float"] += 1
                if abs(y - dem) > 0.1:
                    stats["pivot_over_10cm"] += 1
                if low < ROAD_LOW or high > HIGH:
                    stats["worst_roads"].append((cname, idx, ref, round(low, 3), round(center, 3), round(high, 3), round(y - dem, 3)))
            else:
                cat = cats.get(ref, ref.split(".")[0])
                if cat in ("vegetation", "vehicles") or ref.startswith("lights.post.") or ref.startswith(f"handmade_{zone}.bldg.") or ref.startswith("handmade_p5w2.bldg."):
                    stats["roots"] += 1
                    delta = y - hf.ground(x, z)
                    if delta < ROOT_LOW:
                        stats["root_buried"] += 1
                        stats["worst_roots"].append((delta, cname, idx, ref, round(delta, 3)))
                    elif delta > HIGH:
                        stats["root_float"] += 1
                        stats["worst_roots"].append((-delta, cname, idx, ref, round(delta, 3)))

    stats["worst_roots"].sort()
    stats["worst_roots"] = stats["worst_roots"][:10]
    stats["worst_roads"] = stats["worst_roads"][:10]
    return stats


def main():
    hf = Heightfield(HEIGHTMAP_PATH)
    slabs, cats = load_catalog()
    zones = [a for a in sys.argv[1:] if not a.startswith("--")] or ["z02", "z06"]
    as_json = "--json" in sys.argv
    out = {z: grade_zone(hf, slabs, cats, z) for z in zones}
    if as_json:
        print(json.dumps(out, indent=2))
        return
    print("zone    roads   Bmid    Bany   Ball   Fmid   Fany  piv10   roots   rootB  rootF")
    for z, s in out.items():
        print(
            f"{z:<7} {s['roads']:5d} {s['center_buried']:6d} {s['any_buried']:7d} {s['all_buried']:6d} "
            f"{s['center_float']:6d} {s['any_float']:6d} {s['pivot_over_10cm']:6d} "
            f"{s['roots']:7d} {s['root_buried']:7d} {s['root_float']:6d}"
        )


if __name__ == "__main__":
    main()
