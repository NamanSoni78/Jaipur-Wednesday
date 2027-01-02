// Reassemble clipped map fragments before looking for the other direction.
// Crossing a tile is safe only at a shared source point. A nearby service
// street, bridge or a different street with similar paint is not a mate.
const dist = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
function nameOf(r) {
  if (!r.nm || r.w < 1400 || r.cl > 2 || /flyover|metro|bridge|setu|trail|bazaar/i.test(r.nm)) return;
  return r.nm.toLowerCase().split(",")[0].trim();
}
export function roadAxes(tiles) {
  const all = [],
    joints = new Map();
  for (const { rd, key, x0, z0 } of tiles) {
    for (const [i, line] of rd.entries()) {
      if (line.w < 340 || line.cl > 7) continue;
      const pts = line.pts,
        name = nameOf(line);
      const point = (k) => ({ x: x0 + pts[k] * 0.01, z: z0 + pts[k + 1] * 0.01 });
      for (let k = 0; k + 3 < pts.length; k += 2) {
        const a = point(k),
          b = point(k + 2),
          len = dist(a, b);
        if (len < 0.01) continue;
        const seg = {
          a,
          b,
          s: (b.x - a.x) / len,
          c: (b.z - a.z) / len,
          x: (a.x + b.x) / 2,
          z: (a.z + b.z) / 2,
          w: 0.1,
          d: len / 2,
          width: line.w * 0.01,
          name,
          key,
          ordinal: i,
        };
        all.push(seg);
        if (!name) continue;
        for (const [p, edge] of [
          [a, "out"],
          [b, "in"],
        ]) {
          const id = name + "/" + Math.round(p.x * 100) + "," + Math.round(p.z * 100);
          const joint = joints.get(id) ?? { in: [], out: [] };
          joint[edge].push(seg);
          joints.set(id, joint);
        }
      }
    }
  }
  for (const { in: a, out: b } of joints.values()) {
    if (a.length === 1 && b.length === 1 && a[0].c * b[0].c + a[0].s * b[0].s > 0.91) {
      a[0].next = b[0];
      b[0].prev = a[0];
    }
  }
  const runs = [];
  for (const first of all) {
    if (!first.name || first.prev) continue;
    const parts = [];
    let length = 0;
    for (let seg = first; seg; seg = seg.next) {
      parts.push(seg);
      seg.at = length;
      length += 2 * seg.d;
    }
    if (length < 85) continue;
    const run = { parts, length, name: first.name };
    for (const p of parts) p.run = run;
    runs.push(run);
  }
  runs.sort((a, b) => b.length - a.length);
  return { all, runs };
}

function sample(run, step) {
  const count = Math.ceil(run.length / step),
    pts = [];
  let j = 0;
  for (let i = 0; i <= count; i++) {
    const at = (i * run.length) / count;
    while (j + 1 < run.parts.length && run.parts[j + 1].at <= at) j++;
    const p = run.parts[j];
    pts.push({ x: p.a.x + (at - p.at) * p.s, z: p.a.z + (at - p.at) * p.c, road: p, at });
  }
  return pts;
}
function opposed(point, run) {
  let min = Infinity,
    best;
  const a = point.road;
  for (const b of run.parts) {
    if (a.c * b.c + a.s * b.s > -0.949) continue;
    const dx = point.x - b.x,
      dz = point.z - b.z;
    const u = dx * b.c - dz * b.s,
      v = dx * b.s + dz * b.c;
    // Left-hand traffic. Reject same-side branches and transition fans.
    if (u > -6.2 || u < -18.8 || Math.abs(v) > b.d + 2.6) continue;
    const t = Math.max(-b.d, Math.min(b.d, v));
    const x = b.x + t * b.s,
      z = b.z + t * b.c;
    const d = Math.hypot(point.x - x, point.z - z);
    if (d >= min) continue;
    min = d;
    best = { x: (point.x + x) * 0.5, z: (point.z + z) * 0.5, width: d, from: a, to: b, mate: b.at + t + b.d };
  }
  return best;
}
// Generate stations at five metre intervals. Keep one alignment shared by
// both directions, blending out small survey kinks without moving ends.
export function pairedAxes(runs) {
  const sections = [];
  for (const [i, run] of runs.entries()) {
    const points = sample(run, 5);
    const seen = new Set();
    for (const mate of runs.slice(i + 1)) {
      if (mate.name !== run.name) continue;
      let strip = [];
      function emit() {
        if (strip.length >= 18) {
          const path = strip.map((p, j) => {
            const a = strip[j - 1] ?? p,
              b = strip[j + 1] ?? p;
            const mean = (f) => 0.25 * (a[f] + b[f] + 2 * p[f]);
            seen.add(p.index);
            const x = j && j < strip.length - 1 ? mean("x") : p.x;
            const z = j && j < strip.length - 1 ? mean("z") : p.z;
            return {
              ...p,
              x: Math.round(x * 100) * 0.01,
              z: Math.round(z * 100) * 0.01,
              half: Math.round(Math.min(9.5, Math.max(7.5, mean("width") * 0.5 + 3.55)) * 10) * 0.1,
            };
          });
          sections.push({ name: run.name, path });
        }
        strip = [];
      }
      for (const [index, a] of points.entries()) {
        const p = !seen.has(index) && opposed(a, mate);
        if (!p) {
          emit();
          continue;
        }
        const q = strip.at(-1);
        if (
          q &&
          (dist(p, q) > 6.5 || dist(p, q) < 3.1 || p.mate >= q.mate - 0.75 || Math.abs(p.width - q.width) > 2)
        )
          emit();
        strip.push({ ...p, index });
      }
      emit();
    }
  }
  return sections;
}

// Many four-lane stretches are a single surveyed axis carrying mixed
// 4/7/14 m strips. Omit branches of paired highways, including the fans
// at their ends. The caller additionally requires surviving four-lane
// slabs, an at-grade profile and a clear footprint on both sides.
export function singleAxes(runs, pairs) {
  const result = [];
  const used = new Set(pairs.flatMap(({ path }) => path.flatMap((p) => [p.from, p.to])));
  for (const run of runs) {
    let path = [];
    function emit() {
      if (path.length >= 13) result.push({ name: run.name, path, single: true });
      path = [];
    }
    for (const p of sample(run, 5)) {
      const part = p.road;
      if (
        used.has(part) ||
        runs.some(
          (b) =>
            b !== run &&
            b.name === run.name &&
            b.parts.some((q) => {
              const x = p.x - q.x,
                z = p.z - q.z;
              return (
                Math.abs(part.c * q.c + part.s * q.s) > 0.93 &&
                Math.abs(x * q.c - z * q.s) < 16.5 &&
                Math.abs(x * q.s + z * q.c) < q.d + 8
              );
            }),
        )
      ) {
        emit();
        continue;
      }
      path.push({
        x: Math.round(p.x * 100) / 100,
        z: Math.round(p.z * 100) / 100,
        from: part,
        to: part,
        width: 0,
        half: 7.3,
      });
    }
    emit();
  }
  return result;
}
