# Z07 — Khazana Valley & Lake North: Field Research & Architectural Grounding

> **Zone:** `z07` · **Chunks:** `c10_3`, `c10_4`, `c11_3`, `c11_4`, `c12_3`, `c12_4`, `c13_3`, `c13_4`
> **World Bounds:** `x ∈ [0, 1600]`, `z ∈ [-2800, -2000]` (1,600 m × 800 m)
> **Coverage Base:** 1,232 procedural buildings across 8 chunks (`c10_3`: 1, `c10_4`: 0, `c11_3`: 0, `c11_4`: 0, `c12_3`: 176, `c12_4`: 229, `c13_3`: 328, `c13_4`: 498)
> **Theme Bible District:** *Heritage-adjacent road strip — budget-hotel whites + ghati dust* (blending Theme Bible §3 Districts 2, 3, and 5: Aravalli buff sandstone `#c7b08e`, chuna lime white `#ece5d5`, Civil Lines cream `#dfd3bc`, weathered Jaipur pink `#deb1ab`/`#df8b9b`, sun-worn asphalt `#5e5d5b`, and Aravalli dust ochre `#cbb596` at 15–22% plinth splash).

---

## 1. Real-World Geography & Street Names

Zone Z07 spans the western Aravalli escarpment descending from the Jaigarh–Nahargarh ridge (`240.8 m` in `c10_3`) down through **Khazano Wali Ghati / Khazana Valley** (`40–132 m` in `c12_3`/`c12_4`) to the **Amer Road (NH 248)** corridor and the northern approach to **Man Sagar Lake / Jal Mahal** (`27.8–51.3 m` in `c13_3`/`c13_4`).

### Real Road Names & Corridors (verified from OSM/Overture chunk data + local Jaipur geography)
- **Amer Road / Amer Road, JAIPUR** (`nm` verified in `c13_3` and `c13_4`, widths `6 m–11 m`): Primary north–south arterial linking Jaipur's Walled City past Jal Mahal and Kanak Ghati to Amber Fort. Crosses north into `z03` (Jaigarh Fort Crown / Amber ghati hairpins) at `x=1582.3–1595.7, z=-2800.0`, east into `z08` (Jal Mahal & Man Sagar Lake promenade) at `x=1600.0, z=-2108.4`, and south into `z12` (Man Sagar South & Shastri Nagar) at `x=1553.1, z=-2000.0` and `x=1412.0, z=-2000.0`.
- **Gujarghati & Vijay Nagar Lanes** (`c13_3`, Jaipur 302002): Tight road-clinging commercial and residential lanes west of Amer Road around **Airev Public School**, lined with budget hotels (*Hotel Lake Palace*, *Hotel Jai Palace Jal Mahal*), handicraft showrooms (*Channi Handicrafts & Textiles*, *Handicraft Haveli*), tourist bike/scooter rental rows, gyms/clinics, and highway dhabas.
- **Parasrampuri & Indrapuri / New Indira Colony** (`c13_4` & `c12_4`, Jaipur 302002): Dense strip opposite Jal Mahal rising into the Khazana valley floor — home to *Khazana Mahal* (`33A Indrapuri, Parasrampuri`), budget lodges (*Hotel Jaipur Darbar*, *Hotel White Palace*, *Jaipur Qila Boutique Hotel*), marriage gardens (*Shaadi Vatikas*) with tall shuttered compound gates, draped wedding pillars, hanging `SHUBH VIVAH` banners, and stacked shamiana bamboo poles, plus the north-shore Man Sagar lakefront approach.
- **Khazano Wali Ghati / Valley Foothill Roads** (`c12_3`, `c12_4`, `c11_3`, `c11_4`, `c10_3`): Winding foothill lanes climbing from 40 m up the Aravalli slope (`c11_3`/`c11_4` escarpment hairpins and `c10_3` ridge forest road crossing north into `z03` at `x=281.4, z=-2800.0` and south into `z11` at `x=421.4, z=-2000.0`).

---

## 2. Named Landmarks in Z07

### 2.1 Khazana Mahal (`c12_4` · World `(1032.5, -2120.7)` · Elev ~48–54 m)
- **Real-world identity:** *Khazana Mahal — Museum of Gems & Jewellery*, housed in a restored 100-year-old heritage Rajput haveli at `33A Indrapuri, Parasrampuri, Amer Road, near Jal Mahal`, against the Aravalli foothills near Parshuram Dwar.
- **Architectural composition:** Enormous carved wooden *pol* doorway (`heritage.haveli.doorway.pol.a`), flanking sandstone courtyard arcades (`heritage.haveli.court.arcade.a`), twin-bay jharokhas (`heritage.haveli.jharokha.twin.a`), rooftop baradari & dome chhatris (`heritage.chhatri.baradari.a`, `heritage.chhatri.dome4.a`, `heritage.chhatri.garden.a`), full museum gallery interior (brass bajots, carved jaali screens, heritage diwans, display tables, antique chairs, museum lanterns), and tourist forecourt (heritage shuttle cart, parked Ambassador & tourist autos, bougainvillea trellis, shaded neem/amaltas trees).

### 2.2 Airev Public School (`c13_3` · World `(1358.6, -2582.3)` · Elev ~34–37 m)
- **Real-world identity:** Neighborhood secondary school in the Gujarghati / Vijay Nagar / Parasrampuri belt off Amer Road.
- **Architectural composition:** Institutional Civil-Lines cream, chuna-white, and mint-sage multi-storey academic blocks on `b82` (`21.5×11.5 m`, 3F), `b113` (`17.5×11.1 m`, 2F), `b223` (`21.7×15.7 m`, 2F), and `b83` (`18.2×14.6 m`, 3F), precast RCC & lime-white compound walls, iron school gate, yellow school van (`vehicles.van.school.a`), education admission hoarding (`signage.hoarding.education.a`), courtyard badminton net (`soft_cloth.play.badminton_net.a`), handpump, neem shade trees, and visible ground-floor classroom tables/chairs.

---

## 3. GTA-6 Streetscape Craft Pillars

1. **Multi-Piece Composed Buildings (No Flat Single-Wall Placeholders):** Key arterial budget hotels, heritage havelis, school blocks, marriage gardens, and prominent 3-storey corners are composed with ground-floor walls + stacked 2nd-storey wall/arch panels + adjacent chajjas/balconies/jharokhas, rooftop AC/tank/mumty accents, front awnings, shop boards, and street-level shop/dhaba interiors.
2. **Authentic Jaipur Rhythm:** Two similar budget-hotel/shop bays punctuated by a shrine, a transformer/power-pole gap, a marriage-garden gate with stacked shamiana poles, a bike-rental row of Activa scooters, or a shaded neem tree with a chai tapri.
3. **Man Sagar Lake North Shore (`c13_4` east edge bordering `z08`):** Sandstone ghat steps (`heritage.water.ghat.steps.a`), Man Sagar boat launch ramp (`stairs_balconies.ramps.ghat.boat_launch_300`), lakeside ghat chhatri (`heritage.water.ghat.chhatri.a`), Jal Mahal waterfront balustrade (`heritage.water.jalmahal.balustrade.a`), boating office cabin (`street.misc.cabin.a`), lakeside tea stalls with charpais & moras, and cast-iron promenade benches.
4. **Border Stitching (SPEC §8):** All north (`z03`), east (`z08`), and south (`z11`/`z12`) road crossings terminate within ≤2 m of the border line along exact OSM centerlines.
