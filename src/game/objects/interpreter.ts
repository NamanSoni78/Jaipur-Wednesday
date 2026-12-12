/**
 * interpreter.ts — the placeable-object runtime core (PART1-OBJECT-SPEC v1.0).
 *
 * Two halves:
 *   1. PURE evaluation core `evaluateGeometry()` — no THREE types, no DOM.
 *      Deterministic, worker-friendly (import it anywhere, including a
 *      Web Worker for Part-2 chunk streaming).
 *   2. THREE wrapper `buildThreeObject()` — BufferGeometry + shared cached
 *      MeshStandardMaterials + a shared LRU texture cache.
 *
 * The python QA gate (tools/objects/qa_objects.py) MIRRORS every rule below
 * (tri counts, AABB math, defaults). If you change a rule here, change it there.
 *
 * ---------------------------------------------------------------------------
 * OP REFERENCE (read by all 22 authoring agents — keep in sync with spec §3)
 * ---------------------------------------------------------------------------
 * All ops generate geometry in PART-LOCAL space (centered on the part origin),
 * then the part transform is applied: FIRST `rot` (degrees, Euler XYZ — the
 * three.js convention, i.e. the matrix product Rx·Ry·Rz applied to the vector),
 * THEN `pos` translation. `mirror:"x"` duplicates the FINAL transformed part
 * with x→−x (winding flipped, normal.x negated, UVs untouched) — author one
 * half of a symmetric object and mirror it. `mirror:"z"` does the same on z.
 * `uv:{scale:[su,sv],offset:[u0,v0]}` maps uv' = uv*scale + offset AFTER the
 * op's default mapping (scale [2,1] tiles the texture 2× horizontally).
 *
 * `pos` is the part's own CENTER (except `raw`, whose vertices are explicit
 * and where `pos` is IGNORED — per types.ts; `rot` still applies to raw).
 *
 * box    size:[w,h,d]            12 tris. 6 faces, each maps the full
 *                                texture 0..1 (u right, v up per face).
 * plane  size:[w,h]              2 tris. XY quad facing +Z, full 0..1 UV.
 * cyl    size:[rTop,rBottom,h]   seg*2 tris (sides) + seg per existing cap
 *                                (top cap only if rTop>0, bottom only if
 *                                rBottom>0; `capped` default true). Sides:
 *                                u wraps around (0..1), v = height 0..1
 *                                (bottom→top). Caps: planar circle UV
 *                                (u = x/2r+½, v = z/2r+½). `seg` default 12,
 *                                `smooth` default true (smooth radial side
 *                                normals; false = flat per-quad normals).
 * cone   size:[r,h]              seg tris (sides, apex at +h/2) + seg for the
 *                                base cap (`capped` default true). UV: u wraps
 *                                around, v = 0 at base, 1 at apex.
 * sphere size:[r]                2*seg*seg tris (full lat-long grid incl. the
 *                                degenerate pole quads — three.js does the
 *                                same; QA counts exactly 2*seg²). Equirect UV:
 *                                u = azimuth 0..1, v = polar angle 0 (north
 *                                pole, +Y) .. 1 (south pole).
 * lathe  profile:[[r,y],...]     (rows−1)*seg*2 tris. r≥0, y ascending.
 *                                u = around 0..1, v = arc length along the
 *                                profile, normalized 0..1 (bottom→top).
 *                                Normals come from the profile tangent
 *                                (central-difference at interior points).
 * extrude shape:[[x,y],...]      len*2 tris (side band) + 2*(len−2) cap tris
 *                                (fan triangulated from vertex 0 — keep
 *                                shapes convex-ish; sides are exact).
 *        depth                   Extruded along +Z from z=0 to z=depth.
 *                                Side UV: u = normalized perimeter position,
 *                                v = z/depth (stretched). Caps: planar UV of
 *                                the shape bbox. `bevel` (default false) adds
 *                                one inset ring top+bottom (inset = 5% of the
 *                                smaller shape-bbox side, bevel height = 20% of
 *                                depth) → 3 side bands → len*6 + 2*(len−2)
 *                                tris total.
 * tube   path:[[x,y,z],...]      (n−1)*seg*2 tris (n = path points). Sweeps a
 *        r, seg (default 4)      ring of radius r along the polyline. UV:
 *                                u = accumulated path length IN METERS (not
 *                                normalized — scale with `uv` if needed),
 *                                v = around the ring 0..1.
 * raw    positions/normals/      indices.length/3 tris. Arrays are flat
 *        uvs/indices             number arrays. `pos` ignored, `rot` applied.
 *                                uvs length must be 2/3 of positions length.
 *
 * Merged output: all parts sharing the same `mat` index are merged into ONE
 * entry (one draw call per material).
 */

import * as THREE from "three";
import {
  type MaterialSpec,
  type PartRecipe,
  type PlaceableRecipe,
} from "./types";

/* =========================================================================
 * 1. PURE EVALUATION CORE (no THREE below this line until the wrapper)
 * ========================================================================= */

export interface EvalPart {
  /** index into recipe.materials (all parts with this mat are merged here) */
  mat: number;
  positions: Float32Array;
  normals: Float32Array;
  uvs: Float32Array;
  indices: Uint32Array;
}

export interface EvalBounds {
  min: [number, number, number];
  max: [number, number, number];
}

export interface EvalResult {
  parts: EvalPart[];
  /** total triangles across all merged parts (mirrored duplicates included) */
  tris: number;
  bounds: EvalBounds;
}

/** Lod 0 = full, 1 = near, 2 = far. Missing lod arrays fall back upwards. */
export type Lod = 0 | 1 | 2;

/** Pick the parts array for a lod (missing lod1/lod2 degrade to lod0). */
export function lodParts(recipe: PlaceableRecipe, lod: Lod): PartRecipe[] {
  if (lod === 1 && recipe.lod1 && recipe.lod1.length > 0) return recipe.lod1;
  if (lod === 2) {
    if (recipe.lod2 && recipe.lod2.length > 0) return recipe.lod2;
    if (recipe.lod1 && recipe.lod1.length > 0) return recipe.lod1;
  }
  return recipe.parts;
}

/* ------------------------- small math helpers --------------------------- */

const DEG = Math.PI / 180;

/**
 * Rotation matrix for Euler XYZ in DEGREES — the three.js 'XYZ' convention:
 * v' = Rx·Ry·Rz·v (i.e. the Z rotation is applied to the vector first).
 * Row-major 3×3 (9 numbers). Mirrored exactly in tools/objects/_geom.py.
 */
function eulerXYZ(rx: number, ry: number, rz: number): number[] {
  const x = rx * DEG, y = ry * DEG, z = rz * DEG;
  const cosx = Math.cos(x), sinx = Math.sin(x);
  const cosy = Math.cos(y), siny = Math.sin(y);
  const cosz = Math.cos(z), sinz = Math.sin(z);
  return [
    cosy * cosz,
    -cosy * sinz,
    siny,
    sinx * siny * cosz + cosx * sinz,
    -sinx * siny * sinz + cosx * cosz,
    -sinx * cosy,
    -cosx * siny * cosz + sinx * sinz,
    cosx * siny * sinz + sinx * cosz,
    cosx * cosy,
  ];
}

