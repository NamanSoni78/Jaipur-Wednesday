# Zone Z19 Research Notes — Civil Lines & Sindhi Camp Approach

> **Zone ID:** `z19` · **Grid Rect:** `[5, 12, 9, 13]` · **World Bounds:** `x ∈ [-2000, 0] m`, `z ∈ [800, 1600] m`
> **Chunks (10 × 400 m):** `c5_12`, `c5_13`, `c6_12`, `c6_13`, `c7_12`, `c7_13`, `c8_12`, `c8_13`, `c9_12`, `c9_13`
> **Coverage Base:** 5,198 procedural buildings · 986 road polylines · 919 trees · 697 street lights
> **Neighbors:** `z14` (North: Nahargarh Fort & Jhotwara East), `z18` (West: Science Park & Railway North Yards), `z20` (East: Chandpole & West Walled City), `z26` (South-West: Ajmer Road & Science Park), `z27` (South: Ganga Jamuna & C-Scheme South)

---

## 1. Real-World Urban Geography & East-West Gradient

Zone Z19 spans a dramatic 2.0 km × 0.8 km cross-section of northwest-central Jaipur, transitioning across three distinct urban fabrics:

1. **West — Shastri Nagar, Subhash Nagar & North Civil Lines / Bani Park Colonial Quarter (`c5_12`, `c5_13`, `c6_12`, `c6_13`):**
   - **Real roads in chunk data:** `Shastri Nagar Road`, `Subhash Nagar`, `Parshwanath Marg`, `Nand Road`, `Shyam Marg`, `Ram Marg`, `Vidyadhar Nagar Road`, `Meera Marg`, `Vasudev Marg`, `Hathi Babu Marg`, `Jaipur Metro Orange Line (u/c)`, `Powerhouse Road`.
   - **Character:** Spacious colonial-era and 1950s–70s planned bungalow plots (avg 12–15 m footprints in `c5_12`/`c5_13`), wide tree-lined avenues with alternating palm, kikar, neem, and amaltas canopies (`c5_13` has 207 trees; `c6_13` has 246 trees), chuna-white (`#ece5d5`), Civil Lines cream (`#dfd3bc`), and mint-sage (`#b5c2b2`) compound walls, wrought-iron gates, Kota stone verandahs, and terracotta/Mangalore eaves.
   - **Hero Landmark — Headgevar Circle (`c6_12`, world `-1534.4, 828.7`):** Prominent landscaped roundabout park anchoring the Shastri Nagar / Powerhouse Road / Ram Marg approach near the northern border with `z14`. Framed with a central heritage chhatri/baradari pavilion, radial Kota footpaths, cast-iron garden benches, triple-globe heritage streetlamps, hibiscus/canna beds, and boulevard palm/gulmohar/amaltas perimeter.

2. **Central — Powerhouse Road, Jhotwara Road, SSG Pareek PG College & Sindhi Camp Approach (`c7_12`, `c7_13`, `c8_12`, `c8_13`):**
   - **Real roads in chunk data:** `Powerhouse Road`, `Jhotbara Road` (Jhotwara Road / Kanti Chandra Road corridor connecting Bani Park & Sindhi Camp Bus Stand).
   - **Character:** Institutional and transit-commercial fabric. **S.S.G. Pareek P.G. College** (est. 1925/1955 on Kanti Chandra Road near Power House, Bani Park) anchors the institutional presence with cream-stucco and buff-sandstone arched wings, gate pillars, education hoardings, and student scooter/bicycle parking. Moving east through `c7_13` and `c8_13` toward Sindhi Camp Bus Stand, the street fabric thickens into RSRTC bus bays, JCTSL shelters, auto-rickshaw and Vikram stands, ticket offices/cabins, chai/bhajiya stalls, ATM booths, concrete/mixed-patch commercial facades, and overhead power distribution transformers. `c8_12` rises slightly toward the green Nahargarh foothill edge (325 trees) with dense mohalla lanes.

