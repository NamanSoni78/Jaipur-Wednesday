import test from "node:test";
import assert from "node:assert/strict";
import {
  clearJambs,
  fitThresholds,
} from "../../../src/game/objects/thresholds.ts";

const core = {
  finish: "core",
  x: 0,
  z: -1.5,
  c: 1,
  s: 0,
  w: 2,
  d: 3,
  y: 2.4,
  h: 5,
};
const post = { x: -0.52, z: 0, c: 1, s: 0, w: 0.36, d: 0.38, y: 0, h: 2.4 };
const solve = (posts, wall = core) =>
  clearJambs(wall, posts, 0, 0, 0, 0, 1, 0.9, 0.16, 2.2);

test("fit to the inside edge of a pilaster on either side", () => {
  const a = solve([post]),
    b = solve([{ ...post, x: 0.52 }]);
  assert.ok(Math.abs(a.shift - 0.19) < 1e-6);
  assert.equal(a.shift, -b.shift);
  assert.ok(a.reveal >= 0.079);
});
test("ignore upper storeys and setbacks, reject corners with no safe slot", () => {
  assert.equal(
    solve([
      { ...post, y: 2.4 },
      { ...post, z: -0.5 },
    ]).shift,
    0,
  );
  assert.equal(solve([post, { ...post, x: 0.52 }]), undefined);
  assert.equal(solve([{ ...post, x: -0.2 }]), undefined);
  assert.equal(solve([post], { ...core, z: -0.75 }), undefined);
});
test("door, sandstone and interaction point move together on a rotated facade", () => {
  const matrix = (x, z) =>
    Float32Array.of(0, 0, -1, 0, 0, 1, 0, 0, 1, 0, 0, 0, x, 0, z, 1);
  const group = (recipeId, m, id) => ({
    recipeId,
    count: 1,
    matrices: m,
    sources: [id],
    reach: 1,
  });
  const door = group("doors.panel.house", matrix(0, 0), 7);
  const blocks = [{ ...core, c: 0, s: 1, x: -1.5, z: 0 }];
  const chunk = {
    key: "test",
    terraces: new Map([[7, blocks]]),
    layers: [
      {
        sphere: [0, 0, 0, 2],
        groups: [
          door,
          group("walls_gates.pillar.test", matrix(0, 0.52), 7),
          group("walls_gates.pillar.test", matrix(0, -0.52), 8),
        ],
      },
    ],
  };
  const recipes = new Map([
    ["doors.panel.house", { bbox: [0.9, 2.2, 0.16] }],
    ["walls_gates.pillar.test", { bbox: [0.36, 2.4, 0.38] }],
  ]);
  const [entry] = fitThresholds(chunk, recipes, () => 0);
  assert.equal(entry.z, door.matrices[14]);
  assert.ok(Math.abs(entry.z + 0.19) < 1e-6 && entry.x === 0);
  assert.equal(entry.key, "test/7");
  assert.ok(door.reach >= 1.18);
  const trim = blocks.filter((b) => b.finish === "jamb");
  assert.equal(trim.length, 3);
  assert.ok(Math.abs((trim[0].z + trim[1].z) / 2 - entry.z) < 1e-6);
  assert.ok(trim[0].z + trim[0].w / 2 < 0.34);
});

test("narrow only a wide leaf with no lateral clearance and preserve at least 1.1 m", () => {
  const wall = { ...core, w: 1.31 };
  const p = { ...post, x: -0.7, w: 0.42 };
  const fit = clearJambs(wall, [p], 0, 0, 0, 0, 1, 1.3, 0.16, 2.2);
  assert.ok(fit.scale < 1 && fit.scale >= 0.85 && fit.scale * 1.3 >= 1.1);
  assert.ok(fit.shift - 0.65 * fit.scale > -0.49);
  assert.equal(
    clearJambs(wall, [{ ...p, x: -0.61 }], 0, 0, 0, 0, 1, 1.3, 0.16, 2.2),
    undefined,
  );
  assert.equal(clearJambs(core, [p], 0, 0, 0, 0, 1, 1.3, 0.16, 2.2).scale, 1);
});
