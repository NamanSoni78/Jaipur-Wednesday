# Zone Z27 Research & Architectural Field Notes — Ganga Jamuna & C-Scheme South

**Zone ID:** `z27`
**Bounds:** `rect: [5, 14, 9, 16]` (World X: `-2000 m` to `0 m`, World Z: `1600 m` to `2800 m`)
**Chunks (15 × 400 m):** `c5_14`, `c5_15`, `c5_16`, `c6_14`, `c6_15`, `c6_16`, `c7_14`, `c7_15`, `c7_16`, `c8_14`, `c8_15`, `c8_16`, `c9_14`, `c9_15`, `c9_16`
**Procedural Coverage Base:** `6,207` building footprints, `1,254` road polylines, `1,179` procedural tree spots, `947` street-light spots.

---

## 1. Real-World Urban Geography & Transitional Fabric

Z27 captures one of Jaipur's sharpest and most atmospheric architectural transitions — moving west-to-east across 2.0 km from the shaded colonial bungalow avenues of **Bani Park / Civil Lines / Khasa Kothi** (`i=5..6`), across the bustling 1970s–90s institutional, hotel, and office spine of **Station Road, Pareek College Road, Banasthali Marg, and Sansar Chandra Road** (`i=7..8`), and straight into the dense 18th–20th century **Chandpole / Ganga Jamuna / Topkhana Desh** galis (`i=9`).

### Sub-Districts & Real Street Corridors (from chunk `rd` ground truth)

1. **West Bungalow & Civic Avenue Grid (`c5_14`, `c5_15`, `c5_16`, `c6_14`, `c6_15`, `c6_16`)**
   - **Real Roads:** `Meera Marg` (39 segs), `Shiv Marg` (14), `Kanti Chandra Road` (23), `Todarmal Marg` (9), `Hathi Babu Marg` (6), `Madho Singh Road` (6), `Officers' Lane` (5), `Sawai Jai Singh Circle` (8), `Mirza Ismael Road` (MI Road, 3), `Station Road` (27), `Khasa Kothi Flyover` (2), `Vinay Path` (4), `Brighu Marg` (5), `Saraswati Marg` (3), `Kabir Marg` (2), `Shankar Marg` (2), `Powerhouse Road` (6), `Sawai Jai Singh Highway` (1), `Devi Marg` (1), `Bihari Marg` (1), `Jaipur Metro Orange Line (u/c)` (6).
   - **Architectural Character (Theme Bible District 3 — Civil Lines & C-Scheme):** Broad tree-lined avenues with mature neem, arjuna, amaltas, and gulmohar canopies; 1–3 storey postcolonial bungalows and low-rise civic/institutional blocks in Civil Lines cream (`#dfd3bc`), mint sage (`#b5c2b2`), chuna lime white (`#ece5d5`), and Aravalli buff sandstone (`#c7b08e`). Deep compound walls with brick-on-edge or sandstone slab copings, wrought-iron gates, Kota footpaths, and heritage globe or cobra-head streetlamps. Around `Sawai Jai Singh Circle` and `Mirza Ismael Road` (`c5_16`) and `Khasa Kothi Flyover` (`c6_16`), the fabric shifts into wider 4-lane divided arteries and transit-serving commercial blocks.

2. **Center Institutional & 1970s–90s Office/Commercial Spine (`c7_14`, `c7_15`, `c7_16`, `c8_14`, `c8_15`, `c8_16`)**
   - **Real Roads:** `Sansar Chandra Road` (26 segs), `Station Road` (27), `Pareek College Road` (9), `Gopinath Marg` (14), `Banasthali Marg` (6), `Jhotbara Road` (4), `Powerhouse Road` (6), `Kanti Chandra Road` (23), `Meera Marg` (39), `Chandpol Bazaar` (western approach in `c8_14`).
   - **Architectural Character (C-Scheme Civic + Post-Independence Commercial):** 1970s–90s RCC and plastered office blocks (like the commercial towers and studios along Sansar Chandra Road and Gopinath Marg — CA offices, advocate chambers, coaching institutes, clinics, travel/hotel fronts, electronics/opticals showrooms), punctuated by heritage stone compounds (`St. Andrew's Church` lawn and `SSG Pareek PG College` campus). Palette mixes raw/painted RCC (`precast_rcc`), chuna/ivory plaster (`lime_white`), weathered pink-salmon plaster (`pink_fresh`/`pink_peeling` near Chandpole approach), and Dholpur/buff sandstone accents. High street-level density: blade signs, flex boards, parked autos/scooters/cars, tea stalls, ATM booths, and 6000K cool shop lights contrasting with 2200K sodium/3000K LED streetlamps.

