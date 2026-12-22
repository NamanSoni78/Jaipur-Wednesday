import * as T from "three";
import type { RenderRecipe } from "./packedCity";

function hashId(id: string): number {
  let h = 2166136261;
  for (let i = 0; i < id.length; i++) {
    h ^= id.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

function pickTrimMaterial(recipe: RenderRecipe, base: number, wallStyle: number): number {
  const wallIdx = wallStyle - base;
  let best = wallIdx;
  let bestScore = -1;
  for (let i = 0; i < recipe.materials.length; i++) {
    if (i === wallIdx) continue;
    const m = recipe.materials[i];
    if (!m || m.emissive || m.transparent) continue;
    const tex = (m.tex ?? "").toLowerCase();
    const col = (m.color ?? "").toLowerCase();
    if (/glass|shutter|sign|neon|awning|cloth|wood|teak|metal|iron|steel|tin|roof|terrace|door|jaali|brick/.test(tex))
      continue;
    let score = 0;
    if (/chuna|cream|marble|wall_band|band/.test(tex)) score = 4;
    else if (/sandstone|plinth|carved|stone/.test(tex)) score = 3;
    else if (/plaster|lime/.test(tex)) score = 2;
    else if (!tex && col && col !== "#2e201b" && col !== "#24282c" && col !== "#1c242b") score = 1;
    if (score > bestScore) {
      bestScore = score;
      best = i;
    }
  }
  return base + best;
}

// Work on actual quads in each delivered LOD. No extra material, draw
// group or texture. Ignore glass towers, monuments, lampposts and non-box geometry.
export function finishElevations(g: T.BufferGeometry, recipe: RenderRecipe, base: number) {
  const id = recipe.id;
  if (
    g.userData.elevations ||
    !recipe.bbox ||
    recipe.bbox[1] < 4 ||
    recipe.bbox[0] < 2.2 ||
    recipe.bbox[2] < 2.2 ||
    /^(lights|street|props|signs|vegetation|roads)\./.test(id) ||
    !(
      /\.(building|bldg|bazaar|residential|house|shophouse|apartment)\./.test(id) ||
      recipe.tags?.includes("building")
    ) ||
    recipe.tags?.includes("landmark") ||
    /palace|temple|monument|haveli_arch|fort\.|mosque|landmark|station|bridge|shrine|tower|gatehouse|glass|curtain|showroom_glass|mall/i.test(
      id,
    )
  )
    return;
  const idx = g.index?.array;
  if (!idx || idx.length % 6) return;
  g.userData.elevations = true;
  const { position: p, normal: n, uv, aStyle: style } = g.attributes;
  const pane = recipe.materials.findIndex(
    (m) => m.emissive && !m.transparent && !/sign|neon|led_|lightbox/.test(m.tex ?? ""),
  );
  const hasAuthoredMaterial = recipe.materials.some((m) => Boolean(m && (m.tex || m.color)));
  const isRamganjControl = /ramganj_bazaar_bay/.test(id);

  const feet = new Set<string>();
  const corners = (i: number) => p.getX(i) + "/" + p.getZ(i);
  const faces: {
    nx: number;
    nz: number;
    u: number;
    v: number;
    y: number;
    y1: number;
    w: number;
    h: number;
    mat: number;
  }[] = [];
  const authoredPanes: {
    nx: number;
    nz: number;
    u: number;
    v: number;
    y0: number;
    y1: number;
    w: number;
    h: number;
  }[] = [];

  for (let i = 0; i < idx.length; i += 6) {
    const a = idx[i],
      nx = n.getX(a),
      nz = n.getZ(a);
    const ny = n.getY(a);
    const bottom = ny < -0.999 && Math.abs(p.getY(a)) < 0.015;
    const isCardVert = Math.abs(ny) < 0.01 && (Math.abs(nx) > 0.999 || Math.abs(nz) > 0.999);
    if (!bottom && (pane < 0 || !isCardVert)) continue;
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
      if (n.getX(k) !== nx || n.getZ(k) !== nz || n.getY(k) !== ny) flat = false;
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
    const x = (x0 + x1) / 2,
      z = (z0 + z1) / 2,
      v = x * nx + z * nz;
    const mat = style.getX(a);

    // Collect bare exterior authored window panes on real buildings (excluding Ramganj front control)
    if (
      hasAuthoredMaterial &&
      !isRamganjControl &&
      mat === base + pane &&
      w >= 0.45 &&
      w <= 2.4 &&
      h >= 0.5 &&
      h <= 2.4 &&
      y0 >= 1.2 &&
      y1 <= recipe.bbox[1] - 0.25 &&
      v >= 1.0 &&
      v >= 0.25 * recipe.bbox[nz ? 2 : 0]
    ) {
      authoredPanes.push({ nx, nz, u: x * nz - z * nx, v, y0, y1, w, h });
      continue;
    }

    if (!(Math.abs(nx) > 0.999 || nz < -0.999)) continue;
    if (w < 3.2 || h < 2.35 || y1 < 4 || y0 > recipe.bbox[1] * 0.8) continue;
    if (v < 1.25 || v < 0.28 * recipe.bbox[nz ? 2 : 0]) continue;
    const m = recipe.materials[mat - base];
    if (!m || m.emissive || m.transparent || /glass|shutter|sign/.test(m.tex ?? "")) continue;
    faces.push({ nx, nz, u: x * nz - z * nx, v, y: y0, y1, w, h, mat });
  }
  if (feet.size) {
    for (let i = 0; i < p.count; i++)
      if (Math.abs(p.getY(i)) < 0.015 && feet.has(corners(i))) p.setY(i, -0.92);
    p.needsUpdate = true;
    g.boundingBox = null;
    g.boundingSphere = null;
  }

  // Strict per-LOD triangle budget: <= 3.5% added triangles, always in 6-index quads
  // so preparePanes stays aligned on 6-index boundaries.
  const maxQuads = Math.min(22, Math.floor((idx.length * 0.035) / 6));
  if ((!faces.length && !authoredPanes.length) || maxQuads < 2) return;

  // Deterministic ordering across LODs.
  faces.sort(
    (a, b) =>
      b.w * b.h - a.w * a.h ||
      b.y1 - a.y1 ||
      b.nx - a.nx ||
      a.nz - b.nz ||
      a.u - b.u ||
      a.v - b.v,
  );

  const verts: number[] = [],
    normals: number[] = [],
    tex: number[] = [],
    mats: number[] = [],
    indices: number[] = [];

  // Emit one oriented quad in wall frame:
  // T = (nz, 0, -nx), U = (0, 1, 0), N = (nx, 0, nz), right-handed (T x U = N, T x N = -U).
  const pushQuad = (
    nx: number,
    nz: number,
    pts: readonly [number, number, number][],
    qn: readonly [number, number, number],
    matStyle: number,
  ) => {
    const start = p.count + mats.length;
    const uvs: readonly [number, number][] = [
      [0, 0],
      [1, 0],
      [1, 1],
      [0, 1],
    ];
    for (let k = 0; k < 4; k++) {
      const [along, level, depth] = pts[k];
      verts.push(nz * along + nx * depth, level, -nx * along + nz * depth);
      normals.push(qn[0], qn[1], qn[2]);
      tex.push(uvs[k][0], uvs[k][1]);
      mats.push(matStyle);
    }
    indices.push(start, start + 1, start + 2, start, start + 2, start + 3);
  };

  const hasClearance = (nx: number, nz: number, v: number, mid: number, centre: number, half: number, height: number) => {
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i),
        z = p.getZ(i),
        depth = x * nx + z * nz - v;
      if (depth < 0.006 || depth > 1.6 || Math.abs(p.getY(i) - centre) > height + 0.31) continue;
      if (Math.abs(x * nz - z * nx - mid) < half + 0.3) return false;
    }
    return true;
  };

  const hasOverhangAbove = (nx: number, nz: number, v: number, u: number, y1: number, halfW: number) => {
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i),
        y = p.getY(i),
        z = p.getZ(i);
      const d = x * nx + z * nz - v;
      if (d > 0.08 && d < 1.2 && y >= y1 - 0.05 && y <= y1 + 0.45 && Math.abs(x * nz - z * nx - u) < halfW + 0.25)
        return true;
    }
    return false;
  };

  const family = hashId(id) & 1; // 0: Pink City Chajja & Sill, 1: Mohalla Chajja & Cornice Return
  const dirKey = (nx: number, nz: number) => (nx > 0.5 ? "px" : nx < -0.5 ? "nx" : nz < -0.5 ? "nz" : "pz");

  type Bay = {
    nx: number;
    nz: number;
    v: number;
    mid: number;
    centre: number;
    half: number;
    height: number;
    mat: number;
    trim: number;
  };
  const byDir: Record<string, Bay[]> = { px: [], nx: [], nz: [] };

  for (const face of faces) {
    const { nx, nz, u, v, y, w, h, mat } = face;
    const floorCount = Math.max(1, Math.round(h / 3.1)),
      rise = h / floorCount;
    const cols = Math.min(3, Math.max(1, Math.floor(w / 2.9)));
    const trim = hasAuthoredMaterial ? pickTrimMaterial(recipe, base, mat) : mat;
    const list = byDir[dirKey(nx, nz)];
    for (let f = floorCount - 1; f >= 0; f--) {
      for (let j = 0; j < cols; j++) {
        const mid = u + w * ((j + 0.5) / cols - 0.5),
          centre = y + rise * (f + 0.51);
        if (centre < 3.45) continue;
        const half = Math.min(0.81, (w / cols) * 0.245),
          height = Math.min(0.78, rise * 0.235);
        if (!hasClearance(nx, nz, v, mid, centre, half, height)) continue;
        list.push({ nx, nz, v, mid, centre, half, height, mat, trim });
      }
    }
  }

  const dirOrder = hasAuthoredMaterial ? (["px", "nx", "nz"] as const) : (["nz", "px", "nx"] as const);
  const orderedBays: Bay[] = [];
  const cursors = { px: 0, nx: 0, nz: 0 };
  let added = true;
  while (added) {
    added = false;
    for (const k of dirOrder) {
      const list = byDir[k];
      if (cursors[k] < list.length) {
        orderedBays.push(list[cursors[k]++]);
        added = true;
      }
    }
  }

  let quadsUsed = 0;

  if (!hasAuthoredMaterial) {
    // Minimal untextured shell: preserve compact 2-quad [pane, hood] pairing.
    const limit = Math.min(9, Math.floor(maxQuads / 2));
    for (const bay of orderedBays) {
      if (quadsUsed + 2 > limit * 2) break;
      const { nx, nz, v, mid, centre, half, height, mat } = bay;
      pushQuad(
        nx,
        nz,
        [
          [mid - half, centre - height, v + 0.023],
          [mid + half, centre - height, v + 0.023],
          [mid + half, centre + height, v + 0.023],
          [mid - half, centre + height, v + 0.023],
        ],
        [nx, 0, nz],
        base + pane,
      );
      const hw = half + 0.17;
      const dy = 0.1,
        dd = 0.36;
      const inv = 1 / Math.hypot(dy, dd);
      pushQuad(
        nx,
        nz,
        [
          [mid - hw, centre + height + 0.03, v + dd],
          [mid + hw, centre + height + 0.03, v + dd],
          [mid + hw, centre + height + 0.03 + dy, v],
          [mid - hw, centre + height + 0.03 + dy, v],
        ],
        [nx * dy * inv, dd * inv, nz * dy * inv],
        mat,
      );
      quadsUsed += 2;
    }
  } else {
    const defaultWallStyle = faces.length ? faces[0].mat : base;
    const defaultTrim = pickTrimMaterial(recipe, base, defaultWallStyle);

    // Pass 1 (Try B): Enrich bare authored vertical window panes that lack a chajja overhang
    // with a 2-quad 3D Jaipur stone chajja (top slope + downward-facing soffit).
    const bareAuthored: typeof authoredPanes = [];
    const seenPane = new Set<string>();
    for (const ap of authoredPanes) {
      const key = `${ap.nx},${ap.nz},${Math.round(ap.u * 4)},${Math.round(ap.y1 * 4)}`;
      if (seenPane.has(key)) continue;
      seenPane.add(key);
      if (hasOverhangAbove(ap.nx, ap.nz, ap.v, ap.u, ap.y1, ap.w * 0.5)) continue;
      bareAuthored.push(ap);
    }
    // Sort deterministically: bare side/rear windows before front (fronts often have jharokhas),
    // then upper storeys first.
    bareAuthored.sort(
      (a, b) =>
        (a.nz > 0.5 ? 1 : 0) - (b.nz > 0.5 ? 1 : 0) ||
        Math.abs(b.nx) - Math.abs(a.nx) ||
        b.y1 - a.y1 ||
        b.nx - a.nx ||
        a.nz - b.nz ||
        a.u - b.u,
    );

    // Reserve at least 3 quads for bare-wall bays when bare-wall bays exist and budget allows
    const authoredBudget =
      orderedBays.length > 0 && maxQuads >= 5
        ? Math.max(2, Math.floor((maxQuads - 3) / 2) * 2)
        : orderedBays.length === 0
          ? maxQuads
          : 0;
    const projAuth = family === 0 ? 0.32 : 0.28;
    for (const ap of bareAuthored) {
      if (quadsUsed + 2 > authoredBudget) break;
      const hw = ap.w * 0.5 + 0.14;
      const yBot = ap.y1 + 0.025;
      const yTop = yBot + 0.1;
      const dy = yTop - yBot;
      const inv = 1 / Math.hypot(dy, projAuth);
      // Chajja top slope
      pushQuad(
        ap.nx,
        ap.nz,
        [
          [ap.u - hw, yBot, ap.v + projAuth],
          [ap.u + hw, yBot, ap.v + projAuth],
          [ap.u + hw, yTop, ap.v - 0.01],
          [ap.u - hw, yTop, ap.v - 0.01],
        ],
        [ap.nx * dy * inv, projAuth * inv, ap.nz * dy * inv],
        defaultTrim,
      );
      // Chajja downward-facing soffit (visible from pedestrian height!)
      pushQuad(
        ap.nx,
        ap.nz,
        [
          [ap.u - hw, yBot, ap.v - 0.01],
          [ap.u + hw, yBot, ap.v - 0.01],
          [ap.u + hw, yBot, ap.v + projAuth],
          [ap.u - hw, yBot, ap.v + projAuth],
        ],
        [0, -1, 0],
        defaultTrim,
      );
      quadsUsed += 2;
    }

    // Pass 2: Family 1 upper cornice return / rooftop coping on exposed upper wall spans
    if (family === 1 && maxQuads - quadsUsed >= 5) {
      const corniceDirs = new Set<string>();
      for (const face of faces) {
        if (quadsUsed + 2 > maxQuads - 3) break;
        const dk = dirKey(face.nx, face.nz);
        if (corniceDirs.has(dk)) continue;
        if (face.y1 < recipe.bbox[1] * 0.72 || face.w < 3.4) continue;
        const cHalf = Math.min(face.w * 0.44, face.w * 0.5 - 0.25);
        const cY = face.y1 - 0.1;
        if (!hasClearance(face.nx, face.nz, face.v, face.u, cY, cHalf, 0.14)) continue;
        const trim = pickTrimMaterial(recipe, base, face.mat);
        const a0 = face.u - cHalf,
          a1 = face.u + cHalf;
        const proj = 0.17;
        const yBot = face.y1 - 0.14,
          yTop = face.y1 + 0.02;
        pushQuad(
          face.nx,
          face.nz,
          [
            [a0, yBot, face.v + proj],
            [a1, yBot, face.v + proj],
            [a1, yTop, face.v + proj],
            [a0, yTop, face.v + proj],
          ],
          [face.nx, 0, face.nz],
          trim,
        );
        pushQuad(
          face.nx,
          face.nz,
          [
            [a0, yBot, face.v + 0.01],
            [a1, yBot, face.v + 0.01],
            [a1, yBot, face.v + proj],
            [a0, yBot, face.v + proj],
          ],
          [0, -1, 0],
          trim,
        );
        corniceDirs.add(dk);
        quadsUsed += 2;
        if (corniceDirs.size >= 2) break;
      }
    }

    // Pass 3: Bare-wall window bays with 3D chajja + downward soffit (+ Family 0 sill)
    const remQuads = maxQuads - quadsUsed;
    const bayCost = family === 0 && remQuads >= 4 && (orderedBays.length === 1 || remQuads >= 8) ? 4 : remQuads >= 3 ? 3 : 2;
    const proj = family === 0 ? 0.34 : 0.3;

    for (const bay of orderedBays) {
      if (quadsUsed + bayCost > maxQuads) break;
      const { nx, nz, v, mid, centre, half, height, trim } = bay;
      pushQuad(
        nx,
        nz,
        [
          [mid - half, centre - height, v + 0.016],
          [mid + half, centre - height, v + 0.016],
          [mid + half, centre + height, v + 0.016],
          [mid - half, centre + height, v + 0.016],
        ],
        [nx, 0, nz],
        base + pane,
      );
      const hw = half + (family === 0 ? 0.19 : 0.15);
      const yChajjaBot = centre + height + 0.03;
      const yChajjaTop = yChajjaBot + 0.11;
      const dy = yChajjaTop - yChajjaBot;
      const inv = 1 / Math.hypot(dy, proj);
      pushQuad(
        nx,
        nz,
        [
          [mid - hw, yChajjaBot, v + proj],
          [mid + hw, yChajjaBot, v + proj],
          [mid + hw, yChajjaTop, v + 0.01],
          [mid - hw, yChajjaTop, v + 0.01],
        ],
        [nx * dy * inv, proj * inv, nz * dy * inv],
        trim,
      );
      if (bayCost >= 3) {
        pushQuad(
          nx,
          nz,
          [
            [mid - hw, yChajjaBot, v + 0.01],
            [mid + hw, yChajjaBot, v + 0.01],
            [mid + hw, yChajjaBot, v + proj],
            [mid - hw, yChajjaBot, v + proj],
          ],
          [0, -1, 0],
          trim,
        );
      }
      if (bayCost >= 4) {
        const sw = half + 0.11;
        const sillProj = 0.15;
        const ySillFront = centre - height - 0.07;
        const ySillBack = centre - height - 0.01;
        const sdy = ySillBack - ySillFront;
        const sinv = 1 / Math.hypot(sdy, sillProj);
        pushQuad(
          nx,
          nz,
          [
            [mid - sw, ySillFront, v + sillProj],
            [mid + sw, ySillFront, v + sillProj],
            [mid + sw, ySillBack, v + 0.01],
            [mid - sw, ySillBack, v + 0.01],
          ],
          [nx * sdy * sinv, sillProj * sinv, nz * sdy * sinv],
          trim,
        );
      }
      quadsUsed += bayCost;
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
