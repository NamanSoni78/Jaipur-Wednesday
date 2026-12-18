#!/usr/bin/env python3
"""
Bit-exact Python port of jw-height::Heightfield + jw-bake --grade for z13.
Reads public/world/heightmap.bin (raw u16 LE centimetres, N x N, side=8000m).
"""
import json, math, os, struct, sys

REPO = "/working_dir/c_b311ba7dcaecc080/Jaipur-Wednesday"
HMAP_PATH = os.path.join(REPO, "public/world/heightmap.bin")
Z13_CHUNKS_DIR = os.path.join(REPO, "public/world/part2/z13/chunks")
CATALOG_DIR = os.path.join(REPO, "public/assets/objects/catalog")

LIFT = 0.02
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18
CHUNK_SIZE = 400.0
SIDE = 8000.0


class Heightfield:
    def __init__(self, path=HMAP_PATH, side=SIDE):
        with open(path, "rb") as f:
            raw = f.read()
        self.side = float(side)
        # Raw u16 LE grid (n * n * 2 bytes)
        self.n = int(round(math.sqrt(len(raw) // 2)))
        assert self.n * self.n * 2 == len(raw), f"Unexpected heightmap size {len(raw)}"
        self.data = struct.unpack(f"<{self.n * self.n}H", raw)

    def height(self, x, z):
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

    def ground(self, x, z, chunk=CHUNK_SIZE, n=51):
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


def load_road_slabs():
    slabs = {}
    for root, _, files in os.walk(CATALOG_DIR):
        for fn in files:
            if not fn.endswith(".json"):
                continue
            p = os.path.join(root, fn)
            try:
                with open(p) as f:
                    d = json.load(f)
            except Exception:
                continue
            rid = d.get("id")
            if not rid:
                continue
            if rid.startswith("roads.seg.") or rid.startswith("roads.junc.") or rid.startswith("roads.curve."):
                parts = d.get("parts") or []
                if parts:
                    p0 = parts[0]
                    sz = p0.get("size", [1.0, 0.1, 1.0])
                    pos = p0.get("pos", [0.0, 0.0, 0.0])
                    if len(sz) == 3: slabs[rid] = (float(sz[0]), float(pos[1]) + float(sz[1]) * 0.5, float(sz[2]))
    return slabs


def is_root_ref(ref):
    if ref.startswith("handmade_z13.") or ref.startswith("handmade_p5w9."):
        if ".ground." in ref or ".prop." in ref or ".sign." in ref:
            return False
        return True
    for pref in ("buildings.", "heritage.", "walls_gates."):
        if ref.startswith(pref):
            return True
    return False


def grade_z13(as_json=False):
    hm = Heightfield()
    slabs = load_road_slabs()
    chunks = sorted(fn for fn in os.listdir(Z13_CHUNKS_DIR) if fn.endswith(".json"))

    tot_roads = bmid = bany = ball = fmid = fany = pivot10 = 0
    tot_roots = root_b = root_f = 0
    deepest = (999.0, "")
    highest = (-999.0, "")
    per_chunk = {}

    for fn in chunks:
        ck = fn[:-5]
        with open(os.path.join(Z13_CHUNKS_DIR, fn)) as f:
            data = json.load(f)
        pls = data.get("placements", [])
        c_stats = {"roads": 0, "bmid": 0, "bany": 0, "fmid": 0, "fany": 0, "roots": 0, "rootB": 0, "rootF": 0}
        for idx, pl in enumerate(pls):
            ref = pl.get("ref", "")
            pos = pl.get("pos", [0, 0, 0])
            x, y, z = float(pos[0]), float(pos[1]), float(pos[2])
            rot = float(pl.get("rotY", 0.0))
            sc = pl.get("scale", 1.0)
            if isinstance(sc, list):
                sx, sy, sz_s = float(sc[0]), float(sc[1]), float(sc[2])
            else:
                sx = sy = sz_s = float(sc)

            if ref.startswith("roads.") and ref in slabs:
                tot_roads += 1
                c_stats["roads"] += 1
                w, top_h, l = slabs[ref]
                top_y = y + top_h * sy
                c_g = hm.ground(x, z)
                c_diff = top_y - c_g
                if abs(y - c_g) > 0.10:
                    pivot10 += 1
                if c_diff < ROAD_LOW:
                    bmid += 1; c_stats["bmid"] += 1
                if c_diff > HIGH:
                    fmid += 1; c_stats["fmid"] += 1
                if c_diff < deepest[0]:
                    deepest = (c_diff, f"{ck}[{idx}] {ref} {c_diff:+.3f}m at [{x:.2f}, {y:.3f}, {z:.3f}]")
                if c_diff > highest[0]:
                    highest = (c_diff, f"{ck}[{idx}] {ref} {c_diff:+.3f}m at [{x:.2f}, {y:.3f}, {z:.3f}]")

                ca, sa = math.cos(rot), math.sin(rot)
                hw = 0.5 * w * sx
                hl = 0.5 * l * sz_s
                any_b = False; all_b = True; any_f = False
                for ix in (-1.0, -0.5, 0.0, 0.5, 1.0):
                    for iz in (-1.0, -0.5, 0.0, 0.5, 1.0):
                        lx = ix * hw; lz = iz * hl
                        wx = x + lx * ca + lz * sa
                        wz = z - lx * sa + lz * ca
                        d = top_y - hm.ground(wx, wz)
                        if d < ROAD_LOW:
                            any_b = True
                        else:
                            all_b = False
                        if d > HIGH:
                            any_f = True
                if any_b: bany += 1; c_stats["bany"] += 1
                if all_b: ball += 1
                if any_f: fany += 1; c_stats["fany"] += 1

            elif is_root_ref(ref):
                tot_roots += 1
                c_stats["roots"] += 1
                g = hm.ground(x, z)
                d = y - g
                if d < ROOT_LOW:
                    root_b += 1; c_stats["rootB"] += 1
                elif d > HIGH:
                    root_f += 1; c_stats["rootF"] += 1

        per_chunk[ck] = c_stats

    res = {
        "roads": tot_roads,
        "bmid": bmid, "bmid_pct": round(100.0 * bmid / max(1, tot_roads), 2),
        "bany": bany, "bany_pct": round(100.0 * bany / max(1, tot_roads), 2),
        "ball": ball, "ball_pct": round(100.0 * ball / max(1, tot_roads), 2),
        "fmid": fmid, "fmid_pct": round(100.0 * fmid / max(1, tot_roads), 2),
        "fany": fany, "fany_pct": round(100.0 * fany / max(1, tot_roads), 2),
        "pivot10": pivot10,
        "roots": tot_roots,
        "rootB": root_b, "rootB_pct": round(100.0 * root_b / max(1, tot_roots), 2),
        "rootF": root_f, "rootF_pct": round(100.0 * root_f / max(1, tot_roots), 2),
        "deepest": deepest[1],
        "highest": highest[1],
        "per_chunk": per_chunk,
    }
    if as_json:
        print(json.dumps(res, indent=2))
    else:
        print(f"z13 GRADE: roads={tot_roads} | Bmid={bmid} ({res['bmid_pct']}%) | Bany={bany} ({res['bany_pct']}%) | Ball={ball} ({res['ball_pct']}%) | Fmid={fmid} ({res['fmid_pct']}%) | Fany={fany} ({res['fany_pct']}%) | pivot>10cm={pivot10}")
        print(f"           roots={tot_roots} | rootB={root_b} ({res['rootB_pct']}%) | rootF={root_f} ({res['rootF_pct']}%)")
        print(f"           deepest: {deepest[1]}")
        print(f"           highest: {highest[1]}")
    return res

if __name__ == "__main__":
    grade_z13("--json" in sys.argv)
