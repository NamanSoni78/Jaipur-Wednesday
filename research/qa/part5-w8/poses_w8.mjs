// 52 fixed cameras across W8 territory (z11 + z15):
// - 10 Gaitor Chhatris & Ghats hero setpieces (gaitor_01..10)
// - 12 z11 landmarks, roads, Kishan Bagh, Charan Mandir, Garh Ganesh
// - 14 z15 Brahmapuri streets, intersections, retaining walls, ground closeups
// - 10 Part-4 debt closeups (kitchen_bath, micro_details, market)
// - 6 rooftops & exterior skylines (looking into W8 from outside rect)
// 52 cameras x 3 ToD (day t=10.5, golden t=17.5, night t=21.5) = 156 distinct frames.

export const TODS = [
  { key: "day", t: "10.5" },
  { key: "golden", t: "17.5" },
  { key: "night", t: "21.5" },
];

export const CAMERAS = [
  // === 10 GAITOR CHHATRIS & GHATS HEROES ===
  { id: "gaitor_01", zone: "z15", chunk: "c11_8", group: "gaitor", pos: "420,-412", alt: "2.2", heading: "312", pitch: "4", desc: "Gaitor Great Chhatri (Sawai Jai Singh II) hero front approach from SE forecourt" },
  { id: "gaitor_02", zone: "z15", chunk: "c11_8", group: "gaitor", pos: "434,-426", alt: "2.5", heading: "272", pitch: "2", desc: "Gaitor Great Chhatri + Chhatri B & C marble cenotaph ensemble" },
  { id: "gaitor_03", zone: "z15", chunk: "c10_8", group: "gaitor", pos: "372,-440", alt: "2.2", heading: "75", pitch: "3", desc: "Gaitor West Courtyard — Chhatri A, D & E carved marble cenotaphs" },
  { id: "gaitor_04", zone: "z15", chunk: "c11_8", group: "gaitor", pos: "432,-396", alt: "2.0", heading: "310", pitch: "2", desc: "Gaitor Pol gateway framing Great Chhatri forecourt" },
  { id: "gaitor_05", zone: "z15", chunk: "c11_8", group: "gaitor", pos: "448,-422", alt: "2.2", heading: "270", pitch: "0", desc: "Gaitor Baradari pavilion & sandstone terrace plinths" },
  { id: "gaitor_06", zone: "z15", chunk: "c10_8", group: "gaitor", pos: "396,-462", alt: "2.0", heading: "12", pitch: "-4", desc: "Gaitor Ghat steps descending to kund water basin beside Chhatri D" },
  { id: "gaitor_07", zone: "z15", chunk: "c11_8", group: "gaitor", pos: "406,-419", alt: "1.8", heading: "345", pitch: "14", desc: "Gaitor Great Chhatri carved marble pillars & dome finials low-angle" },
  { id: "gaitor_08", zone: "z15", chunk: "c10_8", group: "gaitor", pos: "378,-510", alt: "2.0", heading: "20", pitch: "-2", desc: "Gaitor Priests' Quarter lane & Makrana marble mandir" },
  { id: "gaitor_09", zone: "z15", chunk: "c11_8", group: "gaitor", pos: "508,-444", alt: "2.2", heading: "275", pitch: "-2", desc: "Mangala Road Pipal Avenue approach toward Gaitor Valley" },
  { id: "gaitor_10", zone: "z15", chunk: "c11_8", group: "gaitor", pos: "456,-468", alt: "22.0", heading: "235", pitch: "-18", desc: "Gaitor Valley elevated hero overview of all 6 marble cenotaphs" },

  // === 12 Z11 KISHAN BAGH, CHARAN MANDIR, AMBIKA VAN & GARH GANESH ===
  { id: "z11_c10_5_trail", zone: "z11", chunk: "c10_5", group: "z11", pos: "212,-1636", alt: "2.2", heading: "330", pitch: "0", desc: "Ambika Van Charan Mandir North Trailhead chhatri & ridge path" },
  { id: "z11_c10_5_road", zone: "z11", chunk: "c10_5", group: "z11", pos: "352,-1730", alt: "2.2", heading: "198", pitch: "-5", desc: "Nahargarh Road c10_5 carriageway & hillside retaining edge" },
  { id: "z11_c10_6_mandir", zone: "z11", chunk: "c10_6", group: "z11", pos: "204,-1498", alt: "2.4", heading: "18", pitch: "4", desc: "Charan Mandir (S-RJ-152) shikhara, mandapa & pradakshina" },
  { id: "z11_c10_6_road", zone: "z11", chunk: "c10_6", group: "z11", pos: "288,-1588", alt: "2.2", heading: "208", pitch: "-4", desc: "Nahargarh Road c10_6 crest curve & compound walls" },
  { id: "z11_c10_7_dhani", zone: "z11", chunk: "c10_7", group: "z11", pos: "145,-1184", alt: "2.2", heading: "210", pitch: "-4", desc: "Nahargarh Ridge Dhani road & foothill cottages" },
  { id: "z11_c11_5_overlook", zone: "z11", chunk: "c11_5", group: "z11", pos: "446,-1934", alt: "2.4", heading: "260", pitch: "0", desc: "Khazana / Man Sagar 3-chhatri overlook crest" },
  { id: "z11_c11_5_road", zone: "z11", chunk: "c11_5", group: "z11", pos: "413,-1928", alt: "2.2", heading: "190", pitch: "-5", desc: "Nahargarh Road North Crest slab-on-ground & kerbs" },
  { id: "z11_c11_6_baori", zone: "z11", chunk: "c11_6", group: "z11", pos: "646,-1380", alt: "2.2", heading: "340", pitch: "-3", desc: "Kishan Bagh Old Baori & orchard sandstone terrace" },
  { id: "z11_c11_6_viewpt", zone: "z11", chunk: "c11_6", group: "z11", pos: "750,-1340", alt: "2.2", heading: "38", pitch: "0", desc: "Kishan Bagh Man Sagar dome4 lakeside viewpoint" },
  { id: "z11_c11_6_garden", zone: "z11", chunk: "c11_6", group: "z11", pos: "696,-1236", alt: "2.2", heading: "42", pitch: "0", desc: "Kishan Bagh garden pavilion & stone-paved paths" },
  { id: "z11_c11_7_steps", zone: "z11", chunk: "c11_7", group: "z11", pos: "676,-908", alt: "2.2", heading: "305", pitch: "6", desc: "Garh Ganesh 365-step pilgrim ridge archway & stair climb" },
  { id: "z11_c11_7_shrine", zone: "z11", chunk: "c11_7", group: "z11", pos: "660,-1134", alt: "2.2", heading: "0", pitch: "0", desc: "Garh Ganesh lower ridge shrine & sandstone terrace" },

  // === 14 Z15 BRAHMAPURI STREETS, INTERSECTIONS & GROUND ===
  { id: "z15_c10_8_road", zone: "z15", chunk: "c10_8", group: "z15", pos: "305,-651", alt: "2.2", heading: "75", pitch: "-3", desc: "Gaitor West residential arterial & compound walls" },
  { id: "z15_c10_8_lane", zone: "z15", chunk: "c10_8", group: "z15", pos: "379,-493", alt: "2.0", heading: "20", pitch: "-2", desc: "Gaitor West approach road & limestone boundary walls" },
  { id: "z15_c10_9_road", zone: "z15", chunk: "c10_9", group: "z15", pos: "376,-16", alt: "2.2", heading: "250", pitch: "-3", desc: "Upper Brahmapuri foothill lane & terraced retaining walls" },
  { id: "z15_c10_9_terrace", zone: "z15", chunk: "c10_9", group: "z15", pos: "345,-190", alt: "2.4", heading: "60", pitch: "-4", desc: "Nahargarh Eastern Escarpment upper Brahmapuri houses" },
  { id: "z15_c10_10_rambah", zone: "z15", chunk: "c10_10", group: "z15", pos: "192,100", alt: "2.2", heading: "205", pitch: "-3", desc: "New Rambah Road West arterial & sidewalks" },
  { id: "z15_c10_10_east", zone: "z15", chunk: "c10_10", group: "z15", pos: "392,297", alt: "2.2", heading: "84", pitch: "-3", desc: "New Rambah Road West-to-Brahmapuri junction" },
  { id: "z15_c11_8_mangala", zone: "z15", chunk: "c11_8", group: "z15", pos: "545,-546", alt: "2.2", heading: "178", pitch: "-3", desc: "Mangala Road N-S corridor & streetlamps" },
  { id: "z15_c11_8_spur", zone: "z15", chunk: "c11_8", group: "z15", pos: "634,-790", alt: "2.2", heading: "167", pitch: "-3", desc: "Garh Ganesh northern spur road & foothills" },
  { id: "z15_c11_9_murtikar", zone: "z15", chunk: "c11_9", group: "z15", pos: "519,-240", alt: "2.2", heading: "310", pitch: "-2", desc: "Brahmpuri Road Murtikar Stone-Carver Quarter streetscape" },
  { id: "z15_c11_9_core", zone: "z15", chunk: "c11_9", group: "z15", pos: "453,-114", alt: "2.2", heading: "336", pitch: "-2", desc: "Brahmapuri Core haveli facade corridor & jharokhas" },
  { id: "z15_c11_9_east", zone: "z15", chunk: "c11_9", group: "z15", pos: "765,-380", alt: "2.2", heading: "145", pitch: "-3", desc: "Brahmapuri East arterial & intersection kerbs" },
  { id: "z15_c11_10_bazaar", zone: "z15", chunk: "c11_10", group: "z15", pos: "484,136", alt: "2.2", heading: "136", pitch: "-2", desc: "South Brahmapuri Heritage Bazaar colonnade & signage" },
  { id: "z15_c11_10_tanaji", zone: "z15", chunk: "c11_10", group: "z15", pos: "415,86", alt: "2.2", heading: "338", pitch: "-2", desc: "Tanaji Marg western entry & sandstone walls" },
  { id: "z15_c11_10_ground", zone: "z15", chunk: "c11_10", group: "z15", pos: "490,142", alt: "1.1", heading: "136", pitch: "-20", desc: "Ground-level road slab, kerb & plinth seam closeup" },

  // === 10 PART-4 DEBT CLOSEUPS (kitchen_bath, micro_details, market) ===
  { id: "debt_kb_01", zone: "z11", chunk: "c10_6", group: "debt", pos: "204,-1504", alt: "1.6", heading: "35", pitch: "-12", desc: "Debt closeup (kitchen_bath): Charan Mandir dharamshala wash basin & water vessel" },
  { id: "debt_kb_02", zone: "z11", chunk: "c11_6", group: "debt", pos: "700,-1230", alt: "1.6", heading: "45", pitch: "-12", desc: "Debt closeup (kitchen_bath): Kishan Bagh courtyard brass tap & wash station" },
  { id: "debt_kb_03", zone: "z15", chunk: "c10_8", group: "debt", pos: "418,-448", alt: "1.6", heading: "270", pitch: "-12", desc: "Debt closeup (kitchen_bath): Gaitor Priests' Quarter ablution sink & chulha alcove" },
  { id: "debt_kb_04", zone: "z15", chunk: "c11_9", group: "debt", pos: "514,-234", alt: "1.6", heading: "280", pitch: "-12", desc: "Debt closeup (kitchen_bath): Brahmapuri haveli courtyard brass washbasin & storage" },
  { id: "debt_micro_01", zone: "z15", chunk: "c11_8", group: "debt", pos: "412,-420", alt: "1.4", heading: "300", pitch: "-14", desc: "Debt closeup (micro_details): Gaitor Great Chhatri brass diyas, garlands & incense" },
  { id: "debt_micro_02", zone: "z11", chunk: "c10_6", group: "debt", pos: "208,-1506", alt: "1.5", heading: "15", pitch: "-12", desc: "Debt closeup (micro_details): Charan Mandir bell frame, brass kalash & offering bowls" },
  { id: "debt_micro_03", zone: "z15", chunk: "c11_9", group: "debt", pos: "524,-236", alt: "1.4", heading: "220", pitch: "-14", desc: "Debt closeup (micro_details): Brahmapuri Murtikar tools, chai kulhads & drain grate" },
  { id: "debt_mkt_01", zone: "z15", chunk: "c11_8", group: "debt", pos: "428,-400", alt: "1.8", heading: "290", pitch: "-8", desc: "Debt closeup (market): Gaitor Pol marigold flower, prasad & incense stalls" },
  { id: "debt_mkt_02", zone: "z15", chunk: "c11_9", group: "debt", pos: "522,-246", alt: "1.8", heading: "330", pitch: "-8", desc: "Debt closeup (market): Brahmpuri Road Murtikar marble-carver & spice stalls" },
  { id: "debt_mkt_03", zone: "z15", chunk: "c11_10", group: "debt", pos: "488,132", alt: "1.8", heading: "145", pitch: "-8", desc: "Debt closeup (market): South Brahmapuri Heritage Bazaar textile & sweet stalls" },

  // === 6 ROOFTOPS & EXTERIOR SKYLINES ===
  { id: "sky_gaitor_ext", zone: "z15", chunk: "c11_8", group: "skyline", pos: "860,-430", alt: "24.0", heading: "270", pitch: "-8", desc: "Exterior skyline from east looking W into Gaitor Chhatris & Nahargarh ridge" },
  { id: "sky_brahmapuri_ext", zone: "z15", chunk: "c11_10", group: "skyline", pos: "560,470", alt: "22.0", heading: "0", pitch: "-8", desc: "Exterior skyline from south looking N across South Brahmapuri to Nahargarh" },
  { id: "sky_kishan_ext", zone: "z11", chunk: "c11_6", group: "skyline", pos: "860,-1340", alt: "28.0", heading: "270", pitch: "-6", desc: "Exterior skyline from Man Sagar looking W into Kishan Bagh & Aravalli crest" },
  { id: "roof_c11_9", zone: "z15", chunk: "c11_9", group: "rooftop", pos: "540,-180", alt: "16.0", heading: "310", pitch: "-14", desc: "Brahmapuri Core rooftops, mumties, water tanks & parapets" },
  { id: "roof_c11_10", zone: "z15", chunk: "c11_10", group: "rooftop", pos: "520,170", alt: "16.0", heading: "120", pitch: "-14", desc: "South Brahmapuri bazaar rooftop silhouettes & chhatris" },
  { id: "roof_c10_10", zone: "z15", chunk: "c10_10", group: "rooftop", pos: "280,200", alt: "16.0", heading: "60", pitch: "-14", desc: "New Rambah Road West rooftops & foothill ridge" },
];
