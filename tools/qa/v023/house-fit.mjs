// Inscribe the missing support in a measured OSM polygon. An irregular
// footprint can have a narrow return or an open courtyard. Test every
// edge, not just the corners of its bounding box.
import { penetration } from "../../../src/game/objects/frontage.ts";
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
export function lotFrame(coords, x0, z0) {
  const poly = [];
  for (let i = 0; i + 1 < coords.length; i += 2)
    poly.push({ x: x0 + coords[i] * 0.01, z: z0 + coords[i + 1] * 0.01 });
  if (poly.length < 3) return;
  let edge = 0,
    c = 0,
    s = 0;
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i],
      b = poly[(i + 1) % poly.length];
    const len = Math.hypot(a.x - b.x, a.z - b.z);
    if (len > edge) {
      edge = len;
      c = (b.x - a.x) / len;
      s = -(b.z - a.z) / len;
    }
  }
  if (edge < 2.6 || edge > 42) return;
  const u = poly.map((p) => c * p.x - s * p.z),
    v = poly.map((p) => s * p.x + c * p.z);
  const width = (Math.max(...u) - Math.min(...u)) * 0.5,
    depth = (Math.max(...v) - Math.min(...v)) * 0.5;
  const a = Math.min(...u) + width,
    b = Math.min(...v) + depth;
  return { x: c * a + s * b, z: c * b - s * a, w: width, d: depth, c, s, poly };
}
export function contains(poly, r, margin, insideRequired = true) {
  // The centre must be inside and the whole perimeter clear. Reject a
  // concavity intersecting any edge of the proposed oriented rectangle.
  let inside = false;
  for (let k = 0; k < poly.length; k++) {
    const a = poly[k],
      b = poly[(k + 1) % poly.length];
    if (a.z > r.z !== b.z > r.z && r.x < ((b.x - a.x) * (r.z - a.z)) / (b.z - a.z) + a.x) inside = !inside;
    const len = Math.hypot(b.x - a.x, b.z - a.z);
    if (len < 0.001) continue;
    if (
      penetration(
        r,
        {
          x: 0.5 * (a.x + b.x),
          z: 0.5 * (a.z + b.z),
          c: (b.z - a.z) / len,
          s: (b.x - a.x) / len,
          w: 0,
          d: len * 0.5,
        },
        margin,
      )
    )
      return false;
  }
  return inside === insideRequired;
}
export function doorwayAxis(site, roads, preferred) {
  let score = Infinity,
    toward;
  for (const r of roads) {
    const x = site.x - r.x,
      z = site.z - r.z;
    const a = clamp(x * r.c - z * r.s, -r.w, r.w),
      b = clamp(x * r.s + z * r.c, -r.d, r.d);
    const dx = a * r.c + b * r.s - x,
      dz = b * r.c - a * r.s - z;
    const d = Math.hypot(dx, dz);
    const cost = d - 0.18 * Math.min(r.w, 5);
    if (d > 0.1 && cost < score) {
      score = cost;
      toward = { x: dx, z: dz };
    }
  }
  const { s, c, d, w } = site;
  const target = toward ?? { x: preferred.s, z: preferred.c };
  const u = target.x * c - target.z * s,
    v = target.x * s + target.z * c;
  if (Math.abs(u) > Math.abs(v)) return { ...site, c: -s * Math.sign(u), s: c * Math.sign(u), d: w, w: d };
  const sign = v < 0 ? -1 : 1;
  return { ...site, c: c * sign, s: s * sign };
}
export function inscribe(site, anchor, obstacles, accepts = () => true) {
  const { x, z, c, s, poly } = site;
  const yaw = Math.round(Math.atan2(s, c) * 10000);
  const w = Math.min(5.65, site.w - 0.19),
    d = Math.min(5.85, site.d - 0.19);
  if (Math.min(w, d) < 1.29) return;
  const dx = anchor.x - x,
    dz = anchor.z - z;
  const u = clamp(dx * c - dz * s, -1.92, 1.92),
    v = clamp(dx * s + dz * c, -1.92, 1.92);
  const room = { c: Math.cos(yaw * 0.0001), s: Math.sin(yaw * 0.0001), yaw };
  const ok = (r) => contains(poly, r, 0.123) && !obstacles.some((f) => penetration(r, f, 0.168));
  for (const scale of [1, 0.93, 0.84, 0.74, 0.62, 0.51, 0.41, 0.33]) {
    const half = (a) => Math.round(Math.min(a, Math.max(1.28, a * scale)) * 100) * 0.01;
    for (const [a, b] of [
      [1, scale],
      [scale, 1],
      [scale, scale],
    ]) {
      const hw = a === 1 ? w : half(w),
        hd = b === 1 ? d : half(d);
      if (scale === 1 && a !== b) continue;
      const wu = Math.max(0, site.w - hw - 0.16),
        dv = Math.max(0, site.d - hd - 0.16);
      for (const [du, dv0] of [
        [clamp(u, -wu, wu), clamp(v, -dv, dv)],
        [0, 0],
        [wu, 0],
        [-wu, 0],
        [0, dv],
        [0, -dv],
        [wu, dv],
        [wu, -dv],
        [-wu, dv],
        [-wu, -dv],
      ]) {
        const cx = Math.round((x + c * du + s * dv0) * 100) * 0.01,
          cz = Math.round((z - s * du + c * dv0) * 100) * 0.01;
        if (
          Math.abs((cx - anchor.x) * c - (cz - anchor.z) * s) > hw + 0.28 ||
          Math.abs((cx - anchor.x) * s + (cz - anchor.z) * c) > hd + 0.28
        )
          continue;
        const r = { ...room, x: cx, z: cz, w: Math.round(hw * 100) * 0.01, d: Math.round(hd * 100) * 0.01 };
        if (ok(r) && accepts(r)) return r;
      }
      if (scale === 1) break;
    }
  }
}

