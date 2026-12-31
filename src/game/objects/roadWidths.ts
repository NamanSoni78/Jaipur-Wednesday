import type { BakedChunkResult, BakedRecipeGroup } from "./part2Worker";
import type { RenderRecipe } from "./packedCity";

export type RoadWidthPlan = Record<string, number[][]>;

// Use an actual one- or two-lane kit already present in the tile. Scaling
// the highway sideways leaves a median, a bus bay and four miniature lanes.
function replacement(ids: Set<string>, width: number) {
  const options =
    width > 5
      ? ["2l_7m_10m_dashed", "2l_7m_5m_dashed", "2l_7m_10m_no_kerb", "2l_7m_10m_concrete"]
      : width > 4
        ? ["service_5m_10m_plain", "service_5m_5m", "walled_4m_10m_plain", "walled_4m_5m"]
        : ["1l_10m_plain", "1l_5m_plain", "walled_4m_10m_plain", "walled_4m_5m", "service_5m_5m"];
  for (const name of options) {
    const id = "roads.seg." + name;
    if (ids.has(id)) return id;
  }
}

// Called once while a worker result is still private. Keep each extent
// along the road, source id, quadrant and reach. A narrower compatible
// asset fits within the old bounds. A stale plan is a no-op.
export function fitRoadWidths(
  chunk: BakedChunkResult,
  recipes: ReadonlyMap<string, RenderRecipe>,
  changes: number[][] | undefined,
  grade: (x: number, z: number) => number,
) {
  if (!changes?.length) return 0;
  const ids = new Set(chunk.layers.flatMap((l) => l.groups.map((g) => g.recipeId)));
  const byRoad = new Map<number, number[][]>();
  // source ordinal, world decimetres X/Z, original and corrected widths in decimetres
  for (const row of changes) {
    const key = row[0] + 0x80000001;
    if (!byRoad.has(key)) byRoad.set(key, []);
    byRoad.get(key)!.push(row);
  }
  const slab = (id: string) => {
    const r = recipes.get(id);
    return r && ("slab" in r ? r.slab : r.parts[0]?.size);
  };
  let changed = 0;
  for (const layer of chunk.layers) {
    layer.groups = layer.groups.flatMap((g): BakedRecipeGroup[] => {
      if (!g.sources || !/^roads\.seg\.(4l_|2l_)/.test(g.recipeId)) return [g];
      const size = slab(g.recipeId);
      if (!size) return [g];
      const m = g.matrices;
      const pieces = new Map<string, number[]>();
      const width = new Map<number, number>();
      for (let i = 0; i < g.count; i++) {
        const k = i * 16,
          x = m[k + 12],
          z = m[k + 14];
        const plan = byRoad
          .get(g.sources[i])
          ?.find((row) => Math.abs(x - row[1] * 0.1) < 0.065 && Math.abs(z - row[2] * 0.1) < 0.065);
        let id = g.recipeId;
        if (plan) {
          const w = size[0] * Math.hypot(m[k], m[k + 2]),
            target = plan[4] * 0.1;
          const match = replacement(ids, target);
          if (
            match &&
            slab(match) &&
            Math.abs(w - plan[3] * 0.1) < 0.06 &&
            target < w - 0.8 &&
            Math.abs(grade(x, z) - m[k + 13]) < 0.65 &&
            [35, 40, 50, 70].includes(plan[4])
          ) {
            id = match;
            changed++;
            width.set(i, target / w);
          }
        }
        if (!pieces.has(id)) pieces.set(id, []);
        pieces.get(id)!.push(i);
      }
      if (pieces.size === 1 && pieces.has(g.recipeId)) return [g];
      const result: BakedRecipeGroup[] = [];
      for (const [id, rows] of pieces) {
        const count = rows.length,
          matrices = new Float32Array(16 * count),
          colors = new Float32Array(3 * count),
          sources = new Uint32Array(count);
        const next = slab(id)!;
        rows.forEach((i, j) => {
          const k = i * 16,
            t = j * 16;
          matrices.set(m.subarray(k, k + 16), t);
          if (id !== g.recipeId) {
            const sx = (width.get(i)! * size[0]) / next[0],
              sz = size[2] / next[2];
            for (let v = 0; v < 3; v++) {
              matrices[t + v] *= sx;
              matrices[t + 8 + v] *= sz;
            }
          }
          sources[j] = g.sources![i];
          colors.set(g.colors.subarray(i * 3, i * 3 + 3), j * 3);
        });
        result.push({ ...g, recipeId: id, count, matrices, colors, sources });
      }
      return result;
    });
  }
  return changed;
}
