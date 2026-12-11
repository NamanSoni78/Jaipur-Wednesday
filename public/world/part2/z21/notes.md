# Zone Z21 Research & Architecture Notes — City Palace & Jantar Mantar Core

## 1. Zone Bounds & Chunk Inventory
- **Zone ID:** `z21`
- **Chunks (6 × 400 m):** `c12_12`, `c12_13`, `c12_14`, `c13_12`, `c13_13`, `c13_14` (`rect: [12, 12, 13, 14]`, `x: 800..1600 m`, `z: 800..2000 m`).
- **Procedural Building Base:** `2,873` footprints (`100.0%` covered across all 6 chunks).
- **Terrain Elevation Range:** `~46 m` in north (`c12_12` Jai Niwas Garden) rising gradually southward to `~65 m` in `c13_14` (Chaura Rasta / Gopalji Ka Rasta).
- **Theme Bible District Classification (`part1-w22-THEME.md`):** *Palace quarter: pristine-but-lived heritage — the postcard.* Dominant palette: Jaipur terracotta pink (`terracotta_pink`, `jaipur_pink`, `faded_jaipur`, `dusty_rose`), chuna lime white (`chuna_white`) arches/jalis/parapets, red/buff sandstone (`red_sandstone`), aged teak shutters/doors, and brass accents, with bazaar pockets (`warm_peach`, `marigold_wash`, `indigo_wash`, `mustard_gold`) in residential gallis.

## 2. Landmarks & Spatial Anchors
1. **City Palace (`c12_13`, `(1000.5, 1402.8)`):** Existing hero GLB core framed by our multi-storey palace quarter ancillary buildings (guard houses, stable street walls, courtyards, cusped Mughal arches, sandstone chajjas, rooftop chhatris, and parikrama perimeter walls).
2. **Jantar Mantar (`c12_13`, `(1114.7, 1477.2)`):** Astronomical observatory south-east of City Palace; framed by its compound wall, ticket plaza, tourist orientation kiosks, shaded benches, and Jaleb Chowk / Sireh Deori approach.
3. **Hawa Mahal (`c13_13`, `(1359.6, 1476.9)`):** World-famous 1799 five-storey honeycomb sandstone facade facing east onto Hawa Mahal / Sireh Deori Bazaar; framed by opposite bazaar colonnades, rooftop heritage cafes (`Wind View` / `Tattoo` terrace typologies with parasols and charpoy/diwan seating), and dense narrow back-streets behind the monument.
4. **Badi Chaupar (`c13_13`, `(1392.6, 1452.2)`):** Major walled-city intersection where Sireh Deori Bazaar, Ramganj Bazaar, Tripolia Bazaar, and Johari Bazaar converge. High-density street life: pan/tea stalls, sweet shops, flower/garland vendors, auto-rickshaw stands, metro-plaza bollards, and warm/cool bazaar lighting.
5. **Johari Bazaar North (`c13_13`, `(1357.2, 1525.4)`) & South (`c13_14`):** Uniform pink-painted two- to three-storey jeweller/textile arcades with ground-floor shutters, overhanging chajjas, first-floor jharokhas, and vibrant market awnings.
6. **Tripolia Gate (`c12_14`, `(988.0, 1608.9)`):** The royal triple-arched 1734 palace gateway on Tripolia Bazaar, opening north into the City Palace forecourt and anchoring the east-west Tripolia Bazaar axis toward **Iswari Lat / Sargasuli** (`c11_14`, `(776.4, 1620.8)`, 23.6 m west of the `z21`/`z20` border).
7. **Govind Dev Ji Temple (`c12_12`, `(917.9, 1061.9)`):** Vaishnava temple complex inside Jai Niwas Garden north of Chandra Mahal; framed by visible gopuram/shikhar presence, Satsang Bhawan, covered devotee queue-sheds, prasad/flower stalls, shoe-check stands, and neem/peepal/ashoka garden canopy.
8. **Gemstone Ganesh Museum (`c13_12`, `(1344.4, 899.6)`):** Historic all-white 250-year-old Bhargava Bhavan haveli at 499 Chandi Ki Taksal / Gangori Bazaar edge, distinguished by `chuna_white` lime-plaster haveli facades, carved wooden doors, and courtyard arches.

## 3. Real Road Network & Street Character (from `rd` Polylines)
- **`c12_12` (Govind Dev Ji & Jai Niwas North):** Talkatora Lake edge, Jai Niwas Garden paths, Kanwar Nagar / Brahampuri border lanes, and Gangori Bazaar north approaches (`z=800` stitch to `z16`).
- **`c12_13` (City Palace & Jantar Mantar Core):** Jaleb Chowk, Sireh Deori Bazaar west flank, palace service lanes, Atish Market / Stable courtyard approaches.
- **`c12_14` (Tripolia Bazaar & Chaura Rasta West):** Tripolia Bazaar (`z~1600` east-west royal spine connecting `Badi Chaupar` to `Tripolia Gate` and `Choti Chaupar` in `z20`), Chaura Rasta (`111–117 ft` wide book/razai/stationery boulevard running south toward `z23`), and Atish Market / Chandi Ki Taksal transition.
- **`c13_12` (Chandi Ki Taksal & Subhash Chowk South):** Chandi Ki Taksal, Sireh Deori Bazaar north, Gemstone Ganesh Museum lane, and densely packed haveli mohallas stitching north to `z16` and east to `z22`.
- **`c13_13` (Hawa Mahal & Badi Chaupar):** Sireh Deori Bazaar, Badi Chaupar octagonal plaza, Ramganj Bazaar west mouth, Johari Bazaar north mouth, and winding tourist/artisan gallis behind Hawa Mahal.
- **`c13_14` (Johari Bazaar & Gopalji Ka Rasta):** Johari Bazaar, Gopalji Ka Rasta (gemstone/kundan-meena trade lanes), Haldiyon Ka Rasta, and densely built 2–4 storey haveli blocks stitching south to `z23`/`z24` and east to `z22`.

## 4. Border Stitching Strategy (SPEC §8)
All border-crossing `rd` polylines are placed continuously to within `<= 2.0 m` of chunk edges (`x=800` to `z20`, `x=1600` to `z22`, `z=800` to `z16`, `z=2000` to `z23`/`z24`), while perimeter building facades near seam coordinates are offset inward to avoid cross-zone clipping.
