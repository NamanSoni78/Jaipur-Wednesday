import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import * as THREE from "three";
import { roadAxes, pairedAxes } from "./carriageways.mjs";
import { sharedDeck, slabKey } from "../../../src/game/objects/sharedDeck.ts";
import { fitVerges } from "../../../src/game/objects/vergeFit.ts";
import { appendMedian } from "../../../src/engine/median.ts";
import { dividedLanes } from "../../../src/engine/divided.ts";
import { paintLanes } from "../../../src/engine/lanePaint.ts";
import { laneFinish } from "../../../src/engine/laneFinish.ts";

const read = (file) => JSON.parse(readFileSync(file));
function paired(ow = 10, reverse = true, mate = "Measured Road") {
  const road = (nm, x, z, tx, tz) => ({ nm, w: 1600, cl: 1, pts: [x, z, tx, tz].map((a) => a * 100) });
  return pairedAxes(
    roadAxes(
      [0, 1].map((n) => ({
        key: "c10_" + (10 + n),
        x0: 0,
        z0: n * 400,
        rd: [
          road("Measured Road", 120, 0, 120, 400),
          road(mate, 120 - ow, reverse ? 400 : 0, 120 - ow, reverse ? 0 : 400),
        ],
      })),
    ).runs,
  );
}
test("follow opposing sides through a true tile joint only", () => {
  const [strip] = paired();
  assert.ok(strip);
  const seam = strip.path.find((p) => p.z === 400);
  assert.equal(seam.x, 115);
  assert.equal(strip.path.length, 161);
  assert.equal(paired(10, false).length, 0);
  assert.equal(paired(10, true, "Another Road").length, 0);
  assert.equal(paired(30).length, 0);
  assert.equal(paired(-10).length, 0);
  assert.equal(paired(10, true, "Measured Road Flyover").length, 0);
});
const slab = "roads.seg.4l_14m_5m_median",
  lamp = "lights.post.heritage.globe.twin.a";
