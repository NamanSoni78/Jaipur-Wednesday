/**
 * Extend the *terrain mask* underneath a missing carriageway joint. Input
 * is the 6-tuple layout shared with jw-height. Coordinates of every authored
 * vertex, placement and diagnostic sample stay untouched. Only match ends
 * on the same line with similar widths and a gap shorter than 12 m.
 *
 * One spatial hash per invalidated mask, including the neighbour fringe.
 * For each end use half the gap to its nearest matching end. An intervening
 * overlapping panel takes precedence. This is invariant to chunk arrival
 * order and avoids bridging nearby parallel lanes or intersections.
 */
export function coverRoadJoints(boxes: Float64Array): Float64Array {
  if (boxes.length < 12) return boxes;
  const cell = 32;
  const bin = (x: number, z: number) => Math.floor(x / cell) * 1024 + Math.floor(z / cell);
  const heads = new Map<number, number>();
  const link = new Int32Array(boxes.length / 6);
  for (let i = 0; i < boxes.length; i += 6) {
    const key = bin(boxes[i], boxes[i + 1]);
    link[i / 6] = heads.get(key) ?? -1;
    heads.set(key, i);
  }
  let filled = boxes;
  for (let i = 0; i < boxes.length; i += 6) {
    const x = boxes[i],
      z = boxes[i + 1];
    const c = boxes[i + 2],
      s = boxes[i + 3];
    const width = boxes[i + 4],
      length = boxes[i + 5];
    if (length > 20 || width < 2.5) continue;
    const key = bin(x, z);
    let front = Infinity,
      back = Infinity;
    for (let a = -1; a <= 1; a++)
      for (let b = -1; b <= 1; b++) {
        let j = heads.get(key + a * 1024 + b) ?? -1;
        for (; j !== -1; j = link[j / 6]) {
          if (i === j || boxes[j + 5] > 20 || boxes[j + 4] < 2.5) continue;
          if (Math.abs(width - boxes[j + 4]) > 0.18 * Math.min(width, boxes[j + 4])) continue;
          const dc = boxes[j + 2],
            ds = boxes[j + 3];
          if (Math.abs(c * dc + s * ds) < 0.982) continue;
          const dx = boxes[j] - x,
            dz = boxes[j + 1] - z;
          const along = dx * s + dz * c;
          const gap = Math.abs(along) - 0.5 * (length + boxes[j + 5]);
          if (gap > 12 || Math.abs(along) < 0.25) continue;
          const tol = 0.37 + 0.048 * Math.abs(along);
          if (Math.abs(dx * c - dz * s) > tol || Math.abs(dx * dc - dz * ds) > tol) continue;
          if (along > 0) front = Math.min(front, gap);
          else back = Math.min(back, gap);
        }
      }
    const f = front > 0.8 && front <= 12 ? 0.5 * front : 0;
    const r = back > 0.8 && back <= 12 ? 0.5 * back : 0;
    if (r + f === 0) continue;
    if (filled === boxes) filled = boxes.slice();
    filled[i] += 0.5 * (f - r) * s;
    filled[i + 1] += 0.5 * (f - r) * c;
    filled[i + 5] += f + r;
  }
  return filled;
}

