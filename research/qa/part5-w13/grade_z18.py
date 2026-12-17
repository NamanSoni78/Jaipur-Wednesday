#!/usr/bin/env python3
"""Ground-grade audit for Zone z18 — 100% bit-identical to rust/crates/jw-bake/src/world.rs."""
import argparse
import json
import math
import os
import struct

REPO = "/dev/shm/jw_w13"
CHUNKS = [
    "c0_11", "c0_12", "c0_13",
    "c1_11", "c1_12", "c1_13",
    "c2_11", "c2_12", "c2_13",
    "c3_11", "c3_12", "c3_13",
    "c4_11", "c4_12", "c4_13",
]

ROAD_LOW = -0.01
ROOT_LOW = -0.12
HIGH = 0.18


class Heightfield:
    def __init__(self, bin_path, res, size_m):
        self.res = int(res)
        self.size_m = float(size_m)
        with open(bin_path, "rb") as f:
            raw = f.read()
        self.data = struct.unpack(f"<{self.res * self.res}H", raw)

    def heightAt(self, x, z):
        res = self.res
        half = self.size_m / 2.0
        fx = ((x + half) / self.size_m) * (res - 1)
        fz = ((z + half) / self.size_m) * (res - 1)
        cx = min(res - 2, max(0, math.floor(fx)))
        cz = min(res - 2, max(0, math.floor(fz)))
        tx = min(1.0, max(0.0, fx - cx))
        tz = min(1.0, max(0.0, fz - cz))
        i = cz * res + cx
        a = self.data[i]
        b = self.data[i + 1]
        c = self.data[i + res]
        e = self.data[i + res + 1]
        top = a + (b - a) * tx
        bottom = c + (e - c) * tx
        return (top + (bottom - top) * tz) / 100.0

    def groundMeshHeightAt(self, x, z, chunk_size_m=400.0, grid_n=51):
        half = self.size_m / 2.0
        grid_chunks = max(1, round(self.size_m / chunk_size_m))
        ci = max(0, min(grid_chunks - 1, math.floor((x + half) / chunk_size_m)))
        cj = max(0, min(grid_chunks - 1, math.floor((z + half) / chunk_size_m)))
        x0 = -half + ci * chunk_size_m
        z0 = -half + cj * chunk_size_m
        step = chunk_size_m / (grid_n - 1)
        gx = max(0, min(grid_n - 2, math.floor((x - x0) / step)))
        gz = max(0, min(grid_n - 2, math.floor((z - z0) / step)))
        lx = max(0.0, min(1.0, (x - (x0 + gx * step)) / step))
        lz = max(0.0, min(1.0, (z - (z0 + gz * step)) / step))
        vx0 = x0 + gx * step
        vz0 = z0 + gz * step
        y00 = self.heightAt(vx0, vz0) + 0.02
        y10 = self.heightAt(vx0 + step, vz0) + 0.02
        y01 = self.heightAt(vx0, vz0 + step) + 0.02
        y11 = self.heightAt(vx0 + step, vz0 + step) + 0.02
        if lx + lz <= 1.0:
            return y00 + lx * (y10 - y00) + lz * (y01 - y00)
        return y11 + (1.0 - lx) * (y01 - y11) + (1.0 - lz) * (y10 - y11)


def load_catalog_slabs():
    idx_path = os.path.join(REPO, "public/assets/objects/index.json")
    with open(idx_path) as f:
        idx = json.load(f)
    cat_map = {}
    slabs = {}
    for oid, entry in idx.get("objects", {}).items():
        cat = entry.get("category", "")
        p = os.path.join(REPO, f"public/assets/objects/catalog/{cat}/{oid}.json")
        if os.path.exists(p):
            with open(p) as rf:
                rec = json.load(rf)
        else:
            rec = {"id": oid, "category": cat, "bbox": entry.get("bbox", [0, 0, 0])}
        rec["_category"] = cat
        cat_map[oid] = rec
        if oid.startswith("roads.seg."):
            parts = rec.get("parts") or []
            if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                p0 = parts[0]
                slabs[oid] = {
                    "w": float(p0["size"][0]),
                    "top": float(p0["pos"][1]) + float(p0["size"][1]) * 0.5,
                    "d": float(p0["size"][2]),
                }
    return cat_map, slabs