const src = 0x80000001;
function group(recipeId, pts) {
  const matrices = new Float32Array(pts.length * 16),
    sources = new Uint32Array(pts.length),
    colors = new Float32Array(pts.length * 3);
  pts.forEach(([x, y, z, id], i) => {
    matrices.set([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1], 16 * i);
    sources[i] = id;
    colors.set([i, 2 * i, 3 * i], 3 * i);
  });
  return { recipeId, count: pts.length, matrices, sources, colors, reach: 23 };
}
const tile = (g) => ({
  totalPlacements: g.count,
  layers: [{ groups: [g], sphere: [0, 0, 0, 32], totalInstances: g.count }],
});
const row = [0, 0, 0, 500, 80, 80, 11, 0, 0, 0];
test("an elevated or stale deck cancels the full replacement before mutating any buffer", () => {
  const plan = {
    sections: [row],
    cut: { [slab]: [1, 2].flatMap((n) => slabKey(src, 2, n, 1, 0).split(":").map(Number)) },
  };
  for (const [y, id] of [
    [2, src],
    [0, src + 1],
    [0, 7],
  ]) {
    const g = group(slab, [
      [2, 0, 1, src],
      [2, y, 2, id],
    ]);
    const t = tile(g),
      before = structuredClone(t);
    assert.equal(
      sharedDeck(t, plan, () => 0),
      false,
    );
    assert.deepEqual(t, before);
  }
  const g = group(slab, [
    [2, 0, 1, src],
    [2, 0, 3, src + 1],
    [2, 0, 2, src],
  ]);
  const t = tile(g);
  assert.equal(
    sharedDeck(t, plan, () => 0),
    true,
  );
  assert.equal(g.count, 1);
  assert.equal(g.matrices[14], 3);
  assert.equal(g.sources[0], src + 1);
  assert.deepEqual([...g.colors], [1, 2, 3]);
  assert.equal(t.totalPlacements, 1);
  assert.equal(t.layers[0].totalInstances, 1);
});
test("a fitted light retains orientation, source, tint and conservative bounds", () => {
  const g = group(lamp, [
    [1, 0, 10, 0],
    [1, 2, 10, 0],
    [1, 0, 20, 2],
    [1, 0, 30, src],
  ]);
  const t = tile(g);
  const plan = { [lamp]: [0, 100, 1000, 340, 1000, 2, 100, 2000, 200, 2000, src, 100, 3000, 1250, 3000] };
  assert.equal(
    fitVerges(t, plan, (x) => x * 0.1),
    1,
  );
  assert.ok(Math.abs(g.matrices[12] - 3.4) < 1e-5);
  assert.ok(Math.abs(g.matrices[13] - 0.34) < 1e-5);
  assert.ok(g.reach >= 25.4);
  assert.ok(t.layers[0].sphere[3] >= 34.4);
  for (const j of [1, 2, 3]) assert.equal(g.matrices[16 * j + 12], 1);
  assert.equal(
    fitVerges(t, plan, (x) => x * 0.1),
    0,
  );
});
test("divider geometry has one owner, mitred joints, finite slopes and no bridge over an opening", () => {
  const base = () => new THREE.PlaneGeometry(10, 10, 1, 1);
  const a = base(),
    b = base(),
    c = base();
  const r = [...row];
  r[9] = 440;
  const next = [0, 500, 44, 1000, 80, 82, 13, 500, 440, 880];
  const grade = (x, z) => 0.02 * x + 0.08 * z;
  assert.equal(
    appendMedian(
      c,
      [
        [...row.slice(0, 6), 1, 0, 0, 0],
        [...row.slice(0, 6), 8, 0, 0, 0],
      ],
      grade,
    ),
    0,
  );
  assert.equal(c.index.count, 6);
  const n = appendMedian(a, [r], grade);
  assert.equal(n, 24);
  assert.equal(appendMedian(b, [next], grade), 24);
  const pos = a.attributes.position;
  for (let j = 0; j < 6; j++) {
    const p = new THREE.Vector3().fromBufferAttribute(pos, pos.count - 6 + j);
    const q = new THREE.Vector3().fromBufferAttribute(b.attributes.position, 4 + j);
    assert.ok(p.distanceTo(q) < 0.00001);
    const seat = p.y - grade(p.x, p.z);
    assert.ok(j === 0 || j === 5 ? seat < 0 : seat > 0.14);
  }
  for (const m of [a, b]) {
    assert.ok([...m.attributes.uv.array].every(Number.isFinite));
    assert.equal(m.index.count, n * 3 + 6);
    for (let k = 6; k < m.index.count; k += 3) {
      const t = new THREE.Triangle(
        ...[0, 1, 2].map((i) =>
          new THREE.Vector3().fromBufferAttribute(m.attributes.position, m.index.getX(k + i)),
        ),
      );
      assert.ok(t.getArea() > 1e-7);
    }
  }
});
test("all shared roads keep independent receiver fringes and exactly one physical owner", () => {
  const streets = read("src/engine/deckPlans.json"),
    summary = read("fleet/part6/w7/dividers.json");
  const owners = new Map(),
    edges = new Set();
  let removed = 0;
  for (const { sections, cut } of Object.values(streets)) {
    const { paint, pavement } = dividedLanes(sections);
    assert.ok(pavement.every(Number.isFinite));
    for (const [j, row] of sections.entries()) {
      const k = row.slice(0, 4).join(":");
      edges.add(k);
      assert.ok(paint[j].length > 3 && paint[j].length < 7.5);
      if (row[6] & 8) owners.set(k, (owners.get(k) ?? 0) + 1);
    }
    for (const keys of Object.values(cut ?? {})) removed += keys.length / 4;
  }
  for (const k of edges) assert.equal(owners.get(k), 1);
  assert.equal(edges.size, summary.sections);
  assert.equal(removed, summary.replacedSlabs);
  assert.ok(summary.carriagewayMetres > 8000);
});
test("in a mixed tile, surveyed stripes retain their bytes and side streets keep their wheel finish", () => {
  const n = 256,
    red = new Uint8Array(n * n).fill(174);
  const { paint } = dividedLanes([
    [2000, 0, 2000, 500, 80, 80, 9, 0, 0, 0],
    [2000, 500, 2000, 1000, 80, 80, 9, 500, 0, 0],
  ]);
  const mask = paintLanes(red, 0, 0, n, paint);
  const before = mask.slice();
  const result = laneFinish(red, 0, 0, n, new Float64Array([20, 5, 1, 0, 16, 10, 72, 5, 1, 0, 7, 10]), mask);
  assert.equal(result, mask);
  let unchanged = 0;
  for (let i = 0; i < n * n; i++) {
    assert.equal(result[i * 4], red[i]);
    if (before[i * 4 + 2]) {
      assert.deepEqual(result.subarray(4 * i, 4 * i + 4), before.subarray(4 * i, 4 * i + 4));
      unchanged++;
    }
  }
  assert.ok(unchanged > 20);
  assert.ok(result[4 * (3 * n + 46) + 1] > 0);
});

test("a four-lane single alignment ends before the paired fan or a nearby parallel arm", async () => {
  const {singleAxes,roadAxes}=await import("./carriageways.mjs");
  const road=(x)=>({w:1600,cl:1,nm:"Jamwa Ramgarh Road",pts:[x,0,x,24000]});
  const runs=rd=>roadAxes([{key:"c0_0",x0:0,z0:0,rd}]).runs;
  const one=runs([road(0)]);
  assert.equal(singleAxes(one,[]).length,1);
  const part=one[0].parts[0];
  assert.equal(singleAxes(one,[{path:[{from:part,to:part}]}]).length,0);
  assert.equal(singleAxes(runs([road(0),road(780)]),[]).length,0);
  assert.equal(singleAxes(runs([road(0),road(2350)]),[]).length,2);
  assert.equal(singleAxes(runs([{...road(0),nm:"Road flyover"}]),[]).length,0);
});
