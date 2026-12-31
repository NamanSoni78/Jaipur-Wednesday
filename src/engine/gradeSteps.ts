import * as T from "three";
import type { Backing } from "./masonry";

type Grade = (x: number, z: number) => number;
type Point = { x: number; z: number };
export type Apron = Point & {
  c: number;
  s: number;
  half: number;
  front: number;
  last: number;
  top: number;
  rise: number;
  run: number;
  caps: Backing[];
  minX: number;
  maxX: number;
  minZ: number;
  maxZ: number;
};
const rear = -0.169,
  sideFade = 0.44,
  backFade = 0.25,
  frontFade = 0.62;
const top = (b: Backing) => b.y + b.h * 0.5;
const across = (a: Apron, p: Point) => (p.x - a.x) * a.c - (p.z - a.z) * a.s;
const along = (a: Apron, p: Point) => (p.x - a.x) * a.s + (p.z - a.z) * a.c;
function at(a: Apron, grade: Grade, u: number, v: number) {
  return grade(a.x + a.c * u + a.s * v, a.z - a.s * u + a.c * v);
}

// These are the actual sandstone cap positions after lot and threshold
// fitting. Do not infer a second flight from the undisturbed DEM.
export function stepAprons(terraces: Iterable<Backing[]>) {
  const list: Apron[] = [];
  for (const kit of terraces) {
    const caps = kit.filter((b) => b.finish === "step" && b.palette === 1);
    if (!caps.length) continue;
    const first = caps[0],
      last = caps[caps.length - 1],
      { c, s } = first;
    const run = first.d - 0.178;
    const x = first.x - s * (run - 0.16) * 0.5,
      z = first.z - c * (run - 0.16) * 0.5;
    const half = last.w * 0.5 + 0.024,
      front = run * caps.length + 0.009;
    const rise = caps.length > 1 ? (top(first) - top(last)) / (caps.length - 1) : 0;
    if (!(run > 0.2 && run < 0.34 && rise >= 0 && rise <= 0.171 && Math.abs(Math.hypot(c, s) - 1) < 0.0001))
      continue;
    const dx = Math.abs(c) * (half + sideFade) + Math.abs(s) * (front + frontFade);
    const dz = Math.abs(s) * (half + sideFade) + Math.abs(c) * (front + frontFade);
    const a = {
      x,
      z,
      c,
      s,
      half,
      run,
      rise,
      front,
      top: top(first),
      last: top(last),
      caps,
      minX: x - dx,
      maxX: x + dx,
      minZ: z - dz,
      maxZ: z + dz,
    };
    if (
      caps.some(
        (b, i) =>
          Math.abs(across(a, b)) > 0.004 ||
          Math.abs(along(a, b) - ((i + 0.5) * run - (i ? 0 : 0.08))) > 0.004 ||
          Math.abs(b.c - c) + Math.abs(b.s - s) > 0.001 ||
          Math.abs(top(b) - a.top + i * rise) > 0.005,
      )
    )
      continue;
    list.push(a);
  }
  return list;
}

// A piecewise affine plane lies below each successive tread, including
// the 9 mm overhang. Allow 14 cm of exposed stone at the last nosing.
// The low side of the bank is never lifted to meet the stair.
export function stepBed(a: Apron, v: number) {
  const t = Math.max(0, v);
  const start = (a.caps.length - 1) * a.run;
  if (t < start) return a.top - 0.026 - (t * a.rise) / a.run;
  return a.last - 0.026 - 0.114 * Math.min(1, (t - start) / (a.front - start));
}
export function stepFloor(a: Apron, x: number, z: number) {
  const p = { x, z },
    u = across(a, p),
    v = along(a, p);
  if (Math.abs(u) > a.half || v < rear || v > a.front) return;
  for (const b of a.caps)
    if (Math.abs(u) <= b.w * 0.5 && Math.abs(v - along(a, b)) <= b.d * 0.5 + 0.0001) return top(b);
}