// A shifted street or concave lot can leave an island between the original
// centre and all four extremes. Search that interior at the minimum viable
// footprint first. Grow in both directions, keeping the same facade line,
// measured height tests and source anchor. Only run for rejected houses.
export function insetHome(site, anchor, obstacles, accepts = () => true) {
  const yaw = Math.round(Math.atan2(site.s, site.c) * 10000);
  const c = Math.cos(yaw * 0.0001),
    s = Math.sin(yaw * 0.0001);
  const cm = (x) => Math.round(x * 100) * 0.01;
  const fits = (r) =>
    contains(site.poly, r, 0.123) && !obstacles.some((o) => penetration(r, o, 0.168)) && accepts(r);
  if (Math.min(site.d, site.w) < 1.405) return;
  const offsets = [0, 0.39, -0.39, 0.78, -0.78, 1.17, -1.17, 1.54, -1.54];
  let best;
  for (const u of offsets)
    for (const v of offsets) {
      const r = {
        x: cm(anchor.x + u * c + v * s),
        z: cm(anchor.z + v * c - u * s),
        w: 1.28,
        d: 1.28,
        c,
        s,
        yaw,
      };
      if (!fits(r)) continue;
      for (const order of [
        ["w", "d"],
        ["d", "w"],
      ]) {
        const box = { ...r };
        for (const axis of order) {
          const limit = axis === "w" ? 5.65 : 5.85;
          for (const step of [1, 0.5, 0.25, 0.125, 0.05]) {
            while (box[axis] + step <= limit) {
              const next = { ...box, [axis]: cm(box[axis] + step) };
              if (!fits(next)) break;
              Object.assign(box, next);
            }
          }
        }
        if (!best || best.w * best.d < box.w * box.d) best = box;
      }
    }
  // The callback also records the final foundation and doorway elevations.
  if (best && fits(best)) return best;
}
