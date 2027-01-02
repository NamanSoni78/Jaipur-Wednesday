import type { BakedChunkResult } from "./part2Worker";

export type VergeFit = Record<string, number[]>;

// All fitted props are independent. The plan stores centimetres and the
// source ordinal as a guard against different future imports. Apply before
// light extraction, contact measurement and batch visibility are frozen.
export function fitVerges(
  chunk: BakedChunkResult,
  plan: VergeFit | undefined,
  grade: (x: number, z: number) => number,
) {
  if (!plan) return 0;
  let total = 0;
  const cm = (q: number) => Math.round(q * 100);
  const expected = new Map<string, Map<string, number>>();
  for (const [id, rows] of Object.entries(plan)) {
    if (!/^(lights\.post|vegetation\.(tree|potted)|street\.(bench|waste)|market\.cart|signage\.reg)\./.test(id))
      continue;
    const index = new Map<string, number>();
    for (let k = 0; k + 4 < rows.length; k += 5) index.set(rows[k] + ":" + rows[k + 1] + ":" + rows[k + 2], k);
    expected.set(id, index);
  }
  for (const layer of chunk.layers) {
    let growth = 0;
    for (const g of layer.groups) {
      const index = expected.get(g.recipeId);
      if (!index?.size) continue;
      const m = g.matrices,
        rows = plan[g.recipeId];
      let extra = 0;
      for (let i = 0; i < g.count; i++) {
        const k = 16 * i,
          x = m[k + 12],
          y = m[k + 13],
          z = m[k + 14];
        const src = g.sources?.[i] ?? 0;
        if (src > 0 && src <= 0x80000000) continue;
        const key = src + ":" + cm(x) + ":" + cm(z);
        const at = index.get(key);
        if (at === undefined || Math.abs(grade(x, z) - y) > 0.54) continue;
        const tx = rows[at + 3] * 0.01,
          tz = rows[at + 4] * 0.01,
          ty = grade(tx, tz);
        const reach = Math.hypot(tx - x, ty - y, tz - z);
        if (!(reach < 10.65 && Math.abs(y - ty) < 0.72)) continue;
        m[k + 12] = tx;
        m[k + 13] = ty;
        m[k + 14] = tz;
        extra = Math.max(extra, reach);
        index.delete(key);
        total++;
      }
      if (g.reach !== undefined) g.reach += extra;
      growth = Math.max(growth, extra);
    }
    layer.sphere[3] += growth;
  }
  return total;
}
