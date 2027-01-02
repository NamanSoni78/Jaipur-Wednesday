import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { penetration } from "../../../src/game/objects/frontage.ts";
import { ordinaryBuilding, setback, yieldSpace } from "./setbacks.mjs";

const flat = () => 0;
const lot = (x, z = 0) => ({ x, z, w: 1, d: 1, c: 1, s: 0 });
const road = { ...lot(0), w: 3, d: 12, road: true, obstacle: true };
const rotate = (b, angle) => ({
  ...b, x: Math.cos(angle) * b.x + Math.sin(angle) * b.z,
  z: -Math.sin(angle) * b.x + Math.cos(angle) * b.z,
  c: Math.cos(angle), s: Math.sin(angle),
});

test("setbacks clear the whole rotated carriageway on the original side of the street", () => {
  for (const angle of [0, .3, -1.7, Math.PI / 2, 2.53]) {
    const a = rotate(lot(1.7), angle);
    const slabs = [road, { ...road, x: .42, z: .15 }].map(r => rotate(r, angle));
    const move = setback(a, slabs, flat);
    assert.ok(move);
    assert.deepEqual(move, setback(a, slabs.slice().reverse(), flat));
    const landed = { ...a, ...move };
    for (const b of slabs) assert.equal(penetration(landed, b, .32), undefined);
    assert.ok(move.x * a.c - move.z * a.s > 4.74);
  }
});

test("setbacks reject a grade change, an uphill corner and a blocked road edge", () => {
  const a = lot(2.8);
  assert.equal(setback(a, [road], x => x > 4 ? .6 : 0), undefined);
  assert.equal(setback(a, [road], x => x > 5 ? .29 : 0), undefined);
  assert.equal(setback(a, [road, { ...lot(5.4), d: 9 }], flat), undefined);
  assert.equal(setback(a, [road], flat, .7), undefined);
  assert.equal(setback({ ...a, start: lot(-2) }, [road], flat), undefined);
});

test("a neighbour may yield only when both landings are clear and the second move is small", () => {
  const a = { ...lot(3.55), d: 5 }, b = { ...lot(6), d: 5 };
  const group = [a, b, road];
  const near = x => group.filter(q => q !== x);
  const movable = q => q === b;
  assert.equal(setback(a, near(a), flat), undefined);
  const pair = yieldSpace(a, near, movable, flat);
  assert.ok(pair);
  const first = { ...a, ...pair.target }, second = { ...b, ...pair.second };
  assert.equal(penetration(first, second, .1), undefined);
  assert.equal(penetration(first, road, .32), undefined);
  assert.equal(penetration(second, road, .32), undefined);
  assert.ok(Math.hypot(second.x - b.x, second.z - b.z) < 2);
  assert.equal(yieldSpace(a, near, () => false, flat), undefined);
  group.push({ ...lot(8.1), d: 8, fixed: true });
  assert.equal(yieldSpace(a, near, movable, flat), undefined);
});

test("single-building eligibility preserves civic landmarks, religious sites, anonymous and split kits", () => {
  const a = { name: "area.residential.house_2f.a", source: 4, count: 1 };
  const recipe = { tags: ["building"] };
  assert.ok(ordinaryBuilding(a, recipe));
  for (const changes of [{ fixed: true }, { source: -1 }, { count: 3 }, { name: "area.bldg.shrine.a" }])
    assert.equal(ordinaryBuilding({ ...a, ...changes }, recipe), false);
  assert.equal(ordinaryBuilding(a, { tags: ["building", "landmark"] }), false);
});

test("the city audit reports both road and building clearances without trading either for new conflicts", () => {
  const scan = JSON.parse(readFileSync("fleet/part6/w7/overlap.json", "utf8"));
  assert.equal(scan.sites, 88212);
  assert.equal(scan.worse, 0);
  assert.equal(scan.after.seams, 0);
  assert.ok(scan.after.roadSites <= 680);
  assert.ok(scan.after.kioskRoadSites <= 12);
  assert.ok(scan.after.overlaps <= 36);
});