3. **East — Purani Basti & Chandpole Walled-City Approach (`c9_12`, `c9_13`):**
   - **Real roads in chunk data:** `Bagruwalon Ka Rasta`, `Uniyaron Ka Rasta`, `Hanuman Ji Ka Rasta`, `Jai Lal Munshi Ka Rasta`, `Paliwalon Ka Rasta`, `Vishnu Marg`, `New Rambah Road`.
   - **Character:** First dense press of the 18th-century Walled Pink City (Purani Basti / Chandpole Bazar edge). Tight 8.5–9.3 m residential-commercial haveli and shop-house footprints (736 buildings in `c9_12`, 805 in `c9_13`), shifting decisively from Civil Lines cream/chuna into Jaipur Pink (`#df8b9b`), weathered/peeling pink plaster (`#deb1ab`), geru terracotta (`#c66b5e`), carved teak doors, jharokha windows, striped bazaar awnings, hand-painted signage, cycle rickshaws, hand-pulled thelas, and 2200K sodium streetlamps contrasting with 6000K shop tubelights.
   - **Hero Landmark — Shri Radha Gopinath Ji Mandir (`c9_13`, world `-22.5, 1391.0`):** Revered historic Gaudiya Vaishnava temple in Purani Basti / Chandpole (1716 Rasta Purani Basti, famous for the wrist-watch tradition on Thakurji). Composed on a raised jagati plinth with stepped entrance, garbhagriha doorway, grand shikhara and ribbed dome with amalaka-kalash finial, dhwaja stambha, deep stambh, hanging temple bells, haveli courtyard arcade, devotional interior (puja chowki, brass diyas, marigold torans), and a courtyard peepal tree.

---

## 2. Theme Bible Compliance (`fleet/reports/part1-w22-THEME.md`)

- **West (`c5_*`, `c6_*`):** District 3 (Civil Lines & C-Scheme) — 70–75% chuna white (`chuna_white`, `warm_ivory`), Civil Lines cream (`warm_cream`), mint sage (`sage_mint`, `mint_lime`), buff stone (`jodhpur_buff`); 15–20% weathered brick/Kota/teak; ≤10% bougainvillea/marigold/neem olive accents (`dusty_olive`, `dusty_green`).
- **Central (`c7_*`, `c8_*`):** Transitional District 3 → District 4/2 — cream & raw RCC (`raw_concrete`, `grey_patch`), weathered pink (`faded_jaipur`, `dusty_rose`), JCTSL blue & auto yellow transit accents, dusty sun-worn asphalt (`dusty_dry`, `sun_bleached`).
- **East (`c9_*`):** District 1 & 2 (Pink City Core / Bazaar Corridors) — Jaipur pink (`jaipur_pink`, `terracotta_pink`, `faded_jaipur`, `peeling_pink`), chuna white trim, Karauli/Dholpur sandstone (`dholpur_pink`, `karauli_red`), indigo/teal shutters and striped shop awnings.
- **Dust & Aging:** No pristine flat rows; adjacent buildings alternate wall types, plaster age (`fresh` → `weathered` → `peeling` → `mixed_patch`), heights, and street-frontage props.

---

## 3. Border Stitching Plan (SPEC §8)

- **North border (`z = 800`, adjoining `z14` Nahargarh Fort & Jhotwara East):** `Shastri Nagar Road`, `Subhash Nagar`, `Powerhouse Road`, and `Bagruwalon Ka Rasta` north-bound polylines terminate within ≤2 m of `z = 800`.
- **West border (`x = -2000`, adjoining `z18` Science Park & Railway North Yards):** `Subhash Nagar`, `Parshwanath Marg`, `Shyam Marg`, `Meera Marg`, and `Hathi Babu Marg` terminate cleanly at `x = -2000`.
- **East border (`x = 0`, adjoining `z20` Chandpole & West Walled City):** `Bagruwalon Ka Rasta`, `Uniyaron Ka Rasta`, `Hanuman Ji Ka Rasta`, and `Paliwalon Ka Rasta` align seamlessly into Chandpole Bazar; `Radha Gopinath Mandir` sits at `x = -22.5` (fully inside `c9_13`, 22.5 m west of the `z20` border).
- **South border (`z = 1600`, adjoining `z26` & `z27`):** `Shastri Nagar Road`, `Meera Marg`, `Jhotbara Road`, `Powerhouse Road`, and `Vishnu Marg` terminate cleanly within ≤2 m of `z = 1600` toward Sindhi Camp / Collectorate / C-Scheme.
