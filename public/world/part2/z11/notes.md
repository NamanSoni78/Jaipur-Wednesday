# Zone Z11 Research & Design Notes — Kishan Bagh & Brahmapuri West

## 1. Geographic & Topographic Grounding

Zone `z11` spans six 400 m × 400 m chunks (`c10_5`, `c10_6`, `c10_7`, `c11_5`, `c11_6`, `c11_7`), covering world bounds `x ∈ [0, 800] m`, `z ∈ [-2000, -800] m` (roughly `26.945°N–26.957°N`, `75.823°E–75.833°E`, rotated `20.9°` per `manifest.json`).

Rather than flat urban fabric, `z11` straddles the dramatic **Aravalli eastern escarpment** between the Nahargarh–Jaigarh ridge plateau (~206–218 m relative elevation in `c10_5`, `c10_6`, north `c10_7`) and the Brahmapuri West / Kishan Bagh / Man Sagar western valley floor (~60–108 m in `c11_5`, `c11_6`, south `c10_7`, east `c11_7`). This ~150 m topographic drop defines the entire character of the zone: open rocky ridges, native *dhok* (*Anogeissus pendula*) and *neem* scrub, stone-retained hillside orchard terraces, pilgrim staircases, and unobstructed eastern sightlines toward **Man Sagar Lake** and **Jal Mahal** (`(1975, -2305)`).

## 2. Real-World Landmarks & Road Network Discovered

Mapping the chunk coordinates (`manifest.json` center `26.94078°N, 75.81934°E`, `rotationDeg: 20.9001`) against real Jaipur geography reveals exact matches for every building cluster and road polyline in `z11`:

1. **Charan Mandir (`c10_6`, `b1`–`b8`, ~217 m elev, `26.95285°N, 75.82684°E`)**
   - Rajasthan State Protected Monument `S-RJ-152`, built in the 16th century by Maharaja Man Singh I of Amer in what was then *Ambika Van* (historically associated with sacred *Kadamba* trees, now dominated by Aravalli *dhok* woodland).
   - Houses the sacred stone footprints (*Charan Chinha*) of Lord Krishna and five cow hoofprints.
   - Distinctive architectural reality: looks like a **fortified hilltop shrine** — perimeter stone rampart walls (`heritage.fort.wall.section.*`), an iconic **watchtower** (`heritage.fort.bastion.*` + `heritage.fort.watchtower.top.*`) predating or attached to the sanctum, a central domed sanctum (`heritage.temple.shikhara.medium.a`, `heritage.temple.mandapa.pillars4.a`), a rainwater storage tank (*kund*), and quiet priest/dharamshala quarters (`b4`, `b5`). Deliberately free of commercial bazaar stalls or loud vendors; deeply serene morning-walker and sunrise destination.
2. **Nahargarh Road / Jaigarh–Nahargarh Ridge Road (`c11_5.rd0` → `c10_5.rd1` → `c10_6.rd4` → `c10_7.rd2`, 6 m width)**
   - The scenic ridge road connecting Kanak Ghati / Khazana Valley (`z07`, entering at `x=421.4, z=-2000.0`) southward across the ridge past Charan Mandir and exiting west at `x=0.0, z=-1123.0` into `z10`/`z14` toward Nahargarh Fort.
   - Paved sun-worn two-lane / narrow mountain carriageway (`roads.seg.2l_7m_10m_no_kerb`, `roads.seg.service_5m_10m_gravel`, `roads.seg.1l_10m_gravel_shoulder`) with stone guardstones, weathered kilometer milestones, and minimal heritage park posts only at key junctions.
3. **Hathni Kund & Charan Mandir Ridge Trek (`c10_5.rd0` → `c10_6.rd3` → `c10_6.rd1` → `c10_7.rd0` → `c11_7.rd0`, `c11_7.rd1`, 4 m pedestrian)**
   - Starting from the western ridge (`z06` border at `x=0.0, z=-1910.4`), winding southeast to Charan Mandir, then descending south across the ridge plateau and escarpment into Brahmapuri West / Gaitor Road (`z15` border at `x=472.4, z=-800.0`).
   - Built with Kota stone & sandstone footpath modules (`roads.footpath.kota_2x5m`, `roads.footpath.kota_1_5x5m`, `roads.footpath.red_oxide_2x5m`) and old stone steps rather than urban asphalt.
4. **Nahargarh Ridge Dhani & Old Baori Plateau (`c10_6.b0`, `c10_7.b0`–`b6`, `b11`, ~207 m elev, `26.9495°–26.9503°N, 75.8248°–75.8253°E`)**
   - A compact traditional ridge settlement (*dhani*) and forest-guard / caretaker enclave perched on the southern lip of the plateau beside the service spur (`c10_6.rd2`, `c10_7.rd1`).
   - Low 1–2 storey Aravalli buff-stone and chuna-lime courtyard dwellings with weathered terracotta eaves, dry-stone rubble walls, small household shrines, clay water *matkas*, charpais, and a sandstone chhatri viewpoint gazing east over Man Sagar Lake.
