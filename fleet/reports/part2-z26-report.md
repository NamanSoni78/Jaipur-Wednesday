# Part 2 — Zone Z26 Report: Ajmer Road & Science Park

- **Zone ID:** `z26` (`rect = [0, 14, 4, 16]`, 15 chunks: `c0_14..c4_16`)
- **Branch:** `part2/z26`
- **Total Placements:** **8,005** (100.0% building coverage: 2,919 / 2,919 procedural buildings; 100% road coverage across all 653 OSM polylines)
- **Hard Gates:** `python3 tools/part2/qa_zones.py --zone z26` -> **PASS (0 errors, 0 warnings)** · `npm run build` -> **PASS (exit 0)**

## 1. Research Summary (`public/world/part2/z26/notes.md`)

Inspecting the 15 OSM/Overture chunks revealed that `z26` spans northwestern Jaipur (PIN 302016) from the Dravyavati Nalla / Jhotwara industrial-flyover edge (`c0_14..c1_16`) into **Bani Park** and **Sindhi Colony** (`c2_14..c4_16`), anchored by 25 real named roads:
- **Arterials & Transit:** `Sawai Jai Singh Highway` (13 segments), `Ram Mandir Road` / `Ram Mandir Rd` (17), `Jhotwara Road flyover`, `Sikar Road`, `Ambabadi Road`, `Nirwan Marg`, `Waterworks Road` (4), and `Jaipur Metro Orange Line (u/c)` (`c0_14 rd12`).
- **Bani Park & Sindhi Colony Grid:** `Bhaskar Marg` (10), `Kali Das Marg` (9), `Indra Colony` (8), `Durga Marg` (8), `Kabir Marg` (8), `Tulsi Marg` (6), `Basant Marg` (6), `Devi Marg` (5), `Ghiya Marg` (4), `Bihari Marg` (3), `Kaushalya Path`, `Sumitra Path`, `Meera Marg`, `Kailash Marg`, `Kush Path`, and `Madho Singh Road`.
- **Hero Landmarks Verified:**
  1. **बस्सी के बाग वाले बालाजी (Bassi ke Baag wale Balaji)** in `c2_16` at `(-3146.9, 2743.2)` — Hanuman temple sanctuary on the western rural-urban bagh edge.
  2. **Kanvar Kanan Park** in `c3_14` at `(-2487.9, 1902.1)` — Sindhi Colony / Bani Park neighborhood park along Bhaskar Marg and Indra Colony.

## 2. Approach & Theme Bible Alignment

1. **Catalog-First Across 20 Categories:** All 8,005 placements use verified objects from the 5,889-object catalog (`public/assets/objects/index.json`); no custom `handmade_z26` recipes were required.
2. **Hero Landmarks First:**
   - **Bassi ke Baag wale Balaji (`c2_16`):** Multi-part composition with `heritage.temple.shikhara.grand.a`, `heritage.temple.mandapa.pillars8.a`, `heritage.temple.garbhagriha.door.a`, `heritage.temple.jagati.steps.a`, `heritage.temple.bell.frame.a`, `heritage.temple.dhwaja.stambha.a`, `heritage.temple.deep.stambh.a`, interior devotional pieces (`decor.mandir.brass_arch`, `decor.diya.deepstambh_five_tier`, `decor.devotional.aarti_thali_brass`, `soft_cloth.tablecloth.puja_asan.a`), `vegetation.tree.peepal.sacred_hero`, `vegetation.tulsi.jaipur_sandstone_hero`, and a prasad vendor cart.
   - **Kanvar Kanan Park (`c3_14`):** Central `heritage.chhatri.baradari.a` pavilion with carved stone bench, two park pergolas, four cast-iron garden benches, wide Gulmohar/Amaltas/Neem/Arjuna canopy, hibiscus and canna-lily flowerbeds, warm globe heritage park lamps, and a formal steel entry gate toward Bhaskar Marg.
   - **Jaipur Metro Orange Line (`c0_14`):** Median RCC piers spaced along the real OSM `rd12` alignment on Jaipur Metro's ~28 m pier rhythm, plus `signage.reg.metro.info.a`.
3. **District Palettes (Theme Bible):**
   - *West Fringe (`c0_14..c1_16`):* District 4 industrial RCC, exposed brick, rusted rolling-shutter car workshops, highway dhabas with rope charpais/benches, and marriage-garden grand shamiana gates (`soft_cloth.wedding.gate_arch_grand.a`).
   - *Arterial Commercial (`Sawai Jai Singh Highway` & `Ram Mandir Road` in `c2_15`, `c3_15`, `c4_15`):* 2010s glass-facade bays (`glass.special.curtainwall.bay.a`, `windows.fixed.shopfront_large`) alternating with older lime/terracotta dhabas, ATM booths, coaching hoardings, and street-level shop interiors.
   - *Bani Park / Sindhi Colony (`c2_14`, `c3_14`, `c3_16`, `c4_14`, `c4_16`):* District 3 Civil Lines cream stucco, mint-sage walls, sandstone ashlar, heritage haveli panels/jharokhas, and shaded avenue trees.
4. **Physical & Handmade Discipline:** Exact `Heightfield.heightAt(x, z)` snapping, zone-wide 3D AABB overlap prevention across all 15 chunks (0 overlaps), declared upper-storey vertical stacks on multi-floor structures, and neighbor-by-neighbor recipe/variant/rotation alternation.

