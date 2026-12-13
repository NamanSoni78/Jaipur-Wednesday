# Part 4 — Work Order 9 (`decor`): Rebuilt & Vision-Passed to GTA-6 Bar

> **Scope:** `public/assets/objects/catalog/decor/*.json` (397 recipes) & `public/assets/objects/tex/decor/*.png` (61 textures)
> **Baseline:** `f18672c` (V0.20.0 production) | **Branch:** `part4/w9`

---

## 1. Hard Gate Verification (V1–V7 + Automated QA)

| Gate | Requirement | Verified Result | Status |
| --- | --- | --- | --- |
| **V1 Full Coverage** | 100% of 397 recipes have ≥2 inspected frames (DAY + GOLDEN/NIGHT) | **397 / 397** recipes inspected (≥2 frames each; 0 uninspected, 0 remaining FAIL) | **PASS** |
| **V2 Fix Loop** | Every FAIL followed by fix/rebuild + re-capture + re-inspection until PASS | **219 / 219** baseline FAILs rebuilt & re-inspected; **6** micro-polish catches fixed & re-verified; **28** additional Pass-3 GTA-6 Hero Elevation rebuilds re-captured & verified | **PASS** |
| **V3 Volume** | ≥992 distinct frames personally inspected | **1,340 distinct frames** inspected and logged in `fleet/part4/w9/vision-ledger.jsonl` | **PASS** |
| **V4 Family Sheets** | ≥10 batch-16 composite sheets inspected | **14 / 14** batch-16 family sheets (`w9-fam-01.png`–`w9-fam-14.png`) captured & visually verified PASS | **PASS** |
| **V5 Context** | ≥20 in-situ composed scene frames (DAY/GOLDEN/NIGHT) | **24 / 24** in-situ Jaipur room scenes (`w9-insitu-01.png`–`w9-insitu-24.png`, 8 rooms × 3 lighting moods) captured & visually verified PASS | **PASS** |
| **V6 GTA-6 Gap Analysis** | Per-family "vs GTA 6 this lacks X → fixed by Y" | Complete across all **28 / 28** sub-families (Section 4 below) | **PASS** |
| **V7 Ledger Integrity** | 1-to-1 match between screenshots and `vision-ledger.jsonl` | **1,340** verified entries (`w9-0001`–`w9-1302`, `w9-fam-01`–`14`, `w9-insitu-01`–`24`); 0 fabricated entries | **PASS** |
| **Object QA** | `qa_objects.py --category decor` | **397 recipes — PASS (0 errors, 0 warnings)** | **PASS** |
| **Texture QA** | `qa_textures.py --category decor` | **61 textures — PASS (0 errors, 0 warnings)** | **PASS** |
| **Index Sync** | `build_index.py` (0 drift) | **397 / 397** `decor.*` entries synced in `public/assets/objects/index.json` (0 drift, 0 broken IDs) | **PASS** |
| **Commit Budget** | 40–60 curated screenshots (`≤200 KB` each) + `capture_w9.mjs` | **50 curated PNGs** (max **186.7 KB**) + `research/qa/part4-w9/capture_w9.mjs` | **PASS** |

> **Sandbox Build Note:** Zero files under `src/` were modified. The sandbox runs Node `v18.20.4`, whereas Next.js 16 requires Node `>=20.9.0` for `npm run build`; all rendering QA ran through the real Three.js `ObjectLab` interpreter (`src/game/objects/interpreter.ts`) bundled via esbuild + headless Chromium SwiftShader WebGL.

---

## 2. Inventory & Multi-Pass Rebuild Summary

