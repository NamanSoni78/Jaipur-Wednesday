import * as T from "three";

// Source and delivery packs share the same extrusion topology. Keep the
// interpreter and the WASM byte contract intact. Only touch architectural
// meshes after decoding, once per cached geometry and before compaction.
const architectural =
  /^(doors|walls_gates|windows|interior_arch|heritage|handmade_z\d+|street|signage|roads|furniture)\./;
export function seatArchFaces(g: T.BufferGeometry, id: string) {
  if (!architectural.test(id) || g.userData.archInspected || !g.index) return 0;
  g.userData.archInspected = true;
  const { position: p, normal } = g.attributes;
  const ix = g.index.array;
  let repaired = 0;
  const a = new T.Vector3(),
    b = new T.Vector3(),
    axis = new T.Vector3();
  // An extrude has a strip of independent side quads, then two separate
  // fans with matching perimeters and opposite winding. Do not interpret
  // arbitrary runs of triangles (e.g. a lathe, or a roof) as polygons.
  for (let i = 24; i + 11 < ix.length; i += 3) {
    const back = ix[i];
    const mirror = ix[i + 1] === back + 1;
    if (ix[i + 1] !== back + (mirror ? 1 : 2) || ix[i + 2] !== back + (mirror ? 2 : 1)) continue;
    let n = 3;
    while (
      ix[i + 3 * (n - 2)] === back &&
      ix[i + 3 * (n - 2) + 1] === back + n - (mirror ? 1 : 0) &&
      ix[i + 3 * (n - 2) + 2] === back + n - (mirror ? 0 : 1)
    )
      n++;
    const k = i + 3 * (n - 2),
      front = back + n;
    if (
      n < 4 ||
      i < 6 * n ||
      back < 4 * n ||
      front + n > p.count ||
      k + 3 * (n - 2) > ix.length ||
      ix[k] !== front
    )
      continue;
    let valid = true;
    for (let j = 0; j < n - 2; j++) {
      const q = k + 3 * j;
      if (
        ix[q] !== front ||
        ix[q + 1] !== front + j + (mirror ? 2 : 1) ||
        ix[q + 2] !== front + j + (mirror ? 1 : 2)
      ) {
        valid = false;
        break;
      }
    }
    if (!valid) continue;
    axis.fromBufferAttribute(normal, front);
    if (axis.lengthSq() < 0.99 || a.fromBufferAttribute(normal, back).dot(axis) > -0.99) continue;
    const depth = a.fromBufferAttribute(p, front).sub(b.fromBufferAttribute(p, back)).dot(axis);
    if (depth <= 0) continue;
    const abs = [Math.abs(axis.x), Math.abs(axis.y), Math.abs(axis.z)];
    const w = abs.indexOf(Math.max(...abs)),
      u = (w + 1) % 3,
      v = (w + 2) % 3;
    const dir = (mirror ? -1 : 1) * Math.sign(axis.getComponent(w));
    const x = (j: number) => p.getComponent(front + j, u);
    const y = (j: number) => p.getComponent(front + j, v) * dir;
    let twice = 0,
      crossing = false;
    for (let j = 0; j < n; j++) {
      const q = i - 6 * n + j * 6,
        r = back - 4 * n + 4 * j;
      if (
        ix[q] !== r ||
        ix[q + 1] !== r + (mirror ? 2 : 1) ||
        ix[q + 2] !== r + (mirror ? 1 : 2) ||
        ix[q + 3] !== r ||
        ix[q + 4] !== r + (mirror ? 3 : 2) ||
        ix[q + 5] !== r + (mirror ? 2 : 3) ||
        a.fromBufferAttribute(p, r).distanceToSquared(b.fromBufferAttribute(p, front + j)) > 1e-10 ||
        a
          .fromBufferAttribute(p, front + j)
          .sub(b.fromBufferAttribute(p, back + j))
          .addScaledVector(axis, -depth)
          .lengthSq() > 1e-9
      ) {
        valid = false;
        break;
      }
      if (j < 2) continue;
      const area = (x(j - 1) - x(0)) * (y(j) - y(0)) - (y(j - 1) - y(0)) * (x(j) - x(0));
      twice += area;
      if (area < -1e-10) crossing = true;
    }
    if (!valid || !crossing || Math.abs(twice) < 1e-9) continue;
    const points = Array.from({ length: n }, (_, j) => new T.Vector2(x(j), y(j)));
    const triangles = T.ShapeUtils.triangulateShape(points, []);
    // Skip open, degenerate or self-intersecting outlines. A replacement
    // must cover the same signed area exactly once with the same count.
    if (triangles.length !== n - 2) continue;
    let covered = 0;
    for (const [s, t, r] of triangles) {
      const area = (x(t) - x(s)) * (y(r) - y(s)) - (y(t) - y(s)) * (x(r) - x(s));
      if (area <= 1e-12) {
        valid = false;
        break;
      }
      covered += area;
    }
    if (!valid || Math.abs(covered - Math.abs(twice)) > 1e-7 * Math.max(1, covered)) continue;
    if (twice < 0) {
      // Clockwise recipes also point the reveal into the wall. Only
      // reverse complete matching strips, including both bevel bands.
      const bevel =
        a.fromBufferAttribute(p, back - 4 * n + 1).distanceToSquared(b.fromBufferAttribute(p, back)) > 1e-10;
      const edges = (bevel ? 3 : 1) * n;
      if (i < edges * 6 || back < edges * 4) continue;
      for (let j = 0; j < n; j++) {
        if (
          a
            .fromBufferAttribute(p, back - edges * 4 + 4 * j + 1)
            .distanceToSquared(b.fromBufferAttribute(p, back + j)) > 1e-10
        )
          valid = false;
      }
      if (!valid) continue;
      for (let j = i - edges * 6; j < i; j += 3) [ix[j + 1], ix[j + 2]] = [ix[j + 2], ix[j + 1]];
      for (let j = back - edges * 4; j < back; j++)
        normal.setXYZ(j, -normal.getX(j), -normal.getY(j), -normal.getZ(j));
    }
    for (let j = 0; j < n - 2; j++) {
      const [s, t, r] = triangles[j];
      const b1 = mirror ? r : t,
        c1 = mirror ? t : r;
      ix.set([front + s, front + b1, front + c1], k + 3 * j);
      ix.set([back + s, back + c1, back + b1], i + 3 * j);
    }
    repaired++;
    i = k + 3 * (n - 2) - 3;
  }
  if (repaired) {
    g.index.needsUpdate = true;
    normal.needsUpdate = true;
  }
  return repaired;
}