function mat3Apply(m: number[], x: number, y: number, z: number, out: number[]): void {
  out[0] = m[0] * x + m[1] * y + m[2] * z;
  out[1] = m[3] * x + m[4] * y + m[5] * z;
  out[2] = m[6] * x + m[7] * y + m[8] * z;
}

function normalize3(v: number[]): void {
  const l = Math.hypot(v[0], v[1], v[2]);
  if (l > 1e-12) {
    v[0] /= l; v[1] /= l; v[2] /= l;
  }
}

/* ------------------------- part accumulator ----------------------------- */

interface PartAcc {
  mat: number;
  pos: number[];
  nrm: number[];
  uv: number[];
  idx: number[];
}

function newAcc(mat: number): PartAcc {
  return { mat, pos: [], nrm: [], uv: [], idx: [] };
}

/* ------------------------- op generators --------------------------------
 * Each generator pushes verts into `acc` in PART-LOCAL space (before rot/pos).
 * Vertices: [x,y,z] triples; normals likewise; uvs pairs; indices triplets.
 * All windings are CCW seen from OUTSIDE the surface (right-hand rule).
 * ---------------------------------------------------------------------- */

function genBox(p: PartRecipe, acc: PartAcc): void {
  const [w, h, d] = p.size ?? [1, 1, 1];
  const hw = w / 2, hh = h / 2, hd = d / 2;
  // 6 faces × 4 verts. Corner orders verified outward via cross products.
  const faces: Array<{ n: [number, number, number]; c: Array<[number, number, number]> }> = [
    { n: [1, 0, 0], c: [[hw, -hh, hd], [hw, -hh, -hd], [hw, hh, -hd], [hw, hh, hd]] }, // +X
    { n: [-1, 0, 0], c: [[-hw, -hh, -hd], [-hw, -hh, hd], [-hw, hh, hd], [-hw, hh, -hd]] }, // -X
    { n: [0, 1, 0], c: [[-hw, hh, hd], [hw, hh, hd], [hw, hh, -hd], [-hw, hh, -hd]] }, // +Y
    { n: [0, -1, 0], c: [[-hw, -hh, -hd], [hw, -hh, -hd], [hw, -hh, hd], [-hw, -hh, hd]] }, // -Y
    { n: [0, 0, 1], c: [[-hw, -hh, hd], [hw, -hh, hd], [hw, hh, hd], [-hw, hh, hd]] }, // +Z
    { n: [0, 0, -1], c: [[hw, -hh, -hd], [-hw, -hh, -hd], [-hw, hh, -hd], [hw, hh, -hd]] }, // -Z
  ];
  const faceUv: Array<[number, number]> = [[0, 0], [1, 0], [1, 1], [0, 1]];
  for (const f of faces) {
    const base = acc.pos.length / 3;
    for (let i = 0; i < 4; i++) {
      acc.pos.push(f.c[i][0], f.c[i][1], f.c[i][2]);
      acc.nrm.push(f.n[0], f.n[1], f.n[2]);
      acc.uv.push(faceUv[i][0], faceUv[i][1]);
    }
    acc.idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
  }
}

function genPlane(p: PartRecipe, acc: PartAcc): void {
  const [w, h] = p.size ?? [1, 1, 0];
  const hw = w / 2, hh = h / 2;
  const base = acc.pos.length / 3;
  acc.pos.push(-hw, -hh, 0, hw, -hh, 0, hw, hh, 0, -hw, hh, 0);
  acc.nrm.push(0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1);
  acc.uv.push(0, 0, 1, 0, 1, 1, 0, 1);
  acc.idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
}

/** Shared ring-vertex writer for cyl / cone / lathe / tube. */
function ringVert(acc: PartAcc, x: number, y: number, z: number, nx: number, ny: number, nz: number, u: number, v: number): number {
  const vi = acc.pos.length / 3;
  acc.pos.push(x, y, z);
  acc.nrm.push(nx, ny, nz);
  acc.uv.push(u, v);
  return vi;
}

function genCyl(p: PartRecipe, acc: PartAcc): void {
  const [rT, rB, h] = p.size ?? [0.5, 0.5, 1];
  const seg = Math.max(3, Math.round(p.seg ?? 12));
  const smooth = p.smooth !== false;
  const capped = p.capped !== false;
  const dr = rT - rB; // taper
  const y0 = -h / 2, y1 = h / 2;
  const sideN = (theta: number): [number, number, number] => {
    // Surface normal of the tapered side (exact for the cone limit too).
    const n = [h * Math.sin(theta), -dr, h * Math.cos(theta)];
    normalize3(n);
    return [n[0], n[1], n[2]];
  };
  if (smooth) {
    // rows: bottom (v=0, rB) then top (v=1, rT); cols 0..seg (seam duplicated)
    for (let row = 0; row < 2; row++) {
      const r = row === 0 ? rB : rT;
      const y = row === 0 ? y0 : y1;
      const v = row;
      for (let j = 0; j <= seg; j++) {
        const t = (2 * Math.PI * j) / seg;
        const [nx, ny, nz] = sideN(t);
        ringVert(acc, r * Math.sin(t), y, r * Math.cos(t), nx, ny, nz, j / seg, v);
      }
    }
    for (let j = 0; j < seg; j++) {
      const a = j; // bottom row starts at 0
      const b = j + 1;
      const c = seg + 1 + j + 1; // top row
      const d = seg + 1 + j;
      acc.idx.push(a, b, c, a, c, d);
    }
  } else {
    // flat shading: 4 dedicated verts per side quad (mid-angle normal)
    for (let j = 0; j < seg; j++) {
      const t0 = (2 * Math.PI * j) / seg;
      const t1 = (2 * Math.PI * (j + 1)) / seg;
      const [nx, ny, nz] = sideN((t0 + t1) / 2);
      const u0 = j / seg, u1 = (j + 1) / seg;
      const a = ringVert(acc, rB * Math.sin(t0), y0, rB * Math.cos(t0), nx, ny, nz, u0, 0);
      const b = ringVert(acc, rB * Math.sin(t1), y0, rB * Math.cos(t1), nx, ny, nz, u1, 0);
      const c = ringVert(acc, rT * Math.sin(t1), y1, rT * Math.cos(t1), nx, ny, nz, u1, 1);
      const d = ringVert(acc, rT * Math.sin(t0), y1, rT * Math.cos(t0), nx, ny, nz, u0, 1);
      acc.idx.push(a, b, c, a, c, d);
    }
  }
  if (capped) {
    // top cap (normal +Y) — planar circle UV; bottom cap (normal −Y) reversed
    if (rT > 0) capRing(acc, rT, y1, +1, seg);
    if (rB > 0) capRing(acc, rB, y0, -1, seg);
  }
}

