#!/usr/bin/env python3
"""Step 04 — write public/world/minimap.png (1024x1024, north-up) and
public/world/landmarks.json per docs/SPEC-WORLD-DATA.md §6/§7.

minimap: hillshaded terrain background (light from NW, multiplier 0.55-1.0),
then zones / water / buildings / roads painted on top. Zone stacking is
REVERSED spec-§5 priority (urban first ... water last) so the higher-priority
zone ends up on top where polygons overlap — matches what the chunks contain.
The spec §6 legend names no color for `scrub` zones; a dry-scrub tone
#5a6a3a is used (documented deviation, see work/report-A.md).

landmarks: all 25 curated entries (coords verified against Overture places /
OSM Nominatim; x/z via the exact §1 transform, out-of-square entries clamped
to the nearest in-world point) + up to 60 Overture places (confidence > 0.7,
categories per §7), deduped by name/35 m proximity, deterministic order.
"""
import json
import os
import sys

import numpy as np
import pyarrow.parquet as pq
import shapely
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

RES = common.HM_RES                 # 1024
SCALE = RES / common.SIZE_M        # px per meter (world m -> px)

# §6 legend colors
ZONE_COLORS = {3: (138, 122, 58),    # farmland  #8a7a3a
               4: (168, 144, 112),  # barren    #a89070
               1: (45, 74, 39),     # forest    #2d4a27
               0: (58, 92, 46),     # park      #3a5c2e
               5: (42, 111, 168),   # water     #2a6fa8
               6: (107, 95, 85),    # urban     #6b5f55
               2: (90, 106, 58)}    # scrub     #5a6a3a (deviation, see docstring)
ZONE_STACK = [6, 4, 3, 2, 0, 1, 5]  # paint low->high §5 priority
BLD_WALLED = (216, 160, 138)        # #d8a08a
BLD_OTHER = (168, 154, 140)         # #a89a8c
ROAD_MAIN = (245, 234, 208)         # #f5ead0  motorway/trunk/primary 3px
ROAD_SEC = (222, 212, 192)          # #ded4c0  secondary 2px
ROAD_OTHER = (154, 147, 138)        # #9a938a  others 1px


def px(v_m):
    return min(RES - 1, max(0.0, (v_m + 4000.0) * SCALE))


def poly_px(ring_xy):
    pts = ring_xy.reshape(-1, 2)
    return [(px(p[0]), px(p[1])) for p in pts]


def hillshade(rel_m, px_m):
    """Hillshade [0,1], sun from NW (az 315 deg), altitude 45 deg.

    Grid: rows = Z (north->south), cols = X (west->east).
    Surface normal (x east, y north, up): N = (-dH/dx, -dH/dy, 1)/|N| with
    dH/dx = dzdc/px and dH/dy = -dzdr/px (rows grow southward).
    """
    dzdc = np.gradient(rel_m, axis=1) / px_m          # d/dX east
    dzdr = np.gradient(rel_m, axis=0) / px_m          # d/drow (southward)
    nx, ny = -dzdc, dzdr                              # -dH/dx, +dH/dy
    nlen = np.sqrt(nx * nx + ny * ny + 1.0)
    lx, ly, lz = -0.5, 0.5, np.sqrt(0.5)              # toward NW, 45 deg up
    shade = (nx * lx + ny * ly + lz) / nlen
    return np.clip(shade, 0.0, 1.0)