// Keep the cut out of sight behind a real stone cheek on the uphill side.
// This joins the existing masonry batch, with no extra mesh per entrance.
export function retainingEdges(aprons: Apron[], grade: Grade, walls: Backing[]) {
  for (const a of aprons)
    for (const sign of [-1, 1]) {
      // The caps flare out in 4 cm increments. Let their outer edge
      // disappear into a single cheek without a slit beside the top step.
      const inner = a.caps[0].w * 0.5 - 0.005,
        outer = a.half + 0.161;
      const width = outer - inner;
      const u = sign * (inner + outer) * 0.5;
      const ground = (v: number) => at(a, grade, sign * outer, v);
      if (
        !a.caps.some(
          (b) =>
            ground(along(a, b) + b.d / 2) > top(b) - 0.005 || ground(along(a, b) - b.d / 2) > top(b) - 0.005,
        )
      )
        continue;
      const back = rear + 0.01,
        front = a.front + 0.095;
      const sections = Math.abs(ground(front) - ground(back)) > 0.23 ? 2 : 1;
      for (let i = 0; i < sections; i++) {
        const va = back + ((front - back) * i) / sections,
          vb = back + ((front - back) * (i + 1)) / sections,
          mid = (va + vb) * 0.5;
        const line = {
          x: a.x + a.c * u + a.s * mid,
          z: a.z - a.s * u + a.c * mid,
          c: a.c,
          s: a.s,
          stone: true,
        };
        const floor = Math.min(ground(va), ground(vb), stepBed(a, vb)) - 0.15;
        const rim = Math.max(ground(va), ground(vb), ground(mid), stepBed(a, va)) + 0.061;
        walls.push(
          { ...line, w: width, d: vb - va, y: (floor + rim) / 2, h: rim - floor, finish: "pier", palette: 2 },
          {
            ...line,
            w: width + 0.049,
            d: vb - va + 0.004,
            y: rim + 0.033,
            h: 0.066,
            finish: "step",
            palette: 1,
          },
        );
      }
    }
}

type Vertex = Point & { y: number; data: number[]; id?: number };
type Polygon = Vertex[];
function mix(a: Vertex, b: Vertex, t: number): Vertex {
  return {
    x: a.x + (b.x - a.x) * t,
    y: a.y + (b.y - a.y) * t,
    z: a.z + (b.z - a.z) * t,
    data: a.data.map((v, k) => v + (b.data[k] - v) * t),
  };
}
// Split once and reuse the very same intersection in both polygons.
function split(p: Polygon, a: Apron, axis: (a: Apron, v: Vertex) => number, d: number): [Polygon, Polygon] {
  const left: Polygon = [],
    right: Polygon = [];
  let prev = p[p.length - 1],
    h = axis(a, prev) - d;
  for (const cur of p) {
    const k = axis(a, cur) - d;
    if ((h < 0 && k > 0) || (h > 0 && k < 0)) {
      const v = mix(prev, cur, h / (h - k));
      left.push(v);
      right.push(v);
    }
    if (k <= 0) left.push(cur);
    if (k >= 0) right.push(cur);
    prev = cur;
    h = k;
  }
  return [left, right];
}
type Bounds = { x: number; z: number; size: number };
function carve(face: Polygon, a: Apron, bounds: Bounds) {
  // First separate the untouched exterior, then split only the patch
  // along the edges of the flight. Cutting without these internal edges
  // lets a long DEM triangle pass straight back through a tread.
  const out: Polygon[] = [];
  let p = face;
  for (const [axis, cut, inner] of [
    [across, -a.half - sideFade, 1],
    [across, a.half + sideFade, 0],
    [along, rear - backFade, 1],
    [along, a.front + frontFade, 0],
  ] as const) {
    const halves = split(p, a, axis, cut);
    p = halves[inner];
    if (p.length < 3) return [face];
    if (halves[1 - inner].length >= 3) out.push(halves[1 - inner]);
  }
  let grid = [p];
  const last = (a.caps.length - 1) * a.run;
  for (const [axis, cut] of [
    [across, -a.half],
    [across, a.half],
    [along, rear],
    [along, 0],
    [along, last],
    [along, a.front],
  ] as const) {
    grid = grid.flatMap((poly) => split(poly, a, axis, cut).filter((q) => q.length >= 3));
  }
  // The minimum of two planes has a crease. Interpolating between
  // opposite outer corners instead can cut a hole half a metre deep
  // below the lowest tread. Split through the skirt as well so both
  // sides share the same vertex at that crease.
  const contour = (a: Apron, v: Vertex) => v.y - stepBed(a, along(a, v));
  grid = grid.flatMap((poly) => split(poly, a, contour, 0).filter((q) => q.length >= 3));
  let changed = false;
  const unique = new Set(grid.flat());
  for (const point of unique) {
    const u = Math.abs(across(a, point)),
      v = along(a, point);
    // Never modify the height of a shared tile border. An apron that
    // just grazes it feathers back into the original boundary triangles.
    const x = point.x - bounds.x,
      z = point.z - bounds.z;
    const blend = Math.min(
      1,
      1 + (a.half - u) / sideFade,
      1 + (v - rear) / backFade,
      1 + (a.front - v) / frontFade,
      Math.min(x, z, bounds.size - x, bounds.size - z) / 0.14,
    );
    const bed = stepBed(a, v);
    if (blend < 1e-6 || point.y <= bed) continue;
    point.y += blend * (bed - point.y);
    point.id = undefined;
    changed = true;
  }
  return changed ? out.concat(grid) : [face];
}

