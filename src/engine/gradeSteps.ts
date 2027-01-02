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
  return patchGround(g, aprons, bounds, carve);
}
function patchGround<A extends Pick<Apron, "minX" | "maxX" | "minZ" | "maxZ">>(
  g: T.BufferGeometry,
  aprons: A[],
  bounds: Bounds,
  shape: (face: Polygon, a: A, bounds: Bounds) => Polygon[],
) {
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
  const cuts = new Map<number, A[]>();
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
    for (const a of cuts.get(i)!) pieces = pieces.flatMap((poly) => shape(poly, a, bounds));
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

// Only for the surveyed narrow access lanes. At a bend use the closest
// station on either leg. A wide lip seats the adjoining parking and street
// furniture before the cut or fill joins the hillside.
type Course = {
  levels?: [number, number, number];
  x: number;
  z: number;
  dx: number;
  dz: number;
  inv: number;
  minX: number;
  minZ: number;
  maxX: number;
  maxZ: number;
};
function station(courses: Course[], x: number, z: number) {
  let surface: number | undefined;
  let near = Infinity,
    cx = x,
    cz = z;
  for (const p of courses) {
    const t = Math.max(0, Math.min(1, ((x - p.x) * p.dx + (z - p.z) * p.dz) * p.inv));
    const px = p.x + t * p.dx,
      pz = p.z + t * p.dz;
    const d = (x - px) ** 2 + (z - pz) ** 2;
    if (d < near) {
      near = d;
      surface =
        p.levels && (p.levels[0] + (p.levels[1] - p.levels[0]) * t + 4 * p.levels[2] * t * (1 - t)) * 0.01;
      cx = px;
      cz = pz;
    }
  }
  return { cx, cz, d: Math.sqrt(near), surface };
}
export type BenchPlan = { rows: number[]; guards: number[][]; levels?: number[] };
export function gradeAccess(
  g: T.BufferGeometry,
  rows: readonly number[],
  bounds: Bounds,
  grade: Grade,
  guards: readonly number[][] = [],
  levels?: readonly number[],
) {
  const courses: Course[] = [];
  for (let i = 0; i < rows.length; i += 5) {
    const x = bounds.x + rows[i] * 0.1,
      z = bounds.z + rows[i + 1] * 0.1;
    const endX = bounds.x + rows[i + 2] * 0.1,
      endZ = bounds.z + rows[i + 3] * 0.1;
    const dx = endX - x,
      dz = endZ - z;
    if (dx * dx + dz * dz < 1) continue;
    const k = (i / 5) * 3;
    const width = rows[i + 4];
    if (levels) {
      if (width < 31 || width > 50 || !Number.isFinite(levels[k] + levels[k + 1] + levels[k + 2])) continue;
    } else if (width !== 35) continue;
    courses.push({
      levels: levels && [levels[k], levels[k + 1], levels[k + 2]],
      x,
      z,
      dx,
      dz,
      inv: 1 / (dx * dx + dz * dz),
      minX: Math.min(x, endX) - 8.7,
      minZ: Math.min(z, endZ) - 8.7,
      maxX: Math.max(x, endX) + 8.7,
      maxZ: Math.max(z, endZ) + 8.7,
    });
  }
  if (!courses.length) return;
  // Split by edge, never by face centre. Neighbours make the same
  // decision at a shared edge even across two independently stored cells.
  const refine = (a: Vertex, b: Vertex, c: Vertex, out: Polygon[]) => {
    const points = [a, b, c];
    let longest = 0,
      edge = -1;
    for (let k = 0; k < 3; k++) {
      const u = points[k],
        v = points[(k + 1) % 3];
      const d2 = (u.x - v.x) ** 2 + (u.z - v.z) ** 2;
      if (d2 <= Math.max(longest, levels ? 0.26 : 4.01)) continue;
      const mx = (u.x + v.x) * 0.5,
        mz = (u.z + v.z) * 0.5;
      const m = station(courses, mx, mz);
      // Near a protected foundation use a finer transition strip.
      // Keep the rest of the road on the two-metre grid.
      const fine =
        levels &&
        m.d < 4.6 &&
        d2 <= 8.01 &&
        guards.some(([x, z, c, s, w, h]) => {
          const dx = mx - x,
            dz = mz - z;
          return Math.abs(dx * c - dz * s) < w + 3.35 && Math.abs(dx * s + dz * c) < h + 3.35;
        });
      if (!fine && d2 <= 4.01) continue;
      if (m.d > 8.6 + 0.5 * Math.sqrt(d2)) continue;
      if (!fine && d2 < 8.01 && m.d < 3.6) continue;
      longest = d2;
      edge = k;
    }
    if (edge < 0) {
      out.push(points);
      return;
    }
    const u = points[edge],
      v = points[(edge + 1) % 3],
      w = points[(edge + 2) % 3];
    const mid = mix(u, v, 0.5);
    refine(u, mid, w, out);
    refine(mid, v, w, out);
  };
  let normalOffset = 0;
  for (const [name, attribute] of Object.entries(g.attributes)) {
    if (name === "normal") break;
    if (name !== "position") normalOffset += attribute.itemSize;
  }
  const cut = (face: Polygon) => {
    const out: Polygon[] = [];
    refine(face[0], face[1], face[2], out);
    const points = new Set(out.flat());
    let changed = false;
    for (const v of points) {
      const { cx, cz, d, surface } = station(courses, v.x, v.z);
      if (d >= 8.6) continue;
      const x = v.x - bounds.x,
        z = v.z - bounds.z;
      let u = Math.min(1, (8.6 - d) / 2, Math.min(x, z, bounds.size - x, bounds.size - z) / 3);
      // A foundation can be beside the curb without cutting the lane.
      // Preserve a whole mesh edge around it, then grade the verge.
      for (const [ox, oz, c, s, w, h] of guards) {
        const dx = v.x - ox,
          dz = v.z - oz;
        const edge = Math.max(Math.abs(dx * c - dz * s) - w, Math.abs(dx * s + dz * c) - h);
        u = Math.min(u, levels && d < 3.5 ? (edge - 0.72) / 1.18 : (edge - 2) / 2);
      }
      if (u <= 0) continue;
      const fade = u * u * (3 - 2 * u);
      // Clamped endpoint elevations avoid cutting a new crest at
      // every mesh triangle on a rolling street.
      v.y += ((surface ?? grade(cx, cz)) - 0.018 * d - v.y) * fade;
      v.id = undefined;
      if (g.attributes.normal) {
        const j = normalOffset;
        v.data[j] *= 1 - fade;
        v.data[j + 1] += (1 - v.data[j + 1]) * fade;
        v.data[j + 2] *= 1 - fade;
      }
      changed = true;
    }
    return changed ? out : [face];
  };
  // Refine the union only once per original triangle.
  const region = {
    minX: Math.min(...courses.map((r) => r.minX)),
    maxX: Math.max(...courses.map((r) => r.maxX)),
    minZ: Math.min(...courses.map((r) => r.minZ)),
    maxZ: Math.max(...courses.map((r) => r.maxZ)),
  };
  const geometry = patchGround(g, [region], bounds, cut);
  if (!geometry) return;
  // Use the actual triangulated surface for the free camera at the shoulder,
  // including interpolation around bends. Retain only affected cell indices.
  const cells = new Map<number, number[]>(),
    pos = geometry.attributes.position,
    index = geometry.index!.array;
  const cell = (x: number, z: number) => Math.floor((x - bounds.x) / 8) + 50 * Math.floor((z - bounds.z) / 8);
  for (let k = 0; k < index.length; k += 3) {
    const i = index[k],
      j = index[k + 1],
      l = index[k + 2];
    if (Math.max(i, j, l) < g.attributes.position.count) continue;
    const x = (pos.getX(i) + pos.getX(j) + pos.getX(l)) / 3,
      z = (pos.getZ(i) + pos.getZ(j) + pos.getZ(l)) / 3;
    const id = cell(x, z),
      list = cells.get(id) ?? [];
    list.push(k);
    cells.set(id, list);
  }
  if (levels && geometry.attributes.normal) {
    // The DEM normals predate the cut. Each cell has private UVs, so
    // accumulate the new face slopes by position across shared edges
    // without welding any attributes. Only touch the inserted vertices.
    const normal = geometry.attributes.normal;
    const first = g.attributes.position.count;
    const sums = new Map<number, T.Vector3>();
    const a = new T.Vector3(),
      b = new T.Vector3(),
      c = new T.Vector3();
    // All split points lie on the half-metre lattice of an 8 m cell.
    const key = (id: number) => (pos.getX(id) - bounds.x) * 2048 + pos.getZ(id) - bounds.z;
    for (const list of cells.values())
      for (const k of list) {
        a.fromBufferAttribute(pos, index[k]);
        b.fromBufferAttribute(pos, index[k + 1]).sub(a);
        c.fromBufferAttribute(pos, index[k + 2]).sub(a);
        b.cross(c);
        if (b.y < 0) b.negate();
        for (let j = k; j < k + 3; j++) {
          const id = index[j];
          if (id < first) continue;
          const point = key(id);
          const n = sums.get(point);
          if (n) n.add(b);
          else sums.set(point, b.clone());
        }
      }
    for (let id = first; id < pos.count; id++) {
      const n = sums.get(key(id));
      if (!n || n.y <= 0) continue;
      const x = pos.getX(id),
        z = pos.getZ(id);
      const d = station(courses, x, z).d;
      // Preserve the uncut tile border and taper at the outer edge.
      const fade = Math.min(
        1,
        (8.6 - d) / 2,
        (x - bounds.x) / 3,
        (z - bounds.z) / 3,
        (bounds.x + bounds.size - x) / 3,
        (bounds.z + bounds.size - z) / 3,
      );
      if (fade <= 0) continue;
      a.fromBufferAttribute(normal, id)
        .lerp(b.copy(n).normalize(), fade * fade * (3 - 2 * fade))
        .normalize();
      normal.setXYZ(id, a.x, a.y, a.z);
    }
  }
  function floor(x: number, z: number) {
    const list = cells.get(cell(x, z));
    if (!list) return;
    for (const k of list) {
      const a = index[k],
        b = index[k + 1],
        c = index[k + 2];
      const ax = pos.getX(a),
        az = pos.getZ(a),
        bx = pos.getX(b) - ax,
        bz = pos.getZ(b) - az,
        cx = pos.getX(c) - ax,
        cz = pos.getZ(c) - az;
      const det = bx * cz - bz * cx;
      const u = ((x - ax) * cz - (z - az) * cx) / det,
        v = ((z - az) * bx - (x - ax) * bz) / det;
      if (Math.min(u, v, 1 - u - v) >= -1e-6)
        return pos.getY(a) * (1 - u - v) + pos.getY(b) * u + pos.getY(c) * v;
    }
  }
  return { geometry, floor };
}
