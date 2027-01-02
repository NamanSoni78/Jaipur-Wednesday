import type { BakedChunkResult, BakedLayerChunk } from "./part2Worker";
type Sample = (x: number, z: number) => number | undefined;

// Seat only standalone street props at their existing XZ on the newly
// triangulated shoulder. Never mutate the source cached for other LODs.
export function seatRoadside(chunk: BakedChunkResult, floor: Sample, ground: Sample) {
  let touched = false;
  const layers = chunk.layers.map((layer) => {
    let growth = 0;
    const groups = layer.groups.map((g) => {
      if (
        !/^(lights\.post\.|market\.(cart|display)\.|furniture\.bench\.|vegetation\.|vehicles\.|signage\.)/.test(
          g.recipeId,
        )
      )
        return g;
      const m = g.matrices;
      let next: Float32Array | undefined,
        reach = 0;
      for (let i = 0; i < g.count; i++) {
        const src = g.sources?.[i] ?? 0;
        if (src && src < 0x80000000) continue;
        const k = i * 16,
          x = m[k + 12],
          y = m[k + 13],
          z = m[k + 14];
        const h = floor(x, z);
        if (h === undefined) continue;
        const original = ground(x, z);
        if (
          original === undefined ||
          Math.abs(original - y) > 0.33 ||
          Math.abs(h - y) < 0.012 ||
          Math.abs(h - y) > 3.6
        )
          continue;
        next ??= m.slice();
        next[k + 13] = h;
        reach = Math.max(reach, Math.abs(h - y));
      }
      if (!next) return g;
      growth = Math.max(growth, reach);
      return { ...g, matrices: next, reach: g.reach === undefined ? undefined : g.reach + reach };
    });
    if (!growth) return layer;
    touched = true;
    const sphere = [...layer.sphere] as BakedLayerChunk["sphere"];
    sphere[3] += growth;
    return { ...layer, sphere, groups };
  });
  return touched ? { ...chunk, layers } : chunk;
}
