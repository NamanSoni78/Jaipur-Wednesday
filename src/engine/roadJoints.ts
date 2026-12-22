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

// Deterministic coordinate comparison for order-invariant tie-breaking across
// arbitrary chunk arrival orders.
function boxPrecedes(boxes: Float64Array, a: number, b: number): boolean {
  if (a < 0) return false;
  if (b < 0) return true;
  if (boxes[a] !== boxes[b]) return boxes[a] < boxes[b];
  if (boxes[a + 1] !== boxes[b + 1]) return boxes[a + 1] < boxes[b + 1];
  if (boxes[a + 4] !== boxes[b + 4]) return boxes[a + 4] < boxes[b + 4];
  return boxes[a + 5] < boxes[b + 5];
}

// Exact 2D ray-OBB intersection along unit ray (rs, rc) starting at origin
// relative to target box center (dx, dz) = (box.x - ox, box.z - oz).
// Returns [tEnter, tExit] in ray distance units, or null on miss.
function rayObb(
  dx: number,
  dz: number,
  rs: number,
  rc: number,
  bc: number,
  bs: number,
  hw: number,
  hh: number,
): [number, number] | null {
  const px = -dx * bc + dz * bs;
  const pz = -dx * bs - dz * bc;
  const rx = rs * bc - rc * bs;
  const rz = rs * bs + rc * bc;

  let tMin = -Infinity;
  let tMax = Infinity;
  if (Math.abs(rx) < 1e-7) {
    if (Math.abs(px) > hw) return null;
  } else {
    let t1 = (-hw - px) / rx;
    let t2 = (hw - px) / rx;
    if (t1 > t2) {
      const tmp = t1;
      t1 = t2;
      t2 = tmp;
    }
    if (t1 > tMin) tMin = t1;
    if (t2 < tMax) tMax = t2;
    if (tMin > tMax) return null;
  }
  if (Math.abs(rz) < 1e-7) {
    if (Math.abs(pz) > hh) return null;
  } else {
    let t1 = (-hh - pz) / rz;
    let t2 = (hh - pz) / rz;
    if (t1 > t2) {
      const tmp = t1;
      t1 = t2;
      t2 = tmp;
    }
    if (t1 > tMin) tMin = t1;
    if (t2 < tMax) tMax = t2;
    if (tMin > tMax) return null;
  }
  return [tMin, tMax];
}

