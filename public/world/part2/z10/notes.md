# Z10 Research & Grounding Notes — Jhotwara West & Village Fringe

## 1. Real-World Geographic Grounding (1:1 Jaipur)

Using the world projection (`centerLatLon: [26.94077825, 75.8193355]`, `rotationDeg: 20.9001`), Zone `z10` (`rect: [5, 6, 9, 8]`, `x ∈ [-2000, 0]`, `z ∈ [-1600, -400]`) maps directly onto **`26.946°–26.959° N, 75.804°–75.823° E`** in north-central Jaipur — the exact seam where the **Jhotwara–Vidyadhar Nagar–Naya Khera** residential plains meet the **Kishan Bagh Sand Dunes** and the **western Aravalli escarpment of Nahargarh Fort**.

### Real Localities & Street Corridors Inside Z10
1. **Naya Khera & Papad Ke Hanuman Ji Corridor (`c5_8`, `c6_8`, `c5_7`):**
   - Real colonies along the eastern edge of Vidyadhar Nagar / Jhotwara-Sikar Road fringe: **Jagdamba Colony**, **Vivekanand Colony**, **Krishna Colony**, **Shankar Colony**, **Vijay Vihar**, **Naya Khera**, and **AWHO Sugan Vihar (Sector 2 edge)**, leading east toward **Papad Ke Hanuman Ji Temple Road** and **Kishan Bagh**.
   - Key local references: Vidyadhar Nagar Sector 2 / Sector 6 / Sector 9 perimeter, Central Spine feeder links, Maheshwari Girls Public School & Candlewick School catchment (dense coaching/tuition signage), Manipal Hospital / Shekhawati Hospital corridor traffic.
   - Built fabric (2,545 of the zone's 2,560 procedural footprints sit in `c5_8` [1,098], `c5_7` [759], and `c6_8` [688]): newer 1–3 storey RCC builder flats and independent plots, boxy plastered facades in modern Jaipur neutrals (chuna cream, mint sage, pale ochre, warm peach, weathered pink, raw RCC with brick infills), ground-floor corner kirana & Saras dairy booths, coaching/tuition flex boards, parked Activa scooters and Splendor motorcycles, rooftop Syntex water tanks + solar water heaters, and narrow gali networks crisscrossed by JVVNL PCC poles and overhead kunda service drops.
2. **Village Fringe, Dairy Compounds & Kishan Bagh Foothills (`c5_6`, `c6_6`, `c6_7`, `c7_6`, `c7_7`, `c7_8`, `c8_6`, `c8_7`, `c8_8`):**
   - Elevation climbs sharply from **79–95 m** relative on the Naya Khera plain to **194–206 m** on the Aravalli western ridge.
   - `c5_6` (2 large 41–48 m footprints) and `c6_7` (7 footprints along 8 foothill lanes) capture the genuine semi-rural edge: dairy/fodder compounds, brick-and-mud boundary walls, bullock/fodder carts, handpumps, small roadside Hanuman/Shiva shrines, and open scrub grazing verges.
   - `c6_6`, `c7_6`, `c7_7`, `c8_6` are pure **Kishan Bagh Sand Dunes & Aravalli scrub** (zero procedural buildings, 400 procedural trees each): dusty olive neem, thorny ber/scrub thickets, agave, dry ochre grass, and fallen timber following the hillside contours.
   - `c7_8`, `c8_7`, `c8_8` carry lone foothill/slope structures — two 4.7–5.6 m `red_sandstone` Nahargarh perimeter watchposts (`c7_8` b0, `c8_7` b0) and a pair of ochre foothill hamlet/shepherd dwellings (`c8_8` b0, b1).
3. **Nahargarh Western Ridge Road (`c9_6`, `c9_7`, `c9_8`):**
   - Elevation **111–205 m** along the spine of Nahargarh hill.
   - Carries the real **Nahargarh Fort Ridge / Jaigarh–Nahargarh Link Road** (`rd` polylines in `c9_6`, `c9_7`, `c9_8`) lined with ridge street lamps (`sl`: 14 in `c9_7`, 18 in `c9_8`) and two 4.0–4.2 m `red_sandstone` fort-perimeter watchtowers/bastions (`c9_7` b0, `c9_8` b0).

## 2. Theme Bible & Architectural Rules Applied to Z10

Per `fleet/reports/part1-w22-THEME.md`:
- **District rule (New Residential — Builder-Flat Modern Set):**
  - **75% Warm Mineral Base:** `chuna_white`, `warm_ivory`, `pale_ochre`, `chuna_cream`, `chuna_painted`, `ochre_painted`, `raw_concrete`, `mint_lime`, `warm_peach`, `faded_jaipur`, `stained_cream`, `whitewash_worn` (avoiding uniform Old City pink!).
  - **15% Weathered Structural Neutrals:** `kiln_red` / `dusty_clay` exposed brick infills and side walls, `aravalli_buff` / `grey_quartzite` rubble stone plinths on foothill plots, `sun_bleached` / `dusty_dry` worn asphalt, oxidized iron gates and shutters.
  - **<= 10% Jewel Accents:** Marigold/crimson/indigo striped shop awnings, deep-green/indigo kirana & coaching flex boards, painted scooter bodies, sindoor-red gali corner shrines.
- **Dust & Aging:** Residential galis mix Stage 0/1 newer builder flats (`lime_white`, `precast_rcc`, `pink_fresh`) with Stage 1/2 weathered plots (`pink_weathered`, `pink_peeling`, `brick_painted`, `mixed_patch`) so adjacent buildings never look cloned.
- **Night Emissive Rhythm:** 2200K sodium/3000K cobra LED streetlamps along main colony roads (`c5_8`, `c5_7`, `c6_8`, `c9_7`, `c9_8`) paired with cool shop-front tubelights and warm shrine lanterns.

## 3. Border Stitching Plan (SPEC §8)

- **West border (`x = -2000`, `c5_6`, `c5_7`, `c5_8` → `z09` Sikar Road Industrial West & `z13` Sikar Road Bazaar Belt):** Road polylines exiting west on Naya Khera / Sector 6 / Jagdamba Colony feeder streets are terminated with road modules within 2 m of `x = -2000`.
- **South border (`z = -400`, `c5_8`, `c6_8`, `c9_8` → `z14` Nahargarh Fort & Jhotwara East):** All N-S colony roads in `c5_8`/`c6_8` and the Nahargarh Ridge Road in `c9_8` continue cleanly to within 2 m of `z = -400`.
- **North border (`z = -1600`, `c5_6`, `c9_6` → `z06` Nahargarh Upper Ridge Forest):** Foothill lane in `c5_6` and ridge track in `c9_6` extend to within 2 m of `z = -1600`.
- **East border (`x = 0`, `c9_6`, `c9_7`, `c9_8` → `z11` Kishan Bagh & Brahmapuri West & `z15` Gaitor Chhatris & North Bank):** Ridge vegetation and escarpment edges transition naturally with zero hard cutoffs.
