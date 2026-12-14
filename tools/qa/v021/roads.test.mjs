import { test } from "node:test";
import assert from "node:assert/strict";
import { coverRoadJoints } from "../../../src/engine/roadJoints.ts";
import { Heightfield } from "../../../src/engine/heightfield.ts";
const mask = new Heightfield(new ArrayBuffer(8), 2, 8000);
const run = (...spans) => coverRoadJoints(new Float64Array(spans.flat()));

test("matches an Ajmer Road joint and keeps original calibration points", () => {
  const a = (-43.7 * Math.PI) / 180;
  const c = Math.cos(a),
    s = Math.sin(a);
  const one = [-981.12, 3358.56, c, s, 14, 4.8];
  const two = [-973.52, 3350.61, -c, -s, 14, 4.8];
  const original = new Float64Array([...one, ...two]);
  const covered = coverRoadJoints(original);
  assert.ok(covered[5] > 7.8 && covered[5] < 8);
  assert.deepEqual(original, new Float64Array([...one, ...two]));
  assert.deepEqual(covered.slice(0, 6), run(two, one).slice(6));
});
test("does not paint parallel lanes, intersections, dissimilar widths or long gaps", () => {
  const a = [10, 0, 1, 0, 7, 5];
  for (const b of [
    [15, 10, 1, 0, 7, 5],
    [10, 10, 0, 1, 7, 5],
    [10, 10, 1, 0, 4, 5],
    [10, 18, 1, 0, 7, 5],
  ]) {
    const boxes = new Float64Array([...a, ...b]);
    assert.equal(coverRoadJoints(boxes), boxes);
  }
});
test("road stamp joins consecutive ends across the 400 m boundary, preserving width", () => {
  const spans = run(
    [10, 394, 1, 0, 7, 5],
    [10, 406, 1, 0, 7, 5],
    [10, 413, 1, 0, 7, 5],
  );
  const left = mask.roadMask(0, 0, 400, spans),
    right = mask.roadMask(0, 400, 400, spans);
  assert.ok(left[399 * 400 + 10] > 128 && right[10] > 128);
  assert.equal(left[399 * 400 + 14], 96);
  assert.equal(right[14], 96);
  assert.ok(right[(409 % 400) * 400 + 10] >= 128);
  assert.ok(right[18 * 400 + 10] < 128);
});

import { joinRoadSpans } from "../../../src/game/objects/roadSpans.ts";

test("paint meets on the same parent road without moving the grade samples", () => {
  const recipeId = "roads.seg.test";
  const recipes = new Map([[recipeId, { slab: [14, 0.08, 5] }]]);
  const matrix = (z) => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, z, 1];
  const matrices = Float32Array.from([...matrix(0), ...matrix(16)]);
  const sources = Uint32Array.of(0x80000052, 0x80000052);
  const chunk = {
    layers: [
      { layer: "roads", groups: [{ recipeId, count: 2, matrices, sources }] },
    ],
  };
  const out = joinRoadSpans(chunk, recipes, () => 0).layers[0].groups[0]
    .matrices;
  assert.ok(Math.abs(out[14] + 2.5 * out[10] - 8) < 1e-5);
  assert.ok(Math.abs(out[30] - 2.5 * out[26] - 8) < 1e-5);
  assert.equal(matrices[14], 0);
  assert.equal(matrices[30], 16);
  assert.equal(
    joinRoadSpans(chunk, recipes, () => -3),
    chunk,
  );
  sources[1]++;
  assert.equal(
    joinRoadSpans(chunk, recipes, () => 0),
    chunk,
  );
});

test("parallel inner paving is excluded only across distinct roads at grade", () => {
  const matrix = (x, y, s = 0, c = 1) => [
    c,
    0,
    -s,
    0,
    0,
    1,
    0,
    0,
    s,
    0,
    c,
    0,
    x,
    y,
    0,
    1,
  ];
  const id = 0x80000001;
  const road = {
    recipeId: "roads.seg.wide",
    count: 1,
    matrices: Float32Array.from(matrix(0, 0)),
    sources: Uint32Array.of(id),
  };
  const path = {
    recipeId: "roads.footpath.paver",
    count: 5,
    matrices: Float32Array.from(
      [
        matrix(3, 0, 0, -1),
        matrix(8, 0),
        matrix(3, 0, 1, 0),
        matrix(3, 4),
        matrix(3, 0),
      ].flat(),
    ),
    colors: Float32Array.from({ length: 15 }, (_, i) => i),
    sources: Uint32Array.of(id + 1, id + 1, id + 2, id + 3, id),
  };
  const chunk = {
    layers: [{ layer: "roads", totalInstances: 6, groups: [road, path] }],
  };
  const out = joinRoadSpans(
    chunk,
    new Map([[road.recipeId, { slab: [14, 0.1, 10] }]]),
    () => 0,
  );
  const layer = out.layers[0],
    g = layer.groups[1];
  assert.equal(layer.totalInstances, 5);
  assert.deepEqual(g.sources, path.sources.slice(1));
  assert.deepEqual(g.matrices, path.matrices.slice(16));
  assert.deepEqual(g.colors, path.colors.slice(3));
  assert.equal(path.count, 5);
});
