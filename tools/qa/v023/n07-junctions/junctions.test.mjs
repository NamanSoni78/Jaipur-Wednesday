import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { performance } from "node:perf_hooks";
import { Vector2 } from "three";
import {
  coverRoadJoints,
  junctionAprons,
  carriagewayLinks,
} from "../../../../src/engine/roadJoints.ts";
import { RoadInterior } from "../../../../src/engine/roadInterior.ts";
import { hf, recipes, bake } from "../map-input.mjs";
import { footprint } from "../../../../src/engine/contact.ts";

const SIDE = 400;
const degBox = (x, z, deg, w, l) => {
  const rad = (deg * Math.PI) / 180;
  return [x, z, Math.cos(rad), Math.sin(rad), w, l];
};

function sampleInterior(mask, x, z) {
  const { width, data } = mask.texture.image;
  const u = ((x - mask.origin.x) * width) / mask.span - 0.5;
  const v = ((z - mask.origin.y) * width) / mask.span - 0.5;
  if (u < 0 || v < 0 || u >= width - 1 || v >= width - 1) return 0;
  const x0 = Math.floor(u),
    y0 = Math.floor(v);
  const fx = u - x0,
    fy = v - y0;
  const v00 = data[y0 * width + x0],
    v10 = data[y0 * width + x0 + 1];
  const v01 = data[(y0 + 1) * width + x0],
    v11 = data[(y0 + 1) * width + x0 + 1];
  return (
    ((v00 * (1 - fx) + v10 * fx) * (1 - fy) + (v01 * (1 - fx) + v11 * fx) * fy) /
    255
  );
}

function buildMask(boxes, cx = 0, cz = 0, tileOrigin = new Vector2(-200, -200)) {
  const covered = coverRoadJoints(boxes);
  const withAprons = junctionAprons(covered);
  const links = carriagewayLinks(boxes);
  const pav = new Float64Array(withAprons.length + links.length);
  pav.set(withAprons);
  pav.set(links, withAprons.length);
  const mask = new RoadInterior();
  mask.update(cx, cz, 1, [{ origin: tileOrigin, pavement: pav }]);
  return { mask, pav, withAprons, links };
}

// ============================================================================
// 1. SYNTHETIC 8-ARCHETYPE FIXTURE SET
// ============================================================================

test("archetype 1: T-junction with touching kerb clears crossing kerb while keeping far kerb", () => {
  const boxes = Float64Array.from([
    ...degBox(0, 0, 90, 8, 20),
    ...degBox(0, -9, 0, 6, 10),
  ]);
  const { mask } = buildMask(boxes, 0, 0);
  try {
    assert.ok(sampleInterior(mask, 0, -4) >= 0.32);
    assert.ok(sampleInterior(mask, 0, -6) >= 0.9);
    assert.ok(sampleInterior(mask, 0, 0) >= 0.9);
    assert.ok(sampleInterior(mask, 0, 4.1) < 0.085);
    assert.ok(sampleInterior(mask, 8, -4.1) < 0.085);
  } finally {
    mask.texture.dispose();
  }
});

test("archetype 2: skewed X-junction (55 deg) clears crossing kerbs without leaking outside", () => {
  const rad = (55 * Math.PI) / 180;
  const s = Math.sin(rad),
    c = Math.cos(rad);
  const boxes = Float64Array.from([
    ...degBox(0, 0, 0, 7, 20),
    ...degBox(-10 * s, -10 * c, 55, 6, 10),
    ...degBox(10 * s, 10 * c, 55, 6, 10),
  ]);
  const { mask } = buildMask(boxes, 0, 0);
  try {
    const zHit = (-3.5 * c) / s;
    assert.ok(sampleInterior(mask, -3.5, zHit) >= 0.32);
    assert.ok(sampleInterior(mask, 3.5, -zHit) >= 0.32);
    assert.ok(sampleInterior(mask, -3.6, 8) < 0.085);
    assert.ok(sampleInterior(mask, 3.6, -8) < 0.085);
  } finally {
    mask.texture.dispose();
  }
});

