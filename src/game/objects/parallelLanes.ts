import type { BakedChunkResult, BakedRecipeGroup } from "./part2Worker";
import type { RenderRecipe } from "./packedCity";

const lane = "roads.seg.2l_7m_5m_dashed";
type Piece = {
  g: BakedRecipeGroup;
  i: number;
  x: number;
  z: number;
  s: number;
  c: number;
  length: number;
  width: number;
};

// A service road assembled from inconsistent modules can put a second
// median through its parallel highway. Match complete runs, never individual
// pieces at an intersection. Runs must be straight, at grade and co-resident.
export function parallelLanes(
  chunk: BakedChunkResult,
  recipes: ReadonlyMap<string, RenderRecipe>,
  grade: (x: number, z: number) => number,
) {
  if (!recipes.has(lane)) return 0;
  const runs = new Map<number, Piece[]>(),
    invalid = new Set<number>();
  for (const layer of chunk.layers)
    for (const g of layer.groups) {
      if (!g.sources || !g.recipeId.startsWith("roads.seg.")) continue;
      const r = recipes.get(g.recipeId);
      const size = r && ("slab" in r ? r.slab : r.parts[0]?.size);
      const m = g.matrices;
      for (let i = 0; i < g.count; i++) {
        const id = g.sources[i];
        if (id <= 0x80000000) continue;
        const k = i * 16,
          x = m[k + 12],
          z = m[k + 14],
          scale = Math.hypot(m[k + 8], m[k + 10]);
        if (
          !size ||
          !scale ||
          !/^roads\.seg\.(4l_14m_(5|10)m_median|2l_7m_5m_dashed|service_5m_5m)$/.test(
            g.recipeId,
          )
        ) {
          invalid.add(id);
          continue;
        }
        const run = runs.get(id) ?? [];
        run.push({
          g,
          i,
          x,
          z,
          s: m[k + 8] / scale,
          c: m[k + 10] / scale,
          length: size[2] * scale,
          width: size[0] * Math.hypot(m[k], m[k + 2]),
        });
        runs.set(id, run);
      }
    }
  const straight = [...runs].filter(
    ([id, a]) =>
      !invalid.has(id) &&
      a.length >= 6 &&
      a.length <= 128 &&
      a.every((b) => b.s * a[0].s + b.c * a[0].c > 0.99998),
  );
  const mains = straight
    .map(([, a]) => a)
    .filter((a) => a.every((b) => b.width >= 14 && b.width <= 15.1));
  const edits = new Map<BakedRecipeGroup, Map<number, Float32Array>>();
  let total = 0;
  for (const [, run] of straight) {
    if (!run.some((b) => b.width < 8) || !run.some((b) => b.width > 13))
      continue;
    const { s, c } = run[0];
    const along = (p: Piece) => p.x * s + p.z * c;
    run.sort((a, b) => along(a) - along(b));
    if (
      run.some(
        (p, i) =>
          i &&
          (along(p) - along(run[i - 1]) > 14 ||
            along(p) - along(run[i - 1]) < 4),
      )
    )
      continue;
    const matches = mains.filter((main) => {
      const origin = main[0];
      if (s * origin.s + c * origin.c > -0.9998) return false;
      return run.every((p) => {
        const lateral = Math.abs(
          (p.x - origin.x) * origin.c - (p.z - origin.z) * origin.s,
        );
        return (
          lateral > 10 &&
          lateral < 11.8 &&
          main.some((b) => Math.abs(along(p) - along(b)) < 8)
        );
      });
    });
    if (matches.length !== 1) continue;
    const main = matches[0],
      ref = main[0];
    if (
      [...run, ...main].some(
        (p) => Math.abs(p.g.matrices[16 * p.i + 13] - grade(p.x, p.z)) > 0.75,
      )
    )
      continue;
    const sign = Math.sign(
      (run[0].x - ref.x) * ref.c - (run[0].z - ref.z) * ref.s,
    );
    // The two 15 cm kerbs must fit between asphalt edges. Use one
    // parallel axis so the separation cannot drift over a long run.
    const offset =
      sign * (Math.max(...main.map((p) => p.width)) / 2 + 3.5 + 0.48);
    const t = run.map((p) => -(p.x - ref.x) * ref.s - (p.z - ref.z) * ref.c);
    for (let j = 0; j < run.length; j++) {
      const { g, i, length } = run[j];
      const lo = j ? (t[j - 1] + t[j]) / 2 : t[j] - length / 2;
      const hi = j + 1 < t.length ? (t[j + 1] + t[j]) / 2 : t[j] + length / 2;
      const center = (lo + hi) / 2,
        scale = (hi - lo) / 5;
      const x = ref.x + offset * ref.c - center * ref.s,
        z = ref.z - offset * ref.s - center * ref.c;
      const row = edits.get(g) ?? new Map<number, Float32Array>();
      row.set(
        i,
        new Float32Array([
          -ref.c,
          0,
          ref.s,
          0,
          0,
          1,
          0,
          0,
          -ref.s * scale,
          0,
          -ref.c * scale,
          0,
          x,
          grade(x, z),
          z,
          1,
        ]),
      );
      edits.set(g, row);
      total++;
    }
  }
  if (!total) return 0;
  for (const layer of chunk.layers) {
    if (!layer.groups.some((g) => edits.has(g))) continue;
    layer.sphere[3] += 8;
    layer.groups = layer.groups.flatMap((g) => {
      const rows = edits.get(g);
      if (!rows) return [g];
      const groups: BakedRecipeGroup[] = [];
      for (const changed of [false, true]) {
        const count = changed ? rows.size : g.count - rows.size;
        if (!count) continue;
        const matrices = new Float32Array(count * 16),
          sources = new Uint32Array(count),
          colors = new Float32Array(count * 3);
        let n = 0;
        for (let i = 0; i < g.count; i++)
          if (rows.has(i) === changed) {
            matrices.set(
              rows.get(i) ?? g.matrices.subarray(i * 16, i * 16 + 16),
              n * 16,
            );
            sources[n] = g.sources![i];
            colors.set(g.colors.subarray(i * 3, i * 3 + 3), n * 3);
            n++;
          }
        groups.push({
          ...g,
          count,
          matrices,
          sources,
          colors,
          recipeId: changed ? lane : g.recipeId,
          reach: g.reach === undefined ? undefined : g.reach + 8,
        });
      }
      return groups;
    });
  }
  return total;
}
