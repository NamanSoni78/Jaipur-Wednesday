import test from "node:test";
import assert from "node:assert/strict";
import { carriagewayLinks, junctionAprons } from "../../../src/engine/roadJoints.ts";
import { alignFrontages } from "../../../src/game/objects/frontage.ts";

const line = (x, z, width = 14, sign = 1) => [x, z, sign, 0, width, 10];
const connect = (...boxes) => carriagewayLinks(Float64Array.from(boxes.flat()));
test("Tonk highway continues at full width past a narrow inset", () => {
  const a = (14.1 * Math.PI) / 180;
  const link = connect([972.89, 3655.47, Math.cos(a), Math.sin(a), 15, 10], line(978, 3676, 5), [
    980.51,
    3685.72,
    Math.cos(a),
    Math.sin(a),
    15,
    10,
  ]);
  assert.equal(link.length, 6);
  assert.equal(link[4], 15);
  assert.ok(link[5] > 21 && link[5] < 23);
});
test("reversed direction across a seam, parallel service lane and veto", () => {
  const a = line(1, 385),
    b = line(1, 415, 14, -1);
  assert.deepEqual(
    connect(a, b),
    connect(b, a).map((n, i) => (i === 2 || i === 3 ? -n || 0 : n)),
  );
  assert.equal(connect(a, line(9, 415)).length, 0);
  assert.equal(carriagewayLinks(Float64Array.from([...a, ...b]), () => true).length, 0);
});
test("long links require aligned pavement on both halves", () => {
  const a = line(0, 0),
    b = line(0, 53),
    c = line(0, 14, 5);
  assert.equal(connect(a, b, c).length, 0);
  assert.equal(connect(a, b, c, line(0, 39, 7))[4], 14);
  assert.equal(connect(a, b, c, line(5, 39, 7)).length, 0);
});
test("highway apron reaches a confirmed T intersection", () => {
  const boxes = Float64Array.from([...line(0, 0), 0, 12, 0, 1, 7, 10]);
  assert.equal(junctionAprons(boxes).length, 18);
});
function site(recipeId, x, id = 1, y = 0, z = 70) {
  return {
    recipeId,
    count: 1,
    sources: [id],
    matrices: Float32Array.from([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]),
    reach: 10,
  };
}
function run(groups, ground = () => 0) {
  const recipes = new Map(
    groups.map(({ recipeId: id }) => [
      id,
      { id, bbox: [6, 8, 6], slab: id.startsWith("roads.") ? [10, 0.05, 10] : null },
    ]),
  );
  return alignFrontages(
    { key: "c10_10", layers: [{ groups, sphere: [0, 0, 0, 12] }] },
    recipes,
    ground,
    carriagewayLinks,
  );
}
const shop = "city.bldg.shop",
  road = "roads.seg.main";
test("street clearance moves an attached sign and shell together", () => {
  const a = site(shop, 57),
    sign = site("lights.sign", 55);
  assert.equal(run([site(road, 50), a, sign]).roadResolved, 1);
  assert.ok(a.matrices[12] > 58 && a.matrices[12] < 59);
  assert.equal(a.matrices[12] - sign.matrices[12], 2);
  assert.ok(sign.reach > 10);
});
test("do not push into a neighbour, a cliff, or another chunk", () => {
  for (const [groups, ground] of [
    [[site(shop, 57), site(road, 50), site("zone.landmark.palace", 63, 2)]],
    [[site(shop, 57), site(road, 50)], (x) => (x > 58 ? 1 : 0)],
    [[site(shop, 397), site(road, 390)]],
    [[site(shop, 57, 0), site(road, 50)]],
  ]) {
    assert.equal(run(groups, ground).moved, 0);
  }
});
test("a protected neighbour stays put and a small floating shell is seated", () => {
  const fixed = site("zone.landmark.temple", 55, 2),
    shell = site(shop, 60, 1, 0.2);
  const stats = run([fixed, shell]);
  assert.equal(stats.buildingResolved, 1);
  assert.equal(fixed.matrices[12], 55);
  assert.ok(shell.matrices[13] < 0 && shell.matrices[13] > -0.06);
});
