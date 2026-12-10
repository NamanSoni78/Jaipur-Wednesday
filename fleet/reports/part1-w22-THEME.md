# JAIPUR WEDNESDAY — MASTER MATERIAL & THEME BIBLE (GTA-6 Look Guide)

> **Authoritative Visual Spec for Part-2 City Builders & All 22 Part-1 Object Libraries**
> **Catalog Namespace:** `theme.*` (221 calibration & swatch objects) · **Master Textures:** `public/assets/objects/tex/theme/*.png` (173 PBR textures)

---

## 1. Why the Old Look Failed ("GTA San Andreas") vs. Our GTA-6 Target

The v0.16 look failed for four concrete visual reasons:
1. **Candy/flat albedos:** Oversaturated single-color walls without mineral mottling, trowel grain, or height-based dust gradient.
2. **No material hierarchy:** Plaster, stone, metal, and asphalt shared similar mid-roughness values, killing specular contrast under golden-hour sunlight.
3. **Uncontrolled saturation:** Bright primaries competed everywhere instead of grounding scenes in a cohesive warm terracotta-sandstone base.
4. **Flat night read:** Uniformly dark surfaces without warm-vs-cool emissive contrast (2200K sodium streetlamps vs. 6000K bazaar tubelights).

**The Jaipur Wednesday GTA-6 Rule:** Every street frame must sit on a **75% warm mineral base** (Jaipur terracotta-pink plaster, sandstone, chuna cream, dusty asphalt), **15% weathered structural neutrals** (aged teak, Kota stone, RCC, oxidized iron), and **≤ 10% jewel accents** (marigold, indigo, bazaar teal, emerald, vermilion, brass) — tied together by real **Aravalli dust atmosphere**, **strict PBR roughness separation**, and **lived-in weathering decals**.

---

## 2. Official 40-Color Jaipur Palette (`theme.palette.*`)

Every object in `/objectlab` can be inspected side-by-side against these 40 calibrated palette chip placeables (`theme.palette.c01.*` through `theme.palette.c40.*`). Each chip carries three built-in variants: `fresh_official`, `dust_15pct`, and `sun_faded_25pct`.

### Group A — Pink City Core (Official Jaipur Pink Range `#e8a0ac` – `#d97b8f` + Geru)

| # | Palette Chip ID | Name | Hex | Dust 15% | Sun-Fade 25% | Typical Usage |
|---|---|---|---|---|---|---|
| 01 | `theme.palette.c01.jaipur_pink_light` | Jaipur Pink Light | `#e8a0ac` | `#e3a4a9` | `#e7b0b5` | Upper-storey repainted facade, bright sun catch |
| 02 | `theme.palette.c02.jaipur_pink_canonical` | Jaipur Pink Canonical | `#df8b9b` | `#dc929b` | `#e1a0a9` | Primary Old City walled-city bazaar plaster |
| 03 | `theme.palette.c03.jaipur_pink_deep` | Jaipur Pink Deep | `#d97b8f` | `#d78591` | `#dc94a0` | Fresh municipal coat, Johari & Tripolia arcades |
| 04 | `theme.palette.c04.geru_terracotta` | Geru Terracotta | `#c66b5e` | `#c77768` | `#ce887b` | Authentic mineral *geru* red-ochre lime wash |
| 05 | `theme.palette.c05.hawa_rose_sandstone` | Hawa Rose Sandstone | `#ce7c76` | `#ce867c` | `#d4958d` | Hawa Mahal & palace carved sandstone blocks |
| 06 | `theme.palette.c06.faded_salmon_wash` | Faded Salmon Wash | `#deb1ab` | `#dbb2a9` | `#e0bdb5` | 5-year weathered residential pink plaster |
| 07 | `theme.palette.c07.burnt_sienna_clay` | Burnt Sienna Clay | `#a85242` | `#ae6251` | `#b87566` | Deep terracotta eaves, clay pots, heritage dado |
| 08 | `theme.palette.c08.dusty_mauve_shadow` | Dusty Mauve Shadow | `#9c6970` | `#a47677` | `#af8789` | Shaded pink alleys, monsoon-damp rose plaster |

