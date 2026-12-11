# Zone Z09 — Sikar Road Industrial West: Field Research & Craft Notes

## 1. Geographic Grounding (Real Jaipur 1:1)

- **World bounds:** `rect = [0, 5, 4, 7]` → 15 chunks (`c0_5..c4_7`), 2,000 m (W–E, `x ∈ [-4000, -2000]`) × 1,200 m (N–S, `z ∈ [-2000, -800]`).
- **Real-world coordinates:** `lat 26.9562°N – 26.9681°N, lon 75.7871°E – 75.8051°E` (Jaipur North-West, just north of Vidyadhar Nagar Sectors 6–9 and west of the Nahargarh western ridge foothills).
- **Elevation profile:** Gently undulating Aravalli piedmont basin from `59.8 m` (Amanishah/Dravyavati drainage trough in `c2_7`/`c3_6`) rising north-west toward `83.3–86.4 m` (`c1_5`, `c2_5`) and east toward the Nahargarh lower scarp (`c4_7`, `84.4 m`).
- **Procedural coverage base:** **3,008 buildings**, **568 road polylines**, **4,926 procedural trees**, **435 street lights**.

## 2. Real Roads & Neighborhood Fabric

From chunk `rd` polylines, neighboring zone borders, and Jaipur municipal records:
- **Vidhya Vihar Road** (`c0_6`, 5 named segments, secondary/tertiary spine) — connects south into **RPA Road** (`c0_8`, Rajasthan Police Academy Road) and **Vidyadhar Nagar Road** (`c1_8`, `c2_8`, `c4_8` in neighbor `z13`), and north-west toward **Sikar Road / Vishwakarma Industrial Area (VKI) Road No. 1–6 & 14**.
- **Papad Hanuman Ji Road / Sector 8–10 approach** (`c3_7`, `c4_6`, `c4_7`) — leads east-northeast toward the real Papad Hanuman Ji temple trail and the Nahargarh foothills (`z06` / `z10`).
- **Sikar Road Transport & Industrial Fringe** (`c0_5`, `c0_6`, `c0_7`, `c1_5`, `c1_6`, `c1_7`) — large-footprint industrial plots (mean `170–210 m²`, max `2,178–3,890 m²` in `c0_7`/`c1_7`): steel-shutter godown rows, transport nagar booking yards (Tata 7m goods trucks, container trucks, Bolero Pik-Ups, Tata Ace Chhota Hathis, weigh-bridge cabins), marble/granite stockyards (VKI/Murlipura stone belt), welding & lathe workshops spilling onto the gravel shoulder, tyre retreading stacks, and 210L oil/chemical drum yards.
- **Drainage Basin & Foothill Scrub Buffer** (`c2_5`, `c2_6`, `c2_7`, `c3_5`, `c3_6`) — sparse semi-arid Aravalli scrub (`c2_5` has 0 buildings; `c3_5` has 7; `c3_6` has 2), farmland strips, scattered boundary-walled stone/brick godowns, tractor-trolley brick/sand depots, kikar and dry neem groves, and open nallah/culvert crossings.
- **Dense Worker Basti & Workshop Quarter** (`c3_7`, `c4_5`, `c4_6`, `c4_7`) — `c4_7` alone carries **1,102** tight-packed 1–3 storey structures (mean `66 m²`, plus a `4,036 m²` industrial/depot complex) representing the labour colonies, small fabrication/engineering workshops, scrapyards, dhabas, labour chowk chai tapris, handpumps, and mixed brick/RCC tenements that house VKI and Sikar Road workers along the eastern edge toward Jhotwara (`z10`).

## 3. Craft & Theme Bible Application (District 4: Industrial & Perimeter)

