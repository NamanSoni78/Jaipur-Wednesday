import type { BakedChunkResult, BakedRecipeGroup } from "../game/objects/part2Worker";

type Axis = { x: number; z: number; c: number; s: number };
export type LanePaint = {
  axis: Axis;
  // The authored dash is not always the centre of a fitted span.
  origin: Axis;
  length: number;
  inward: number;
  // Tapered half widths at the start and end of a two-way section.
  width?: [number, number];
  phase?: number;
  divider?: boolean;
  owner?: boolean;
};
const mark = "roads.mark.center_white_dash_5m";
const sidewalk = "handmade_p5w21.paving.sidewalk_paver_10m.";
const asphalt = "handmade_p5w21.paving.asphalt_short_7m.";

// Sparse corrections surveyed against both the local and the adjoining
// chunk. Inputs stay guarded by the original recipe and world position.
export type AvenuePlan = {
  pin?: number[];
  keep?: number[][];
  sections?: number[][];
  gantry?: number[][];
  move?: [string, number, number, number, number][];
  omit?: [string, number, number][];
};

// A baked buffer is private until it is cached. Move light roots here so
// the night emitter and contact pass see exactly the same centre.
export function setbackFixtures(
  chunk: BakedChunkResult,
  plan: AvenuePlan,
  grade: (x: number, z: number) => number,
) {
  if (!plan.move?.length && !plan.gantry?.length) return 0;
  let moved = 0;
  for (const layer of chunk.layers) {
    let extra = 0;
    for (const g of layer.groups) {
      const m = g.matrices;
      let reach = 0;
      if (g.recipeId === "handmade_z26.infra.highway_gantry_4l.a") {
        for (const [x, z, tx, y, tz, cc, ss, scale] of plan.gantry ?? []) {
          const len = Math.hypot(cc, ss),
            c = cc / len,
            s = ss / len;
          for (let i = 0; i < g.count; i++) {
            const k = i * 16;
            if (
              Math.abs(m[k + 12] - x) > 0.002 ||
              Math.abs(m[k + 14] - z) > 0.002 ||
              Math.abs(m[k + 13] - grade(x, z)) > 0.75 ||
              Math.abs(m[k] * c - m[k + 2] * s - 1) > 0.03
            )
              continue;
            // Both bases must still be on grade and level enough for
            // the rigid truss to span them without a suspended pier.
            if (
              [-7.55, 7.55].some((u) => {
                const h = grade(tx + c * u * scale, tz - s * u * scale) - y;
                return h < 0 || h > 0.68;
              })
            )
              continue;
            const delta = Math.hypot(tx - x, tz - z, y - m[k + 13]) + 8 * Math.abs(scale - 1);
            reach = Math.max(delta, reach);
            m[k] = c * scale;
            m[k + 2] = -s * scale;
            m[k + 8] = s;
            m[k + 10] = c;
            m[k + 12] = tx;
            m[k + 13] = y;
            m[k + 14] = tz;
            moved++;
          }
        }
      }
      for (const [id, x, z, tx, tz] of plan.move ?? []) {
        if (g.recipeId !== id) continue;
        for (let i = 0; i < g.count; i++) {
          const k = i * 16;
          if (
            Math.abs(m[k + 12] - x) > 0.002 ||
            Math.abs(m[k + 14] - z) > 0.002 ||
            Math.abs(m[k + 13] - grade(x, z)) > 0.75
          )
            continue;
          const y = grade(tx, tz);
          const delta = Math.hypot(tx - x, tz - z, y - m[k + 13]);
          if (!(delta < 12 && Math.abs(y - m[k + 13]) < 0.8)) continue;
          reach = Math.max(delta, reach);
          m[k + 12] = tx;
          m[k + 13] = y;
          m[k + 14] = tz;
          moved++;
        }
      }
      if (g.reach !== undefined) g.reach += reach;
      extra = Math.max(extra, reach);
    }
    if (extra) layer.sphere[3] += extra;
  }
  return moved;
}

