import type { BakedChunkResult, BakedRecipeGroup } from "./part2Worker";
import type { RenderRecipe } from "./packedCity";

interface Span {
  group: BakedRecipeGroup;
  offset: number;
  x: number;
  y: number;
  z: number;
  s: number;
  c: number;
  width: number;
  length: number;
  front: number;
  back: number;
}

// Extend the rendered slab and its paint to the midpoint of short missing
// stretches. Parent IDs are local to a chunk. Leave the source transforms
// intact for grade diagnostics, caching and subsequent ring promotions.
export function joinRoadSpans(
  chunk: BakedChunkResult,
  recipes: ReadonlyMap<string, RenderRecipe>,
  height: (x: number, z: number) => number,
) {
  const roads = new Map<number, Span[]>();
  for (const layer of chunk.layers) {
    if (layer.layer !== "roads") continue;
    for (const group of layer.groups) {
      if (!group.sources || !group.recipeId.startsWith("roads.seg.")) continue;
      const r = recipes.get(group.recipeId);
      if (!r) continue;
      const size =
        "slab" in r
          ? r.slab
          : r.parts[0]?.op === "box"
            ? r.parts[0].size
            : undefined;
      if (!size) continue;
      const m = group.matrices;
      for (let i = 0; i < group.count; i++) {
        const id = group.sources[i],
          offset = i * 16;
        if (id <= 0x80000000) continue;
        const x = m[offset + 12],
          y = m[offset + 13],
          z = m[offset + 14];
        const scale = Math.hypot(m[offset + 8], m[offset + 10]);
        const length = size[2] * scale,
          width = size[0] * Math.hypot(m[offset], m[offset + 2]);
        if (
          length < 3 ||
          length > 20 ||
          width < 2.5 ||
          Math.abs(y - height(x, z)) > 1.25
        )
          continue;
        const spans = roads.get(id) ?? [];
        spans.push({
          group,
          offset,
          x,
          y,
          z,
          s: m[offset + 8] / scale,
          c: m[offset + 10] / scale,
          width,
          length,
          front: Infinity,
          back: Infinity,
        });
        roads.set(id, spans);
      }
    }
  }
  const copies = new Map<BakedRecipeGroup, Float32Array>();
  for (const spans of roads.values()) {
    if (spans.length > 512) continue;
    for (const a of spans) {
      for (const b of spans) {
        if (a === b) continue;
        const dx = b.x - a.x,
          dz = b.z - a.z;
        const along = dx * a.s + dz * a.c;
        const gap = Math.abs(along) - (a.length + b.length) * 0.5;
        if (
          gap > 12 ||
          Math.abs(along) < 0.25 ||
          Math.abs(dx * a.c - dz * a.s) > 1.15
        )
          continue;
        const matches =
          Math.abs(a.s * b.s + a.c * b.c) > 0.995 &&
          Math.abs(dx * b.c - dz * b.s) < 1.15 &&
          Math.abs(a.width - b.width) < 0.08 * Math.min(a.width, b.width) &&
          Math.abs(a.y - b.y) < 0.18 * Math.abs(along) + 0.25;
        // An intervening bend or change of width blocks extension.
        const amount = matches ? Math.max(0, gap * 0.5) : 0;
        if (along > 0) a.front = Math.min(a.front, amount);
        else a.back = Math.min(a.back, amount);
      }
      const f = Number.isFinite(a.front) ? a.front : 0,
        b = Number.isFinite(a.back) ? a.back : 0;
      if (f + b < 0.02) continue;
      const m = copies.get(a.group) ?? a.group.matrices.slice();
      copies.set(a.group, m);
      const k = a.offset,
        scale = 1 + (f + b) / a.length;
      m[k + 8] *= scale;
      m[k + 10] *= scale;
      m[k + 12] += (f - b) * 0.5 * a.s;
      m[k + 14] += (f - b) * 0.5 * a.c;
    }
  }
  // Adjacent carriageways sometimes each bring their own inner footpath.
  // Index the surface spans once. Reject only a parallel module centred
  // inside another road at the same grade, never an elevated crossing.
  const cells = new Map<number, Span[]>();
  const cell = (x: number, z: number) =>
    Math.floor(x / 16) * 1024 + Math.floor(z / 16);
  for (const list of roads.values())
    for (const span of list) {
      const key = cell(span.x, span.z);
      const bucket = cells.get(key) ?? [];
      bucket.push(span);
      cells.set(key, bucket);
    }
  const filtered = new Map<BakedRecipeGroup, BakedRecipeGroup>();
  for (const layer of chunk.layers) {
    if (layer.layer !== "roads") continue;
    for (const group of layer.groups) {
      if (!group.sources || !group.recipeId.startsWith("roads.footpath."))
        continue;
      const m = group.matrices;
      const keep: number[] = [];
      for (let i = 0; i < group.count; i++) {
        const k = i * 16,
          x = m[k + 12],
          z = m[k + 14],
          key = cell(x, z);
        const parent = group.sources[i];
        const scale = Math.hypot(m[k + 8], m[k + 10]);
        let covered = false;
        if (
          parent > 0x80000000 &&
          scale &&
          Math.abs(m[k + 13] - height(x, z)) < 0.6
        ) {
          search: for (let a = -1; a <= 1; a++)
            for (let b = -1; b <= 1; b++) {
              const nearby = cells.get(key + a * 1024 + b);
              if (!nearby) continue;
              for (const road of nearby) {
                if (
                  road.group.sources![road.offset / 16] === parent ||
                  Math.abs(m[k + 8] * road.s + m[k + 10] * road.c) <
                    0.97 * scale
                )
                  continue;
                const dx = x - road.x,
                  dz = z - road.z;
                if (
                  Math.abs(dx * road.c - dz * road.s) < road.width / 2 - 0.5 &&
                  Math.abs(dx * road.s + dz * road.c) <= road.length / 2 &&
                  Math.abs(m[k + 13] - road.y) <= 1.25
                ) {
                  covered = true;
                  break search;
                }
              }
            }
        }
        if (!covered) keep.push(i);
      }
      if (keep.length === group.count) continue;
      const matrices = new Float32Array(keep.length * 16),
        colors = new Float32Array(keep.length * 3);
      const sources = new Uint32Array(keep.length);
      keep.forEach((from, to) => {
        matrices.set(m.subarray(from * 16, from * 16 + 16), to * 16);
        colors.set(group.colors.subarray(from * 3, from * 3 + 3), to * 3);
        sources[to] = group.sources![from];
      });
      filtered.set(group, {
        ...group,
        count: keep.length,
        matrices,
        colors,
        sources,
      });
    }
  }
  if (!copies.size && !filtered.size) return chunk;
  return {
    ...chunk,
    layers: chunk.layers.map((layer) =>
      layer.layer !== "roads"
        ? layer
        : {
            ...layer,
            totalInstances: layer.groups.reduce(
              (n, g) => n + (filtered.get(g) ?? g).count,
              0,
            ),
            groups: layer.groups
              .map((g) => {
                if (filtered.has(g)) return filtered.get(g)!;
                const matrices = copies.get(g);
                return matrices ? { ...g, matrices } : g;
              })
              .filter((g) => g.count),
          },
    ),
  };
}
