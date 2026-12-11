# Zone Z22 Dossier — MI Road & Ram Niwas East (v3 True-3D Enclosed Rebuild)

Zone Z22 spans 9 chunks across central-east Jaipur (`c14_12` through `c16_14`), totaling **55,244 placements**, **8,352 / 8,352 (100.0%)** building footprint coverage, **100.0%** road polyline coverage, **424** unique catalog refs (strictly below `GEO_CACHE_MAX = 512`), **22 / 23** catalog categories, **0** `walls_gates.wall.*` building substitutes, and **70** true 3-walled + roofed walkable shop interiors.

## v3 Architectural Decisions
1. **True 3D Enclosed Multi-Wall + Solid-Roof Volumes (`place_enclosed_building`):** Every building plot receives front, back, and side enclosure walls capped by a solid `theme.roof.*` slab, 2nd-story enclosure + upper roof slab, rooftop crowns (parapets, mumties, chhatris), rooftop life (water tanks, solar panels, antennas), and street-facing normal-offset doors, windows, chajjas, signs, and lights.
2. **Walkable 3-Walled + Roofed Shop Interiors (`place_enclosed_shop_room`):** 70 street-level shops across the 9 chunks are constructed as genuine 3m x 3m enclosed rooms with floor slabs, 3 solid enclosing walls, open streetfronts, ceiling/roof slabs, upper-story jharokhas, signage, and floor-seated showcases, counters, and seating.
3. **Cache-Safe Master Palette & Bespoke `handmade_z22` Catalog:** All chunk placements draw strictly from the 424-ref `z22_v3_palette.json` subset for smooth 60fps streaming in `part2Loader.ts`, complemented by 16 bespoke `handmade_z22` catalog recipes verified at 0 errors / 0 warnings.

## Chunk c14_12: Dariba Pan, Basatiyon Ka Rasta, Subhash Chowk South & Bramha Marg (6,560 placements, 100% G2/G4)
- **Urban Fabric:** Terracotta-pink walled-city havelis with scalloped cusped arches, jharokhas, and stepped sandstone plinths along Subhash Chowk South Bazaar and Dariba Pan, transitioning into mohalla courtyard residences along Basatiyon Ka Rasta and commercial frontage on Bramha Marg.
- **Walkable Interiors:** 8 enclosed walkable shop rooms: Subhash Chowk Goldsmith & Polki Jewellery Showroom (b259), Traditional Halwai & Ghewar Counter (b119), Dariba Pan Betel & Katha Corner (b900), Sanganeri Textile Emporium (b821), Lac Bangle Workshop (b949), Bramha Marg Spice & Hing Store (b991), Brassware House (b629), and Master Tailor (b524).

## Chunk c14_13: Ramganj Bazaar West, Khavas Ji Ka Rasta, Kawatiyo Ka Khurra & Jaipur Metro Pink Line (6,300 placements, 100% G2/G4)
- **Urban Fabric:** Classic Pink City bazaar verandah colonnades along Ramganj Bazaar West paired with 1960s-80s modernist commercial blocks, Jaipur Metro Pink Line transit shelters/bollards, and dense artisan lanes down Khavas Ji Ka Rasta and Kawatiyo Ka Khurra.
- **Walkable Interiors:** 8 enclosed walkable shop rooms: MI Road-Ramganj Shoe & Leather Emporium (b46), Mojari & Jutti Workshop (b38), Halwai & Pyaaz Kachori Corner (b83), Lac Bangle & Kundan Showroom (b76), Textile & Gota-Patti Showroom (b568), Kawatiyo Tea & Snacks Corner (b266), Spice & Dry-Fruit Merchant (b102), and Khavas Ji Brass & Marble Idol Workshop (b421).

## Chunk c14_14: Haldion Ka Rasta, MSB Ka Rasta, Ghee Walon Ka Rasta & Dhada Market (6,353 placements, 100% G2/G4)
- **Urban Fabric:** Grand sandstone and terracotta-pink jeweller havelis with scalloped jharokhas and recessed verandah bays in the Haldion Ka Rasta / Johari-East quarter, plus Dhada Market wholesale lanes and upper-floor residences with parapet jaalis and rooftop solar/tanks.
- **Walkable Interiors:** 8 enclosed walkable shop rooms: Kundan-Meena Heritage Jewellery Showroom (b506), Gem-Cutting & Lapidary Gaddi (b577), Desi Ghee & Dairy Shop (b604), Wholesale Spice & Dry-Fruit Godown (b718), Bridal Lehenga & Gota-Patti Showroom (b197), Halwai & Ghewar Sweet Shop (b306), Brass & Silver Puja Ware Showroom (b386), and Kulhad Chai & Samosa Corner (b19).

## Chunk c15_12: Basatiyon Ka Rasta East, Niway Mahant Ka Rasta, Mahero Ka rasta & Dayanand Marg North (5,968 placements, 100% G2/G4)
- **Urban Fabric:** Dense old-Jaipur residential mohalla havelis and chowk courtyard houses with sandstone plinths, carved wooden doors, projecting balconies, and terrace water tanks/clotheslines, bordered by the Dayanand Marg commercial strip on the south/west.
- **Walkable Interiors:** 7 enclosed walkable shop rooms: Hardware & Brass Locks Shop (b284), Mohalla Kirana & Atta Chakki Store (b386), Hand-Block Cotton Textile & Quilt Shop (b503), Ayurvedic Medicine & Jadibooti Dispensary (b860), Neighbourhood Halwai & Kachori Counter (b320), Wooden Furniture & Charpai Workshop (b696), and Kulhad Chai & Newspaper Corner (b794).