// Fill a short approach up to a confirmed cross street or a change of
// carriageway width. This is a terrain underlay only. Never add a lane,
// kerb, centre stripe or traffic route through an inferred intersection.
export function junctionAprons(boxes: Float64Array) {
  const cells = new Map<number, number[]>();
  const key = (x: number, z: number) => Math.floor(x / 32) * 1024 + Math.floor(z / 32);
  for (let i = 0; i < boxes.length; i += 6) {
    const k = key(boxes[i], boxes[i + 1]);
    if (!cells.has(k)) cells.set(k, []);
    cells.get(k)!.push(i);
  }
  const additions: number[] = [];
  for (let i = 0; i < boxes.length; i += 6) {
    const width = boxes[i + 4],
      half = boxes[i + 5] / 2;
    if (width < 3 || width > 18 || half > 12) continue;
    for (const sign of [-1, 1]) {
      const c = sign * boxes[i + 2],
        s = sign * boxes[i + 3];
      const x = boxes[i] + s * half,
        z = boxes[i + 1] + c * half;
      const k = key(x, z);
      let reach = Infinity,
        turn = -1,
        turnX = 0,
        turnZ = 0;
      let stop = Infinity,
        apron = width;
      for (let u = -1; u <= 1; u++)
        for (let v = -1; v <= 1; v++) {
          const near = cells.get(k + u * 1024 + v);
          if (!near) continue;
          for (const j of near) {
            if (i === j) continue;
            const dx = boxes[j] - x,
              dz = boxes[j + 1] - z;
            const along = dx * s + dz * c,
              across = dx * c - dz * s;
            const w = boxes[j + 4],
              h = boxes[j + 5] / 2;
            if (along <= 0 || w < 3 || h > 12) continue;
            const dot = Math.abs(c * boxes[j + 2] + s * boxes[j + 3]);
            // A pair of facing ends around a bend, as at Ramganj. Require
            // both tangents to point into the gap. A perpendicular near
            // miss or an adjacent parallel road is not a turn.
            if (dot > 0.28 && dot < 0.92 && width <= 9 && w <= 9) {
              const dc = boxes[j + 2],
                ds = boxes[j + 3];
              const dir = Math.sign(dx * ds + dz * dc);
              const tx = dx - dir * ds * h,
                tz = dz - dir * dc * h;
              const d = Math.hypot(tx, tz);
              if (
                d > 0.5 &&
                d < 10.5 &&
                d < reach &&
                tx * s + tz * c > 0.65 * d &&
                dir * (tx * ds + tz * dc) > 0.65 * d
              ) {
                reach = d;
                turn = j;
                turnX = tx;
                turnZ = tz;
              }
            }
            const crossing = dot < 0.37 && Math.abs(across) < h - 0.3;
            const taper =
              dot > 0.964 && Math.abs(across) < 1.3 && Math.min(width, w) > 0.62 * Math.max(width, w);
            if (!crossing && !taper) continue;
            const gap = along - (crossing ? w * 0.5 : h);
            if (gap > 5.5 || gap > stop) continue;
            const span = crossing ? width : Math.min(width, w);
            apron = gap === stop ? Math.min(apron, span) : span;
            stop = gap;
          }
        }
      if (turn >= 0 && !Number.isFinite(stop)) {
        const span = Math.min(width, boxes[turn + 4]);
        additions.push(x + turnX * 0.5, z + turnZ * 0.5, turnZ / reach, turnX / reach, span, reach + 1.1);
      }
      if (stop > 0.18 && Number.isFinite(stop))
        additions.push(x + s * stop * 0.5, z + c * stop * 0.5, c, s, apron, stop + 0.64);
    }
  }
  if (!additions.length) return boxes;
  const out = new Float64Array(boxes.length + additions.length);
  out.set(boxes);
  out.set(additions, boxes.length);
  return out;
}