5. **Kadamb Kund Foothill Edge & Brahmapuri West (`c10_7.b7`–`b10`, ~89–108 m elev, `26.9470°–26.9477°N, 75.8235°–75.8239°E`)**
   - Directly above **Kadamb Kund Baori** and **Gaitor Ki Chhatriyan** (300 m north of Gaitor main gate, Krishna Nagar, Brahmapuri West, bordering `z15`).
   - Traditional Brahmapuri foothill cottages and ashram quarters (Kadmeshwar Mahadev / Brahmapuri edge) in weathered chuna cream, faded salmon pink, and Karauli stone plinths, flanked by a restored stepwell remnant (*baori*) and orchard plots.
6. **Garh Ganesh Pilgrim Staircase & Eastern Ridge (`c11_7.rd2` & `c11_7.b0`–`b2`, ~144–156 m elev, `26.9458°–26.9462°N, 75.8284°–75.8288°E`)**
   - The 365-step pilgrim approach climbing from **Gaitor Road / Mount Road, Krishna Nagar, Brahmapuri** (`z15` border at `x=634.8, z=-800.0`) past the hilltop Ganesh temple precinct (`b0`–`b2`) and continuing northeast along the lake-facing ridge (`z12` border at `x=800.0, z=-1104.1`) toward Man Sagar South / West Shore.
   - Features stepped stone landings, a small Ganesh shrine & *deep stambh*, resting stone benches for pilgrims, a drinking-water *pyau*, and an octagonal chhatri viewpoint overlooking Jal Mahal.
7. **Kishan Bagh Orchard Terraces & Lake West Escarpment (`c11_6` + eastern `c11_5`, 60–206 m elev, 0 procedural buildings)**
   - Contemplative landscape framing the west view toward Jal Mahal.
   - Features tiered orchard terraces (mango, jamun, neem, and amla/guava-character groves using `vegetation.tree.mango.orchard`, `vegetation.tree.jamun.courtyard`, `vegetation.tree.neem.*`, `vegetation.tree.kikar.*`), dry-stone rubble retaining walls (`walls_gates.wall.stone_rubble.*`), an atmospheric old stepwell remnant (`heritage.water.baoli.*` + `heritage.water.kund.*`) on the lower Kishan Bagh bench, and two open sandstone chhatri viewpoints (`heritage.chhatri.garden.a`, `heritage.chhatri.dome4.a`) with morning-walker stone benches keeping shorelines and sightlines completely open.

## 3. Palette & Visual Craft Strategy (Theme Bible Compliance)

- **District Rule:** District 5 (*Aravalli Forts & Lake*) blended with Kishan Bagh orchard greens and weathered Brahmapuri old-stone edges:
  - **75% Warm Mineral Base:** Aravalli buff sandstone (`buff_sandstone`, `aravalli_buff`), weathered chuna lime (`lime_white`), aged ochre (`aged_ochre`), dry ochre earth, and sun-bleached dusty tarmac (`dusty_dry`, `sun_bleached`).
  - **15% Weathered Structural Neutrals:** Grey quartzite rubble (`grey_quartzite`), Kota stone paving (`dusty_jaipur`, `aged_grey`), aged teak doors, Karauli red sandstone trim (`red_sandstone`).
  - **≤10% Jewel Accents:** Quiet temple vermilion/marigold flags, terracotta clay pots, occasional faded Jaipur pink plaster on Brahmapuri-facing foothill homes (`pink_weathered`), and dusty olive-green orchard canopies (`dusty_olive`, `monsoon_deep` in irrigated hollows, `pre_monsoon_dry` on exposed ridge crags — never neon green).
- **Lighting:** Quiet, contemplative night read — warm 2200K heritage park lamps (`lights.post.heritage.park.a`, `lights.post.heritage.chhatri.a`) only at Charan Mandir approach, Garh Ganesh steps, and ridge road bends; warm brass diyas/lanterns at temple sanctums; dark natural hillsides elsewhere.

## 4. Border Stitching Plan (SPEC §8)

All road polylines end within 2 m of the zone border so neighbor zones align seamlessly:
- **North border (`z = -2000`, neighbor `z07` Khazana Valley & Lake North):** `c11_5.rd0` (Nahargarh Road) enters at `(421.4, -2000.0)`.
- **West border (`x = 0`, neighbors `z06` Nahargarh Upper Ridge Forest & `z10` Jhotwara West):**
  - `c10_5.rd0` (Hathni Kund / Ridge Trail) exits at `(0.0, -1910.4)` into `z06`.
  - `c10_6.rd0` (West Ridge Footpath) exits at `(0.0, -1559.4)` into `z06`.
  - `c10_7.rd2` (Nahargarh Road) exits at `(0.0, -1123.0)` into `z10`.
- **East border (`x = 800`, neighbor `z12` Man Sagar South & Shastri Nagar):**
  - `c11_7.rd2` (Lake Viewpoint / Garh Ganesh East Trail) exits at `(800.0, -1104.1)` into `z12`.
- **South border (`z = -800`, neighbor `z15` Gaitor Chhatris & North Bank):**
  - `c11_7.rd1` (Brahmapuri West Descent Trail) exits at `(472.4, -800.0)` into `z15`.
  - `c11_7.rd2` (Garh Ganesh Pilgrim Staircase) exits at `(634.8, -800.0)` into `z15`.