def load_road_tops():
    _, slabs = load_catalog_slabs()
    return {k: v["top"] for k, v in slabs.items()}


def audit_zone(zone="z18"):
    with open(os.path.join(REPO, "public/world/manifest.json")) as f:
        manifest = json.load(f)
    hf = Heightfield(
        os.path.join(REPO, "public/world/heightmap.bin"),
        manifest["heightmap"]["res"],
        manifest["sizeM"],
    )
    cat_map, slabs = load_catalog_slabs()

    roads = 0
    b_mid = 0
    b_any = 0
    b_all = 0
    f_mid = 0
    f_any = 0
    pivot_bad = 0
    roots = 0
    root_b = 0
    root_f = 0

    for ck in CHUNKS:
        p = os.path.join(REPO, f"public/world/part2/{zone}/chunks/{ck}.json")
        if not os.path.exists(p):
            continue
        with open(p) as f:
            data = json.load(f)
        for pl in data.get("placements", []):
            ref = pl["ref"]
            x, y, z = pl["pos"]
            ry_deg = float(pl.get("rotY", 0.0))
            sc = pl.get("scale", 1.0)
            if isinstance(sc, list):
                sx, sy, sz = float(sc[0]), float(sc[1]), float(sc[2])
            else:
                sx = sy = sz = float(sc)

            if ref in slabs:
                roads += 1
                s_info = slabs[ref]
                w = s_info["w"] * sx
                top = s_info["top"] * sy
                d = s_info["d"] * sz

                c_g = hf.groundMeshHeightAt(x, z)
                d_mid = (y + top) - c_g
                if d_mid < ROAD_LOW:
                    b_mid += 1
                if d_mid > HIGH:
                    f_mid += 1
                if abs(y - hf.heightAt(x, z)) > 0.10:
                    pivot_bad += 1

                rad = math.radians(ry_deg)
                c_ang = math.cos(rad)
                s_ang = math.sin(rad)
                low = d_mid
                high = d_mid
                for iu in range(5):
                    u = -0.5 * w + (iu / 4.0) * w
                    for iv in range(5):
                        v = -0.5 * d + (iv / 4.0) * d
                        wx = x + c_ang * u + s_ang * v
                        wz = z - s_ang * u + c_ang * v
                        delta = (y + top) - hf.groundMeshHeightAt(wx, wz)
                        if delta < low:
                            low = delta
                        if delta > high:
                            high = delta
                if low < ROAD_LOW:
                    b_any += 1
                if high < ROAD_LOW:
                    b_all += 1
                if high > HIGH:
                    f_any += 1
            else:
                rec = cat_map.get(ref, {})
                cat = rec.get("_category", "")
                if cat in ("vegetation", "vehicles") or ref.startswith("lights.post.") or ref.startswith(f"handmade_{zone}.bldg."):
                    roots += 1
                    g = hf.groundMeshHeightAt(x, z)
                    d_root = y - g
                    if d_root < ROOT_LOW:
                        root_b += 1
                    elif d_root > HIGH:
                        root_f += 1

    return {
        "zone": zone,
        "roads": roads,
        "Bmid": b_mid,
        "Bmid_pct": round(100.0 * b_mid / max(1, roads), 2),
        "Bany": b_any,
        "Bany_pct": round(100.0 * b_any / max(1, roads), 2),
        "Ball": b_all,
        "Fmid": f_mid,
        "Fmid_pct": round(100.0 * f_mid / max(1, roads), 2),
        "Fany": f_any,
        "Fany_pct": round(100.0 * f_any / max(1, roads), 2),
        "pivot_gt_10cm": pivot_bad,
        "roots": roots,
        "rootB": root_b,
        "rootB_pct": round(100.0 * root_b / max(1, roots), 2),
        "rootF": root_f,
        "rootF_pct": round(100.0 * root_f / max(1, roots), 2),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--zone", default="z18")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    res = audit_zone(args.zone)
    print(json.dumps(res, indent=2))
    if args.out:
        with open(args.out, "w") as f:
            json.dump(res, f, indent=2)