## 3. Placement Counts

### By Provenance
| Provenance | Count | Notes |
|---|---:|---|
| Roads (`rd*`) | 4,034 | 100% coverage of all 653 OSM polylines |
| Buildings (`b*`) | 2,919 | 100.0% of procedural buildings replaced |
| Added (`new`) | 538 | Hero landmarks, upper-floor stacks, shop/dhaba interiors, Metro piers, signage, vehicles, props |
| Trees (`tr*`) | 259 | Neem, Ashoka, Gulmohar, Amaltas, Peepal, Date Palm |
| Streetlights (`sl*`) | 255 | Cobra LED & heritage globe/chhatri lamps |
| **Total** | **8,005** | |

### By Catalog Category
| Category | Count | Category | Count |
|---|---:|---|---:|
| `roads` | 4,034 | `glass` | 97 |
| `walls_gates` | 1,202 | `rooftop` | 91 |
| `theme` | 433 | `vehicles` | 91 |
| `windows` | 406 | `signage` | 75 |
| `heritage` | 295 | `doors` | 69 |
| `interior_arch` | 272 | `market` | 68 |
| `vegetation` | 268 | `street` | 55 |
| `lights` | 258 | `furniture` | 28 |
| `soft_cloth` | 121 | `power_infra` | 15 |
| `stairs_balconies` | 116 | `decor` | 11 |

## 4. Gate Output

```text
python3 tools/part2/qa_zones.py --zone z26
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         0
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
8005 placements — PASS (0 errors), 0 warning(s)
```

`npm run build` (Next.js 16.5.1 Turbopack + TypeScript): **exit 0**.

## 5. Visual QA Captures (`research/qa/part2-z26/`)

12 WebGL captures (1280×800, SwiftShader ANGLE, LOD0, bbox overlay) + `capture-stats.json`:
- **Hero Chunk `c2_16` (Bassi ke Baag wale Balaji):** `01-hero-c2_16-balaji-shikhara-day.png`, `02-hero-c2_16-balaji-shikhara-golden.png`, `03-hero-c2_16-balaji-shikhara-night.png`
- **Hero Chunk `c3_14` (Kanvar Kanan Park):** `04-hero-c3_14-kanvar-baradari-day.png`, `05-hero-c3_14-kanvar-baradari-golden.png`, `06-hero-c3_14-kanvar-baradari-night.png`
- **Regular Chunk `c0_14` (West Corridor Marriage Garden Gate):** `07-reg-c0_14-wedding-gate-day.png`, `08-reg-c0_14-wedding-gate-golden.png`, `09-reg-c0_14-wedding-gate-night.png`
- **Regular Chunk `c3_15` (Sawai Jai Singh Highway Glass Facade):** `10-reg-c3_15-glass-curtainwall-day.png`, `11-reg-c3_15-glass-curtainwall-golden.png`, `12-reg-c3_15-glass-curtainwall-night.png`

## 6. Edge Decisions & Border Coordination

- **North (`z18` Science Park & Railway North Yards):** Waterworks Road (`c2_14` -> `c2_13` Dravyavati Bird Park), Jhotwara/Sikar Road & Jaipur Metro Orange Line (`c0_14` -> `c0_13`), and Bhaskar Marg / Indra Colony (`c3_14`, `c4_14` -> `c3_13`, `c4_13`) all continue to within 2 m of the `z = 1600` border.
- **East (`z27` Ganga Jamuna & C-Scheme South):** Sawai Jai Singh Highway (`c4_15` -> `c5_15`), Kali Das Marg / Madho Singh Road (`c4_14` -> `c5_14`), and Kabir Marg / Durga Marg (`c4_16` -> `c5_16`) stitch cleanly to the `x = -2000` border.
- **South (`z28` Jaipur Junction South & Bhankrota):** Ram Mandir Road, Durga Marg, Kabir Marg, and western Dravyavati tracks (`c0_16..c4_16` -> `c0_17..c4_17`) stitch cleanly to the `z = 2800` border.
- All non-road placements are inset at least 1.5 m inside chunk boundaries to guarantee zero cross-border AABB collisions at merge.

## 7. Honest Limitations & Notes for the Orchestrator

1. **Dense Footprint Enclosures:** In tightly packed Bani Park / Indra Colony blocks (`c3_14`, `c4_14`, `c4_16`), OSM footprints sit 1–2.5 m apart; to guarantee zero G3a rotated-AABB overlaps while keeping 100% building coverage, tight plots use single-bay/stacked facade modules rather than 4-wall enclosed boxes.
2. **Elevated Metro Viaduct Spans:** The shared catalog currently has no elevated precast box-girder viaduct deck object; `c0_14` represents the under-construction Jaipur Metro Orange Line (`rd12`) with ground-snapped median piers on a 28 m rhythm and a Metro pylon sign. Adding a viaduct girder recipe in a future polish pass would elevate that corridor further.
3. **`c4_16` World-Meter Polygons:** Procedural footprints `b311..b334` in `c4_16.json.gz` store polygon vertices as nested `[x, z]` world-meter pairs (`w6-wall` perimeter walls) rather than flat local-cm arrays; these were handled properly and replaced with compound wall/gate/pillar modules.
