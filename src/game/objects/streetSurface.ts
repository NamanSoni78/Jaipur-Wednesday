import type { BakedChunkResult, BakedRecipeGroup } from "./part2Worker";

// Some street repairs were authored with a raised 2 x 2 m sidewalk tile.
// Remove the overlay only where the surveyed pavement itself is intact.
// Leave kerb ramps, tree wells, tactile tiles and entrance steps alone.
export function surfaceKind(id: string) {
  if (/^roads\.footpath\.(kota|paver|wall_edge|red_oxide)_/.test(id) && !/tree_pit|tactile/.test(id))
    return 1;
  if (/^roads\.surf\.patch_tar_fresh_(small|large)$/.test(id)) return 2;
  if (/^roads\.kerb\.straight_(bw|pink)_5m$/.test(id)) return 3;
  if (/^handmade_p5w21\.paving\.asphalt_short_[57]m\./.test(id)) return 4;
  if (/^handmade_p5w21\.paving\.sidewalk_paver_10m\./.test(id)) return 5;
  return 0;
}

export function surfaceKey(x: number, z: number, kind: number) {
  // Two signed world positions in decimetres and a surface class.
  return (Math.round(x * 10) + 40000) * 80001 * 8 + (Math.round(z * 10) + 40000) * 8 + kind;
}

export function clearRoadSurface(
  chunk: BakedChunkResult,
  keys: readonly number[] | undefined,
  grade: (x: number, z: number) => number,
) {
  if (!keys?.length) return 0;
  const remove = new Set(keys);
  let total = 0;
  for (const layer of chunk.layers) {
    let changed = 0;
    const groups: BakedRecipeGroup[] = [];
    for (const g of layer.groups) {
      const kind = surfaceKind(g.recipeId);
      if (!kind) {
        groups.push(g);
        continue;
      }
      const m = g.matrices,
        keep: number[] = [];
      for (let i = 0; i < g.count; i++) {
        const k = i * 16,
          x = m[k + 12],
          z = m[k + 14],
          src = g.sources?.[i] ?? 0;
        if (
          (src > 0 && src < 0x80000000) ||
          !remove.has(surfaceKey(x, z, kind)) ||
          Math.abs(m[k + 13] - grade(x, z)) > 0.65
        )
          keep.push(i);
      }
      if (keep.length === g.count) {
        groups.push(g);
        continue;
      }
      changed += g.count - keep.length;
      if (!keep.length) continue;
      const count = keep.length,
        matrices = new Float32Array(count * 16),
        colors = new Float32Array(count * 3),
        sources = g.sources ? new Uint32Array(count) : undefined;
      keep.forEach((i, j) => {
        matrices.set(m.subarray(16 * i, 16 * i + 16), 16 * j);
        colors.set(g.colors.subarray(3 * i, 3 * i + 3), 3 * j);
        if (sources) sources[j] = g.sources![i];
      });
      groups.push({ ...g, count, matrices, colors, sources });
    }
    if (changed) {
      layer.groups = groups;
      layer.totalInstances -= changed;
      total += changed;
    }
  }
  if (total) {
    chunk.layers = chunk.layers.filter((l) => l.groups.length);
    chunk.totalPlacements -= total;
  }
  return total;
}