### Group B — Heritage Stone & Masonry

| # | Palette Chip ID | Name | Hex | PBR Rough / Metal | Typical Usage |
|---|---|---|---|---|---|
| 09 | `theme.palette.c09.karauli_red_stone` | Karauli Red Sandstone | `#9e4a3d` | `0.84 / 0.0` | Gates, brackets, chhajja cornices, Albert Hall |
| 10 | `theme.palette.c10.aravalli_buff_stone` | Aravalli Buff Sandstone | `#c7b08e` | `0.86 / 0.0` | Fort ramparts, civic plinths, boundary coping |
| 11 | `theme.palette.c11.kota_green_stone` | Kota Green Limestone | `#5e6f63` | `0.30–0.78 / 0.0` | Verandas, courtyards, platforms, stair treads |
| 12 | `theme.palette.c12.kota_brown_stone` | Kota Brown Limestone | `#87715d` | `0.32–0.65 / 0.0` | Bungalow floors, temple walkways |
| 13 | `theme.palette.c13.makrana_marble_ivory` | Makrana Marble Ivory | `#eee8dc` | `0.18–0.48 / 0.02` | Palace pavilions, temple floors, jharokha inlay |
| 14 | `theme.palette.c14.lakhori_kiln_brick` | Lakhori Kiln Brick | `#a34c3a` | `0.89 / 0.0` | 18th-c exposed thin Rajput/Mughal masonry |
| 15 | `theme.palette.c15.lime_surkhi_mortar` | Lime Surkhi Mortar | `#d9cab3` | `0.94 / 0.0` | Peeling plaster underlayer, thick Lakhori joints |
| 16 | `theme.palette.c16.granite_charcoal` | Granite Charcoal | `#383a3d` | `0.22–0.72 / 0.04` | Modern showroom plinths, signage bases |

### Group C — Bazaar Jewel Accents (Max 10% Frame Area)

| # | Palette Chip ID | Name | Hex | Typical Usage |
|---|---|---|---|---|
| 17 | `theme.palette.c17.marigold_genda` | Marigold Genda | `#e09224` | Garlands, festival awnings, auto-rickshaw trim |
| 18 | `theme.palette.c18.indigo_neel` | Indigo Neel | `#3b527a` | Heritage wood shutters, courtyard alcoves, cloth |
| 19 | `theme.palette.c19.emerald_panna` | Emerald Panna | `#2e7356` | Shop sign accents, Bidasar marble, shutters |
| 20 | `theme.palette.c20.bazaar_teal` | Bazaar Teal | `#468284` | Painted wood doors, interior stalls, kiosk tin |
| 21 | `theme.palette.c21.turmeric_haldi` | Turmeric Haldi | `#d4a02e` | Ochre plaster, spice stalls, painted signage |
| 22 | `theme.palette.c22.vermilion_sindoor` | Vermilion Sindoor | `#c43d2d` | Shrine niches, striped shamiana tents, borders |
| 23 | `theme.palette.c23.rani_magenta_cloth` | Rani Magenta Cloth | `#b53a6e` | Textiles, sarees, bazaar canopy trims (never walls!) |
| 24 | `theme.palette.c24.haveli_maroon` | Haveli Oxblood Maroon | `#752d2d` | Carved wooden gates, painted doors, framing |

### Group D — Civic, Lime & Modern Neutrals

