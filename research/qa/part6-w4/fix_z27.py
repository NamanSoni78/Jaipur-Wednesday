#!/usr/bin/env python3
"""Phase 0 CONTENT fixes for z27 (p5w22):
- C-12: Ground floating road midpoints (Fmid 3.28% -> <=0.5%) & buried road (Ball 1 -> 0)
        while preserving qa_zones G3b (y >= terrain - 0.02), G3a (0 overlaps), and G4 (>=95%);
        remove stray diagonal footpath/plinth slabs in front of Meera Hospital (c6_14) and add warm entrance lamps.
- C-13: Populate bare-earth foreground in st_07_chandpole_bazaar (c9_14) with grounded Kota paving, bazaar carts, and lamps.
"""
import json, math, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tools/part2"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import qa_zones as qz
import grade_w4 as gw

Z27_DIR = REPO / "public/world/part2/z27"


def main():
    cat = qz.Catalog()
    cat.load()
    hf, hf_warn = qz.Heightfield.load()
    assert hf is not None, f"Heightmap unavailable: {hf_warn}"
    gw_hf = gw.Heightfield(REPO)
    slabs, _ = gw.load_catalog_meta(REPO)

    chunks = sorted((Z27_DIR / "chunks").glob("c*.json"))
    fixed_float = 0
    fixed_buried = 0
    removed_stray = 0
    added = 0

    # Candidate tiny planar nudges (m) to move off 8m-mesh micro-ridge without leaving road centerline
    nudges = [(0.0, 0.0)]
    for r in (0.6, 1.2, 1.8, 2.4, 3.0, 4.0, 5.0):
        for ang in range(0, 360, 45):
            rad = math.radians(ang)
            nudges.append((round(r * math.cos(rad), 2), round(r * math.sin(rad), 2)))

    for p in chunks:
        cid = p.stem
        # Chunk bounds
        parts = cid[1:].split("_")
        cx0 = -4000.0 + int(parts[0]) * 400.0
        cz0 = -4000.0 + int(parts[1]) * 400.0
        cx1, cz1 = cx0 + 400.0, cz0 + 400.0

        data = json.loads(p.read_text())
        pls = data["placements"]
        new_pls = []

        for pl in pls:
            ref = pl["ref"]
            x, y, z = [float(v) for v in pl["pos"]]

            # C-12: Remove isolated stray diagonal kota_2x2m & kota_apron_5m in Meera Hospital foreground
            if cid == "c6_14" and -1292 <= x <= -1268 and 1762 <= z <= 1796:
                if ref in ("roads.footpath.kota_2x2m", "handmade_p5w22.plinth.kota_apron_5m"):
                    removed_stray += 1
                    continue

            new_pls.append(dict(pl))

        # Precompute AABBs for overlap checking
        aabbs = []
        for ex in new_pls:
            ebb = cat.bbox(ex["ref"])
            if ebb:
                esc = qz.scale3(ex.get("scale", 1.0)) or (1.0, 1.0, 1.0)
                aabbs.append(qz.placement_aabb(ex["pos"], float(ex.get("rotY", 0.0)), esc, ebb))
            else:
                aabbs.append(None)

        # C-12: Fix offending floating/buried road slabs safely inside both qa_zones and grade_w4
        for idx, pl in enumerate(new_pls):
            ref = pl["ref"]
            if ref not in slabs:
                continue
            x, y, z = [float(v) for v in pl["pos"]]
            rot = float(pl.get("rotY", 0.0))
            sc = gw.get_scale(pl)
            s = slabs[ref]
            sz = [s[0] * sc[0], s[1] * sc[1], s[2] * sc[2]]
            g = gw_hf.grade([x, y, z], rot, sz)
            if not (g["center"] < gw.ROAD_LOW or g["high"] < gw.ROAD_LOW or g["center"] > gw.HIGH):
                continue

            bb = cat.bbox(ref)
            solved = False
            for dx, dz in nudges:
                nx, nz = round(x + dx, 3), round(z + dz, 3)
                if not (cx0 + 6.0 <= nx <= cx1 - 6.0 and cz0 + 6.0 <= nz <= cz1 - 6.0):
                    continue
                t_qa = hf.heightAt(nx, nz)
                lo_y = t_qa - 0.015
                hi_y = t_qa + 0.29
                # Try original scale Y first, then 0.85 (legal G3c min) for floating slabs
                sy_cands = [sc[1]] if g["center"] <= gw.HIGH else [sc[1], 0.85]
                for sy in sy_cands:
                    nsc = [sc[0], sy, sc[2]]
                    nsz = [s[0] * nsc[0], s[1] * nsc[1], s[2] * nsc[2]]
                    surf = gw_hf.ground(nx, nz)
                    if g["center"] > gw.HIGH:
                        cy = max(lo_y, min(hi_y, surf - nsz[1] + 0.05))
                    else:
                        cy = max(lo_y, min(hi_y, surf - nsz[1] + 0.08))
                    ng = gw_hf.grade([nx, cy, nz], rot, nsz)
                    if ng["center"] < gw.ROAD_LOW or ng["high"] < gw.ROAD_LOW or ng["center"] > gw.HIGH:
                        continue
                    cpos = [nx, round(cy, 3), nz]
                    caabb = qz.placement_aabb(cpos, rot, tuple(nsc), bb)
                    hit = False
                    for j, eaabb in enumerate(aabbs):
                        if j == idx or eaabb is None:
                            continue
                        if qz.overlaps(caabb[0], caabb[1], eaabb[0], eaabb[1], tol=0.019) is not None:
                            hit = True
                            break
                    if not hit:
                        pl["pos"] = cpos
                        if sy != sc[1]:
                            pl["scale"] = [round(nsc[0], 3), round(nsc[1], 3), round(nsc[2], 3)]
                        aabbs[idx] = caabb
                        if g["center"] > gw.HIGH:
                            fixed_float += 1
                        else:
                            fixed_buried += 1
                        solved = True
                        break
                if solved:
                    break

        # Helper to safely append a non-colliding placement in this chunk
        def try_add(ref, x, z, rotY, why, variant=None):
            nonlocal added
            bb = cat.bbox(ref)
            if not bb:
                return False
            t = hf.heightAt(x, z)
            pos = [round(x, 3), round(t, 3), round(z, 3)]
            cand_aabb = qz.placement_aabb(pos, rotY, (1.0, 1.0, 1.0), bb)
            for eaabb in aabbs:
                if eaabb is None:
                    continue
                if qz.overlaps(cand_aabb[0], cand_aabb[1], eaabb[0], eaabb[1], tol=0.019) is not None:
                    return False
            pl = {"ref": ref, "pos": pos, "rotY": rotY, "scale": [1.0, 1.0, 1.0], "src": "new", "why": why}
            vnames = cat.variant_names(ref)
            if variant and vnames and variant in vnames:
                pl["variant"] = variant
            elif vnames:
                pl["variant"] = vnames[0]
            new_pls.append(pl)
            aabbs.append(cand_aabb)
            added += 1
            return True

        # C-12: Warm entrance lamps framing Meera Hospital porch (c6_14, east of camera [-1285, 1778])
        if cid == "c6_14":
            for lx, lz in [(-1266.0, 1773.5), (-1266.0, 1783.5), (-1258.0, 1775.0), (-1258.0, 1782.0)]:
                try_add("lights.post.heritage.globe.single.a", lx, lz, 90.0,
                        "P6W4 C-12: warm hospital entrance lamp")

        # C-13: Grounded bazaar street life in st_07_chandpole_bazaar foreground (c9_14, south of [-247.1, 1767.1])
        if cid == "c9_14":
            for tx, tz, rot in [
                (-247.5, 1776.5, 0.0), (-247.5, 1782.0, 0.0), (-247.5, 1787.5, 0.0),
                (-242.5, 1776.5, 0.0), (-242.5, 1782.0, 0.0), (-252.5, 1776.5, 0.0),
            ]:
                try_add("roads.footpath.kota_2x5m", tx, tz, rot,
                        "P6W4 C-13: grounded bazaar plaza paving")
            try_add("market.cart.thela.fruit.a", -249.8, 1775.0, 90.0, "P6W4 C-13: bazaar fruit cart")
            try_add("market.cart.chai.tapri.a", -244.5, 1779.5, 270.0, "P6W4 C-13: bazaar chai stall")
            try_add("lights.post.sodium.bazaar.a", -250.5, 1782.5, 90.0, "P6W4 C-13: bazaar streetlamp")
            try_add("vegetation.planter.sandstone_trough", -244.5, 1774.2, 0.0, "P6W4 C-13: sandstone planter")

        data["placements"] = new_pls
        p.write_text(json.dumps(data, indent=2) + "\n")

    print(f"z27 fixed: float_roads={fixed_float}, buried_roads={fixed_buried}, removed_stray={removed_stray}, added={added}")


if __name__ == "__main__":
    main()