// Link facing ends in the terrain receiver, including neighbouring chunks.
// A median, zebra or bus bay must never stretch across an inferred junction.
// Width is measured at the asphalt slab rather than the outer kerb.
export function carriagewayLinks(
  boxes: Float64Array,
  blocked?: (x: number, z: number, r: number) => boolean,
) {
  const cells = new Map<number, number[]>();
  const cell = (x: number, z: number) => Math.floor(x / 64) * 1024 + Math.floor(z / 64);
  const next = new Int32Array(boxes.length / 3).fill(-1);
  const best = new Float64Array(next.length).fill(Infinity);
  for (let i = 0; i < boxes.length; i += 6) {
    if (boxes[i + 4] < 2.5 || boxes[i + 5] > 20) continue;
    const k = cell(boxes[i], boxes[i + 1]);
    if (!cells.has(k)) cells.set(k, []);
    cells.get(k)!.push(i);
  }
  for (let i = 0; i < boxes.length; i += 6) {
    const x = boxes[i],
      z = boxes[i + 1],
      c = boxes[i + 2],
      s = boxes[i + 3],
      w = boxes[i + 4];
    if (w < 2.5 || boxes[i + 5] > 20) continue;
    const k = cell(x, z);
    for (let u = -1; u <= 1; u++)
      for (let v = -1; v <= 1; v++) {
        const near = cells.get(k + u * 1024 + v);
        if (!near) continue;
        for (const j of near) {
          if (j <= i) continue;
          const width = Math.min(w, boxes[j + 4]);
          if (Math.max(w, boxes[j + 4]) > width * 1.28) continue;
          const bc = boxes[j + 2],
            bs = boxes[j + 3],
            dx = boxes[j] - x,
            dz = boxes[j + 1] - z;
          const along = dx * s + dz * c,
            other = dx * bs + dz * bc;
          const dist = Math.hypot(dx, dz),
            gap = dist - (boxes[i + 5] + boxes[j + 5]) * 0.5;
          // Both tangents must face the same corridor. A narrow inset slab
          // between two divided sections must not block the full-width link.
          const tolerance = Math.min(width * 0.37, 0.55 + dist * 0.16);
          if (
            dist < 0.25 ||
            dist > 64 ||
            gap > (width >= 12 ? 55 : width >= 6 ? 16 : 9) ||
            Math.abs(c * bc + s * bs) < 0.93 ||
            Math.max(Math.abs(dx * c - dz * s), Math.abs(dx * bc - dz * bs)) > tolerance ||
            Math.min(Math.abs(along), Math.abs(other)) < 0.94 * dist
          )
            continue;
          const a = i / 3 + Number(along > 0),
            b = j / 3 + Number(other < 0);
          if (dist < best[a]) {
            best[a] = dist;
            next[a] = b;
          }
          if (dist < best[b]) {
            best[b] = dist;
            next[b] = a;
          }
        }
      }
  }
  const links: number[] = [];
  for (let a = 0; a < next.length; a++) {
    const b = next[a];
    if (b <= a || next[b] !== a) continue;
    const i = 6 * (a >> 1),
      j = 6 * (b >> 1),
      w = Math.min(boxes[i + 4], boxes[j + 4]);
    const h = ((a % 2) - 0.5) * boxes[i + 5],
      k = ((b % 2) - 0.5) * boxes[j + 5];
    const x = boxes[i] + h * boxes[i + 3],
      z = boxes[i + 1] + h * boxes[i + 2];
    const dx = boxes[j] + k * boxes[j + 3] - x,
      dz = boxes[j + 1] + k * boxes[j + 2] - z;
    const d = Math.hypot(dx, dz);
    if (d < 0.15 || Math.sign(h) * (dx * boxes[i + 3] + dz * boxes[i + 2]) < 0.55 * d) continue;
    // For long divided roads, require intervening aligned pavement on
    // both halves. This preserves real breaks between unrelated roads.
    if (d > 28 && w >= 12) {
      let evidence = 0;
      const mid = cell(x + dx / 2, z + dz / 2);
      for (let u = -1; u <= 1; u++)
        for (let v = -1; v <= 1; v++)
          for (const t of cells.get(mid + u * 1024 + v) ?? []) {
            if (t === i || t === j) continue;
            const rx = boxes[t] - x,
              rz = boxes[t + 1] - z;
            const along = (rx * dx + rz * dz) / (d * d);
            if (along < 0.09 || along > 0.91 || Math.abs(rx * dz - rz * dx) > 2 * d) continue;
            if (Math.abs(boxes[t + 2] * dz + boxes[t + 3] * dx) > 0.975 * d) evidence |= along < 0.5 ? 1 : 2;
          }
      if (evidence !== 3) continue;
    }
    let clear = true;
    if (blocked && d > 2)
      for (let t = 1; t < d; t += 2) {
        if (blocked(x + (t * dx) / d, z + (t * dz) / d, w * 0.44)) {
          clear = false;
          break;
        }
      }
    if (!clear) continue;
    // Overlap the end faces by the projected corner distance on bends.
    const overlap =
      (w *
        Math.max(
          Math.abs(dx * boxes[i + 2] - dz * boxes[i + 3]),
          Math.abs(dx * boxes[j + 2] - dz * boxes[j + 3]),
        )) /
      d;
    links.push(x + dx * 0.5, z + dz * 0.5, dz / d, dx / d, w, d + 0.6 + overlap);
  }
  return links;
}
