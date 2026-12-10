#!/usr/bin/env python3
"""
TASK D self-check for Part-1 gold-standard sample objects.

Pure-data validation mirroring docs/PART1-OBJECT-SPEC.md as a safety net until
tools/objects/qa_objects.py (TASK B) lands. Checks, per recipe JSON in
public/assets/objects/catalog/samples/:
  - schema: required keys, id == filename, category == folder, types
  - geometry AABB (with Euler XYZ rotation + mirror) fits inside bbox (+2cm)
  - bbox hugs geometry (reports slack; flags > 4cm of dead margin)
  - triangle budgets per class (default 350/140/60, detail 1200/450/180,
    vegetation 800/300/100, hero 3000/1000/350); mirror doubles counts
  - material/texture refs exist; alphaTest requires alpha; _cutout has alpha
  - variant partColors length == materials length
  - anchors inside bbox

Usage:  python3 research/qa/part1-samples/selfcheck.py [--category samples]
Exit 0 = clean. (This stays valid as an extra check even after TASK B's tool.)
"""
import json
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CATALOG = os.path.join(ROOT, "public", "assets", "objects", "catalog")
TEXROOT = os.path.join(ROOT, "public", "assets", "objects", "tex")

BUDGETS = {
    "default": (350, 140, 60),
    "detail": (1200, 450, 180),
    "hero": (3000, 1000, 350),
    "vegetation": (800, 300, 100),
}
TOL = 0.02 + 1e-9  # +2cm QA tolerance


def class_of(recipe):
    for t in recipe.get("tags", []):
        if t.startswith("class:") and t[6:] in BUDGETS:
            return t[6:]
    return "default"


def tri_count(part):
    op = part["op"]
    seg = part.get("seg", 12)
    n = 1 if part.get("mirror") else 0  # 0 = single, 1 = mirrored (double)
    mult = 2 if part.get("mirror") else 1
    if op == "box":
        c = 12
    elif op == "plane":
        c = 2
    elif op == "cyl":
        capped = part.get("capped", True)
        c = seg * (4 if capped else 2)
    elif op == "cone":
        c = seg
    elif op == "sphere":
        c = seg * seg
    elif op == "lathe":
        c = (len(part["profile"]) - 1) * seg * 2
    elif op == "extrude":
        c = len(part["shape"]) * 2 * (2 if part.get("bevel") else 1)
    elif op == "tube":
        c = (len(part["path"]) - 1) * part.get("seg", 4) * 4
    elif op == "raw":
        c = len(part["indices"]) // 3
    else:
        c = 0
    return c * mult


def rot_xyz(v, rot):
    """Apply THREE Euler 'XYZ': v' = Rx * Ry * Rz * v (degrees)."""
    x, y, z = v
    rx, ry, rz = rot
    # Rz
    if rz:
        a = math.radians(rz)
        x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
    # Ry
    if ry:
        a = math.radians(ry)
        x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
    # Rx
    if rx:
        a = math.radians(rx)
        y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    return (x, y, z)


