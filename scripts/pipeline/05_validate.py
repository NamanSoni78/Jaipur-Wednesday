#!/usr/bin/env python3
"""Step 05 — validate every world artifact against docs/SPEC-WORLD-DATA.md
and the work-order acceptance criteria, render 4 sample-chunk QA plots,
write research/qa/pipeline/{stats.json,validation_report.json} and print the
final summary table.

Checks
  1. all 400 chunks exist, parse, match the §4 schema (keys, types, ranges,
     caps); no NaN/inf; all local coords in [0, 40000] cm ints.
  2. manifest.json has exactly the §3 keys/enums and sane stats.
  3. heightmap.bin is exactly 2,097,152 bytes; plausible Jaipur elevations.
  4. landmarks.json has all curated names, coords inside [-4000, 4000]^2.
  5. 4 matplotlib sample-chunk plots (Walled City, Jal Mahal, Nahargarh hill,
     C-Scheme) into research/qa/pipeline/.
  6. summary table to stdout.
"""
import gzip
import json
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

QA = common.QA
CURATED_NAMES = ["Hawa Mahal", "Jal Mahal", "Nahargarh Fort", "Jaigarh Fort",
                 "Albert Hall Museum", "City Palace", "Jantar Mantar",
                 "Iswari Lat", "Badi Chaupar", "Choti Chaupar", "Chandpol Gate",
                 "Sanganeri Gate", "New Gate", "Ghat Gate", "Ajmeri Gate",
                 "Bapu Bazaar", "Johari Bazaar", "MI Road", "Ram Niwas Garden",
                 "Statue Circle", "Central Park", "Galtaji Temple",
                 "Kanak Vrindavan Garden", "Nahargarh Biological Park",
                 "Man Sagar Lake"]
PLOT_SAMPLES = [  # (label, lat, lon) -> chunk found via the real transform
    ("Walled City (Hawa Mahal)", 26.9239, 75.8267),
    ("Jal Mahal / Man Sagar Lake", 26.9537, 75.8463),
    ("Nahargarh hill", 26.9376, 75.8153),
    ("C-Scheme (Statue Circle)", 26.9076, 75.8055),
]

# ---------------------------------------------------------------- checks ---
errors = []
warnings = []


def err(msg):
    errors.append(msg)


def _no_const(x):
    raise ValueError(f"NaN/Inf constant in JSON: {x}")


def check_coord_list(arr, where):
    if not isinstance(arr, list) or len(arr) % 2 != 0:
        err(f"{where}: bad coord array")
        return 0
    for v in arr:
        if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= 40000:
            err(f"{where}: coord {v!r} out of [0,40000] / not int")
            break
    return len(arr) // 2