# ------------------------------------------------------------ landmarks ----
# Curated list, spec §7 (name, tag, lat, lon, hoverM). Coordinates cross-checked
# against Overture `place` matches and OSM Nominatim (see work/report-A.md).
CURATED = [
    ("Hawa Mahal", "monument", 26.9239, 75.8267, 45),
    ("Jal Mahal", "palace", 26.9537, 75.8463, 60),
    ("Nahargarh Fort", "fort", 26.9376, 75.8153, 90),
    ("Jaigarh Fort", "fort", 26.9859, 75.8507, 90),
    ("Albert Hall Museum", "museum", 26.9117, 75.8195, 55),
    ("City Palace", "palace", 26.9257, 75.8236, 60),
    ("Jantar Mantar", "monument", 26.9247, 75.8244, 50),
    ("Iswari Lat", "monument", 26.9246, 75.8207, 40),
    ("Badi Chaupar", "market", 26.9240, 75.8271, 45),
    ("Choti Chaupar", "market", 26.9247, 75.8185, 45),
    ("Chandpol Gate", "gate", 26.9266, 75.8168, 40),
    ("Sanganeri Gate", "gate", 26.9159, 75.8247, 40),
    ("New Gate", "gate", 26.9215, 75.8180, 40),
    ("Ghat Gate", "gate", 26.9177, 75.8181, 40),
    ("Ajmeri Gate", "gate", 26.9172, 75.8168, 40),
    ("Bapu Bazaar", "market", 26.9193, 75.8200, 45),
    ("Johari Bazaar", "market", 26.9235, 75.8265, 45),
    ("MI Road", "market", 26.9139, 75.8127, 50),
    ("Ram Niwas Garden", "park", 26.9153, 75.8187, 60),
    ("Statue Circle", "civic", 26.9076, 75.8055, 55),
    ("Central Park", "park", 26.9040, 75.8089, 80),
    ("Galtaji Temple", "temple", 26.9167, 75.8500, 60),
    ("Kanak Vrindavan Garden", "park", 26.9636, 75.8474, 70),
    ("Nahargarh Biological Park", "park", 27.0141, 75.8746, 80),
    ("Man Sagar Lake", "lake", 26.9560, 75.8500, 120),
]

HOVER_BY_TAG = {"monument": 45, "fort": 90, "palace": 60, "museum": 45,
                "temple": 40, "market": 45, "park": 60, "lake": 100,
                "gate": 40, "transit": 35, "civic": 50}

# basic_category -> (per-category cap for the "up to 60" extras)
EXTRA_CATS = [("monument", 12), ("historic_site", 10), ("museum", 8),
              ("hindu_place_of_worship", 12), ("muslim_place_of_worship", 3),
              ("christian_place_of_worship", 3), ("train_station", 5),
              ("park", 8), ("zoo", 1), ("lake", 2), ("college_university", 3),
              ("education", 4), ("place_of_learning", 4), ("high_school", 2),
              ("hospital", 4), ("market", 2), ("farmers_market", 2)]
CAT_TAG = {"monument": "monument", "museum": "museum",
           "historic_site": "monument", "landmark": "monument",
           "hindu_place_of_worship": "temple", "place_of_worship": "temple",
           "muslim_place_of_worship": "temple",
           "christian_place_of_worship": "temple",
           "gurudwara": "temple", "religious_organization": "temple",
           "park": "park", "zoo": "park", "garden": "park",
           "national_park": "park", "lake": "lake",
           "train_station": "transit",
           "public_transit_facility_or_service": "transit",
           "transit_station": "transit",
           "college_university": "civic", "university": "civic",
           "college": "civic", "school": "civic", "education": "civic",
           "place_of_learning": "civic", "high_school": "civic",
           "elementary_school": "civic", "middle_school": "civic",
           "preschool": "civic", "specialty_school": "civic",
           "hospital": "civic", "market": "market",
           "farmers_market": "market"}
EXTRA_MAX = 60
DEDUPE_M = 150.0          # min distance to any kept landmark
# Overture POI noise: shops/projects named after landmarks (real Amber Fort,
# Taj Mahal etc. are outside the 8 km square; these in-city POIs are shops,
# builder projects or duplicates in Hindi). Substring, lowercase.
EXTRA_BLOCK_WORDS = [
    "amber", "agra", "tajmahal", "taj ", "जल महल",           # far-away landmarks
    "apart", "building", "colony", "portal", "academy",       # builder/office noise
    "arts", "dome", "tanki", "trident", "ensign", "janta",
    "unique", "brainbuxa", "modicare", "meera marg", "govind nagar",
    "mahal jaipur", "shish mahal", "arabella", "sharma",      # shops/dups
    "shatbdi", "रेलवे स्टेशन", "गोविन्द देव जी जयपुर", "max school",
    "appart", "enclave", "हाऊस", "नाहरगढ़", "srinagar", "kashmir",
    "dal lake", "moorti", "virasat",
]
EXTRA_MIN_NAME = 5        # skip abbreviations like "svps"