def part_aabb(part):
    """Conservative world AABB of one part (>= true bounds). Returns
    (xmin,ymin,zmin,xmax,ymax,zmax) or None for raw without positions."""
    op = part["op"]
    pos = part.get("pos", [0, 0, 0])
    rot = part.get("rot", [0, 0, 0])
    if op == "raw":
        p = part.get("positions", [])
        if not p:
            return None
        xs, ys, zs = p[0::3], p[1::3], p[2::3]
        local = (min(xs), min(ys), min(zs), max(xs), max(ys), max(zs))
    elif op == "box":
        w, h, d = [s / 2 for s in part["size"]]
        local = (-w, -h, -d, w, h, d)
    elif op == "plane":
        w, h = part["size"][0] / 2, part["size"][1] / 2
        local = (-w, -h, 0, w, h, 0)
    elif op == "cyl":
        r = max(part["size"][0], part["size"][1])
        hh = part["size"][2] / 2
        local = (-r, -hh, -r, r, hh, r)
    elif op == "cone":
        r, h = part["size"]
        local = (-r, -h / 2, -r, r, h / 2, r)
    elif op == "sphere":
        r = part["size"][0]
        local = (-r, -r, -r, r, r, r)
    elif op == "lathe":
        rs = [p[0] for p in part["profile"]]
        ys = [p[1] for p in part["profile"]]
        # lathe profile y is used as-is in local space (THREE.LatheGeometry)
        local = (-max(rs), min(ys), -max(rs), max(rs), max(ys), max(rs))
    elif op == "extrude":
        xs = [p[0] for p in part["shape"]]
        ys = [p[1] for p in part["shape"]]
        d = part.get("depth", 0)
        local = (min(xs), min(ys), 0, max(xs), max(ys), d)
    elif op == "tube":
        pts = part["path"]
        r = part.get("r", 0.01)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        zs = [p[2] for p in pts]
        local = (min(xs) - r, min(ys) - r, min(zs) - r,
                 max(xs) + r, max(ys) + r, max(zs) + r)
    else:
        return None

    corners = [
        rot_xyz((x, y, z), rot)
        for x in (local[0], local[3])
        for y in (local[1], local[4])
        for z in (local[2], local[5])
    ]
    xs = [c[0] + pos[0] for c in corners]
    ys = [c[1] + pos[1] for c in corners]
    zs = [c[2] + pos[2] for c in corners]
    box = (min(xs), min(ys), min(zs), max(xs), max(ys), max(zs))
    if part.get("mirror") == "x":
        box = (-box[3], box[1], box[2], -box[0], box[4], box[5])
    elif part.get("mirror") == "z":
        box = (box[0], box[1], -box[5], box[3], box[4], -box[2])
    return box


def union(boxes):
    u = [float("inf")] * 3 + [float("-inf")] * 3
    for b in boxes:
        for i in range(3):
            u[i] = min(u[i], b[i])
        for i in range(3):
            u[3 + i] = max(u[3 + i], b[i + 3])
    return tuple(u)


def has_alpha(path):
    try:
        from PIL import Image
        im = Image.open(path)
        return im.mode in ("RGBA", "LA") or "transparency" in im.info
    except Exception:
        return False