function capRing(acc: PartAcc, r: number, y: number, dir: 1 | -1, seg: number): void {
  const ci = acc.pos.length / 3;
  acc.pos.push(0, y, 0);
  acc.nrm.push(0, dir, 0);
  acc.uv.push(0.5, 0.5);
  for (let j = 0; j <= seg; j++) {
    const t = (2 * Math.PI * j) / seg;
    ringVert(acc, r * Math.sin(t), y, r * Math.cos(t), 0, dir, 0, 0.5 + 0.5 * Math.sin(t), 0.5 + 0.5 * Math.cos(t));
  }
  for (let j = 0; j < seg; j++) {
    const a = ci + 1 + j, b = ci + 1 + j + 1;
    if (dir > 0) acc.idx.push(ci, a, b);
    else acc.idx.push(ci, b, a);
  }
}

function genCone(p: PartRecipe, acc: PartAcc): void {
  const [r, h] = p.size ?? [0.5, 1];
  const seg = Math.max(3, Math.round(p.seg ?? 12));
  const capped = p.capped !== false;
  const yA = h / 2, yB = -h / 2;
  for (let j = 0; j < seg; j++) {
    const t0 = (2 * Math.PI * j) / seg;
    const t1 = (2 * Math.PI * (j + 1)) / seg;
    const tm = (t0 + t1) / 2;
    // slanted side normal (outward + slightly up toward the apex side)
    const n = (t: number): [number, number, number] => {
      const v = [h * Math.sin(t), r, h * Math.cos(t)];
      normalize3(v);
      return [v[0], v[1], v[2]];
    };
    const [nxa, nya, nza] = n(t0);
    const [nxm, nym, nzm] = n(tm);
    const A = ringVert(acc, 0, yA, 0, nxm, nym, nzm, (j + 0.5) / seg, 1);
    const B = ringVert(acc, r * Math.sin(t0), yB, r * Math.cos(t0), nxa, nya, nza, j / seg, 0);
    const C = ringVert(acc, r * Math.sin(t1), yB, r * Math.cos(t1), nxa, nya, nza, (j + 1) / seg, 0);
    acc.idx.push(A, B, C);
  }
  if (capped && r > 0) capRing(acc, r, yB, -1, seg);
}

function genSphere(p: PartRecipe, acc: PartAcc): void {
  const [r] = p.size ?? [0.5];
  const seg = Math.max(3, Math.round(p.seg ?? 12));
  // rows 0..seg (φ 0..π, north→south), cols 0..seg (θ 0..2π, seam duplicated)
  for (let i = 0; i <= seg; i++) {
    const phi = (Math.PI * i) / seg;
    const sp = Math.sin(phi), cp = Math.cos(phi);
    for (let j = 0; j <= seg; j++) {
      const t = (2 * Math.PI * j) / seg;
      const x = r * sp * Math.sin(t), y = r * cp, z = r * sp * Math.cos(t);
      ringVert(acc, x, y, z, x / r, y / r, z / r, j / seg, i / seg);
    }
  }
  const stride = seg + 1;
  for (let i = 0; i < seg; i++) {
    for (let j = 0; j < seg; j++) {
      const a = i * stride + j;
      const b = (i + 1) * stride + j;
      const c = (i + 1) * stride + j + 1;
      const d = i * stride + j + 1;
      acc.idx.push(a, b, c, a, c, d); // includes degenerate pole quads
    }
  }
}

function genLathe(p: PartRecipe, acc: PartAcc): void {
  const prof = p.profile ?? [];
  const seg = Math.max(3, Math.round(p.seg ?? 12));
  if (prof.length < 2) return;
  // arc length along the profile (normalized v)
  const arc: number[] = [0];
  let total = 0;
  for (let i = 1; i < prof.length; i++) {
    total += Math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]);
    arc.push(total);
  }
  // per-row normal from profile tangent (central difference), rotated around Y
  const rowN: Array<[number, number]> = [];
  for (let i = 0; i < prof.length; i++) {
    const a = prof[Math.max(0, i - 1)];
    const b = prof[Math.min(prof.length - 1, i + 1)];
    const dr = b[0] - a[0], dy = b[1] - a[1];
    let nx = dy, ny = -dr;
    const l = Math.hypot(nx, ny);
    if (l > 1e-12) { nx /= l; ny /= l; }
    rowN.push([nx, ny]);
  }
  for (let i = 0; i < prof.length; i++) {
    const [r, y] = prof[i];
    const [nx, ny] = rowN[i];
    const v = total > 0 ? arc[i] / total : 0;
    for (let j = 0; j <= seg; j++) {
      const t = (2 * Math.PI * j) / seg;
      ringVert(acc, r * Math.sin(t), y, r * Math.cos(t), nx * Math.sin(t), ny, nx * Math.cos(t), j / seg, v);
    }
  }
  const stride = seg + 1;
  for (let i = 0; i < prof.length - 1; i++) {
    for (let j = 0; j < seg; j++) {
      const a = i * stride + j;
      const b = i * stride + j + 1;
      const c = (i + 1) * stride + j + 1;
      const d = (i + 1) * stride + j;
      acc.idx.push(a, b, c, a, c, d);
    }
  }
}

