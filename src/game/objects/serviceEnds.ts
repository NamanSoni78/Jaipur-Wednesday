import type { BakedChunkResult } from "./part2Worker";
import type { RenderRecipe } from "./packedCity";

// Reserve a pedestrian landing between a blind service lane and a fitted
// house. Run once at bake time, before both mask generation and slab joins.
// Only shrink the end facing the wall. The opposite seam stays exactly put.
export function fitServiceEnds(
  chunk: BakedChunkResult,
  recipes: ReadonlyMap<string, RenderRecipe>,
  grade: (x: number, z: number) => number,
) {
  if (!chunk.terraces?.size) return 0;
  const lanes = chunk.layers.flatMap((l) =>
    l.groups.filter((g) => g.recipeId.startsWith("roads.seg.")),
  );
  const cores = Array.from(chunk.terraces.values(), (a) => a[0]).filter(
    (b) => b?.finish === "core",
  );
  let count = 0;
  for (const g of lanes) {
    if (g.recipeId !== "roads.seg.service_5m_5m") continue;
    const m = g.matrices;
    for (let k = 0; k < m.length; k += 16) {
      const x = m[k + 12],
        z = m[k + 14],
        y = m[k + 13];
      const s = m[k + 8],
        c = m[k + 10];
      // Restrict to standard units safely inside the tile. A continuation
      // in an unloaded neighbour must never be mistaken for a dead end.
      if (
        Math.abs(Math.hypot(s, c) - 1) > 0.001 ||
        Math.abs(Math.hypot(m[k], m[k + 2]) - 1) > 0.001 ||
        Math.abs(x - 400 * Math.round(x / 400)) < 32 ||
        Math.abs(z - 400 * Math.round(z / 400)) < 32 ||
        Math.abs(y - grade(x, z)) > 0.45
      )
        continue;
      for (const sign of [-1, 1]) {
        const ex = x + sign * 2.5 * s,
          ez = z + sign * 2.5 * c;
        const wall = cores.some((b) => {
          const dx = b.x - ex,
            dz = b.z - ez;
          const along = sign * (dx * s + dz * c);
          if (
            along <= 0 ||
            Math.abs(dx * c - dz * s) > 1.15 ||
            b.y - b.h / 2 > y + 0.3 ||
            b.y + b.h / 2 < y + 1.7
          )
            return false;
          const u = Math.abs(b.c * s - b.s * c),
            v = Math.abs(b.s * s + b.c * c);
          const gap = along - (u * b.w + v * b.d) * 0.5;
          return (
            Math.max(u, v) > 0.99 &&
            v * b.w + u * b.d > 2.8 &&
            gap >= -0.4 &&
            gap < 0.65
          );
        });
        if (!wall) continue;
        // Reject a crossing or continuation, including short gaps which
        // will be bridged later by joinRoadSpans.
        const joined = lanes.some((other) => {
          const r = recipes.get(other.recipeId);
          const size = r && ("slab" in r ? r.slab : r.parts[0]?.size);
          if (!size) return true;
          const a = other.matrices;
          for (let j = 0; j < a.length; j += 16) {
            if (g === other && j === k) continue;
            const dx = a[j + 12] - ex,
              dz = a[j + 14] - ez;
            const along = sign * (dx * s + dz * c);
            const depth =
              0.5 *
              (size[0] * Math.abs(a[j] * s + a[j + 2] * c) +
                size[2] * Math.abs(a[j + 8] * s + a[j + 10] * c));
            const across =
              0.5 *
              (size[0] * Math.abs(a[j] * c - a[j + 2] * s) +
                size[2] * Math.abs(a[j + 8] * c - a[j + 10] * s));
            if (
              along + depth > -1.8 &&
              along - depth < 12.1 &&
              Math.abs(dx * c - dz * s) < across + 2.5
            )
              return true;
          }
          return false;
        });
        if (joined) continue;
        m[k + 8] *= 0.7;
        m[k + 10] *= 0.7;
        m[k + 12] -= sign * 0.75 * s;
        m[k + 14] -= sign * 0.75 * c;
        count++;
        break;
      }
    }
  }
  return count;
}
