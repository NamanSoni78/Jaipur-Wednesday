#!/usr/bin/env python3
"""V0.15 Atlas-V2 facade injection — orchestrator pass.

W12 shipped 6 new facade families + 2 new roof tiles. The area agents'
rule passes were written against the V1 atlas (they didn't have the new
tiles), so after the fleet merge this pass distributes the new materials
across the city for anti-repetition variety, calibrated per-district.

Run:  python3 scripts/pipeline/areas/v015_apply_atlas2.py [--dry-run]
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RULES = os.path.join(HERE)

# Per-area rule docs. Every rule is a light-touch probability pass —
# nothing repeats, nothing overlaps areas (07_area_overrides enforces
# chunk ownership anyway).
PASSES = {
    "a3": {
        "v": 1, "area": "a3",
        "_comment": "V0.15 Atlas V2 injection: Walled City crown — deep pinks, old-city decay, marble ceremonial core, indigo bazaar shutters, terracotta temple roofs.",
        "rules": [
            {"id": "v15-a3-pink-deep",
             "_c": "12% of plain pink walls deepen to terracotta-pink stone courses",
             "match": {"tile": ["pink_plain", "pink_plain_v2"], "p": 0.12},
             "ops": {"t": "pink_deep"}},
            {"id": "v15-a3-decay",
             "_c": "5% weathered patched plaster (old city fabric)",
             "match": {"tile": ["pink_plain"], "p": 0.05},
             "ops": {"t": "plaster_decay"}},
            {"id": "v15-a3-marble-core",
             "_c": "marble-inlay ceremonial core around City Palace",
             "match": {"worldRect": [950, 1340, 1150, 1500], "p": 0.45,
                        "minAreaM2": 25},
             "ops": {"t": "marble_inlay"}},
            {"id": "v15-a3-indigo-shops",
             "_c": "indigo rolling-shutter shopfronts on bazaar + arterial fronts (old-city market streets are Overture class 5-6)",
             "match": {"nearRoad": {"maxM": 12, "classes": [1, 2, 3, 5, 6]},
                        "p": 0.10, "minH": 6},
             "ops": {"g": "indigo_shop"}},
            {"id": "v15-a3-terracotta",
             "_c": "12% curved clay barrel roofs",
             "match": {"p": 0.12},
             "ops": {"rt": "terracotta_tile"}},
        ],
    },
    "a4": {
        "v": 1, "area": "a4",
        "_comment": "V0.15: Brahmapuri mohallas — peeling lime-wash brick, weathered plaster.",
        "rules": [
            {"id": "v15-a4-painted",
             "match": {"p": 0.07, "maxH": 12},
             "ops": {"t": "painted_brick"}},
            {"id": "v15-a4-decay",
             "match": {"p": 0.06, "maxH": 9},
             "ops": {"t": "plaster_decay"}},
        ],
    },
    "a5": {
        "v": 1, "area": "a5",
        "_comment": "V0.15: industrial belt — peeling-brick godowns, decayed worker housing, stained RCC slabs.",
        "rules": [
            {"id": "v15-a5-godown-brick",
             "match": {"p": 0.12, "maxH": 8},
             "ops": {"t": "painted_brick"}},
            {"id": "v15-a5-housing-decay",
             "match": {"p": 0.10, "maxH": 8},
             "ops": {"t": "plaster_decay"}},
            {"id": "v15-a5-concrete",
             "match": {"p": 0.10},
             "ops": {"rt": "concrete_stained"}},
        ],
    },
    "a6": {
        "v": 1, "area": "a6",
        "_comment": "V0.15: railway/Civil Lines — colonial decay, civic modernism, RCC.",
        "rules": [
            {"id": "v15-a6-colonial-decay",
             "match": {"p": 0.08, "minH": 4},
             "ops": {"t": "plaster_decay"}},
            {"id": "v15-a6-civic-modern",
             "match": {"p": 0.06, "minH": 8},
             "ops": {"t": "tile_modern"}},
            {"id": "v15-a6-concrete",
             "match": {"p": 0.08},
             "ops": {"rt": "concrete_stained"}},
        ],
    },
    "a7": {
        "v": 1, "area": "a7",
        "_comment": "V0.15: C-Scheme — peeling bungalow brick, institutional tile-clad modernism.",
        "rules": [
            {"id": "v15-a7-bungalow-brick",
             "match": {"p": 0.08, "maxH": 9},
             "ops": {"t": "painted_brick"}},
            {"id": "v15-a7-institutional-modern",
             "match": {"p": 0.10, "role": [3, 4, 5]},
             "ops": {"t": "tile_modern"}},
            {"id": "v15-a7-concrete",
             "match": {"p": 0.08},
             "ops": {"rt": "concrete_stained"}},
        ],
    },
    "a8": {
        "v": 1, "area": "a8",
        "_comment": "V0.15: lakefront/dense-east mix.",
        "rules": [
            {"id": "v15-a8-brick",
             "match": {"p": 0.06},
             "ops": {"t": "painted_brick"}},
            {"id": "v15-a8-decay",
             "match": {"p": 0.05, "maxH": 9},
             "ops": {"t": "plaster_decay"}},
        ],
    },
    "a9": {
        "v": 1, "area": "a9",
        "_comment": "V0.15: Galtaji east — marble temple dressing, village decay.",
        "rules": [
            {"id": "v15-a9-galta-marble",
             "_c": "marble dressing on Galtaji temple outbuildings (hero GLB owns the main shrine)",
             "match": {"worldRect": [3720, 1300, 3890, 1460], "p": 0.40,
                        "minAreaM2": 40},
             "ops": {"t": "marble_inlay"}},
            {"id": "v15-a9-village-decay",
             "match": {"p": 0.06, "maxH": 8},
             "ops": {"t": "plaster_decay"}},
            {"id": "v15-a9-terracotta",
             "match": {"p": 0.08},
             "ops": {"rt": "terracotta_tile"}},
        ],
    },
    "a10": {
        "v": 1, "area": "a10",
        "_comment": "V0.15: SE dense core — brick housing stock, modern commercial, indigo shutters, clay roofs.",
        "rules": [
            {"id": "v15-a10-brick",
             "match": {"p": 0.08, "maxH": 12},
             "ops": {"t": "painted_brick"}},
            {"id": "v15-a10-modern",
             "match": {"p": 0.06, "minH": 9},
             "ops": {"t": "tile_modern"}},
            {"id": "v15-a10-indigo",
             "_c": "indigo shutter accent on W10's artery fronts (16m = W10 artery distance)",
             "match": {"nearRoad": {"maxM": 16, "classes": [1, 2]},
                        "p": 0.15, "minH": 6},
             "ops": {"g": "indigo_shop"}},
            {"id": "v15-a10-terracotta",
             "match": {"p": 0.10, "maxH": 10},
             "ops": {"rt": "terracotta_tile"}},
        ],
    },
}


def main():
    dry = "--dry-run" in sys.argv
    for area, doc in PASSES.items():
        path = os.path.join(RULES, f"v015_{area}_atlas2.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(doc, f, indent=1)
        print(f"[v015] {area}: {'DRY-RUN' if dry else 'APPLY'} {os.path.basename(path)}")
        cmd = ["python3", os.path.join(ROOT, "scripts", "pipeline",
                                      "07_area_overrides.py"),
               "--area", area, "--rules", path]
        if dry:
            cmd.append("--dry-run")
        r = subprocess.run(cmd, capture_output=True, text=True)
        tail = "\n".join(r.stdout.strip().splitlines()[-4:])
        print(tail)
        if r.returncode != 0:
            print(r.stderr[-800:])
            sys.exit(f"pass {area} failed")


if __name__ == "__main__":
    main()
