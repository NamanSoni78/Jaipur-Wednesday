# `z_vibes` Implementation Notes (W35)

- **Zero ownership conflict:** `zone.json` sets `"overlay": true`, `"chunks": []`, and lists active chunks in `"overlayChunks"`. Both `tools/part2/build_zones_index.py` and `src/game/objects/part2Loader.ts` merge overlay placements onto whichever base zone (`z01..z30`) or procedural chunk occupies that cell.
- **Static wildlife:** Per W35 mandate, birds, monkeys, and cattle are static presence placeables with per-placement ecological/cultural dossier reasoning (`why`), zero animation loops, and full 3-tier LOD (`lod0`/`lod1`/`lod2`).
- **Tasteful density:** Old City `kite_snag` is capped at <=5/chunk and `kabootar_terrace` at <=3/chunk so rooftop silhouettes breathe without visual clutter.
