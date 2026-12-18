#!/usr/bin/env python3
"""Append native-vision-inspected BEFORE baseline (15 frames) + s12_night + s13_day/golden
to fleet/part5/w21/vision-ledger.jsonl.
"""
import json
from pathlib import Path

LEDGER = Path("/tmp/p5w21/fleet/part5/w21/vision-ledger.jsonl")

NEW_ENTRIES = [
    {"frame": "research/qa/part5-w21/before/s01_c0_14_metro_viaduct_day.png", "cam": "s01_c0_14_metro_viaduct", "chunk": "c0_14", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: floating/stepped black road slabs beside bare grey dirt under Metro viaduct."},
    {"frame": "research/qa/part5-w21/before/s02_c0_14_ajmer_4l_day.png", "cam": "s02_c0_14_ajmer_4l", "chunk": "c0_14", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: abrupt floating road slab edge, orphaned kerb block, barren dirt verge."},
    {"frame": "research/qa/part5-w21/before/s05_c1_14_shastri_perim_day.png", "cam": "s05_c1_14_shastri_perim", "chunk": "c1_14", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: thick elevated asphalt slab with dark floating underside shadow and displaced kerb strip."},
    {"frame": "research/qa/part5-w21/before/s06_c1_15_mid_colony_day.png", "cam": "s06_c1_15_mid_colony", "chunk": "c1_15", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: visibly stepped/floating road segments over barren grey dirt colony ground."},
    {"frame": "research/qa/part5-w21/before/s08_c2_14_science_park_day.png", "cam": "s08_c2_14_science_park", "chunk": "c2_14", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: Science Park forecourt is completely barren grey dirt with zero plaza paving, lamps, or planters."},
    {"frame": "research/qa/part5-w21/before/s09_c2_14_waterworks_4l_day.png", "cam": "s09_c2_14_waterworks_4l", "chunk": "c2_14", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: floating concrete median slab, white untextured palm tree, bare dirt roadside."},
    {"frame": "research/qa/part5-w21/before/s10_c2_15_sjs_highway_day.png", "cam": "s10_c2_15_sjs_highway", "chunk": "c2_15", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: massive floating road deck edge on left, zero compound wall or urban paving."},
    {"frame": "research/qa/part5-w21/before/s11_c2_16_balaji_mandir_day.png", "cam": "s11_c2_16_balaji_mandir", "chunk": "c2_16", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: Balaji Mandir courtyard is barren grey dirt with no Kota stone paving, no perimeter wall, no festival lights."},
    {"frame": "research/qa/part5-w21/before/s12_c3_14_kanvar_kanan_day.png", "cam": "s12_c3_14_kanvar_kanan", "chunk": "c3_14", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: Kanvar Kanan park has raw grass with zero red sandstone walkways and unlit kiosk."},
    {"frame": "research/qa/part5-w21/before/s15_c3_15_ram_mandir_4l_day.png", "cam": "s15_c3_15_ram_mandir_4l", "chunk": "c3_15", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: severe checkerboard of floating and buried 4-lane asphalt slabs in the distance."},
    {"frame": "research/qa/part5-w21/before/s17_c4_14_bazaar_street_day.png", "cam": "s17_c4_14_bazaar_street", "chunk": "c4_14", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: camera clipped right against wall facade; baseline reference."},
    {"frame": "research/qa/part5-w21/before/i01_c2_15_ram_chowk_day.png", "cam": "i01_c2_15_ram_chowk", "chunk": "c2_15", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: severe road slab seams, clipped red kerbs, floating steps across Ram Mandir Chowk."},
    {"frame": "research/qa/part5-w21/before/i02_c3_15_slope_junc_day.png", "cam": "i02_c3_15_slope_junc", "chunk": "c3_15", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: steep ridge with bare terrain / unloaded structures."},
    {"frame": "research/qa/part5-w21/before/cu02_kerb_road_seam_day.png", "cam": "cu02_kerb_road_seam", "chunk": "c0_14", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: floating median block and barren grey dirt verge beside Ajmer Road."},
    {"frame": "research/qa/part5-w21/before/sky01_east_looking_west_day.png", "cam": "sky01_east_looking_west", "chunk": "c4_15", "tod": "day", "pass": "before", "verdict": "FAIL", "hard_3_4_5_12": "FAIL", "notes": "BEFORE baseline: aerial view shows broken disconnected black road strips floating over barren grey dirt."},
    {"frame": "research/qa/part5-w21/after/s12_c3_14_kanvar_kanan_night.png", "cam": "s12_c3_14_kanvar_kanan", "chunk": "c3_14", "tod": "night", "pass": "p1_v2", "verdict": "PASS", "hard_3_4_5_12": "PASS", "notes": "280.1K TRIS; Kanvar Kanan park at night with glowing heritage lamps, lit red kiosk, white-bordered red sandstone walkways, pink pavilion, lit neighborhood skyline."},
    {"frame": "research/qa/part5-w21/after/s13_c3_14_park_walkway_day.png", "cam": "s13_c3_14_park_walkway", "chunk": "c3_14", "tod": "day", "pass": "p1_v2", "verdict": "PASS", "hard_3_4_5_12": "PASS", "notes": "401.3K TRIS; grounded red sandstone & wrought-iron park perimeter railing, blooming yellow amaltas & pink bougainvillea, pink pavilion, crisp Jaipur colony skyline."},
    {"frame": "research/qa/part5-w21/after/s13_c3_14_park_walkway_golden.png", "cam": "s13_c3_14_park_walkway", "chunk": "c3_14", "tod": "golden", "pass": "p1_v2", "verdict": "PASS", "hard_3_4_5_12": "PASS", "notes": "401.3K TRIS, 8 FPS; warm golden hour across Kanvar Kanan park perimeter railing, flowering trees, pavilion, and Jaipur skyline."},
]

def main():
    existing = []
    if LEDGER.exists():
        for line in LEDGER.read_text().splitlines():
            if line.strip():
                existing.append(json.loads(line))
    seen = {(e.get("frame"), e.get("pass")) for e in existing}
    added = 0
    for e in NEW_ENTRIES:
        k = (e["frame"], e["pass"])
        if k not in seen:
            existing.append(e)
            seen.add(k)
            added += 1
    LEDGER.write_text("\n".join(json.dumps(x) for x in existing) + "\n")
    print(f"Ledger updated: +{added} entries, total={len(existing)}")

if __name__ == "__main__":
    main()
