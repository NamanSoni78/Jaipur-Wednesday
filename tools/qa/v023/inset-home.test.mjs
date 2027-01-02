import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync } from "node:fs";
import { insetHome, lotFrame, contains } from "./house-fit.mjs";
import { penetration } from "../../../src/game/objects/frontage.ts";

test("the fallback grows only into the connected pocket around its wall", () => {
  const site = lotFrame([0, 0, 880, 0, 880, 800, 0, 800], 0, 0);
  const anchor = { x: 3, z: 4 };
  const road = { x: 1, z: 4, w: 1.52, d: 8, c: 1, s: 0 };
  const other = { x: 7, z: 4, w: 1.1, d: 6, c: 1, s: 0 };
  let last;
  const room = insetHome(site, anchor, [road, other], (r) => {
    last = r;
    return r.d < 2.1;
  });
  assert.ok(room && room.w >= 1.28 && room.d >= 1.28);
  assert.equal(room, last);
  assert.ok(contains(site.poly, room, 0.12));
  for (const b of [road, other]) assert.ok(!penetration(room, b, 0.16));
  assert.equal(insetHome(site, anchor, [{ ...road, w: 4.8 }]), undefined);
  assert.equal(
    insetHome(site, anchor, [], () => false),
    undefined,
  );
  assert.equal(insetHome(site, { x: 20, z: 12 }, []), undefined);
});
test("all houses including deferred sites are accounted for exactly once", () => {
  const report = JSON.parse(readFileSync("fleet/part6/w7/house-shells.json"));
  const plans = JSON.parse(readFileSync("src/game/objects/housePlans.json"));
  const city = JSON.parse(readFileSync("fleet/part6/w7/city-check.json"));
  assert.equal(report.fitted + Object.values(report.reject).reduce((a, b) => a + b, 0), report.surveyed);
  assert.ok(report.inset > 0 && report.facades > 0 && report.inset >= report.facades);
  for (const [key, rows] of Object.entries(plans)) {
    assert.equal(rows.length, city[key].houses);
    assert.equal(rows.filter((r) => r[12] & 2).length, city[key].entries);
  }
});
