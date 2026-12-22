// N06 Road & Highway 3D Continuity regression & boundary tests.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import * as THREE from "three";
import { joinRoadSpans } from "../../../../src/game/objects/roadSpans.ts";
import { roadGrid, roadGradeGLSL, gradeVertex, roadColor } from "../../../../src/game/objects/roadGrid.ts";
import { hf, recipes, bake } from "../map-input.mjs";

const makeMat = (x, y, z, yawDeg, sx = 1, sy = 1, sz = 1) => {
  const a = (yawDeg * Math.PI) / 180;
  const c = Math.cos(a), s = Math.sin(a);
  return [sx * c, 0, -sx * s, 0, 0, sy, 0, 0, sz * s, 0, sz * c, 0, x, y, z, 1];
};

const spanEnds = (m, offset, baseLen) => {
  const x = m[offset + 12], y = m[offset + 13], z = m[offset + 14];
  const sz = Math.hypot(m[offset + 8], m[offset + 10]);
  const s = m[offset + 8] / sz, c = m[offset + 10] / sz;
  const half = 0.5 * baseLen * sz;
  return {
    front: [x + half * s, z + half * c],
    back: [x - half * s, z - half * c],
    len: baseLen * sz,
    s, c, x, y, z,
  };
};

// 1. Distant non-matching span does not shadow an immediate compatible neighbor
test("distant non-matching span does not shadow an immediate compatible neighbor", () => {
  const recWide = "roads.seg.4l_14m_10m_median";
  const recNarrow = "roads.seg.1l_5m_plain";
  const recs = new Map([
    [recWide, { slab: [15, 0.12, 10] }],
    [recNarrow, { slab: [3.5, 0.12, 5] }],
  ]);
  const id = 0x80000001;
  const gWide = {
    recipeId: recWide,
    count: 2,
    matrices: Float32Array.from([...makeMat(0, 0, 0, 0), ...makeMat(0, 0, 13, 0)]),
    colors: new Float32Array(6).fill(1),
    sources: Uint32Array.of(id, id),
  };
  const gNarrow = {
    recipeId: recNarrow,
    count: 1,
    matrices: Float32Array.from(makeMat(0, 0, 19, 0)),
    colors: new Float32Array(3).fill(1),
    sources: Uint32Array.of(id),
  };
  const chunk = { layers: [{ layer: "roads", totalInstances: 3, groups: [gWide, gNarrow] }] };
  const origSnapshot = Float32Array.from(gWide.matrices);

  const out = joinRoadSpans(chunk, recs, () => 0);
  const m = out.layers[0].groups[0].matrices;
  const e0 = spanEnds(m, 0, 10);
  const e1 = spanEnds(m, 16, 10);
  const gap = Math.hypot(e1.back[0] - e0.front[0], e1.back[1] - e0.front[1]);
  assert.ok(gap <= 0.05, `Expected <=0.05m gap between adjacent median slabs, got ${gap.toFixed(4)}m`);
  assert.deepEqual(gWide.matrices, origSnapshot);
});

// 2. Curved same-parent spans close gap <= 0.05m and are invariant to reversed span order
test("curved same-parent spans close gap <=0.05m and are invariant to reversed span order", () => {
  const recipeId = "roads.seg.2l_7m_10m_dashed";
  const recs = new Map([[recipeId, { slab: [7, 0.12, 10] }]]);
  const id = 0x80000010;
  const rad = (8 * Math.PI) / 180;
  const bx = 0.14 + 5 * Math.sin(rad);
  const bz = 7.0 + 5 * Math.cos(rad);
  const mA = makeMat(0, 0, 0, 0);
  const mB = makeMat(bx, 0, bz, 8);

  const run = (mats) => {
    const chunk = {
      layers: [{
        layer: "roads",
        totalInstances: 2,
        groups: [{
          recipeId,
          count: 2,
          matrices: Float32Array.from(mats),
          colors: new Float32Array(6).fill(1),
          sources: Uint32Array.of(id, id),
        }],
      }],
    };
    return joinRoadSpans(chunk, recs, () => 0).layers[0].groups[0].matrices;
  };

  const outFwd = run([...mA, ...mB]);
  const outRev = run([...mB, ...mA]);
  const fA = spanEnds(outFwd, 0, 10);
  const fB = spanEnds(outFwd, 16, 10);
  const gapFwd = Math.hypot(fB.back[0] - fA.front[0], fB.back[1] - fA.front[1]);
  assert.ok(gapFwd <= 0.05, `Expected <=0.05m curved seam gap, got ${gapFwd.toFixed(4)}m`);

  const rA = spanEnds(outRev, 16, 10);
  const rB = spanEnds(outRev, 0, 10);
  assert.ok(Math.hypot(fA.front[0] - rA.front[0], fA.front[1] - rA.front[1]) < 1e-4);
  assert.ok(Math.hypot(fB.back[0] - rB.back[0], fB.back[1] - rB.back[1]) < 1e-4);
});