test("archetype 3: offset split clears both staggered T mouths without false diagonal link", () => {
  const boxes = Float64Array.from([
    ...degBox(0, 0, 0, 8, 24),
    ...degBox(-10, -4, 90, 5, 10),
    ...degBox(10, 4, 90, 5, 10),
  ]);
  const { mask, links } = buildMask(boxes, 0, 0);
  try {
    assert.equal(links.length, 0);
    assert.ok(sampleInterior(mask, -4, -4) >= 0.32);
    assert.ok(sampleInterior(mask, 4, 4) >= 0.32);
    assert.ok(sampleInterior(mask, -4.1, 4) < 0.085);
    assert.ok(sampleInterior(mask, 4.1, -4) < 0.085);
  } finally {
    mask.texture.dispose();
  }
});

test("archetype 4 (no-link control): divided median never links across parallel carriageways", () => {
  const boxes = Float64Array.from([
    ...degBox(-5.5, 0, 0, 7, 16),
    ...degBox(5.5, 2, 0, 7, 16),
  ]);
  const { mask, withAprons, links } = buildMask(boxes, 0, 0);
  try {
    assert.equal(links.length, 0);
    assert.equal(withAprons.length, boxes.length);
    assert.equal(sampleInterior(mask, 0, 0), 0);
  } finally {
    mask.texture.dispose();
  }
});

test("archetype 5: side street (4.5m) meeting wide arterial (14m) clears kerb and keeps narrow width", () => {
  const boxes = Float64Array.from([
    ...degBox(0, 0, 90, 14, 20),
    ...degBox(0, -13.5, 0, 4.5, 10),
  ]);
  const { mask } = buildMask(boxes, 0, 0);
  try {
    assert.ok(sampleInterior(mask, 0, -7) >= 0.32);
    assert.ok(sampleInterior(mask, 0, -7.75) >= 0.5);
    assert.ok(sampleInterior(mask, 5, -7.1) < 0.085);
    assert.ok(sampleInterior(mask, 0, 7.1) < 0.085);
  } finally {
    mask.texture.dispose();
  }
});

test("archetype 6 (no-link control): isolated plaza island preserves all external kerbs", () => {
  const boxes = Float64Array.from([
    ...degBox(0, 0, 0, 5, 10),
    ...degBox(0, 22, 90, 6, 20),
    ...degBox(20, 0, 0, 6, 20),
  ]);
  const { mask, withAprons, links } = buildMask(boxes, 0, 0);
  try {
    assert.equal(links.length, 0);
    assert.equal(withAprons.length, boxes.length);
    assert.ok(sampleInterior(mask, -2.6, 0) < 0.085);
    assert.ok(sampleInterior(mask, 2.6, 0) < 0.085);
    assert.ok(sampleInterior(mask, 0, -5.1) < 0.085);
    assert.ok(sampleInterior(mask, 0, 5.1) < 0.085);
  } finally {
    mask.texture.dispose();
  }
});

test("archetype 7 (no-link control): overpass / obstacle blocker vetoes false link through building", () => {
  const boxes = Float64Array.from([
    ...degBox(0, -12, 0, 7, 10),
    ...degBox(0, 12, 0, 7, 10),
  ]);
  const blocked = (x, z, r) => Math.hypot(x, z) < 1.5 + r;
  assert.equal(carriagewayLinks(boxes, blocked).length, 0);
  const closeBoxes = Float64Array.from([
    ...degBox(0, -5.75, 0, 7, 10),
    ...degBox(0, 5.75, 0, 7, 10),
  ]);
  assert.equal(
    carriagewayLinks(closeBoxes, (x, z) => Math.abs(x) < 1 && Math.abs(z) < 0.5).length,
    0,
  );
});

