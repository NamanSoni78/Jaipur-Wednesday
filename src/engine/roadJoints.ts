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