// 3. Mild longitudinal overlap relief eliminates overdraw & doubled paint cleanly
test("mild longitudinal overlap retracts both ends to shared midpoint without overdraw", () => {
  const recipeId = "roads.seg.2l_7m_10m_dashed";
  const recs = new Map([[recipeId, { slab: [7, 0.12, 10] }]]);
  const id = 0x80000015;
  // Two 10m spans spaced 9.5m apart (0.50m longitudinal overlap)
  const chunk = {
    layers: [{
      layer: "roads",
      totalInstances: 2,
      groups: [{
        recipeId,
        count: 2,
        matrices: Float32Array.from([...makeMat(0, 0, 0, 0), ...makeMat(0, 0, 9.5, 0)]),
        colors: new Float32Array(6).fill(1),
        sources: Uint32Array.of(id, id),
      }],
    }],
  };
  const out = joinRoadSpans(chunk, recs, () => 0);
  const m = out.layers[0].groups[0].matrices;
  const e0 = spanEnds(m, 0, 10);
  const e1 = spanEnds(m, 16, 10);
  const dist = Math.hypot(e1.back[0] - e0.front[0], e1.back[1] - e0.front[1]);
  assert.ok(dist <= 0.01, `Expected flush retracted seam <=0.01m, got ${dist.toFixed(4)}m`);
  assert.ok(e0.front[1] <= e1.back[1] + 1e-4, "Spans must no longer overlap");
});

// 4. Negative controls: elevated decks, divided parallel carriageways, intersections,
// unequal widths, distinct parents, and non-way IDs stay untouched.
test("negative controls: elevated decks, parallel divided lanes, intersections, unequal widths, distinct parents stay apart", () => {
  const recipeId = "roads.seg.2l_7m_10m_dashed";
  const recs = new Map([
    [recipeId, { slab: [7, 0.12, 10] }],
    ["roads.seg.4l_14m_10m_median", { slab: [15, 0.12, 10] }],
  ]);
  const id = 0x80000020;

  // Control A: Elevated flyover/overpass (y = 6m above terrain 0)
  const elevChunk = {
    layers: [{
      layer: "roads",
      totalInstances: 2,
      groups: [{
        recipeId,
        count: 2,
        matrices: Float32Array.from([...makeMat(0, 6, 0, 0), ...makeMat(0, 6, 14, 0)]),
        colors: new Float32Array(6).fill(1),
        sources: Uint32Array.of(id, id),
      }],
    }],
  };
  assert.equal(joinRoadSpans(elevChunk, recs, () => 0), elevChunk, "Elevated deck must remain untouched");

  // Control B: Divided highway parallel carriageways (lateral separation 9m)
  const dividedChunk = {
    layers: [{
      layer: "roads",
      totalInstances: 2,
      groups: [{
        recipeId,
        count: 2,
        matrices: Float32Array.from([...makeMat(0, 0, 0, 0), ...makeMat(9, 0, 12, 0)]),
        colors: new Float32Array(6).fill(1),
        sources: Uint32Array.of(id, id),
      }],
    }],
  };
  assert.equal(joinRoadSpans(dividedChunk, recs, () => 0), dividedChunk, "Divided parallel carriageways must not connect");

  // Control C: Perpendicular intersection (90 deg)
  const crossChunk = {
    layers: [{
      layer: "roads",
      totalInstances: 2,
      groups: [{
        recipeId,
        count: 2,
        matrices: Float32Array.from([...makeMat(0, 0, 0, 0), ...makeMat(0, 0, 12, 90)]),
        colors: new Float32Array(6).fill(1),
        sources: Uint32Array.of(id, id),
      }],
    }],
  };
  assert.equal(joinRoadSpans(crossChunk, recs, () => 0), crossChunk, "Perpendicular intersection must not join");

  // Control D: Strongly unequal widths (7m vs 15m)
  const widthChunk = {
    layers: [{
      layer: "roads",
      totalInstances: 2,
      groups: [
        {
          recipeId,
          count: 1,
          matrices: Float32Array.from(makeMat(0, 0, 0, 0)),
          colors: new Float32Array(3).fill(1),
          sources: Uint32Array.of(id),
        },
        {
          recipeId: "roads.seg.4l_14m_10m_median",
          count: 1,
          matrices: Float32Array.from(makeMat(0, 0, 13, 0)),
          colors: new Float32Array(3).fill(1),
          sources: Uint32Array.of(id),
        },
      ],
    }],
  };
  assert.equal(joinRoadSpans(widthChunk, recs, () => 0), widthChunk, "Strongly unequal widths must not join");

  // Control E: Distinct parent IDs along same axis
  const diffParentChunk = {
    layers: [{
      layer: "roads",
      totalInstances: 2,
      groups: [{
        recipeId,
        count: 2,
        matrices: Float32Array.from([...makeMat(0, 0, 0, 0), ...makeMat(0, 0, 12, 0)]),
        colors: new Float32Array(6).fill(1),
        sources: Uint32Array.of(id, id + 1),
      }],
    }],
  };
  assert.equal(joinRoadSpans(diffParentChunk, recs, () => 0), diffParentChunk, "Distinct parents must not join");
});