def validate_chunk(i, j, d):
    if set(d.keys()) != {"v", "i", "j", "b", "rd", "wa", "zn", "tr", "sl", "tk"}:
        err(f"c{i}_{j}: keys {sorted(d.keys())}")
        return
    if d["v"] != 1 or d["i"] != i or d["j"] != j:
        err(f"c{i}_{j}: v/i/j mismatch {d['v']},{d['i']},{d['j']}")
    for b in d["b"]:
        if set(b.keys()) - {"p", "h", "f", "mh", "c", "rc", "r", "rf", "nm"}:
            err(f"c{i}_{j}: building keys {sorted(b.keys())}")
            continue
        n = check_coord_list(b["p"], f"c{i}_{j} b.p")
        if n < 3:
            err(f"c{i}_{j}: building ring with {n} points")
        if not isinstance(b["h"], int) or b["h"] < 200:
            err(f"c{i}_{j}: building h={b['h']}")
        if not (isinstance(b["f"], int) and b["f"] >= 1):
            err(f"c{i}_{j}: building f={b['f']}")
        if not isinstance(b["mh"], int) or b["mh"] < 0:
            err(f"c{i}_{j}: building mh={b['mh']}")
        for k3 in ("c", "rc"):
            if len(b[k3]) != 3 or not all(
                    isinstance(v, int) and 0 <= v <= 255 for v in b[k3]):
                err(f"c{i}_{j}: building {k3}={b[k3]}")
        if not 0 <= b["r"] <= 6:
            err(f"c{i}_{j}: role {b['r']}")
        if not 0 <= b["rf"] <= 2:
            err(f"c{i}_{j}: roofStyle {b['rf']}")
        if "nm" in b and (not isinstance(b["nm"], str) or len(b["nm"]) > 48):
            err(f"c{i}_{j}: bad nm {b['nm']!r}")
    for r in d["rd"]:
        if set(r.keys()) - {"pts", "w", "cl", "ow", "nm"}:
            err(f"c{i}_{j}: road keys {sorted(r.keys())}")
            continue
        if check_coord_list(r["pts"], f"c{i}_{j} rd.pts") < 2:
            err(f"c{i}_{j}: road with <2 points")
        if not isinstance(r["w"], int) or not 150 <= r["w"] <= 2500:
            err(f"c{i}_{j}: road w={r['w']}")
        if not 0 <= r["cl"] <= 9:
            err(f"c{i}_{j}: road cl={r['cl']}")
        if r["ow"] not in (0, 1):
            err(f"c{i}_{j}: road ow={r['ow']}")
    for w in d["wa"]:
        if set(w.keys()) - {"p", "lvl"}:
            err(f"c{i}_{j}: water keys {sorted(w.keys())}")
            continue
        check_coord_list(w["p"], f"c{i}_{j} wa.p")
        if not isinstance(w["lvl"], int) or w["lvl"] < 0:
            err(f"c{i}_{j}: water lvl={w['lvl']}")
    if len(d["zn"]) > 24:
        err(f"c{i}_{j}: {len(d['zn'])} zones > cap 24")
    for z in d["zn"]:
        if set(z.keys()) - {"p", "t"}:
            err(f"c{i}_{j}: zone keys {sorted(z.keys())}")
            continue
        check_coord_list(z["p"], f"c{i}_{j} zn.p")
        if not 0 <= z["t"] <= 6:
            err(f"c{i}_{j}: zone t={z['t']}")
    if len(d["tr"]) > 400:
        err(f"c{i}_{j}: {len(d['tr'])} trees > cap 400")
    for t in d["tr"]:
        if len(t) != 4 or not all(isinstance(v, int) for v in t):
            err(f"c{i}_{j}: tree {t!r}")
            break
        if not (0 <= t[0] <= 40000 and 0 <= t[1] <= 40000
                and 1 <= t[2] <= 1000 and 0 <= t[3] <= 3):
            err(f"c{i}_{j}: tree values {t!r}")
            break
    if len(d["sl"]) > 120:
        err(f"c{i}_{j}: {len(d['sl'])} streetlights > cap 120")
    for s in d["sl"]:
        if len(s) != 2 or not all(isinstance(v, int) and 0 <= v <= 40000
                                  for v in s):
            err(f"c{i}_{j}: streetlight {s!r}")
            break
    if len(d["tk"]) > 80:
        err(f"c{i}_{j}: {len(d['tk'])} tanks > cap 80")
    for t in d["tk"]:
        if len(t) != 3 or not all(isinstance(v, int) for v in t) \
                or not 0 <= t[0] <= 40000 or not 0 <= t[1] <= 40000 \
                or t[2] < 600:
            err(f"c{i}_{j}: tank {t!r}")
            break


# ---------------------------------------------------------------- plots ----
ZONE_PLOT_COLORS = {0: "#3a5c2e", 1: "#2d4a27", 2: "#8a9a4a", 3: "#8a7a3a",
                    4: "#a89070", 5: "#2a6fa8", 6: "#6b5f55"}