3. **East Old-Quarter & Ganga Jamuna / Chandpole Galis (`c9_14`, `c9_15`, `c9_16`)**
   - **Real Roads:** `Chandpol Bazaar` (13 segs), `Kalyanji Ka rasta` (14), `Ninder Rao Ji Ka Rasta` (10), `Hanuman Ji Ka Rasta` (10), `Topkhane Ka rasta` (6), `Uniyaron Ka Rasta` (5), `Bagruwalon Ka Rasta` (5), `Gopinath Marg` (14), `Bhindo Ka Rasta` (1).
   - **Architectural Character (Theme Bible District 1 & 2 — Old City Pink Core + Bazaar Corridors):** Compressed 2–3 floor residential-cum-workshop houses (654 footprints in `c9_14`, 921 in `c9_15`, 485 in `c9_16`). Narrow 4 m walled-city lanes (`roads.seg.walled_4m_*`) with drain-side edges and pink kerbs. Ground floors host tiny workshops and bazaar trades — cycle-repair, dupatta/saree/bag shops, tailors, kirana, spice & chai stalls — under faded striped awnings and hand-painted boards. Walls show the full Jaipur Aging Ladder (`pink_fresh` next to `pink_peeling`, `brick_red`, `mixed_patch`, `lime_white`) with rooftop Sintex tanks, masonry parapets, hanging fairy/shop lights, tangled power webs, parked scooters/bicycles/thelas, and neighborhood shrines tucked into corners.

---

## 2. Named Landmarks in Z27 (Hero Compositions)

| Landmark | Chunk | World Coords (x, z) | Real-World Reference & Composition Plan |
|---|---|---|---|
| **Meera Hospital** | `c6_14` | `(-1253.1, 1778.7)` | Orig. Meera Nursing Home (est. 1978, Bani Park), moved 1990 into its "Kartavya" building on Shiv Marg / Meera Marg. Multi-bay cream & mint-sage hospital block with compound wall, main gate, doctor/clinic/lab signage, parked 108 ambulance, neem shade trees, and visible ground-floor reception/waiting interior (desks, seating, clinic counter). |
| **SSG Pareek PG College** | `c7_14` | `(-1191.3, 1969.2)` | Est. 1965 near Power House on Kanti Chandra Road / Pareek College Road (affiliated to Univ. of Rajasthan). Institutional cream/buff-sandstone academic wing with colonnaded entrance porch, masonry boundary wall, heritage gate, shaded courtyard neem/amaltas trees, educational signage, parked scooters/bicycles, and visible ground-floor office/classroom interior. |
| **St. Andrew's Church** | `c8_14` | `(-547.7, 1883.0)` | Est. 1872 outside Chandpole Gate by Scottish Presbyterian missionaries; designed under Col. Sir Swinton Jacob on land donated by Maharaja Sawai Madho Singh, with the 1922 Scottish-crafted clock tower, Gothic pointed-arch portals, cross-plan stone sanctuary, Kota stone rear courtyard, marble entrance cross, lawn fountain, and serene interior (wooden pews, elevated pulpit, altar table) framed by mature neem & gulmohar lawn trees. |
| **Chandpole Hanumanji** | `c9_14` | `(-326.6, 1806.3)` | Ancient Hanuman temple adjoining Chandpole Gate on Chandpole Bazaar / Hanuman Ji Ka Rasta, famed for its 25-foot shikhara. Composed with sandstone jagati plinth & steps, pillared mandapa, grand shikhara (`heritage.temple.shikhara.grand.a` + `amalaka.kalash`), torana entrance gate, dhwaja stambha, hanging brass bell, deep stambh, garbhagriha doorway interior, and marigold/diya/prasad stalls along the bazaar edge. |
| **Shri Bhande Hanuman Ji Maharaj Ka Mandir, Ugariy** | `c9_16` | `(-212.8, 2602.2)` | Beloved old-quarter Hanuman temple along Gopinath Marg / Topkhane Ka Rasta south edge. Composed with raised sandstone plinth, 4-pillar mandapa, medium shikhara with kalash finial, carved temple bell frame, deep stambh, sacred peepal tree, vermilion/marigold street-edge offerings, and visible sanctum interior. |

---

## 3. Neighbor Zones & Border Stitching Plan (SPEC §8)

- **North (`j=13`, `z=1600`):** `z18` Science Park & Railway North Yards (`c5_13..c7_13`), `z19` Civil Lines & Sindhi Camp Approach (`c7_13..c8_13`), `z20` Chandpole & West Walled City (`c8_13..c9_13`). Major roads crossing `z=1600`: Meera Marg, Powerhouse Road, Jhotbara Road, Station Road, Chandpol Bazaar, Hanuman Ji Ka Rasta.
- **West (`i=4`, `x=-2000`):** `z26` Ajmer Road & Science Park (`c4_14..c4_16`). Major roads crossing `x=-2000`: Meera Marg, Hathi Babu Marg, Shiv Marg, Sawai Jai Singh Circle / MI Road.
- **East (`i=10`, `x=0`):** `z20` Chandpole & West Walled City (`c10_14`) and `z23` Johari, Bapu & Walled City South (`c10_15..c10_16`). Major roads crossing `x=0`: Chandpol Bazaar, Kalyanji Ka rasta, Ninder Rao Ji Ka Rasta, Topkhane Ka rasta, Gopinath Marg.
- **South (`j=17`, `z=2800`):** `z28` Jaipur Junction South & Bhankrota (`c5_17..c7_17`), `z29` Sanganer & Airport South (`c8_17..c9_17`). Major roads crossing `z=2800`: Mirza Ismael Road, Kanti Chandra Road, Station Road, Banasthali Marg, Sansar Chandra Road, Gopinath Marg.

All border-crossing road polylines are laid right up to their chunk border endpoints (within 2 m of the border line) on exact OSM/Overture centerlines so every neighbor zone aligns seamlessly.