// A near tile is a 50 x 50 grid with four private vertices per cell.
// Keep all untouched triangles and interpolate the worker's normal,
// land-use colour and UVs exactly for vertices on the new cuts.
export function gradeSteps(g: T.BufferGeometry, aprons: Apron[], bounds: Bounds) {
  if (!aprons.length || !g.index) return;
  const pos = g.attributes.position,
    ids = g.index.array;
  const attrs = Object.entries(g.attributes).filter(([name]) => name !== "position");
  if (
    !pos ||
    Object.values(g.attributes).some(
      (v) => !(v instanceof T.BufferAttribute) || !(v.array instanceof Float32Array) || v.count !== pos.count,
    )
  )
    return;
  const cuts = new Map<number, Apron[]>();
  // Only visit grid cells touched by the cut. The slower path handles
  // arbitrary indexed meshes, including the small fixtures in the tests.
  if (ids.length === 15000 && pos.count === 10000 && bounds.size === 400) {
    for (const a of aprons) {
      const startX = Math.max(0, Math.floor((a.minX - bounds.x) / 8));
      const startZ = Math.max(0, Math.floor((a.minZ - bounds.z) / 8));
      for (let z = startZ; z < 50 && z * 8 <= a.maxZ - bounds.z; z++)
        for (let x = startX; x < 50 && x * 8 <= a.maxX - bounds.x; x++) {
          const i = (z * 50 + x) * 6;
          const list = cuts.get(i) ?? [];
          list.push(a);
          cuts.set(i, list);
          cuts.set(i + 3, list);
        }
    }
  } else for (let i = 0; i < ids.length; i += 3) cuts.set(i, aprons);
  const index: number[] = [],
    added: Vertex[] = [];
  const read = (id: number): Vertex => ({
    id,
    x: pos.getX(id),
    y: pos.getY(id),
    z: pos.getZ(id),
    data: attrs.flatMap(([, a]) => Array.from(a.array.slice(id * a.itemSize, (id + 1) * a.itemSize))),
  });
  const write = (p: Vertex) => {
    if (p.id === undefined) {
      p.id = pos.count + added.length;
      added.push(p);
    }
    return p.id;
  };
  let copied = 0;
  for (const i of [...cuts.keys()].sort((a, b) => a - b)) {
    const face = [read(ids[i]), read(ids[i + 1]), read(ids[i + 2])];
    let pieces = [face];
    for (const a of cuts.get(i)!) pieces = pieces.flatMap((poly) => carve(poly, a, bounds));
    if (pieces.length === 1 && pieces[0] === face) continue;
    for (; copied < i; copied++) index.push(ids[copied]);
    copied = i + 3;
    for (const poly of pieces)
      for (let j = 1; j + 1 < poly.length; j++) {
        const a = poly[0],
          b = poly[j],
          c = poly[j + 1];
        if (Math.abs((b.z - a.z) * (c.x - a.x) - (c.z - a.z) * (b.x - a.x)) < 1e-8) continue;
        index.push(write(a), write(b), write(c));
      }
  }
  if (!copied) return;
  for (; copied < ids.length; copied++) index.push(ids[copied]);
  const result = new T.BufferGeometry();
  const put = (name: string, input: Float32Array, n: number, extra: (p: Vertex) => number[]) => {
    const dst = new Float32Array(input.length + added.length * n);
    dst.set(input);
    for (const [i, v] of added.entries()) dst.set(extra(v), input.length + i * n);
    result.setAttribute(name, new T.BufferAttribute(dst, n));
  };
  put("position", pos.array as Float32Array, 3, (v) => [v.x, v.y, v.z]);
  let offset = 0;
  for (const [name, attr] of attrs) {
    put(name, attr.array as Float32Array, attr.itemSize, (v) => v.data.slice(offset, offset + attr.itemSize));
    offset += attr.itemSize;
  }
  result.setIndex(index);
  result.computeBoundingSphere();
  return result;
}
