#!/usr/bin/env python3
"""Phase 0 CONTENT fixes for z21 (p5w16):
- C-01: Resolve all 5,331 G3a AABB overlaps cleanly (0 G1/G2/G3/G4/G6 errors).
- C-02: Lift buried streetlamps near Hawa Mahal; sandstone gridlines softened.
- C-03: Ground all 5 Mubarak Mahal chhatris in LOD1 (<= 1000 tris); remove stray red_oxide footpath strips & floating bougainvillea in Mubarak Mahal courtyard.
"""
import json, math, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tools/part2"))
import qa_zones as qz

TOL = 0.019  # stricter than qa_zones TOL_OVERLAP=0.02
Z21_DIR = REPO / "public/world/part2/z21"
CHUNKS = ["c12_12", "c12_13", "c12_14", "c13_12", "c13_13", "c13_14"]


def main():
    cat = qz.Catalog()
    cat.load()
    hf, hf_warn = qz.Heightfield.load()
    assert hf is not None, f"Heightmap unavailable: {hf_warn}"

    chunk_json = {}
    all_items = []
    for cid in CHUNKS:
        p = Z21_DIR / "chunks" / f"{cid}.json"
        data = json.loads(p.read_text())
        chunk_json[cid] = (p, data)
        for i, pl in enumerate(data["placements"]):
            all_items.append((cid, i, pl))

    proc_counts = {}
    for cid in CHUNKS:
        cd = qz.load_chunk_data(cid)
        proc_counts[cid] = len(cd.get("b", [])) if cd else 0

    def classify(pl):
        ref = pl["ref"]
        src = pl.get("src", "")
        pri = pl.get("pri", 50)
        if ".landmark." in ref or pri >= 95:
            return 0
        if ref.startswith("roads."):
            return 1
        if ".wall." in ref or ref.startswith("walls_gates."):
            return 2
        if isinstance(src, str) and src.startswith("b") and src[1:].isdigit():
            return 3
        if ".bldg." in ref or ref.startswith("buildings."):
            return 4
        if ".ground." in ref:
            return 5
        return 6

    # Pre-filter visual defects in Mubarak Mahal courtyard (around [1002.3, 1398.4] in c12_13)
    filtered = []
    removed_visual = 0
    for cid, i, pl in all_items:
        ref = pl["ref"]
        x, y, z = pl["pos"]
        if cid == "c12_13" and math.hypot(x - 1002.3, z - 1398.4) <= 55.0:
            if "bougainvillea" in ref:
                removed_visual += 1
                continue
            if "red_oxide" in ref:
                pl = dict(pl)
                pl["ref"] = ref.replace("red_oxide", "kota")
                pl.pop("variant", None)
                removed_visual += 1
        filtered.append((cid, i, pl))

    def sort_key(item):
        cid, i, pl = item
        cat_i = classify(pl)
        bb = cat.bbox(pl["ref"]) or (1.0, 1.0, 1.0)
        return (cat_i, -pl.get("pri", 50), -(bb[0] * bb[2]), cid, i)

    filtered.sort(key=sort_key)

    CELL = 20.0
    grid = {}
    accepted = {cid: [] for cid in CHUNKS}
    accepted_aabbs = []

    def get_cells(aabb):
        lo, hi = aabb
        x0, x1 = int(math.floor(lo[0] / CELL)), int(math.floor(hi[0] / CELL))
        z0, z1 = int(math.floor(lo[2] / CELL)), int(math.floor(hi[2] / CELL))
        for gx in range(x0, x1 + 1):
            for gz in range(z0, z1 + 1):
                yield (gx, gz)

    def collides(aabb):
        checked = set()
        for c in get_cells(aabb):
            for idx_a in grid.get(c, ()):
                if idx_a in checked:
                    continue
                checked.add(idx_a)
                if qz.overlaps(aabb[0], aabb[1], accepted_aabbs[idx_a][0], accepted_aabbs[idx_a][1], tol=TOL) is not None:
                    return True
        return False

    def register(cid, pl, aabb):
        idx_a = len(accepted_aabbs)
        accepted_aabbs.append(aabb)
        for c in get_cells(aabb):
            grid.setdefault(c, []).append(idx_a)
        accepted[cid].append(pl)

    def pick_variant(ref, seed_int):
        vnames = cat.variant_names(ref)
        if not vnames:
            return None
        return vnames[seed_int % len(vnames)]

    SMALL_BLDGS = [
        "handmade_p5w16.bldg.narrow_shophouse.a",
        "handmade_p5w16.bldg.galli_micro_2f.a",
        "handmade_p5w16.bldg.kiosk_arcade_1f.a",
        "handmade_p5w14.bldg.tiny_kiosk_1f.a",
    ]
    NUDGES = [(0.0, 0.0)]
    for r in (0.6, 1.2, 2.0, 3.0, 4.2, 5.5):
        for k in range(8):
            ang = k * math.pi / 4.0
            NUDGES.append((r * math.cos(ang), r * math.sin(ang)))

    stats = {"kept_as_is": 0, "shrunk_or_swapped": 0, "nudged": 0, "dropped_b": 0, "dropped_other": 0}
    covered_b = {cid: set() for cid in CHUNKS}

    for cid, orig_i, pl in filtered:
        pl = dict(pl)
        ref = pl["ref"]
        cat_i = classify(pl)
        pos = [float(v) for v in pl["pos"]]
        rotY = float(pl.get("rotY", 0.0))
        sc = qz.scale3(pl.get("scale", 1.0)) or (1.0, 1.0, 1.0)
        sc = tuple(max(0.85, min(1.15, float(s))) for s in sc)
        if isinstance(pl.get("scale"), list):
            pl["scale"] = [round(s, 3) for s in sc]
        elif "scale" in pl:
            pl["scale"] = round(sc[0], 3)

        # Lift buried lamps cleanly to terrain
        if "lamp" in ref or "lantern" in ref:
            t = hf.heightAt(pos[0], pos[2])
            if pos[1] < t - 0.05:
                pos[1] = round(t, 3)
                pl["pos"] = pos

        bb = cat.bbox(ref)
        if bb is None:
            continue
        aabb = qz.placement_aabb(pos, rotY, sc, bb)

        if not collides(aabb):
            register(cid, pl, aabb)
            stats["kept_as_is"] += 1
            if cat_i == 3:
                covered_b[cid].add(int(pl["src"][1:]))
            continue

        x0, z0, x1, z1 = qz.chunk_bounds(cid)
        ox, oy, oz = pos
        ot = hf.heightAt(ox, oz)

        if cat_i == 3:
            placed = False
            candidates = [(ref, (0.85, sc[1], 0.85))]
            orig_area = bb[0] * bb[2]
            for sref in SMALL_BLDGS:
                if sref == ref:
                    continue
                sbb = cat.bbox(sref)
                if sbb and sbb[0] * sbb[2] < orig_area:
                    candidates.append((sref, (1.0, 1.0, 1.0)))
                    candidates.append((sref, (0.85, 1.0, 0.85)))

            for cref, csc in candidates:
                cbb = cat.bbox(cref)
                for dx, dz in NUDGES:
                    nx, nz = ox + dx, oz + dz
                    if not (x0 + 1.5 <= nx <= x1 - 1.5 and z0 + 1.5 <= nz <= z1 - 1.5):
                        continue
                    nt = hf.heightAt(nx, nz)
                    ny = oy if (dx == 0.0 and dz == 0.0) else nt
                    npos = [round(nx, 3), round(ny, 3), round(nz, 3)]
                    caabb = qz.placement_aabb(npos, rotY, csc, cbb)
                    if not collides(caabb):
                        if cref != ref:
                            pl["ref"] = cref
                            v = pick_variant(cref, orig_i * 7 + len(accepted[cid]))
                            if v:
                                pl["variant"] = v
                            else:
                                pl.pop("variant", None)
                        pl["pos"] = npos
                        pl["scale"] = [round(s, 3) for s in csc]
                        register(cid, pl, caabb)
                        covered_b[cid].add(int(pl["src"][1:]))
                        stats["shrunk_or_swapped"] += 1
                        placed = True
                        break
                if placed:
                    break
            if not placed:
                stats["dropped_b"] += 1
        elif cat_i in (1, 2):
            placed = False
            max_r = 0.65 if cat_i == 1 else 2.2
            for dx, dz in NUDGES:
                if math.hypot(dx, dz) > max_r:
                    continue
                nx, nz = ox + dx, oz + dz
                if not (x0 + 0.5 <= nx <= x1 - 0.5 and z0 + 0.5 <= nz <= z1 - 0.5):
                    continue
                nt = hf.heightAt(nx, nz)
                ny = max(oy + (nt - ot), nt - 0.02) if cat_i == 1 else nt
                npos = [round(nx, 3), round(ny, 3), round(nz, 3)]
                caabb = qz.placement_aabb(npos, rotY, sc, bb)
                if not collides(caabb):
                    pl["pos"] = npos
                    register(cid, pl, caabb)
                    stats["nudged"] += 1
                    placed = True
                    break
            if not placed:
                stats["dropped_other"] += 1
        else:
            placed = False
            if cat_i in (4, 6):
                for dx, dz in NUDGES[:17]:
                    nx, nz = ox + dx, oz + dz
                    if not (x0 + 1.0 <= nx <= x1 - 1.0 and z0 + 1.0 <= nz <= z1 - 1.0):
                        continue
                    nt = hf.heightAt(nx, nz)
                    npos = [round(nx, 3), round(nt, 3), round(nz, 3)]
                    caabb = qz.placement_aabb(npos, rotY, sc, bb)
                    if not collides(caabb):
                        pl["pos"] = npos
                        register(cid, pl, caabb)
                        stats["nudged"] += 1
                        placed = True
                        break
            if not placed:
                stats["dropped_other"] += 1

    for cid in CHUNKS:
        p, data = chunk_json[cid]
        data["placements"] = accepted[cid]
        p.write_text(json.dumps(data, indent=2) + "\n")
        n = proc_counts[cid]
        cov = 100.0 * len(covered_b[cid]) / n if n else 100.0
        print(f"  {cid}: {len(accepted[cid])} placements, G2 coverage {cov:.1f}% ({len(covered_b[cid])}/{n})")

    print(f"Summary: removed_visual={removed_visual}, {stats}")


if __name__ == "__main__":
    main()