def build_landmarks():
    items = []
    clamped = []
    for nm, tag, lat, lon, hover in CURATED:
        x, z = common.ll_to_xz(lat, lon)
        if not common.in_world(x, z):
            cx = min(3995.0, max(-3995.0, x))
            cz = min(3995.0, max(-3995.0, z))
            clamped.append((nm, round(x, 1), round(z, 1)))
            x, z = cx, cz
        items.append({"n": nm, "tag": tag, "lat": lat, "lon": lon,
                      "x": round(x, 1), "z": round(z, 1), "hoverM": hover})

    # ---- Overture places: up to EXTRA_MAX extras, conf > 0.7 -------------
    t = pq.read_table(os.path.join(common.CACHE, "place.parquet"),
                      columns=["names", "confidence", "basic_category", "geometry"])
    names = [(nm.get("primary") if nm else None) for nm in t.column("names").to_pylist()]
    conf = t.column("confidence").to_pylist()
    cats = t.column("basic_category").to_pylist()
    geoms = shapely.from_wkb(np.asarray(t.column("geometry").to_pylist()))
    pts = shapely.get_coordinates(geoms)          # lon, lat

    curated_low = {c[0].lower() for c in CURATED}

    def curated_dup(nm):
        l = nm.lower()
        return any(cl == l or cl in l for cl in curated_low)

    kept = []   # dicts: cat, conf, n, lat, lon, x, z, tag

    def too_close(x, z):
        for it in items + kept:
            if (it["x"] - x) ** 2 + (it["z"] - z) ** 2 < DEDUPE_M ** 2:
                return True
        return False

    for cat, cap in EXTRA_CATS:
        tag = CAT_TAG[cat]
        cand = [(i, conf[i], names[i]) for i in range(len(names))
                if cats[i] == cat and names[i] and len(names[i]) >= EXTRA_MIN_NAME
                and conf[i] is not None
                and conf[i] > 0.7 and not curated_dup(names[i])
                and not any(w in names[i].lower() for w in EXTRA_BLOCK_WORDS)]
        cand.sort(key=lambda c: (-c[1], c[2]))     # deterministic
        got = 0
        for i, cf, nm in cand:
            if got >= cap or len(kept) >= EXTRA_MAX:
                break
            lon, lat = pts[i]
            if not (common.BBOX_WSEN[0] <= lon <= common.BBOX_WSEN[2]
                    and common.BBOX_WSEN[1] <= lat <= common.BBOX_WSEN[3]):
                continue
            x, z = common.ll_to_xz(lat, lon)
            if not common.in_world(x, z) or too_close(x, z):
                continue
            if len(nm) > 48:
                nm = nm[:48]
            kept.append({"cat": cat, "conf": cf, "n": nm, "lat": lat,
                         "lon": lon, "x": round(x, 1), "z": round(z, 1),
                         "tag": tag})
            got += 1
        if len(kept) >= EXTRA_MAX:
            break
    for e in kept:
        items.append({"n": e["n"], "tag": e["tag"], "lat": e["lat"],
                      "lon": e["lon"], "x": e["x"], "z": e["z"],
                      "hoverM": HOVER_BY_TAG[e["tag"]]})
    return {"v": 1, "items": items}, clamped, kept


