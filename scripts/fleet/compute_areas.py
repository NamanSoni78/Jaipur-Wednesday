#!/usr/bin/env python3
"""Fleet area manifest — divide the 20x20 chunk grid into 10 ownership areas.

The 10 areas TILE the grid exactly (400 chunks, no overlap, no gaps) so ten
parallel agents can own disjoint chunk files and their PRs merge cleanly.
Output: public/world/areas.json + a printed stats table used by
fleet/work1..work10.md.

Also assigns every landmarks.json item to its area (for per-area hero lists).

Run:  python3 scripts/fleet/compute_areas.py
"""
from __future__ import annotations

import gzip
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")
GRID = 20


def rect(i0, i1, j0, j1):
    return [(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]


# (id, display name, focus, chunk rectangles) — tiles the full 20x20 grid.
AREAS = [
    ("a1", "Nahargarh Ridge & Northwest Wilds",
     "Fort ring walls, Aravalli ridge + forest, hill roads, scrubland; "
     "terrain-driven area (few buildings, huge landscape work)",
     rect(0, 9, 0, 8) + rect(7, 9, 9, 9) + rect(8, 9, 10, 11)),
    ("a2", "Jaigarh, Kanak Vrindavan & Man Sagar North",
     "Jaigarh fort walls/towers, Kanak Vrindavan gardens, Man Sagar north "
     "shore, Nahargarh Biological Park, northeast villages",
     rect(10, 19, 0, 4) + [(10, 5), (10, 6), (10, 7), (11, 5), (11, 6), (11, 7)]),
    ("a3", "Walled City — the Pink City Crown",
     "Hawa Mahal, City Palace, Jantar Mantar, both Chaupars, Johari/Bapu/"
     "Tripolia bazaars, all gates, MI Road, Ram Niwas, Albert Hall, Zoo",
     rect(10, 13, 13, 18)),
    ("a4", "Brahmapuri, Gaitor & North-Central",
     "Gaitor ki Chhatriyan, Govind Dev Ji, Subhash Chowk, north-central "
     "residential fabric between the ridge and the old city",
     rect(10, 14, 8, 12)),
    ("a5", "Northwest Industrial Belt",
     "Shastri Nagar, Sudama Nagar, Hawa Sadak: tin-shed workshops, "
     "warehouses, industrial brick + mixed worker housing",
     rect(0, 6, 9, 9) + rect(0, 7, 10, 11) + rect(0, 9, 12, 12)),
    ("a6", "Railway, Civil Lines & Ajmer Road Corridor",
     "Jaipur Junction railway lands, Civil Lines, Bani Park west, Ajmer Road "
     "commercial strip",
     rect(0, 9, 13, 17)),
    ("a7", "South Jaipur & C-Scheme",
     "Statue Circle, Central Park, MGD school zone, southern residential "
     "blocks, hospitals (Surya, Sevyam)",
     rect(0, 9, 18, 19) + rect(10, 13, 19, 19)),
    ("a8", "Man Sagar South, Brahmapuri East & Jhotwara East",
     "Lake south shore + causeway, dense east residential (flats, markets), "
     "transport edge",
     rect(12, 16, 5, 7) + rect(15, 16, 8, 12)),
    ("a9", "Galtaji & the Eastern Edge",
     "Galtaji temple complex, eastern villages + residential sprawl to the "
     "world border",
     rect(17, 19, 5, 19)),
    ("a10", "Southeast Dense Core",
     "Dense modern SE residential (Malviya-side): apartment blocks, markets, "
     "schools — highest repetition risk, needs richest palette rules",
     rect(14, 16, 13, 19)),
]


def main():
    # tiling verification
    seen = {}
    for aid, name, _f, chunks in AREAS:
        for c in chunks:
            if c in seen:
                raise SystemExit(f"OVERLAP {c} in {aid} and {seen[c]}")
            seen[c] = aid
    missing = [(i, j) for i in range(GRID) for j in range(GRID) if (i, j) not in seen]
    if missing:
        raise SystemExit(f"GAPS: {missing}")

    landmarks = json.load(open(os.path.join(ROOT, "public", "world", "landmarks.json")))

    out = {"v": 1, "areas": []}
    grid_letters = {}
    print(f"{'id':<4}{'chunks':>7}{'builds':>8}  name")
    for aid, name, focus, chunks in AREAS:
        n = 0
        for (i, j) in chunks:
            with gzip.open(os.path.join(CHUNKS, f"c{i}_{j}.json.gz"), "rt") as fh:
                n += len(json.load(fh).get("b", []))
        lm = []
        for it in landmarks["items"]:
            ci = int((it["x"] + 4000) // 400)
            cj = int((it["z"] + 4000) // 400)
            if (ci, cj) in chunks:
                lm.append({"n": it["n"], "tag": it["tag"], "x": it["x"], "z": it["z"],
                           "hoverM": it.get("hoverM", 50)})
        out["areas"].append({
            "id": aid, "name": name, "focus": focus, "chunkCount": len(chunks),
            "buildings": n, "chunks": [f"c{i}_{j}" for (i, j) in chunks],
            "landmarks": lm,
        })
        print(f"{aid:<4}{len(chunks):>7}{n:>8}  {name}  ({len(lm)} landmarks)")
        for (i, j) in chunks:
            grid_letters[(i, j)] = chr(ord("a") + int(aid[1:]) - 1)  # a1->a ... a10->j

    with open(os.path.join(ROOT, "public", "world", "areas.json"), "w") as fh:
        json.dump(out, fh, indent=1)

    print("\n(a=a1, b=a2, c=a3, d=a4, e=a5, f=a6, g=a7, h=a8, i=a9, j=a10)")
    print("\n    i:  " + " ".join(str(i).ljust(2) for i in range(GRID)))
    for j in range(GRID):
        row = []
        for i in range(GRID):
            row.append(grid_letters[(i, j)].ljust(2))
        print(f"  j={j:2d}: " + " ".join(row))
    print("\nwrote public/world/areas.json")


if __name__ == "__main__":
    main()
