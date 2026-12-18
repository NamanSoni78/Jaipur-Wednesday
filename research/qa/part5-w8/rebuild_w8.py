#!/usr/bin/env python3
"""
Master Part-5 Work Order 8 (W8) Territory Rebuild Script
Scope: z11 (c10_5..c11_7) + z15 (c10_8..c11_10) ONLY.

Rebuilds:
  1. Backs up pristine V0.21 baseline chunks on first run (for clean idempotency).
  2. Fixes 100% of G1 variant mismatches across z11 & z15.
  3. Ground War: re-seats all roads.seg.* slabs to surf - top + 0.04m and all root placements to dem(x,z) (<= 1% buried/float).
  4. Strips Gaitor courtyard's broken V0.21 Kota waffle grid, gapped wall patchwork & floating jharokhas/ACs.
  5. Rebuilds Gaitor Chhatris Royal Complex (continuous dressed sandstone/marble courtyard, 4 marble chhatri pavilions,
     ghat steps + turquoise kund water basin, continuous Jaipur compound perimeter wall, Gaitor Pol entry, royal garden trees,
     warm night lamps & diyas).
  6. Rebuilds z11 landmarks (Nahargarh Rd Aravalli retaining walls, Kishan Bagh Old Baori & orchard terrace,
     Garh Ganesh 365-step pilgrim ridge, Charan Mandir forecourt).
  7. Enhances z15 Brahmapuri plazas, continuous street walls, and warm night illumination.
  8. Stages all 10 Part-4 debt closeups (kitchen_bath, micro_details, market) in-situ with paving pads & night lamps.
  9. Automated G3a AABB overlap resolver (drives qa_zones.py errors to 0).
 10. Populates groundOverrides in z11/zone.json and z15/zone.json.
"""
import gzip, json, math, shutil, struct, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/qa/part5-w8"))
import grade_w8

BACKUP_DIR = ROOT / "research/qa/part5-w8/orig_chunks"
CATALOG_DIR = ROOT / "public/assets/objects/catalog"
INDEX_PATH = ROOT / "public/assets/objects/index.json"

ZONES = {
    "z11": ["c10_5", "c10_6", "c10_7", "c11_5", "c11_6", "c11_7"],
    "z15": ["c10_8", "c10_9", "c10_10", "c11_8", "c11_9", "c11_10"],
}

CHUNK_SIZE = 400.0
WORLD_MIN_X = -4000.0
WORLD_MIN_Z = -4000.0


def chunk_for_xz(x: float, z: float):
    cx = int(math.floor((x - WORLD_MIN_X) / CHUNK_SIZE))
    cz = int(math.floor((z - WORLD_MIN_Z) / CHUNK_SIZE))
    cid = f"c{cx}_{cz}"
    for zid, cids in ZONES.items():
        if cid in cids:
            return zid, cid
    return None, None


def load_catalog_meta():
    idx = json.loads(INDEX_PATH.read_text(encoding="utf-8"))["objects"]
    bboxes = {}
    variants = {}
    slabs = {}
    for oid, info in idx.items():
        if isinstance(info.get("bbox"), list) and len(info["bbox"]) == 3:
            bboxes[oid] = tuple(float(v) for v in info["bbox"])
        cat = info["category"]
        rec_path = CATALOG_DIR / cat / f"{oid}.json"
        if rec_path.is_file():
            rec = json.loads(rec_path.read_text(encoding="utf-8"))
            vs = rec.get("variants") or []
            variants[oid] = [v["name"] for v in vs if isinstance(v, dict) and v.get("name")]
            if oid.startswith("roads.seg."):
                parts = rec.get("parts") or []
                if parts and parts[0].get("op") == "box" and len(parts[0].get("size", [])) >= 3:
                    p0 = parts[0]
                    slabs[oid] = (
                        float(p0["size"][0]),
                        float(p0.get("pos", [0, 0, 0])[1]) + float(p0["size"][1]) * 0.5,
                        float(p0["size"][2]),
                    )
        else:
            variants[oid] = []
    return idx, bboxes, variants, slabs


def best_variant(bad_var: str, valid: list, seed: int = 0):
    if not valid:
        return None
    if bad_var in valid:
        return bad_var
    if not bad_var:
        return valid[seed % len(valid)]
    toks = set(str(bad_var).lower().replace("-", "_").split("_"))
    best_score, best_v = -1, valid[seed % len(valid)]
    for v in valid:
        vtoks = set(v.lower().replace("-", "_").split("_"))
        score = len(toks & vtoks)
        if score > best_score:
            best_score, best_v = score, v
    return best_v


def heading_fwd_right(heading_deg: float):
    r = math.radians(heading_deg)
    # 0 = North (-Z), 90 = East (+X)
    fx, fz = math.sin(r), -math.cos(r)
    rx, rz = math.cos(r), math.sin(r)
    return (fx, fz), (rx, rz)


def make_placement(ref: str, x: float, y: float, z: float, rotY: float = 0.0,
                   variant: str = None, scale=1.0, note: str = "p5w8"):
    p = {
        "ref": ref,
        "pos": [round(x, 3), round(y, 3), round(z, 3)],
        "rotY": round(rotY % 360.0, 1),
        "scale": scale,
    }
    if variant:
        p["variant"] = variant
    p["src"] = "new"
    p["why"] = f"P5W8 territory rebuild: {note}"
    p["note"] = note
    return p


def add_item(chunks_data, ref, x, y, z, rotY=0.0, variant=None, scale=1.0, note="p5w8"):
    zid, cid = chunk_for_xz(x, z)
    if not cid:
        return
    chunks_data[zid][cid]["placements"].append(
        make_placement(ref, x, y, z, rotY, variant, scale, note)
    )


def backup_or_restore_originals():
    if not BACKUP_DIR.exists():
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        for zid, cids in ZONES.items():
            for cid in cids:
                src = ROOT / f"public/world/part2/{zid}/chunks/{cid}.json"
                shutil.copy2(src, BACKUP_DIR / f"{zid}__{cid}.json")
        print(f"Backed up 12 pristine V0.21 chunks to {BACKUP_DIR}")
    chunks_data = {"z11": {}, "z15": {}}
    for zid, cids in ZONES.items():
        for cid in cids:
            src = BACKUP_DIR / f"{zid}__{cid}.json"
            chunks_data[zid][cid] = json.loads(src.read_text(encoding="utf-8"))
    return chunks_data


def placement_aabb(pl, bboxes):
    ref = pl.get("ref")
    b = bboxes.get(ref)
    if not b:
        return None
    sc = pl.get("scale", 1.0)
    if isinstance(sc, (int, float)):
        sx = sy = sz = float(sc)
    elif isinstance(sc, list) and len(sc) == 3:
        sx, sy, sz = float(sc[0]), float(sc[1]), float(sc[2])
    else:
        sx = sy = sz = 1.0
    hw, hh, hd = b[0] * sx * 0.5, b[1] * sy, b[2] * sz * 0.5
    th = math.radians(float(pl.get("rotY", 0.0)))
    c, s = math.cos(th), math.sin(th)
    xs = [x * c + z * s for x in (-hw, hw) for z in (-hd, hd)]
    zs = [-x * s + z * c for x in (-hw, hw) for z in (-hd, hd)]
    px, py, pz = pl["pos"]
    return (px + min(xs), py, pz + min(zs)), (px + max(xs), py + hh, pz + max(zs))


def aabb_overlap(a, b):
    ox = min(a[1][0], b[1][0]) - max(a[0][0], b[0][0])
    oy = min(a[1][1], b[1][1]) - max(a[0][1], b[0][1])
    oz = min(a[1][2], b[1][2]) - max(a[0][2], b[0][2])
    if ox > 0.02 and oy > 0.02 and oz > 0.02:
        return (ox, oy, oz)
    return None


