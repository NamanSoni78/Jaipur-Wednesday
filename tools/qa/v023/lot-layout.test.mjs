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
test("the rotated Ramganj and sector house separate in either chunk order", async () => {
  const { bake, recipes, hf } = await import("./map-input.mjs");
  const { alignFrontages } = await import("../../../src/game/objects/frontage.ts");
  const { fitTerraces } = await import("../../../src/game/objects/terraces.ts");
  const { carriagewayLinks } = await import("../../../src/engine/roadJoints.ts");
  const ground = (x, z) => hf.groundMeshHeightAt(x, z);
  const read = (file) => JSON.parse(readFileSync(file, "utf8"));
  const data = read("src/game/objects/lotFit.json");
  function run(order, apply) {
    return order.map(([zone, key, id]) => {
      const tile = bake(read(`public/world/part2/${zone}/chunks/${key}.json`));
      alignFrontages(tile, recipes, ground, carriagewayLinks);
      fitTerraces(tile, recipes, ground);
      if (apply) assert.equal(applyLayout(tile, recipes, ground, data), data[key].length);
      const g = tile.layers[0].groups.find((g) => g.sources.includes(id));
      const k = 16 * g.sources.indexOf(id);
      const m = g.matrices;
      const size = recipes.get(g.recipeId).bbox;
      const scale = Math.hypot(m[k], m[k + 2]);
      return {
        x: m[k + 12],
        z: m[k + 14],
        c: m[k] / scale,
        s: -m[k + 2] / scale,
        w: (size[0] * scale) / 2,
        d: (size[2] * Math.hypot(m[k + 8], m[k + 10])) / 2,
      };
    });
  }
  const pair = [
    ["z22", "c16_14", 1285],
    ["z24", "c16_15", 659],
  ];
  assert.ok(Math.abs(penetration(...run(pair, false), 0).depth - 5.8306) < 0.001);
  const fitted = run(pair, true);
  assert.equal(penetration(...fitted, 0), undefined);
  assert.deepEqual(fitted, run(pair.slice().reverse(), true).reverse());
});
test("lot scale is bounded and each source appears once per tile", () => {
  const data = JSON.parse(readFileSync("src/game/objects/lotFit.json", "utf8"));
  for (const rows of Object.values(data)) {
    assert.equal(new Set(rows.map((row) => row[0])).size, rows.length);
    for (const row of rows)
      assert.ok(row.every(Number.isFinite) && row[6] >= 0.82 && row[6] <= 1 && row[0] > 0);
  }
});
test("a brass door does not lock the entire c11_9 house as a temple", () => {
  const pairs = readFileSync("fleet/part6/w7/overlap.csv", "utf8").split("\n");
  const row = pairs.find((r) => r.startsWith("z15,c11_9,b253,") && r.includes(",z15,c11_9,b254,"));
  assert.ok(row);
  const fields = row.split(",");
  assert.equal(fields[3], "doors.panel.carved.temple_brass_double");
  assert.ok(+fields[8] > 4);
  assert.equal(+fields[9], 0);
  assert.equal(fields[10], "false");
  const temples = pairs.filter((r) => r.includes(",heritage.temple."));
  assert.ok(temples.length > 0);
  for (const row of temples) {
    const cols = row.split(",");
    if (cols[3].startsWith("heritage.temple.")) assert.equal(cols[10], "true");
    if (cols[7].startsWith("heritage.temple.")) assert.equal(cols[11], "true");
  }
});

test("hillside kits have level storeys, a closed downhill foundation and a door at grade", async () => {
  const { bake, recipes, hf } = await import("./map-input.mjs");
  const { alignFrontages } = await import("../../../src/game/objects/frontage.ts");
  const { fitTerraces } = await import("../../../src/game/objects/terraces.ts");
  const { carriagewayLinks } = await import("../../../src/engine/roadJoints.ts");
  const ground = (x, z) => hf.groundMeshHeightAt(x, z);
  const tile = bake(JSON.parse(readFileSync("public/world/part2/z15/chunks/c10_10.json","utf8")));
  alignFrontages(tile, recipes, ground, carriagewayLinks);
  fitTerraces(tile, recipes, ground);
  const plan = JSON.parse(readFileSync("src/game/objects/lotFit.json","utf8"));
  assert.equal(applyLayout(tile, recipes, ground, plan), plan[tile.key].length);
  for (const id of [183,189,190,196]) {
    const [core, roof] = tile.terraces.get(id);
    assert.ok(Math.abs(core.y + core.h / 2 - roof.y) < .03);
    const levels = new Set();
    let doors = 0;
    for (const g of tile.layers[0].groups) {
      const m = g.matrices;
      g.sources.forEach((source,i) => {
        if (source !== id) return;
        const k = i*16 + 12;
        const grade = ground(m[k], m[k+2]);
        if (g.recipeId.startsWith("doors.")) {
          doors++;
          assert.ok(Math.abs(m[k+1]-grade)<.55, id+" threshold "+(m[k+1]-grade));
        }
        if (g.recipeId.startsWith("walls_gates.wall.")) {
          levels.add(m[k+1].toFixed(3));
          assert.ok(core.y - core.h/2 <= grade, id+" foundation");
        }
      });
    }
    assert.equal(doors,1);
    assert.ok(levels.size>=2 && levels.size<=3);
  }
});

test("grade correction catches a 16 cm buried doorway without shifting its lintel", () => {
  const door = part("doors.test", 1, 0, -.16, 0);
  const home = chunk("c0_1", door);
  home.terraces = new Map([[1, []]]);
  const catalog = new Map([["doors.test", { bbox: [1, 2.25, .1] }]]);
  assert.equal(applyLayout(home, catalog, () => 0, { c0_1: [[1, 1, 0, 0, .5, 0, 1]] }), 1);
  assert.ok(Math.abs(door.matrices[13] + .04) < 1e-5);
  assert.ok(Math.abs(door.matrices[13] + 2.25 * door.matrices[5] - 2.09) < 1e-5);
});