test("archetype 8: cross-tile determinism (both load orders, missing neighbor, eviction, snapping, 45m range)", () => {
  const tileA = Float64Array.from([
    ...degBox(-5, 0, 90, 8, 12),
    ...degBox(-18, 0, 90, 8, 10),
  ]);
  const tileB = Float64Array.from([
    ...degBox(10, 0, 90, 8, 12),
    ...degBox(2, -9, 0, 5, 10),
  ]);
  const ab = Float64Array.from([...tileA, ...tileB]);
  const ba = Float64Array.from([...tileB, ...tileA]);

  const mAB = new RoadInterior();
  const mBA = new RoadInterior();
  const pavAB = (() => {
    const o = junctionAprons(coverRoadJoints(ab));
    const l = carriagewayLinks(ab);
    const p = new Float64Array(o.length + l.length);
    p.set(o);
    p.set(l, o.length);
    return p;
  })();
  const pavBA = (() => {
    const o = junctionAprons(coverRoadJoints(ba));
    const l = carriagewayLinks(ba);
    const p = new Float64Array(o.length + l.length);
    p.set(o);
    p.set(l, o.length);
    return p;
  })();
  try {
    mAB.update(0, 0, 1, [
      { origin: new Vector2(-400, -200), pavement: pavAB },
      { origin: new Vector2(0, -200), pavement: pavAB },
    ]);
    mBA.update(0, 0, 1, [
      { origin: new Vector2(0, -200), pavement: pavBA },
      { origin: new Vector2(-400, -200), pavement: pavBA },
    ]);
    assert.deepEqual(mAB.texture.image.data, mBA.texture.image.data);

    // Stationary frames: zero rebuilds, zero texture reallocation
    const texRef = mAB.texture;
    const verBefore = mAB.texture.version;
    for (let f = 0; f < 10; f++) {
      mAB.update(0, 0, 1, [
        { origin: new Vector2(-400, -200), pavement: pavAB },
        { origin: new Vector2(0, -200), pavement: pavAB },
      ]);
    }
    assert.equal(mAB.texture, texRef);
    assert.equal(mAB.texture.version, verBefore);

    // Boundary oscillation around 2.0m snapping midpoint must NOT thrash
    mAB.update(1.99, 0, 1, [{ origin: new Vector2(-400, -200), pavement: pavAB }]);
    const vOsc = mAB.texture.version;
    mAB.update(2.05, 0, 1, [{ origin: new Vector2(-400, -200), pavement: pavAB }]);
    mAB.update(1.95, 0, 1, [{ origin: new Vector2(-400, -200), pavement: pavAB }]);
    assert.equal(mAB.texture.version, vOsc);

    // Medium range (45m from camera) still has valid kerb lowering in 128m window
    mAB.update(-45, 0, 1, [
      { origin: new Vector2(-400, -200), pavement: pavAB },
      { origin: new Vector2(0, -200), pavement: pavAB },
    ]);
    assert.ok(sampleInterior(mAB, 2, -4) >= 0.32, "Crossing 47m from camera stays lowered");

    // Eviction & revisit: evict tileB, verify tileA border span survives, then restore tileB
    const pavOnlyA = junctionAprons(coverRoadJoints(tileA));
    mAB.update(0, 0, 2, [{ origin: new Vector2(-400, -200), pavement: pavOnlyA }]);
    assert.ok(sampleInterior(mAB, 0.5, 0) > 0.3);
    mAB.update(0, 0, 3, [
      { origin: new Vector2(-400, -200), pavement: pavAB },
      { origin: new Vector2(0, -200), pavement: pavAB },
    ]);
    assert.deepEqual(mAB.texture.image.data, mBA.texture.image.data);
  } finally {
    mAB.texture.dispose();
    mBA.texture.dispose();
  }
});

// ============================================================================
// 2. REAL JAIPUR WORLD INTERSECTIONS (8+ INTERSECTIONS + 3 NO-LINK CONTROLS)
// ============================================================================

const zonesIndex = JSON.parse(readFileSync("public/world/part2/zones.json", "utf8"));
const chunkToPath = new Map();
for (const z of zonesIndex.zones) {
  if (!/^z\d\d$/.test(z.id)) continue;
  for (const c of z.chunks) chunkToPath.set(c, `public/world/part2/${z.id}/chunks/${c}.json`);
}
const slabDim = (r) =>
  r.id.startsWith("roads.seg.") ? ("slab" in r ? r.slab : r.parts?.[0]?.size ?? null) : null;

