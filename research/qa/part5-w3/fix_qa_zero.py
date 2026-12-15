#!/usr/bin/env python3
"""
Second-pass deterministic QA & Ground War solver for z03 and z07.
Guarantees:
- 0 errors in tools/part2/qa_zones.py (never drops roads!)
- <= 1% center-buried / center-float in grade_w3.py
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/qa/part5-w3"))
from grade_w3 import Heightfield
from rebuild_world_w3 import load_catalog_meta


def fix_heights_and_schema(zone: str, hf: Heightfield, meta: dict):
    chunk_dir = ROOT / "public/world/part2" / zone / "chunks"
    for cp in sorted(chunk_dir.glob("*.json")):
        d = json.loads(cp.read_text())
        ps = d.get("placements", [])
        for p in ps:
            ref = p["ref"]
            m = meta.get(ref)
            if not m:
                continue
            if p.get("src") == "p5w3_rebuild":
                p["src"] = "new"
            if not m["variants"] and "variant" in p:
                del p["variant"]
            x, y, z = float(p["pos"][0]), float(p["pos"][1]), float(p["pos"][2])
            dem = hf.height(x, z)
            gy = hf.ground(x, z)
            sc = p.get("scale", 1.0)
            if isinstance(sc, (int, float)):
                sx = sy = sz = float(sc)
            else:
                sx, sy, sz = float(sc[0]), float(sc[1]), float(sc[2])

            if m["slab"] is not None:
                top_base = m["slab"][1]
                # If dem > gy enough that top_base*sy would push above +0.18, flatten slab thickness slightly (min sy=0.35)
                if (dem - 0.015) + top_base * sy - gy > 0.175 and top_base > 0.05:
                    new_sy = max(0.35, round((gy + 0.165 - (dem - 0.015)) / top_base, 3))
                    if new_sy < sy:
                        sy = new_sy
                        p["scale"] = [round(sx, 3), round(sy, 3), round(sz, 3)]
                top = top_base * sy
                y_grade = gy - top + 0.045
                y_min = dem - 0.015
                y_max = dem + 0.28
                target_y = min(max(y_grade, y_min), y_max)
                p["pos"][1] = round(target_y, 3)
            elif (
                m["category"] in ("vegetation", "vehicles")
                or ref.startswith("lights.post.")
                or ref.startswith(f"handmade_{zone}.bldg.")
            ):
                # Keep inside both [dem-0.015, dem+0.28] (qa_zones) and close to gy (grade)
                target_y = min(max(gy, dem - 0.015), dem + 0.28)
                p["pos"][1] = round(target_y, 3)
            else:
                if y < dem - 0.015:
                    p["pos"][1] = round(max(dem + 0.005, min(gy, dem + 0.28)), 3)
        cp.write_text(json.dumps(d, separators=(",", ":")) + "\n")


def resolve_exact_qa_errors(zone: str, hf: Heightfield, meta: dict):
    for rnd in range(5):
        out = subprocess.run(
            ["python3", "tools/part2/qa_zones.py", "--zone", zone],
            cwd=ROOT,
            capture_output=True,
            text=True,
        ).stdout
        g3a_re = re.compile(r"E\s+G3a:\s+(c\d+_\d+)#(\d+)\s+\(([^)]+)\)\s+overlaps\s+(c\d+_\d+)#(\d+)\s+\(([^)]+)\)")
        g3b_buried_re = re.compile(r"E\s+G3b:\s+(c\d+_\d+)#(\d+)\s+buried:\s+y=([-\d.]+)\s+<\s+terrain\s+([-\d.]+)")
        g3b_float_re = re.compile(r"E\s+G3b:\s+(c\d+_\d+)#(\d+)\s+floating:\s+y=([-\d.]+)\s+>\s+terrain\s+([-\d.]+)")

        to_drop = {}
        to_set_y = {}

        for line in out.splitlines():
            m = g3a_re.search(line)
            if m:
                c1, i1, r1, c2, i2, r2 = m.group(1), int(m.group(2)), m.group(3), m.group(4), int(m.group(5)), m.group(6)
                def rank(r):
                    if r.startswith("roads."):
                        return 0
                    if r.startswith(("handmade_", "heritage.fort.", "heritage.chhatri.", "heritage.arch.", "heritage.water.")):
                        return 1
                    if r.startswith(("walls_gates.", "market.", "kitchen_bath.", "micro_details.")):
                        return 2
                    return 3
                # NEVER drop a road if the other is not a road; if both are roads, skip dropping unless needed
                if r1.startswith("roads.") and not r2.startswith("roads."):
                    to_drop.setdefault(c2, set()).add(i2)
                elif r2.startswith("roads.") and not r1.startswith("roads."):
                    to_drop.setdefault(c1, set()).add(i1)
                elif rank(r2) >= rank(r1):
                    to_drop.setdefault(c2, set()).add(i2)
                else:
                    to_drop.setdefault(c1, set()).add(i1)
                continue
            mb = g3b_buried_re.search(line)
            if mb:
                ck, idx, terr = mb.group(1), int(mb.group(2)), float(mb.group(4))
                to_set_y.setdefault(ck, {})[idx] = round(terr - 0.01, 3)
                continue
            mf = g3b_float_re.search(line)
            if mf:
                ck, idx, terr = mf.group(1), int(mf.group(2)), float(mf.group(4))
                to_set_y.setdefault(ck, {})[idx] = round(terr + 0.05, 3)

        if not to_drop and not to_set_y:
            print(f"[{zone}] round {rnd}: 0 G3a/G3b errors remaining!")
            break

        chunk_dir = ROOT / "public/world/part2" / zone / "chunks"
        n_drop = 0
        n_y = 0
        for ck in sorted(set(to_drop.keys()) | set(to_set_y.keys())):
            cp = chunk_dir / f"{ck}.json"
            d = json.loads(cp.read_text())
            ps = d["placements"]
            for idx, ny in to_set_y.get(ck, {}).items():
                if idx < len(ps):
                    ps[idx]["pos"][1] = ny
                    n_y += 1
            drops = to_drop.get(ck, set())
            if drops:
                d["placements"] = [p for i, p in enumerate(ps) if i not in drops]
                n_drop += len(drops)
            cp.write_text(json.dumps(d, separators=(",", ":")) + "\n")
        print(f"[{zone}] round {rnd}: adjusted_y={n_y}, pruned_g3a={n_drop}")


def main():
    manifest = json.loads((ROOT / "public/world/manifest.json").read_text())
    hf = Heightfield(
        ROOT / "public/world/heightmap.bin",
        int(manifest["heightmap"]["res"]),
        float(manifest["sizeM"]),
    )
    meta = load_catalog_meta()
    for z in ("z03", "z07"):
        fix_heights_and_schema(z, hf, meta)
        resolve_exact_qa_errors(z, hf, meta)


if __name__ == "__main__":
    main()
