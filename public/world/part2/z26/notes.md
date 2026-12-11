# Zone Z26 Rework Notes — Ajmer Road & Science Park

## Key Architectural & Visual Engineering Decisions

1. **Root-Cause Diagnosis of Visual Thinness & WebGL Cache Thrashing (`part2Loader.ts`):**
   - Reading `src/game/objects/part2Loader.ts` revealed `GEO_CACHE_MAX = 512` and `INIT_TIMEOUT_MS = 4000`. Our initial rework pass used 2,048 uncurated catalog refs (over 1,000 refs in `c3_14` alone) and only ~3.8 parts/building (single front wall + upper wall + roof). That caused both paper-thin facades from oblique angles AND WebGL geometry cache thrashing during chunk streaming.
   - Studying exemplar `z19` (`9/10`, 39,612 placements, 706 refs, 4-wall enclosed 3D kothis with side return walls, rear walls, twin gate pillars, and compound gates) gave us the exact blueprint for the GTA-6 rebuild.

2. **True 3D 4-Wall Volumetric Rebuild (`41,621` placements, `577` curated refs, max `441/chunk`):**
   - Every one of the **2,919** building footprints in Z26 is now a full 3D architectural volume (`25,843` parts total, `8.85` parts/building): front facade, **5,678** perpendicular side return walls, **2,489** rear enclosure walls, **7,757** upper-floor stacks & side-elevation windows/jaalis, **2,803** rooftop crowns, and **4,197** compound gates, twin gate pillars & shopfront awnings.
   - Every chunk stays safely below `GEO_CACHE_MAX = 512` (range `284–441` distinct refs/chunk), guaranteeing fast live WebGL streaming and cohesive district palettes.

3. **4-Lane Highway Re-Laning & Diagonal Continuity:**
   - Promoted all `cl=2 (w=14.0 m)` arterials (**Sawai Jai Singh Highway**, **Waterworks Road**, **Ram Mandir Road**, **Sikar Road / Jhotwara Flyover**) from 1–2 lane strips to **199** `roads.seg.4l_14m_*` divided modules across **6,832** total road modules (`40` distinct road refs), framed by **14 overhead gantries**, **6 highmast towers**, **23 transit shelters**, and **1,080 streetlamps**.

4. **Preserved & Enriched Hero Setpieces (`127` dedicated parts):**
   - **बस्सी के बाग वाले बालाजी (`c2_16`):** Preserved Nagara shikhara, jagati steps, dhwaja stambha, deep stambh, tulsi hero; enriched with pink sandstone torana arch, courtyard walls, garland/flower carts, devotee footwear rack, amaltas/peepal canopy, and twin chhatri lamps.
   - **Kanvar Kanan Park (`c3_14`):** Preserved pink sandstone baradari pavilion & pergolas; enriched with checkered floor framing, Kota walkway slabs, triple-globe heritage park lamps, flowerbeds, bougainvillea arbors, chai stall, and evening kulfi cart.
   - **Jaipur Metro Orange Line (`c0_14`):** Preserved all RCC viaduct median piers along `rd12`, framed by 4-lane Sikar Road / Jhotwara flyover approaches and marriage-garden gateway arches.

5. **Live 3D In-Engine WebGL Visual Verification (12 HUD Screenshots):**
   - Verified every shot renders in 100% live handmade mode (`LAYERS: G1/G2 B0 Rf0 Rd0 W0 P0`, `108.8K–819.9K TRIS`) with zero procedural-box fallback.
   - Caught and fixed two framing issues via direct visual inspection: moved Kanvar Kanan Park camera (`07`–`09`) from `(-2470, 67.5, 1916)` to `(-2476, 66.5, 1911)` to clear a foreground gulmohar branch, and moved Ram Mandir bazaar (`11`) from `(-2730.8, 60.5, 2443)` to `(-2720, 64.0, 2560)` to clear a foreground terrain clip.
