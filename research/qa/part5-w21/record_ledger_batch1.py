#!/usr/bin/env python3
"""Append native-vision-inspected Pass-1 V2.1 verdicts (batch 1) to fleet/part5/w21/vision-ledger.jsonl.
Every entry corresponds 1-to-1 to a real PNG inspected via view_file.
"""
import json
from pathlib import Path

LEDGER = Path("/tmp/p5w21/fleet/part5/w21/vision-ledger.jsonl")

NEW_ENTRIES = [
    {
        "frame": "research/qa/part5-w21/after/s01_c0_14_metro_viaduct_day.png",
        "cam": "s01_c0_14_metro_viaduct", "chunk": "c0_14", "tod": "day", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "Jaipur Metro Orange Line viaduct girder & pier visible over 4-lane Ajmer Road with white lane markings, twin highway lights, and roadside commercial blocks; zero buried/floating defects."
    },
    {
        "frame": "research/qa/part5-w21/after/s01_c0_14_metro_viaduct_night.png",
        "cam": "s01_c0_14_metro_viaduct", "chunk": "c0_14", "tod": "night", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "Readable twilight night under Metro Orange Line girder; warm twin highway lights and lit Ajmer Road corridor below; zero buried/floating defects."
    },
    {
        "frame": "research/qa/part5-w21/after/s02_c0_14_ajmer_4l_day.png",
        "cam": "s02_c0_14_ajmer_4l", "chunk": "c0_14", "tod": "day", "pass": "p1_v2",
        "verdict": "FAIL", "hard_3_4_5_12": "FAIL",
        "notes": "Snapped at 41.3K TRIS (7G/34T) before c0_14 buildings/props finished uploading; interlocking paver ground looks clean but foreground highway structures missing — queued for r2 re-capture."
    },
    {
        "frame": "research/qa/part5-w21/after/s02_c0_14_ajmer_4l_golden.png",
        "cam": "s02_c0_14_ajmer_4l", "chunk": "c0_14", "tod": "golden", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "81.7K TRIS; warm Jaipur dusk sky over Ajmer Road 4-lane corridor, red-bordered interlocking paver verge, green highway gantry, rebuilt Indian delivery motorcycle, and commercial frontage."
    },
    {
        "frame": "research/qa/part5-w21/after/s02_c0_14_ajmer_4l_night.png",
        "cam": "s02_c0_14_ajmer_4l", "chunk": "c0_14", "tod": "night", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "69.9K TRIS; readable night highway scene with glowing 3-story commercial windows, green highway gantry, black-and-white painted kerbs, red-bordered footpaths, and two rebuilt motorcycles."
    },
    {
        "frame": "research/qa/part5-w21/after/s03_c0_15_service_lane_day.png",
        "cam": "s03_c0_15_service_lane", "chunk": "c0_15", "tod": "day", "pass": "p1_v2",
        "verdict": "FAIL", "hard_3_4_5_12": "FAIL",
        "notes": "Snapped at 62.1K TRIS (11G/30T, P0) before c0_15 buildings uploaded — queued for r2 re-capture."
    },
    {
        "frame": "research/qa/part5-w21/after/s03_c0_15_service_lane_golden.png",
        "cam": "s03_c0_15_service_lane", "chunk": "c0_15", "tod": "golden", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "129.9K TRIS; warm golden sunset over c0_15 service lane with cream/terracotta Jaipur colony buildings, planters, road centerline dashes, and clean horizon."
    },
    {
        "frame": "research/qa/part5-w21/after/s03_c0_15_service_lane_night.png",
        "cam": "s03_c0_15_service_lane", "chunk": "c0_15", "tod": "night", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "154.3K TRIS; readable night residential corridor with warm lit windows across colony blocks and warm amber streetlight pool on service lane."
    },
    {
        "frame": "research/qa/part5-w21/after/s04_c0_16_colony_road_day.png",
        "cam": "s04_c0_16_colony_road", "chunk": "c0_16", "tod": "day", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "92.0K TRIS; crisp daylight view of Jaipur terracotta and pastel colony houses with grounded plinths on interlocking stone pavers, windows, chajjas, balcony, and road centerline."
    },
    {
        "frame": "research/qa/part5-w21/after/s04_c0_16_colony_road_golden.png",
        "cam": "s04_c0_16_colony_road", "chunk": "c0_16", "tod": "golden", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "69.9K TRIS; warm golden hour light across c0_16 colony houses, clean paver ground, zero burial/floating."
    },
    {
        "frame": "research/qa/part5-w21/after/s04_c0_16_colony_road_night.png",
        "cam": "s04_c0_16_colony_road", "chunk": "c0_16", "tod": "night", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "50.8K TRIS, 14 FPS; warm glowing ground- and upper-floor windows on terracotta colony facade, readable twilight street."
    },
    {
        "frame": "research/qa/part5-w21/after/s05_c1_14_shastri_perim_day.png",
        "cam": "s05_c1_14_shastri_perim", "chunk": "c1_14", "tod": "day", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "96.8K TRIS; grounded terracotta/cream colony blocks, parked bicycle, flat asphalt slab ahead, green park verge, clear blue sky."
    },
    {
        "frame": "research/qa/part5-w21/after/s05_c1_14_shastri_perim_golden.png",
        "cam": "s05_c1_14_shastri_perim", "chunk": "c1_14", "tod": "golden", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "63.5K TRIS; golden dusk light hitting Jaipur Shastri Nagar perimeter residential blocks, bicycle, and road."
    },
    {
        "frame": "research/qa/part5-w21/after/s05_c1_14_shastri_perim_night.png",
        "cam": "s05_c1_14_shastri_perim", "chunk": "c1_14", "tod": "night", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "92.0K TRIS; warm lit apartment window and streetlight glow along Shastri Nagar perimeter street at night."
    },
    {
        "frame": "research/qa/part5-w21/after/s06_c1_15_mid_colony_day.png",
        "cam": "s06_c1_15_mid_colony", "chunk": "c1_15", "tod": "day", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "50.4K TRIS, 11 FPS; Sindhi Colony / Waterworks Road residential cluster on interlocking pavers, bus stop paver apron, parked auto-rickshaws in distance."
    },
    {
        "frame": "research/qa/part5-w21/after/s06_c1_15_mid_colony_golden.png",
        "cam": "s06_c1_15_mid_colony", "chunk": "c1_15", "tod": "golden", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "77.6K TRIS; warm sunset over Sindhi Colony houses, red-bordered bus stop paver apron, autos in background."
    },
    {
        "frame": "research/qa/part5-w21/after/s06_c1_15_mid_colony_night.png",
        "cam": "s06_c1_15_mid_colony", "chunk": "c1_15", "tod": "night", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "77.6K TRIS; warm illuminated colony windows and amber street pool along Waterworks Road."
    },
    {
        "frame": "research/qa/part5-w21/after/s07_c1_16_gayatri_approach_day.png",
        "cam": "s07_c1_16_gayatri_approach", "chunk": "c1_16", "tod": "day", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "177.4K TRIS; crisp Gayatri colony street with maroon Indian delivery scooter, blue water drum, street tap, dustbin, and grounded terracotta/ochre houses on interlocking pavers."
    },
    {
        "frame": "research/qa/part5-w21/after/s07_c1_16_gayatri_approach_golden.png",
        "cam": "s07_c1_16_gayatri_approach", "chunk": "c1_16", "tod": "golden", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "106.5K TRIS; warm dusk light over Gayatri colony street, delivery scooter, street props, and Jaipur residential skyline."
    },
    {
        "frame": "research/qa/part5-w21/after/s07_c1_16_gayatri_approach_night.png",
        "cam": "s07_c1_16_gayatri_approach", "chunk": "c1_16", "tod": "night", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "106.5K TRIS; glowing warm shopfront and residential windows under moonlit sky, delivery scooter and street details readable."
    },
    {
        "frame": "research/qa/part5-w21/after/s08_c2_14_science_park_day.png",
        "cam": "s08_c2_14_science_park", "chunk": "c2_14", "tod": "day", "pass": "p1_v2",
        "verdict": "FAIL", "hard_3_4_5_12": "FAIL",
        "notes": "Snapped at 36.3K TRIS (6G/33T) before Science Park plaza loaded — queued for r2 re-capture."
    },
    {
        "frame": "research/qa/part5-w21/after/s08_c2_14_science_park_night.png",
        "cam": "s08_c2_14_science_park", "chunk": "c2_14", "tod": "night", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "128.6K TRIS; ZERO terrain poke-through on blue-grey Kota stone plaza, glowing heritage lamppost + warm pool, palm planters, benches, illuminated civic totem sign, gulmohar tree, and lit Jaipur skyline."
    },
    {
        "frame": "research/qa/part5-w21/after/s09_c2_14_waterworks_4l_day.png",
        "cam": "s09_c2_14_waterworks_4l", "chunk": "c2_14", "tod": "day", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "238.0K TRIS; multi-story terracotta-and-glass commercial blocks along Waterworks 4-lane arterial, palm tree, red-bordered interlocking paver footpaths, white dashed road."
    },
    {
        "frame": "research/qa/part5-w21/after/s09_c2_14_waterworks_4l_golden.png",
        "cam": "s09_c2_14_waterworks_4l", "chunk": "c2_14", "tod": "golden", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "121.8K TRIS; rich warm Jaipur sunset over Waterworks 4-lane commercial corridor, palm tree, and paver footpaths."
    },
    {
        "frame": "research/qa/part5-w21/after/s09_c2_14_waterworks_4l_night.png",
        "cam": "s09_c2_14_waterworks_4l", "chunk": "c2_14", "tod": "night", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "121.8K TRIS; warm glowing office/commercial window grids along Waterworks 4-lane arterial with moon and lit paver frontage."
    },
    {
        "frame": "research/qa/part5-w21/after/s10_c2_15_sjs_highway_day.png",
        "cam": "s10_c2_15_sjs_highway", "chunk": "c2_15", "tod": "day", "pass": "p1_v2",
        "verdict": "FAIL", "hard_3_4_5_12": "FAIL",
        "notes": "Snapped at 51.7K TRIS (P0) before c2_15 buildings/vehicles uploaded — queued for r2 re-capture."
    },
    {
        "frame": "research/qa/part5-w21/after/s10_c2_15_sjs_highway_golden.png",
        "cam": "s10_c2_15_sjs_highway", "chunk": "c2_15", "tod": "golden", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "271.5K TRIS; rebuilt Indian cycle-rickshaw, red-and-white kulfi push-cart, terracotta compound wall, multi-story commercial building, and Jaipur pink skyline at golden hour."
    },
    {
        "frame": "research/qa/part5-w21/after/s10_c2_15_sjs_highway_night.png",
        "cam": "s10_c2_15_sjs_highway", "chunk": "c2_15", "tod": "night", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "274.9K TRIS, 34 FPS; warm glowing commercial windows, amber street light pool, cycle-rickshaw, kulfi cart, compound wall, and moonlit skyline."
    },
    {
        "frame": "research/qa/part5-w21/after/s11_c2_16_balaji_mandir_day.png",
        "cam": "s11_c2_16_balaji_mandir", "chunk": "c2_16", "tod": "day", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "54.1K TRIS, 12 FPS; Balaji Mandir carved sandstone shikhara with dhwaja flagstaff, blue-grey Kota courtyard with sandstone borders, chhatri lamp posts, blue Indian scooter, brick compound wall."
    },
    {
        "frame": "research/qa/part5-w21/after/s11_c2_16_balaji_mandir_golden.png",
        "cam": "s11_c2_16_balaji_mandir", "chunk": "c2_16", "tod": "golden", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "54.1K TRIS; warm dusk light illuminating Balaji Mandir shikhara, Kota courtyard, chhatri lamps, and surrounding colony houses."
    },
    {
        "frame": "research/qa/part5-w21/after/s11_c2_16_balaji_mandir_night.png",
        "cam": "s11_c2_16_balaji_mandir", "chunk": "c2_16", "tod": "night", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "76.5K TRIS; festival string lights glowing over temple courtyard, illuminated terracotta chhatri lamps, sandstone shikhara, lit neighborhood windows."
    },
    {
        "frame": "research/qa/part5-w21/after/s12_c3_14_kanvar_kanan_day.png",
        "cam": "s12_c3_14_kanvar_kanan", "chunk": "c3_14", "tod": "day", "pass": "p1_v2",
        "verdict": "FAIL", "hard_3_4_5_12": "FAIL",
        "notes": "Snapped at 41.3K TRIS (P0) before c3_14 park structures uploaded — queued for r2 re-capture."
    },
    {
        "frame": "research/qa/part5-w21/after/s12_c3_14_kanvar_kanan_golden.png",
        "cam": "s12_c3_14_kanvar_kanan", "chunk": "c3_14", "tod": "golden", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "200.4K TRIS; Kanvar Kanan park with lush lawn, white-bordered red sandstone walkways, pink-domed pavilion, red kiosk, wrought-iron benches, shade trees, balloon seller, Jaipur skyline."
    },
    {
        "frame": "research/qa/part5-w21/after/i02_c3_15_slope_junc_day.png",
        "cam": "i02_c3_15_slope_junc", "chunk": "c3_15", "tod": "day", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "69.4K TRIS, 5 FPS; V2.1 slope fix 100% verified — zero stepping-stone squares on steep hill, continuous road with yellow/white dashes, retaining wall, rebuilt scooter & auto-rickshaw, grounded Jaipur shophouses."
    },
    {
        "frame": "research/qa/part5-w21/after/i02_c3_15_slope_junc_golden.png",
        "cam": "i02_c3_15_slope_junc", "chunk": "c3_15", "tod": "golden", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "72.7K TRIS; warm dusk sky over steep c3_15 ridge junction, brick retaining wall with white coping, scooter, auto-rickshaw, colorful shophouses."
    },
    {
        "frame": "research/qa/part5-w21/after/i02_c3_15_slope_junc_night.png",
        "cam": "i02_c3_15_slope_junc", "chunk": "c3_15", "tod": "night", "pass": "p1_v2",
        "verdict": "PASS", "hard_3_4_5_12": "PASS",
        "notes": "72.7K TRIS; warm amber streetlight pools climbing the hill road, illuminated valley windows, zero stepping stones, scooter & auto-rickshaw readable."
    },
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
