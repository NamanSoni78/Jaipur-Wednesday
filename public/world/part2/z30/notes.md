# Zone Z30 — Research Notes: Statue Circle, Central Park & Tonk Road South

> **Owner:** Gemini 4 Neon Instance (`z30`)
> **Chunks (7 × 400 m):** `c10_19`, `c11_19`, `c12_19`, `c13_19`, `c14_19`, `c15_19`, `c16_19`
> **Coverage Base:** 1,708 procedural buildings
> **Bounds:** X ∈ [0, 2800] m, Z ∈ [3600, 4000] m (southernmost row j=19, columns i=10..16)
> **Neighbors:** `z23` (north: c10_18..c13_18), `z24` (north: c14_18..c16_18), `z25` (east: c17_19), `z29` (west: c9_19)

---

## 1. Real-World Neighborhoods & Landmarks Researched

### A. Statue Circle (`c10_19`, world `(52.9, 3923.0)`)
- **Identity:** Jai Singh Circle in Ashok Nagar / C-Scheme — Jaipur's most recognized civic roundabout, honoring the city's founder **Maharaja Sawai Jai Singh II** (1727).
- **Architecture & Island Craft:** Life-size white **Makrana marble** statue of Sawai Jai Singh II holding an astrological diagram (nodding to his passion for astronomy & Jantar Mantar), elevated on an octagonal/tiered stone pedestal inside a landscaped circular traffic island. Surrounded by manicured lawns, seasonal flowerbeds, decorative fountains, and evening floodlighting.
- **Street Life & Vibe:** Morning walkers/joggers, evening hangout spot famous for coffee kiosks, ice-cream/snack carts, and warm illumination at dusk. Major radiating avenues: **Bhagwandas Road** (east toward Secretariat/Central Park Gate 2), **Prithviraj Road** (south/southeast past Central Park), **Mahavir Marg**, **Sarojini Marg**, **Lajpat Marg**, and **Vivekanand Marg**.
- **Built Fabric:** C-Scheme / Ashok Nagar civic-colonial bungalows, government offices, institutional compounds, cream stucco (`#dfd3bc`) and mint-sage (`#b5c2b2`) walls, Kota stone verandas, neem/gulmohar shade trees.

### B. Central Park (`c11_19`, world `(512.2, 3995.0)` & southern `c11_19`/`c10_19` edge)
- **Identity:** Jaipur's largest urban park (~129 acres / 52 ha, opened Jan 2006 by JDA), bordering **Prithviraj Road**, **Bhagwandas Road**, and **Sawai Mansingh / Tonk Road** (with Rambagh Golf Club & Polo Ground to the south).
- **Key Features to Craft:**
  - **4 km dual jogging/walking track** curving through lush lawns, neem, peepal, gulmohar, and bougainvillea borders.
  - **Monumental National Flag** (206 ft / ~63–82 m mast, tallest in India at inauguration in 2011) on a paved plaza.
  - **Musical Fountain Plaza** (first in Jaipur, stone-rimmed circular basin with tiered seating).
  - **Stone Park sculptures** & open-air yoga/gym lawns, plus Gate No. 2 (opp. Secretariat on Bhagwandas Rd), Gate No. 3 & 4 (on Prithviraj Rd opp. Tapri Central / Royal Ensign), Gate No. 5 (on Tonk Rd).
- **Adjacent Streets (`c11_19`):** **Hospital Road**, **Prithviraj Road**, **Ram Bilas Sarda Road**, **Vivekanand Marg**, **Adinath Marg** — calm tree-lined C-Scheme institutional and residential bungalows, clinics, and cafes.

### C. Tonk Road South / Sawai Mansingh Road & Surya Hospitals (`c12_19`, world `(941.8, 3861.3)`)
- **Identity:** **Sawai Mansingh Road / Tonk Road** is Jaipur's primary north-south commercial-civic spine, flanked by **Motidungri Marg**, **Hospital Road**, **Adinath Marg**, **Prithviraj Road**, **Underground Parking Way**, and the **Jaipur Metro Orange Line (u/c)** corridor.
- **Key Landmarks & Fabric:**
  - **Surya Hospitals | Jaipur** (`B-7, Sawai Ram Singh Road / Tonk Road`, opp. SMS Hospital Gate 1) — clean multi-storey modern healthcare facility with ambulance bay, glass curtain entrance, granite plinth, and medical pharmacy/diagnostic frontage.
  - **Commercial Showrooms & Institutional Row:** Clean modern commercial buildings with showroom glass (`#3d4c60` / `#d6ecff` interior cool tubelights at night), granite charcoal plinths (`#383a3d`), neat signage, and organized roadside parking/medians.

