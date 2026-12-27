import type { Backing } from "./masonry";
import type {
  BakedChunkResult,
  BakedRecipeGroup,
} from "../game/objects/part2Worker";
import type { RenderRecipe } from "../game/objects/packedCity";

// Garden-wall modules on an upper storey hide the recessed facade behind
// them. Replace their exact volume with a plaster bay in the masonry batch.
// Keep the decoded groups intact for contacts, streaming and far-ring reuse.
export function upperStoreys(
  chunk: BakedChunkResult,
  recipes: ReadonlyMap<string, RenderRecipe>,
  walls: Backing[],
): BakedChunkResult {
  const terraces = chunk.terraces;
  if (!terraces?.size) return chunk;
  let replaced = 0;
  const layers = chunk.layers.map((layer) => {
    let removed = 0;
    const groups: BakedRecipeGroup[] = [];
    for (const g of layer.groups) {
      const size = recipes.get(g.recipeId)?.bbox;
      if (
        !g.sources ||
        !size ||
        !/^walls_gates\.wall\.[^.]+\.h\d+_w3$/.test(g.recipeId)
      ) {
        groups.push(g);
        continue;
      }
      const keep: number[] = [];
      const m = g.matrices;
      for (let i = 0; i < g.count; i++) {
        const id = g.sources[i],
          blocks = terraces.get(id);
        const k = 16 * i,
          base = m[k + 13];
        // Intermediate ledges are the only reliable floor markers on
        // slopes. Exclude the cap and parapet, and leave doors untouched.
        if (
          !blocks ||
          !blocks
            .slice(2)
            .some((b) => b.finish === "ledge" && Math.abs(b.y - base) < 0.02)
        ) {
          keep.push(i);
          continue;
        }
        const sx = Math.hypot(m[k], m[k + 2]);
        const w = sx * size[0],
          h = m[k + 5] * size[1],
          d = Math.hypot(m[k + 8], m[k + 10]) * size[2];
        const c = m[k] / sx,
          s = -m[k + 2] / sx,
          x = m[k + 12],
          z = m[k + 14];
        const side = (x - blocks[0].x) * s + (z - blocks[0].z) * c;
        if (!(w >= 2 && h >= 2.2 && d > 0 && Math.abs(side) > 0.5)) {
          keep.push(i);
          continue;
        }
        walls.push({
          x,
          y: base + h / 2,
          z,
          c,
          s,
          w,
          h,
          d,
          stone: false,
          finish: "bay",
          palette: id % 4,
        });
        // Chajja anchored into the wall above the arched light. Keep
        // the projection inside the existing roof overhang.
        const offset = Math.sign(side) * (d / 2 + 0.045);
        walls.push({
          x: x + s * offset,
          y: base + h * 0.907,
          z: z + c * offset,
          c,
          s,
          w: w * 0.65,
          h: 0.095,
          d: 0.22,
          stone: false,
          finish: "ledge",
        });
      }
      if (keep.length === g.count) {
        groups.push(g);
        continue;
      }
      removed += g.count - keep.length;
      if (!keep.length) continue;
      const matrices = new Float32Array(keep.length * 16),
        colors = new Float32Array(keep.length * 3);
      const sources = new Uint32Array(keep.length);
      for (const [j, i] of keep.entries()) {
        matrices.set(m.subarray(16 * i, 16 * i + 16), 16 * j);
        colors.set(g.colors.subarray(3 * i, 3 * i + 3), 3 * j);
        sources[j] = g.sources[i];
      }
      groups.push({ ...g, count: keep.length, sources, matrices, colors });
    }
    replaced += removed;
    return removed
      ? { ...layer, groups, totalInstances: layer.totalInstances - removed }
      : layer;
  });
  return replaced
    ? {
        ...chunk,
        layers: layers.filter((l) => l.groups.length),
        totalPlacements: chunk.totalPlacements - replaced,
      }
    : chunk;
}