| # | Palette Chip ID | Name | Hex | Typical Usage |
|---|---|---|---|---|
| 25 | `theme.palette.c25.chuna_lime_white` | Chuna Lime White | `#ece5d5` | Decorative white linework on pink walls, chhat |
| 26 | `theme.palette.c26.civil_cream_stucco` | Civil Lines Cream | `#dfd3bc` | Bungalows, institutional wings, plaster interior |
| 27 | `theme.palette.c27.civil_mint_sage` | Civil Lines Mint Sage | `#b5c2b2` | 1960s–80s Jaipur civic & residential plaster |
| 28 | `theme.palette.c28.rcc_raw_concrete` | Raw RCC Concrete | `#96928b` | Flyovers, metro piers, industrial & unfinished walls |
| 29 | `theme.palette.c29.asphalt_sun_worn` | Sun-Worn Asphalt | `#5e5d5b` | Primary city roadways (never pure `#111111` black!) |
| 30 | `theme.palette.c30.gi_zinc_silver` | Galvanized Zinc Silver | `#aeb4b9` | Corrugated sheds, water ducts, shop overhangs |
| 31 | `theme.palette.c31.oxidized_rust_iron` | Oxidized Rust Iron | `#8f4421` | Aged shutters, industrial tanks, rust bleed |
| 32 | `theme.palette.c32.aged_teak_timber` | Aged Teak Timber | `#6b482e` | Doors, rafters, carved balconies, furniture |

### Group E — Earth, Dust & Foliage + Group F — Night Emissives

| # | Palette Chip ID | Name | Hex | Notes |
|---|---|---|---|---|
| 33 | `theme.palette.c33.aravalli_dust_ochre` | Aravalli Dust Ochre | `#cbb596` | Master dust-lerp target for all Jaipur surfaces |
| 34 | `theme.palette.c34.laterite_red_earth` | Laterite Red Earth | `#a34e35` | Unpaved paths, park verges, foothill soil |
| 35 | `theme.palette.c35.neem_canopy_olive` | Neem Canopy Olive | `#4b6339` | Dusty semi-arid foliage (never neon lime green!) |
| 36 | `theme.palette.c36.man_sagar_olive_water` | Man Sagar Turbid Olive | `#5e7562` | Real urban lake water (matches v0.15 retune) |
| 37 | `theme.palette.c37.night_sodium_amber` | Night Sodium Streetlamp | `#ffaa44` | 2200K HPS streetlamps (`emissiveIntensity: 2.2–3.0`) |
| 38 | `theme.palette.c38.night_shop_warm` | Night Bazaar Tungsten | `#ffd28a` | 3000K warm shop bulbs & haveli lanterns (`1.8–2.4`) |
| 39 | `theme.palette.c39.night_tube_cool` | Night Shop Tubelight | `#d6ecff` | 6000K cool fluorescent/LED tubes (`1.6–2.2`) |
| 40 | `theme.palette.c40.night_neon_marigold` | Night Signage Amber-Gold | `#ff8822` | Illuminated bazaar boards & temple trim (`2.0–2.8`) |

---

## 3. District-by-District Palette & Material Rules

Use `theme.showcase.district.wall.a` in `/objectlab` to inspect all four urban districts side-by-side.