## Chunk c15_13: Ramganj Bazaar Commercial Spine & Ramganj Chaupar Hub (6,595 placements, 100% G2/G4)
- **Urban Fabric:** Flagship commercial spine anchored by the 6-piece Ramganj Chaupar hub at (2228.8, 1456.4), pink sandstone verandah colonnades, 2-story enclosed shophouses with solid floor/roof slabs, rooftop chhatris, and dense JVVNL overhead power/streetscape.
- **Walkable Interiors:** 10 enclosed walkable shop rooms: Saree & Bandhani Textile Emporium (b611), Royal Kundan & Polki Jewellers (b643), Lassi, Kulfi & Ice-Cream Corner (b506), Jutti & Leather Footwear Bazaar (b567), Masala & Dry-Fruit Emporium (b680), Halwai, Kachori & Kulhad Chai Parlour (b712), Brassware & Bartan Bhandar (b115), Heritage Opticians & Pustak Ghar (b108), Carpet & Dhurrie House (b655), and Royal Paan & Attar Corner (b303).

## Chunk c15_14: Ghee Walon Ka Rasta East, Ghat Darwaja Bazaar Road, Dhada Market East & Dayanand Marg South (6,243 placements, 100% G2/G4)
- **Urban Fabric:** Iconic Ghat Darwaja pink sandstone colonnade arcades leading east toward Ghat Gate, lively wholesale trade along Dhada Market East and Ghee Walon Ka Rasta, and enclosed mohalla courtyard houses with jharokhas and parapet jaalis.
- **Walkable Interiors:** 8 enclosed walkable shop rooms: Marble & Stone Murti Carving Workshop (b788), Traditional Ghee & Mithai Shop (b931), Copper & Brass Vessel Emporium (b976), Wholesale Dry-Fruit & Spice Godown (b150), Rajasthani Quilt & Razai Gaddi (b507), Bridal Chooda & Lac Bangle Corner (b393), Classic Halwai & Kachori Parlour (b279), and Kulhad Chai & Paan Corner (b867).

## Chunk c16_12: Shri Siddh Ganesh Mandir Hero Precinct & Surajpol North (5,311 placements, 100% G2/G4)
- **Urban Fabric:** Anchored by the 80-piece Shri Siddh Ganesh Mandir complex at (2672.9, 949.7) featuring a multi-tiered Nagara shikhara, ribbed dome, 8-pillared mandapa, 4 corner chhatris, cusped entrance torana, marble courtyard, sanctum interior, bell frame, deep stambh, sacred kund, and Peepal/Neem groves.
- **Walkable Interiors:** 6 enclosed walkable shop rooms: Surajpol Anaj & Dal Mandi Showroom (b528), Chokdi Ramchandra Ji East Mishthan Bhandar (b598), Sanganeri Textile & Bedsheet Emporium (b375), Brassware & Puja Bartan House (b143), Galta Gate Link Kulhad Chai & Namkeen Corner (b217), and Ganesh Colony Kundan Jewellers (b438).

## Chunk c16_13: Sujrapol Bazaar Road, Surajpol Anaj Mandi & Galta Road East (4,906 placements, 100% G2/G4)
- **Urban Fabric:** Surajpol Bazaar pink sandstone arcades, spacious Surajpol Anaj Mandi wholesale grain/spice trading bays and loading aprons with tempos/carts, and the Galta Road eastern heritage approach leading toward the Galtaji hills.
- **Walkable Interiors:** 7 enclosed walkable shop rooms: Wholesale Grain & Pulse Mandi Gaddi (b527), Mustard Oil & Spice Godown (b515), Agricultural Weighing & Gunny-Sack Depot (b89), Rajasthani Textile & Cotton Bedding Shop (b228), Surajpol Gate Halwai & Jalebi Corner (b77), Brass & Copper Utensil Showroom (b223), and Galta Road Pilgrim Prasad & Kulhad Chai Tapri (b448).

## Chunk c16_14: Gulzar Masjid Hero Precinct & Ghat Darwaja East (7,008 placements, 100% G2/G4)
- **Urban Fabric:** Anchored by the 84-piece Gulzar Masjid hero complex at (2530.7, 1870.8) with a 12-slab chequered marble Sahn courtyard and Liwan prayer hall, carved Mihrab, triple-arched Liwan, central onion dome, flanking ribbed domes, gilded finials, monumental east pishtaq portal, twin 10.2m west minarets, wudu hauz, and jaali screens.
- **Walkable Interiors:** 8 enclosed walkable shop rooms: Attar Perfumery (b325), Zardozi & Cap Atelier (b434), Brassware Showroom (b677), Sanganeri Razai Gaddi (b65), Halwai & Mawa Kachori Shop (b295), Lac Bangle Counter (b1034), Kulhad Chai Tapri (b1260), and Carpet & Dhurrie Gaddi (b957).