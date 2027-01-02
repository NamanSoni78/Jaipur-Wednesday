import type { BakedChunkResult, BakedRecipeGroup } from "./part2Worker";

export type DeckPlan = {
  // Per-recipe source, centimetre pivot and azimuth of each slab being replaced.
  cut?: Record<string, number[]>;
  sections: number[][];
};

export function slabKey(source: number, x: number, z: number, c: number, s: number) {
  return (
    source + ":" + Math.round(x * 100) + ":" + Math.round(z * 100) + ":" + Math.round(Math.atan2(s, c) * 1000)
  );
}

// Validate a complete chunk before retiring any of its original surfaces.
// A changed recipe, road ordinal or bridge height leaves the original intact.
export function sharedDeck(
  chunk: BakedChunkResult,
  plan: DeckPlan | undefined,
  grade: (x: number, z: number) => number,
) {
  if (!plan?.sections.length) return false;
  if (!plan.cut) return true;
  const removed = new Map<BakedRecipeGroup, Set<number>>();
  const expected = new Map<string, Map<string, number>>();
  let total = 0;
  for (const [id, rows] of Object.entries(plan.cut)) {
    if (!id.startsWith("roads.seg.") || rows.length % 4) return false;
    const keys = new Map<string, number>();
    for (let j = 0; j < rows.length; j += 4) {
      const key = rows.slice(j, j + 4).join(":");
      keys.set(key, (keys.get(key) ?? 0) + 1);
      total++;
    }
    expected.set(id, keys);
  }
  let matched = 0;
  for (const layer of chunk.layers)
    for (const g of layer.groups) {
      const keys = expected.get(g.recipeId);
      if (!keys) continue;
      const m = g.matrices;
      for (let i = 0; i < g.count; i++) {
        const k = 16 * i,
          x = m[k + 12],
          z = m[k + 14],
          src = g.sources?.[i] ?? 0;
        if (src > 0 && src < 0x80000001) continue;
        const key = slabKey(src, x, z, m[k], -m[k + 2]);
        const count = keys.get(key);
        if (!count || Math.abs(grade(x, z) - m[k + 13]) > 0.72) continue;
        keys.set(key, count - 1);
        const set = removed.get(g) ?? new Set<number>();
        set.add(i);
        removed.set(g, set);
        matched++;
      }
    }
  if (matched !== total) return false;
  for (const layer of chunk.layers) {
    layer.groups = layer.groups.filter((g) => {
      const drop = removed.get(g);
      if (!drop) return true;
      let n = 0;
      for (let i = 0; i < g.count; i++)
        if (!drop.has(i)) {
          if (i !== n) {
            g.matrices.copyWithin(16 * n, 16 * i, 16 * i + 16);
            g.colors.copyWithin(3 * n, 3 * i, 3 * i + 3);
            if (g.sources) g.sources[n] = g.sources[i];
          }
          n++;
        }
      layer.totalInstances -= drop.size;
      g.matrices = g.matrices.subarray(0, n * 16);
      g.colors = g.colors.subarray(0, n * 3);
      if (g.sources) g.sources = g.sources.subarray(0, n);
      g.count = n;
      return n > 0;
    });
  }
  chunk.layers = chunk.layers.filter((l) => l.groups.length);
  chunk.totalPlacements -= total;
  return true;
}