const realTileCache = new Map();
function loadRealTile(i, j) {
  const k = `c${i}_${j}`;
  if (realTileCache.has(k)) return realTileCache.get(k);
  const path = chunkToPath.get(k);
  if (!path) return null;
  const baked = bake(JSON.parse(readFileSync(path, "utf8")));
  const origin = new Vector2(-4000 + i * SIDE, -4000 + j * SIDE);
  const spans = [];
  const fringe = [];
  const blockers = [];
  for (const layer of baked.layers)
    for (const entry of layer.groups) {
      const r = recipes.get(entry.recipeId);
      if (!r) continue;
      const slab = slabDim(r);
      if (!slab && layer.layer !== "roads") {
        for (let m = 0; m < entry.matrices.length; m += 16) {
          const f = footprint(r, entry.matrices, m);
          if (f && f.w >= 1 && f.d >= 1 && !r.id.includes("viaduct_pier")) blockers.push(f);
        }
      }
      if (!slab) continue;
      const m = entry.matrices;
      for (let a = 0; a < m.length; a += 16) {
        const x = m[a + 12],
          y = m[a + 13],
          z = m[a + 14];
        if (Math.abs(y - hf.heightAt(x, z)) > 1.25) continue;
        const sx = Math.hypot(m[a], m[a + 2]),
          sz = Math.hypot(m[a + 8], m[a + 10]);
        if (!sx || !sz) continue;
        const w = slab[0] * sx,
          d = slab[2] * sz;
        spans.push(x, z, m[a] / sx, -m[a + 2] / sx, w, d);
        const dx = x - origin.x,
          dz = z - origin.y;
        if (Math.min(dx, dz, SIDE - dx, SIDE - dz) < 0.5 * (w + d) + 65)
          fringe.push(x, z, m[a] / sx, -m[a + 2] / sx, w, d);
      }
    }
  const t = { i, j, origin, spans: Float64Array.from(spans), fringe: Float64Array.from(fringe), blockers };
  realTileCache.set(k, t);
  return t;
}

