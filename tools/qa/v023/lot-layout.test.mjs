import { test } from "node:test";
import assert from "node:assert/strict";
import { applyLayout } from "../../../src/game/objects/lotLayout.ts";
import { penetration } from "../../../src/game/objects/frontage.ts";
import { readFileSync } from "node:fs";
const recipes = new Map([["walls_gates.wall.test", { bbox: [4, 3, 0.32] }]]);
function part(recipeId, id, x, y, z) {
  return {
    recipeId,
    sources: [id],
    count: 1,
    reach: 4,
    matrices: Float32Array.from([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]),
  };
}
const chunk = (key, ...groups) => ({ key, layers: [{ groups, sphere: [0, 0, 0, 15] }] });
test("one transform for a lot, a roof, its backing and a loose mounted sign", () => {
  const wall = part("walls_gates.wall.test", 1, 5, 3, 7),
    roof = part("theme.roof.test", 1, 5, 6, 5);
  const sign = part("signage.biz.demo", 0, 5, 4, 7.16),
    loose = part("signage.biz.demo", 0, 9, 4, 7.16);
  const home = chunk("c10_10", wall, roof, sign, loose);
  const backing = { x: 5, y: 4, z: 6, c: 1, s: 0, w: 4, d: 2, h: 3 };
  home.terraces = new Map([[1, [backing]]]);
  const layout = { c10_10: [[1, 2, 5, 6, 2, -1, 0.9]] };
  assert.equal(
    applyLayout(home, recipes, (x) => x * 0.1, layout),
    1,
  );
  assert.ok(Math.abs(sign.matrices[14] - 6.044) < 0.0001);
  assert.equal(sign.matrices[12], 7);
  assert.equal(loose.matrices[12], 9);
  assert.ok(Math.abs(roof.matrices[13] - wall.matrices[13] - 3) < 0.0001);
  assert.equal(wall.matrices[5], 1);
  assert.deepEqual([backing.x, backing.z, backing.w, backing.d, backing.h], [7, 5, 3.6, 1.8, 3]);
  assert.ok(home.layers[0].sphere[3] > 17 && wall.reach > 6);
  assert.equal(
    applyLayout(home, recipes, (x) => x * 0.1, layout),
    0,
  );
});
test("unchanged when a tile, source, grade, count or input centre no longer matches", () => {
  for (const [key, id, count, x, slope] of [
    ["c2_3", 2, 1, 10, 0],
    ["c1_3", 1, 1, 10, 0],
    ["c1_3", 2, 3, 10, 0],
    ["c1_3", 2, 1, 10.2, 0],
    ["c1_3", 2, 1, 10, 1],
  ]) {
    const p = part("city.bldg", id, x, 0, 3),
      old = p.matrices.slice();
    assert.equal(
      applyLayout(chunk(key, p), recipes, (x) => slope * x, { c1_3: [[2, count, 10, 3, 2, 0, 1]] }),
      0,
    );
    assert.deepEqual(p.matrices, old);
  }
});
test("an east seam pair separates regardless of load order", () => {
  const data = JSON.parse(readFileSync("src/game/objects/lotFit.json", "utf8"));
  function run(order) {
    const homes = [];
    for (const [key, id, w, d] of order) {
      const [, count, x, z] = data[key].find((r) => r[0] === id);
      assert.equal(count, 1);
      const p = part("city.bldg", id, x, 0, z);
      assert.equal(
        applyLayout(chunk(key, p), recipes, () => 0, data),
        1,
      );
      homes.push({
        x: p.matrices[12],
        z: p.matrices[14],
        c: 1,
        s: 0,
        w: w * p.matrices[0],
        d: d * p.matrices[10],
      });
    }
    assert.equal(penetration(...homes, 0), undefined);
    return homes;
  }
  const pair = [
    ["c16_14", 1285, 2.42, 2.38],
    ["c16_15", 659, 4.47, 5.23],
  ];
  assert.deepEqual(run(pair), run(pair.slice().reverse()).reverse());
});
test("lot scale is bounded and each source appears once per tile", () => {
  const data = JSON.parse(readFileSync("src/game/objects/lotFit.json", "utf8"));
  for (const rows of Object.values(data)) {
    assert.equal(new Set(rows.map((row) => row[0])).size, rows.length);
    for (const row of rows)
      assert.ok(row.every(Number.isFinite) && row[6] >= 0.82 && row[6] <= 1 && row[0] > 0);
  }
});
