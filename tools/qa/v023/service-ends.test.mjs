import test from "node:test";
import assert from "node:assert/strict";
import { fitServiceEnds } from "../../../src/game/objects/serviceEnds.ts";

const recipeId = "roads.seg.service_5m_5m";
const recipes = new Map([[recipeId, { slab: [5, 0.12, 5] }]]);
function fixture({
  sign = 1,
  x = 100,
  turn = 0,
  y = 0,
  extra = [],
  offset = 0,
} = {}) {
  const c = Math.cos(turn),
    s = Math.sin(turn);
  const slab = (x, z, c, s) => [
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
    z,
    1,
  ];
  const matrices = new Float32Array([
    ...slab(x, 100, c, s),
    ...extra.flatMap((a) => slab(...a)),
  ]);
  const core = {
    x: x + s * sign * 5.6 + offset,
    z: 100 + c * sign * 5.6,
    y: 2,
    h: 5,
    w: 4,
    d: 6,
    c,
    s,
    finish: "core",
  };
  return {
    matrices,
    chunk: {
      terraces: new Map([[1, [core]]]),
      layers: [{ groups: [{ recipeId, matrices }] }],
    },
  };
}

test("blind service ends gain a pavement landing and preserve the other seam", () => {
  for (const sign of [-1, 1])
    for (const turn of [0, Math.PI / 2, 0.31]) {
      const { chunk, matrices: m } = fixture({ sign, turn });
      const fixedX = m[12] - sign * m[8] * 2.5;
      const fixedZ = m[14] - sign * m[10] * 2.5;
      assert.equal(
        fitServiceEnds(chunk, recipes, () => 0),
        1,
      );
      assert.ok(Math.abs(m[12] - sign * m[8] * 2.5 - fixedX) < 1e-5);
      assert.ok(Math.abs(m[14] - sign * m[10] * 2.5 - fixedZ) < 1e-5);
      assert.ok(Math.abs(Math.hypot(m[8], m[10]) * 5 - 3.5) < 1e-5);
      assert.equal(
        fitServiceEnds(chunk, recipes, () => 0),
        0,
      );
    }
});

test("leave crossings, short gaps, tile edges, elevated decks and off-axis houses intact", () => {
  for (const options of [
    { extra: [[100, 105, 1, 0]] },
    { extra: [[100, 115, 1, 0]] },
    { extra: [[102, 103, 0, 1]] },
    { x: 396 },
    { x: -398 },
    { y: 3 },
    { offset: 3 },
  ]) {
    const { chunk, matrices } = fixture(options);
    const before = matrices.slice();
    assert.equal(
      fitServiceEnds(chunk, recipes, () => 0),
      0,
    );
    assert.deepEqual(matrices, before);
  }
});