# ================================================================= main ====
def main():
    # ---------------- landmarks ------------------------------------------
    lm, clamped, extras = build_landmarks()
    with open(os.path.join(common.WORLD, "landmarks.json"), "w") as f:
        json.dump(lm, f, separators=(",", ":"), ensure_ascii=False)
    print(f"[04] landmarks.json: {len(lm['items'])} items "
          f"({len(CURATED)} curated + {len(extras)} Overture extras)")
    for nm, x, z in clamped:
        print(f"[04]   CLAMPED to square edge (real x,z=({x},{z}) is outside "
              f"the 8 km world): {nm}")

    # ---------------- minimap ---------------------------------------------
    rel = np.fromfile(os.path.join(common.WORLD, "heightmap.bin"),
                      dtype="<u2").astype(np.float64).reshape(RES, RES) / 100.0
    shade = hillshade(rel, common.PX_M)
    base = np.round((0.55 + 0.45 * shade) * 235.0).astype(np.uint8)
    img = Image.fromarray(np.dstack([base, base, base]), "RGB").convert("RGBA")

    # zones paint at 85% alpha so the hillshade relief stays visible through
    # them (spec §6 wants a hillshaded terrain background; Overture zone
    # polygons cover ~100% of the map, a fully opaque paint would hide it)
    ZONE_ALPHA = 217
    overlay = Image.new("RGBA", (RES, RES), (0, 0, 0, 0))
    odr = ImageDraw.Draw(overlay)

    def paint_polys(drw, geoms, fill, alpha=None):
        if alpha is not None:
            fill = fill + (alpha,)
        for g in geoms:
            tid = shapely.get_type_id(g)
            polys = [g] if tid == 3 else \
                [p for p in (g.geoms if tid == 4 else [])]
            for p in polys:   # exterior rings only (holes are <1 px, ignored)
                drw.polygon(poly_px(shapely.get_coordinates(
                    shapely.get_exterior_ring(p))), fill=fill)

    # zones (low->high §5 priority so higher priority paints on top)
    zt = pq.read_table(os.path.join(common.CACHE, "processed", "zones.parquet"))
    zt_arr = np.array(zt.column("t").to_pylist())
    zgeoms = shapely.from_wkb(np.asarray(zt.column("geometry").to_pylist()))
    for t in ZONE_STACK:
        paint_polys(odr, zgeoms[zt_arr == t], ZONE_COLORS[t], ZONE_ALPHA)
    del zt, zgeoms
    # water on top of every zone
    wt = pq.read_table(os.path.join(common.CACHE, "processed", "water.parquet"))
    paint_polys(odr, shapely.from_wkb(np.asarray(wt.column("geometry").to_pylist())),
                ZONE_COLORS[5], ZONE_ALPHA)
    del wt
    img = Image.alpha_composite(img, overlay).convert("RGB")
    dr = ImageDraw.Draw(img)

    # buildings (walled-city pink ring vs everything else)
    ring = common.walled_ring()
    bt = pq.read_table(os.path.join(common.CACHE, "processed", "buildings.parquet"),
                       columns=["geometry"])
    bgeoms = shapely.from_wkb(np.asarray(bt.column("geometry").to_pylist()))
    cents = shapely.centroid(bgeoms)
    walled = shapely.contains_xy(ring, shapely.get_x(cents), shapely.get_y(cents))
    paint_polys(dr, bgeoms[walled], BLD_WALLED)
    paint_polys(dr, bgeoms[~walled], BLD_OTHER)
    del bt, bgeoms, cents, walled

    # roads last (lines over fills)
    rt = pq.read_table(os.path.join(common.CACHE, "processed", "roads.parquet"))
    rgeoms = shapely.from_wkb(np.asarray(rt.column("geometry").to_pylist()))
    rcl = np.array(rt.column("cl").to_pylist())
    for cl_lo, cl_hi, col, wpx in [(4, 9, ROAD_OTHER, 1),
                                   (3, 3, ROAD_SEC, 2),
                                   (0, 2, ROAD_MAIN, 3)]:
        for g in rgeoms[(rcl >= cl_lo) & (rcl <= cl_hi)]:
            tid = shapely.get_type_id(g)
            lines = [g] if tid == 1 else list(g.geoms) if tid == 5 else []
            for ln in lines:
                pts = shapely.get_coordinates(ln)
                if len(pts) < 2:
                    continue
                dr.line([(px(p[0]), px(p[1])) for p in pts],
                        fill=col, width=wpx, joint="curve")

    out = os.path.join(common.WORLD, "minimap.png")
    img.save(out, "PNG", optimize=True)
    print(f"[04] minimap.png: {img.size[0]}x{img.size[1]}, "
          f"{os.path.getsize(out)} bytes")
    print(f"[04] zone stack painted (low->high priority): "
          f"{[common.ZONE_TYPES[t] for t in ZONE_STACK]}")


if __name__ == "__main__":
    main()
