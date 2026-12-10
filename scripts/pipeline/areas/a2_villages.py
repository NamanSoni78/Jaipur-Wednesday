#!/usr/bin/env python3
"""a2_villages.py — W2 mission 5: the NE village rural fabric + mission 6 props.

Chunks (from w2-analysis.md section 5): the eastern + far-NE rural quarter
c15_4, c16_4, c17_3, c17_4, c18_0..c18_4, c19_0..c19_4 (16 chunks, ~1,540
generic buildings). Today they render pink_jharokha/pink_plain (BUG-0028:
the worker's pink check fires on every cream Overture color, r>g) - the
area reads as Pink-City sprawl. This script makes it read as villages:

Per house (seed = round(cx*100+cz*100), worker-identical mulberry32):
  - floors: 1 (45%) / 2 (55%); h 390-470 cm / 610-730 cm (+-10% jitter)
  - walls: weathered_white 55% / plaster_cream 45%; mud-white palette
    #e8e0d0 family + 8% jitter
  - roofs: rt tin_rusted 40% (25% of those gabled, rf 2) / gravel_flat
    60%; rc tin-gray vs terracotta-gravel; village mud-roof look
  - temples (r4/r6) and hx/up records NEVER touched
  - roadside dhabas: ~35% of houses within 12 m of the cl1/2 highway get
    g shopfront (a few real shop fronts along the trunk road)

Props:
  - tk rooftop tanks ~35% of restyled houses (h>=450 cm); stale tk entries
    inside restyled footprints are refreshed to the new building top;
    hard cap 80/chunk kept
  - courtyard palms: 1-2 palms (kind 1) beside 30% of houses with area
    >=60 m2, offset 2.5-4.5 m out from a wall midpoint; cap 400/chunk

Idempotent by construction: re-running recomputes the identical set;
tk/tr entries within 1.5 m of a recomputed position are dropped first,
then the identical list re-added.

Usage: python3 a2_villages.py [--dry-run]
"""
from __future__ import annotations

import json
import math
import os
import sys

import a2_common as C

DRY = "--dry-run" in sys.argv
VILLAGE_CHUNKS = ["c15_4", "c16_4", "c17_3", "c17_4"] + \
    [f"c18_{j}" for j in range(5)] + [f"c19_{j}" for j in range(5)]

WALL_PALETTE = [(0xE8, 0xE0, 0xD0), (0xE2, 0xD8, 0xC6), (0xD8, 0xD2, 0xC0),
                (0xE6, 0xDD, 0xCF), (0xD2, 0xC9, 0xB5)]
TIN_RC = [(0x9A, 0xA4, 0xAC), (0x8B, 0x95, 0xA0)]
GRAVEL_RC = [(0xA8, 0x84, 0x5C), (0x9C, 0x78, 0x52), (0x8A, 0x85, 0x80)]


def jit(v, rnd, amt=0.08):
    j = (rnd() * 2 - 1) * amt
    return max(0, min(255, round(v * (1 + j))))


def footprint_world(b, x0, z0):
    return C.rec_world(b, x0, z0)


def point_near_seg(px, pz, ax, az, bx, bz, maxd):
    return C.seg_dist(px, pz, ax, az, bx, bz) <= maxd


