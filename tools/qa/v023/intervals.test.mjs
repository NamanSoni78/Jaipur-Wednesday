import { readFileSync } from "node:fs";
import test from "node:test";
import assert from "node:assert/strict";
import { intervalViews } from "./intervals.mjs";
test("every flagged section gets a finite in-world camera facing its midpoint", () => {
  const rows = JSON.parse(readFileSync("fleet/part6/w7/city-check.json"));
  const views = intervalViews(rows);
  assert.equal(Object.keys(views).length, rows.summary.intervals);
  for (const [name, { interval }] of Object.entries(views)) {
    const [, i, j, k] = name.split("_");
    const [, a, b, c, d] = rows[i + "_" + j].gaps[k];
    const [x, z, h, bearing, pitch] = interval;
    assert.ok(interval.every(Number.isFinite) && Math.max(Math.abs(x), Math.abs(z)) <= 3995);
    const theta = (bearing * Math.PI) / 180;
    const l = h / Math.tan((-pitch * Math.PI) / 180);
    assert.ok(
      Math.hypot(x + l * Math.sin(theta) - (a + c) / 2, z - l * Math.cos(theta) - (b + d) / 2) < 0.1,
      name,
    );
  }
});
