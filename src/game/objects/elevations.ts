import * as T from "three";
import type { RenderRecipe } from "./packedCity";

// Work on actual quads in each delivered LOD. No extra material, draw
// group or texture. Ignore glass towers, monuments and non-box geometry.
export function finishElevations(g: T.BufferGeometry, recipe: RenderRecipe, base: number) {
  const id = recipe.id;
  if (
    g.userData.elevations ||
    !recipe.bbox ||
    recipe.bbox[1] < 4 ||
    !(
      /\.(building|bldg|bazaar|residential|house|shophouse|apartment)\./.test(id) ||
      recipe.tags?.includes("building")
    ) ||
    /palace|temple|monument|haveli_arch|fort\.|mosque|landmark|station|bridge|shrine|tower|gatehouse/.test(id)
  )
    return;
  const idx = g.index?.array;
  if (!idx || idx.length % 6) return;
  g.userData.elevations = true;
  const { position: p, normal: n, uv, aStyle: style } = g.attributes;
  const pane = recipe.materials.findIndex(
    (m) => m.emissive && !m.transparent && !/sign|neon|led_|lightbox/.test(m.tex ?? ""),
  );
  const feet = new Set<string>();
  const corners = (i: number) => p.getX(i) + "/" + p.getZ(i);
  const faces: {
    nx: number;
    nz: number;
    u: number;
    v: number;
    y: number;
    w: number;
    h: number;
    mat: number;
  }[] = [];
  for (let i = 0; i < idx.length; i += 6) {
    const a = idx[i],
      nx = n.getX(a),
      nz = n.getZ(a);
    const bottom = n.getY(a) < -0.999 && Math.abs(p.getY(a)) < 0.015;
    if (!bottom && (pane < 0 || !(Math.abs(nx) > 0.999 || nz < -0.999))) continue;
    let x0 = Infinity,
      x1 = -Infinity,
      y0 = Infinity,
      y1 = -Infinity,
      z0 = Infinity,
      z1 = -Infinity;
    let flat = true;
    for (let j = i; j < i + 6; j++) {
      const k = idx[j],
        x = p.getX(k),
        y = p.getY(k),
        z = p.getZ(k);
      if (n.getX(k) !== nx || n.getZ(k) !== nz || n.getY(k) !== n.getY(a)) flat = false;
      x0 = Math.min(x0, x);
      x1 = Math.max(x1, x);
      y0 = Math.min(y0, y);
      y1 = Math.max(y1, y);
      z0 = Math.min(z0, z);
      z1 = Math.max(z1, z);
    }
    if (!flat) continue;
    if (bottom) {
      // Only continue a solid plinth below ground. Detached awnings, steps,
      // column feet and the upper surface of the slab retain their height.
      if (x1 - x0 > 2.8 && z1 - z0 > 2.8) for (let j = i; j < i + 6; j++) feet.add(corners(idx[j]));
      continue;
    }
    const w = Math.max(z1 - z0, x1 - x0),
      h = y1 - y0;
    if (w < 3.4 || h < 2.35 || y1 < 4 || y0 > recipe.bbox[1] * 0.8) continue;
    const x = (x0 + x1) / 2,
      z = (z0 + z1) / 2,
      v = x * nx + z * nz;
    if (v < 1.25 || v < 0.28 * recipe.bbox[nz ? 2 : 0]) continue;
    const mat = style.getX(a);
    const m = recipe.materials[mat - base];
    if (!m || m.emissive || m.transparent || /glass|shutter|sign/.test(m.tex ?? "")) continue;
    faces.push({ nx, nz, u: x * nz - z * nx, v, y: y0, w, h, mat });
  }
  if (feet.size) {
    for (let i = 0; i < p.count; i++)
      if (Math.abs(p.getY(i)) < 0.015 && feet.has(corners(i))) p.setY(i, -0.92);
    p.needsUpdate = true;
    g.boundingBox = null;
    g.boundingSphere = null;
  }
  // Each bay costs a glass quad and a projecting stone sunshade. Retain
  // headroom for batching thresholds and shadow passes even on dense streets.
  const limit = Math.min(9, Math.floor((idx.length * 0.035) / 12));
  if (!faces.length || !limit) return;
  const verts: number[] = [],
    normals: number[] = [],
    tex: number[] = [],
    mats: number[] = [],
    indices: number[] = [];
  faces.sort((a, b) => b.w * b.h - a.w * a.h);
  outer: for (const { nx, nz, u, v, y, w, h, mat } of faces) {
    const floorCount = Math.max(1, Math.round(h / 3.1)),
      rise = h / floorCount;
    const cols = Math.min(3, Math.max(1, Math.floor(w / 2.9)));
    for (let f = floorCount - 1; f >= 0; f--)
      for (let j = 0; j < cols; j++) {
        const mid = u + w * ((j + 0.5) / cols - 0.5),
          centre = y + rise * (f + 0.51);
        if (centre < 3.45) continue;
        const half = Math.min(0.81, (w / cols) * 0.245),
          height = Math.min(0.78, rise * 0.235);
        // Preserve authored balconies, corner returns and existing fenestration.
        let clear = true;
        for (let i = 0; i < p.count; i++) {
          const x = p.getX(i),
            z = p.getZ(i),
            depth = x * nx + z * nz - v;
          if (depth < 0.006 || depth > 1.6 || Math.abs(p.getY(i) - centre) > height + 0.31) continue;
          if (Math.abs(x * nz - z * nx - mid) < half + 0.3) {
            clear = false;
            break;
          }
        }
        if (!clear) continue;
        for (const hood of [false, true]) {
          const start = p.count + mats.length;
          for (const [a, b] of [
            [-1, 0],
            [1, 0],
            [1, 1],
            [-1, 1],
          ]) {
            const along = mid + a * (half + (hood ? 0.17 : 0)),
              depth = v + (hood ? 0.36 * (1 - b) : 0.023);
            const level = centre + (hood ? height + 0.03 + 0.1 * b : height * (2 * b - 1));
            verts.push(nz * along + nx * depth, level, -nx * along + nz * depth);
            normals.push(nx * (hood ? 0.268 : 1), hood ? 0.963 : 0, nz * (hood ? 0.268 : 1));
            tex.push((a + 1) * 0.5, b);
            mats.push(hood ? mat : base + pane);
          }
          indices.push(start, start + 1, start + 2, start, start + 2, start + 3);
        }
        if (indices.length >= limit * 12) break outer;
      }
  }
  if (!indices.length) return;
  for (const [name, attr, extra] of [
    ["position", p, verts],
    ["normal", n, normals],
    ["uv", uv, tex],
    ["aStyle", style, mats],
  ] as const) {
    const a =
      name === "aStyle"
        ? new Uint16Array(attr.array.length + extra.length)
        : new Float32Array(attr.array.length + extra.length);
    a.set(attr.array);
    a.set(extra, attr.array.length);
    g.setAttribute(name, new T.BufferAttribute(a, attr.itemSize));
  }
  const indicesOut = new Uint32Array(idx.length + indices.length);
  indicesOut.set(idx);
  indicesOut.set(indices, idx.length);
  g.setIndex(new T.BufferAttribute(indicesOut, 1));
  g.boundingBox = null;
  g.boundingSphere = null;
}
