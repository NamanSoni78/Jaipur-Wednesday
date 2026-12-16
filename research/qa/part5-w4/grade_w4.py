#!/usr/bin/env python3
"""
Exact Python mirror of rust/crates/jw-height/src/lib.rs + jw-bake --grade
for Part 5 W4 (z04 + z05, 39 chunks).
heightmap.bin = N x N u16 little-endian centimetres (divided by 100.0 for metres).
"""
import json, math, os, struct, sys

WORLD_SIDE = 8000.0
CHUNK_SIZE = 400.0
LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18

Z04_CHUNKS = [f"c{x}_{y}" for x in range(14, 20) for y in range(0, 3)]
Z05_CHUNKS = [f"c{x}_{y}" for x in range(17, 20) for y in range(3, 10)]


class Heightfield:
    def __init__(self, path="public/world/heightmap.bin", side=WORLD_SIDE):
        raw = open(path, "rb").read()
        self.n = int(round(math.sqrt(len(raw) // 2)))
        assert self.n * self.n * 2 == len(raw), f"Unexpected heightmap size {len(raw)}"
        self.side = float(side)
        self.data = struct.unpack(f"<{self.n * self.n}H", raw)

    def height(self, x: float, z: float) -> float:
        def axis(coord: float):
            f = ((coord + self.side / 2.0) / self.side) * (self.n - 1)
            i = max(0, min(self.n - 2, int(math.floor(f))))
            return i, max(0.0, min(1.0, f - i))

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
            index = max(0.0, min(count - 1.0, math.floor((v + half) / chunk)))
            start = -half + index * chunk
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


def load_catalog_meta():
    """Return dict ref -> (is_road_slab, top_y, hx, hz)."""
    idx = json.load(open("public/assets/objects/index.json"))["objects"]
    meta = {}
    for rid, info in idx.items():
        path = info.get("file") if isinstance(info, dict) else None
        # Only actual road surface slabs (roads.seg.*, roads.curve.*, roads.junc.*) count as road slabs in jw-bake
        is_road = rid.startswith(("roads.seg.", "roads.curve.", "roads.junc."))
        top_y = 0.0
        hx, hz = 0.5, 0.5
        if is_road and path:
            fpath = os.path.join("public/assets/objects", path)
            if os.path.exists(fpath):
                try:
                    rec = json.load(open(fpath))
                    parts = rec.get("parts", [])
                    if parts:
                        p0 = parts[0]
                        pos = p0.get("pos", [0, 0, 0])
                        sz = p0.get("size", [1, 0.1, 1])
                        top_y = float(pos[1]) + float(sz[1]) * 0.5
                        hx = abs(float(sz[0])) * 0.5
                        hz = abs(float(sz[2])) * 0.5
                except Exception:
                    pass
        meta[rid] = (is_road, top_y, hx, hz)
    return meta


def grade_zone(hf: Heightfield, meta: dict, zone: str, chunks: list):
    stats = {
        "zone": zone,
        "roads": 0, "bmid": 0, "fmid": 0, "bany": 0, "fany": 0,
        "roots": 0, "rootb": 0, "rootf": 0,
        "deepest": (999.0, ""), "highest": (-999.0, ""),
    }
    for ch in chunks:
        p = f"public/world/part2/{zone}/chunks/{ch}.json"
        if not os.path.exists(p):
            continue
        data = json.load(open(p))
        for i, pl in enumerate(data.get("placements", [])):
            ref = pl.get("ref", "")
            pos = pl.get("pos", [0, 0, 0])
            x, y, z = float(pos[0]), float(pos[1]), float(pos[2])
            sc = pl.get("scale", 1.0)
            if isinstance(sc, (list, tuple)):
                sx, sy, sz = float(sc[0]), float(sc[1]), float(sc[2])
            else:
                sx = sy = sz = float(sc)
            rot = float(pl.get("rotY", 0.0))
            is_road, top_y, hx, hz = meta.get(ref, (ref.startswith(("roads.seg.", "roads.curve.", "roads.junc.")), 0.05, 1.0, 1.0))
            g_mid = hf.ground(x, z)
            if is_road:
                stats["roads"] += 1
                surf_y = y + top_y * sy
                d_mid = surf_y - g_mid
                if d_mid < ROAD_LOW:
                    stats["bmid"] += 1
                elif d_mid > HIGH:
                    stats["fmid"] += 1
                if d_mid < stats["deepest"][0]:
                    stats["deepest"] = (d_mid, f"{ch}[{i}] {ref}")
                if d_mid > stats["highest"][0]:
                    stats["highest"] = (d_mid, f"{ch}[{i}] {ref}")
                c, s = math.cos(rot), math.sin(rot)
                any_b = d_mid < ROAD_LOW
                any_f = d_mid > HIGH
                for dx in (-hx * sx, hx * sx):
                    for dz in (-hz * sz, hz * sz):
                        wx = x + dx * c + dz * s
                        wz = z - dx * s + dz * c
                        d_e = surf_y - hf.ground(wx, wz)
                        if d_e < ROAD_LOW:
                            any_b = True
                        if d_e > HIGH:
                            any_f = True
                if any_b:
                    stats["bany"] += 1
                if any_f:
                    stats["fany"] += 1
            else:
                d = y - g_mid
                if d <= 1.2:
                    stats["roots"] += 1
                    if d < ROOT_LOW:
                        stats["rootb"] += 1
                    elif d > HIGH:
                        stats["rootf"] += 1
    return stats


def main():
    hf = Heightfield()
    meta = load_catalog_meta()
    r4 = grade_zone(hf, meta, "z04", Z04_CHUNKS)
    r5 = grade_zone(hf, meta, "z05", Z05_CHUNKS)
    tot_roads = r4["roads"] + r5["roads"]
    tot_bm = r4["bmid"] + r5["bmid"]
    tot_fm = r4["fmid"] + r5["fmid"]
    tot_roots = r4["roots"] + r5["roots"]
    tot_rb = r4["rootb"] + r5["rootb"]
    tot_rf = r4["rootf"] + r5["rootf"]
    out = {
        "z04": r4,
        "z05": r5,
        "total": {
            "roads": tot_roads, "bmid": tot_bm, "fmid": tot_fm,
            "bmid_fmid_pct": round(100.0 * (tot_bm + tot_fm) / max(1, tot_roads), 2),
            "roots": tot_roots, "rootb": tot_rb, "rootf": tot_rf,
            "root_pct": round(100.0 * (tot_rb + tot_rf) / max(1, tot_roots), 2),
        },
    }
    if "--json" in sys.argv:
        print(json.dumps(out, indent=2))
    else:
        for r in (r4, r5):
            pct = 100.0 * (r["bmid"] + r["fmid"]) / max(1, r["roads"])
            rpct = 100.0 * (r["rootb"] + r["rootf"]) / max(1, r["roots"])
            print(
                f"{r['zone']}: roads={r['roads']} Bmid={r['bmid']} Fmid={r['fmid']} ({pct:.2f}%) "
                f"Bany={r['bany']} Fany={r['fany']} | roots={r['roots']} rootB={r['rootb']} rootF={r['rootf']} ({rpct:.2f}%) "
                f"| deepest={r['deepest'][0]:+.3f}m ({r['deepest'][1]}) highest={r['highest'][0]:+.3f}m ({r['highest'][1]})"
            )
        t = out["total"]
        print(f"TOTAL: roads={t['roads']} Bmid+Fmid={t['bmid']+t['fmid']} ({t['bmid_fmid_pct']:.2f}%) | roots={t['roots']} rootB+rootF={t['rootb']+t['rootf']} ({t['root_pct']:.2f}%)")


if __name__ == "__main__":
    main()