def main():
    report = {"houses": 0, "oneFloor": 0, "twoFloor": 0, "tin": 0, "gravel": 0,
              "gabled": 0, "dhabas": 0, "tanks": 0, "palms": 0}
    for cid in VILLAGE_CHUNKS:
        i, j = C.chunk_of(cid)
        x0, z0 = C.chunk_origin(i, j)
        ch = C.load_chunk(cid)
        roads12 = []
        for rd in ch.get("rd", []):
            if rd.get("cl", 0) in (1, 2):
                roads12.append([(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                                for k in range(0, len(rd["pts"]), 2)])
        bs = ch.get("b", [])
        restyled = []   # (b, pts, cx, cz, new_h_cm)
        for b in bs:
            if b.get("hx") or b.get("up"):
                continue
            if b.get("r", 0) in (4, 6):     # temples / monuments untouched
                continue
            if b.get("ov") and str(b["ov"]).startswith("a2-vill"):
                continue                    # already done (idempotent re-run)
            pts = footprint_world(b, x0, z0)
            if len(pts) < 3:
                continue
            cx, cz = C.rec_centroid_m(b, x0, z0)
            seed = round(cx * 100 + cz * 100)
            rnd = C.mulberry32(seed)
            # floors + height
            if rnd() < 0.45:
                h = int(round((430 + (rnd() * 2 - 1) * 40)))
                f = 1
                report["oneFloor"] += 1
            else:
                h = int(round((670 + (rnd() * 2 - 1) * 60)))
                f = 2
                report["twoFloor"] += 1
            b["h"] = h
            b["f"] = f
            # wall
            b["t"] = "weathered_white" if rnd() < 0.55 else "plaster_cream"
            wall = WALL_PALETTE[int(rnd() * len(WALL_PALETTE)) % len(WALL_PALETTE)]
            b["c"] = [jit(wall[0], rnd), jit(wall[1], rnd), jit(wall[2], rnd)]
            # roof
            if rnd() < 0.40:
                b["rt"] = "tin_rusted"
                rc = TIN_RC[int(rnd() * len(TIN_RC)) % len(TIN_RC)]
                if rnd() < 0.25:
                    b["rf"] = 2       # gabled tin
                    report["gabled"] += 1
                else:
                    b.pop("rf", None)
                report["tin"] += 1
            else:
                b["rt"] = "gravel_flat"
                b.pop("rf", None)
                rc = GRAVEL_RC[int(rnd() * len(GRAVEL_RC)) % len(GRAVEL_RC)]
                report["gravel"] += 1
            b["rc"] = [jit(rc[0], rnd, 0.06), jit(rc[1], rnd, 0.06), jit(rc[2], rnd, 0.06)]
            # roadside dhaba fronts on the trunk highway
            if roads12:
                near = any(point_near_seg(cx, cz, p[k][0], p[k][1],
                                          p[k + 1][0], p[k + 1][1], 12.0)
                           for p in roads12 for k in range(len(p) - 1))
                if near and rnd() < 0.35:
                    b["g"] = "shopfront"
                    report["dhabas"] += 1
            b["ov"] = "a2-villages"
            restyled.append((b, pts, cx, cz, h))
            report["houses"] += 1

        # ---- rooftop tanks ----
        sl_tk = ch.get("tk", [])
        in_restyled = []
        for t in sl_tk:
            tx, tz = x0 + t[0] / 100.0, z0 + t[1] / 100.0
            for b, pts, cx, cz, h in restyled:
                if C.point_in_poly(tx, tz, pts):
                    in_restyled.append(t)
                    break
        keep_tk = [t for t in sl_tk if t not in in_restyled]
        for b, pts, cx, cz, h in restyled:
            seed = round(cx * 137 + cz * 61)
            rnd = C.mulberry32(seed)
            if h < 450:
                continue
            if rnd() >= 0.35:
                continue
            # position: centroid + jitter kept 1.5 m inside footprint bbox
            xs = [p[0] for p in pts]
            zs = [p[1] for p in pts]
            tx = cx + (rnd() * 2 - 1) * max(0.0, (max(xs) - min(xs)) / 2 - 1.5)
            tz = cz + (rnd() * 2 - 1) * max(0.0, (max(zs) - min(zs)) / 2 - 1.5)
            keep_tk.append([round((tx - x0) * 100), round((tz - z0) * 100), h])
            report["tanks"] += 1
        keep_tk = keep_tk[:80]
        ch["tk"] = keep_tk

        # ---- courtyard palms ----
        sl_tr = ch.get("tr", [])
        new_palms = []
        for b, pts, cx, cz, h in restyled:
            area = C.ring_area_m2(pts)
            if area < 60:
                continue
            seed = round(cx * 211 + cz * 33)
            rnd = C.mulberry32(seed)
            if rnd() >= 0.30:
                continue
            n = 1 if rnd() < 0.7 else 2
            for q in range(n):
                # offset out from a random edge midpoint
                k = int(rnd() * len(pts)) % len(pts)
                k2 = (k + 1) % len(pts)
                mx, mz = (pts[k][0] + pts[k2][0]) / 2, (pts[k][1] + pts[k2][1]) / 2
                dx, dz = mx - cx, mz - cz
                L = math.hypot(dx, dz) or 1.0
                d = 2.5 + rnd() * 2.0
                px, pz = mx + dx / L * d, mz + dz / L * d
                s = 85 + int(rnd() * 40)
                new_palms.append([round((px - x0) * 100), round((pz - z0) * 100), s, 1])
        # drop existing tr within 1.5 m of a new palm, then add
        def near_new(t):
            for p in new_palms:
                if (t[0] - p[0]) ** 2 + (t[1] - p[1]) ** 2 < 150 * 150:
                    return True
            return False
        keep_tr = [t for t in sl_tr if not near_new(t)]
        final_tr = keep_tr + new_palms
        if len(final_tr) > 400:
            final_tr = final_tr[:400]
            new_palms = new_palms[: max(0, 400 - len(keep_tr))]
        ch["tr"] = final_tr
        report["palms"] += len(new_palms)

        if not DRY:
            C.save_chunk(cid, ch)
        print(f"{cid}: houses={len(restyled)} tk={len(keep_tk)} tr={len(final_tr)} "
              f"(+{len(new_palms)} palms)")

    print(json.dumps(report))
    out = os.path.join(C.ROOT, "research", "qa", "areas", "a2-villages.json")
    if not DRY:
        with open(out, "w") as fh:
            json.dump(report, fh, indent=1)
        print(f"wrote {out}")


if __name__ == "__main__":
    main()