Following `fleet/reports/part1-w22-THEME.md`:
- **Base palette (70–75%):** Raw RCC concrete (`#96928b`), exposed & painted kiln brick (`#a34c3a`, `walls_gates.wall.brick_red`, `brick_painted`, `mixed_patch`), Aravalli rubble stone along foothill plots (`stone_rubble`), sun-worn patched asphalt (`#5e5d5b`, `roads.seg.*_patched` / `tire_worn` / `gravel`).
- **Secondary & Structural (15–20%):** Galvanized corrugated GI tin sheds (`rooftop.structure.shed.tin_leanto_4m/3m`, `asbestos_porch`, `tool_box_gi`), industrial sliding steel gates (`walls_gates.gate.sliding_rail.industrial_480`, `caution_420`, `rusted_360`), rolling shutters (`market.shop.shutter.closed.a`, `shutter.half.a`, `walls_gates.gate.rolling_shutter_small.*`), corrugated site-office/weigh-bridge cabins (`street.misc.cabin.c/d/e`).
- **Accents (≤10%):** Hand-painted boundary-wall ads (`signage.hoarding.wallad.cement.a/b`, `tractor.a`, `paint.a`, `faded.a`), yellow JCBs/Hydra cranes/forklifts, blue/saffron/oxide-red highway trucks, vermilion corner Hanuman shrines, marigold/teal chai tapris (`market.cart.chai.tapri.a/b`), weathered tyre stacks, 210L oil drums (`street.waste.drum.a/b/c`), and JVVNL oil-stained transformers (`power_infra.dt.*`).
- **Dust & Aging Law:** Avoid pristine finishes; bias toward `dusty_dry`, `sun_bleached`, `soot_brick`, `dusty_clay`, `grey_patch`, `dusty_rust`, `raw_concrete`, `weathered_grey`, `dusty_olive`, and `pre_monsoon_dry` foliage (neem, kikar, peepal — no ornamental palms).

## 4. Sub-Zone Chunk Architecture (5 Clusters)

1. **Cluster W1 (`c0_5`, `c0_6`, `c0_7` — 548 bldgs):** Vidhya Vihar Road & Sikar Road West Godown/Transport Nagar Spine (weigh-bridge cabins, 7m goods trucks, JCB/Hydra yard, marble & cement godown rows, boundary-wall ads, labour chowk chai tapri at `c0_7` south entry).
2. **Cluster W2 (`c1_5`, `c1_6`, `c1_7` — 730 bldgs):** Central Industrial Workshops & Logistics Yards (lathe/welding/tyre-retreading lanes, chemical/oil drum storage, large warehouse sheds in `c1_7`, diesel gensets, JVVNL transformers, Tata 407 & Bolero Pik-Up loading bays).
3. **Cluster M (`c2_5`, `c2_6`, `c2_7`, `c3_5`, `c3_6` — 177 bldgs):** Amanishah Drainage Basin, Scrub Buffer & Outlying Stone/Brick Depots (pure Aravalli kikar/neem scrub in `c2_5`, tractor-trolley brick/sand depots, farm-edge rubble compound walls, culvert road crossings).
4. **Cluster E1 (`c3_7`, `c4_5`, `c4_6` — 451 bldgs):** Papad Hanuman Road Approach & East Workshop Fringe (mixed fabrication yards, marble/granite cutting sheds, foothill worker lanes, corner shrines, handpumps).
5. **Cluster E2 (`c4_7` — 1,102 bldgs):** Dense Industrial Labour Colony & Eastern Depot Hub (tight 1–3 storey worker tenements, ground-floor welding/auto/hardware/kirana shutters, labour chowk chai tapri hub, large 4,036 m² freight depot compound, open workshop interiors).

## 5. Border Stitching Plan

- **North (`j=5` → `z01` Nahargarh West Wilds):** Continue all road polylines in `c0_5`, `c1_5`, `c2_5`, `c3_5`, `c4_5` to within 2 m of `z = -2000`.
- **East (`i=4` → `z06` Upper Ridge Forest & `z10` Jhotwara West):** Continue road polylines in `c4_5`, `c4_6`, `c4_7` to within 2 m of `x = -2000`.
- **South (`j=7` → `z13` Sikar Road Bazaar Belt — RPA Road & Vidyadhar Nagar Road):** Continue every arterial and collector road in `c0_7`, `c1_7`, `c2_7`, `c3_7`, `c4_7` cleanly to within 2 m of `z = -800`.
