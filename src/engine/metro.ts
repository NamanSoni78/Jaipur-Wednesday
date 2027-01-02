import type { BakedChunkResult } from "../game/objects/part2Worker";

const pier = "handmade_z30.infra.metro_viaduct_pier.a";
type Block = {
  x: number;
  y: number;
  z: number;
  w: number;
  h: number;
  d: number;
  c: number;
  s: number;
  color: number;
};

// The construction kit includes only a 12 m starter deck per support.
// Replace the complete eight-pier alignment together so detail culling
// cannot remove a support underneath a visible span.
export function tonkMetro(
  chunk: BakedChunkResult,
  grade: (x: number, z: number) => number,
) {
  const points: { x: number; z: number; ground: number }[] = [];
  for (const layer of chunk.layers)
    for (const g of layer.groups) {
      if (g.recipeId !== pier || layer.layer !== "buildings") continue;
      for (let i = 0; i < g.count; i++) {
        const x = g.matrices[16 * i + 12],
          z = g.matrices[16 * i + 14];
        points.push({ x, z, ground: grade(x, z) });
      }
    }
  if (points.length !== 8) return;
  points.sort((a, b) => a.z - b.z);
  const spans: Pick<Block, "x" | "z" | "s" | "c" | "d">[] = [];
  let soffit = -Infinity;
  for (let i = 1; i < points.length; i++) {
    const a = points[i - 1],
      b = points[i],
      dx = b.x - a.x,
      dz = b.z - a.z,
      d = Math.hypot(dx, dz);
    if (!(d > 47 && d < 49 && dz / d > 0.95)) return;
    const s = dx / d,
      c = dz / d;
    spans.push({ x: a.x + dx / 2, z: a.z + dz / 2, d, s, c });
    // A level track bed clears the rolling road between supports as well.
    for (let j = 0; j <= 24; j++)
      for (const u of [-1.6, 0, 1.6])
        soffit = Math.max(
          soffit,
          grade(a.x + (dx * j) / 24 + c * u, a.z + (dz * j) / 24 - s * u) +
            7.35,
        );
  }
  if (!Number.isFinite(soffit) || points.some((p) => soffit - p.ground > 13))
    return;
  const blocks: Block[] = [];
  const concrete = 0xbcb7ac,
    shadow = 0x817f79,
    metal = 0x393d40;
  points.forEach(({ x, z, ground }, i) => {
    const { s, c } = spans[Math.min(i, spans.length - 1)];
    const column = (
      lo: number,
      hi: number,
      w: number,
      d: number,
      color: number,
    ) => blocks.push({ x, z, y: (lo + hi) / 2, h: hi - lo, w, d, s, c, color });
    column(ground - 0.5, ground + 0.62, 2.04, 2.32, shadow);
    column(ground + 0.62, soffit - 1.24, 1.5, 1.5, concrete);
    column(soffit - 1.24, soffit - 0.79, 2.24, 1.84, shadow);
    column(soffit - 0.79, soffit - 0.14, 3.12, 2.1, concrete);
    column(soffit - 0.14, soffit, 2.25, 1.55, metal);
  });
  for (const { x, z, d, s, c } of spans) {
    const beam = (
      u: number,
      lo: number,
      hi: number,
      w: number,
      color: number,
    ) =>
      blocks.push({
        x: x + c * u,
        z: z - s * u,
        y: soffit + (lo + hi) / 2,
        h: hi - lo,
        w,
        d: d + 0.18,
        c,
        s,
        color,
      });
    beam(0, 0, 1.16, 2.32, shadow);
    beam(0, 1.16, 1.47, 3.2, concrete);
    for (const sign of [-1, 1]) {
      beam(sign * 1.5, 1.47, 1.97, 0.2, concrete);
      beam(sign * 0.72, 1.47, 1.58, 0.115, metal);
    }
  }
  const layers = chunk.layers.map((layer) => {
    const groups = layer.groups.filter((g) => g.recipeId !== pier);
    const removed = layer.groups.reduce(
      (n, g) => n + (g.recipeId === pier ? g.count : 0),
      0,
    );
    return removed
      ? { ...layer, groups, totalInstances: layer.totalInstances - removed }
      : layer;
  });
  return { blocks, visual: { ...chunk, layers }, spans, soffit };
}
