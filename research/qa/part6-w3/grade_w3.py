#!/usr/bin/env python3
"""Exact Python port of rust/crates/jw-bake/src/world.rs grade audit across all 7 W3 zones."""
import json, math, os, struct, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
ZONES = ["z11", "z13", "z14", "z15", "z16", "z17", "z18"]
ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18

class Heightfield:
    def __init__(self, bin_path, res, size_m):
        raw = open(bin_path, "rb").read()
        self.res = res
        self.size_m = float(size_m)
        self.half = self.size_m * 0.5
        self.data = struct.unpack(f"<{res * res}H", raw)

    def height_at(self, x, z):
        res = self.res
        fx = ((x + self.half) / self.size_m) * (res - 1)
        fz = ((z + self.half) / self.size_m) * (res - 1)
        cx = min(res - 2, max(0, int(math.floor(fx))))
        cz = min(res - 2, max(0, int(math.floor(fz))))
        tx = min(1.0, max(0.0, fx - cx))
        tz = min(1.0, max(0.0, fz - cz))
        d = self.data
        i = cz * res + cx
        top = d[i] + (d[i + 1] - d[i]) * tx
        bot = d[i + res] + (d[i + res + 1] - d[i + res]) * tx
        return (top + (bot - top) * tz) / 100.0

    def ground_mesh_height_at(self, x, z, chunk_size_m=400.0, grid_n=51):
        half = self.half
        grid_chunks = max(1, round(self.size_m / chunk_size_m))
        ci = max(0, min(grid_chunks - 1, int(math.floor((x + half) / chunk_size_m))))
        cj = max(0, min(grid_chunks - 1, int(math.floor((z + half) / chunk_size_m))))
        x0 = -half + ci * chunk_size_m
        z0 = -half + cj * chunk_size_m
        step = chunk_size_m / (grid_n - 1)
        gx = max(0, min(grid_n - 2, int(math.floor((x - x0) / step))))
        gz = max(0, min(grid_n - 2, int(math.floor((z - z0) / step))))
        lx = max(0.0, min(1.0, (x - (x0 + gx * step)) / step))
        lz = max(0.0, min(1.0, (z - (z0 + gz * step)) / step))
        vx0, vz0 = x0 + gx * step, z0 + gz * step
        y00 = self.height_at(vx0, vz0) + 0.02
        y10 = self.height_at(vx0 + step, vz0) + 0.02
        y01 = self.height_at(vx0, vz0 + step) + 0.02
        y11 = self.height_at(vx0 + step, vz0 + step) + 0.02
        if lx + lz <= 1.0:
            return y00 + lx * (y10 - y00) + lz * (y01 - y00)
        return y11 + (1.0 - lx) * (y01 - y11) + (1.0 - lz) * (y10 - y11)

    def grade(self, pos, rot_deg, size):
        x, y, z = pos
        w, top, d = size
        mesh = self.ground_mesh_height_at(x, z)
        center = y + top - mesh
        low, high = center, center
        if w > 0.0 or d > 0.0:
            rad = math.radians(rot_deg)
            c, s = math.cos(rad), math.sin(rad)
            for a in range(-2, 3):
                for b in range(-2, 3):
                    u, v = a * w * 0.25, b * d * 0.25
                    delta = y + top - self.ground_mesh_height_at(x + c * u + s * v, z - s * u + c * v)
                    if delta < low: low = delta
                    if delta > high: high = delta
        return center, low, high

def load_catalog():
    idx = json.load(open(os.path.join(ROOT, "public/assets/objects/index.json")))
    cat = {}
    for oid, entry in idx["objects"].items():
        cat_name = entry.get("category", "")
        slab = None
        if oid.startswith("roads.seg."):
            rec_path = os.path.join(ROOT, "public/assets/objects/catalog", cat_name, f"{oid}.json")
            if os.path.exists(rec_path):
                rec = json.load(open(rec_path))
                parts = rec.get("parts", [])
                if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                    p0 = parts[0]
                    pos0 = p0.get("pos", [0, 0, 0])
                    sz0 = p0["size"]
                    slab = [sz0[0], pos0[1] + sz0[1] * 0.5, sz0[2]]
        cat[oid] = {"category": cat_name, "slab": slab}
    return cat