// Legacy highway tiles carry road centres as paint anchors. Only infer
// an at-grade ribbon with footpath or opposing-lane support and a second
// collinear anchor. Keep isolated markings, elevated spans and bends.
export function markedRoads(
  chunk: BakedChunkResult,
  ground: (x: number, z: number) => number,
  integrated = false,
  plan?: AvenuePlan,
) {
  if (!chunk.layers.some((l) => l.groups.some((g) => g.recipeId.startsWith(sidewalk)))) return;
  const marks: Axis[] = [],
    paths: Axis[] = [];
  const surfaces: { g: BakedRecipeGroup; i: number; axis: Axis }[] = [];
  for (const layer of chunk.layers)
    for (const g of layer.groups) {
      const walk = g.recipeId.startsWith(sidewalk);
      const patch = integrated && g.recipeId.startsWith("handmade_p5w21.paving.asphalt_short_5m.");
      const orphan = plan?.omit?.some(([id]) => id === g.recipeId);
      if (!walk && !orphan && !patch && g.recipeId !== mark && !g.recipeId.startsWith(asphalt)) continue;
      const m = g.matrices;
      for (let i = 0; i < g.count; i++) {
        const k = i * 16,
          x = m[k + 12],
          z = m[k + 14],
          scale = Math.hypot(m[k], m[k + 2]);
        if (!scale || Math.abs(m[k + 13] - ground(x, z)) > 0.75) continue;
        const axis = { x, z, c: m[k] / scale, s: -m[k + 2] / scale };
        if (g.recipeId === mark) {
          marks.push(axis);
          if (integrated) surfaces.push({ g, i, axis });
        } else {
          if (walk) paths.push(axis);
          surfaces.push({ g, i, axis });
        }
      }
    }
  if (marks.length < 2 || !paths.length) return;
  const cross = (a: Axis, b: Axis) => (b.x - a.x) * a.c - (b.z - a.z) * a.s;
  const along = (a: Axis, b: Axis) => (b.x - a.x) * a.s + (b.z - a.z) * a.c;
  const parallel = (a: Axis, b: Axis) => Math.abs(a.c * b.c + a.s * b.s);
  const spans: LanePaint[] = [];
  const paired = (a: Axis, offset: number, tolerance: number) =>
    marks.some(
      (p) =>
        a.c * p.c + a.s * p.s < -0.99 &&
        Math.abs(Math.abs(cross(a, p)) - 7.5) < 0.8 &&
        Math.abs(along(a, p) - offset) < tolerance,
    );
  for (const a of marks) {
    if (
      !paired(a, 0, 12) &&
      !paths.some(
        (p) =>
          parallel(a, p) > 0.98 &&
          Math.abs(along(a, p)) < 11 &&
          Math.abs(Math.abs(cross(a, p)) - 8.45) < 0.65,
      )
    )
      continue;
    let lo = Infinity,
      hi = Infinity;
    for (const b of marks) {
      if (a === b || parallel(a, b) < 0.99 || Math.abs(cross(a, b)) > 0.65 || Math.abs(cross(b, a)) > 0.65)
        continue;
      const d = along(a, b);
      if (Math.abs(d) < 3 || Math.abs(d) > 26) continue;
      // At a divided junction the paint may stop for a whole turn bay.
      // Require opposing marks on both halves before spanning a long gap.
      if (Math.abs(d) > 12 && !(paired(a, d * 0.25, 5) && paired(a, d * 0.75, 5))) continue;
      if (d > 0) hi = Math.min(hi, d);
      else lo = Math.min(lo, -d);
    }
    if (lo === Infinity && hi === Infinity) continue;
    const back = lo === Infinity ? 2.5 : lo / 2 + 0.32,
      front = hi === Infinity ? 2.5 : hi / 2 + 0.32;
    const mid = (front - back) / 2;
    // Match paint across the divider, even if the two lanes have
    // opposite headings. Mirror the lateral coordinate on the far side
    // so that interpolation never invents a stripe on the median.
    const other = marks.find(
      (p) =>
        a.c * p.c + a.s * p.s < -0.99 &&
        Math.abs(Math.abs(cross(a, p)) - 7.5) < 0.8 &&
        Math.abs(along(a, p)) < 12,
    );
    spans.push({
      origin: a,
      inward: other ? Math.sign(cross(a, other)) : -1,
      axis: { ...a, x: a.x + mid * a.s, z: a.z + mid * a.c },
      length: front + back,
    });
  }
  if (!spans.length) return;
  // Only activate a precomputed alignment when the surveyed paint still
  // matches this tile. Otherwise use the conservative local solution.
  const supported = new Set(spans.map((s) => s.origin));
  if (plan?.pin) {
    const [n, x, z] = plan.pin;
    if (
      n !== spans.length ||
      !spans.some(({ origin: p }) => Math.abs(p.x - x) < 0.002 && Math.abs(p.z - z) < 0.002)
    )
      plan = undefined;
  }
  if (plan?.sections) {
    const retained = spans.filter(({ origin: p }) =>
      plan?.keep?.some(([x, z]) => Math.abs(p.x - x) < 0.002 && Math.abs(p.z - z) < 0.002),
    );
    spans.length = 0;
    spans.push(...retained);
    // Each section is the whole deck. Both directions use a single median.
    // Shared end stations line up exactly at bends, even between chunks.
    for (const [x, z, tx, tz, w0, w1] of plan.sections) {
      const d = Math.hypot(tx - x, tz - z);
      const axis = { x: (x + tx) / 2, z: (z + tz) / 2, c: (tz - z) / d, s: (tx - x) / d };
      spans.push({ axis, origin: axis, inward: 1, length: d + 0.8, width: [w0, w1] });
    }
  }
  const omit = new Map<string, number[][]>();
  for (const [id, x, z] of plan?.omit ?? []) {
    const rows = omit.get(id) ?? [];
    rows.push([x, z]);
    omit.set(id, rows);
  }
  const remove = new Map<BakedRecipeGroup, Set<number>>();
  for (const { g, i, axis: p } of surfaces) {
    const orphan = omit
      .get(g.recipeId)
      ?.some(([x, z]) => Math.abs(p.x - x) < 0.002 && Math.abs(p.z - z) < 0.002);
    const paint = g.recipeId === mark;
    const path = g.recipeId.startsWith(sidewalk);
    // For the independent single-side strips require aligned support
    // along the full walk. Surveyed dual roads already check the
    // neighbouring tile for pavers crossing its edge.
    const onRoad = (t: number, verge: boolean) =>
      spans.some(({ axis: a, length, width }) => {
        if (width || parallel(a, p) < 0.98) return false;
        const q = t ? { ...p, x: p.x + t * p.s, z: p.z + t * p.c } : p;
        const d = Math.abs(cross(a, q));
        return (d < 1.8 || (verge && Math.abs(d - 8.45) < 1.3)) && Math.abs(along(a, q)) < length / 2;
      });
    if (
      !orphan &&
      (paint
        ? !supported.has(p)
        : /^roads\.(kerb|seg)\./.test(g.recipeId) ||
          (!onRoad(0, false) &&
            !(integrated && path && onRoad(0, true) && onRoad(-4, true) && onRoad(4, true))))
    )
      continue;
    const indices = remove.get(g) ?? new Set<number>();
    indices.add(i);
    remove.set(g, indices);
  }
  const layers = chunk.layers.map((layer) => {
    let removed = 0;
    const groups = layer.groups.flatMap((g) => {
      const skip = remove.get(g);
      if (!skip) return [g];
      removed += skip.size;
      const count = g.count - skip.size;
      if (!count) return [];
      const matrices = new Float32Array(count * 16),
        colors = new Float32Array(count * 3);
      const sources = g.sources ? new Uint32Array(count) : undefined;
      for (let i = 0, j = 0; i < g.count; i++)
        if (!skip.has(i)) {
          matrices.set(g.matrices.subarray(i * 16, i * 16 + 16), j * 16);
          colors.set(g.colors.subarray(i * 3, i * 3 + 3), j * 3);
          if (sources) sources[j] = g.sources![i];
          j++;
        }
      return [{ ...g, count, matrices, colors, sources }];
    });
    return removed ? { ...layer, groups, totalInstances: layer.totalInstances - removed } : layer;
  });
  return {
    spans,
    visual: {
      ...chunk,
      layers,
      totalPlacements: layers.reduce((n, l) => n + l.totalInstances, 0),
    },
  };
}
