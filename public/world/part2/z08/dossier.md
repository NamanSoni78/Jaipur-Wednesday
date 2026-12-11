# Zone Z08 Dossier — Jal Mahal & Man Sagar Lake (Pass 2 GTA-6 1:1 Overhaul)

**Zone:** `z08` — Jal Mahal & Man Sagar Lake (`c14_3`, `c14_4`, `c15_3`, `c15_4`, `c16_3`, `c16_4`)  
**Total Hand-Authored Placements:** **2,198** (up from 639 in Pass 1)  
**Procedural Coverage:** **68 / 68 buildings (100.0%)**, **24 / 24 road polylines (100.0% G4)**  
**Custom `handmade_z08` Recipes Authored:** 6 bespoke catalog objects (104 placements across `z08`):
- `handmade_z08.binocular.stand.brass.a` (coin-operated brass telescope stands on sunset viewing decks)
- `handmade_z08.boat.rowboat.wooden.a` (weathered wooden Rajasthani shikara/rowboats moored at royal & shore ghats)
- `handmade_z08.waterfront.debris.hyacinth.a` (water hyacinth & monsoon silt drift mats at culvert outfalls)
- `handmade_z08.promenade.viewing.deck.a` (cantilevered Karauli/Dholpur red-sandstone sunset viewing decks)
- `handmade_z08.jalmahal.terrace.paving.a` (Makrana marble & sandstone Chameli Bagh geometric courtyard slabs)
- `handmade_z08.promenade.vendor.canopy.a` (Jaipur cloth-canopy sunset vendor stalls for chai, bhutta, chaat & crafts)

**Creative & Historical Grounding:** Grounded in `public/world/part2/z08/notes.md`, JDA/KGK Group's 1 km Jal Mahal lakefront promenade renovation along Amer Road, Chameli Bagh rooftop garden restoration, Kiari Bagh southeast Mughal Char-Bagh, and Raja Man Singh I's 1610 Man Sagar Dam & Darbhawati spillway.

---

# `c14_4` — Jal Mahal & West Man Sagar Lakefront Promenade (Pass 2 GTA-6 1:1 Overhaul)