| District | Primary Walls (70–75%) | Trim & Secondary (15–20%) | Accent Cap (≤10%) | Master Texture Prefixes |
|---|---|---|---|---|
| **1. Old City Pink Core** (Johari, Tripolia, Badi Chaupar, Hawa Mahal) | `#e8a0ac`–`#d97b8f` (Jaipur Pink) & `#c66b5e` (Geru) | `#ece5d5` (Chuna white linework), `#9e4a3d` (Karauli red stone), `#6b482e` (teak) | `#3b527a` (indigo shutters), `#e09224` (marigold), `#c9a227` (brass) | `plaster_jaipur_pink_*`, `plaster_geru_*`, `stone_sandstone_*`, `brick_lakhori_*` |
| **2. Bazaar Corridors** (Bapu, Kishanpole, Sireh Deori, Chandpole) | `#df8b9b`–`#deb1ab` (pink/faded salmon) + `#ece5d5` upper stories | `#5e6f63` (Kota verandah), faded green/blue tin shutters | Striped shamianas (`#e09224`/`#b8352f`/`#354d75`), teal/ochre doors, signage | `fabric_striped_*`, `metal_tin_fading_*`, `wood_painted_*_chip`, `plaster_teal_*` |
| **3. Civil Lines & C-Scheme** (Bungalows, Civic, High Court) | `#dfd3bc` (cream stucco), `#b5c2b2` (mint sage), `#c7b08e` (buff stone) | `#5e6f63`/`#87715d` (polished Kota), `#c4623f` (terracotta/Mangalore eaves) | `#4b6339` (neem/bougainvillea shade), dark wrought iron, white Makrana marble | `plaster_mint_civil`, `plaster_chuna_*`, `stone_kota_*`, `roof_mangalore_*`, `roof_terracotta_*` |
| **4. Industrial & Perimeter** (Vishwakarma, Sitapura, Transport Nagar, Hawa Sadak) | `#96928b` (raw RCC), `#9e9b94` (cement block), `#a34c3a` (exposed brick) | `#aeb4b9` (corrugated GI), `#5e5d5b` (patched asphalt), `#8f4421` (rust stages 1–4) | Blue GI hoardings (`#43688a`), red oxide primer, yellow commercial tin | `concrete_raw_*`, `brick_cement_block_*`, `metal_gi_corrugated_*`, `metal_rust_stage*` |
| **5. Aravalli Forts & Lake** (Nahargarh, Jaigarh, Man Sagar) | `#c7b08e` (Aravalli grey-buff stone), `#ce7c76` (weathered pink stone), `#d9cab3` (chuna) | `#a34e35` (laterite), `#cbb596` (dry ochre earth), `#5e7562` (lake water) | `#4b6339` (scrub olive), weathered slate, blackened brass | `stone_sandstone_*_weathered`, `ground_laterite_*`, `ground_dry_earth_*`, `special_moss_damp` |

---

## 4. Atmospheric Dust & Sun-Fade Science

### 4.1 Jaipur Height-of-Dust Rule (Mandatory)
Jaipur sits on the semi-arid Thar/Aravalli margin. Fine ochre-buff silt (`#cbb596`) coats every exterior surface, shifting hue warm and reducing saturation by **10–20%** according to height above ground:

- **0.0 m – 0.8 m (Splash & Plinth Zone):** 18–22% warm dust mix + darker capillary/monsoon damp band (`overlay_damp_rising_cutout`). Roughness climbs by `+0.05`.
- **0.8 m – 3.0 m (Eye-Level Street Zone):** 10–15% dust desaturation (`jaipur_dust_15` variant). Hand-rubbed oils slightly polish door handles and stone corners (`roughness -0.08`).
- **3.0 m – 12.0 m (Upper Facades):** 5–10% dust, but **UV sun-fade dominates** (`sun_bleached` variant) plus cornice rainwater drips (`overlay_drip_rain_cutout`).
- **Horizontal Ledges (Chhajjas, AC boxes, flat chhats):** +20% settled dust; roofs shift paler than vertical walls of the same material.

### 4.2 Sun-Fade Rules (Rajasthan 45°C Summer UV)
- **South & West facades** receive the harshest afternoon UV: blend albedo 15–28% toward chalky warm lime (`#e6dfd2`).
- **Fastest faders:** Indigo (`#3b527a` → `#63738c`), bazaar teal, red/blue painted tin shutters, poly tarpaulins (`fabric_tarp_*_worn`), and fresh black asphalt (`#323232` → `#5e5d5b` within 18 months).
- **Slowest faders:** Natural Karauli red sandstone, Kota limestone, Makrana marble, and terracotta clay tiles (they darken slightly with soot/lichen rather than bleaching).

---

## 5. The Aging Ladder (`New → 5y → 25y`)

Inspect `theme.showcase.aging.ladder.a` in `/objectlab` to see all three Jaipur Pink stages mounted side-by-side.

