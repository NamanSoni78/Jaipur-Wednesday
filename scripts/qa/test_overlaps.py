#!/usr/bin/env python3
"""test_overlaps.py — W11 BUG-0024 overlap deduplication QA harness.

Imports dedup_chunk_buildings() directly from scripts/pipeline/02_chunks.py,
measures pairwise building overlaps (>= 1.0 m^2, mh == 0) across all 400 chunks
BEFORE and AFTER dedup (in memory; never mutates public/world/chunks/),
verifies idempotency on pass 2, spot-checks 5 famous Jaipur blocks, and writes
per-chunk counts to research/qa/w11-overlaps.json.
"""
import glob
import gzip
import importlib.util
import json
import os
import sys
import time
import shapely

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
spec = importlib.util.spec_from_file_location("chunks_mod", os.path.join(ROOT, "scripts/pipeline/02_chunks.py"))
chunks_mod = importlib.util.module_from_spec(spec)
sys.path.insert(0, os.path.join(ROOT, "scripts/pipeline"))
spec.loader.exec_module(chunks_mod)


def count_overlaps(bs, min_overlap_m2=1.0):
    polys = []
    for b in bs:
        if b.get("mh", 0) > 0:
            continue
        p = b.get("p", [])
        if len(p) < 6:
            continue
        g = shapely.Polygon([(p[k] / 100.0, p[k + 1] / 100.0) for k in range(0, len(p), 2)])
        if not g.is_valid:
            g = chunks_mod._largest_poly(shapely.make_valid(g))
        if g is not None and g.area >= 4.0:
            polys.append(g)
    if len(polys) < 2:
        return 0
    tree = shapely.STRtree(polys)
    left, right = tree.query(polys, predicate="intersects")
    c = 0
    for a, b_idx in zip(left, right):
        if a < b_idx and polys[a].intersection(polys[b_idx]).area >= min_overlap_m2:
            c += 1
    return c


def main():
    t0 = time.time()
    files = sorted(glob.glob(os.path.join(ROOT, "public/world/chunks/c*_*.json.gz")))
    famous = {
        "c12_13": "City Palace",
        "c13_13": "Hawa Mahal / Johari Bazaar North",
        "c13_14": "Johari Bazaar South",
        "c12_14": "Bapu Bazaar",
        "c11_15": "MI Road",
    }

    before_total = after_total = 0
    dropped_total = trimmed_total = 0
    idempotent_ok = True
    per_chunk = {}
    famous_report = {}

    for fp in files:
        cid = os.path.basename(fp).replace(".json.gz", "")
        with gzip.open(fp, "rt", encoding="utf-8") as f:
            ch = json.load(f)
        bs = ch.get("b", [])
        if len(bs) < 2:
            continue
        ov0 = count_overlaps(bs)
        bs1, d1, t1 = chunks_mod.dedup_chunk_buildings(bs)
        ov1 = count_overlaps(bs1)
        before_total += ov0
        after_total += ov1
        dropped_total += d1
        trimmed_total += t1
        if d1 or t1 or ov0:
            per_chunk[cid] = {
                "before_overlaps": ov0,
                "after_overlaps": ov1,
                "dropped": d1,
                "trimmed": t1,
            }
        if cid in famous:
            bs2, d2, t2 = chunks_mod.dedup_chunk_buildings(bs1)
            if d2 != 0 or t2 != 0 or bs2 != bs1:
                idempotent_ok = False
            famous_report[cid] = {
                "label": famous[cid],
                "buildings_before": len(bs),
                "buildings_after": len(bs1),
                "overlaps_before": ov0,
                "overlaps_after": ov1,
                "dropped": d1,
                "trimmed": t1,
                "idempotent": (d2 == 0 and t2 == 0),
            }

    resolved_pct = 100.0 * (before_total - after_total) / max(1, before_total)
    report = {
        "chunks_scanned": len(files),
        "overlaps_before": before_total,
        "overlaps_after": after_total,
        "resolved_pct": round(resolved_pct, 2),
        "buildings_dropped": dropped_total,
        "buildings_trimmed": trimmed_total,
        "idempotent_pass2": idempotent_ok,
        "famous_blocks": famous_report,
        "per_chunk": per_chunk,
    }
    out_path = os.path.join(ROOT, "research/qa/w11-overlaps.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"Elapsed: {time.time() - t0:.1f}s | Chunks: {len(files)}")
    print(f"Overlaps BEFORE: {before_total} -> AFTER: {after_total} ({resolved_pct:.2f}% resolved)")
    print(f"Dropped: {dropped_total} | Trimmed: {trimmed_total} | Idempotent: {idempotent_ok}")
    print("Famous blocks:")
    for cid, info in famous_report.items():
        print(f"  {cid} ({info['label']}): {info['overlaps_before']} -> {info['overlaps_after']} (drop={info['dropped']}, trim={info['trimmed']})")
    passed = resolved_pct >= 95.0 and idempotent_ok
    print(f"OVERLAP QA: {'PASS' if passed else 'FAIL'}")
    if not passed:
        sys.exit(1)


if __name__ == "__main__":
    main()
