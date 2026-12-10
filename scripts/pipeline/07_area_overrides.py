#!/usr/bin/env python3
"""07_area_overrides.py — rule-based per-building overrides for ONE fleet area.

The 10 area agents write a RULES JSON (scripts/pipeline/areas/aN_rules.json)
and run this script; it patches ONLY the chunk files owned by that area
(ownership from public/world/areas.json), so parallel PRs never collide.

Rule file schema (all match keys optional; ALL matched buildings get
b.ov = <rule id> so rules can re-run safely with "ovAbsent": true):

{
  "v": 1,
  "area": "a3",
  "rules": [
    {
      "id": "johari-shopfronts",            # required; recorded in b.ov
      "match": {
        "chunk": ["c13_13", "c13_14"],      # subset of the area's chunks
        "worldRect": [x0, z0, x1, z1],      # world-meter box
        "role": [1, 2, 3],                  # Overture role ints (0..6)
        "minH": 3.0, "maxH": 12.0,         # height meters
        "floors": [1, 2],                   # f values
        "minAreaM2": 15, "maxAreaM2": 300,  # footprint area
        "tile": ["pink_plain"],            # EFFECTIVE facade tile (--stats)
        "nm": "haveli",                     # substring on Overture name
        "nearRoad": {"maxM": 14, "classes": [1, 2, 3]},
        "inZone": {"type": 6},
        "p": 0.55,                          # seeded probability
        "ovAbsent": true                    # only un-marked buildings
      },
      "ops": {
        "t": "pink_jharokha",               # facade tile (validated)
        "g": "shopfront_v2",                # street-level floor tile (V0.11.1)
        "rt": "sandstone_slab",             # roof tile (validated)
        "c": {"palette": ["#d9a588"], "jitter": 0.05},
        "rc": "#8a4a3a",
        "f": 2, "rf": 2, "ch": 0, "cr": 0, "r": 6,
        "hSet": 650, "hAdd": 0.8, "mh": 120,
        "mark": {"k": "v"}                  # extra record keys (worker ignores)
      }
    }
  ],
  "overrides": [                            # surgical per-building edits
    {"chunk": "c13_13", "idx": 57, "ops": {"t": "red_sandstone"}},
    {"chunk": "c13_13", "xy": [1359.6, 1476.9], "radius": 15, "ops": {"ch": 4}}
  ],
  "suppress": [                             # delete generics for hero sites
    {"xy": [1359.6, 1476.9], "radius": 24}
  ]
}

Determinism: per-building seed = round(cx*100 + cz*100) — IDENTICAL to
chunkWorker.js, so `p` and palette picks are stable across runs.
Suppress NEVER deletes hero records (hx/up) or upgraded monuments.

Usage:
  python3 scripts/pipeline/07_area_overrides.py --area a3          # apply
  python3 scripts/pipeline/07_area_overrides.py --area a3 --dry-run
  python3 scripts/pipeline/07_area_overrides.py --stats a3         # explore
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
AREAS = os.path.join(ROOT, "public", "world", "areas.json")
ATLAS = os.path.join(ROOT, "public", "world", "atlas", "atlas.json")
RULES_DIR = os.path.join(ROOT, "scripts", "pipeline", "areas")
REPORTS = os.path.join(ROOT, "research", "qa", "areas")
CS = 400.0
WORLD = 8000.0

# ---- worker-identical seeded rng (mulberry32) ------------------------------

def mulberry32(seed):
    a = seed & 0xFFFFFFFF
    state = [a]

    def rnd():
        state[0] = (state[0] + 0x6D2B79F5) & 0xFFFFFFFF
        t = state[0]
        t = ((t ^ (t >> 15)) * (1 | t)) & 0xFFFFFFFF
        t = ((t + ((((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF))) ^ t) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

    return rnd


def pick_facade(rnd, role, hM, floors, c):
    pink = c and len(c) >= 3 and c[0] > c[1]
    if pink and role <= 2:
        return "pink_jharokha" if rnd() < 0.7 else "pink_plain"
    if role in (6, 4):
        return "red_sandstone"
    if hM > 18:
        return "office_glass"
    if role in (1, 3):
        return "commercial"
    if role == 2:
        return "shopfront" if floors <= 2 else "commercial"
    if role == 5:
        return "industrial_brick" if rnd() < 0.5 else "tin_shed"
    return ["plaster_cream", "plaster_pastel", "ochre_residential",
            "weathered_white"][int(rnd() * 4) % 4]


def pick_roof(role, c):
    if role in (6, 4):
        return "sandstone_slab"
    if role == 5:
        return "tin_rusted"
    if c and len(c) >= 3 and c[0] > c[1]:
        return "pink_plaster"
    return "gravel_flat"

# ---- chunk record helpers ---------------------------------------------------


def centroid_m(b, x0, z0):
    n = len(b["p"]) // 2
    return (x0 + sum(b["p"][0::2]) / n / 100.0,
            z0 + sum(b["p"][1::2]) / n / 100.0)


def ring_area_m2(b, x0, z0):
    pts = [(x0 + b["p"][k] / 100.0, z0 + b["p"][k + 1] / 100.0)
           for k in range(0, len(b["p"]), 2)]
    n = len(pts)
    a = 0.0
    for i in range(n):
        j = (i + 1) % n
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return abs(a) / 2.0


def effective_tile(b, rnd, hM, floors):
    if b.get("t"):
        return b["t"]
    return pick_facade(rnd, b.get("r", 0), hM, floors, b.get("c"))


def parse_hex_or_rgb(v):
    if isinstance(v, str):
        v = v.strip().lstrip("#")
        if len(v) != 6:
            raise ValueError(f"bad hex color: {v}")
        return tuple(int(v[k:k + 2], 16) for k in (0, 2, 4))
    if isinstance(v, (list, tuple)) and len(v) == 3:
        return tuple(int(round(x)) for x in v)
    raise ValueError(f"bad color: {v!r}")


def apply_color(b, key, spec, rnd):
    """spec: '#hex' | [r,g,b] | {palette: [...], jitter: 0.05}"""
    jitter = 0.0
    if isinstance(spec, dict):
        jitter = float(spec.get("jitter", 0.0))
        pal = spec.get("palette") or []
        if not pal:
            return
        base = parse_hex_or_rgb(pal[int(rnd() * len(pal)) % len(pal)])
    else:
        base = parse_hex_or_rgb(spec)
    r, g, bl = base
    if jitter > 0:
        j = (rnd() * 2 - 1) * jitter
        r *= 1 + j + (rnd() * 2 - 1) * jitter * 0.4
        g *= 1 + j + (rnd() * 2 - 1) * jitter * 0.4
        bl *= 1 + j + (rnd() * 2 - 1) * jitter * 0.4
    b[key] = [max(0, min(255, int(round(x)))) for x in (r, g, bl)]


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    qx, qz = ax + t * dx, az + t * dz
    return math.hypot(px - qx, pz - qz)


def road_min_dist(bcx, bcz, roads_m, classes=None):
    best = (1e9, -1)
    for pts, cl in roads_m:
        if classes is not None and cl not in classes:
            continue
        for k in range(len(pts) - 1):
            d = seg_dist(bcx, bcz, pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1])
            if d < best[0]:
                best = (d, cl)
    return best


def point_in_poly(px, pz, poly):
    n = len(poly)
    inside = False
    j = n - 1
    for i in range(n):
        xi, zi = poly[i]
        xj, zj = poly[j]
        if (zi > pz) != (zj > pz) and px < (xj - xi) * (pz - zi) / (zj - zi) + xi:
            inside = not inside
        j = i
    return inside


def zone_at(chunk, cx, cz, x0, z0, ztype):
    for z in chunk.get("zn", []):
        if z.get("t", -1) != ztype:
            continue
        poly = [(x0 + z["p"][k] / 100.0, z0 + z["p"][k + 1] / 100.0)
                for k in range(0, len(z["p"]), 2)]
        if len(poly) >= 3 and point_in_poly(cx, cz, poly):
            return True
    return False


def load_chunk(cid):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "rt") as fh:
        return json.load(fh)


def save_chunk(cid, data):
    with gzip.open(os.path.join(CHUNKS, f"{cid}.json.gz"), "wt", compresslevel=6) as fh:
        json.dump(data, fh, separators=(",", ":"))

# ---- stats (exploration) ----------------------------------------------------


def stats(area_id):
    area = find_area(area_id)
    roles, tiles, hs, floors = Counter(), Counter(), Counter(), Counter()
    nm_names, zones, road_km = [], Counter(), defaultdict(float)
    trees = water = 0
    for cid in area["chunks"]:
        ch = load_chunk(cid)
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        for b in ch.get("b", []):
            cx, cz = centroid_m(b, x0, z0)
            hM = (b.get("h", 200)) / 100.0
            f = b.get("f") or max(1, round(hM / 3.2))
            roles[b.get("r", 0)] += 1
            hs[f"{int(hM)}m"] += 1
            floors[f] += 1
            tiles[effective_tile(b, mulberry32(round(cx * 100 + cz * 100)), hM, f)] += 1
            if b.get("nm") and len(nm_names) < 60:
                nm_names.append(b["nm"])
        for z in ch.get("zn", []):
            zones[z.get("t", -1)] += 1
        for rd in ch.get("rd", []):
            pts = [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                   for k in range(0, len(rd["pts"]), 2)]
            for k in range(len(pts) - 1):
                road_km[rd.get("cl", 0)] += math.hypot(
                    pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])
        trees += len(ch.get("tr", []))
        water += len(ch.get("wa", []))
    print(f"AREA {area_id} — {area['name']}")
    print(f"  chunks: {len(area['chunks'])}  buildings: {area['buildings']}"
          f"  trees: {trees}  water polys: {water}")
    print(f"  roles:        {dict(sorted(roles.items()))}")
    print(f"  floors:       {dict(sorted(floors.items()))}")
    print(f"  heights:      {dict(sorted(hs.items(), key=lambda kv: int(kv[0][:-1])))}")
    print(f"  eff. tiles:   {dict(tiles.most_common())}")
    print(f"  zones(t):     {dict(sorted(zones.items()))}")
    print(f"  road km/class:{ {k: round(v/1000, 1) for k, v in sorted(road_km.items())} }")
    if nm_names:
        print(f"  named sample: {nm_names[:20]}")
    print("  landmarks:")
    for lm in area["landmarks"]:
        print(f"    {lm['n']:<38} ({lm['tag']}) x={lm['x']:.0f} z={lm['z']:.0f} "
              f"alt={lm['hoverM']}m")


def find_area(area_id):
    areas = json.load(open(AREAS))
    for a in areas["areas"]:
        if a["id"] == area_id:
            return a
    raise SystemExit(f"area {area_id} not found in {AREAS}")

# ---- rule application --------------------------------------------------------


def check_match(m, b, cid, cx, cz, hM, f, area_m2, tile, roads_m, chunk, x0, z0):
    if m is None:
        return True
    if m.get("chunk") and cid not in m["chunk"]:
        return False
    wr = m.get("worldRect")
    if wr and not (wr[0] <= cx <= wr[2] and wr[1] <= cz <= wr[3]):
        return False
    if m.get("role") and b.get("r", 0) not in m["role"]:
        return False
    if "minH" in m and hM < m["minH"]:
        return False
    if "maxH" in m and hM > m["maxH"]:
        return False
    if m.get("floors") and f not in m["floors"]:
        return False
    if "minAreaM2" in m and area_m2 < m["minAreaM2"]:
        return False
    if "maxAreaM2" in m and area_m2 > m["maxAreaM2"]:
        return False
    if m.get("tile") and tile not in m["tile"]:
        return False
    if m.get("nm"):
        nm = (b.get("nm") or "").lower()
        if m["nm"].lower() not in nm:
            return False
    nr = m.get("nearRoad")
    if nr:
        d, _cl = road_min_dist(cx, cz, roads_m, nr.get("classes"))
        if d > nr.get("maxM", 12):
            return False
    iz = m.get("inZone")
    if iz and not zone_at(chunk, cx, cz, x0, z0, iz.get("type")):
        return False
    if m.get("ovAbsent") and b.get("ov"):
        return False
    return True


def apply_ops(b, ops, rnd, area_id, rule_id):
    if "t" in ops:
        b["t"] = ops["t"]
    if "g" in ops:
        b["g"] = ops["g"]
    if "rt" in ops:
        b["rt"] = ops["rt"]
    if "c" in ops:
        apply_color(b, "c", ops["c"], rnd)
    if "rc" in ops:
        apply_color(b, "rc", ops["rc"], rnd)
    if "f" in ops:
        b["f"] = int(ops["f"])
    if "rf" in ops:
        b["rf"] = int(ops["rf"])
    if "ch" in ops:
        b["ch"] = int(ops["ch"])
    if "cr" in ops:
        b["cr"] = int(ops["cr"])
    if "r" in ops:
        b["r"] = int(ops["r"])
    if "hSet" in ops:
        b["h"] = int(ops["hSet"])
    if "hAdd" in ops:
        b["h"] = int(round(b.get("h", 200) + ops["hAdd"] * 100))
    if "mh" in ops:
        b["mh"] = int(ops["mh"])
    if ops.get("mark"):
        for k, v in ops["mark"].items():
            b[k] = v
    b["ov"] = rule_id or f"{area_id}-manual"


def validate_tiles(rules_doc, atlas):
    fac = set(atlas["facades"]["tiles"].keys())
    roof = set(atlas["roofs"]["tiles"].keys())

    def check(tname, where):
        if tname not in where:
            raise SystemExit(f"unknown tile {tname!r} — valid: {sorted(where)}")
    for r in rules_doc.get("rules", []):
        for k, grp in (("t", fac), ("g", fac), ("rt", roof)):
            if k in r.get("ops", {}):
                check(r["ops"][k], grp)
    for o in rules_doc.get("overrides", []):
        for k, grp in (("t", fac), ("g", fac), ("rt", roof)):
            if k in o.get("ops", {}):
                check(o["ops"][k], grp)


def apply_area(area_id, dry_run, rules_path=None):
    area = find_area(area_id)
    path = rules_path or os.path.join(RULES_DIR, f"{area_id}_rules.json")
    doc = json.load(open(path))
    if doc.get("area") and doc["area"] != area_id:
        raise SystemExit(f"rules file says area {doc['area']}, expected {area_id}")
    atlas = json.load(open(ATLAS))
    validate_tiles(doc, atlas)
    owned = set(area["chunks"])

    for r in doc.get("rules", []):
        if not r.get("id"):
            raise SystemExit("every rule needs an id")
    for o in doc.get("overrides", []):
        if o["chunk"] not in owned:
            raise SystemExit(f"override chunk {o['chunk']} not owned by {area_id}")
    for cid in (r.get("match", {}).get("chunk", []) for r in doc.get("rules", [])):
        for c in cid or []:
            if c not in owned:
                raise SystemExit(f"rule chunk {c} not owned by {area_id}")

    report = {"area": area_id, "dryRun": dry_run, "rules": [], "chunksTouched": 0}
    rule_counts = Counter()
    override_n = suppress_n = 0

    for cid in sorted(owned):
        ch = load_chunk(cid)
        bs = ch.get("b", [])
        i, j = int(cid[1:cid.index("_")]), int(cid[cid.index("_") + 1:])
        x0, z0 = i * CS - WORLD / 2, j * CS - WORLD / 2
        roads_m = []
        for rd in ch.get("rd", []):
            roads_m.append((
                [(x0 + rd["pts"][k] / 100.0, z0 + rd["pts"][k + 1] / 100.0)
                 for k in range(0, len(rd["pts"]), 2)], rd.get("cl", 0)))
        dirty = False

        for b in bs:
            if not b.get("p") or len(b["p"]) < 6:
                continue
            cx, cz = centroid_m(b, x0, z0)
            hM = (b.get("h", 200)) / 100.0
            f = b.get("f") or max(1, round(hM / 3.2))
            area_m2 = ring_area_m2(b, x0, z0)
            seed = round(cx * 100 + cz * 100)
            rnd = mulberry32(seed)
            tile = effective_tile(b, rnd, hM, f)
            for rule in doc.get("rules", []):
                m = rule.get("match")
                if not check_match(m, b, cid, cx, cz, hM, f, area_m2, tile, roads_m, ch, x0, z0):
                    continue
                if m and "p" in m and rnd() > m["p"]:
                    continue
                apply_ops(b, rule.get("ops", {}), rnd, area_id, rule["id"])
                rule_counts[rule["id"]] += 1
                dirty = True

        for ov in doc.get("overrides", []):
            if ov["chunk"] != cid:
                continue
            targets = []
            if "idx" in ov:
                if 0 <= ov["idx"] < len(bs):
                    targets = [bs[ov["idx"]]]
            elif "xy" in ov:
                r2 = (ov.get("radius", 10)) ** 2
                targets = [b for b in bs if b.get("p") and len(b["p"]) >= 6
                           and (lambda c: (c[0] - ov["xy"][0]) ** 2 + (c[1] - ov["xy"][1]) ** 2 <= r2)(centroid_m(b, x0, z0))]
            for b in targets:
                apply_ops(b, ov.get("ops", {}), mulberry32(round(centroid_m(b, x0, z0)[0] * 100 + centroid_m(b, x0, z0)[1] * 100)), area_id, None)
                override_n += 1
                dirty = True

        for sp in doc.get("suppress", []):
            r2 = (sp.get("radius", 20)) ** 2
            keep = []
            for b in bs:
                protected = b.get("hx") or b.get("up")
                if not protected and b.get("p") and len(b["p"]) >= 6:
                    cx, cz = centroid_m(b, x0, z0)
                    if (cx - sp["xy"][0]) ** 2 + (cz - sp["xy"][1]) ** 2 <= r2:
                        suppress_n += 1
                        dirty = True
                        continue
                keep.append(b)
            bs = keep
            ch["b"] = bs

        if dirty:
            report["chunksTouched"] += 1
            if not dry_run:
                save_chunk(cid, ch)

    report["rules"] = [{"id": k, "applied": v} for k, v in rule_counts.items()]
    report["overrides"] = override_n
    report["suppressed"] = suppress_n
    os.makedirs(REPORTS, exist_ok=True)
    rp = os.path.join(REPORTS, f"{area_id}-report.json")
    with open(rp, "w") as fh:
        json.dump(report, fh, indent=1)
    print(f"[{area_id}] {'DRY-RUN' if dry_run else 'APPLIED'} — "
          f"chunks touched: {report['chunksTouched']}, overrides: {override_n}, "
          f"suppressed: {suppress_n}")
    for k, v in rule_counts.most_common():
        print(f"  rule {k:<32} {v:>6} buildings")
    print(f"  report: {rp}")

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--area", help="area id, e.g. a3 (reads areas/a3_rules.json)")
    ap.add_argument("--rules", help="explicit rules JSON path (area derived from doc/filename)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--stats", metavar="AREA", help="print area statistics")
    args = ap.parse_args()
    if args.stats:
        stats(args.stats)
        return
    if not args.rules and not args.area:
        ap.error("need --area or --rules")
    rules_path = args.rules
    if rules_path:
        doc = json.load(open(rules_path))
        area_id = doc.get("area") or os.path.basename(rules_path).split("_")[0]
    else:
        area_id = args.area
    apply_area(area_id, args.dry_run, rules_path)


if __name__ == "__main__":
    main()
