import * as THREE from "three";

// A mitred divider, shared by both carriageways. Use the existing ground
// draw, material, receiving mask and life cycle. Only the first stream ring
// needs a physical bevel. Negative U is reserved for the divider profile.
export function appendMedian(
  ground: THREE.BufferGeometry,
  rows: readonly number[][],
  grade: (x: number, z: number) => number,
) {
  const idx = ground.index,
    attr = ground.attributes;
  if (!idx || !attr.position || !attr.uv || !attr.normal) return 0;
  const pos: number[] = [],
    uv: number[] = [],
    indices: number[] = [];
  const profile = [
    [-0.406, -0.18],
    [-0.406, 0.143],
    [-0.366, 0.185],
    [0.366, 0.185],
    [0.406, 0.143],
    [0.406, -0.18],
  ];
  const offset = attr.position.count;
  const cap = (start: number, reverse: boolean) => {
    for (let j = 1; j < profile.length - 1; j++)
      indices.push(start, start + j + (reverse ? 1 : 0), start + j + (reverse ? 0 : 1));
  };
  for (const [ax, az, bx, bz, , , flags, at, a, b] of rows) {
    if ((flags & 9) !== 9) continue;
    const dx = (bx - ax) * 0.01,
      dz = (bz - az) * 0.01;
    const len = Math.hypot(dx, dz);
    const n = Math.ceil(len / 2.65);
    const start = offset + pos.length / 3;
    for (let j = 0; j <= n; j++) {
      const t = j / n;
      const x = ax * 0.01 + dx * t,
        z = az * 0.01 + dz * t;
      const c = Math.cos(a * 0.0001) * (1 - t) + Math.cos(b * 0.0001) * t,
        s = Math.sin(a * 0.0001) * (1 - t) + Math.sin(b * 0.0001) * t;
      // Taper the tips at a crossing. Each chunk uses the same station
      // and cross section at the cut, regardless of neighbour residency.
      const nose = (!j && flags & 2) || (j === n && flags & 4);
      const base = offset + pos.length / 3;
      for (const [width, y] of profile) {
        const u = width * (nose ? 0.54 : 1);
        const px = x + u * c,
          pz = z - u * s;
        pos.push(px, grade(px, pz) + y * (nose && y > 0 ? 0.6 : 1), pz);
        uv.push(-32 + u, at * 0.01 + t * len);
      }
      if (j)
        for (let k = 0; k < profile.length - 1; k++) {
          const b = base + k,
            prev = b - profile.length;
          indices.push(prev, b, b + 1, prev, b + 1, prev + 1);
        }
    }
    if (flags & 2) cap(start, false);
    if (flags & 4) cap(start + n * profile.length, true);
  }
  if (!indices.length) return 0;
  // A resident tile may already have rendered one terrain-only frame.
  // Release its original buffers before installing the enlarged attributes.
  ground.dispose();
  for (const [name, src] of Object.entries(attr)) {
    const size = src.itemSize;
    const array = new Float32Array((offset + pos.length / 3) * size);
    array.set(src.array);
    if (name === "position") array.set(pos, offset * 3);
    if (name === "uv") array.set(uv, offset * 2);
    if (name === "normal") for (let i = offset * 3 + 1; i < array.length; i += 3) array[i] = 1;
    if (name === "color") array.fill(1, offset * size);
    ground.setAttribute(name, new THREE.BufferAttribute(array, size));
  }
  const next =
    offset + pos.length / 3 > 65535
      ? new Uint32Array(idx.count + indices.length)
      : new Uint16Array(idx.count + indices.length);
  next.set(idx.array);
  next.set(indices, idx.count);
  ground.setIndex(new THREE.BufferAttribute(next, 1));
  ground.computeBoundingSphere();
  if (ground.boundingBox) ground.computeBoundingBox();
  return indices.length / 3;
}