function genExtrude(p: PartRecipe, acc: PartAcc): void {
  const shape = p.shape ?? [];
  const depth = p.depth ?? 0.1;
  const bevel = p.bevel === true;
  const n = shape.length;
  if (n < 3) return;
  // perimeter arc lengths for side u
  const perim: number[] = [0];
  let total = 0;
  for (let i = 0; i < n; i++) {
    const a = shape[i], b = shape[(i + 1) % n];
    total += Math.hypot(b[0] - a[0], b[1] - a[1]);
    perim.push(total);
  }
  // outer ring = shape; inner (cap) ring = inset toward centroid when bevelled
  let inner = shape;
  if (bevel) {
    let cx = 0, cy = 0;
    for (const s of shape) { cx += s[0]; cy += s[1]; }
    cx /= n; cy /= n;
    let maxDist = 1e-9;
    for (const s of shape) maxDist = Math.max(maxDist, Math.hypot(s[0] - cx, s[1] - cy));
    let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
    for (const s of shape) {
      minx = Math.min(minx, s[0]); maxx = Math.max(maxx, s[0]);
      miny = Math.min(miny, s[1]); maxy = Math.max(maxy, s[1]);
    }
    const inset = 0.05 * Math.min(maxx - minx, maxy - miny);
    const k = Math.min(0.9, inset / maxDist);
    inner = shape.map((s) => [s[0] + (cx - s[0]) * k, s[1] + (cy - s[1]) * k] as [number, number]);
  }
  // z bands: [z, ring, isCapRing?] — walls between consecutive bands
  const b = bevel ? Math.min(0.2 * depth, depth / 2) : 0;
  const bands: Array<{ z: number; ring: Array<[number, number]> }> = [];
  if (bevel) {
    bands.push({ z: 0, ring: inner });
    bands.push({ z: b, ring: shape });
    bands.push({ z: depth - b, ring: shape });
    bands.push({ z: depth, ring: inner });
  } else {
    bands.push({ z: 0, ring: shape });
    bands.push({ z: depth, ring: shape });
  }
  // side quads between consecutive bands (outward = (dy,−dx) for CCW shapes)
  for (let band = 0; band < bands.length - 1; band++) {
    const lo = bands[band], hi = bands[band + 1];
    for (let j = 0; j < n; j++) {
      const a2 = shape[(j + 1) % n];
      const d0 = [a2[0] - shape[j][0], a2[1] - shape[j][1]];
      let nx = d0[1], ny = -d0[0];
      const l = Math.hypot(nx, ny);
      if (l > 1e-12) { nx /= l; ny /= l; }
      const u0 = perim[j] / total, u1 = perim[j + 1] / total;
      const vLo = lo.z / depth, vHi = hi.z / depth;
      const jn = (j + 1) % n; // wrap the ring
      const A = ringVert(acc, hi.ring[j][0], hi.ring[j][1], hi.z, nx, ny, 0, u0, vHi);
      const B = ringVert(acc, lo.ring[j][0], lo.ring[j][1], lo.z, nx, ny, 0, u0, vLo);
      const C = ringVert(acc, lo.ring[jn][0], lo.ring[jn][1], lo.z, nx, ny, 0, u1, vLo);
      const D = ringVert(acc, hi.ring[jn][0], hi.ring[jn][1], hi.z, nx, ny, 0, u1, vHi);
      acc.idx.push(A, B, C, A, C, D);
    }
  }
  // caps (fan from vertex 0 — convex shapes only), planar bbox UV
  let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
  for (const s of inner) {
    minx = Math.min(minx, s[0]); maxx = Math.max(maxx, s[0]);
    miny = Math.min(miny, s[1]); maxy = Math.max(maxy, s[1]);
  }
  const sw = Math.max(1e-9, maxx - minx), sh = Math.max(1e-9, maxy - miny);
  const capFan = (z: number, dir: 1 | -1) => {
    const base = acc.pos.length / 3;
    for (let j = 0; j < n; j++) {
      ringVert(acc, inner[j][0], inner[j][1], z, 0, 0, dir, (inner[j][0] - minx) / sw, (inner[j][1] - miny) / sh);
    }
    for (let j = 1; j < n - 1; j++) {
      if (dir > 0) acc.idx.push(base, base + j, base + j + 1); // +Z front
      else acc.idx.push(base, base + j + 1, base + j); // −Z back
    }
  };
  capFan(0, -1);
  capFan(depth, +1);
}