// 5. Missing paint recipe (plain service road with box parts and no paint) joins cleanly
test("missing paint recipe (plain service road without paint) joins cleanly on sloped terrain", () => {
  const recipeId = "roads.seg.service_5m_5m";
  const recs = new Map([[recipeId, { parts: [{ op: "box", size: [5, 0.12, 5] }] }]]);
  const id = 0x80000030;
  const slope = (x, z) => 50 + 0.06 * z;
  const chunk = {
    layers: [{
      layer: "roads",
      totalInstances: 2,
      groups: [{
        recipeId,
        count: 2,
        matrices: Float32Array.from([
          ...makeMat(0, slope(0, 0), 0, 0),
          ...makeMat(0, slope(0, 7), 7, 0),
        ]),
        colors: new Float32Array(6).fill(1),
        sources: Uint32Array.of(id, id),
      }],
    }],
  };
  const out = joinRoadSpans(chunk, recs, slope);
  const m = out.layers[0].groups[0].matrices;
  const e0 = spanEnds(m, 0, 5);
  const e1 = spanEnds(m, 16, 5);
  const gap = Math.hypot(e1.back[0] - e0.front[0], e1.back[1] - e0.front[1]);
  assert.ok(gap <= 0.02, `Expected <=0.02m gap, got ${gap.toFixed(4)}m`);
  // Terrain-relative y must track the shifted center
  assert.ok(Math.abs(e0.y - slope(e0.x, e0.z)) < 1e-4, "Shifted center y must track terrain height");
  assert.ok(Math.abs(e1.y - slope(e1.x, e1.z)) < 1e-4, "Shifted center y must track terrain height");
});

// 6. Real Jaipur Tonk Road c12_19 closes median seams, preserves source matrices,
// and stays bit-identical across repeated ring promotion / re-entry cycles.
test("real Jaipur Tonk Road c12_19 closes seams, preserves source matrices, and is idempotent on ring re-entry", () => {
  const raw = JSON.parse(readFileSync("public/world/part2/z30/chunks/c12_19.json", "utf8"));
  const chunk = bake(raw);
  for (const l of chunk.layers) {
    l.layer = "roads";
    l.totalInstances = l.groups.reduce((n, g) => n + g.count, 0);
    for (const g of l.groups) g.colors = new Float32Array(g.count * 3).fill(1);
  }
  const height = (x, z) => hf.heightAt(x, z);
  const snapshots = chunk.layers[0].groups.map((g) => Float32Array.from(g.matrices));

  const pass1 = joinRoadSpans(chunk, recipes, height);
  // Ring demotion & re-promotion re-invokes joinRoadSpans on cached immutable source chunk
  const pass2 = joinRoadSpans(chunk, recipes, height);
  chunk.layers[0].groups.forEach((g, idx) => {
    assert.deepEqual(g.matrices, snapshots[idx], `Source matrices mutated for ${g.recipeId}`);
    assert.deepEqual(pass1.layers[0].groups[idx].matrices, pass2.layers[0].groups[idx].matrices, "Ring re-entry must be bit-identical");
  });

  const medSpans = [];
  for (const g of pass1.layers[0].groups) {
    if (!g.recipeId.startsWith("roads.seg.4l_14m_")) continue;
    const baseLen = recipes.get(g.recipeId).slab[2];
    for (let i = 0; i < g.count; i++) {
      if (g.sources[i] !== 0x80000001) continue;
      const e = spanEnds(g.matrices, i * 16, baseLen);
      if (e.z > 3720 && e.z < 3752) medSpans.push(e);
    }
  }
  medSpans.sort((a, b) => a.z - b.z);
  assert.ok(medSpans.length >= 3, `Expected >=3 Tonk Road median spans, got ${medSpans.length}`);
  for (let i = 0; i < medSpans.length - 1; i++) {
    const gap = Math.hypot(
      medSpans[i + 1].back[0] - medSpans[i].front[0],
      medSpans[i + 1].back[1] - medSpans[i].front[1],
    );
    assert.ok(gap <= 0.05, `Tonk Road median seam ${i} gap ${gap.toFixed(4)}m > 0.05m`);
  }
});

