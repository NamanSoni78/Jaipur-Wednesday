# Zone Z01 — Nahargarh West Wilds: Grounding Research & Landscape Plan

## 1. Real-World Geographic Grounding

Using `public/world/manifest.json` (`centerLatLon: [26.94077825, 75.8193355]`, `rotationDeg: 20.9001`), Zone Z01 (`x ∈ [-4000, -2000]`, `z ∈ [-4000, -2000]`, 2 km × 2 km = 4 km²) maps directly to **26.964°N–26.987°N, 75.789°E–75.815°E** — the north-western Aravalli slopes of **Nahargarh Wildlife Sanctuary** (notified 1980), specifically the **Beed Papad – Maila Bagh (Mayla Bagh) Forest Zone** directly north of Vidyadhar Nagar, Vishwakarma Industrial Area (VKI Road No. 1), and Sikar Road (`z09`).

### Real Places & Features Grounding This Zone
- **Beed Papad – Maila Bagh Leopard Safari Zone (Nahargarh Wildlife Sanctuary):** Inaugurated in June 2025 as Jaipur's third leopard reserve (alongside Jhalana and Amagarh), covering ~20 sq km of the northwestern Nahargarh sanctuary with ~19–22 km of sandy/gravel jeep safari tracks, 12+ wildlife waterholes/check-dam ponds, restored grasslands, and rocky Aravalli valleys.
- **Papad ke Hanumanji → Hathni Kund Trekking Corridor:** The popular Aravalli ridge trek climbing north-east from Vidyadhar Nagar (Sector 8) behind Papad ke Hanumanji Temple through dense *Dhok* forest and seasonal nallas toward Hathni Kund (origin of the Dravyavati River) and Charan Mandir. This corresponds directly to the real `cl=9` pedestrian trails crossing our southern (`z09`) and eastern (`z02`, `z06`) borders.
- **Historic Maila Bagh & Shikar Oudi (Royal Hunting Lodge / Watchtower):** Historical Kachhwaha-era forest hunting retreat and lookout sites inside the Beed Papad–Maila Bagh reserve, plus Rajasthan Forest Department beat posts (**Naka Mayla Bagh, Beat Beed Papad**).
- **Foothill Dhanis (Pastoral Hamlets):** Small 2–4 dwelling Rajasthani farmstead/herder clusters along the southern Aravalli piedmont where the rocky hills meet the sandy Vidyadhar Nagar / Harmada plains — characterized by rubble-stone and lime-washed walls, open masonry wells, PHED handpumps, stone cattle troughs, parked dusty tractors, bullock carts, rope charpais under neem shade, and small saffron/vermilion Hanuman or Shiva wayside shrines.

## 2. Topography, Geology & Vegetation Ecology (Theme Bible District 5)

- **Elevation Range:** 65.5 m (southern foothill valley floors in `c2_4`, `c4_4`) up to **230.6 m** (high Aravalli ridge spine across `c2_1`, `c3_1`, `c3_2`, `c4_1`).
- **West-to-East Gradient:**
  - **Col 0 & Lower Col 1 (`c0_0`–`c0_4`, `c1_2`–`c1_4`, 70–114 m):** Sandy Aravalli piedmont & dry scrub flats — open *kikar* (*Prosopis juliflora* / *Acacia nilotica*), *ber* thorny bushes, *thor* (*Euphorbia*) cactus, dry winter grass, and scattered gneiss boulders.
  - **Central Valley & Nallas (`c2_3`, `c2_4`, `c3_2`, `c3_3`, `c3_4`, `c4_3`, `c4_4`, 66–170 m):** Seasonal monsoon drainage valleys carrying the Beed Papad safari track and Papad–Hathni Kund footpath. Higher soil moisture supports taller **Neem**, **Peepal**, **Jamun**, **Arjuna**, **Sheesham**, and **Wild Date Palm** stands clustered around stone-pitched check-dam tanks (johads/waterholes) and culverts.
  - **High Aravalli Ridge Spine (`c1_0`, `c1_1`, `c2_0`, `c2_1`, `c2_2`, `c3_0`, `c3_1`, `c4_0`, `c4_1`, `c4_2`, 120–231 m):** Steep weathered quartzite & gneiss slopes crowned with dramatic crags (`boulder_crag_3m`, `boulder_large_aravalli`, `boulder_hillock`, `boulder_split_pair`), gnarled *Dhok*/kikar scrub, windswept dry neem, dead snags, and rock cairns marking ridge fire-breaks.
