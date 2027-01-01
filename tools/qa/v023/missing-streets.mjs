// Find missing intervals analytically in the union of all at-grade
// rectangles. Marching at constant sample spacing misses short joints and
// creates a different answer as the sampling origin moves across a tile.
export function vacancies(a, b, rectangles) {
  const dx = b.x - a.x,
    dz = b.z - a.z,
    L = Math.hypot(dx, dz);
  if (L < 0.045) return [];
  const c = dz / L,
    s = dx / L,
    hits = [];
  for (const r of rectangles) {
    const u = a.x - r.x,
      v = a.z - r.z;
    let lo = 0,
      hi = L;
    const lateral = u * r.c - v * r.s,
      along = u * r.s + v * r.c,
      sin = s * r.c - c * r.s,
      cos = s * r.s + c * r.c;
    // Require a small interior margin. The 46 cm extension is part of
    // Heightfield.roadMask on both the JS and WASM paths.
    const w = r.w - 0.16,
      d = r.d + 0.3;
    if (Math.abs(sin) < 1e-8) {
      if (Math.abs(lateral) > w) continue;
    } else {
      const mid = -lateral / sin,
        extent = w / Math.abs(sin);
      lo = Math.max(lo, mid - extent);
      hi = Math.min(hi, mid + extent);
    }
    if (lo > hi) continue;
    if (Math.abs(cos) < 1e-8) {
      if (Math.abs(along) > d) continue;
    } else {
      const mid = -along / cos,
        extent = d / Math.abs(cos);
      lo = Math.max(lo, mid - extent);
      hi = Math.min(hi, mid + extent);
    }
    if (hi >= lo) hits.push({ lo, hi, width: Math.abs(cos) > 0.91 ? 2 * r.w : 0 });
  }
  const gaps = [];
  const point = (t) => ({ x: a.x + t * s, z: a.z + t * c });
  let at = 0,
    from;
  function gap(hi, to) {
    if (hi - at < 0.08) return;
    gaps.push({ a: point(at), b: point(hi), s, c, length: hi - at, from, to });
  }
  for (const h of hits.sort((a, b) => a.lo - b.lo || b.hi - a.hi)) {
    if (h.hi < at) continue;
    gap(h.lo, h);
    at = h.hi;
    from = h;
  }
  gap(L);
  return gaps;
}

// The map splits one street into many records, including at tile edges.
// A graph vertex is an actual source coordinate, never a nearby lane.
// Prune open ends, then reject closed components without two distinct
// contacts with pavement. A single blind stub is not evidence of a route.
export function anchored(gaps) {
  const nodes = new Map();
  function node(p, anchor) {
    const id = Math.round(p.x * 100) + "," + Math.round(p.z * 100);
    const n = nodes.get(id) ?? { anchor: false, edges: new Set() };
    nodes.set(id, n);
    if (anchor) n.anchor = true;
    return n;
  }
  const ends = new Map();
  for (const g of gaps) {
    const a = node(g.a, g.from),
      b = node(g.b, g.to);
    ends.set(g, [a, b]);
    a.edges.add(g);
    b.edges.add(g);
  }
  const pending = Array.from(nodes.values()).filter((n) => n.edges.size === 1 && !n.anchor);
  const remaining = new Set(gaps);
  for (const n of pending) {
    for (const edge of n.edges) {
      remaining.delete(edge);
      for (const m of ends.get(edge)) {
        m.edges.delete(edge);
        if (!m.anchor && m.edges.size === 1) pending.push(m);
      }
    }
  }
  const keep = [];
  while (remaining.size) {
    const first = remaining.values().next().value;
    const component = [first],
      touch = new Set();
    remaining.delete(first);
    for (const g of component) {
      for (const n of ends.get(g)) {
        if (n.anchor) {
          touch.add(n);
          continue;
        }
        for (const e of n.edges) if (remaining.delete(e)) component.push(e);
      }
    }
    if (touch.size >= 2) keep.push(...component);
  }
  return keep;
}

// A centreline dash is evidence only where it belongs to this road.
// A run must reach the missing end. A single tile may never seed both
// ends of an isolated road. The caller still checks grade and barriers.
export function supportedEnds(g, clues) {
  if ((g.from && g.to && g.length <= 155) || !clues.length) return g;
  let first = Infinity,
    last = -Infinity,
    support = 0;
  for (const p of clues) {
    if (p.ordinal !== undefined && p.ordinal !== g.ordinal) continue;
    if (Math.abs(g.c * p.c + g.s * p.s) < 0.963) continue;
    const dx = p.x - g.a.x,
      dz = p.z - g.a.z;
    if (Math.abs(dx * g.c - dz * g.s) > 0.69) continue;
    const t = dx * g.s + dz * g.c;
    if (t < -0.14 || t > g.length + 0.14) continue;
    first = Math.min(first, t);
    last = Math.max(last, t);
    support++;
  }
  if (!support || (!g.from && !g.to && last - first < 3.5)) return g;
  const from = g.from ?? (first < 6.1 ? { width: 0 } : undefined);
  const to = g.to ?? (g.length - last < 6.1 ? { width: 0 } : undefined);
  if (g.length > 24 && support * 13 < g.length) return g;
  if (g.from === from && g.to === to && g.length <= 155) return g;
  return { ...g, from, to, support };
}

// An access lane can legitimately end at the last house. Trace only
// surveyed vehicle ways back to a real paved contact on the same network.
// Foot tracks, isolated components and merely nearby parallel lanes do not
// qualify. Clipped fragments never supply anchors to one another across
// the barrier that split them.
export function connectedApproaches(gaps) {
  const keep = new Set(anchored(gaps));
  const point = (p) => Math.round(100 * p.x) + "," + Math.round(100 * p.z);
  const graph = new Map(),
    queue = [],
    visited = new Set();
  // Narrow access lanes can have several survey vertices between
  // the last paved panel and the houses. Continue through those vertices
  // only within the same tile-local way that has a real paved endpoint.
  // The traversal below must still reach each edge without a break.
  const source = g => g.key + "/" + g.ordinal;
  const access = new Set(gaps.filter(g => g.cl === 7 && g.metres >= 3.4 &&
    g.key && Number.isInteger(g.ordinal) && (g.from || g.to)).map(source));
  for (const g of gaps) {
    if (!keep.has(g) && !(g.cl <= 6 || g.from || g.to || (g.cl === 7 && access.has(source(g))))) continue;
    const a = point(g.a),
      b = point(g.b);
    for (const [u, v] of [
      [a, b],
      [b, a],
    ]) {
      const list = graph.get(u) ?? [];
      list.push({ g, next: v });
      graph.set(u, list);
    }
    if (g.from) queue.push(a);
    if (g.to) queue.push(b);
  }
  for (const id of queue) {
    if (visited.has(id)) continue;
    visited.add(id);
    for (const { g, next } of graph.get(id)) {
      keep.add(g);
      if (!visited.has(next)) queue.push(next);
    }
  }
  return [...keep];
}