| Surface | Stage 0: New (0–1 yr) | Stage 1: Lived-In (5 yr) | Stage 2: Heritage Decay (25 yr+) | Recommended Overlays |
|---|---|---|---|---|
| **Jaipur Pink Plaster** | `plaster_jaipur_pink_fresh` (`r=0.90`), rich `#df8b9b` with trowel swirls | `plaster_jaipur_pink_faded` (`r=0.93`), 15% bleached, hairline crazing | `plaster_jaipur_pink_peeling` (`r=0.95`), flaking coat exposing `#d9cab3` lime mortar | `overlay_drip_rain_cutout` + `overlay_efflorescence_cutout` |
| **Sandstone** | `stone_sandstone_*_raw` (`r=0.86`), crisp chisel edges | Slight soot in recesses, pale dust in mortar (`r=0.88`) | `stone_sandstone_*_weathered` (`r=0.91`), wind-pitted cavities, salt crust | `overlay_moss_corner_cutout` + `overlay_drip_grime_cutout` |
| **Brick / Lakhori** | `brick_red_fresh` / `brick_lakhori_intact` (`r=0.88`) | `brick_red_weathered`, dusty recessed mortar (`r=0.92`) | `brick_lakhori_eroded` / `brick_painted_peeling` (`r=0.94`), cement patches | `overlay_efflorescence_cutout` + `overlay_damp_rising_cutout` |
| **Concrete / RCC** | `concrete_raw_fresh` (`r=0.86`), matte grey | `concrete_raw_weathered` (`r=0.91`), runoff streaks | `concrete_raw_streaked` / `concrete_plastered_cracked` (`r=0.94`) | `overlay_rust_bolt_cutout` + `overlay_soot_plume_cutout` |
| **Timber / Doors** | `wood_teak_fresh` (`r=0.58`), oiled honey-brown | `wood_teak_weathered` / `wood_painted_*_chip` (`r=0.78`) | `wood_weathered_grey_split` (`r=0.90`), silvered dry splits | `overlay_drip_grime_cutout` |
| **GI / Iron** | `metal_gi_corrugated_new` (`r=0.38, m=0.85`) | `metal_rust_stage1_light` / `stage2_pitted` (`r=0.68, m=0.62`) | `metal_rust_stage3_heavy` / `stage4_corroded` (`r=0.88, m=0.38`) | `overlay_rust_sill_cutout` + `overlay_rust_heavy_cutout` |
| **Road Asphalt** | `ground_asphalt_fresh` (`r=0.78`), dark aggregate | `ground_asphalt_worn` (`r=0.88`), dusty grey tire paths | `ground_asphalt_cracked` / `ground_asphalt_patched` (`r=0.92`) | `special_oil_grease_shop` near curb |

---

## 6. Night Material & Emissive Language

Inspect `theme.showcase.pbr.calib.a` under `NIGHT` lighting in `/objectlab`.

1. **What Keeps Color at Night:** Under Jaipur's dominant **2200K sodium-vapor amber (`#ffaa44`)** and **3000K bazaar tungsten (`#ffd28a`)**, warm mineral surfaces — Jaipur Pink plaster, geru terracotta, ochre, marigold awnings, chuna white, and brass (`metalness 0.86–0.90`) — retain rich luminous warmth and act as natural bounce reflectors.
2. **What Drops to Silhouette / Near-Black:** Cool and dark materials — indigo wash, emerald foliage, dark slate, wrought iron, and weathered asphalt — absorb the amber spectrum and drop to deep warm-charcoal silhouettes, giving strong figure-ground readability.
3. **The GTA-6 Warm/Cool Contrast Trick:** Never light a whole bazaar in monotone yellow! Pair **2200K sodium streetlamps** on the pink exterior facades with **6000K cool fluorescent tubelights (`#d6ecff`)** inside open shop bays and jewellery counters. The cool cyan-white spill hitting pink terracotta walls and brass merchandise creates instant cinematic depth.
4. **Night Speculars:** Keep polished granite (`r=0.22`), brushed stainless steel (`r=0.20, m=0.94`), and wet/oil-stained patches (`r=0.32–0.55`) crisp so streetlamps catch tight specular highlights across dark streets.

