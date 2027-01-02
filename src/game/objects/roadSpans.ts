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
    straightenMedians(spans, copies);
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
  const islands = new Map<BakedRecipeGroup, Set<number>>();
  const extras = connectDividedRoads(
    roads,
    cells,
    cell,
    copies,
    height,
    islands,
  );
  const filtered = new Map<BakedRecipeGroup, BakedRecipeGroup>();
  for (const layer of chunk.layers) {
    if (layer.layer !== "roads") continue;
    for (const group of layer.groups) {
      const buried = islands.get(group);
      if (
        !group.sources ||
        (!buried && !group.recipeId.startsWith("roads.footpath."))
      )
        continue;
      const m = copies.get(group) ?? group.matrices;
      const keep: number[] = [];
      for (let i = 0; i < group.count; i++) {
        if (buried) {
          if (!buried.has(i)) keep.push(i);
          continue;
        }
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
  for (const [g, pieces] of extras) {
    const count = g.count + pieces.length;
    const matrices = new Float32Array(count * 16);
    const colors = new Float32Array(count * 3);
    const sources = new Uint32Array(count);
    matrices.set(copies.get(g)!);
    colors.set(g.colors);
    sources.set(g.sources!);
    pieces.forEach(({ span, matrix }, i) => {
      const from = span.offset / 16;
      matrices.set(matrix, (g.count + i) * 16);
      colors.set(g.colors.subarray(from * 3, from * 3 + 3), (g.count + i) * 3);
      sources[g.count + i] = g.sources![from];
    });
    filtered.set(g, {
      ...g,
      count,
      matrices,
      colors,
      sources,
      reach: g.reach === undefined ? undefined : g.reach + 16,
    });
  }
  if (!copies.size && !filtered.size) return chunk;
  return {
    ...chunk,
    layers: chunk.layers.map((layer) =>
      layer.layer !== "roads"
        ? layer
        : {
            ...layer,
            sphere: layer.groups.some((g) => extras.has(g))
              ? ([
                  layer.sphere[0],
                  layer.sphere[1],
                  layer.sphere[2],
                  layer.sphere[3] + 16,
                ] as typeof layer.sphere)
              : layer.sphere,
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

// A divided arterial can split into two independent carriageways around
// a central obstruction. Require both matching mouths and both detached
// flanks. Extending one wide slab would put a lane through the pier.
function connectDividedRoads(
  roads: Map<number, Span[]>,
  cells: Map<number, Span[]>,
  cell: (x: number, z: number) => number,
  copies: Map<BakedRecipeGroup, Float32Array>,
  height: (x: number, z: number) => number,
  islands: Map<BakedRecipeGroup, Set<number>>,
) {
  const extras = new Map<
    BakedRecipeGroup,
    { span: Span; matrix: number[] }[]
  >();
  const claimed = new Set<Span>();
  const median = (a: Span) =>
    Math.abs(a.width - 15) < 0.01 && a.group.recipeId.includes("_median");
  for (const list of roads.values()) {
    if (list.length > 512) continue;
    for (const a of list) {
      if (!median(a)) continue;
      for (const b of list) {
        if (!median(b) || a.c * b.c + a.s * b.s < 0.998) continue;
        const along = (b.x - a.x) * a.s + (b.z - a.z) * a.c;
        const gap = along - (a.length + b.length) / 2;
        if (
          gap < 17 ||
          gap > 32 ||
          Math.abs((b.x - a.x) * a.c - (b.z - a.z) * a.s) > 0.7
        )
          continue;
        const key = cell((a.x + b.x) / 2, (a.z + b.z) / 2);
        const fillers: Span[] = [];
        const sides: Span[] = [];
        let blocked = false;
        for (let u = -1; u <= 1; u++)
          for (let v = -1; v <= 1; v++) {
            for (const t of cells.get(key + 1024 * u + v) ?? []) {
              const z = (t.x - a.x) * a.s + (t.z - a.z) * a.c;
              const x = (t.x - a.x) * a.c - (t.z - a.z) * a.s;
              if (
                z <= a.length / 2 ||
                z >= along - b.length / 2 ||
                Math.abs(x) > 11
              )
                continue;
              // A short central filler is compatible. Any other intervening
              // lane, junction or competing continuation makes this ambiguous.
              if (
                t.width < 4 &&
                Math.abs(x) < 1 &&
                t.length < 6 &&
                t.group.sources![t.offset / 16] ===
                  a.group.sources![a.offset / 16]
              ) {
                if (
                  t.group.recipeId === "roads.seg.1l_5m_plain" &&
                  Math.abs(t.s * a.s + t.c * a.c) > 0.999 &&
                  Math.abs(t.y - height(t.x, t.z)) < 0.45
                )
                  fillers.push(t);
                continue;
              }
              if (
                t.group.recipeId !== "roads.seg.2l_7m_10m_dashed" ||
                Math.abs(x) < 6.4 ||
                Math.abs(x) > 8.2 ||
                Math.abs(t.length - 10) > 0.01 ||
                Math.abs(t.width - 7) > 0.01 ||
                a.c * t.c + a.s * t.s < 0.9998 ||
                t.front < Infinity ||
                t.back < Infinity ||
                claimed.has(t)
              ) {
                blocked = true;
                continue;
              }
              sides.push(t);
            }
          }
        if (blocked || sides.length !== 2) continue;
        const [l, r] = sides;
        if (
          Math.abs((l.x - r.x) * a.s + (l.z - r.z) * a.c) > 0.35 ||
          Math.hypot(l.x - r.x, l.z - r.z) < 12
        )
          continue;
        const pieces: { span: Span; matrix: number[] }[] = [];
        for (const t of sides) {
          const sign = Math.sign((t.x - a.x) * a.c - (t.z - a.z) * a.s);
          for (const end of [-1, 1]) {
            const mouth = end < 0 ? a : b;
            const x =
              mouth.x + sign * 4 * mouth.c - end * mouth.length * 0.5 * mouth.s;
            const z =
              mouth.z - sign * 4 * mouth.s - end * mouth.length * 0.5 * mouth.c;
            const innerX = t.x + end * 2.5 * t.s,
              innerZ = t.z + end * 2.5 * t.c;
            const dx = (x - innerX) * end,
              dz = (z - innerZ) * end;
            const run = dx * t.s + dz * t.c;
            const cx = (x + innerX) / 2,
              cz = (z + innerZ) / 2;
            const y = height(cx, cz);
            if (
              run < 5 ||
              run > 14 ||
              Math.abs(dx * t.c - dz * t.s) > 0.62 * run ||
              Math.abs(y - t.y) > 1.2 ||
              Math.abs(y - mouth.y) > 1.2
            )
              continue;
            // Keep the transverse axis parallel to the end cuts. A small
            // overlap covers the skew at the slightly rotated far mouth.
            const overlap =
              (0.012 + 3.7 * Math.abs(t.c * mouth.s - t.s * mouth.c)) / run;
            pieces.push({
              span: t,
              matrix: [
                t.c,
                0,
                -t.s,
                0,
                0,
                1,
                0,
                0,
                (dx * (1 + overlap)) / 10,
                0,
                (dz * (1 + overlap)) / 10,
                0,
                cx + end * dx * overlap * 0.5,
                y,
                cz + end * dz * overlap * 0.5,
                1,
              ],
            });
          }
        }
        if (pieces.length !== 4) continue;
        // The pre-split stub is already covered by the terrain asphalt.
        // Its conflicting kerbs and tyre highlights run into the island.
        // Keep the authored mask and omit only that redundant visual slab.
        for (const t of fillers) {
          let indices = islands.get(t.group);
          if (!indices) islands.set(t.group, (indices = new Set()));
          indices.add(t.offset / 16);
        }
        for (const t of sides) {
          claimed.add(t);
          const m = copies.get(t.group) ?? t.group.matrices.slice();
          m[t.offset + 8] *= 0.5;
          m[t.offset + 10] *= 0.5;
          copies.set(t.group, m);
        }
        for (const piece of pieces) {
          const g = piece.span.group;
          if (!extras.has(g)) extras.set(g, []);
          extras.get(g)!.push(piece);
        }
      }
    }
  }
  return extras;
}

// Realign a displaced short median only if the two adjacent full modules
// independently predict the same straight centreline. Work on the temporary
// spans, so the ordinary end matcher extends the repaired run as a unit.
function straightenMedians(
  spans: Span[],
  copies: Map<BakedRecipeGroup, Float32Array>,
) {
  for (const a of spans) {
    if (!a.group.recipeId.endsWith("_median") || a.length > 5.1 || a.width < 12)
      continue;
    let left: number | undefined,
      right: number | undefined,
      ambiguous = false;
    for (const b of spans) {
      if (a === b) continue;
      const dx = b.x - a.x,
        dz = b.z - a.z;
      const along = dx * a.s + dz * a.c,
        lateral = dx * a.c - dz * a.s;
      if (Math.abs(along) > 12 || Math.abs(lateral) > 3) continue;
      if (
        Math.abs(along) < 8 ||
        b.length < 9 ||
        !b.group.recipeId.includes("_median") ||
        Math.abs(a.width - b.width) > 0.05 ||
        a.s * b.s + a.c * b.c < 0.99999 ||
        Math.abs(a.y - b.y) > 1.25
      ) {
        ambiguous = true;
        break;
      }
      if (along < 0) {
        if (left !== undefined) ambiguous = true;
        left = lateral;
      } else {
        if (right !== undefined) ambiguous = true;
        right = lateral;
      }
    }
    if (
      ambiguous ||
      left === undefined ||
      right === undefined ||
      Math.abs(left - right) > 0.08
    )
      continue;
    const shift = (left + right) / 2;
    if (Math.abs(shift) < 0.15 || Math.abs(shift) > 2.5) continue;
    const m = copies.get(a.group) ?? a.group.matrices.slice();
    copies.set(a.group, m);
    a.x += a.c * shift;
    a.z -= a.s * shift;
    m[a.offset + 12] = a.x;
    m[a.offset + 14] = a.z;
  }
}
