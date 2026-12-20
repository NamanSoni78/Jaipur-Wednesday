#!/usr/bin/env python3
"""Sync exact SHA-256 hashes and Quality Upgrade Pass v3 vision notes into vision-ledger.jsonl."""
import hashlib, json
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
LEDGER = REPO / "fleet/part6/w4/vision-ledger.jsonl"

UPDATES = {
    "cam06_c6_12_headgevar_circle": (4, "C-04 killed (v3): garden_lawn_bed.a pink gumdrop spheres replaced with natural clipped green botanical hedges; protruding green kota slabs near fountain removed; grounded chai stall posts & street life confirmed. Engine flat (v0.22)."),
    "cam17_c8_13_sindhi_concourse": (4, "C-05 killed (v3): stray matka/bucket/tap props removed; grounded heritage lamp, planter & transit concourse autos added. Engine flat (v0.22)."),
    "wg_choti_fountain": (5, "C-07 killed (v3): awkward blue-cone water spike replaced with authentic white marble lotus bowl, cascading water collar & gilded kalash spire finial; all 4 chhatris solidly grounded. Engine flat (v0.22)."),
    "lm_city_palace_mubarak": (5, "C-03 killed (v3): mubarak_mahal.a LOD1 upgraded with 3-column ground-floor marble colonnade, 4-bay marble-piered recessed upper veranda & 5 grounded rooftop chhatris; all 6 foreground protruding green kota slabs removed from courtyard and replaced with symmetric benches & bougainvillea. Engine flat (v0.22)."),
    "lm_hawa_mahal_east": (4, "C-01/C-02 killed (v3): z21 0 qa_zones errors; softened courtyard sandstone; crowning bangaldar pavilion & 4 chhatris shifted forward (z=+0.45) within tri budgets. Engine flat (v0.22)."),
    "p04_johari_bazaar": (5, "C-11 killed (v3): both extreme-edge close-up pots removed (zero white cards anywhere); deep warm shaded arcade interiors, symmetric cast-iron benches, grounded CNG autos, curb scooters & festoon hanger rods confirmed. Engine flat (v0.22)."),
    "hero_01_meera_hospital": (5, "C-12 killed (v3): stray green kota_2x2m slab on left asphalt road 100% removed; z27 floating roads cut 3.28%->0.48%; spotless paved forecourt, ambulance, bench & Ashoka tree. Engine flat (v0.22)."),
    "st_07_chandpole_bazaar": (5, "C-13 killed (v3): all 6 protruding green kota slabs & thin-pole floating-look umbrella removed; grounded Jaipur corner with CNG auto, scooter, cast-iron bench, heritage lamp, Ashoka trees & bougainvillea. Engine flat (v0.22)."),
}

lines = [ln for ln in LEDGER.read_text().splitlines() if ln.strip()]
out = []
updated = 0
for ln in lines:
    row = json.loads(ln)
    if row.get("kind") == "after" and row.get("camera") in UPDATES:
        fp = REPO / row["file"]
        row["sha256"] = hashlib.sha256(fp.read_bytes()).hexdigest()
        score, notes = UPDATES[row["camera"]]
        row["rubric_score"] = score
        row["notes"] = notes
        updated += 1
    out.append(json.dumps(row))

LEDGER.write_text("\n".join(out) + "\n")
print(f"Synced {updated} after rows in {LEDGER.relative_to(REPO)}")