---

## 7. Weathering Overlay Decal Rules (`theme.overlay.*`)

All 12 weathering overlays (`theme/overlay_*_cutout.png`) are SVG-rasterized RGBA cutouts with clean alpha (`alphaTest: 0.45`, `side: "double"`).

- **Placement offset:** Place `1.2 cm – 2.0 cm` (`0.012–0.020 m`) proud of the host surface normal to prevent z-fighting at distance.
- **Stacking limit:** Maximum **2 decals per wall bay** (e.g., 1 top-down drip + 1 bottom-up rising damp, separated by `0.6 cm` in Z — see `theme.overlay.demo.*`).
- **Anchor alignment:**
  - *Top-edge anchored:* `overlay_drip_rain`, `overlay_drip_lime`, `overlay_drip_grime`, `overlay_rust_sill`.
  - *Bottom-edge anchored:* `overlay_damp_rising`, `overlay_moss_corner`.
  - *Mid-wall / feature anchored:* `overlay_rust_bolt`, `overlay_efflorescence`, `overlay_soot_plume`, `overlay_cracks_hairline`, `overlay_peel_edge`.

---

## 8. Reference Analysis: 6 Real Jaipur Scenes vs. GTA 6 Cinematic Grading

| Real Jaipur Reference Scene | Measured Real-World Palette & Material Reality | GTA 6 Vice City Cinematic Parallel We Match |
|---|---|---|
| **1. Hawa Mahal at Sunrise vs. Noon** (Badi Chaupar) | Dawn turns pink/red sandstone (`#ce7c76`/`#9e4a3d`) glowing rose-salmon; harsh noon pushes it warm ochre-terracotta with deep dark jharokha voids. | Vice City pastel Art Deco facades shifting from peach-gold dawn to sun-bleached noon with deep architectural shadow pockets. |
| **2. Johari Bazaar Arcade** (Old City Street Level) | Continuous Jaipur Pink (`#df8b9b`) colonnade with crisp white *chuna* (`#ece5d5`) hand-painted arches, dark teak shutters, marigold/striped awnings, dusty grey asphalt. | Controlled architectural base palette + tight jewel color pops (neon/shopfronts) + warm atmospheric haze separating foreground from mid-ground. |
| **3. Purani Basti Heritage Lane** (Residential Mohalla) | Layered aging: 25-year peeling pink plaster revealing Lakhori brick & lime mortar, chipped indigo doors, monsoon rising damp at plinth, tangled overhead wires. | Lived-in surface storytelling: zero pristine surfaces, multi-layered weathering decals, distinct roughness contrast between damp plinth and chalky upper wall. |
| **4. City Palace / Mubarak Mahal** (Monumental Core) | Carved buff/red sandstone reliefs, honed white Makrana marble with floral pietra dura inlay, aged brass hardware, polished green Kota courtyards. | High-frequency geometric detail (carved relief + inlay) paired with accurate PBR specular response on honed marble & brushed metals. |
| **5. Civil Lines Bungalow Street** (Shaded Civic) | Muted cream (`#dfd3bc`) and mint-sage (`#b5c2b2`) compound walls, red Mangalore tile overhangs, dusty olive neem canopy shadows dappled across worn tarmac. | Lush-yet-grounded suburban contrast: desaturated dusty greens (never neon) and soft golden-hour dappled light across weathered asphalt. |
| **6. Vishwakarma Industrial / Hawa Sadak** (Workshops) | Raw streaked RCC concrete (`#96928b`), corrugated GI sheds (`#aeb4b9`) progressing through Rust Stages 1–4, oil-stained concrete, blue/red faded tin shutters. | Industrial grime & metalness storytelling: strong specular metallic glints on zinc/SS next to dead-matte rust crust (`r=0.90`) and dark oil pools. |