## Overview & QA Status
- **Chunk:** `c14_4` (origin `(1600.0, -2400.0)`, span `x ∈ [1600, 2000]`, `z ∈ [-2400, -2000]`)
- **Total Placements:** **682** (upgraded from Pass 1's 218 sparse placements; +213% density)
- **Building Coverage (G2):** **100.0% (28/28)** — `b0..b27` all explicitly authored with `src: "b<i>"`
- **Road Coverage (G4):** **100% (79/79 samples)** across all 14 road polylines (`rd0..rd13`)
- **QA Gate Result (`python3 tools/part2/qa_zones.py --zone z08`):** **PASS — 0 errors, 0 warnings** (`G0..G6` all clean, including zero cross-chunk overlaps with `c14_3` and `c15_4`).

---

## Custom `handmade_z08` Recipe Deployment (51 placements)
| Recipe | Count | Placement Context |
| --- | ---: | --- |
| `handmade_z08.jalmahal.terrace.paving.a` | 27 | Full Chameli Bagh rooftop courtyard paving (`chameli_inlay`, `makrana_courtyard`, `buff_sandstone`) |
| `handmade_z08.binocular.stand.brass.a` | 8 | Brass binocular-wallah tripods clustered at the 5 prime Jal Mahal sunset viewpoints |
| `handmade_z08.promenade.viewing.deck.a` | 5 | Cantilevered red/pink/buff sandstone sunset viewing decks projecting over Man Sagar Lake |
| `handmade_z08.promenade.vendor.canopy.a` | 4 | Sunset bazaar canopies (`marigold_pink`, `indigo_cream`, `vermilion_gold`, `bazaar_teal`) |
| `handmade_z08.waterfront.debris.hyacinth.a` | 4 | Floating hyacinth/silt drift mats at 3 culvert outfalls + SW sheltered cove |
| `handmade_z08.boat.rowboat.wooden.a` | 3 | 2 moored at Jal Mahal west/south water-gate landings + 1 at west-shore boat launch |

---

## District-by-District Breakdown

### 1. Jal Mahal Palace (`b12`, 119 placements)
- **360° Perimeter Sandstone Enclosure:** Closed all 4–5m Pass 1 gaps around `(1959.9..1989.9, -2328.1..-2282.1)` with tightly abutted alternating `heritage.water.jalmahal.bay.a`, `heritage.haveli.court.arcade.a`, `heritage.fort.wall.section.a`, `heritage.water.baoli.archwall.a`, and the south royal water-gate (`heritage.water.kund.entry.a`), crowned with a stacked balustrade/jali parapet ring (`heritage.water.jalmahal.balustrade.a`, `heritage.haveli.parapet.jali.a`, `rooftop.parapet.jaali.sandstone_3m`).
- **Four Corner Chhatris & Cutwater Piers:** NW, NE, SW, and SE corners feature stepped `heritage.water.jalmahal.pier.a` lake piers and `heritage.chhatri.cenotaph.plinth.a` corner bastions supporting `heritage.water.jalmahal.corner.chhatri.a` octagonal towers.
- **Paved Chameli Bagh Rooftop Courtyard:** Completely carpeted the interior with 27 `handmade_z08.jalmahal.terrace.paving.a` tiles plus raised sandstone parterre plinths (`heritage.temple.jagati.plinth.a`, `heritage.water.ghat.platform.a`), eliminating all exposed brown DEM dirt.
- **Hero Courtyard Features:** Central `heritage.chhatri.baradari.a`, twin carved `heritage.water.fountain.lotus.a` fountains along the N–S royal axis, 4 symmetrical rose/marigold/chandni-jasmine/hedge parterre quadrants, 8 palace heritage lamps (`lights.post.heritage.jalmahal.a`, `lights.post.heritage.lantern.hex.a`), and 2 moored wooden rowboats (`handmade_z08.boat.rowboat.wooden.a`) at the west and south water landings.

### 2. West & SW Lakefront Promenade (`b13..b27` + `new`, 268 placements)
- **Continuous 400m Kota Stone Promenade (`z = -2396.5..-2003.5`):** Tightly abutted `roads.footpath.kota_2x5m`, `paver_2x5m`, `red_oxide_2x5m`, and `kota_concrete_patch` walkway slabs (double-width along the central sunset stretch `-2345..-2150`), edged by continuous `roads.side.bridge_parapet_jaipur_5m` sandstone balustrades broken only at 5 cantilevered `handmade_z08.promenade.viewing.deck.a` platforms and 4 stepped `heritage.water.ghat.steps.a` descents.
- **Sunset Vendor Row & Street Life:** 4 `handmade_z08.promenade.vendor.canopy.a` stalls, 8 `handmade_z08.binocular.stand.brass.a` viewing stands, 16 Jaipur evening food/craft carts & bamboo stalls (chai tapris, charcoal bhutta carts, golgappa chaat, matka kulfi, tender coconut, lac bangles, balloons, garlands, pav-bhaji), a camel-ride waiting area with `vehicles.camel.cart.a`, stone/cast-iron promenade benches, Swachh Bharat twin bins, 19+ heritage chhatri/lantern streetlamps every ~20m, and shaded neem/gulmohar/ashoka/palm/peepal avenue trees.
- **Paid Tourist Parking Bay (`x ≈ 1635..1654, z ≈ -2126..-2050`):** JDA parking toll cabin (`street.misc.cabin.b`), barrier/signage (`street.traffic.parking.c`, `street.traffic.sign.a`), tourist mini-bus, Force Tempo Traveller, 4 parked cars/taxis, 3 CNG auto-rickshaws, and a 5-scooter two-wheeler row.
- **Waterfront Ecology & Waterfront Law:** Zero buildings between Amer Road and the water except ghats (`b13..b27`), open in-lake chhatri bastions (`b4, b5`), and Jal Mahal (`b12`). Added 1 shore-moored `handmade_z08.boat.rowboat.wooden.a`, 3 stormwater culvert outfalls with 4 `handmade_z08.waterfront.debris.hyacinth.a` drift mats, and 34 shoreline reed/sarkanda clusters (`vegetation.reed.*`).

### 3. Amer Road & Service Lanes (`rd0..rd13`, 68 road placements)
- Tightly abutted 2-lane carriageways (`roads.seg.2l_7m_10m_*` / `5m_dashed`) along divided **Amer Road** (`rd6, rd10, rd11, rd13`) and 4–5m walled/service lanes (`rd0..rd5, rd7..rd9, rd12`), achieving **100% G4 coverage (79/79)** with clean stitching to `c14_3` (`z = -2400`), `z12` (`z = -2000`), and `c15_4` (`x = 2000`).

### 4. All 12 Building Footprints (`b0..b11`, 227 placements)
- **In-Lake Water-Ghat Chhatri Bastions (`b4, b5`, 10 placements):** Both sit below lake level (`25.97m < 26.44m`) and are built strictly as open sandstone platforms (`heritage.water.ghat.platform.a`) topped by open chhatris (`heritage.water.ghat.chhatri.a`, `heritage.chhatri.dome8.b`), flanking cutwater piers, aarti lamp poles, and aquatic reeds.
- **10 Enclosed 4-Sided Multi-Storey Jaipur Structures (`b0..b3, b6..b11`, 217 placements):** Every building west of Amer Road (lakeside havelis, textile showrooms, gem/bangle ateliers, heritage lodge, rooftop cafe, guesthouse) is enclosed on all 4 sides (east front, west rear, north/south walls) with 2–3 stacked storeys (`y = lower_top + 0.005`), scalloped/jali rooftop parapets, carved Rajasthani arched doors, projecting jharokha balconies, storefront awnings, Jaipur bazaar signage, rooftop Sintex water tanks, AC outdoor units, DTH dishes, and street-level shop props.

## Chunk `c14_3` — North Lakefront Promenade, Man Sagar North Ghats & Amer Road North (`536 placements`)

### Urban & Waterfront Composition
Chunk `c14_3` (`x = 1600..2000`, `z = -2800..-2400`) carries the western shoreline of Man Sagar Lake northward from the Jal Mahal core (`c14_4`) toward the Khazana Valley climb into Amer (`z07`). The Pass 2 overhaul replaces the sparse Pass 1 sketch (168 placements) with **536 hand-authored placements**, closing all bare dirt gaps along the 400 m lakefront walk and upgrading every roadside building shell into an enclosed four-sided multi-storey Jaipur elevation while strictly observing the **Waterfront Law** (zero commercial or residential structures east of the shore corridor other than stepped ghats and the viewing bastion).

### Continuous 400 m Kota Promenade & Amer Road North (`rd0`)
- **Amer Road North (`rd0`, 9 segments, 100% G4 coverage):** Tightly abutted `roads.seg.walled_4m_*` carriageway modules (`pink_kerb`, `plain`, `worn`, `patched`, and `5m` border terminals) track the real `rd0` alignment from `(1620.0, -2721.4)` to `(1622.2, -2800.0)` with clean northern edge stitching into `z07`.
- **400 m Kota Stone Lakefront Walk (78 slabs):** Continuous `roads.footpath.kota_2x5m`, `kota_1_5x5m`, `kota_concrete_patch`, and `paver_2x5m` slabs thread uninterrupted from `(1615.6, -2400.2)` — directly meeting `c14_4`'s southern promenade slab at `(1615.8, -2397.2)` — northward through the `b28` viewing forecourt and along the lakeside shoulder of `rd0` to `z = -2797.5`.
- **Promenade Street Furniture:** 16 alternating heritage streetlamps (`lights.post.heritage.chhatri.a`, `jalmahal.a`, `lantern.double.a`, `globe.twin.a`, `lantern.hex.a`), 7 sandstone and cast-iron lakefront benches facing east across the lake, and JMC twin Swachh waste bins punctuate the walk with organic non-grid spacing.

### Hero North Viewing Pavilion (`b28`) & Sunset Bazaar Pocket
- **Viewing Bastion (`b28`):** Three staggered `handmade_z08.promenade.viewing.deck.a` bays (`karauli_red`, `dholpur_pink`, `jodhpur_buff`) project eastward across `x = 1612.2..1622.6` at `z = -2600.2`, approached over two `handmade_z08.jalmahal.terrace.paving.a` forecourt inlays (`chameli_inlay`, `buff_sandstone`) and shaded on the north plaza by a four-pillar red-sandstone chhatri (`heritage.chhatri.dome4.b`).
- **Jal Mahal Sightlines:** Four `handmade_z08.binocular.stand.brass.a` stands (`aged_brass`, `patina_bronze`, `painted_indigo`, `jaipur_maroon`) are mounted atop the viewing decks at `y = deck_top + 0.005`, aimed south-southeast (`rotY = 138°..154°`) directly across open Man Sagar water toward Jal Mahal's Chameli Bagh terrace.
- **Sunset Vendor Row:** Two `handmade_z08.promenade.vendor.canopy.a` canopies (`marigold_pink` and `vermilion_gold`) flank the pavilion approaches, paired with kulhad masala chai (`market.cart.chai.tapri.a`), charcoal-roasted bhutta (`market.cart.corn.bhutta.a`), matka kulfi (`market.cart.kulfi.a`), and chilled tender coconut (`market.cart.coconut.b`) stalls.

### Stepped Man Sagar North Ghats (`b12..b27`) & Lakefront Ecology
- **16 Stepped Ghat Terraces (65 placements, 100% coverage):** Every procedural ghat wall (`b12..b27`) is dressed with alternating red- and buff-sandstone parapets (`roads.side.bridge_parapet_jaipur_5m`, `heritage.water.jalmahal.balustrade.a`, `heritage.water.kund.wall.a`), east-facing stepped water descents (`heritage.water.ghat.steps.a`, `baoli.steps.straight.a`, `ghat.steps.corner.a`, `ghat.platform.a`), and ghat chhatris/aarti poles on the primary landings (`b12`, `b15`, `b20`, `b23`, `b25`).
- **Northern Boat Mooring & Outfall Ecology:** One `handmade_z08.boat.rowboat.wooden.a` (`weathered_teak`) lies moored at the northern boat ghat (`b15`, `x = 1632.6, z = -2747.8`). Two stormwater culvert outfalls (`roads.side.culvert_box_mouth` at `z = -2534.5` and `roads.surf.drain_culvert_outfall` at `z = -2717.5`) discharge into 6 drifting `handmade_z08.waterfront.debris.hyacinth.a` mats (`hyacinth_green`, `monsoon_silt`, `dry_summer_drift`), bordered by 26 shoreline `river_reeds`, `sarkanda_green`, `sarkanda_dry`, and `fountain_grass` marsh clusters along the full western bank.

### Enclosed Four-Sided Multi-Storey Amer Road Architecture (`b0..b11`)
- **All 12 West-Frontage Footprints Enclosed (262 placements, 100% coverage):** Every structure west of the promenade (`b0..b11`) is rebuilt with four enclosed perimeter walls (front portal/shutter, rear masonry wall, south/north flank walls) and cleanly stacked 2nd- and 3rd-floor stories (`y = lower_top + 0.005`), spanning named Jaipur corridor typologies: Amer Road Marble & Sandstone Handicraft Emporium (`b0`), Pink City Carpet & Block-Print Corner Haveli (`b1`, 3-storey), Khazana Valley Guest House (`b2`), Jal Mahal View Chai Corner (`b3`), the 93 m Amer Road Heritage Bazaar Arcade (`b4`), Rajputana Tourist Dhaba & Sweet Mart (`b5`), Man Sagar Gems Workshop (`b6`), Lakeview Corner Tower Haveli (`b7`, 3-storey), Brassware House (`b8`), the 3-storey Grand Jal Tarang Heritage Lodge (`b9`), Southern Border Silk House (`b10`, 3-storey), and Khazana Valley North Gate Dhaba (`b11`).
- **Facade, Rooftop & Street-Level Craft:** Upper elevations feature 6 carved projecting jharokha balconies (`heritage.haveli.jharokha.*`), sandstone/merlon rooftop parapets, 12 bilingual commercial shop signboards + 2 roadside dhaba menu boards, 12 overhead Sintex water storage tanks, 7 rooftop split-AC compressor units, and rooftop chhatris on the long havelis, while ground frontages carry 12 striped bazaar cloth awnings, brass/carpet/garment displays, visicoolers, bougainvillea planters, and plank seating benches.

### Avenue Trees, Transit & Street Life
- **Avenue Canopy (19 trees):** Grounded near procedural tree coordinates (`tr0..tr10`) and extended with an avenue rhythm of neem, flowering gulmohar, pruned whitewashed ashoka, amaltas, and date palm trees.
- **Transit, Vehicles & Infrastructure:** One Jaipur-pink heritage JCTSL bus stop shelter (`street.shelter.busstop.b`), bus route pole, and CNG auto-stand sign anchor the mid-north layby (`z = -2654`), accompanied by 12 parked vehicles (3 CNG/decorated auto-rickshaws, 3 scooters, 2 motorcycles, 4 tourist Innova/Ambassador/sedan cabs), 3 highway/district stone milestones (`z = -2468, -2620, -2768`), and 7 JVVNL concrete power poles running along the west utility verge.

### Chunk c15_3 — Open Man Sagar Lake Water Basin (0 Placements)

- **Canvas:** 0 procedural buildings, 0 roads, 0 trees; entire `400 m × 400 m` tile (`x ∈ [2000, 2400]`, `z ∈ [-2800, -2400]`) lies inside the central open-water basin of Man Sagar Lake at water level `26.44 m` (`2644 cm`).
- **Deliberate Authorship Decision:** Zero placements are authored in `c15_3` so the unobstructed engine water plane preserves the iconic long-axis reflection of Jal Mahal, the Nahargarh ridge, and the Aravalli hills without floating artifacts or artificial islands. Migratory bird and reed activity stays properly confined to the shallow shoreline margins in `c14_3`, `c14_4`, `c15_4`, and `c16_3`.

## Chunk `c15_4` — Kiari Bagh Char-Bagh & Southeast Man Sagar Promenade (`x ∈ [2000, 2400]`, `z ∈ [-2400, -2000]`)

### Pass 2 Overhaul Summary
Transformed `c15_4` from a sparse 131-placement Pass 1 shell into a lush, 534-placement Mughal heritage garden and southeast Man Sagar lakefront promenade (`coverage 100.0% (6/6)`, `roads 77/77 (100%)`, `0 errors / 0 warnings`). The northwest diagonal half of `c15_4` lies under Man Sagar Lake (`26.44 m` water datum), while the southeast terrace (`27.7–31.4 m` elevation) now hosts the restored **Kiari Bagh Char-Bagh** four-quadrant garden, six enclosed Jaipur heritage/utility buildings (`b0..b5`), a continuous lakefront viewing promenade aimed across the water at Jal Mahal (`(1974.9, -2305.1)`), and dense shoreline wetland ecology with three stormwater outfalls.

### Road & Walkway Stitching (`rd0..rd5`, 99 placements — 100% G4)
- **Southern Park Approaches (`rd0`, `rd3`):** Tightly abutted `roads.seg.1l_10m_*` and `roads.seg.walled_4m_10m_*` segments stitch cleanly across `z = -2000` into `z12` at `(2008.8, -2000.0)` and `(2181.6, -2000.0)`, converging at the Kiari Bagh south gatehouse junction (`(2115.5, -2083.8)`).
- **Winding SE Lakefront Promenade (`rd1`, 342 m):** Continuous single-lane carriageway and Kota/red-oxide promenade pavers trace all 42 vertices from `(2082.2, -2058.1)` past `b0`/`b1` and along the entire Jal Mahal viewing bank to `(2331.2, -2197.6)`.
- **Kiari Bagh Geometric Garden Paths (`rd2`, `rd4`, `rd5`):** Red-oxide sandstone and Kota stone footpath slabs (`roads.footpath.red_oxide_2x5m`, `kota_2x5m`, `paver_2x5m`) articulate the perimeter loop around `b2` and its twin NW lakeside axial terrace spurs.

### Enclosed 4-Sided Structures (`b0..b5`, 134 placements — 100% G2)
- **`b0` (`2092.9, -2085.0`, 1F, 10.8×8.9 m) — Kiari Bagh South Gatehouse & Ticket Lodge:** Four-sided Jaipur pink and sandstone ashlar walls topped with crenellated coping, a carved `heritage.haveli.doorway.pol.a` portal, rooftop Sintex tank, JDA park trail map, heritage sandstone street sign, and an adjacent **`handmade_z08.promenade.vendor.canopy.a`** (`marigold_pink`) gardener/refreshment kiosk flanked by chai and coconut carts.
- **`b1` (`2193.6, -2099.9`, 2F, 9.9×11.7 m) — PWD Heritage Garden Pavilion & Interpretation Office:** Two-storey lime-white and weathered Jaipur pink masonry enclosure with stacked upper walls, stone slab roof coping, double stone portal (`doors.frame.stone.double_portal`), rooftop 1500 L tank, and a teak PWD conservation noticeboard.
- **`b2` (`2163.3, -2148.2`, 2F, 12.1×16.4 m) — Historic Kiari Bagh Royal Garden Baradari Pavilion:** Two-storey sandstone ashlar and pink-plaster heritage hall facing Man Sagar Lake through a wide cusped arch (`heritage.arch.cusped.wide.a`), crowned by twin rooftop sandstone chhatris (`heritage.chhatri.rooftop.small.a/b`), flanked by `handmade_z08.jalmahal.terrace.paving.a` courtyard aprons and a red-sandstone lotus fountain forecourt.
- **`b3` (`2093.6, -2119.5`, 2F, 3.8×2.9 m) — Man Sagar Lakeside Pump House & Valve Tower:** Compact two-storey enclosed lime-white/brick pump tower with rolling steel service shutter, 2000 L overhead tank, and exterior Kirloskar irrigation booster pump.
- **`b4` (`2095.3, -2104.1`, 2F, 4.7×13.5 m) — Mali & Caretaker Quarters:** Two-storey plastered garden-staff wing with painted double entry door, stone slab coping, rooftop water tank, and a Mughal-jaali iron compound gate (`walls_gates.gate.steel_double_jaali.mughal_360`).
- **`b5` (`2083.3, -2109.2`, 2F, 6.1×3.1 m) — Irrigation Utility & Electrical Switch Room:** Two-storey painted-brick switch room backed by weathered Jaipur pink compound walls, a JVVNL H-pole transformer (`power_infra.dt.substation.hpole_full.a`), metering kiosk, HV danger plate, and PCC feeder poles along `rd0`.

### Mughal Char-Bagh / Kiari Bagh Garden (`(2262, -2115)`, 169 placements)
- **Central Baradari Plaza & Cross-Axial Walkways:** Anchored by `heritage.chhatri.baradari.a` (`red_sandstone`), a Makrana marble lotus fountain (`heritage.water.fountain.lotus.a`) on the north axis, and a sandstone reflecting hauz (`heritage.mosque.hauz.tank.a`) on the south axis. Eighteen **`handmade_z08.jalmahal.terrace.paving.a`** inlaid courtyard slabs (`chameli_inlay`, `makrana_courtyard`, `buff_sandstone`) alternate with red-oxide and Kota walkways radiating north to `rd1`, west to `b1`/`b2`, south to the park lawn, and east toward the lakeside orchard.
- **Four Enclosed Mughal Quadrants (NW, NE, SW, SE):** Cornered by four sandstone garden chhatris (`heritage.chhatri.garden.a`, `dome4.b`, `jali.a`) and entered through magenta bougainvillea arch trellises (`vegetation.bougainvillea.arch_trellis`). Clipped hedges and palace sandstone flowerbeds enclose irrigated lawn turf clusters, circular rose/marigold parterres, flowering hibiscus/oleander/chandni beds, formal axial pruned Ashoka avenues, and heritage shade/fruit trees.

### Lakefront Viewing Terraces & SE Shoreline Ecology (`132 placements` across promenade, shoreline & `tr` grove)
- **Jal Mahal Panorama Terraces:** Two **`handmade_z08.promenade.viewing.deck.a`** platforms (`karauli_red` at `(2216, -2194)` and `dholpur_pink` at `(2280, -2198.5)`) and three **`handmade_z08.binocular.stand.brass.a`** stands (`aged_brass`, `patina_bronze`, `jaipur_maroon`) are rotated directly toward Jal Mahal across the lake, bordered by carved sandstone balustrades, Jaipur crenellated parapets, heritage chhatri lamps, sandstone benches, and Rajasthan Tourism orientation plaques.
- **East-Bank Royal Garden Ghat & Moored Rowboat:** Stepped sandstone ghat (`heritage.water.ghat.platform.a`, `steps.a`, `chhatri.a`) at `(2317.5, -2203.2)` with one **`handmade_z08.boat.rowboat.wooden.a`** (`weathered_teak`) moored at the water's edge.
- **Outfalls, Embankment Riprap & Wetland Reeds:** Three shoreline stormwater outfalls—a SW box culvert near `b3` (`(2079.5, -2118.2)`), a central-SE sandstone pipe culvert (`(2236.5, -2214.2)`), and an eastern twin-pipe culvert (`(2345.5, -2236.5)`)—each discharge into floating **`handmade_z08.waterfront.debris.hyacinth.a`** mats (5 total across `hyacinth_green`, `monsoon_silt`, and `dry_summer_drift`). Sixteen stone embankment pitching and retaining boulder runs and **39 shoreline reed, sarkanda, and marsh grass clusters** stabilize the wet bank.
- **Heritage Tree Canopy (67 trees total):** Forty-five ground-truth trees grounded directly on real `tr0..tr56` coordinates along the eastern lakeside grove (`x = 2318..2400`) complement 22 axial Ashoka, date palm, gulmohar, amaltas, neem, peepal, pilkhan, and mango trees across the Char-Bagh and southern approach lawns.

### Chunk c16_3

- **Geography & Elevation:** Northeastern Aravalli ridge wilderness above the eastern shore of Man Sagar Lake (`x = 2400..2800`, `z = -2800..-2400`), spanning rising quartzite bluffs (`26.0–33.3 m`), the Amber–Nahargarh border pass (`rd0`), and 227 procedural tree clusters (`tr0..tr226`).
- **Authored Density:** 170 deliberate placements (up from 30 in Pass 1) — 150 native dry-deciduous flora & quartzite outcrops, 7 dry-stone terrace wall bays, 3 hilltop sandstone lookout & shrine pieces, 6 border-pass carriageway/culvert/guard-stone units, plus solar/heritage lighting and milestone signage.
- **Forested Eastern Ridge:** Rebuilt the stripped canopy across `tr` clusters in the northern slopes (`z = -2800..-2700`) and southeastern mudflat margin (`z = -2500..-2400`) using mixed kikar, gnarled neem, peepal, gulmohar, wild date palm, amaltas, and sheesham paired with ber/lantana scrub, prickly pear cactus, dry Aravalli grass tufts, and iron-stained quartzite boulders; sarkanda and river reeds line the low southeastern shoreline.
- **Hilltop Chhatri Lookout & Shrine:** Crowned the prominent `29.1 m` western-facing knoll at `(2624, -2660)` with a four-pillared red sandstone chhatri, buff sandstone mata shrine, deep stambh, tulsi pedestal, viewing bench, heritage stone lamp, sacred peepal, and a seven-bay curved quartzite rubble terrace wall overlooking Jal Mahal.
- **NE Pass Track (`rd0`):** Tightly abutted gravel-shouldered single-lane carriageway across the `(2798.8, -2800.0)` border saddle stitching cleanly into `z04`/`z05`, detailed with a sandstone pipe culvert, weathered PWD kilometer stone, whitewashed guard stones, and an off-grid solar hill pole (100% G4 coverage).

### Chunk c16_4

- **Embankment & Settlement Context:** Historic 1610 Man Sagar Dam embankment, Darbhawati river spillway compound (`b1`), east-bank service settlement (`b0, b2, b3, b4`), dam access road (`rd0`), Kagdiwara–Jaisinghpura Khor foothills track (`rd1`), and 319 procedural woodland clusters (`tr0..tr318`).
- **Coverage & Totals:** 276 bespoke placements (up from 92 in Pass 1) — 100% G2 footprint coverage (`5/5` buildings) and 100% G4 road coverage (`45/45` samples across `rd0` and `rd1`).
- **1610 Man Sagar Dam Sluice Compound (`b1`):** Constructed an enclosed `53.5 × 29.4 m` multi-bay sandstone dam enclosure (`b1`) aligned to the lakefront embankment (`rotY = -11°`), combining five arched Darbhawati spillway openings (`heritage.water.baoli.archwall.a`), fort-style abutments, alternating ashlar and quartzite rubble perimeter bays, a heavy double-leaf PWD industrial steel entry gate flanked by carved sandstone piers, a two-storey stacked sluice valve control room (`y = lower_top + 0.005`) with sandstone watchroom pavilion, two projecting `handmade_z08.promenade.viewing.deck.a` spillway inspection platforms, box-culvert and U-drain tailraces ringed by `handmade_z08.waterfront.debris.hyacinth.a` drift mats, JVVNL H-pole transformer, overhead RCC tank, PWD utility jeep, commuter motorcycle, and Irrigation Department warning boards.
- **Enclosed East-Bank Buildings (`b0, b2, b3, b4`):** Replaced bare Pass 1 shells with four-sided roofed/coped structures: `b0` (`32.96 m` ridge) as a whitewashed forest-and-dam guard post with shuttered lookout window, brick tank stand, and shade neem; `b2` as a two-storey stacked dam overseer watchhouse with stairwell mumty and grilled window; `b3` as a painted-brick and sandstone irrigation pump house with brick motor core and 2000L priming tank; and `b4` as a lime-washed caretaker cottage and PWD tool store with tin verandah, twin 1000L tanks, courtyard charpai, and mature peepal/neem canopy.
- **Dam Access & Foothills Woodland:** Tightly abutted `rd0` (to `z12`) and `rd1` (stitching `z05` and `z12`) with sandstone culverts, guard-stone runs, kilometer stones, and heritage/solar poles; populated the northern `tr` basin and rising southern Kagdiwara slopes with diverse kikar, neem, peepal, date palm, thorny ber, lantana, cactus, and Aravalli crags (98 natural placements).
