import type { BakedChunkResult, BakedRecipeGroup } from "./part2Worker";
import type { RenderRecipe } from "./packedCity";
import type { Backing } from "../../engine/masonry";

type Part = {
  g: BakedRecipeGroup;
  k: number;
  x: number;
  y: number;
  z: number;
  c: number;
  s: number;
  w: number;
  h: number;
  d: number;
  u: number;
  v: number;
  lift?: number;
};
const clamp = (x: number, lo: number, hi: number) => Math.max(lo, Math.min(x, hi));
const median = (xs: number[]) => {
  const s = xs.slice().sort((a, b) => a - b);
  const m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) * 0.5;
};
const isPanel = (p: Part) => p.g.recipeId.startsWith("walls_gates.wall.");
const isPost = (p: Part) => p.g.recipeId.startsWith("walls_gates.pillar.");
const isDoor = (p: Part) => p.g.recipeId.startsWith("doors.");
const isRoof = (p: Part) => p.g.recipeId.startsWith("theme.roof.");

// These kits use freestanding garden-wall recipes as stacked storeys.
// Reconstruct only from surviving pieces of one source in one decoded tile.
// A wall run without returns gets a shallow backing, never a guessed lot.
export function fitTerraces(
  chunk: BakedChunkResult,
  recipes: ReadonlyMap<string, RenderRecipe>,
  grade: (x: number, z: number) => number,
) {
  if (chunk.terraces) throw Error("Terraces already fitted to decoded chunk");
  const kits = new Map<number, Part[]>(),
    excluded = new Set<number>();
  const stats = { shells: 0, strips: 0, doors: 0, roofs: 0, fixtures: 0, mounted: 0, boxes: 0 };
  if (!chunk.layers.some((layer) => layer.groups.some((g) => g.recipeId.startsWith("walls_gates.pillar."))))
    return stats;
  const moved = new Map<BakedRecipeGroup, number>();
  for (const layer of chunk.layers)
    for (const g of layer.groups) {
      if (!g.sources) continue;
      const box = recipes.get(g.recipeId)?.bbox;
      const allowed = /^(walls_gates\.(wall|pillar)\.|doors\.|theme\.roof\.|rooftop\.)/.test(g.recipeId);
      const m = g.matrices;
      for (let i = 0; i < g.count; i++) {
        const id = g.sources[i];
        if (!id || id >= 0x80000000) continue;
        if (!allowed || !box) {
          excluded.add(id);
          continue;
        }
        const k = i * 16,
          sx = Math.hypot(m[k], m[k + 2]);
        if (!sx) {
          excluded.add(id);
          continue;
        }
        if (!kits.has(id)) kits.set(id, []);
        kits.get(id)!.push({
          g,
          k,
          x: m[k + 12],
          y: m[k + 13],
          z: m[k + 14],
          c: m[k] / sx,
          s: -m[k + 2] / sx,
          w: box[0] * sx,
          h: box[1] * m[k + 5],
          d: box[2] * Math.hypot(m[k + 8], m[k + 10]),
          u: 0,
          v: 0,
        });
      }
    }
  const completed = new Map<number, Backing[]>();
  // Retain only fitted panels for hanging untagged signs. A chunk with
  // no kits exits without building an attachment index.
  const mounts = new Map<number, Part[]>();
  const cell = (x: number, z: number) => Math.floor(x / 5) * 4096 + Math.floor(z / 5);
  for (const [id, parts] of kits) {
    if (excluded.has(id) || parts.length > 80) continue;
    const panels = parts.filter(isPanel),
      posts = parts.filter(isPost),
      doors = parts.filter(isDoor);
    if (!posts.length || panels.length < 1 || doors.length > 1 || (!doors.length && !parts.some(isRoof)))
      continue;
    const basis = panels[0],
      { c, s } = basis;
    for (const p of parts) {
      const dx = p.x - basis.x,
        dz = p.z - basis.z;
      p.u = dx * c - dz * s;
      p.v = dx * s + dz * c;
    }
    const structure = [...panels, ...posts];
    if (structure.some((p) => Math.max(Math.abs(p.c * c + p.s * s), Math.abs(p.c * s - p.s * c)) < 0.998))
      continue;
    let left = Infinity,
      right = -Infinity,
      back = Infinity,
      front = -Infinity;
    const floor = Math.min(...structure.map((p) => p.y));
    for (const p of structure) {
      const half = isPost(p) ? 0 : p.w / 2;
      const a = half * Math.abs(c * p.c + s * p.s),
        b = half * Math.abs(c * p.s - s * p.c);
      left = Math.min(left, p.u - a);
      right = Math.max(right, p.u + a);
      back = Math.min(back, p.v - b);
      front = Math.max(front, p.v + b);
    }
    const strip = front - back < 0.4;
    if (strip) back = front - 1.42;
    const w = right - left,
      d = front - back,
      midU = (left + right) / 2,
      midV = (back + front) / 2;
    if (w < 2.5 || d < 1.3 || w > 14 || d > 14 || w * d > 135) continue;
    // Reject internal partitions, offset wings and detached fence lines.
    if (
      panels.some((p) =>
        Math.abs(p.c * c + p.s * s) > 0.9
          ? Math.min(Math.abs(p.v - back), Math.abs(p.v - front)) > 0.36
          : Math.min(Math.abs(p.u - left), Math.abs(p.u - right)) > 0.36,
      )
    )
      continue;
    const world = (u: number, v: number) => ({ x: basis.x + u * c + v * s, z: basis.z - u * s + v * c });
    const centre = world(midU, midV);
    const cornerHeights = [left, right].flatMap((u) =>
      [back, front].map((v) => {
        const q = world(u, v);
        return grade(q.x, q.z);
      }),
    );
    // Sample perimeter mid-edges as well as corners so convex ridges or
    // concave gullies never expose an unsupported foundation or bury a roof.
    const edgeHeights = [
      world(midU, back),
      world(midU, front),
      world(left, midV),
      world(right, midV),
    ].map((q) => grade(q.x, q.z));
    const datum = grade(centre.x, centre.z);
    const allHeights = [...cornerHeights, ...edgeHeights, datum];
    const minH = Math.min(...allHeights);
    const maxH = Math.max(...allHeights);
    const relief = Math.max(...cornerHeights) - Math.min(...cornerHeights);
    const stacks: Part[][] = [];
    for (const p of structure) {
      const col = stacks.find((a) => Math.hypot(p.u - a[0].u, p.v - a[0].v) < 0.08);
      if (col) col.push(p);
      else stacks.push([p]);
    }
    for (const col of stacks) col.sort((a, b) => a.y - b.y);
    // Derive a robust consensus storey pitch from observed multi-panel stacks
    // before inferring courses on steep slopes or validating stack spacing.
    const spacings: number[] = [];
    for (const col of stacks) {
      if (!isPanel(col[0])) continue;
      for (let i = 1; i < col.length; i++) {
        const dy = col[i].y - col[i - 1].y;
        if (dy >= 1.4 && dy <= 3.0) spacings.push(dy);
      }
    }
    const pitch = spacings.length ? clamp(median(spacings), 1.85, 2.55) : 2.2;
    // On hills the placement pass draped each column separately. Infer
    // courses relative to local grade using the consensus pitch, including
    // missing bottom panels.
    const slope = Math.abs(datum - floor) > 1.75 || relief > 2.6 ||
      stacks.some(([p]) => p.y - floor > 1.75);
    const offsets = new Map<Part, number>();
    const partCourse = new Map<Part, number>();
    let levels = Math.max(...stacks.filter((a) => isPanel(a[0])).map((a) => a.length));
    if (slope) {
      if (strip || relief < 1.2 || relief > 7.5 || doors.length !== 1 || panels.length < 3 ||
          Math.abs(doors[0].y - grade(doors[0].x, doors[0].z)) > .9) continue;
      let valid = true;
      for (const col of stacks) {
        const first = col[0];
        const dy = first.y - grade(first.x, first.z);
        const offset = Math.max(0, Math.round(dy / pitch));
        if (Math.abs(dy - offset * pitch) > .94) valid = false;
        offsets.set(first, offset);
        if (isPanel(first)) levels = Math.max(levels, offset + col.length);
      }
      if (!valid || levels < 2) continue;
    }
    const course = (p: Part) => offsets.get(p) ?? 0;
    for (const col of stacks) {
      const baseCourse = course(col[0]);
      col.forEach((p, i) => partCourse.set(p, baseCourse + i));
    }
    if (
      !Number.isFinite(levels) || levels > 4 || levels < 1 ||
      stacks.some((a) => a.length + course(a[0]) > levels ||
          a.some((p, i) => p.h < 1.3 || p.h > 3.2 || (i > 0 && Math.abs(p.y - a[i - 1].y - pitch) > 0.8)))
    ) continue;

    // Pre-seat the entrance door against its exterior wall plane so floor
    // elevation is referenced to the actual seated threshold grade rather than
    // the lot centre or an unseated doorway offset.
    const seatDoor = (p: Part, refRise: number) => {
      const sides = [
        [0, 1],
        [0, -1],
        [1, 0],
        [-1, 0],
      ]
        .map(([a, b]) => {
          const cos = b * c - a * s,
            sin = b * s + a * c;
          const span = a ? d : w;
          const dist = Math.abs(a * (p.u - midU) + b * (p.v - midV) - (a ? w : d) / 2);
          return { a, b, cos, sin, span, score: dist + 1.3 * (1 - p.c * cos - p.s * sin) };
        })
        .filter((side) => side.span >= p.w * 0.8 + 0.12)
        .sort((a, b) => a.score - b.score);
      const side = sides[0];
      if (!side) return undefined;
      const { a, b, cos, sin, span } = side;
      const scale = Math.min(1, (span - 0.12) / p.w, (refRise - 0.07) / p.h);
      const room = (span - p.w * scale) / 2 - 0.05;
      const along = clamp(a ? p.v - midV : p.u - midU, -room, room);
      const backing = panels.find(
        (t) =>
          (slope ? (partCourse.get(t) ?? 0) === 0 : t.y - floor < 1.75) &&
          Math.abs(t.c * cos + t.s * sin) > 0.998 &&
          Math.abs(a * (t.u - midU) + b * (t.v - midV) - (a ? w : d) / 2) < 0.26 &&
          Math.abs((a ? t.v - midV : t.u - midU) - along) < t.w * 0.5,
      );
      const offset = backing ? backing.d / 2 + 0.018 : -0.045;
      const u = midU + (a ? a * (w / 2 + offset) : along);
      const v = midV + (b ? b * (d / 2 + offset) : along);
      const q = world(u, v);
      return { a, b, cos, sin, span, scale, u, v, threshold: grade(q.x, q.z) };
    };

    const refDoor = doors.length === 1 ? seatDoor(doors[0], slope ? 2.65 : 2.56) : undefined;
    // Compare door-referenced grade against a robust consensus of course-0
    // panel stacks; accessible entrances govern when a door is present, while
    // roof-only shells fall back to the consensus panel-stack ground level.
    const basePanels = panels.filter((p) => (partCourse.get(p) ?? 0) === 0);
    const stackGround = basePanels.length
      ? datum + clamp(median(basePanels.map((p) => p.y - grade(p.x, p.z))), -0.35, 0.35)
      : datum;
    const doorstep = (refDoor ? refDoor.threshold : stackGround) - 0.1;
    const base = slope
      ? clamp(maxH + 0.85 - levels * 2.88, doorstep, doorstep + 0.34)
      : clamp(maxH + 0.85 - levels * 2.88, doorstep, doorstep + 0.24);
    const panelTop = Math.max(...panels.map((p) => p.y + p.h));
    const rise = slope
      ? clamp((maxH + 1 - base) / levels, 2.56, 2.88)
      : clamp((Math.max(panelTop, maxH + 0.95) - base) / levels, 2.42, 2.88);
    if (slope && (base + levels * rise < maxH + 0.55 || base - minH > 6.8)) continue;
    const top = base + levels * rise;
    // Scale foundation embedment with footprint relief so steep downhill edges
    // stay anchored across triangulated mesh dips while flat lots stay lean.
    const embed = slope ? clamp(0.36 + relief * 0.08, 0.42, 0.78) : clamp(0.32 + relief * 0.04, 0.32, 0.44);
    const low = Math.min(base, minH) - embed;
    if (
      parts.some(
        (p) =>
          p.y < (slope ? grade(p.x, p.z) : Math.min(base, minH)) - 2 ||
          p.y > (slope ? grade(p.x, p.z) + levels * rise : Math.max(top, maxH + levels * rise)) + 2.5 ||
          Math.abs(p.u - midU) > w / 2 + 2 ||
          Math.abs(p.v - midV) > d / 2 + 2,
      )
    )
      continue;
    const boxes: Backing[] = [];
    const push = (y: number, width: number, height: number, depth: number, finish: Backing["finish"]) => {
      boxes.push({ ...centre, c, s, y, w: width, h: height, d: depth, stone: false, finish });
    };
    push((low + top) / 2, w - 0.11, top - low, d - 0.11, "core");
    push(top + 0.015, w + 0.48, 0.2, d + 0.48, "ledge");
    // Keep a small upstand on the rear edge. The front remains open
    // for the authored parapet or rooftop equipment.
    if (!strip && !parts.some((p) => p.g.recipeId.startsWith("rooftop.parapet."))) {
      const parapet = 0.32 + (id % 4) * 0.055;
      boxes.push({
        ...world(midU, back + 0.04),
        c,
        s,
        y: top + 0.1 + parapet / 2,
        w: w + 0.17,
        h: parapet,
        d: 0.22,
        stone: false,
        finish: "ledge",
      });
    }
    for (let i = 1; i < levels; i++) push(base + i * rise, w + 0.39, 0.13, d + 0.39, "ledge");
    function place(p: Part, u: number, v: number, y: number, sx = 1, sy = 1, sz = 1, cos = p.c, sin = p.s) {
      const m = p.g.matrices,
        k = p.k,
        { x, z } = world(u, v);
      const mx = Math.hypot(m[k], m[k + 2]) * sx,
        mz = Math.hypot(m[k + 8], m[k + 10]) * sz;
      m[k] = mx * cos;
      m[k + 2] = -mx * sin;
      m[k + 5] *= sy;
      m[k + 8] = mz * sin;
      m[k + 10] = mz * cos;
      m[k + 12] = x;
      m[k + 13] = y;
      m[k + 14] = z;
      const reach = Math.hypot(x - p.x, y - p.y, z - p.z) + Math.max(0, (sy - 1) * p.h);
      moved.set(p.g, Math.max(reach, moved.get(p.g) ?? 0));
    }
    for (const col of stacks) col.forEach((p, i) => place(p, p.u, p.v, base + (course(col[0]) + i) * rise, 1, rise / p.h));
    for (const p of panels) {
      p.lift = p.g.matrices[p.k + 13] - p.y;
      const key = cell(p.x, p.z);
      if (!mounts.has(key)) mounts.set(key, []);
      mounts.get(key)!.push(p);
    }
    for (const p of doors) {
      const seated = seatDoor(p, rise);
      if (!seated) continue;
      const { cos, sin, scale, u, v, threshold } = seated;
      const y = clamp(threshold - 0.015, base - 0.45, base + 0.18);
      place(p, u, v, y, scale, Math.min(scale, (base + rise - y - 0.07) / p.h), 1, cos, sin);
      stats.doors++;
    }
    for (const p of parts) {
      if (isPost(p) || isPanel(p) || isDoor(p)) continue;
      const a = Math.abs(c * p.c + s * p.s),
        b = Math.abs(c * p.s - s * p.c);
      const width = p.w * a + p.d * b,
        depth = p.w * b + p.d * a;
      const scale = Math.min(1, (w - 0.1) / width, (d - 0.1) / depth);
      const u = clamp(p.u, left + (width * scale) / 2, right - (width * scale) / 2);
      const v = clamp(p.v, back + (depth * scale) / 2, front - (depth * scale) / 2);
      if (isRoof(p)) {
        // Sloped swatches have a high edge 0.62 m above the pivot.
        place(p, u, v, top + 0.11 - 0.19 * scale, scale, scale, scale);
        stats.roofs++;
      } else {
        place(p, u, v, top + 0.105, scale, scale, scale);
        stats.fixtures++;
      }
    }
    completed.set(id, boxes);
    stats.boxes += boxes.length;
    if (strip) stats.strips++;
    else stats.shells++;
  }
  if (mounts.size)
    for (const layer of chunk.layers)
      for (const g of layer.groups) {
        const sign = g.recipeId.startsWith("signage.biz.");
        if (!sign && !/^(windows\.(arch|ac|bay)|stairs_balconies\.jharokhas)\./.test(g.recipeId)) continue;
        const box = recipes.get(g.recipeId)?.bbox;
        if (!box) continue;
        const m = g.matrices;
        for (let j = 0; j < g.count; j++) {
          if (g.sources?.[j]) continue;
          const k = j * 16,
            x = m[k + 12],
            z = m[k + 14],
            y = m[k + 13];
          const key = cell(x, z),
            sx = Math.hypot(m[k], m[k + 2]),
            sz = Math.hypot(m[k + 8], m[k + 10]);
          if (!sx || !sz) continue;
          let best = 1.05,
            target: Part | undefined,
            shift = 0;
          for (let i = -1; i <= 1; i++)
            for (let l = -1; l <= 1; l++) {
              for (const panel of mounts.get(key + i * 4096 + l) ?? []) {
                if ((panel.c * m[k] - panel.s * m[k + 2]) / sx < 0.993) continue;
                const pm = panel.g.matrices,
                  pk = panel.k;
                const height = pm[pk + 5] * recipes.get(panel.g.recipeId)!.bbox![1];
                const centre = y + (panel.lift ?? 0) + box[1] * m[k + 5] * 0.5;
                if (centre < pm[pk + 13] || centre > pm[pk + 13] + height) continue;
                const dx = x - panel.x,
                  dz = z - panel.z;
                const across = dx * panel.c - dz * panel.s;
                if (Math.abs(across) + sx * box[0] * 0.5 > panel.w * 0.5 + 0.08) continue;
                const gap = dx * panel.s + dz * panel.c - panel.d * 0.5;
                if (gap < 0.11 || gap >= best) continue;
                best = gap;
                target = panel;
                shift = gap - (sign ? -0.012 : box[2] * sz * 0.23);
              }
            }
          if (!target) continue;
          m[k + 13] += target.lift ?? 0;
          m[k + 12] -= target.s * shift;
          m[k + 14] -= target.c * shift;
          m[k] = target.c * sx;
          m[k + 2] = -target.s * sx;
          m[k + 8] = target.s * sz;
          m[k + 10] = target.c * sz;
          moved.set(g, Math.max(moved.get(g) ?? 0, Math.hypot(shift, target.lift ?? 0)));
          stats.mounted++;
        }
      }
  for (const layer of chunk.layers) {
    let extra = 0;
    for (const g of layer.groups) {
      const growth = moved.get(g) ?? 0;
      if (g.reach !== undefined) g.reach += growth;
      extra = Math.max(extra, growth);
    }
    layer.sphere[3] += extra;
  }
  if (completed.size) chunk.terraces = completed;
  return stats;
}