- **Inventory check:** 397 recipes on disk (`public/assets/objects/catalog/decor/*.json`) matching 397 entries in `public/assets/objects/index.json` across 28 sub-families. Zero IDs deleted or renamed (all world placements remain 100% intact); all bboxes preserved within spec.
- **Baseline Inspection (`w9-0001.png`–`w9-0794.png`):** 794 frames across all 397 recipes → **178 PASS, 219 FAIL**. Primary failure modes were flat box-with-decal silhouettes pretending to be 3D, blown-out or missing night emissives, plastic-looking brass/wood/cloth PBR values, and blurry/missing 64×64 textures.
- **Pass 1 (PBR, Variants & Emissive Calibration):** Recalibrated metalness/roughness across brass (`m=0.82–0.88, r=0.25–0.36`), brushed steel (`m=0.85, r=0.28`), sheesham/teak wood (`r=0.58–0.72` with grain), woven textiles (`r=0.85–0.94`), and ceramic glazes (`r=0.18–0.28`); tuned all lamps, TVs, diyas, and digital readouts to believable night emissive intensities (`1.5–3.5`) with warm tungsten/sodium/cyan hues that read cleanly at night without bloom blowout; ensured 3–6 authentic Jaipur color variants per colorable asset.
- **Pass 2A & 2B (147+ Full 3D Geometry Rebuilds + Re-capture `w9-0795.png`–`w9-1232.png`):** Rebuilt all 219 FAIL assets with proper multi-part 3D silhouettes (turned lathe vases/lamps, carved mandir arches & domes, multi-blade fans with cages/regulators, sculpted murtis & diyas, recessed appliance panels, draped curtains with rods/finials, framed art with stepped mouldings), followed by 438 re-captured frames → **213 PASS, 6 micro-polish catches**.
- **Micro-Polish Loop (`w9-1233.png`–`w9-1246.png`):** Fixed and re-verified all 6 catches (`decor.clock.digital_led`, `decor.cushion.velvet_pouf`, `decor.mat.doormat_halfmoon`, `decor.potplant.mini_cactus_pot`, `decor.tv.crt21.on`, `decor.utility.cctv_monitor`).
- **Pass 3 — GTA-6 Hero Elevation (`w9-1247.png`–`w9-1302.png`, 28 Sculpted Upgrades):** Elevated the 28 remaining simplest silhouettes to sculpted AAA detail:
  - **Potplants (5):** `blue_pottery_succulent` (2-tier 12-petal rosette + pebbles), `glass_bottle_pothos` (translucent teal bottle + water line + cascading leaves), `money_plant_clay` (moss pole + 12 spiralling variegated leaves), `peace_lily` (arching dark foliage + 4 white spathes with golden spadices), `snake_plant_ceramic` (variegated upright sword blades).
  - **Showpieces (6):** `wooden_owl` (lathe body, wings, large eyes, golden beak, ear tufts), `trophy_cup` (fluted brass chalice, welded tubular handles, marble plinth, gold nameplate), `brass_camel` (curved tubular neck, barrel & hump, crimson saddle), `elephant_single` & `elephant_pair` (barrel torso, flared ears, raised lucky trunks, ivory tusks, brocade howdah), `laughing_buddha` (lotus plinth, joyful raised arms holding gold yuanbao ingot).
  - **Lamps (4):** `plugin_nightlight` (glowing diffuser dome + brass collar), `mushroom_retro` (overhanging Bauhaus dome), `himalayan_salt` (hand-carved faceted rock-salt crystal), `downlight_puck` (stepped brushed aluminum bezel + frosted diffuser).
  - **Utility & AV (5):** `wire_coil` (circular coiled orange cable reel + hub + 3-pin plug), `dvd_player` & `settop_box` (brushed silver fascia + disc tray + glowing cyan/green LED readout), `ups_pc` (chamfered fascia + cooling vents + green status bar), `home_theater_21` (silver speaker rings + cyan LED).
  - **Appliances (4):** `toaster_2slice` & `toaster_4slice` (chrome top bezel, dark slots, lever, dial, amber LED), `mixer_grinder` & `mixer_chutney` (ivory tapered motor base, speed dial, brushed steel jar, curved ergonomic black handle, translucent dome lid).
  - **Cushions (4):** `bandhani_sq`, `patchwork_sq`, `sanganeri_sq`, `velvet_piped` (plump rounded pillow silhouette with gold edge piping & 4 corner tassels).

---

## 3. Texture Upgrades (`public/assets/objects/tex/decor/*.png` — 61 Total, 0 Errors)

