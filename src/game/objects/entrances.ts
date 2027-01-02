import type { BakedChunkResult, BakedRecipeGroup } from "./part2Worker";
import type { RenderRecipe } from "./packedCity";

type Part = {
  g: BakedRecipeGroup;
  k: number;
  w: number;
  d: number;
  h: number;
  c: number;
  s: number;
};

// Partially culled residential kits may have no valid footprint, yet still
// contain a portal standing in front of an intact two-storey wall.
// Use only attributable, parallel panels from that exact source.
export function seatEntrances(
  chunk: BakedChunkResult,
  recipes: ReadonlyMap<string, RenderRecipe>,
  ground: (x: number, z: number) => number,
) {
  if (
    !chunk.layers.some((l) =>
      l.groups.some((g) => g.recipeId.startsWith("doors.")),
    )
  )
    return 0;
  const sites = new Map<number, Part[]>(),
    excluded = new Set<number>();
  for (const layer of chunk.layers)
    for (const g of layer.groups) {
      if (!g.sources) continue;
      const r = recipes.get(g.recipeId),
        box = r?.bbox;
      const allowed =
        /^(walls_gates\.(wall|pillar)|doors|rooftop|theme\.roof)\./.test(
          g.recipeId,
        ) && !r?.tags?.includes("landmark");
      for (let i = 0; i < g.count; i++) {
        const id = g.sources[i];
        if (!id || id >= 0x80000000 || chunk.terraces?.has(id)) continue;
        if (!allowed || !box) {
          excluded.add(id);
          continue;
        }
        const m = g.matrices,
          k = i * 16,
          sx = Math.hypot(m[k], m[k + 2]);
        if (!sx) continue;
        if (!sites.has(id)) sites.set(id, []);
        sites
          .get(id)!
          .push({
            g,
            k,
            w: sx * box[0],
            h: m[k + 5] * box[1],
            d: Math.hypot(m[k + 8], m[k + 10]) * box[2],
            c: m[k] / sx,
            s: -m[k + 2] / sx,
          });
      }
    }
  let count = 0;
  const moved = new Map<BakedRecipeGroup, number>();
  for (const [id, parts] of sites) {
    if (excluded.has(id) || parts.length > 80) continue;
    const doors = parts.filter((p) => p.g.recipeId.startsWith("doors."));
    if (doors.length !== 1) continue;
    const door = doors[0],
      m = door.g.matrices,
      k = door.k;
    if (Math.abs(m[k + 13] - ground(m[k + 12], m[k + 14])) > 0.5) continue;
    const walls = parts.filter((p) =>
      /^walls_gates\.wall\.[^.]+\.h\d+_w3$/.test(p.g.recipeId),
    );
    let best = 4.5,
      choice;
    for (const w of walls) {
      const a = w.g.matrices,
        t = w.k;
      if (
        w.c * door.c + w.s * door.s < 0.998 ||
        w.w < door.w + 0.1 ||
        Math.abs(a[t + 13] - m[k + 13]) > 1
      )
        continue;
      const dx = m[k + 12] - a[t + 12],
        dz = m[k + 14] - a[t + 14];
      const gap = dx * w.s + dz * w.c - w.d * 0.5;
      if (
        Math.abs(gap) < 0.18 &&
        Math.abs(dx * w.c - dz * w.s) + door.w / 2 <= w.w / 2 + 0.04
      ) {
        choice = undefined;
        break;
      }
      if (gap < -0.12 || gap > 4.4) continue;
      // A deeper setback needs a third aligned storey and a centered axis.
      if (gap > 3.1 && (Math.abs(dx * w.c - dz * w.s) > 0.15 ||
        !walls.some(({g, k, c, s}) =>
          c * w.c + s * w.s > 0.998 &&
          Math.hypot(g.matrices[k + 12] - a[t + 12], g.matrices[k + 14] - a[t + 14]) < 0.1 &&
          g.matrices[k + 13] > a[t + 13] + w.h + 1.3))) continue;
      const room = (w.w - door.w) / 2 - 0.04,
        along = Math.max(-room, Math.min(room, dx * w.c - dz * w.s));
      const depth = w.d / 2 + 0.016;
      const x = a[t + 12] + along * w.c + depth * w.s,
        z = a[t + 14] - along * w.s + depth * w.c;
      const y = ground(x, z) - 0.04;
      const dist = Math.hypot(x - m[k + 12], z - m[k + 14], y - m[k + 13]);
      if (dist >= best || Math.abs(y - m[k + 13]) > 0.68) continue;
      const supported = walls.some((p) => {
        const b = p.g.matrices,
          u = p.k;
        return (
          p !== w &&
          Math.hypot(b[u + 12] - a[t + 12], b[u + 14] - a[t + 14]) < 0.1 &&
          p.c * w.c + p.s * w.s > 0.998 &&
          b[u + 13] > a[t + 13] + 1.3 &&
          b[u + 13] < a[t + 13] + w.h + 0.5 &&
          b[u + 13] + p.h >= y + door.h
        );
      });
      if (!supported) continue;
      best = dist;
      choice = { x, y, z, w };
    }
    if (!choice) continue;
    const { x, y, z, w } = choice,
      sx = Math.hypot(m[k], m[k + 2]),
      sz = Math.hypot(m[k + 8], m[k + 10]);
    m[k] = sx * w.c;
    m[k + 2] = -sx * w.s;
    m[k + 8] = sz * w.s;
    m[k + 10] = sz * w.c;
    m[k + 12] = x;
    m[k + 13] = y;
    m[k + 14] = z;
    moved.set(door.g, Math.max(best, moved.get(door.g) ?? 0));
    count++;
  }
  for (const l of chunk.layers) {
    let extra = 0;
    for (const g of l.groups) {
      const dist = moved.get(g);
      if (!dist) continue;
      if (g.reach !== undefined) g.reach += dist;
      extra = Math.max(extra, dist);
    }
    l.sphere[3] += extra;
  }
  return count;
}