- **Palette & Dust Law (Theme Bible §3 District 5):** Strictly Aravalli buff sandstone (`#c7b08e`), weathered quartzite/rubble, laterite earth (`#a34e35`), Aravalli ochre dust (`#cbb596`), and dusty neem-canopy olive (`#4b6339`). Zero city pink core plaster, zero bright commercial primaries, zero neon greens.
- **Night Atmosphere:** Zero urban light pollution. No municipal street lights anywhere in the sanctuary. Only subtle warm 3000K lantern/bulkhead accents on the dhani dwellings and Naka Mayla Bagh ranger chowki.

## 3. Procedural Canvas Inventory & Replacement Plan

- **7 Procedural Buildings (100% replaced with composed multi-piece kits + rural context):**
  1. `c2_0 b0` (`-2809.3, 148.4, -3886.3`, 8.6×7.9 m, 2f) → **Shikar Oudi Royal Hunting Lodge / Ridge Watchtower** (buff sandstone & rubble masonry walls, fort watchtower/chhatri silhouette, courtyard wall, safari commander jeep).
  2. `c2_4 b0` (`-2839.4, 70.8, -2388.5`, 11.7×9.3 m, 2f) → **Beed Papad Foothill Dhani & Safari Entry Farmstead** (plastered/rubble compound, open stone well, cattle water trough, dusty tractor, charpais under neem, wayside Hanuman shrine).
  3. `c3_2 b0` (`-2686.9, 96.7, -2829.9`, 5.4×4.8 m, 2f) & `b1` (`-2704.3, 93.7, -2830.9`, 6.7×9.1 m, 2f) → **Maila Bagh Valley Check-Dam Dhani** (twin rural dwellings flanking the valley safari track, corrugated tin/gable roof sheds, bamboo fencing, bullock cart, handpump, cattle trough, adjacent stone check-dam & culvert).
  4. `c4_0 b0` (`-2139.7, 158.7, -3782.7`, 4.0×3.9 m, 1f) → **Naka Mayla Bagh Forest Beat Chowki** (stone rubble & tin-roofed ranger post at the north-east trail junction to `z02`, water tank on stand, solar lantern, patrol dirt motorcycle).
  5. `c4_4 b0` (`-2339.4, 100.4, -2281.6`, 6.2×4.9 m, 2f) & `b1` (`-2377.9, 97.2, -2277.9`, 7.0×5.9 m, 2f) → **Papad Foothill Herder Dhani** (twin stone/lime-washed homesteads beside the Papad–Hathni Kund trail, tractor + sand trolley, open well, handpump, stone trough, charpai, wayside Shiva/Hanuman shrine).

- **23 Real Road Polylines (756 G4 samples, ≥95% covered with `roads.seg.1l_10m_gravel_shoulder` / `roads.seg.service_5m_10m_gravel` / `roads.seg.1l_5m_plain` in dusty/sun-bleached variants, plus stone culverts, guard stones, and embankment pitching at nalla crossings):**
  - **Western Foothill Feeder (`c0_1 rd0`, cl=6, 5 m):** Unclassified gravel access from west world edge (`-4000, -3298.4`).
  - **Beed Papad West-to-Center Safari Track (`c0_3 -> c0_2 -> c1_2 -> c2_2 -> c2_3 -> c3_3 -> c3_4`, cl=8, 3.5 m):** Winds from west world edge (`-4000, -2664.7`) across sandy foothills into the central valley.
  - **Maila Bagh North-South Ridge Track (`c3_4 -> c3_3 -> c3_2 -> c3_1 -> c3_0 -> c4_0`, cl=8, 3.5 m):** Climbs past Maila Bagh Dhani (`c3_2`) to north world edge (`-2396.5, -4000`).
  - **Papad–Hathni Kund Trekking Network (`c2_4, c3_4, c4_4, c4_3, c4_2, c4_1, c4_0`, cl=9, 4 m):** Connects 3 south border crossings with `z09` (`-3176.5`, `-2690.2`, `-2241.8` at `z=-2000`) to 1 east crossing with `z06` (`-2000, -2216.2`) and 3 east crossings with `z02` (`-2000, -3065.6`, `-3288.8`, `-3985.8`). All border endpoints will terminate within 2 m of the border line for clean neighbor stitching.
