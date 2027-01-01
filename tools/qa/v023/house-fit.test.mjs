import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { lotFrame, contains, doorwayAxis, inscribe } from "./house-fit.mjs";
import { fitShells, shellWitness } from "../../../src/game/objects/houseShell.ts";
import { penetration } from "../../../src/game/objects/frontage.ts";

test("a courtyard indentation is not buildable even if all four outer corners fit", () => {
  const p = lotFrame([0, 0, 900, 0, 900, 900, 540, 900, 540, 380, 360, 380, 360, 900, 0, 900], 0, 0);
  assert.equal(contains(p.poly, { ...p, w: 4, d: 4 }, 0.08), false);
  const r = inscribe(p, { x: 1.8, z: 4.5 }, []);
  assert.ok(r && contains(p.poly, r, 0.12));
});

test("face the nearest road, respect a shared boundary and retry an uphill footprint", () => {
  const p = lotFrame([0, 0, 1000, 0, 1000, 840, 0, 840], 0, 0);
  const road = { x: 12, z: 4, c: 1, s: 0, w: 3, d: 13 };
  const front = doorwayAxis(p, [road], { s: 0, c: -1 });
  assert.ok(front.s > 0.99);
  const neighbour = { x: 2, z: 2, c: 1, s: 0, w: 2, d: 5 };
  const r = inscribe(front, { x: 6, z: 4 }, [road, neighbour], (a) => a.w <= 3.2);
  assert.ok(r && r.w <= 3.2);
  assert.ok(!penetration(r, road, 0.16) && !penetration(r, neighbour, 0.16));
  assert.equal(
    inscribe(front, { x: 6, z: 4 }, [], () => false),
    undefined,
  );
});

function street() {
  const ids = [
    "walls_gates.wall.pink",
    "interior_arch.wall.base",
    "rooftop.tank.a",
    "heritage.haveli.court.corner.a",
  ];
  const recipes = new Map(
    ids.map((id) => [id, { bbox: id.includes("corner") ? [2.54, 3.3, 2.54] : [1, 1, 1] }]),
  );
  const groups = ids.map((recipeId, i) => ({
    recipeId,
    count: 1,
    matrices: Float32Array.of(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 4, 10 + i, 4, 1),
    colors: Float32Array.of(1, 1, 1),
    sources: Uint32Array.of(176),
  }));
  const chunk = {
    key: "c13_15",
    totalPlacements: 4,
    layers: [{ groups, sphere: [4, 10, 4, 25], totalInstances: 4 }],
  };
  const check = ids.reduce((v, id, i) => v + shellWitness(id, 4, 10 + i, 4), 0) & 65535;
  const row = [176, 4, check, 400, 400, 0, 590, 604, 1000, 960, 330, 2, 3];
  return { chunk, row, project: (detail = true) => fitShells(chunk, recipes, [row], 0, 0, detail) };
}
test("a changed placement, missing fixture or existing terrace leaves its source intact", () => {
  const { chunk, project } = street();
  chunk.terraces = new Map([[176, []]]);
  assert.equal(project(), undefined);
  delete chunk.terraces;
  const groups = chunk.layers[0].groups;
  groups[0].matrices[12] += 0.13;
  assert.equal(project(), undefined);
  groups[0].matrices[12] = 4;
  groups.pop();
  assert.equal(project(), undefined);
});
test("the first two LODs share a supported cistern and an unobstructed corner-house portal", () => {
  const { chunk, project } = street(),
    before = structuredClone(chunk);
  const near = project(),
    far = project(false);
  assert.deepEqual(near.entries, far.entries);
  assert.equal(near.entries[0].key, "c13_15/176");
  assert.equal(near.visual.totalPlacements, 2);
  assert.equal(near.walls.filter((w) => w.finish === "jamb").length, 2);
  assert.ok(far.walls.length < near.walls.length);
  for (const result of [near, far]) {
    const [tank, arc] = result.visual.layers[0].groups;
    const roof = result.walls[1];
    assert.ok(Math.abs(tank.matrices[13] - (roof.y + roof.h / 2)) < 0.01);
    const m = arc.matrices;
    for (const z of [-0.76, 0.96]) assert.ok(Math.abs(m[12] + m[8] * z - 4) > 1);
    assert.ok(m[14] - 0.76 * m[2] > 7.02); // exposed post supporting the return
  }
  assert.deepEqual(chunk, before);
});
test("survey output has a unique source per chunk and agrees with the house totals", () => {
  const plans = JSON.parse(readFileSync("src/game/objects/housePlans.json"));
  const report = JSON.parse(readFileSync("fleet/part6/w7/house-shells.json"));
  const rows = Object.values(plans).flat();
  assert.equal(rows.length, report.fitted);
  assert.equal(rows.filter((r) => r[12] & 2).length, report.entrances);
  assert.ok(rows.length > 12000);
  for (const list of Object.values(plans)) {
    assert.equal(new Set(list.map((r) => r[0])).size, list.length);
    for (const r of list)
      assert.ok(r.every(Number.isInteger) && r[6] >= 256 && r[7] >= 256 && r[8] > r[9] && r[10] >= 284);
  }
});