def grade_zone(hf, cat, zone):
    zdir = os.path.join(ROOT, f"public/world/part2/{zone}")
    zmeta = json.load(open(os.path.join(zdir, "zone.json")))
    total = roads = bmid = ball = fmid = roots = root_b = root_f = unk = 0
    for cid in zmeta["chunks"]:
        cpath = os.path.join(zdir, "chunks", f"{cid}.json")
        if not os.path.exists(cpath): continue
        cdata = json.load(open(cpath))
        for p in cdata.get("placements", []):
            total += 1
            oid = p.get("ref", "")
            info = cat.get(oid)
            if not info:
                unk += 1
                continue
            pos = p.get("pos", [0, 0, 0])
            rot = float(p.get("rotY", 0.0))
            sc = p.get("scale", 1.0)
            s = float(sc) if isinstance(sc, (int, float)) else float(sc[0])
            sy = float(sc) if isinstance(sc, (int, float)) else float(sc[1])
            sz = float(sc) if isinstance(sc, (int, float)) else float(sc[2])
            if info["slab"] is not None:
                roads += 1
                w, top, d = info["slab"]
                center, low, high = hf.grade(pos, rot, [w * s, top * sy, d * sz])
                if center < ROAD_LOW: bmid += 1
                if high < ROAD_LOW: ball += 1
                if center > HIGH: fmid += 1
            elif (
                info["category"] in ("vegetation", "vehicles")
                or oid.startswith("lights.post.")
                or oid.startswith(f"handmade_{zone}.bldg.")
            ):
                roots += 1
                center, low, high = hf.grade(pos, rot, [0.0, 0.0, 0.0])
                if center < ROOT_LOW: root_b += 1
                if center > HIGH: root_f += 1
    return {
        "zone": zone, "total": total, "roads": roads,
        "bmid": bmid, "bmid_pct": round(100.0 * bmid / max(1, roads), 2),
        "ball": ball,
        "fmid": fmid, "fmid_pct": round(100.0 * fmid / max(1, roads), 2),
        "roots": roots,
        "root_b": root_b, "root_b_pct": round(100.0 * root_b / max(1, roots), 2),
        "root_f": root_f, "root_f_pct": round(100.0 * root_f / max(1, roots), 2),
        "unk": unk,
    }

def main():
    zones = [a for a in sys.argv[1:] if not a.startswith("-")] or ZONES
    as_json = "--json" in sys.argv
    manifest = json.load(open(os.path.join(ROOT, "public/world/manifest.json")))
    hf = Heightfield(os.path.join(ROOT, "public/world/heightmap.bin"), manifest["heightmap"]["res"], manifest["sizeM"])
    cat = load_catalog()
    res = [grade_zone(hf, cat, z) for z in zones]
    if as_json:
        print(json.dumps(res, indent=2))
        return
    all_pass = True
    for r in res:
        ok = (r["bmid_pct"] <= 1.0 and r["ball"] == 0 and r["fmid_pct"] <= 1.0 and r["root_b_pct"] <= 1.0 and r["root_f_pct"] <= 1.0 and r["unk"] == 0)
        if not ok: all_pass = False
        flag = "PASS" if ok else "FAIL"
        print(f"{r['zone']} [{flag}] total={r['total']} roads={r['roads']} Bmid={r['bmid']}({r['bmid_pct']}%) Ball={r['ball']} Fmid={r['fmid']}({r['fmid_pct']}%) | roots={r['roots']} rootB={r['root_b']}({r['root_b_pct']}%) rootF={r['root_f']}({r['root_f_pct']}%) unk={r['unk']}")
    sys.exit(0 if all_pass else 1)

if __name__ == "__main__":
    main()
