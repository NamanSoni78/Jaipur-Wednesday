// Offline only. The runtime applies the same guarded, per-source transforms as
// the terrace solver. The search includes streets from neighbouring tiles.
import { penetration } from "../../../src/game/objects/frontage.ts";

const extent = (a, u, v) =>
  Math.abs(a.c * u - a.s * v) * a.w + Math.abs(a.s * u + a.c * v) * a.d;

function axes(a, b, pad) {
  const planes = [];
  for (const { c, s } of [a, b])
    for (const [u, v] of [[c, -s], [s, c]]) {
      planes.push({
        u, v,
        centre: (b.x - a.x) * u + (b.z - a.z) * v,
        radius: extent(a, u, v) + extent(b, u, v) + pad,
      });
    }
  return planes;
}

// Restrict the separating-axis test to a ray. Each obstacle excludes an
// interval of travel. Walking their union avoids tunnelling into a second
// lane when the first lane ends, even with oblique and short street slabs.
function interval(planes, dx, dz, far) {
  let lo = 0, hi = far;
  for (const { u, v, centre, radius } of planes) {
    const speed = u * dx + v * dz;
    if (Math.abs(speed) < 1e-9) {
      if (Math.abs(centre) >= radius) return;
      continue;
    }
    const middle = centre / speed, half = radius / Math.abs(speed);
    lo = Math.max(lo, middle - half);
    hi = Math.min(hi, middle + half);
    if (hi <= lo) return;
  }
  return { lo, hi };
}

const directions = Array.from({ length: 96 }, (_, i) => {
  const angle = 2 * Math.PI * i / 96;
  return [Math.cos(angle), Math.sin(angle)];
});

function relief(a, x, z, ground) {
  const y = ground(x, z);
  let high = 0, low = 0;
  for (const u of [-a.w, a.w])
    for (const v of [-a.d, a.d]) {
      const h = ground(x + a.c * u + a.s * v, z - a.s * u + a.c * v) - y;
      high = Math.max(high, h);
      low = Math.min(low, h);
    }
  return { y, high, low };
}

export function setback(a, nearby, ground, maxTravel = 6, roadOnly = true, margin = .32) {
  const start = a.start ?? a;
  const old = relief(a, a.x, a.z, ground);
  const origin = ground(start.x, start.z);
  const rays = [];
  const barriers = [];
  const sides = [], contacts = [];
  for (const b of nearby) {
    if (b === a) continue;
    const pad = b.road ? margin : b.obstacle ? .25 : .10;
    const hit = penetration(a, b, pad);
    if (hit && (b.road || !roadOnly)) rays.push([hit.nx, hit.nz]);
    if (!b.road && hit) contacts.push(hit);
    if (b.road && hit) {
      // Don't cross the centre of a road just to reach vacant land.
      const side = (a.x - b.x) * b.c - (a.z - b.z) * b.s;
      if (Math.abs(side) > .1) sides.push({ b, side });
    }
    const planes = axes(a, b, pad);
    if (planes.every(p => Math.abs(p.centre) <= p.radius + maxTravel)) barriers.push({ planes, road: b.road });
  }
  if (!rays.length) return;
  let best = Infinity, move;
  for (const [dx, dz] of rays.concat(directions)) {
    const limit = Math.min(maxTravel, best);
    // A free patch on the far side of another house is not a setback.
    // Keep the original ordering, even when that kit is very narrow.
    if (contacts.some(h => h.nx * dx + h.nz * dz < -1e-6)) continue;
    const blocked = [];
    let stop = limit;
    for (const { planes, road } of barriers) {
      const span = interval(planes, dx, dz, limit);
      if (!span) continue;
      if (!road && span.lo > 0) stop = Math.min(stop, span.lo);
      else blocked.push(span);
    }
    blocked.sort((a, b) => a.lo - b.lo);
    let distance = 0;
    for (const span of blocked) {
      if (span.lo > distance) break;
      distance = Math.max(distance, span.hi + .004);
    }
    if (!distance || distance >= stop) continue;
    const x = a.x + distance * dx, z = a.z + distance * dz;
    if (Math.hypot(x - start.x, z - start.z) > 5.999) continue;
    if (sides.some(({ b, side }) => side * ((x - b.x) * b.c - (z - b.z) * b.s) < 0)) continue;
    const target = relief(a, x, z, ground);
    const dy = Math.abs(target.y - old.y);
    if (dy > .58 || Math.abs(target.y - origin) > .58 ||
        target.high > Math.max(.16, old.high + .025) ||
        target.low < Math.min(-.27, old.low - .025)) continue;
    const cost = distance + 1.4 * dy + .6 * (target.high - target.low);
    if (cost >= best) continue;
    best = cost;
    move = { x, z };
  }
  return move;
}

export function ordinaryBuilding(a, recipe) {
  if (a.fixed || a.source <= 0 || a.count !== 1 || !recipe) return false;
  if (/temple|shrine|masjid|mosque|palace|monument|railway|fort\.|bridge|pavilion|station|gatehouse|ghat|tomb/.test(a.name)) return false;
  const tags = recipe.tags ?? [];
  return !tags.some(t => /landmark|religious|heritage/.test(t)) &&
    (tags.includes("building") || /^handmade_\w+\.bazaar\.(?:shop|kiosk|haveli)/.test(a.name) || /\.(bldg|residential|shophouse|house|apartment|villa|office)\./.test(a.name));
}

// When a narrow row has no free spot, let a single other ordinary kit
// yield by up to two metres. Both proposals are checked against the
// final positions before either is committed. No recursive displacement.
export function yieldSpace(a, neighbours, movable, ground, margin = .32) {
  const nearby = neighbours(a, 13);
  let best = Infinity, choice;
  for (const b of nearby) {
    if (!movable(b) || !penetration(a, b, 6.1)) continue;
    const target = setback(a, nearby.filter(q => q !== b), ground, 6, true, margin);
    if (!target) continue;
    const first = Math.hypot(target.x - a.x, target.z - a.z);
    if (first >= best) continue;
    const landed = { ...a, ...target };
    const conflict = penetration(landed, b, .10);
    if (!conflict || conflict.depth >= 2) continue;
    const others = neighbours(b, 13).filter(q => q !== a);
    const second = setback(b, [...others, landed], ground, 2, false);
    if (!second) continue;
    const cost = first + 1.6 * Math.hypot(second.x - b.x, second.z - b.z);
    if (cost >= best) continue;
    best = cost;
    choice = { b, target, second };
  }
  return choice;
}