### D. Mid-Zone Transition (`c13_19`)
- Connects the SMS/Tonk Road civic-medical belt eastward toward Moti Doongri Road. Mix of institutional compounds, mid-rise residential apartments, park edges, and neighborhood lanes.

### E. Moti Doongri Road, Anandpuri Park & Adarsh Nagar (`c14_19`, `c15_19`, `c16_19`)
- **Anandpuri Park (`c14_19`, world `(1917.8, 3721.3)`):** Neighborhood public park in **Manvi Ji Ka Bagh / Fateh Tibba, Adarsh Nagar** near Bees Dukan and Naila House, off **Moti Doongri Road** — shaded lawns, perimeter walkways, benches, small temple/shrine nearby, and dense 2–4 storey residential/mixed-use blocks.
- **Adarsh Nagar / Bhag Singh Rd / Sewa Sadan Marg (`c15_19`, `c16_19`):** Dense urban residential and local market fabric along **Adarsh Nagar Marg**, **Bhag Singh Rd**, and **Sewa Sadan Marg** (370 and 393 buildings respectively). Mix of 2–4 storey chuna-cream, faded salmon, and ochre residential houses, ground-floor kirana/medical/bakery shops, parked scooters/autos, rooftop Sintex tanks, and sparse street trees that we enrich with neem/ashoka plantings.

---

## 2. Theme Bible Calibration (from `fleet/reports/part1-w22-THEME.md`)
- **District Character:** **Civic Showpiece (C-Scheme / Civil Lines + Clean Commercial Tonk Rd + Adarsh Nagar residential east)**:
  - **75% Warm Mineral & Civic Base:** Civil Lines Cream (`#dfd3bc`), Mint Sage (`#b5c2b2`), Aravalli Buff Stone (`#c7b08e`), Makrana Marble Ivory (`#eee8dc`) for Statue Circle/Central Park monuments, Sun-Worn Asphalt (`#5e5d5b`). Eastward (`c14_19–c16_19`) blends into Faded Salmon (`#deb1ab`), Jaipur Pink Light (`#e8a0ac`), and Ochre/Chuna (`#ece5d5`).
  - **15% Weathered Structural Neutrals:** Kota Green/Brown stone walkways (`#5e6f63`/`#87715d`), Granite Charcoal showroom plinths (`#383a3d`), aged teak, galvanized/painted iron park railings.
  - **≤ 10% Jewel & Civic Accents:** Neem Canopy Olive (`#4b6339` — calm semi-arid greens, never neon), bougainvillea/marigold planters, cool showroom glass + 6000K interior tubelights (`#d6ecff`) contrasting with 2200K sodium streetlamps (`#ffaa44`).
- **Height-of-Dust & Aging:** Plinths show 15–20% Aravalli dust (`#cbb596`); upper facades sun-bleached; clean civic buildings use `fresh`/`dust_15` variants while older Adarsh Nagar lanes mix in `weathered`/`faded` variants.

---

## 3. Chunk-by-Chunk Ground Truth Summary
| Chunk | Bounds (X, Z m) | `b` | `rd` | `tr` | `sl` | Named Roads & Landmarks |
|---|---|---|---|---|---|---|
| `c10_19` | 0..400, 3600..4000 | 111 | 46 | 400 | 36 | **Statue Circle**, Bhagwandas Rd, Mahavir Marg, Prithviraj Rd, Sarojini Marg, Lajpat Marg, Vivekanand Marg |
| `c11_19` | 400..800, 3600..4000 | 166 | 42 | 400 | 28 | **Central Park**, Hospital Rd, Prithviraj Rd, Ram Bilas Sarda Rd, Vivekanand Marg, Adinath Marg |
| `c12_19` | 800..1200, 3600..4000 | 144 | 43 | 156 | 42 | **Surya Hospitals**, Sawai Mansingh Rd (Tonk Rd), Motidungri Marg, Hospital Rd, Adinath Marg, Prithviraj Rd, Metro Orange Line |
| `c13_19` | 1200..1600, 3600..4000 | 175 | 55 | 235 | 44 | Connector lanes between Tonk Rd / SMS and Moti Doongri Rd |
| `c14_19` | 1600..2000, 3600..4000 | 349 | 45 | 63 | 47 | **Anandpuri Park**, Moti Doongri Rd, Fateh Tibba / Manvi Ji Ka Bagh |
| `c15_19` | 2000..2400, 3600..4000 | 370 | 65 | 5 | 58 | Bhag Singh Rd, Adarsh Nagar Marg, Sewa Sadan Marg |
| `c16_19` | 2400..2800, 3600..4000 | 393 | 56 | 47 | 53 | Bhag Singh Rd, Sewa Sadan Marg, Adarsh Nagar east |
| **Total** | **2800 × 400 m** | **1708** | **352** | **1306** | **308** | 4 named landmarks (plus Shri Mahaveer College just north of c10_19 border) |