Created/upgraded **18 crisp 64×64 textures** (14 vector SVG→PNG for geometric/UI/print clarity + 4 seamless organic textures):
- **Crisp SVG→PNG (14):** `calendar_wall_a.png`, `calendar_scenic_a.png`, `calendar_blocks_a.png`, `tv_screen_on.png`, `cctv_quad_feed.png`, `clock_face_digital.png`, `blue_pottery_plate.png`, `exhaust_louver_a.png`, `welcome_plaque_a.png`, `mandir_back_a.png`, `microwave_front_a.png`, `bamboo_chick_a.png`, `cooler_pad_a.png`, `doormat_rubber_a.png`.
- **Seamless Organic (4):** `fabric_velvet_a.png`, `terracotta_a.png`, `lampshade_linen_a.png`, `metal_brushed_steel.png`.

---

## 4. V6 Per-Family GTA-6 Gap Analysis (All 28 Sub-Families)

1. **`lamp` (42):** *vs GTA 6 this lacked* nuanced night emissive warmth (several shades blew out white or stayed dark) and refined Bauhaus/carved silhouettes on table & wall fixtures → *fixed by* linen shade texture (`lampshade_linen_a`), warm tungsten/sodium emissive calibration (`1.8–3.2`), and Pass-3 sculpted rebuilds of `mushroom_retro`, `himalayan_salt`, `plugin_nightlight`, and `downlight_puck`.
2. **`fan` (28):** *vs GTA 6 this lacked* authentic Indian ceiling-fan downrod/canopy proportions, dusty blade wear, and readable exhaust louver slats → *fixed by* rebuilding ceiling canopies/motor housings/decorative brass trims, adding `exhaust_louver_a.png` + `metal_dusty_fan.png`, and tightening LOD1/LOD2 blade silhouettes.
3. **`utility` (22):** *vs GTA 6 this lacked* recognizable domestic electronics fascias (CCTV monitors, UPS units, coils, stabilizers looked like plain grey boxes) → *fixed by* adding `cctv_quad_feed.png`, chamfered front fascias with LED status bars on `ups_pc`/`inverter_*`/`stabilizer_*`, and a coiled toroidal cable reel with 3-pin plug on `wire_coil`.
4. **`devotional` (18):** *vs GTA 6 this lacked* genuine brass specular depth and sculpted temple iconography on murtis, kalash, bells, and thalis → *fixed by* calibrated hammered-brass PBR, layered lathe/sculpted silhouettes on `murti_ganesh`, `murti_lakshmi_ganesh`, `kalash_coconut`, and `aarti_thali_brass` with kumkum/diya accents.
5. **`painting` (18):** *vs GTA 6 this lacked* stepped 3D frame profiles and museum-grade Rajasthani art framing (flat slabs clipped into walls) → *fixed by* recessed canvases with mitered teak/antique-brass frame rails, glass glint, and balanced Pichwai/Phad/Ganesha/Nahargarh artwork contrast.
6. **`appliance` (16):** *vs GTA 6 this lacked* tactile kitchen appliance hardware (handles, dials, slots, translucent lids, microwave control panels) → *fixed by* `microwave_front_a.png`, brushed steel PBR, and Pass-3 sculpted rebuilds of `mixer_grinder`, `mixer_chutney`, `toaster_2slice`, and `toaster_4slice`.
7. **`cooling` (16):** *vs GTA 6 this lacked* wet khas/honeycomb pad texture on desert coolers and crisp AC louver/display detail → *fixed by* `cooler_pad_a.png`, rusted/weathered metal variants on `desert_cooler_rusted`, and recessed split/window AC intake grilles with subtle temperature LEDs.
8. **`curtain` (16):** *vs GTA 6 this lacked* vertical pleat depth, proper rod/finial mounting, and crisp woven bamboo chick slats → *fixed by* multi-fold pleated silhouettes, brass/teak curtain rods with end finials, tie-backs on parted/door curtains, and `bamboo_chick_a.png`.
9. **`photoframe` (16):** *vs GTA 6 this lacked* bevelled frame depth, hinged tabletop stands, and clean multi-frame gallery spacing → *fixed by* adding rear easel struts on desk frames, brass filigree rims, and cohesive wall-cluster spacing (`family_cluster_7`, `memory_wall_9`).
10. **`av` (14):** *vs GTA 6 this lacked* crisp front-panel audio/video hardware (speaker driver rings, disc trays, illuminated channel readouts) → *fixed by* Pass-3 rebuilds of `dvd_player`, `settop_box`, and `home_theater_21` with brushed silver fascias, acoustic grilles, and glowing cyan/green LEDs.
11. **`rug` (14):** *vs GTA 6 this lacked* believable woven matte sheen (early rugs reflected like vinyl) and crisp Jaipur dhurrie/Persian border geometry → *fixed by* high-roughness textile PBR (`r=0.88–0.94`), fringed edge strips, and grounded 1–2 cm pile thickness with zero z-fighting.
12. **`showpiece` (14):** *vs GTA 6 this lacked* recognizable hand-carved Rajasthani handicraft silhouettes (elephants, camels, owls, trophies read as stacked primitives) → *fixed by* Pass-3 sculpted rebuilds of `wooden_owl`, `trophy_cup`, `brass_camel`, `elephant_single`, `elephant_pair`, and `laughing_buddha`.
13. **`tv` (14):** *vs GTA 6 this lacked* lively lit screens on "on" TVs (glowing flat rectangles or dead dark glass) and curved CRT depth → *fixed by* `tv_screen_on.png` with balanced night emissive (`1.8–2.2`), slim bezels/V-stands on LEDs, and recessed curved CRT tubes with rotary dials.
14. **`clock` (12):** *vs GTA 6 this lacked* crisp readable faces (especially glowing red/green digital LEDs and ornate pendulum/sunburst frames) → *fixed by* `clock_face_digital.png` with clean night emissive, glass lenses, and stepped brass/wood bezels across wall and bedside clocks.
15. **`cushion` (12):** *vs GTA 6 this lacked* soft plump pillow volume and Jaipur textile craftsmanship (early cushions read as sharp bricks) → *fixed by* Pass-3 rounded plump cushion geometry with gold edge piping and 4 corner tassels (`bandhani_sq`, `patchwork_sq`, `sanganeri_sq`, `velvet_piped`) plus pleated `velvet_pouf` with `fabric_velvet_a.png`.
16. **`hanging` (12):** *vs GTA 6 this lacked* authentic Rajasthani textile drape, dowel hangers, and festive marigold/fabric toran layering → *fixed by* wooden hanging dowels with cords, fringe/tassel trims, and crisp alpha-cutout torans that read cleanly against Jaipur pink walls.
17. **`linen` (12):** *vs GTA 6 this lacked* stacked/folded cloth silhouette variety (razais and bedsheets looked rigid) → *fixed by* layered folded stacks with contrasting Jaipur block-print bands, tied bistar rolls, and draped tablecloth overhangs with matte cotton PBR.
18. **`books` (10):** *vs GTA 6 this lacked* varied spine heights, page-block contrast, and traditional red-cloth `bahi_khata` ledger character → *fixed by* staggered book rows with `book_spines_row.png`, cream page edges, brass bookends, and cloth-bound Jaipur account ledgers.
19. **`calendar` (10):** *vs GTA 6 this lacked* legible date grids and iconic Indian shop/deity wall calendar layouts → *fixed by* 3 dedicated crisp SVG textures (`calendar_wall_a.png`, `calendar_scenic_a.png`, `calendar_blocks_a.png`) with metal binding strips and hanging loops.
20. **`diya` (10):** *vs GTA 6 this lacked* convincing warm oil-flame glow at night and ornate temple brasswork on multi-tier stands → *fixed by* calibrated golden-amber flame emissives (`2.6–3.4`), `terracotta_a.png` clay bowls, and sculpted 5-tier `deepstambh_five_tier` & `brass_peacock` stands.
21. **`mandir` (10):** *vs GTA 6 this lacked* architectural Jaipur temple richness (carved cusped arches, shikhara domes, warm interior shrine glow) → *fixed by* `mandir_back_a.png`, turned pillars, stepped makrana-marble/pink-wood plinths, and subtle warm interior shrine lighting.
22. **`potplant` (10):** *vs GTA 6 this lacked* organic botanical silhouettes (leaves looked like stiff green blocks) and authentic Jaipur pottery glazes → *fixed by* Pass-3 botanical rebuilds (`blue_pottery_succulent`, `glass_bottle_pothos`, `money_plant_clay`, `peace_lily`, `snake_plant_ceramic`) + `terracotta_a.png` and ceramic glaze PBR.
23. **`vase` (10):** *vs GTA 6 this lacked* graceful turned silhouettes and truthful material contrast across Jaipur blue pottery, brass surahis, glass, and terracotta → *fixed by* smooth lathe profiles, distinct glaze/metal/translucency PBR, and neck/rim lip details.
24. **`mat` (9):** *vs GTA 6 this lacked* tactile coir/rubber/grass weave and clean curved geometry on `doormat_halfmoon` → *fixed by* `doormat_rubber_a.png`, semicircular ribbed half-moon rebuild, and matte natural-fiber roughness on chataai and pooja asans.
25. **`certificate` (8):** *vs GTA 6 this lacked* crisp official document framing, gold seals, and glass reflection → *fixed by* stepped walnut/brass frames, crisp `certificate_diploma.png` seal contrast, and tilted wood plaque mounts.
26. **`mirror` (8):** *vs GTA 6 this lacked* realistic reflective glass depth and ornate Jaipur jharokha/sunburst/blue-pottery framing → *fixed by* low-roughness metallic-backed mirror glass (`m=0.92, r=0.06`), carved jharokha arches, and brass sunburst rays.
27. **`tableware` (8):** *vs GTA 6 this lacked* authentic Indian steel/brass kitchenware gleam and multi-tier tiffin/casserole detailing → *fixed by* `metal_brushed_steel.png`, clasped 3-tier `tiffin_dabba`, insulated `casserole_milton` lid ribs, and brass jug/tea-set trays.
28. **`wallprop` (8):** *vs GTA 6 this lacked* crisp Jaipur blue-pottery plate art, carved welcome lettering, and brass key-rack hooks → *fixed by* `blue_pottery_plate.png`, `welcome_plaque_a.png`, sculpted terracotta mask relief, and 3D curved key hooks.

