#!/usr/bin/env python3
"""Sync exact SHA-256 hashes and Quality Upgrade Pass v2 vision notes into vision-ledger.jsonl."""
import hashlib, json
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
LEDGER = REPO / "fleet/part6/w4/vision-ledger.jsonl"

UPDATES = {
    "lm_chandpol_gate_west": (4, "C-06 killed (v2): ALL 6 remaining mid-road heritage.fort.* wreckage blocks wiped from z20/c10_13; chandpol_pavilion.a chhatri pillars grounded; clean cobblestone plaza with green CNG auto, scooters & bougainvillea. Engine flat (v0.22)."),
    "lm_city_palace_mubarak": (5, "C-03 killed (v2): mubarak_mahal.a LOD1 upgraded within <=1000 tris to include 5 grounded rooftop chhatris, 4 ground-floor perimeter marble columns & 4 wide dark recessed upper-floor arched veranda bays. Engine flat (v0.22)."),
    "lm_hawa_mahal_east": (4, "C-01/C-02 killed (v2): z21 0 qa_zones errors; softened courtyard sandstone; crowning bangaldar pavilion & chhatris added within tri budgets + plaza edge framing (note: crown sits slightly behind front parapet at low street pitch). Engine flat (v0.22)."),
    "lm07_ram_niwas_gate": (5, "C-08 killed (v2): ram_niwas_garden_gate.a rebuilt with open wrought-iron bars, gold spear finials & twin crowning marble chhatris; both mi_road_icecream_kiosk.a stalls upgraded with grounded posts, striped fabric awnings & blue glass freezers. Engine flat (v0.22)."),
    "st01_c14_12_miroad_w": (4, "C-09 killed (v2): all 3 chunky protruding green kota_2x5m slabs removed from sloped MI Road; clean street edge with green CNG auto, scooter, young Ashoka & bougainvillea. Engine flat (v0.22)."),
    "p01_albert_hall": (5, "C-10 killed (v2): albert_hall_pavilion.a flat pale mat=4 rectangles replaced with deep dark recessed Indo-Saracenic arched colonnade piers & terracotta cornices; park lamp moved OFF asphalt onto symmetric Ram Niwas hillside verges with Ashoka trees & bougainvillea. Engine flat (v0.22)."),
    "p04_johari_bazaar": (4, "C-11 killed (v2): bazaar_arcade_bay.a blinding cream backs replaced with deep warm shaded shop openings; p6w4_fix marigold pots & mid-lane fruit table removed; grounded CNG autos, curb scooters & umbrella added. Engine flat (v0.22)."),
    "hero_01_meera_hospital": (4, "C-12 killed (v2): z27 floating road slabs cut 3.28%->0.48%; clean paved forecourt with ambulance, bench & Ashoka tree (1 legacy slab on far-left road edge x<-1278 queued for Phase 1). Engine flat (v0.22)."),
    "st_07_chandpole_bazaar": (4, "C-13 killed (v2): all 6 protruding green kota_2x5m slabs & awkward fruit table removed from z27/c9_14; lively Jaipur corner with green CNG auto, scooter, shaded umbrella, heritage lamp, Ashoka trees & bougainvillea. Engine flat (v0.22)."),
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