function genTube(p: PartRecipe, acc: PartAcc): void {
  const path = p.path ?? [];
  const r = p.r ?? 0.02;
  const seg = Math.max(3, Math.round(p.seg ?? 4));
  const n = path.length;
  if (n < 2 || r <= 0) return;
  // per-point frame: tangent + stable normal/binormal (ref vector switching)
  const frames: Array<{ t: number[]; nrm: number[]; bin: number[] }> = [];
  for (let i = 0; i < n; i++) {
    const a = path[Math.max(0, i - 1)];
    const b = path[Math.min(n - 1, i + 1)];
    const t = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
    normalize3(t);
    const ref = Math.abs(t[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
    const nrm = [
      ref[1] * t[2] - ref[2] * t[1],
      ref[2] * t[0] - ref[0] * t[2],
      ref[0] * t[1] - ref[1] * t[0],
    ];
    normalize3(nrm);
    const bin = [
      t[1] * nrm[2] - t[2] * nrm[1],
      t[2] * nrm[0] - t[0] * nrm[2],
      t[0] * nrm[1] - t[1] * nrm[0],
    ];
    frames.push({ t, nrm, bin });
  }
  // rings; u = accumulated path length in METERS
  const u: number[] = [0];
  for (let i = 1; i < n; i++) {
    u.push(u[i - 1] + Math.hypot(
      path[i][0] - path[i - 1][0],
      path[i][1] - path[i - 1][1],
      path[i][2] - path[i - 1][2],
    ));
  }
  for (let i = 0; i < n; i++) {
    const f = frames[i];
    for (let k = 0; k <= seg; k++) {
      const psi = (2 * Math.PI * k) / seg;
      const cs = Math.cos(psi), sn = Math.sin(psi);
      const dx = f.nrm[0] * cs + f.bin[0] * sn;
      const dy = f.nrm[1] * cs + f.bin[1] * sn;
      const dz = f.nrm[2] * cs + f.bin[2] * sn;
      ringVert(acc, path[i][0] + r * dx, path[i][1] + r * dy, path[i][2] + r * dz, dx, dy, dz, u[i], k / seg);
    }
  }
  const stride = seg + 1;
  for (let i = 0; i < n - 1; i++) {
    for (let k = 0; k < seg; k++) {
      const a = i * stride + k;
      const b = i * stride + k + 1;
      const c = (i + 1) * stride + k + 1;
      const d = (i + 1) * stride + k;
      acc.idx.push(a, b, c, a, c, d);
    }
  }
}

function genRaw(p: PartRecipe, acc: PartAcc): void {
  const pos = p.positions ?? [];
  const nrm = p.normals ?? [];
  const uv = p.uvs ?? [];
  const idx = p.indices ?? [];
  const base = acc.pos.length / 3;
  const vc = Math.floor(pos.length / 3);
  for (let i = 0; i < vc; i++) {
    acc.pos.push(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]);
    if (nrm.length >= (i + 1) * 3) {
      acc.nrm.push(nrm[i * 3], nrm[i * 3 + 1], nrm[i * 3 + 2]);
    } else {
      acc.nrm.push(0, 1, 0); // fallback normal when not provided
    }
  }
  for (let i = 0; i < uv.length; i++) acc.uv.push(uv[i]);
  // pad uvs if missing (2 per vertex) so attributes stay aligned
  while (acc.uv.length < (acc.pos.length / 3) * 2) acc.uv.push(0, 0);
  for (let i = 0; i + 2 < idx.length; i += 3) {
    const a = idx[i], b = idx[i + 1], c = idx[i + 2];
    if (a >= 0 && a < vc && b >= 0 && b < vc && c >= 0 && c < vc) {
      acc.idx.push(base + a, base + b, base + c);
    }
  }
}

/* ------------------------- the pure evaluator --------------------------- */

/**
 * Evaluate a recipe into merged, LOD-selected, transformed geometry buffers.
 * Pure function: no THREE, no fetch, no globals — safe in a Web Worker.
 */
export function evaluateGeometry(recipe: PlaceableRecipe, lod: Lod = 0): EvalResult {
  const parts = lodParts(recipe, lod);
  const byMat = new Map<number, PartAcc>();
  const order: number[] = [];
  const tv = [0, 0, 0];

  for (const p of parts) {
    const matIdx = p.mat ?? 0;
    let acc = byMat.get(matIdx);
    if (!acc) {
      acc = newAcc(matIdx);
      byMat.set(matIdx, acc);
      order.push(matIdx);
    }
    // 1. generate op geometry in part-local space
    const local = newAcc(matIdx);
    switch (p.op) {
      case "box": genBox(p, local); break;
      case "plane": genPlane(p, local); break;
      case "cyl": genCyl(p, local); break;
      case "cone": genCone(p, local); break;
      case "sphere": genSphere(p, local); break;
      case "lathe": genLathe(p, local); break;
      case "extrude": genExtrude(p, local); break;
      case "tube": genTube(p, local); break;
      case "raw": genRaw(p, local); break;
      default:
        throw new Error(`interpreter: unknown op "${String((p as PartRecipe).op)}" in ${recipe.id}`);
    }
    // 2. transform: rot (Euler XYZ degrees) THEN pos translate
    const rot = p.rot ?? [0, 0, 0];
    const pos = p.op === "raw" ? [0, 0, 0] : (p.pos ?? [0, 0, 0]); // raw ignores pos (types.ts)
    const m = eulerXYZ(rot[0], rot[1], rot[2]);
    const applyUv = () => {
      const s = p.uv?.scale ?? [1, 1];
      const o = p.uv?.offset ?? [0, 0];
      for (let i = 0; i < local.uv.length; i += 2) {
        acc!.uv.push(local.uv[i] * s[0] + o[0], local.uv[i + 1] * s[1] + o[1]);
      }
    };
    {
      const base = acc.pos.length / 3;
      for (let i = 0; i < local.pos.length; i += 3) {
        mat3Apply(m, local.pos[i], local.pos[i + 1], local.pos[i + 2], tv);
        acc.pos.push(tv[0] + pos[0], tv[1] + pos[1], tv[2] + pos[2]);
        const n = [local.nrm[i], local.nrm[i + 1], local.nrm[i + 2]];
        mat3Apply(m, n[0], n[1], n[2], tv); // uniform scale ⇒ rotate normals the same
        acc.nrm.push(tv[0], tv[1], tv[2]);
      }
      applyUv();
      for (let i = 0; i < local.idx.length; i += 3) {
        acc.idx.push(
          base + local.idx[i],
          base + local.idx[i + 1],
          base + local.idx[i + 2],
        );
      }
    }
    if (p.mirror === "x" || p.mirror === "z") {
      // mirror across the OBJECT-space x=0 (or z=0) plane: the FINAL
      // transformed part (rot+pos applied) is duplicated with that axis
      // negated — so the translation is reflected too.
      const base = acc.pos.length / 3;
      const axis = p.mirror;
      for (let i = 0; i < local.pos.length; i += 3) {
        mat3Apply(m, local.pos[i], local.pos[i + 1], local.pos[i + 2], tv);
        const fx = tv[0] + pos[0], fy = tv[1] + pos[1], fz = tv[2] + pos[2];
        if (axis === "x") acc.pos.push(-fx, fy, fz);
        else acc.pos.push(fx, fy, -fz);
        const n = [local.nrm[i], local.nrm[i + 1], local.nrm[i + 2]];
        mat3Apply(m, n[0], n[1], n[2], tv);
        if (axis === "x") acc.nrm.push(-tv[0], tv[1], tv[2]);
        else acc.nrm.push(tv[0], tv[1], -tv[2]);
      }
      for (let i = 0; i < local.uv.length; i += 2) {
        const s = p.uv?.scale ?? [1, 1];
        const o = p.uv?.offset ?? [0, 0];
        acc.uv.push(local.uv[i] * s[0] + o[0], local.uv[i + 1] * s[1] + o[1]);
      }
      for (let i = 0; i < local.idx.length; i += 3) {
        const a = base + local.idx[i], b = base + local.idx[i + 1], c = base + local.idx[i + 2];
        acc.idx.push(a, c, b); // flip winding for the mirrored copy
      }
    }
  }

  // 3. merge to output arrays + overall bounds
  order.sort((a, b) => a - b);
  const out: EvalPart[] = [];
  let tris = 0;
  const bounds: EvalBounds = {
    min: [Infinity, Infinity, Infinity],
    max: [-Infinity, -Infinity, -Infinity],
  };
  for (const matIdx of order) {
    const a = byMat.get(matIdx)!;
    if (a.idx.length === 0) continue;
    for (let i = 0; i < a.pos.length; i += 3) {
      for (let k = 0; k < 3; k++) {
        const v = a.pos[i + k];
        if (v < bounds.min[k]) bounds.min[k] = v;
        if (v > bounds.max[k]) bounds.max[k] = v;
      }
    }
    tris += a.idx.length / 3;
    out.push({
      mat: matIdx,
      positions: Float32Array.from(a.pos),
      normals: Float32Array.from(a.nrm),
      uvs: Float32Array.from(a.uv),
      indices: Uint32Array.from(a.idx),
    });
  }
  if (out.length === 0) {
    bounds.min = [0, 0, 0];
    bounds.max = [0, 0, 0];
  }
  return { parts: out, tris, bounds };
}

/**
 * EXACT triangle count of one part recipe (mirrors tools/objects/_geom.py —
 * keep in sync). Includes mirror duplication. Used by QA budgets.
 */
export function partTriCount(p: PartRecipe): number {
  const seg = Math.max(3, Math.round(p.seg ?? 12));
  let t: number;
  switch (p.op) {
    case "box": t = 12; break;
    case "plane": t = 2; break;
    case "cyl": {
      const rT = p.size?.[0] ?? 0.5;
      const rB = p.size?.[1] ?? 0.5;
      let c = seg * 2;
      if (p.capped !== false) {
        if (rT > 0) c += seg;
        if (rB > 0) c += seg;
      }
      t = c;
      break;
    }
    case "cone": {
      const r = p.size?.[0] ?? 0.5;
      t = seg + (p.capped !== false && r > 0 ? seg : 0);
      break;
    }
    case "sphere": t = 2 * seg * seg; break;
    case "lathe": t = Math.max(0, (p.profile?.length ?? 0) - 1) * seg * 2; break;
    case "extrude": {
      const n = p.shape?.length ?? 0;
      const bands = p.bevel === true ? 3 : 1;
      t = n < 3 ? 0 : bands * n * 2 + 2 * (n - 2);
      break;
    }
    case "tube": t = Math.max(0, (p.path?.length ?? 0) - 1) * Math.max(3, Math.round(p.seg ?? 4)) * 2; break;
    case "raw": t = Math.floor((p.indices?.length ?? 0) / 3); break;
    default: t = 0;
  }
  return p.mirror ? t * 2 : t;
}

/* =========================================================================
 * 2. THREE WRAPPER — shared texture / material caches + buildThreeObject
 * ========================================================================= */

const TEX_BASE = "/assets/objects/tex";
export const TEXTURE_CACHE_MAX = 256;
const MATERIAL_CACHE_MAX = 1024;

const texLoader = new THREE.TextureLoader();
const texCache = new Map<string, THREE.Texture>(); // insertion-ordered LRU

/** LRU texture cache: /assets/objects/tex/{texId}.png, sRGB, repeat wrap. */
export function getSharedTexture(texId: string): THREE.Texture {
  const hit = texCache.get(texId);
  if (hit) {
    texCache.delete(texId);
    texCache.set(texId, hit); // refresh recency
    return hit;
  }
  const tex = texLoader.load(
    `${TEX_BASE}/${texId}.png`,
    (t) => {
      t.colorSpace = THREE.SRGBColorSpace;
      t.wrapS = THREE.RepeatWrapping;
      t.wrapT = THREE.RepeatWrapping;
      t.anisotropy = 4;
    },
    undefined,
    () => console.warn(`[objects] texture failed to load: ${texId}`),
  );
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  texCache.set(texId, tex);
  if (texCache.size > TEXTURE_CACHE_MAX) {
    const oldest = texCache.keys().next().value as string | undefined;
    if (oldest !== undefined) {
      const evicted = texCache.get(oldest);
      texCache.delete(oldest);
      evicted?.dispose();
    }
  }
  return tex;
}

export function textureCacheSize(): number {
  return texCache.size;
}

/* ---------------- W34: Part-2 Emissive Time-of-Day & Dusk Driver ---------------- */

export type EmissiveKind =
  | "street_sodium"
  | "street_led"
  | "shop_tube"
  | "signage"
  | "bazaar_festive"
  | "temple_deepam"
  | "interior"
  | "vehicle"
  | "generic";

interface EmissiveEntry {
  mat: THREE.MeshStandardMaterial;
  baseIntensity: number;
  baseColor: THREE.Color;
  kind: EmissiveKind;
  /** deterministic 0..1 stagger seed so signs & lamps ignite one by one at dusk */
  seed: number;
}

const emissiveRegistry: EmissiveEntry[] = [];
const SODIUM_COLD_COLOR = new THREE.Color(0xff4c14);
const SODIUM_WARM_COLOR = new THREE.Color(0xff8424);

function hashString01(s: string): number {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return ((h >>> 0) % 10000) / 10000;
}

/** Classify a recipe's emissive material for W34 dusk/night behavior. */
export function classifyEmissiveKind(recipe: PlaceableRecipe, spec: MaterialSpec): EmissiveKind {
  const id = recipe.id.toLowerCase();
  const cat = recipe.category.toLowerCase();
  if (
    id.includes("diya") ||
    id.includes("aarti") ||
    id.includes("deepam") ||
    id.includes("lights.wall.temple") ||
    (cat === "heritage" && id.includes("temple"))
  ) {
    return "temple_deepam";
  }
  if (id.includes("lights.post.sodium") || id.includes("lights.head.sox")) {
    return "street_sodium";
  }
  if (id.startsWith("lights.post.") || id.startsWith("lights.head.")) {
    // Heritage lanterns & warm posts share the warm-up curve; solar/highmast/cobra LEDs are instant
    if (id.includes("heritage") || id.includes("bowl")) return "street_sodium";
    return "street_led";
  }
  if (
    id.startsWith("lights.shop.tube") ||
    id.includes("strip.cool") ||
    id.includes("signbox.cool") ||
    id.startsWith("lights.shop.focus")
  ) {
    return "shop_tube";
  }
  if (
    cat === "signage" ||
    id.startsWith("lights.shop.neon") ||
    id.startsWith("lights.shop.signbox") ||
    id.startsWith("lights.shop.exit")
  ) {
    return "signage";
  }
  if (
    id.startsWith("lights.festive.") ||
    id.startsWith("lights.wall.doorstring") ||
    id.startsWith("lights.work.marquee")
  ) {
    return "bazaar_festive";
  }
  if (
    id.startsWith("lights.shop.") ||
    cat === "market" ||
    cat === "glass" ||
    cat === "interior_arch" ||
    cat === "decor" ||
    cat === "windows"
  ) {
    return "interior";
  }
  if (cat === "vehicles") return "vehicle";
  // Fallback: check emissive hex warmth
  if (spec.emissive && spec.emissive.toLowerCase() === "#ffaa44") return "street_sodium";
  return "generic";
}

function smoothstep01(edge0: number, edge1: number, x: number): number {
  const t = Math.max(0, Math.min(1, (x - edge0) / Math.max(1e-5, edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

/**
 * Compute day/dusk/night emissive factor and optional color shift for a given
 * EmissiveKind. Respects authored [1.5, 4.0] intensities at full night (factor=1.0).
 */
export function evaluateDuskEmissive(
  kind: EmissiveKind,
  seed: number,
  hours: number,
  elapsedS: number,
  baseColor: THREE.Color,
  outColor: THREE.Color,
): number {
  outColor.copy(baseColor);
  const h = ((hours % 24) + 24) % 24;

  // Map hours into dusk progress (17.5..20.0) and dawn fade (5.2..7.2)
  const isDawn = h >= 5.0 && h <= 8.0;
  const isDay = h > 8.0 && h < 17.2;

  // Daytime baseline: exterior streetlamps/signs off; interiors/vehicles/diyas subtle
  if (isDay) {
    switch (kind) {
      case "interior":
        return 0.22;
      case "temple_deepam":
        return 0.35;
      case "vehicle":
        return 0.28;
      default:
        return 0.02;
    }
  }

  // Dawn fade-out (05:15 -> 07:15, staggered by seed)
  if (isDawn) {
    const tOff = 5.45 + seed * 1.1;
    const f = 1 - smoothstep01(tOff - 0.15, tOff + 0.35, h);
    const floor = kind === "interior" ? 0.22 : kind === "temple_deepam" ? 0.35 : kind === "vehicle" ? 0.28 : 0.02;
    return floor + (1 - floor) * f;
  }

  // Dusk ignition window (17:20 -> 19:30) and full night (19:30 -> 05:00)
  // Normalize evening/night hour so 00:00..05:00 becomes 24..29
  const hn = h < 5.0 ? h + 24 : h;

  if (kind === "street_sodium") {
    // High-pressure sodium 2200K warm-up curve: staggered ignition 18:02..18:34,
    // warms over ~16 game minutes from dim red-amber (#ff4c14) -> orange -> full sodium.
    const tOn = 18.04 + seed * 0.52;
    if (hn < tOn) return 0.02;
    const warmP = smoothstep01(tOn, tOn + 0.28, hn);
    if (warmP < 0.55) {
      outColor.copy(SODIUM_COLD_COLOR).lerp(SODIUM_WARM_COLOR, warmP / 0.55);
    } else {
      outColor.copy(SODIUM_WARM_COLOR).lerp(baseColor, (warmP - 0.55) / 0.45);
    }
    return 0.18 + 0.82 * warmP;
  }

  if (kind === "street_led") {
    const tOn = 18.10 + seed * 0.45;
    if (hn < tOn) return 0.02;
    return 0.02 + 0.98 * smoothstep01(tOn, tOn + 0.08, hn);
  }

  if (kind === "signage" || kind === "shop_tube") {
    // Signboards & fluorescent tubes flicker on one by one between 17:48 and 18:52
    const tOn = 17.80 + seed * 1.02;
    const floor = kind === "shop_tube" ? 0.22 : 0.03;
    if (hn < tOn) return floor;
    const age = hn - tOn;
    if (age < 0.14) {
      // Ballast strike flicker: 2-3 quick pulses in real-time elapsedS while igniting
      const phase = elapsedS * (7.5 + seed * 5.0) + seed * 37.0;
      const pulse = Math.sin(phase) * Math.sin(phase * 2.3 + 1.1);
      const steady = smoothstep01(0, 0.14, age);
      const strike = pulse > -0.15 ? 0.92 : 0.24;
      return floor + (1 - floor) * (steady * 0.65 + strike * (1 - steady * 0.55));
    }
    return 1.0;
  }

  if (kind === "bazaar_festive") {
    const tOn = 17.95 + seed * 0.75;
    if (hn < tOn) return 0.02;
    const ramp = smoothstep01(tOn, tOn + 0.18, hn);
    // Subtle festive shimmer (±4%)
    const twinkle = 0.96 + 0.04 * Math.sin(elapsedS * (2.6 + seed * 2.2) + seed * 19.0);
    return (0.02 + 0.98 * ramp) * twinkle;
  }

  if (kind === "temple_deepam") {
    const tOn = 17.65 + seed * 0.45;
    const ramp = smoothstep01(tOn, tOn + 0.25, hn);
    // Organic oil-lamp flame breath (±8%)
    const flame =
      0.92 +
      0.05 * Math.sin(elapsedS * (4.3 + seed * 2.1) + seed * 13.7) +
      0.03 * Math.sin(elapsedS * (8.9 + seed * 3.4) + seed * 29.1);
    return (0.35 + 0.65 * ramp) * flame;
  }

  if (kind === "interior") {
    const tOn = 17.45 + seed * 0.75;
    const ramp = smoothstep01(tOn, tOn + 0.35, hn);
    return 0.22 + 0.78 * ramp;
  }

  if (kind === "vehicle") {
    const tOn = 18.0 + seed * 0.4;
    const ramp = smoothstep01(tOn, tOn + 0.2, hn);
    return 0.28 + 0.72 * ramp;
  }

  const ramp = smoothstep01(17.9, 18.8, hn);
  return 0.05 + 0.95 * ramp;
}

const _tmpEmColor = new THREE.Color();

/**
 * Update all registered Part-2 emissive materials for the current timeOfDay &
 * elapsed clock. Called by the main game engine (never by /objectlab, which
 * keeps authored intensities static for QA inspection).
 */
export function updateObjectEmissives(timeOfDay: number, elapsedS: number): void {
  for (let i = 0; i < emissiveRegistry.length; i++) {
    const e = emissiveRegistry[i];
    const factor = evaluateDuskEmissive(
      e.kind,
      e.seed,
      timeOfDay,
      elapsedS,
      e.baseColor,
      _tmpEmColor,
    );
    e.mat.emissive.copy(_tmpEmColor);
    e.mat.emissiveIntensity = e.baseIntensity * factor;
  }
}

/** Signature for material sharing: identical specs+variant share one material. */
function materialSignature(
  spec: MaterialSpec,
  colorOverride: string | undefined,
  emissiveKind?: EmissiveKind,
): string {
  return JSON.stringify([
    spec.tex ?? null,
    colorOverride ?? spec.color ?? "#ffffff",
    spec.roughness ?? 0.85,
    spec.metalness ?? 0,
    spec.emissive ?? null,
    spec.emissiveIntensity ?? 1,
    spec.transparent === true,
    spec.opacity ?? 1,
    spec.alphaTest ?? 0,
    spec.side ?? "front",
    spec.emissive ? emissiveKind ?? "generic" : null,
  ]);
}

/**
 * W32 GTA-6 Jaipur Material & AO Feel enhancer.
 * Injects world-space mineral micro-grain (eliminating flat untextured walls),
 * per-instance tonal micro-variation, Bible §4.1 plinth Aravalli dust +
 * ground-contact AO seam, and a sun-worn asphalt black-floor guard — zero
 * extra textures and zero extra draw calls (shared program cache key).
 */
function applyJaipurSurfaceShader(m: THREE.MeshStandardMaterial, untextured: boolean): void {
  const grainAmp = untextured ? "0.075" : "0.028";
  const cacheKey = untextured ? "w32-jaipur-matte-untex" : "w32-jaipur-matte-tex";
  m.customProgramCacheKey = () => cacheKey;
  m.onBeforeCompile = (shader) => {
    shader.vertexShader =
      `varying vec3 vW32WorldPos;
varying vec3 vW32LocalPos;
varying vec3 vW32WorldNormal;
varying float vW32InstSeed;
` +
      shader.vertexShader
        .replace(
          "#include <begin_vertex>",
          `#include <begin_vertex>
           vW32LocalPos = position;`,
        )
        .replace(
          "#include <worldpos_vertex>",
          `#include <worldpos_vertex>
           vec4 w32Wp = vec4(transformed, 1.0);
           vec3 w32Wn = objectNormal;
           #ifdef USE_INSTANCING
             w32Wp = instanceMatrix * w32Wp;
             w32Wn = mat3(instanceMatrix) * w32Wn;
             vW32InstSeed = fract(sin(dot(instanceMatrix[3].xz, vec2(12.9898, 78.233))) * 43758.5453);
           #else
             vW32InstSeed = 0.5;
           #endif
           w32Wp = modelMatrix * w32Wp;
           vW32WorldPos = w32Wp.xyz;
           vW32WorldNormal = normalize(mat3(modelMatrix) * w32Wn);`,
        );

    shader.fragmentShader =
      `varying vec3 vW32WorldPos;
varying vec3 vW32LocalPos;
varying vec3 vW32WorldNormal;
varying float vW32InstSeed;
` +
      shader.fragmentShader.replace(
        "#include <color_fragment>",
        `#include <color_fragment>
         {
           // 1. World-space mineral trowel mottling + fine plaster/stone grain
           vec3 wp = vW32WorldPos;
           float macroN = sin(wp.x * 0.73 + wp.z * 0.61) * cos(wp.y * 1.15 - wp.x * 0.41);
           float microN = sin(wp.x * 5.3 + wp.y * 7.1 + wp.z * 4.7) * cos(wp.x * 3.9 - wp.z * 6.2);
           float grain = (macroN * 0.58 + microN * 0.42) * ${grainAmp};
           float instVar = (vW32InstSeed - 0.5) * 0.065;
           diffuseColor.rgb *= (1.0 + grain + instVar);

           // 2. Sun-worn Jaipur asphalt guard (Bible c29: never pure #111111 black)
           float baseLuma = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722));
           if (baseLuma < 0.032) {
             float asphaltT = 1.0 - smoothstep(0.005, 0.032, baseLuma);
             vec3 wornTarmac = vec3(0.052, 0.050, 0.047) * (1.0 + microN * 0.09);
             diffuseColor.rgb = mix(diffuseColor.rgb, max(diffuseColor.rgb, wornTarmac), asphaltT * 0.85);
           }

           // 3. Bible §4.1 Height-of-Dust, Architectural Contact AO (0..0.52 m) & Sky-Bounce
           float wallVert = 1.0 - abs(vW32WorldNormal.y);
           float contactAO = mix(0.68, 1.0, smoothstep(0.0, 0.52, vW32LocalPos.y));
           float skyBounce = mix(0.92, 1.05, vW32WorldNormal.y * 0.5 + 0.5);
           diffuseColor.rgb *= mix(1.0, contactAO, wallVert * 0.90) * skyBounce;

           float plinthDust = (1.0 - smoothstep(0.0, 1.35, vW32LocalPos.y)) * 0.12 * wallVert;
           float ledgeDust = smoothstep(0.68, 0.96, vW32WorldNormal.y) * 0.07;
           vec3 aravalliOchreLin = vec3(0.59, 0.46, 0.30); // linear #cbb596
           diffuseColor.rgb = mix(diffuseColor.rgb, aravalliOchreLin, clamp(plinthDust + ledgeDust, 0.0, 0.16));
         }`,
      );
  };
}

function makeMaterial(
  spec: MaterialSpec,
  colorOverride: string | undefined,
  emissiveKind?: EmissiveKind,
  seedKey?: string,
): THREE.MeshStandardMaterial {
  const roughness = spec.roughness ?? 0.85;
  const metalness = spec.metalness ?? 0;
  const m = new THREE.MeshStandardMaterial({
    color: new THREE.Color(colorOverride ?? spec.color ?? "#ffffff"),
    roughness,
    metalness,
  });
  if (spec.tex) m.map = getSharedTexture(spec.tex);
  if (spec.emissive) {
    const baseColor = new THREE.Color(spec.emissive);
    const baseIntensity = spec.emissiveIntensity ?? 1;
    m.emissive = baseColor.clone();
    m.emissiveIntensity = baseIntensity;
    emissiveRegistry.push({
      mat: m,
      baseIntensity,
      baseColor,
      kind: emissiveKind ?? "generic",
      seed: hashString01(seedKey ?? spec.emissive),
    });
  }
  if (spec.opacity !== undefined) m.opacity = spec.opacity;
  if (spec.transparent === true) m.transparent = true;
  if (spec.alphaTest !== undefined && spec.alphaTest > 0) {
    m.alphaTest = spec.alphaTest;
    m.transparent = false;
  }
  m.side =
    spec.side === "back" ? THREE.BackSide : spec.side === "double" ? THREE.DoubleSide : THREE.FrontSide;

  // Apply W32 Jaipur mineral grain + plinth dust + contact AO to opaque matte surfaces
  if (!spec.emissive && spec.transparent !== true && roughness >= 0.45 && metalness < 0.35) {
    applyJaipurSurfaceShader(m, !spec.tex);
  }
  return m;
}

const matCache = new Map<string, THREE.MeshStandardMaterial>();

/** Resolve the effective color of material `matIndex` under variant `variant`. */
export function variantColor(recipe: PlaceableRecipe, matIndex: number, variant: number | undefined): string | undefined {
  if (variant === undefined || variant < 0) return undefined;
  const v = recipe.variants?.[variant];
  if (!v) return undefined;
  const c = v.partColors?.[matIndex];
  return c ?? undefined; // null/undefined = keep base material color
}

/** Shared MeshStandardMaterial per (spec, variant color) — cached by signature. */
export function getSharedMaterial(
  recipe: PlaceableRecipe,
  matIndex: number,
  variant?: number,
): THREE.MeshStandardMaterial {
  const spec = recipe.materials[matIndex];
  if (!spec) throw new Error(`interpreter: material index ${matIndex} out of range in ${recipe.id}`);
  const color = variantColor(recipe, matIndex, variant);
  const emKind = spec.emissive ? classifyEmissiveKind(recipe, spec) : undefined;
  const sig = materialSignature(spec, color, emKind);
  let m = matCache.get(sig);
  if (m) {
    // W31: true-LRU touch — refresh insertion order on hit
    matCache.delete(sig);
    matCache.set(sig, m);
    return m;
  }
  {
    // W34: emissive-aware material creation (day/night emissive animation)
    m = makeMaterial(spec, color, emKind, `${recipe.id}#${matIndex}`);
    matCache.set(sig, m);
    if (matCache.size > MATERIAL_CACHE_MAX) {
      const oldest = matCache.keys().next().value as string | undefined;
      if (oldest !== undefined) {
        matCache.delete(oldest);
        // NOTE: not disposed — an evicted entry may still be referenced by a
        // live mesh in edge cases; 1024 is far above realistic live sets.
      }
    }
  }
  return m;
}

export function materialCacheSize(): number {
  return matCache.size;
}

export interface BuildOptions {
  lod?: Lod;
  /** index into recipe.variants; -1/undefined = base colors */
  variant?: number;
}

export interface BuiltObject {
  group: THREE.Group;
  meshes: THREE.Mesh[];
  tris: number;
  bounds: EvalBounds;
}

/** EvalPart → THREE.BufferGeometry (positions/normals/uvs/index). */
export function evalPartToGeometry(part: EvalPart): THREE.BufferGeometry {
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(part.positions, 3));
  g.setAttribute("normal", new THREE.BufferAttribute(part.normals, 3));
  g.setAttribute("uv", new THREE.BufferAttribute(part.uvs, 2));
  g.setIndex(new THREE.BufferAttribute(part.indices, 1));
  g.computeBoundingSphere();
  return g;
}

/**
 * Build a THREE.Group for a recipe: ONE Mesh per merged material part,
 * sharing cached materials + textures with every other object.
 * (Geometry is created fresh here — ObjectLibrary.build() adds a geometry
 * cache on top for repeated placement.)
 */
export function buildThreeObject(recipe: PlaceableRecipe, opts: BuildOptions = {}): BuiltObject {
  const lod = opts.lod ?? 0;
  const ev = evaluateGeometry(recipe, lod);
  const group = new THREE.Group();
  group.name = `obj:${recipe.id}`;
  const meshes: THREE.Mesh[] = [];
  for (const part of ev.parts) {
    const mesh = new THREE.Mesh(evalPartToGeometry(part), getSharedMaterial(recipe, part.mat, opts.variant));
    mesh.name = `${recipe.id}#mat${part.mat}`;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    group.add(mesh);
    meshes.push(mesh);
  }
  return { group, meshes, tris: ev.tris, bounds: ev.bounds };
}
