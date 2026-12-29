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
      const striped = g.recipeId.startsWith(
        "walls_gates.pillar.painted_stripes.",
      );
      const masonryPost = /^walls_gates\.pillar\.(masonry_square|pilaster_wall)\./.test(g.recipeId);
      const size = recipes.get(g.recipeId)?.bbox;
      if (
        !g.sources ||
        !size ||
        (!striped && !masonryPost && !/^walls_gates\.wall\.[^.]+\.h\d+_w3$/.test(g.recipeId))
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
        if (!blocks) {
          keep.push(i);
          continue;
        }
        const upper = blocks.some(
          (b, j) =>
            j >= 2 && b.finish === "ledge" && Math.abs(b.y - base) < 0.02,
        );
        if (masonryPost && !upper) {
          // Retain street-level posts, including any lantern at the base.
          keep.push(i);
          continue;
        }
        if (striped || masonryPost) {
          // Traffic stripes belong on freestanding boundary markers.
          // Keep full support at fitted corners, with a recessed shaft
          // and solid plinth and capital meeting adjacent storeys.
          const sx = Math.hypot(m[k], m[k + 2]);
          const w = sx * size[0],
            h = m[k + 5] * size[1];
          const d = Math.hypot(m[k + 8], m[k + 10]) * size[2];
          if (blocks[0]?.finish !== "core" || w < 0.28 || d < 0.28 || h < 1.7) {
            keep.push(i);
            continue;
          }
          if (masonryPost) {
            // Only unify a corner on a measured intermediate floor.
            // Exclude detached posts and freestanding boundary masonry.
            const core = blocks[0];
            const dx = m[k + 12] - core.x, dz = m[k + 14] - core.z;
            const u = Math.abs(dx * core.c - dz * core.s);
            const v = Math.abs(dx * core.s + dz * core.c);
            if (!(Math.abs(u - core.w / 2) < .45 && Math.abs(v - core.d / 2) < .45 &&
                  core.rise && Math.abs(h - core.rise) < .025)) {
              keep.push(i);
              continue;
            }
          }
          const pier = {
            x: m[k + 12],
            z: m[k + 14],
            c: m[k] / sx,
            s: -m[k + 2] / sx,
            stone: true,
          };
          const cap = 0.14;
          walls.push(
            { ...pier, w, d, h: cap, y: base + cap / 2, finish: "ledge" },
            {
              ...pier,
              w: w - 0.06,
              d: d - 0.06,
              h: h - 2 * cap,
              y: base + h / 2,
              finish: "pier",
            },
            { ...pier, w, d, h: cap, y: base + h - cap / 2, finish: "ledge" },
          );
          continue;
        }
        // The painted brick boundary kit includes freestanding triangular
        // corbels. On fitted houses these cut across the entrance. Only
        // replace the bottom course directly below a verified floor slab.
        const lower =
          !upper &&
          blocks[0]?.finish === "core" &&
          /^walls_gates\.wall\.(brick_painted|mixed_patch|pink_peeling|lime_white)\./.test(
            g.recipeId,
          ) &&
          blocks.some(
            (b, j) =>
              j >= 2 &&
              b.finish === "ledge" &&
              Math.abs(b.y - base - m[k + 5] * size[1]) < 0.02,
          );
        if (!upper && !lower) {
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
          finish: lower ? "dado" : "bay",
          palette: lower && g.recipeId.includes(".lime_white.") ? 4 + id % 2 : id % 4,
        });
        // The shallow ground-floor band is shaded on the face. Keep
        // the original depth and avoid a second box behind each door.
        if (lower) continue;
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