// Fill a short approach up to a confirmed cross street, converging corner hub,
// or change of carriageway width. Combines exact ray-OBB crossing aprons with
// bounded connected corner-hub extensions (capped strictly inside each road's
// outer kerb) so L-corners, skewed X junctions, and T mouths clear blocking
// kerbs and close exposed ground wedges without leaking past external kerbs.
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
    if (width < 3 || width > 22 || half > 16) continue;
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
        apron = width,
        bestCross = -1,
        bestPen = 0.65,
        bestIsCross = false;
      // Converging corner hub (L-corner / skewed 3-way or 4-way corner where
      // two compatible road ends converge onto a shared hub vertex).
      let hubReach = Infinity,
        hubExt = 0,
        hubPartner = -1;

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
            if (w < 3 || h > 16) continue;
            const bc = boxes[j + 2],
              bs = boxes[j + 3];
            const dot = Math.abs(c * bc + s * bs);

            // A) Converging corner-hub check (non-parallel ends meeting at a shared
            // corner vertex, e.g. 90° L-corners and 45°–90° skewed hubs in Ramganj).
            if (dot < 0.80 && width <= 16 && w <= 16) {
              for (const bSign of [-1, 1]) {
                const oc = bSign * bc,
                  os = bSign * bs;
                const ex = boxes[j] + os * h,
                  ez = boxes[j + 1] + oc * h;
                // Solve (x,z) + ta*(s,c) = (ex,ez) + tb*(os,oc)
                const det = s * oc - c * os;
                if (Math.abs(det) < 0.55) continue;
                const rx = ex - x,
                  rz = ez - z;
                const ta = (rx * oc - rz * os) / det;
                const tb = (rx * c - rz * s) / det;
                // Both approaches must point into the shared hub vertex and be
                // within the bounded corner envelope (strictly excluding offset
                // crossings and distant roads).
                const maxTa = Math.min(5.2, 0.5 * w + 2.0);
                const maxTb = Math.min(5.2, 0.5 * width + 2.0);
                if (
                  ta >= -0.9 &&
                  ta <= maxTa &&
                  tb >= -0.9 &&
                  tb <= maxTb &&
                  ta * ta + tb * tb <= 6.5 * 6.5
                ) {
                  // Bound extension strictly to the outer kerb of partner j:
                  // outer kerb along ray i lies at ta + (0.5 * w) / |det|.
                  const sinA = Math.abs(det);
                  const toOuter = ta + (0.5 * w) / sinA;
                  // Clamp extension so it stays flush inside partner's outer kerb
                  const ext = Math.min(toOuter - 0.08, ta + Math.min(0.5 * w, 2.8));
                  const score = Math.hypot(Math.max(0, ta), Math.max(0, tb));
                  if (
                    ext > 0.25 &&
                    (score < hubReach - 1e-6 ||
                      (Math.abs(score - hubReach) <= 1e-6 && boxPrecedes(boxes, j, hubPartner)))
                  ) {
                    hubReach = score;
                    hubExt = ext;
                    hubPartner = j;
                  }
                }
              }
            }

            // B) A pair of facing ends around a bend, as at Ramganj. Require
            // both tangents to point into the gap.
            if (along > 0 && dot > 0.28 && dot < 0.92 && width <= 9 && w <= 9) {
              const dir = Math.sign(dx * bs + dz * bc);
              const tx = dx - dir * bs * h,
                tz = dz - dir * bc * h;
              const d = Math.hypot(tx, tz);
              if (
                d > 0.5 &&
                d < 10.5 &&
                tx * s + tz * c > 0.65 * d &&
                dir * (tx * bs + tz * bc) > 0.65 * d &&
                (d < reach - 1e-6 || (Math.abs(d - reach) <= 1e-6 && boxPrecedes(boxes, j, turn)))
              ) {
                reach = d;
                turn = j;
                turnX = tx;
                turnZ = tz;
              }
            }

            // C) Compatible crossing (perpendicular OR skewed X / oblique T, dot < 0.78):
            let isCross = false;
            let gap = Infinity;
            let pen = 0.65;
            if (dot < 0.78) {
              const hhSlack = h < 3.5 ? Math.min(h + 0.9, h + width * 0.2) : Math.max(0.1, h - 0.25);
              const hit = rayObb(dx, dz, s, c, bc, bs, w * 0.5, hhSlack);
              if (hit && hit[1] > 0.15 && hit[0] <= 5.5 && hit[0] >= -0.65) {
                if (along > -w * 0.45) {
                  isCross = true;
                  gap = hit[0];
                  const sinA = Math.sqrt(Math.max(0.25, 1 - dot * dot));
                  const skewExtra = dot > 0.12 ? Math.min(0.32 * width * (dot / sinA), 0.75) : 0;
                  const maxSafe = Math.max(0.45, Math.min(hit[1] - hit[0] - 0.35, w * 0.48));
                  pen = Math.min(maxSafe, Math.max(0.62, 0.52 + skewExtra));
                }
              }
            }

            // D) Collinear width-change taper (dot > 0.964)
            const taper =
              !isCross &&
              along > 0 &&
              dot > 0.964 &&
              Math.abs(across) < 1.3 &&
              Math.min(width, w) > 0.62 * Math.max(width, w);
            if (taper) {
              gap = along - h;
              pen = 0.55;
            }

            if (!isCross && !taper) continue;
            if (gap > 5.5) continue;
            if (gap > stop + 1e-6) continue;
            const span = isCross ? width : Math.min(width, w);
            if (Math.abs(gap - stop) <= 1e-6) {
              apron = Math.min(apron, span);
              if (boxPrecedes(boxes, j, bestCross)) {
                bestCross = j;
                bestPen = Math.min(bestPen, pen);
                bestIsCross = isCross;
              }
            } else {
              apron = span;
              stop = gap;
              bestCross = j;
              bestPen = pen;
              bestIsCross = isCross;
            }
          }
        }

      if (Number.isFinite(stop)) {
        if (stop > 0.18) {
          additions.push(x + s * stop * 0.5, z + c * stop * 0.5, c, s, apron, stop + 2 * bestPen);
        } else if (bestIsCross && stop >= -0.65) {
          const bridgePen = Math.min(bestPen, Math.max(0.48, half * 0.45));
          additions.push(x + s * stop, z + c * stop, c, s, apron, 2 * bridgePen);
        }
      } else if (hubPartner >= 0 && hubExt > 0.25) {
        // Bounded connected corner-hub extension: starts 0.65m inside slab i
        // and extends cleanly to hubExt (flush inside partner's outer kerb).
        const backOverlap = Math.min(0.65, half * 0.45);
        const totalLen = hubExt + backOverlap;
        const mid = (hubExt - backOverlap) * 0.5;
        additions.push(x + s * mid, z + c * mid, c, s, width, totalLen);
      } else if (turn >= 0) {
        const span = Math.min(width, boxes[turn + 4]);
        additions.push(x + turnX * 0.5, z + turnZ * 0.5, turnZ / reach, turnX / reach, span, reach + 1.35);
      }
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
          if (
            dist < best[a] - 1e-6 ||
            (Math.abs(dist - best[a]) <= 1e-6 &&
              next[a] >= 0 &&
              boxPrecedes(boxes, j, 6 * (next[a] >> 1)))
          ) {
            best[a] = dist;
            next[a] = b;
          }
          if (
            dist < best[b] - 1e-6 ||
            (Math.abs(dist - best[b]) <= 1e-6 &&
              next[b] >= 0 &&
              boxPrecedes(boxes, i, 6 * (next[b] >> 1)))
          ) {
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
    if (blocked) {
      const r = w * 0.44;
      if (d <= 2) {
        if (blocked(x + dx * 0.5, z + dz * 0.5, r)) clear = false;
      } else {
        const step = Math.min(1.5, Math.max(0.75, w * 0.35));
        for (let t = step * 0.5; t < d; t += step) {
          if (blocked(x + (t * dx) / d, z + (t * dz) / d, r)) {
            clear = false;
            break;
          }
        }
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