function measureRealIntersection(cx, cz) {
  const ci = Math.floor((cx + 4000) / SIDE),
    cj = Math.floor((cz + 4000) / SIDE);
  const tiles = new Map();
  for (let di = -1; di <= 1; di++)
    for (let dj = -1; dj <= 1; dj++) {
      const n = loadRealTile(ci + di, cj + dj);
      if (n) tiles.set(`${n.i}_${n.j}`, n);
    }
  const center = tiles.get(`${ci}_${cj}`);
  const blockerFn = (x, z, r) => {
    const oi = Math.floor((x + 4000) / SIDE),
      oj = Math.floor((z + 4000) / SIDE);
    const owner = tiles.get(`${oi}_${oj}`);
    if (!owner) return false;
    for (const f of owner.blockers) {
      const dx = x - f.x,
        dz = z - f.z;
      if (Math.abs(dx * f.c - dz * f.s) < f.w + r && Math.abs(dx * f.s + dz * f.c) < f.d + r)
        return true;
    }
    return false;
  };
  const lists = [center.spans];
  let len = center.spans.length;
  for (const n of tiles.values()) {
    if (n === center || !n.fringe.length) continue;
    lists.push(n.fringe);
    len += n.fringe.length;
  }
  const boxes = new Float64Array(len);
  let off = 0;
  for (const l of lists) {
    boxes.set(l, off);
    off += l.length;
  }
  const t0 = performance.now();
  const covered = coverRoadJoints(boxes);
  const withAprons = junctionAprons(covered);
  const links = carriagewayLinks(boxes, blockerFn);
  const pav = new Float64Array(withAprons.length + links.length);
  pav.set(withAprons);
  pav.set(links, withAprons.length);
  const interior = new RoadInterior();
  interior.update(cx, cz, 1, [{ origin: center.origin, pavement: pav }]);
  const cpuMs = performance.now() - t0;

  const local = [];
  for (let i = 0; i < boxes.length; i += 6) {
    if (Math.hypot(boxes[i] - cx, boxes[i + 1] - cz) < 52)
      local.push({
        x: boxes[i],
        z: boxes[i + 1],
        c: boxes[i + 2],
        s: boxes[i + 3],
        w: boxes[i + 4],
        l: boxes[i + 5],
      });
  }
  let nearObstructingM = 0;
  let uncoveredAreaM2 = 0;
  for (const a of local) {
    if (a.w < 3) continue;
    const steps = Math.max(2, Math.round(a.l / 0.25));
    const ds = a.l / steps;
    for (const side of [-1, 1]) {
      const nx = side * a.c,
        nz = -side * a.s;
      for (let st = 0; st < steps; st++) {
        const t = -a.l / 2 + (st + 0.5) * ds;
        const kx = a.x + nx * (a.w / 2) + a.s * t;
        const kz = a.z + nz * (a.w / 2) + a.c * t;
        if (Math.hypot(kx - cx, kz - cz) > 28) continue;
        let near = null;
        for (const b of local) {
          if (b === a || b.w < 3 || Math.abs(a.c * b.c + a.s * b.s) > 0.85) continue;
          if ((b.x - a.x) * nx + (b.z - a.z) * nz <= 0) continue;
          const dx = kx - b.x,
            dz = kz - b.z;
          const along = dx * b.s + dz * b.c;
          const across = dx * b.c - dz * b.s;
          if (Math.abs(across) > b.w / 2 - 0.4) continue;
          const distFromEnd = Math.abs(along) - b.l / 2;
          if (distFromEnd >= -0.5 && distFromEnd <= 5.5) {
            near = { b, distFromEnd };
            break;
          }
        }
        if (near) {
          if (sampleInterior(interior, kx, kz) < 0.24) nearObstructingM += ds;
          if (near.distFromEnd > 0.25) {
            const b = near.b;
            const sgn = (kx - b.x) * b.s + (kz - b.z) * b.c > 0 ? 1 : -1;
            const nG = Math.max(1, Math.round(near.distFromEnd / 0.25));
            const dg = near.distFromEnd / nG;
            for (let g = 0; g < nG; g++) {
              if (sampleInterior(interior, kx - sgn * b.s * (g + 0.5) * dg, kz - sgn * b.c * (g + 0.5) * dg) < 0.085) {
                uncoveredAreaM2 += ds * dg;
              }
            }
          }
        }
      }
    }
  }
  let falseBuildingLinks = 0;
  for (let i = 0; i < links.length; i += 6) {
    if (Math.hypot(links[i] - cx, links[i + 1] - cz) <= 55 && blockerFn(links[i], links[i + 1], links[i + 4] * 0.35)) {
      falseBuildingLinks++;
    }
  }
  interior.texture.dispose();
  return { nearObstructingM, uncoveredAreaM2, falseBuildingLinks, cpuMs };
}

test("8 real Jaipur intersections: zero near obstructing kerbs, zero uncovered approach area, zero false building links", () => {
  const realIntersections = [
    ["ramganj_corner", 2235, 1455],
    ["ramganj_east", 2258, 1468],
    ["ramganj_nw", 2208, 1465],
    ["west_highway_crossing", -1080, 3017],
    ["west_highway_seam", -1180, 3006],
    ["east_seam_boundary", 2711, 2012],
    ["hawa_mahal_badi", 1400, 1480],
    ["statue_circle", 20, 3920],
  ];
  for (const [name, x, z] of realIntersections) {
    const r = measureRealIntersection(x, z);
    assert.equal(r.nearObstructingM, 0, `${name}: expected 0m obstructing kerb, got ${r.nearObstructingM}`);
    assert.equal(r.uncoveredAreaM2, 0, `${name}: expected 0m2 uncovered area, got ${r.uncoveredAreaM2}`);
    assert.equal(r.falseBuildingLinks, 0, `${name}: expected 0 false building links`);
  }
});

test("3 real Jaipur no-link controls: zero false building links", () => {
  const controls = [
    ["ctrl_tonk_median", 985, 3750],
    ["ctrl_tonk_pier", 968, 3644],
    ["ctrl_ramganj_island", 2239, 1473],
  ];
  for (const [name, x, z] of controls) {
    const r = measureRealIntersection(x, z);
    assert.equal(r.falseBuildingLinks, 0, `${name}: expected 0 false building links`);
  }
});