// 7. Uninterrupted driver route & reverse route height continuity across real West Highway c7_17
test("driver forward and reverse route height continuity on West Highway c7_17", () => {
  const raw = JSON.parse(readFileSync("public/world/part2/z29/chunks/c7_17.json", "utf8"));
  const chunk = bake(raw);
  for (const l of chunk.layers) {
    l.layer = "roads";
    l.totalInstances = l.groups.reduce((n, g) => n + g.count, 0);
    for (const g of l.groups) g.colors = new Float32Array(g.count * 3).fill(1);
  }
  const height = (x, z) => hf.heightAt(x, z);
  const out = joinRoadSpans(chunk, recipes, height);

  // Collect west_highway rd28 carriageway spans along x=-1195..-1050, z~3020
  const spans = [];
  for (const g of out.layers[0].groups) {
    if (!g.recipeId.startsWith("roads.seg.4l_14m_")) continue;
    const baseLen = recipes.get(g.recipeId).slab[2];
    for (let i = 0; i < g.count; i++) {
      const e = spanEnds(g.matrices, i * 16, baseLen);
      if (e.x >= -1195 && e.x <= -1050 && Math.abs(e.z - 3020.3) < 1.5) {
        spans.push(e);
      }
    }
  }
  spans.sort((a, b) => a.x - b.x);
  assert.ok(spans.length >= 12, `Expected >=12 consecutive West Highway spans, got ${spans.length}`);

  // Sample driver eye height (surface + 1.55m) forward and reverse across all consecutive joints
  const checkTraversal = (ordered) => {
    let maxGap = 0, maxStep = 0;
    for (let i = 0; i < ordered.length - 1; i++) {
      const a = ordered[i], b = ordered[i + 1];
      // Find closest facing endpoints
      const ptsA = [a.front, a.back], ptsB = [b.front, b.back];
      let best = Infinity, pA = a.front, pB = b.back;
      for (const pa of ptsA) for (const pb of ptsB) {
        const d = Math.hypot(pb[0] - pa[0], pb[1] - pa[1]);
        if (d < best) { best = d; pA = pa; pB = pb; }
      }
      maxGap = Math.max(maxGap, best);
      // Surface height under gradeVertex is terrain height + normalized slab top + 0.003
      const hA = height(pA[0], pA[1]) + 0.051;
      const hB = height(pB[0], pB[1]) + 0.051;
      const camA = hA + 1.55, camB = hB + 1.55;
      maxStep = Math.max(maxStep, Math.abs(camB - camA));
    }
    return { maxGap, maxStep };
  };

  const fwd = checkTraversal(spans);
  const rev = checkTraversal([...spans].reverse());
  assert.ok(fwd.maxGap <= 0.05, `Forward max gap ${fwd.maxGap.toFixed(4)}m > 0.05m`);
  assert.ok(fwd.maxStep <= 0.03, `Forward max vertical step ${fwd.maxStep.toFixed(4)}m > 0.03m`);
  assert.ok(Math.abs(fwd.maxGap - rev.maxGap) < 1e-6, "Forward and reverse gaps must match");
  assert.ok(Math.abs(fwd.maxStep - rev.maxStep) < 1e-6, "Forward and reverse steps must match");
});

// 8. roadGrid LOD0/1/2 tessellation bounds & frozen shader export contract
test("roadGrid tessellates LOD0/1/2 conservatively and preserves frozen shader exports", () => {
  const makeBox = () => {
    const box = new THREE.BoxGeometry(14, 0.12, 10);
    const count = box.attributes.position.count;
    box.setAttribute("aStyle", new THREE.Uint16BufferAttribute(new Uint16Array(count), 1));
    return box;
  };
  const g0 = roadGrid(makeBox(), 0);
  const g1 = roadGrid(makeBox(), 1);
  const g2 = roadGrid(makeBox(), 2);
  assert.ok(g0.userData.roadGrid && g1.userData.roadGrid && g2.userData.roadGrid);
  // Triangle count must decrease monotonically from LOD0 -> LOD1 -> LOD2
  assert.ok(g0.index.count > g1.index.count && g1.index.count > g2.index.count);
  assert.ok(g2.index.count > 36 && g2.index.count <= 36 * 8, "LOD2 subdivision must stay lightweight");
  // Frozen shader exports must remain intact
  assert.ok(typeof roadGradeGLSL === "string" && roadGradeGLSL.includes("float gradeAt("));
  assert.ok(typeof gradeVertex === "string" && gradeVertex.includes("batchingMatrix[1].y"));
  assert.ok(typeof roadColor === "string" && roadColor.includes("asphaltAt"));
});
