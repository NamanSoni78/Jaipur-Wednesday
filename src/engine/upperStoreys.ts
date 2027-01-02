import type { Backing } from "./masonry";
import type {
  BakedChunkResult,
  BakedRecipeGroup,
} from "../game/objects/part2Worker";
import type { RenderRecipe } from "../game/objects/packedCity";

// Close narrow joints only between coplanar infill panels in a single
// fitted house. Measure all ends first, so collection order cannot change
// which faces meet. Never bridge an entrance or extend an unpaired end.
export function closePanelJoints(panels: Backing[]) {
  if (panels.length < 2) return 0;
  const ends = new Float64Array(panels.length * 2);
  let joined = 0;
  for (let i = 0; i < panels.length; i++) {
    const a = panels[i];
    for (let j = i + 1; j < panels.length; j++) {
      const b = panels[j];
      const facing = a.c * b.c + a.s * b.s;
      if (
        Math.abs(facing) < 0.99999 ||
        Math.abs(a.y - b.y) > 0.012 ||
        Math.abs(a.h - b.h) > 0.02 ||
        a.finish !== b.finish
      )
        continue;
      const dx = b.x - a.x,
        dz = b.z - a.z;
      if (Math.abs(dx * a.s + dz * a.c) > 0.025) continue;
      const along = dx * a.c - dz * a.s;
      const gap = Math.abs(along) - (a.w + b.w) * 0.5;
      if (gap <= 0.001 || gap > 0.31) continue;
      const near = 2 * i + Number(along > 0);
      const far = 2 * j + Number(along * facing < 0);
      ends[near] = Math.min(ends[near] || Infinity, gap / 2);
      ends[far] = Math.min(ends[far] || Infinity, gap / 2);
      joined++;
    }
  }
  panels.forEach((b, i) => {
    const left = ends[2 * i],
      right = ends[2 * i + 1];
    const shift = (right - left) * 0.5;
    b.x += b.c * shift;
    b.z -= b.s * shift;
    b.w += left + right;
  });
  return joined;
}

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
  const panels = new Map<number, Backing[]>();
  let replaced = 0;
  const layers = chunk.layers.map((layer) => {
    let removed = 0;
    const groups: BakedRecipeGroup[] = [];
    for (const g of layer.groups) {
      const striped = g.recipeId.startsWith(
        "walls_gates.pillar.painted_stripes.",
      );
      const lantern =
        g.recipeId === "walls_gates.pillar.with_lamp.sandstone_lantern_250";
      const masonryPost =
        /^walls_gates\.pillar\.(masonry_square|pilaster_wall)\./.test(
          g.recipeId,
        );
      const size = recipes.get(g.recipeId)?.bbox;
      if (
        !g.sources ||
        !size ||
        (!striped &&
          !masonryPost &&
          !lantern &&
          !/^walls_gates\.wall\.[^.]+\.h\d+_w3$/.test(g.recipeId))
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
        // Recess the light into the shaft only below a measured slab.
        // The source anchor still supplies the night light at this corner.
        if (
          lantern &&
          !blocks.some(
            (b, j) =>
              j >= 2 &&
              b.finish === "ledge" &&
              Math.abs(b.y - base - m[k + 5] * size[1]) < 0.02,
          )
        ) {
          keep.push(i);
          continue;
        }
        if (striped || masonryPost || lantern) {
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
          if (masonryPost || lantern) {
            // Only unify a corner on a measured intermediate floor.
            // Exclude detached posts and freestanding boundary masonry.
            const core = blocks[0];
            const dx = m[k + 12] - core.x,
              dz = m[k + 14] - core.z;
            const u = Math.abs(dx * core.c - dz * core.s);
            const v = Math.abs(dx * core.s + dz * core.c);
            if (
              !(
                Math.abs(u - core.w / 2) < 0.45 &&
                Math.abs(v - core.d / 2) < 0.45 &&
                core.rise &&
                Math.abs(h - core.rise) < 0.025
              )
            ) {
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
              ...(lantern ? { insetLamp: true } : {}),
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
          palette:
            lower && g.recipeId.includes(".lime_white.")
              ? 4 + (id % 2)
              : id % 4,
        });
        let row = panels.get(id);
        if (!row) panels.set(id, (row = []));
        row.push(walls[walls.length - 1]);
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
  for (const row of panels.values()) closePanelJoints(row);
  return replaced
    ? {
        ...chunk,
        layers: layers.filter((l) => l.groups.length),
        totalPlacements: chunk.totalPlacements - replaced,
      }
    : chunk;
}