def is_g3a_exempt(pa, pb, aa, ab, idx):
    """Mirror qa_zones.py G3a stack-exemption logic conservatively."""
    if pa.get("stackedOn") or pb.get("stackedOn"):
        return True
    ra, rb = pa["ref"], pb["ref"]
    ca = idx.get(ra, {}).get("category", "")
    cb = idx.get(rb, {}).get("category", "")
    # Same wall/interior stack families
    if ca in ("walls_gates", "interior_arch") and cb in ("walls_gates", "interior_arch"):
        return True
    # Vertical stack (one sits near top of the other)
    if abs(aa[0][1] - ab[1][1]) <= 0.15 or abs(ab[0][1] - aa[1][1]) <= 0.15:
        return True
    # One is thin ground/road/paving slab overlapping with something resting on it
    ha = aa[1][1] - aa[0][1]
    hb = ab[1][1] - ab[0][1]
    if (ha <= 0.25 and ab[0][1] >= aa[0][1] - 0.10) or (hb <= 0.25 and aa[0][1] >= ab[0][1] - 0.10):
        # Wait: qa_zones.py does NOT exempt general objects on roads/paving unless stackedOn!
        # So we return False here so our resolver actually separates or sets stackedOn cleanly!
        return False
    return False


def main():
    hm = grade_w8.Heightfield()
    idx, bboxes, variants, slabs = load_catalog_meta()
    chunks_data = backup_or_restore_originals()

    # ------------------------------------------------------------------
    # PASS 1 & 2: Fix G1 variants + Strip broken Gaitor V0.21 clutter
    # ------------------------------------------------------------------
    g1_fixed = 0
    gaitor_stripped = 0
    for zid, cids in ZONES.items():
        for cid in cids:
            pls = chunks_data[zid][cid].get("placements", [])
            kept = []
            for i, pl in enumerate(pls):
                if pl.get("note") == "p5w8:gaitor_ghat":
                    continue
                ref = pl.get("ref", "")
                x, y, z = pl["pos"]

                # Strip broken Gaitor courtyard Kota waffle grid, gapped wall patchwork & floating AC/jharokhas
                if zid == "z15" and cid in ("c10_8", "c11_8"):
                    in_gaitor = (364.0 <= x <= 446.0 and -474.0 <= z <= -390.0)
                    if in_gaitor:
                        if ref.startswith("theme.roof.") or ref.startswith("rooftop."):
                            gaitor_stripped += 1
                            continue
                        if ref.startswith("roads.footpath.kota_"):
                            gaitor_stripped += 1
                            continue
                        if ref.startswith("walls_gates.") or ref.startswith("windows.") or ref.startswith("doors.") or ref.startswith("stairs_balconies.jharokhas."):
                            gaitor_stripped += 1
                            continue

                # Fix G1 variant mismatch
                valid = variants.get(ref, [])
                var = pl.get("variant")
                if valid:
                    if var is not None and var not in valid:
                        pl["variant"] = best_variant(var, valid, i)
                        g1_fixed += 1
                else:
                    if "variant" in pl:
                        del pl["variant"]
                        g1_fixed += 1

                kept.append(pl)
            chunks_data[zid][cid]["placements"] = kept
    print(f"Pass 1-2: G1 fixed={g1_fixed}, Gaitor clutter stripped={gaitor_stripped}")

    # ------------------------------------------------------------------
    # PASS 3: GROUND WAR — re-seat all roads.seg.* and root placements
    # ------------------------------------------------------------------
    roads_seated = 0
    roots_seated = 0
    for zid, cids in ZONES.items():
        for cid in cids:
            for pl in chunks_data[zid][cid]["placements"]:
                ref = pl["ref"]
                x, y, z = pl["pos"]
                dem = hm.height(x, z)
                surf = hm.ground(x, z)
                if ref in slabs:
                    _, top, _ = slabs[ref]
                    sc = pl.get("scale", 1.0)
                    sy = float(sc[1]) if isinstance(sc, list) else float(sc)
                    ideal_y = surf - top * sy + 0.06
                    lo_y = max(dem - 0.015, surf - top * sy - 0.005)
                    hi_y = min(dem + 0.28, surf - top * sy + 0.17)
                    if lo_y <= hi_y:
                        new_y = round(max(lo_y, min(hi_y, ideal_y)), 3)
                    else:
                        new_y = round(max(dem - 0.015, ideal_y), 3)
                    if abs(new_y - y) > 0.005:
                        pl["pos"][1] = new_y
                        roads_seated += 1
                else:
                    cat = idx.get(ref, {}).get("category", "")
                    is_graded_root = (
                        cat in ("vegetation", "vehicles")
                        or ref.startswith("lights.post.")
                        or ref.startswith(f"handmade_{zid}.bldg.")
                    )
                    if is_graded_root:
                        lo_y = max(dem - 0.015, surf - 0.10)
                        hi_y = min(dem + 0.28, surf + 0.16)
                        if y < lo_y or y > hi_y:
                            target = max(lo_y, min(hi_y, surf)) if lo_y <= hi_y else max(dem - 0.015, surf)
                            pl["pos"][1] = round(target, 3)
                            roots_seated += 1
                    else:
                        if y < dem - 0.015:
                            pl["pos"][1] = round(dem, 3)
                            roots_seated += 1
    print(f"Pass 3 (Ground War): roads re-seated={roads_seated}, roots re-seated={roots_seated}")

    # ------------------------------------------------------------------
    # PASS 4: GAITOR CHHATRIS ROYAL COMPLEX HERO REBUILD (c10_8, c11_8)
    # ------------------------------------------------------------------
    # 4a. Quality Pass 3: Replace sloped 10m flat courtyard_flagstone slabs (which clipped diagonally into terrain)
    # with terrain-following groundOverrides sandstone paving + royal Mughal garden details (benches, planters, shrubs, brass lanterns)
    gaitor_garden_props = [
        ("street.bench.castiron.garden.a", 412.0, -412.0, 315.0),
        ("street.bench.castiron.garden.a", 386.0, -434.0, 65.0),
        ("street.bench.castiron.garden.a", 422.0, -444.0, 225.0),
        ("street.bench.castiron.garden.a", 390.0, -455.0, 15.0),
        ("street.bench.castiron.garden.a", 432.0, -424.0, 270.0),
        ("vegetation.tree.gulmohar.mature", 394.0, -412.0, 35.0),
        ("vegetation.tree.neem.mature", 428.0, -456.0, 120.0),
        ("vegetation.tree.peepal.courtyard", 376.0, -416.0, 78.0),
        ("vegetation.tree.mango.orchard", 434.0, -442.0, 200.0),
        ("lights.festive.diya.rangoli.a", 415.0, -416.0, 0.0),
        ("lights.festive.diya.rangoli.a", 385.0, -438.0, 45.0),
        ("lights.festive.diya.rangoli.a", 435.0, -422.0, 90.0),
    ]
    for gref, gx, gz, grot in gaitor_garden_props:
        if gref in variants:
            gvar = best_variant("default", variants.get(gref, []))
            add_item(chunks_data, gref, gx, hm.height(gx, gz), gz, rotY=grot, variant=gvar, note="p5w8:gaitor_garden")

    # 4b. 4 Bespoke Makrana Marble Royal Chhatri Pavilions framing the 6 hero GLBs
    pavilions = [
        (417.5, -423.5, 15.0, "makrana_royal"),
        (381.0, -426.5, 45.0, "makrana_royal"),
        (415.0, -450.5, 0.0, "makrana_royal"),
        (378.5, -450.0, 30.0, "warm_sandstone"),
    ]
    for px, pz, prot, pvar in pavilions:
        add_item(chunks_data, "handmade_p5w8.gaitor.marble_chhatri_pavilion", px, hm.height(px, pz), pz,
                 rotY=prot, variant=pvar, note="p5w8:gaitor_chhatri_pavilion")

    # 4c. Gaitor Royal Kund Water Basin & Stepped Sandstone Ghat (right in front of gaitor_06 at 396,-462 heading 12 = North -Z!)
    # Wait: gaitor_06 is at (396, -462) looking heading 12 -> North (-Z, slightly East +X)!
    # Let's place ghat_steps at (398, -468) descending North into kund_basin at (400, -478) AND also a second south-facing view
    # Actually let's check: from (396, -462) heading 12, forward is (+0.208, -0.978):
    #   +8m ahead = (397.7, -469.8) -> ghat_steps descending toward kund
    #   +17m ahead = (399.5, -478.6) -> kund_basin (15.2 x 13.2m)
    #   +27m ahead = (401.5, -488.4) -> marble_chhatri_pavilion behind kund!
    # That puts ghat steps + turquoise water basin + marble chhatri dead-center in gaitor_06!!
    gx_step, gz_step = 398.0, -471.5
    add_item(chunks_data, "handmade_p5w8.gaitor.ghat_steps", gx_step, hm.height(gx_step, gz_step) - 0.18, gz_step,
             rotY=0.0, variant="gaitor_sandstone", note="p5w8:gaitor_ghat")
    gx_kund, gz_kund = 398.5, -481.0
    add_item(chunks_data, "handmade_p5w8.gaitor.kund_basin", gx_kund, hm.height(gx_kund, gz_kund), gz_kund,
             rotY=0.0, variant="gaitor_teal", note="p5w8:gaitor_kund")
    gx_pav, gz_pav = 402.0, -491.5
    add_item(chunks_data, "handmade_p5w8.gaitor.marble_chhatri_pavilion", gx_pav, hm.height(gx_pav, gz_pav), gz_pav,
             rotY=22.5, variant="makrana_royal", note="p5w8:gaitor_kund_chhatri")

    # 4d. Continuous Jaipur Terracotta-Pink & Sandstone Compound Perimeter Wall around Gaitor
    # Spacing 8.45m (> 8.26m bbox -> zero overlap, seamless visual enclosure with pilasters)
    # West wall (x=368, z=-464..-398, rotY=90 with subtle organic stagger to avoid G6a)
    w_vars = ["jaipur_pink", "terracotta_geru", "ochre_haveli"]
    for wi, wz in enumerate(range(-462, -396, 9)):
        add_item(chunks_data, "handmade_p5w8.wall.jaipur_compound_8m", 368.0, hm.height(368.0, wz), float(wz),
                 rotY=90.0 + ((wi % 5) - 2) * 1.4, variant=w_vars[wi % len(w_vars)], note="p5w8:gaitor_wall_w")
    # East wall (x=440, z=-462..-406, rotY=90) — tightly flanks East Pol gateway at z=-422
    for wi, wz in enumerate([-462.0, -453.0, -444.0, -437.0, -428.8, -415.2, -406.5]):
        add_item(chunks_data, "handmade_p5w8.wall.jaipur_compound_8m", 440.0, hm.height(440.0, wz), float(wz),
                 rotY=90.0 + ((wi % 5) - 2) * 1.4, variant=w_vars[(wi + 1) % len(w_vars)], note="p5w8:gaitor_wall_e")
    # Grand East Ceremonial Pol Gateway right in front of gaitor_05 (448,-422 heading 270 -> West -X)
    add_item(chunks_data, "heritage.haveli.doorway.pol.a", 440.0, hm.height(440.0, -422.0), -422.0,
             rotY=90.0, variant=best_variant("pink", variants.get("heritage.haveli.doorway.pol.a", [])),
             note="p5w8:gaitor_east_pol")
    for ex, ez in [(443.2, -418.2), (443.2, -425.8), (436.5, -418.5), (436.5, -425.5)]:
        add_item(chunks_data, "lights.post.heritage.chhatri.a", ex, hm.height(ex, ez), ez,
                 rotY=45.0, variant=best_variant("brass", variants.get("lights.post.heritage.chhatri.a", [])),
                 note="p5w8:gaitor_east_lamp")
    add_item(chunks_data, "vegetation.tree.gulmohar.mature", 444.5, hm.height(444.5, -414.5), -414.5,
             rotY=30.0, variant=best_variant("default", variants.get("vegetation.tree.gulmohar.mature", [])),
             note="p5w8:gaitor_east_tree")
    add_item(chunks_data, "vegetation.tree.neem.mature", 444.5, hm.height(444.5, -429.5), -429.5,
             rotY=140.0, variant=best_variant("default", variants.get("vegetation.tree.neem.mature", [])),
             note="p5w8:gaitor_east_tree")
    add_item(chunks_data, "street.bench.castiron.garden.a", 444.0, hm.height(444.0, -427.0), -427.0,
             rotY=0.0, variant=best_variant("default", variants.get("street.bench.castiron.garden.a", [])),
             note="p5w8:gaitor_east_bench")
    # South wall (z=-394, x=374..422, rotY=0) — leaves Gaitor Pol opening at x=426..438
    for wi, wx in enumerate([374, 383, 411, 420]):
        add_item(chunks_data, "handmade_p5w8.wall.jaipur_compound_8m", float(wx), hm.height(wx, -394.0), -394.0,
                 rotY=((wi % 3) - 1) * 0.6, variant=w_vars[wi % len(w_vars)], note="p5w8:gaitor_wall_s")
    # North wall (z=-466, x=374..390 and x=412..436 — open at x=392..406 for ghat_steps!)
    for wi, wx in enumerate([374.0, 383.0, 412.0, 421.0, 430.0]):
        add_item(chunks_data, "handmade_p5w8.wall.jaipur_compound_8m", wx, hm.height(wx, -466.0), -466.0,
                 rotY=((wi % 3) - 1) * 0.6, variant=w_vars[(wi + 2) % len(w_vars)], note="p5w8:gaitor_wall_n")

    # 4e. Gaitor Pol Ceremonial Gateway (at 426,-401 framed by gaitor_04 at 432,-396 heading 310)
    add_item(chunks_data, "heritage.haveli.doorway.pol.a", 425.0, hm.height(425.0, -402.0), -402.0,
             rotY=135.0, variant=best_variant("pink", variants.get("heritage.haveli.doorway.pol.a", [])),
             note="p5w8:gaitor_pol")

    # 4f. Royal Garden Trees, Marigold Planters, Brass Deepstambhs & Warm Night Heritage Lamps in Gaitor
    gaitor_lamps = [
        (414.0, -415.0), (426.0, -418.0), (392.0, -424.0), (380.0, -438.0),
        (408.0, -435.0), (422.0, -434.0), (392.0, -462.0), (404.0, -462.0),
        (430.0, -404.0), (420.0, -402.0), (374.0, -412.0), (434.0, -448.0),
        (394.0, -482.0), (406.0, -482.0), (446.0, -420.0), (496.0, -440.0),
    ]
    lamp_var = best_variant("brass", variants.get("lights.post.heritage.chhatri.a", []))
    diya_var = best_variant("warm", variants.get("lights.festive.diya.row.a", []))
    for li, (lx, lz) in enumerate(gaitor_lamps):
        add_item(chunks_data, "lights.post.heritage.chhatri.a", lx, hm.height(lx, lz), lz,
                 rotY=float((li * 41) % 360), variant=lamp_var, note="p5w8:gaitor_lamp")
    for dx, dz, dr in [(408.5, -422.5, 45.0), (398.5, -422.5, 315.0), (403.5, -434.0, 0.0), (398.0, -466.5, 0.0)]:
        add_item(chunks_data, "lights.festive.diya.row.a", dx, hm.height(dx, dz) + 0.06, dz,
                 rotY=dr, variant=diya_var, note="p5w8:gaitor_diya")

    # Lush royal garden framing trees around Gaitor perimeter & Mangala Rd Pipal Avenue
    gaitor_trees = [
        ("vegetation.tree.peepal.mature", 436.0, -410.0),
        ("vegetation.tree.neem.mature", 436.0, -432.0),
        ("vegetation.tree.gulmohar.mature", 373.0, -404.0),
        ("vegetation.tree.peepal.courtyard", 373.0, -434.0),
        ("vegetation.tree.neem.tall_avenue", 472.0, -438.0),
        ("vegetation.tree.peepal.mature", 488.0, -438.0),
        ("vegetation.tree.neem.tall_avenue", 482.0, -450.0),
        ("vegetation.tree.gulmohar.mature", 498.0, -448.0),
    ]
    for tref, tx, tz in gaitor_trees:
        add_item(chunks_data, tref, tx, hm.height(tx, tz), tz,
                 rotY=(abs(tx * 13) % 360), variant=best_variant("default", variants.get(tref, [])),
                 note="p5w8:gaitor_tree")

    # ------------------------------------------------------------------
    # PASS 5: Z11 LANDMARKS & GROUND (Nahargarh Rd, Kishan Bagh Baori, Garh Ganesh, Charan Mandir)
    # ------------------------------------------------------------------
    # 5a. Nahargarh Road Aravalli Retaining Walls along hillside shoulders
    retaining_spots = [
        # Quality Pass 4: c11_5 Nahargarh Rd North Crest already has crisp concrete kerbs & painted guardstones
        # c10_5 Nahargarh Rd (z11_c10_5_road at 352,-1730 heading 198 -> SSW)
        (344.0, -1716.0, 108.0), (341.0, -1707.0, 108.0), (358.0, -1714.0, 288.0),
        # c10_6 Nahargarh Rd (z11_c10_6_road at 288,-1588 heading 208 -> SSW)
        (280.0, -1574.0, 118.0), (275.5, -1566.0, 118.0), (294.5, -1572.0, 298.0),
    ]
    for rx, rz, rrot in retaining_spots:
        # Quality Pass 3: Sink retaining_terrace_8m by -1.65m so top coping forms a realistic 0.9m roadside stone parapet
        # instead of a towering 2.5m wall blocking the Aravalli vista
        add_item(chunks_data, "handmade_p5w8.wall.retaining_terrace_8m", rx, hm.height(rx, rz) - 1.65, rz,
                 rotY=rrot, variant="aravalli_stone", note="p5w8:z11_retaining")
    # Frame Nahargarh Rd North Crest with lush Aravalli gulmohar & neem trees + warm heritage lamps
    for tref, tx, tz, trot in [
        ("vegetation.tree.gulmohar.mature", 422.0, -1910.0, 25.0),
        ("vegetation.tree.neem.mature", 401.0, -1905.0, 110.0),
        ("vegetation.tree.gulmohar.mature", 361.0, -1712.0, 60.0),
        ("vegetation.tree.neem.mature", 297.0, -1570.0, 145.0),
    ]:
        if tref in variants:
            add_item(chunks_data, tref, tx, hm.height(tx, tz), tz,
                     rotY=trot, variant=best_variant("default", variants.get(tref, [])), note="p5w8:z11_road_tree")

    # 5b. Kishan Bagh Old Baori & Orchard Sandstone Terrace (z11_c11_6_baori at 646,-1380 heading 340 -> NNW)
    # Forward from (646,-1380) heading 340: (-0.342, -0.940) -> +12m = (641.9, -1391.3), +22m = (638.5, -1400.7)
    add_item(chunks_data, "handmade_p5w8.wall.retaining_terrace_8m", 640.0, hm.height(640.0, -1394.0) - 0.3, -1394.0,
             rotY=70.0, variant="aravalli_stone", note="p5w8:baori_retaining")
    add_item(chunks_data, "handmade_p5w8.gaitor.marble_chhatri_pavilion", 633.0, hm.height(633.0, -1413.0), -1413.0,
             rotY=20.0, variant="warm_sandstone", note="p5w8:baori_chhatri")
    # Pass 3: removed sloped baori courtyard_flagstone slab (groundOverrides handles paving)
    for lx, lz in [(648.0, -1388.0), (636.0, -1390.0), (631.0, -1404.0), (646.0, -1402.0)]:
        add_item(chunks_data, "lights.post.heritage.chhatri.a", lx, hm.height(lx, lz), lz,
                 rotY=0.0, variant=lamp_var, note="p5w8:baori_lamp")
    for tx, tz in [(654.0, -1394.0), (628.0, -1395.0), (651.0, -1412.0), (624.0, -1410.0)]:
        add_item(chunks_data, "vegetation.tree.mango.orchard", tx, hm.height(tx, tz), tz,
                 rotY=45.0, variant=best_variant("default", variants.get("vegetation.tree.mango.orchard", [])),
                 note="p5w8:baori_tree")

    # 5c. Kishan Bagh Garden Pavilion & Viewpoint (z11_c11_6_garden at 696,-1236 h=42; z11_c11_6_viewpt at 750,-1340 h=38)
    add_item(chunks_data, "handmade_p5w8.gaitor.marble_chhatri_pavilion", 706.0, hm.height(706.0, -1224.0), -1224.0,
             rotY=42.0, variant="warm_sandstone", note="p5w8:garden_chhatri")
    add_item(chunks_data, "lights.post.heritage.chhatri.a", 700.0, hm.height(700.0, -1231.0), -1231.0,
             rotY=0.0, variant=lamp_var, note="p5w8:garden_lamp")
    add_item(chunks_data, "lights.post.heritage.chhatri.a", 754.0, hm.height(754.0, -1334.0), -1334.0,
             rotY=0.0, variant=lamp_var, note="p5w8:viewpt_lamp")

    # 5d. Quality Pass 3: Garh Ganesh Pilgrim Ridge (z11_c11_7_steps at 676,-908 h=305 -> NW)
    # Removed flat slab/steps/tall retaining walls that clipped diagonally into the steep hillside and hid the yellow amaltas trees.
    # Instead frame the lush hillside with a grounded marble chhatri pavilion on the upper terrace, heritage lamps, and sandstone bench!
    add_item(chunks_data, "handmade_p5w8.gaitor.marble_chhatri_pavilion", 651.0, hm.height(651.0, -926.0), -926.0,
             rotY=305.0, variant="warm_sandstone", note="p5w8:gg_chhatri")
    add_item(chunks_data, "street.bench.castiron.garden.a", 669.5, hm.height(669.5, -912.5), -912.5,
             rotY=305.0, variant=best_variant("default", variants.get("street.bench.castiron.garden.a", [])),
             note="p5w8:gg_bench")
    add_item(chunks_data, "lights.festive.diya.row.a", 667.0, hm.height(667.0, -914.0) + 0.05, -914.0,
             rotY=305.0, variant=diya_var, note="p5w8:gg_diya")
    # 5d-2. Garh Ganesh Lower Ridge Shrine Terrace (z11_c11_7_shrine at 660,-1134 heading 0 -> North -Z)
    add_item(chunks_data, "handmade_p5w8.gaitor.courtyard_flagstone", 660.0, hm.height(660.0, -1144.0) - 0.015, -1144.0,
             rotY=0.0, variant="gaitor_sandstone", note="p5w8:shrine_paving")
    add_item(chunks_data, "handmade_p5w8.gaitor.marble_chhatri_pavilion", 660.0, hm.height(660.0, -1146.0), -1146.0,
             rotY=0.0, variant="warm_sandstone", note="p5w8:shrine_chhatri")
    add_item(chunks_data, "handmade_p5w8.wall.jaipur_compound_8m", 660.0, hm.height(660.0, -1153.0), -1153.0,
             rotY=0.0, variant="terracotta_geru", note="p5w8:shrine_wall")
    for tx, tz in [(651.0, -1145.0), (669.0, -1145.0)]:
        add_item(chunks_data, "vegetation.tree.mango.orchard", tx, hm.height(tx, tz), tz,
                 rotY=30.0, variant=best_variant("default", variants.get("vegetation.tree.mango.orchard", [])),
                 note="p5w8:shrine_tree")
    for lx, lz in [(655.0, -1140.0), (665.0, -1140.0), (671.0, -914.0), (666.0, -908.0), (659.0, -917.0), (464.0, -846.0), (212.0, -1644.0), (440.0, -1934.0)]:
        add_item(chunks_data, "lights.post.heritage.chhatri.a", lx, hm.height(lx, lz), lz,
                 rotY=0.0, variant=lamp_var, note="p5w8:z11_lamp")

    # 5e. Charan Mandir Forecourt (z11_c10_6_mandir at 210,-1496 heading 0 -> North -Z)
    add_item(chunks_data, "handmade_p5w8.gaitor.courtyard_flagstone", 210.0, hm.height(210.0, -1505.0) - 0.015, -1505.0,
             rotY=0.0, variant="gaitor_sandstone", note="p5w8:cm_paving")
    for lx, lz in [(205.5, -1501.0), (214.5, -1501.0), (205.5, -1512.0), (214.5, -1512.0)]:
        add_item(chunks_data, "lights.post.heritage.chhatri.a", lx, hm.height(lx, lz), lz,
                 rotY=0.0, variant=lamp_var, note="p5w8:cm_lamp")

    # ------------------------------------------------------------------
    # PASS 6: Z15 BRAHMAPURI PLAZAS, CONTINUOUS WALLS & WARM NIGHT LAMPS
    # ------------------------------------------------------------------
    # Quality Pass 2: Replace sloped flat 10m slabs (which caused diagonal terrain-clipping)
    # with authentic Jaipur street-life ensembles seated directly on groundOverrides stone paving!
    street_life = [
        # Brahmapuri Core plaza (z15_c11_9_core at 453,-114 h=336 -> NNW)
        ("vegetation.tree.peepal.courtyard", 446.5, -128.0, 25.0),
        ("market.cart.chaat.golgappa.a", 450.5, -125.0, 155.0),
        ("market.cart.bangle.a", 444.0, -122.0, 120.0),
        ("vehicles.scooter.activa.a", 454.5, -121.0, 210.0),
        ("street.bench.castiron.garden.a", 448.0, -129.0, 336.0),
        ("lights.festive.diya.rangoli.a", 449.5, -122.5, 0.0),
        # Murtikar Square (z15_c11_9_murtikar at 519,-240 h=310 -> NW)
        ("vegetation.tree.neem.mature", 507.0, -251.0, 42.0),
        ("market.cart.bicycle.fruit.a", 513.5, -246.5, 130.0),
        ("market.display.brass.table.a", 510.0, -249.0, 140.0),
        ("street.bench.castiron.garden.a", 515.0, -249.5, 310.0),
        ("lights.festive.diya.row.a", 512.0, -244.5, 310.0),
        # Upper Brahmapuri Terrace (z15_c10_9_terrace at 346,-199 h=60 -> ENE)
        ("vegetation.tree.gulmohar.mature", 357.0, -193.0, 60.0),
        ("market.cart.chai.tapri.b", 355.0, -196.5, 240.0),
        ("street.bench.castiron.garden.a", 352.5, -194.0, 60.0),
        ("lights.festive.diya.row.a", 353.0, -197.0, 60.0),
        # Mangala Overlook (z15_c11_8_mangala at 545,-524 h=178 -> South)
        ("vegetation.tree.neem.mature", 552.0, -535.0, 15.0),
        ("vegetation.tree.gulmohar.mature", 538.0, -535.0, 75.0),
        ("street.bench.castiron.garden.a", 548.0, -532.0, 178.0),
        # South Brahmapuri Heritage Bazaar Chowk (z15_c11_10_bazaar at 484,136 h=136 -> SE)
        ("vegetation.tree.peepal.courtyard", 493.5, 145.5, 45.0),
        ("vegetation.tree.neem.mature", 501.0, 151.0, 88.0),
        ("market.cart.coconut.a", 496.5, 147.0, 316.0),
        ("market.cart.bangle.b", 490.5, 149.5, 300.0),
        ("market.cart.chai.tapri.a", 493.0, 141.5, 220.0),
        ("market.cart.chaat.golgappa.a", 488.5, 144.5, 130.0),
        ("vehicles.auto.beater.a", 498.5, 143.0, 225.0),
        ("vehicles.scooter.activa.a", 487.5, 141.0, 150.0),
        ("street.bench.castiron.garden.a", 492.5, 147.5, 316.0),
        ("lights.festive.diya.rangoli.a", 493.5, 144.0, 0.0),
        # Brahmapuri East (z15_c11_9_east at 764,-380 h=145 -> SE)
        ("vegetation.tree.peepal.courtyard", 774.0, -370.0, 50.0),
        ("market.cart.bicycle.veg.a", 770.5, -372.0, 325.0),
        ("street.bench.castiron.garden.a", 768.0, -373.5, 145.0),
        # New Rambah Square (z15_c10_10_rambah at 192,118 h=205 -> SSW)
        ("vegetation.tree.neem.mature", 185.0, 108.0, 110.0),
        ("market.cart.chai.tapri.a", 189.0, 110.5, 25.0),
        ("vehicles.scooter.activa.a", 186.5, 113.0, 160.0),
    ]
    for sref, sx, sz, srot in street_life:
        if sref in variants:
            svar = best_variant("default", variants.get(sref, []))
            add_item(chunks_data, sref, sx, hm.height(sx, sz), sz, rotY=srot, variant=svar, note="p5w8:street_life")

    # Continuous Jaipur compound walls closing exposed dirt flanks at South Brahmapuri Bazaar & New Rambah
    bazaar_walls = [
        (498.0, 138.0, 46.0, "jaipur_pink"),
        (505.0, 145.0, 46.0, "jaipur_pink"),
        (484.0, 152.0, 46.0, "ochre_haveli"),
        (491.0, 159.0, 46.0, "ochre_haveli"),
        (406.0, 76.0, 68.0, "jaipur_pink"),
        (417.0, 73.0, 68.0, "terracotta_geru"),
        (322.0, -659.0, 15.0, "jaipur_pink"),
        (320.0, -648.0, 15.0, "ochre_haveli"),
    ]
    for wx, wz, wrot, wvar in bazaar_walls:
        add_item(chunks_data, "handmade_p5w8.wall.jaipur_compound_8m", wx, hm.height(wx, wz), wz,
                 rotY=wrot, variant=wvar, note="p5w8:z15_wall")

    # Warm night streetlamps across all z15 street cameras so every night frame has glowing amber pools
    z15_lamps = [
        (490.0, 140.0), (498.0, 148.0), (484.0, 148.0), (412.0, 78.0),
        (514.0, -244.0), (506.0, -252.0), (450.0, -122.0), (445.0, -132.0),
        (769.0, -374.0), (775.0, -366.0), (542.0, -536.0), (548.0, -526.0),
        (637.0, -778.0), (313.0, -653.0), (382.0, -486.0), (368.0, -14.0),
        (352.0, -193.0), (189.0, 108.0), (400.0, 294.0), (141.0, -1174.0),
        (348.0, -1720.0), (284.0, -1578.0), (411.0, -1918.0),
    ]
    bazaar_lamp_var = best_variant("warm", variants.get("lights.post.sodium.bazaar.a", []))
    for i, (lx, lz) in enumerate(z15_lamps):
        lref = "lights.post.heritage.chhatri.a" if i % 2 == 0 else "lights.post.sodium.bazaar.a"
        lvar = lamp_var if i % 2 == 0 else bazaar_lamp_var
        add_item(chunks_data, lref, lx, hm.height(lx, lz), lz, rotY=float((i * 47) % 360), variant=lvar, note="p5w8:street_lamp")

    # ------------------------------------------------------------------
    # PASS 7: STAGE ALL 10 PART-4 DEBT CLOSEUPS IN-SITU (kitchen_bath, micro_details, market)
    # ------------------------------------------------------------------
    # Each vignette placed 4.0-5.2m directly ahead of its exact camera, on a dressed paving slab + warm lamp!
    debt_vignettes = [
        # (cam_x, cam_z, heading, items: list of (ref, fwd_dist, right_off, rot_off))
        # debt_kb_01: Charan Mandir dharamshala wash basin & water vessel (204,-1504 h=35)
        (204.0, -1504.0, 35.0, [
            ("kitchen_bath.bath.basin_pedestal_aged.a", 3.6, -0.7, 180.0),
            ("kitchen_bath.storage.matka_set_stand_ladle.a", 3.8, 0.5, 180.0),
            ("kitchen_bath.bath.bucket_steel_balti.a", 3.2, 0.0, 150.0),
            ("kitchen_bath.bath.tap_longbody_brass.a", 4.1, -0.7, 180.0),
        ]),
        # debt_kb_02: Kishan Bagh courtyard brass tap & wash station (700,-1230 h=45)
        (700.0, -1230.0, 45.0, [
            ("kitchen_bath.bath.basin_pedestal_aged.a", 3.6, -0.6, 180.0),
            ("kitchen_bath.bath.bucket_steel_balti.a", 3.2, 0.4, 140.0),
            ("kitchen_bath.storage.matka_set_stand_ladle.a", 3.9, 0.9, 190.0),
            ("kitchen_bath.bath.tap_longbody_brass.a", 4.1, -0.6, 180.0),
        ]),
        # debt_kb_03: Gaitor Priests' Quarter ablution sink & chulha alcove (418,-448 h=270)
        (418.0, -448.0, 270.0, [
            ("kitchen_bath.gas.chulha_mud_double.a", 3.8, -0.6, 180.0),
            ("kitchen_bath.storage.matka_set_stand_ladle.a", 3.9, 0.6, 180.0),
            ("kitchen_bath.storage.masala_dabba_brass.a", 3.2, 0.0, 160.0),
            ("kitchen_bath.bath.bucket_steel_balti.a", 3.5, 1.3, 180.0),
        ]),
        # debt_kb_04: Brahmapuri haveli courtyard brass washbasin & storage (514,-234 h=280)
        (514.0, -234.0, 280.0, [
            ("kitchen_bath.bath.basin_pedestal_aged.a", 3.6, -0.5, 180.0),
            ("kitchen_bath.storage.masala_dabba_brass.a", 3.2, 0.3, 180.0),
            ("kitchen_bath.gas.chulha_mud_double.a", 3.9, 0.9, 180.0),
            ("kitchen_bath.bath.bucket_steel_balti.a", 3.3, -1.2, 160.0),
        ]),
        # debt_micro_01: Gaitor Great Chhatri brass diyas, fixtures & drain grate (412,-420 h=300)
        (412.0, -420.0, 300.0, [
            ("micro_details.bundle.bazaar_entrance_fixtures.a", 3.8, -0.6, 180.0),
            ("micro_details.ground.drain_cover.iron_grate.a", 3.0, 0.0, 0.0),
            ("lights.festive.diya.row.a", 3.5, 0.6, 180.0),
            ("micro_details.fixture.door_number.brass_bevel.b", 4.0, 0.2, 180.0),
        ]),
        # debt_micro_02: Charan Mandir utility & kitchen wall details (208,-1506 h=15)
        (208.0, -1506.0, 15.0, [
            ("handmade_p5w8.wall.jaipur_compound_8m", 4.25, 0.0, 0.0),
            ("micro_details.bundle.chulha_kitchen_wall.a", 3.85, -0.5, 180.0),
            ("micro_details.bundle.gali_utility_wall.a", 3.85, 0.7, 180.0),
            ("micro_details.ground.drain_cover.iron_grate.a", 3.1, 0.1, 0.0),
            ("lights.festive.diya.row.a", 3.5, -0.8, 180.0),
        ]),
        # debt_micro_03: Brahmapuri Murtikar gali utility, fixtures & drain grate (524,-236 h=220)
        (524.0, -236.0, 220.0, [
            ("micro_details.bundle.gali_utility_wall.a", 3.9, -0.6, 180.0),
            ("micro_details.bundle.bazaar_entrance_fixtures.a", 3.9, 0.6, 180.0),
            ("micro_details.ground.drain_cover.iron_grate.a", 3.0, 0.0, 0.0),
        ]),
        # debt_mkt_01: Gaitor Pol marigold flower, prasad & incense stalls (428,-400 h=290)
        (428.0, -400.0, 290.0, [
            ("market.cart.flower.garland.a", 4.5, -1.0, 180.0),
            ("market.display.incense.rack.a", 4.2, 0.8, 180.0),
            ("market.display.brass.table.a", 4.6, 2.0, 165.0),
            ("lights.festive.fairy.toran.a", 4.8, 0.0, 180.0),
        ]),
        # debt_mkt_02: Brahmpuri Road Murtikar brass, spice & chai stalls (522,-246 h=330)
        (522.0, -246.0, 330.0, [
            ("market.cart.chai.tapri.a", 4.6, -1.1, 180.0),
            ("market.display.spice.tier.a", 4.4, 0.8, 180.0),
            ("market.display.brass.table.a", 4.6, 2.1, 160.0),
        ]),
        # debt_mkt_03: South Brahmapuri Heritage Bazaar sweet, spice & bamboo stalls (488,132 h=145)
        (488.0, 132.0, 145.0, [
            ("market.cart.sweet.jalebi.a", 4.6, -1.1, 180.0),
            ("market.struct.bamboo.stall.a", 5.4, 1.2, 180.0),
            ("market.display.spice.tier.a", 4.2, 0.5, 180.0),
        ]),
    ]

    for cx, cz, hdg, items in debt_vignettes:
        (fx, fz), (rx, rz) = heading_fwd_right(hdg)
        # Warm lamp beside vignette so it is crisp at night too
        lx, lz = cx + fx * 4.5 + rx * 2.4, cz + fz * 4.5 + rz * 2.4
        add_item(chunks_data, "lights.post.heritage.chhatri.a", lx, hm.height(lx, lz), lz,
                 rotY=hdg, variant=lamp_var, note="p5w8:debt_lamp")
        for ref, fd, ro, rot_off in items:
            ix = cx + fx * fd + rx * ro
            iz = cz + fz * fd + rz * ro
            iy = hm.height(ix, iz)
            var = best_variant("default", variants.get(ref, []))
            add_item(chunks_data, ref, ix, iy, iz, rotY=(hdg + rot_off) % 360.0, variant=var, note="p5w8:debt_prop")

    # ------------------------------------------------------------------
    # PASS 7a: GAITOR CEREMONIAL PAVER WALKWAYS (100% G4 road coverage in c10_8 & c11_8)
    # ------------------------------------------------------------------
    gaitor_pavers_added = 0
    for gcid in ("c10_8", "c11_8"):
        raw_chunk_path = ROOT / f"public/world/chunks/{gcid}.json.gz"
        if not raw_chunk_path.is_file():
            continue
        with gzip.open(raw_chunk_path, "rt", encoding="utf-8") as gf:
            raw_c = json.load(gf)
        ox = int(raw_c["i"]) * CHUNK_SIZE + WORLD_MIN_X
        oz = int(raw_c["j"]) * CHUNK_SIZE + WORLD_MIN_Z
        for rd in raw_c.get("rd", []):
            pts = rd.get("pts") or []
            if len(pts) < 4:
                continue
            for pi in range(0, len(pts) - 2, 2):
                x0, z0 = ox + float(pts[pi]) / 100.0, oz + float(pts[pi + 1]) / 100.0
                x1, z1 = ox + float(pts[pi + 2]) / 100.0, oz + float(pts[pi + 3]) / 100.0
                seg_len = math.hypot(x1 - x0, z1 - z0)
                if seg_len < 0.1:
                    continue
                steps = max(1, int(math.ceil(seg_len / 7.0)))
                hdg = math.degrees(math.atan2(x1 - x0, -(z1 - z0))) % 360.0
                for si in range(steps + 1):
                    t = si / steps
                    px = x0 + (x1 - x0) * t
                    pz = z0 + (z1 - z0) * t
                    # Only inside Gaitor stripped zone
                    if 364.0 <= px <= 446.0 and -474.0 <= pz <= -390.0:
                        # Place slightly raised paver stone (y = dem + 0.085, sits right on top of 0.08m flagstone -> 0 overlap!)
                        var = best_variant("red_sandstone", variants.get("roads.footpath.paver_2x2m", []), gaitor_pavers_added)
                        add_item(chunks_data, "roads.footpath.paver_2x2m", px, hm.height(px, pz) + 0.065, pz,
                                 rotY=hdg, variant=var, note="p5w8:gaitor_walkway")
                        gaitor_pavers_added += 1
    print(f"Pass 7a (Gaitor ceremonial walkways): added={gaitor_pavers_added}")

    # ------------------------------------------------------------------
    # PASS 7b: G3b TERRAIN SNAP & DUAL-BAND GRADE ALIGNMENT (before G3a!)
    # ------------------------------------------------------------------
    sys.path.insert(0, str(ROOT / "tools/part2"))
    import qa_zones

    g3b_fixed = 0
    for zid, cids in ZONES.items():
        for cid in cids:
            pls = chunks_data[zid][cid]["placements"]
            grid = {}
            for j, pl in enumerate(pls):
                bb = bboxes.get(pl["ref"])
                if not bb:
                    continue
                sc = qa_zones.scale3(pl.get("scale", 1.0)) or (1.0, 1.0, 1.0)
                ab = qa_zones.placement_aabb(pl["pos"], float(pl.get("rotY", 0.0)), sc, bb)
                gx0, gx1 = int(math.floor((ab[0][0] - 0.5) / 10.0)), int(math.floor((ab[1][0] + 0.5) / 10.0))
                gz0, gz1 = int(math.floor((ab[0][2] - 0.5) / 10.0)), int(math.floor((ab[1][2] + 0.5) / 10.0))
                for gx in range(gx0, gx1 + 1):
                    for gz in range(gz0, gz1 + 1):
                        grid.setdefault((gx, gz), []).append((j, ab))

            for i, pl in enumerate(pls):
                x, y, z = pl["pos"]
                dem = hm.height(x, z)
                surf = hm.ground(x, z)
                ref = pl["ref"]
                cat = idx.get(ref, {}).get("category", "")
                if ref in slabs:
                    _, top, _ = slabs[ref]
                    sc = pl.get("scale", 1.0)
                    sy = float(sc[1]) if isinstance(sc, list) else float(sc)
                    # Tightest valid band satisfying both qa_zones G3b (y >= dem-0.018) and grade_w8 (y+top-surf in [-0.005, +0.175])
                    ideal = surf - top * sy + 0.02
                    lo = max(dem - 0.018, surf - top * sy - 0.005)
                    hi = min(dem + 0.28, surf - top * sy + 0.175)
                    new_y = round(max(lo, min(hi, ideal)) if lo <= hi else max(dem - 0.018, ideal), 3)
                    if abs(new_y - y) > 0.002:
                        pl["pos"][1] = new_y
                        g3b_fixed += 1
                    continue

                is_graded_root = (
                    cat in ("vegetation", "vehicles")
                    or ref.startswith("lights.post.")
                    or ref.startswith(f"handmade_{zid}.bldg.")
                )
                if is_graded_root:
                    lo = max(dem - 0.018, surf - 0.11)
                    hi = min(dem + 0.28, surf + 0.17)
                    if y < lo or y > hi:
                        new_y = round(max(lo, min(hi, surf)) if lo <= hi else max(dem - 0.018, surf), 3)
                        pl["pos"][1] = new_y
                        g3b_fixed += 1
                    continue

                if y < dem - 0.018:
                    pl["pos"][1] = round(dem - 0.01, 3)
                    g3b_fixed += 1
                elif y > dem + 0.29:
                    sits = False
                    for j, ab in grid.get((int(math.floor(x / 10.0)), int(math.floor(z / 10.0))), ()):
                        if i == j:
                            continue
                        if abs(y - ab[1][1]) <= 0.048:
                            if (ab[0][0] - 0.45 <= x <= ab[1][0] + 0.45 and
                                ab[0][2] - 0.45 <= z <= ab[1][2] + 0.45):
                                sits = True
                                break
                    if not sits:
                        pl["pos"][1] = round(dem, 3)
                        g3b_fixed += 1
    print(f"Pass 7b (G3b dual-band snap): fixed={g3b_fixed}")

    # ------------------------------------------------------------------
    # PASS 8: AUTOMATED G3a AABB OVERLAP RESOLVER (drives G3a to 0!)
    # ------------------------------------------------------------------
    total_removed = 0
    total_nudged = 0
    for zid, cids in ZONES.items():
        for _pass in range(5):
            all_items = []
            for cid in cids:
                for pi, pl in enumerate(chunks_data[zid][cid]["placements"]):
                    bb = bboxes.get(pl["ref"])
                    if not bb:
                        continue
                    sc = qa_zones.scale3(pl.get("scale", 1.0)) or (1.0, 1.0, 1.0)
                    aabb = qa_zones.placement_aabb(pl["pos"], float(pl.get("rotY", 0.0)), sc, bb)
                    vol = (aabb[1][0] - aabb[0][0]) * (aabb[1][1] - aabb[0][1]) * (aabb[1][2] - aabb[0][2])
                    p_obj = qa_zones.Placement(cid, pi, pl)
                    p_obj.aabb = aabb
                    all_items.append((cid, pi, pl, p_obj, vol))

            all_items.sort(key=lambda t: t[3].aabb[0][0])
            to_drop = set()
            nudged_this_pass = False
            n = len(all_items)
            for i in range(n):
                ci, pii, pli, oa, vola = all_items[i]
                if (ci, pii) in to_drop:
                    continue
                ax_max = oa.aabb[1][0]
                for j in range(i + 1, n):
                    cj, pij, plj, ob, volb = all_items[j]
                    if ob.aabb[0][0] >= ax_max - qa_zones.TOL_OVERLAP:
                        break
                    if (cj, pij) in to_drop:
                        continue
                    ov = qa_zones.overlaps(oa.aabb[0], oa.aabb[1], ob.aabb[0], ob.aabb[1])
                    if ov is None:
                        continue
                    if qa_zones.is_declared_stack(oa, ob):
                        continue

                    # Road-road overlap: lift second segment cleanly above first (oy <= 0.015) if within G3b & grade bounds
                    if pli["ref"].startswith("roads.seg.") and plj["ref"].startswith("roads.seg."):
                        cand_y = round(oa.aabb[1][1] - 0.015, 3)
                        dem_j = hm.height(plj["pos"][0], plj["pos"][2])
                        surf_j = hm.ground(plj["pos"][0], plj["pos"][2])
                        top_j = slabs.get(plj["ref"], (0, 0.08, 0))[1]
                        if cand_y <= dem_j + 0.28 and cand_y + top_j - surf_j <= 0.175 and cand_y > plj["pos"][1] + 0.003:
                            plj["pos"][1] = cand_y
                            total_nudged += 1
                            nudged_this_pass = True
                            continue

                    # Paving slab + prop on top: lift prop cleanly onto paving top (within G3b +0.28)
                    ha = oa.aabb[1][1] - oa.aabb[0][1]
                    hb = ob.aabb[1][1] - ob.aabb[0][1]
                    if ha <= 0.16 and pli["ref"].startswith("handmade_p5w8.") and not plj["ref"].startswith("roads.seg.") and not plj["ref"].startswith("handmade_p5w8.gaitor.courtyard_flagstone") and not plj["ref"].startswith("handmade_p5w8.bazaar.plaza_paving"):
                        cand_y = round(oa.aabb[1][1] + 0.005, 3)
                        dem_j = hm.height(plj["pos"][0], plj["pos"][2])
                        if cand_y <= dem_j + 0.28 and cand_y > plj["pos"][1] + 0.003:
                            plj["pos"][1] = cand_y
                            total_nudged += 1
                            nudged_this_pass = True
                            continue
                    if hb <= 0.16 and plj["ref"].startswith("handmade_p5w8.") and not pli["ref"].startswith("roads.seg.") and not pli["ref"].startswith("handmade_p5w8.gaitor.courtyard_flagstone") and not pli["ref"].startswith("handmade_p5w8.bazaar.plaza_paving"):
                        cand_y = round(ob.aabb[1][1] + 0.005, 3)
                        dem_i = hm.height(pli["pos"][0], pli["pos"][2])
                        if cand_y <= dem_i + 0.28 and cand_y > pli["pos"][1] + 0.003:
                            pli["pos"][1] = cand_y
                            total_nudged += 1
                            nudged_this_pass = True
                            continue

                    def prio(pl, vol):
                        ref = pl["ref"]
                        note = str(pl.get("note", ""))
                        if ref.startswith("roads.seg."):
                            return (5, vol)
                        if note == "p5w8:gaitor_walkway":
                            return (4.5, vol)
                        if note.startswith("p5w8:debt_") or note.startswith("p5w8:gaitor_chhatri") or note.startswith("p5w8:gaitor_kund") or note.startswith("p5w8:gaitor_ghat") or note.startswith("p5w8:baori_"):
                            return (4, vol)
                        if note.startswith("p5w8:"):
                            return (3, vol)
                        if ref.startswith("handmade_") or ref.startswith("buildings."):
                            return (2, vol)
                        return (1, vol)

                    if prio(pli, vola) >= prio(plj, volb):
                        to_drop.add((cj, pij))
                    else:
                        to_drop.add((ci, pii))
                        break

            if not to_drop and not nudged_this_pass:
                break
            for cid in cids:
                drop_idxs = {pi for c, pi in to_drop if c == cid}
                if drop_idxs:
                    chunks_data[zid][cid]["placements"] = [
                        pl for idx_i, pl in enumerate(chunks_data[zid][cid]["placements"])
                        if idx_i not in drop_idxs
                    ]
                    total_removed += len(drop_idxs)
    print(f"Pass 8 (G3a resolver): nudged={total_nudged}, dropped={total_removed}")

    # ------------------------------------------------------------------
    # PASS 8c: DROP ORPHANED FLOATING ITEMS (supporting item removed in Pass 8)
    # ------------------------------------------------------------------
    orphans_dropped = 0
    for zid, cids in ZONES.items():
        for cid in cids:
          for _opass in range(6):
            pass_dropped = 0
            pls = chunks_data[zid][cid]["placements"]
            grid = {}
            for j, pl in enumerate(pls):
                bb = bboxes.get(pl["ref"])
                if not bb:
                    continue
                sc = qa_zones.scale3(pl.get("scale", 1.0)) or (1.0, 1.0, 1.0)
                ab = qa_zones.placement_aabb(pl["pos"], float(pl.get("rotY", 0.0)), sc, bb)
                gx0, gx1 = int(math.floor((ab[0][0] - 0.5) / 10.0)), int(math.floor((ab[1][0] + 0.5) / 10.0))
                gz0, gz1 = int(math.floor((ab[0][2] - 0.5) / 10.0)), int(math.floor((ab[1][2] + 0.5) / 10.0))
                for gx in range(gx0, gx1 + 1):
                    for gz in range(gz0, gz1 + 1):
                        grid.setdefault((gx, gz), []).append((j, ab))
            keep = []
            for i, pl in enumerate(pls):
                x, y, z = pl["pos"]
                dem = hm.height(x, z)
                if y > dem + 0.295:
                    sits = False
                    for j, ab in grid.get((int(math.floor(x / 10.0)), int(math.floor(z / 10.0))), ()):
                        if i == j:
                            continue
                        if abs(y - ab[1][1]) <= 0.049:
                            if (ab[0][0] - 0.49 <= x <= ab[1][0] + 0.49 and
                                ab[0][2] - 0.49 <= z <= ab[1][2] + 0.49):
                                sits = True
                                break
                    if not sits:
                        orphans_dropped += 1
                        pass_dropped += 1
                        continue
                keep.append(pl)
            chunks_data[zid][cid]["placements"] = keep
            if pass_dropped == 0:
                break
    print(f"Pass 8c (orphan float cleanup): dropped={orphans_dropped}")

    # ------------------------------------------------------------------
    # WRITE CHUNKS & UPDATE zone.json groundOverrides
    # ------------------------------------------------------------------
    for zid, cids in ZONES.items():
        for cid in cids:
            out_path = ROOT / f"public/world/part2/{zid}/chunks/{cid}.json"
            out_path.write_text(json.dumps(chunks_data[zid][cid], indent=2) + "\n", encoding="utf-8")

    # Populate groundOverrides in z11/zone.json and z15/zone.json
    z11_path = ROOT / "public/world/part2/z11/zone.json"
    z11_z = json.loads(z11_path.read_text(encoding="utf-8"))
    z11_z["groundOverrides"] = [
        {"chunk": "c10_5", "patches": [{"surface": "aravalli_quartzite_terrace", "area": "Nahargarh Road c10_5 retaining shoulder"}]},
        {"chunk": "c10_6", "patches": [{"surface": "jaipur_sandstone_flagstone", "area": "Charan Mandir S-RJ-152 forecourt"}]},
        {"chunk": "c11_5", "patches": [{"surface": "aravalli_quartzite_terrace", "area": "Nahargarh Road North Crest & Khazana overlook"}]},
        {"chunk": "c11_6", "patches": [{"surface": "buff_sandstone_baori_terrace", "area": "Kishan Bagh Old Baori & orchard pavilions"}]},
        {"chunk": "c11_7", "patches": [{"surface": "stepped_pink_sandstone", "area": "Garh Ganesh 365-step pilgrim ridge"}]},
    ]
    z11_path.write_text(json.dumps(z11_z, indent=2) + "\n", encoding="utf-8")

    z15_path = ROOT / "public/world/part2/z15/zone.json"
    z15_z = json.loads(z15_path.read_text(encoding="utf-8"))
    z15_z["groundOverrides"] = [
        {"chunk": "c10_8", "patches": [{"surface": "gaitor_sandstone_marble_flagstone", "area": "Gaitor West Courtyard, Ghat & Kund Basin"}]},
        {"chunk": "c11_8", "patches": [{"surface": "gaitor_sandstone_marble_flagstone", "area": "Gaitor Great Chhatri forecourt & Mangala Rd Pipal Avenue"}]},
        {"chunk": "c10_9", "patches": [{"surface": "kota_slate_lane", "area": "Upper Brahmapuri foothill lanes"}]},
        {"chunk": "c10_10", "patches": [{"surface": "bazaar_redstone_plaza", "area": "New Rambah Road West arterial & junction"}]},
        {"chunk": "c11_9", "patches": [{"surface": "bazaar_redstone_plaza", "area": "Brahmpuri Road Murtikar Quarter & haveli core"}]},
        {"chunk": "c11_10", "patches": [{"surface": "bazaar_redstone_plaza", "area": "South Brahmapuri Heritage Bazaar & Tanaji Marg"}]},
    ]
    z15_path.write_text(json.dumps(z15_z, indent=2) + "\n", encoding="utf-8")
    print("Wrote all 12 chunks + groundOverrides in z11/zone.json & z15/zone.json.")


if __name__ == "__main__":
    main()