---

## 5. V4 Family Coherence & V5 In-Situ Jaipur Rooms

- **V4 (`w9-fam-01.png`–`w9-fam-14.png`):** All 14 batch-16 composite grids verified cohesive real-world scale, consistent Jaipur color palette, and distinct silhouettes across lamps, fans, cooling, appliances, TVs/AV, utility, devotional/mandir/diyas, paintings/mirrors/photoframes, clocks/calendars/certificates, curtains/hangings/rugs/mats, cushions/linen, potplants/vases, showpieces, and tableware/books/wallprops.
- **V5 (`w9-insitu-01.png`–`w9-insitu-24.png`):** Verified 8 composed Jaipur rooms (`living_room`, `puja_room`, `jaipur_bedroom`, `kitchen_counter`, `veranda_balcony`, `study_desk`, `haveli_gallery`, `shop_counter`) across **DAY**, **GOLDEN**, and **NIGHT** lighting — confirming zero floating parts, natural scale harmony, warm readable night lighting, and GTA-6-grade interior density.

---

## 6. Curated Evidence (`research/qa/part4-w9/`)

50 curated `≤200 KB` screenshots (max 186.7 KB) + `capture_w9.mjs` committed:
- **24 Hero & Pass-3 Sculpted Assets** (`w9-0797.png`–`w9-1295.png`)
- **10 V4 Batch-16 Family Composite Sheets** (`w9-fam-01.png`–`w9-fam-14.png`)
- **16 V5 In-Situ Jaipur Room Scenes** (`w9-insitu-01.png`–`w9-insitu-24.png`, DAY/GOLDEN/NIGHT across all 8 rooms)