def plot_chunk(i, j, label, out_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MplPoly

    d = json.loads(gzip.open(
        os.path.join(common.CHUNKS, f"c{i}_{j}.json.gz")).read())
    fig, ax = plt.subplots(figsize=(9, 9), dpi=120)
    ax.set_facecolor("#f2ead8")
    for z in d["zn"]:
        p = np.array(z["p"]).reshape(-1, 2)
        ax.add_patch(MplPoly(p / 100.0, closed=True,
                             facecolor=ZONE_PLOT_COLORS[z["t"]], alpha=0.55,
                             edgecolor="none"))
    for w in d["wa"]:
        p = np.array(w["p"]).reshape(-1, 2)
        ax.add_patch(MplPoly(p / 100.0, closed=True, facecolor="#2a6fa8",
                             alpha=0.8, edgecolor="none"))
    for r in d["rd"]:
        p = np.array(r["pts"]).reshape(-1, 2) / 100.0
        ax.plot(p[:, 0], p[:, 1], lw=max(0.6, r["w"] / 700.0),
                color="#7a5a4a" if r["cl"] <= 3 else "#b0a89a",
                zorder=2, solid_capstyle="round")
    for b in d["b"]:
        p = np.array(b["p"]).reshape(-1, 2) / 100.0
        ax.add_patch(MplPoly(p, closed=True,
                             facecolor=tuple(v / 255 for v in b["c"]),
                             edgecolor="#404040", linewidth=0.2, zorder=3))
        if b["mh"] > 0:
            ax.add_patch(MplPoly(p, closed=True, facecolor="none",
                                 edgecolor="#cc2222", linewidth=0.7, zorder=4))
    if d["tr"]:
        tr = np.array(d["tr"], dtype=float)
        ax.scatter(tr[:, 0] / 100, tr[:, 1] / 100, s=3, c="#2d7a2d",
                   alpha=0.5, zorder=5, linewidths=0)
    if d["sl"]:
        sl = np.array(d["sl"], dtype=float)
        ax.scatter(sl[:, 0] / 100, sl[:, 1] / 100, s=3, c="#d4a017",
                   alpha=0.8, zorder=5, linewidths=0)
    if d["tk"]:
        tk = np.array(d["tk"], dtype=float)
        ax.scatter(tk[:, 0] / 100, tk[:, 1] / 100, s=4, c="#202020",
                   alpha=0.8, zorder=6, linewidths=0)
    ax.set_xlim(0, common.CHUNK_M)
    ax.set_ylim(common.CHUNK_M, 0)
    ax.set_aspect("equal")
    ax.set_title(f"c{i}_{j} — {label}\n"
                 f"{len(d['b'])} bld / {len(d['rd'])} rd / {len(d['wa'])} wa / "
                 f"{len(d['zn'])} zn / {len(d['tr'])} tr / "
                 f"{len(d['sl'])} sl / {len(d['tk'])} tk", fontsize=11)
    ax.set_xlabel("chunk-local X (m)")
    ax.set_ylabel("chunk-local Z (m)")
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


# ================================================================= main ====
def main():
    os.makedirs(QA, exist_ok=True)
    totals = Counter()
    zone_type_counts = Counter()
    role_counts = Counter()
    road_class_counts = Counter()
    sizes = []
    empty_chunks = 0

    # ---------------- 1. chunks --------------------------------------------
    for j in range(common.GRID_N):
        for i in range(common.GRID_N):
            p = os.path.join(common.CHUNKS, f"c{i}_{j}.json.gz")
            if not os.path.exists(p):
                err(f"missing chunk c{i}_{j}")
                continue
            try:
                d = json.loads(gzip.open(p).read(), parse_constant=_no_const)
            except Exception as e:                      # noqa: BLE001
                err(f"c{i}_{j}: parse error {e}")
                continue
            validate_chunk(i, j, d)
            sizes.append(os.path.getsize(p))
            totals["b"] += len(d["b"])
            totals["rd"] += len(d["rd"])
            totals["wa"] += len(d["wa"])
            totals["zn"] += len(d["zn"])
            totals["tr"] += len(d["tr"])
            totals["sl"] += len(d["sl"])
            totals["tk"] += len(d["tk"])
            if not (d["b"] or d["rd"] or d["wa"] or d["zn"]):
                empty_chunks += 1
            for z in d["zn"]:
                zone_type_counts[int(z["t"])] += 1
            for b in d["b"]:
                role_counts[int(b["r"])] += 1
            for r in d["rd"]:
                road_class_counts[int(r["cl"])] += 1
        print(f"[05] validated chunk row j={j}", flush=True)

    # ---------------- 2. manifest ------------------------------------------
    m = common.read_manifest()
    if list(m.keys()) != common.MANIFEST_KEYS:
        err(f"manifest keys mismatch: {list(m.keys())}")
    for key, ref in [("roadClasses", common.ROAD_CLASSES),
                     ("roadWidthsM", common.ROAD_WIDTHS_M),
                     ("roles", common.ROLES), ("roofStyles", common.ROOF_STYLES),
                     ("zoneTypes", common.ZONE_TYPES),
                     ("treeKinds", common.TREE_KINDS)]:
        if m.get(key) != ref:
            err(f"manifest {key} mismatch: {m.get(key)}")
    for k in ("buildings", "roads", "waterPolys", "trees", "streetlights"):
        if k not in m.get("stats", {}):
            err(f"manifest.stats missing {k}")
    if m.get("sizeM") != 8000 or m.get("chunkSizeM") != 400 \
            or m.get("gridN") != 20:
        err("manifest size fields wrong")
    if not (-45 < m.get("rotationDeg", 0) < 45):
        err(f"manifest rotationDeg {m.get('rotationDeg')} implausible")
    if m.get("heightmap", {}).get("res") != 1024 or \
            m["heightmap"].get("unit") != "cm" or m["heightmap"].get("row0") != "north":
        err("manifest.heightmap fields wrong")
    if not m.get("sources"):
        err("manifest.sources missing")
    if m["stats"]["buildings"] != totals["b"]:
        warnings.append(f"manifest stats.buildings {m['stats']['buildings']} "
                        f"!= actual {totals['b']}")

    # ---------------- 3. heightmap -----------------------------------------
    hm_path = os.path.join(common.WORLD, "heightmap.bin")
    hm_size = os.path.getsize(hm_path)
    if hm_size != common.HM_RES * common.HM_RES * 2:
        err(f"heightmap.bin size {hm_size} != 2097152")
    hm = np.fromfile(hm_path, dtype="<u2")
    h_min_abs = m["heightmap"]["hMinAbsM"]
    h_max_rel = m["heightmap"]["hMaxRelM"]

    def elev_abs_m(lat, lon):
        x, z = common.ll_to_xz(lat, lon)
        c = min(1023, max(0, int((x + 4000) / 8000 * 1024)))
        r = min(1023, max(0, int((z + 4000) / 8000 * 1024)))
        return h_min_abs + hm[r * 1024 + c] / 100.0

    walled_elev = float(elev_abs_m(26.9239, 75.8267))
    nahar_elev = float(elev_abs_m(26.9376, 75.8153))
    if not 420 <= walled_elev <= 470:
        warnings.append(f"walled-city elevation {walled_elev:.1f} m outside "
                        "expected 430-450 band")
    if not 550 <= nahar_elev <= 720:
        warnings.append(f"Nahargarh elevation {nahar_elev:.1f} m outside "
                        "expected 600-700 band")
    if round(hm.max() / 100.0, 1) != round(float(h_max_rel), 1):
        warnings.append(f"heightmap max {hm.max()/100:.1f} m vs manifest "
                        f"hMaxRelM {h_max_rel} m")

    # ---------------- 4. landmarks ------------------------------------------
    lm = json.load(open(os.path.join(common.WORLD, "landmarks.json")))
    if lm.get("v") != 1:
        err("landmarks v != 1")
    names = [it["n"] for it in lm["items"]]
    for cn in CURATED_NAMES:
        if cn not in names:
            err(f"landmarks missing curated entry: {cn}")
    for it in lm["items"]:
        if not (-4000 <= it["x"] <= 4000 and -4000 <= it["z"] <= 4000):
            err(f"landmark outside square: {it['n']} ({it['x']},{it['z']})")
        if it["tag"] not in ("monument", "fort", "palace", "temple", "market",
                             "park", "lake", "museum", "gate", "transit",
                             "civic"):
            err(f"landmark bad tag: {it['n']} {it['tag']}")
        if not 10 <= it["hoverM"] <= 300:
            err(f"landmark bad hoverM: {it['n']} {it['hoverM']}")

    # ---------------- 5. QA plots ------------------------------------------
    plots = []
    for label, la, lo in PLOT_SAMPLES:
        x, z = common.ll_to_xz(la, lo)
        i = min(19, max(0, int((x + 4000) // 400)))
        j = min(19, max(0, int((z + 4000) // 400)))
        fn = os.path.join(QA, f"chunk_c{i}_{j}.png")
        plot_chunk(i, j, label, fn)
        plots.append(os.path.basename(fn))
        print(f"[05] plot {fn}")

    # ---------------- stats + report ----------------------------------------
    meta = common.read_meta()
    hs = meta.get("heightStats", {})
    total_size = sum(sizes) + hm_size + \
        os.path.getsize(os.path.join(common.WORLD, "minimap.png")) + \
        os.path.getsize(os.path.join(common.WORLD, "landmarks.json")) + \
        os.path.getsize(os.path.join(common.WORLD, "manifest.json"))
    fallback_pct = round(100.0 * hs.get("fallback", 0) /
                         max(1, hs.get("total", 1)), 2)
    stats = {
        "chunks": common.GRID_N ** 2,
        "emptyChunks": empty_chunks,
        "buildings": totals["b"],
        "roadsFeatureCount": m["stats"]["roads"],
        "roadPiecesInChunks": totals["rd"],
        "waterPolys": m["stats"]["waterPolys"],
        "waterPiecesInChunks": totals["wa"],
        "zonePiecesInChunks": totals["zn"],
        "trees": totals["tr"],
        "streetlights": totals["sl"],
        "rooftopTanks": totals["tk"],
        "zoneTypes": {common.ZONE_TYPES[t]: c for t, c in
                      sorted(zone_type_counts.items())},
        "roles": {common.ROLES[r]: c for r, c in sorted(role_counts.items())},
        "roadClasses": {common.ROAD_CLASSES[c]: n for c, n in
                        sorted(road_class_counts.items())},
        "heightTagCoveragePct": meta.get("heightCoveragePct", 0.0),
        "heightFallbackPct": fallback_pct,
        "hMinAbsM": h_min_abs, "hMaxRelM": h_max_rel,
        "walledCityElevM": round(walled_elev, 1),
        "nahargarhFortElevM": round(nahar_elev, 1),
        "chunkGzBytes": {"total": sum(sizes), "avg": round(sum(sizes) / 400),
                          "max": max(sizes), "min": min(sizes)},
        "totalWorldDataBytes": total_size,
        "landmarks": len(lm["items"]),
        "plots": plots,
    }
    with open(os.path.join(QA, "stats.json"), "w") as f:
        json.dump(stats, f, indent=1)

    report = {
        "checks": {
            "400_chunks_parse_schema": bool(len(errors) == 0),
            "manifest_matches_spec3": bool(not any("manifest" in e for e in errors)),
            "heightmap_2097152_bytes": bool(hm_size == 2097152),
            "elevations_plausible": bool(420 <= walled_elev <= 470
                                          and 550 <= nahar_elev <= 720),
            "landmarks_curated_complete_and_inside": bool(not any(
                "landmark" in e or "curated" in e for e in errors)),
            "qa_plots_written": bool(len(plots) == 4),
        },
        "errors": errors,
        "warnings": warnings,
        "errorCount": len(errors),
        "warningCount": len(warnings),
    }
    with open(os.path.join(QA, "validation_report.json"), "w") as f:
        json.dump(report, f, indent=1)

    # ---------------- 6. summary table --------------------------------------
    ok = len(errors) == 0
    print()
    print("=" * 66)
    print("ACCEPTANCE CHECKS")
    print("=" * 66)
    for k, v in report["checks"].items():
        print(f"  [{'PASS' if v else 'FAIL'}] {k}")
    print(f"  errors: {len(errors)}   warnings: {len(warnings)}")
    for w in warnings:
        print(f"    warn: {w}")
    print()
    print("=" * 66)
    print("LAYER SUMMARY")
    print("=" * 66)
    rows = [
        ("buildings", f"{totals['b']:,}"),
        ("roads (features / chunk pieces)", f"{m['stats']['roads']:,} / {totals['rd']:,}"),
        ("water polys (features / pieces)", f"{m['stats']['waterPolys']:,} / {totals['wa']:,}"),
        ("zone pieces", f"{totals['zn']:,}"),
        ("trees", f"{totals['tr']:,}"),
        ("streetlights", f"{totals['sl']:,}"),
        ("rooftop tanks", f"{totals['tk']:,}"),
        ("landmarks", f"{len(lm['items'])} (25 curated + "
                      f"{len(lm['items']) - 25} Overture)"),
    ]
    for k, v in rows:
        print(f"  {k:38s} {v}")
    print()
    print(f"  height-tag coverage    {stats['heightTagCoveragePct']}%  "
          f"(Overture height tag {hs.get('heightTag', 0)} + floors "
          f"{hs.get('floorsTag', 0)} of {hs.get('total', 0)} bld)")
    print(f"  height fallback        {fallback_pct}% (deterministic table)")
    print(f"  elevation abs          min {h_min_abs} m, max "
          f"{round(h_min_abs + h_max_rel, 1)} m "
          f"(hMaxRel {h_max_rel} m)")
    print(f"  walled city / Nahargarh {walled_elev:.0f} m / {nahar_elev:.0f} m abs")
    print()
    print(f"  chunks: 400 files, empty {empty_chunks}")
    print(f"  chunk gzip: total {sum(sizes)/1e6:.1f} MB, "
          f"avg {sum(sizes)/400/1024:.1f} KiB, max {max(sizes)/1024:.1f} KiB")
    print(f"  heightmap.bin {hm_size:,} B | total world data "
          f"{total_size/1e6:.2f} MB")
    print("=" * 66)
    print(f"RESULT: {'ALL CHECKS PASSED' if ok else 'ERRORS FOUND'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