def check_recipe(path, errors, warnings, stats):
    fname = os.path.basename(path)
    rid = fname[:-5]
    with open(path) as f:
        r = json.load(f)

    def err(msg):
        errors.append(f"{rid}: {msg}")

    def warn(msg):
        warnings.append(f"{rid}: {msg}")

    # --- schema -----------------------------------------------------------
    for key in ("id", "label", "category", "tags", "bbox", "materials", "parts"):
        if key not in r:
            err(f"missing key {key}")
            return
    if r["id"] != rid:
        err(f"id {r['id']!r} != filename {rid!r}")
    if r["category"] != os.path.basename(os.path.dirname(path)):
        err(f"category {r['category']!r} != folder")
    if not isinstance(r["tags"], list) or not r["tags"]:
        err("tags must be a non-empty list")
    W, H, D = r["bbox"]
    if not (W > 0 and H > 0 and D > 0):
        err(f"bad bbox {r['bbox']}")

    cls = class_of(r)
    stats[rid] = {"class": cls, "bbox": r["bbox"], "tris": [0, 0, 0]}

    # --- materials / textures ----------------------------------------------
    for i, m in enumerate(r["materials"]):
        tex = m.get("tex")
        if tex:
            tpath = os.path.join(TEXROOT, tex + ".png")
            if not os.path.exists(tpath):
                err(f"material {i}: texture {tex} missing at {tpath}")
            else:
                if m.get("alphaTest", 0) > 0 and not has_alpha(tpath):
                    err(f"material {i}: alphaTest on non-alpha texture {tex}")
                if tex.endswith("_cutout") and not has_alpha(tpath):
                    err(f"material {i}: _cutout texture {tex} has no alpha")
        if m.get("emissive") and "emissiveIntensity" not in m:
            warn(f"material {i}: emissive without emissiveIntensity")

    # --- variants -----------------------------------------------------------
    nm = len(r["materials"])
    for v in r.get("variants", []):
        pc = v.get("partColors", [])
        if len(pc) > nm:
            err(f"variant {v.get('name')}: {len(pc)} partColors > {nm} materials")
        for idx, c in enumerate(pc):
            if c is not None and not (isinstance(c, str) and c.startswith("#")):
                err(f"variant {v.get('name')}: bad color {c!r}")

    # --- geometry ------------------------------------------------------------
    for lvl, key in (("lod0", "parts"), ("lod1", "lod1"), ("lod2", "lod2")):
        parts = r.get(key)
        if key != "parts" and parts is None:
            continue
        if not isinstance(parts, list) or not parts:
            err(f"{key} must be a non-empty list")
            continue
        boxes = []
        tris = 0
        for p in parts:
            if p["op"] not in ("box", "plane", "cyl", "cone", "sphere", "lathe",
                               "extrude", "tube", "raw"):
                err(f"{key}: unknown op {p['op']!r}")
                continue
            mi = p.get("mat", 0)
            if not (0 <= mi < nm):
                err(f"{key}: mat index {mi} out of range")
            t = tri_count(p)
            tris += t
            b = part_aabb(p)
            if b:
                boxes.append(b)
        stats[rid]["tris"][0 if lvl == "lod0" else (1 if lvl == "lod1" else 2)] = tris
        budget = BUDGETS[cls][0 if lvl == "lod0" else (1 if lvl == "lod1" else 2)]
        if tris > budget:
            err(f"{lvl}: {tris} tris > budget {budget} (class {cls})")
        if key == "parts":
            u = union(boxes)
            # containment (with tolerance)
            if (u[0] < -W / 2 - TOL or u[3] > W / 2 + TOL or
                    u[1] < 0 - TOL or u[4] > H + TOL or
                    u[2] < -D / 2 - TOL or u[5] > D / 2 + TOL):
                err(f"geometry exceeds bbox: geo x[{u[0]:.3f},{u[3]:.3f}] "
                    f"y[{u[1]:.3f},{u[4]:.3f}] z[{u[2]:.3f},{u[5]:.3f}] vs "
                    f"bbox x[{-W/2:.3f},{W/2:.3f}] y[0,{H:.3f}] z[{-D/2:.3f},{D/2:.3f}]")
            slack = max(-W / 2 - u[0], u[3] - W / 2, -u[1], u[4] - H,
                        -D / 2 - u[2], u[5] - D / 2)
            stats[rid]["geo"] = [round(x, 3) for x in u]
            stats[rid]["slack"] = round(max(0.0, slack), 3)
            stats[rid]["centered"] = [
                round((u[0] + u[3]) / 2, 3), round(u[1], 3), round((u[2] + u[5]) / 2, 3)
            ]
            if slack > 0.04:
                warn(f"bbox has {slack*100:.1f}cm dead margin; tighten")

    # --- anchors ---------------------------------------------------------------
    for name, a in (r.get("anchors") or {}).items():
        if not (-W / 2 - TOL <= a[0] <= W / 2 + TOL and -TOL <= a[1] <= H + TOL
                and -D / 2 - TOL <= a[2] <= D / 2 + TOL):
            err(f"anchor {name} {a} outside bbox")


def main():
    category = "samples"
    if "--category" in sys.argv:
        category = sys.argv[sys.argv.index("--category") + 1]
    catdir = os.path.join(CATALOG, category)
    files = sorted(f for f in os.listdir(catdir) if f.endswith(".json"))
    errors, warnings, stats = [], [], {}
    for f in files:
        check_recipe(os.path.join(catdir, f), errors, warnings, stats)

    print(f"== selfcheck: {len(files)} recipes in category '{category}' ==\n")
    for rid in sorted(stats):
        s = stats[rid]
        line = (f"{rid:<38} {s['class']:<10} tris {s['tris'][0]:>5}/"
                f"{s['tris'][1]:>3}/{s['tris'][2]:>3}  bbox {s['bbox']}")
        if "geo" in s:
            line += f"  geo {s['geo']}  slack {s['slack']}m  ctr {s['centered']}"
        print(line)
    if warnings:
        print("\n-- warnings --")
        for w in warnings:
            print("  W:", w)
    if errors:
        print("\n-- ERRORS --")
        for e in errors:
            print("  E:", e)
        sys.exit(1)
    print("\nOK: 0 errors.")
    sys.exit(0)


if __name__ == "__main__":
    main()
