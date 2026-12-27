import type { BakedChunkResult } from "./part2Worker";
import type { RenderRecipe } from "./packedCity";

export interface Entrance {
  key: string;
  x: number;
  y: number;
  z: number;
  nx: number;
  nz: number;
}

// Run once, after all horizontal layout changes and before batching.
// Preserve lintels and a minimum clear height. Bridge the low side of
// a sloping threshold with stone rather than leaving the frame suspended.
export function fitThresholds(
  chunk: BakedChunkResult,
  recipes: ReadonlyMap<string, RenderRecipe>,
  ground: (x: number, z: number) => number,
) {
  const entries: Entrance[] = [];
  if (!chunk.terraces?.size) return entries;
  for (const layer of chunk.layers) {
    let growth = 0;
    for (const g of layer.groups) {
      if (!g.sources || !g.recipeId.startsWith("doors.")) continue;
      const box = recipes.get(g.recipeId)?.bbox;
      if (!box) continue;
      const m = g.matrices;
      let extra = 0;
      for (let i = 0; i < g.count; i++) {
        const id = g.sources[i],
          blocks = chunk.terraces.get(id);
        if (!blocks) continue;
        const k = i * 16,
          x = m[k + 12],
          y = m[k + 13],
          z = m[k + 14],
          h = m[k + 5] * box[1];
        const width = Math.hypot(m[k], m[k + 2]) * box[0],
          sz = Math.hypot(m[k + 8], m[k + 10]);
        if (sz <= 0 || width < 0.65 || h < 1.74) continue;
        const nx = m[k + 8] / sz,
          nz = m[k + 10] / sz;
        const grade = (u: number, v: number) =>
          ground(x + u * nz + v * nx, z - u * nx + v * nz);
        const centre = grade(0, 0),
          left = grade(-width / 2, 0),
          right = grade(width / 2, 0);
        const target = Math.min(
          centre + 0.14,
          Math.max(centre - 0.04, left - 0.12, right - 0.12),
        );
        const delta = Math.max(-0.38, Math.min(target - y, h - 1.75));
        let sill = y;
        if (Math.abs(delta) > 0.065) {
          m[k + 13] += delta;
          m[k + 5] *= (h - delta) / h;
          sill = m[k + 13];
          extra = Math.max(extra, Math.abs(delta));
        }
        const depth = Math.min(0.48, box[2] * sz + 0.18);
        const low = Math.min(
          centre,
          left,
          right,
          grade(-width / 2, depth / 2),
          grade(width / 2, depth / 2),
        );
        if (sill - low > 0.065) {
          const bottom = low - 0.12;
          const top = Math.max(
            sill + 0.01,
            Math.min(sill + 0.13, Math.max(left, right, centre) + 0.035),
          );
          blocks.push({
            x,
            y: (top + bottom) / 2,
            z,
            w: width + 0.08,
            h: top - bottom,
            d: depth,
            c: nz,
            s: nx,
            stone: true,
            finish: "ledge",
          });
        }
        if (Math.abs(centre - sill) < 0.24 && h - delta >= 1.74)
          entries.push({ key: chunk.key + "/" + id, x, y: sill, z, nx, nz });
      }
      if (g.reach !== undefined) g.reach += extra;
      growth = Math.max(growth, extra);
    }
    layer.sphere[3] += growth;
  }
  return entries;
}

// Return facing distance squared, with a strict front-side and eye-height check.
export function approach(
  e: Entrance,
  x: number,
  y: number,
  z: number,
  fx: number,
  fz: number,
) {
  const dx = x - e.x,
    dz = z - e.z,
    d2 = dx * dx + dz * dz;
  if (
    d2 > 16 ||
    y < e.y + 0.25 ||
    y > e.y + 2.95 ||
    dx * e.nx + dz * e.nz < 0.16 ||
    -(dx * fx + dz * fz) < 0.78 * Math.sqrt(d2)
  )
    return Infinity;
  return d2;
}
