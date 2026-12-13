// node --experimental-strip-types --test tools/qa/v021/resolution.test.mjs
import assert from "node:assert/strict";
import test from "node:test";
import { ResolutionGovernor } from "../../../src/engine/resolution.ts";

const sample = (governor, count, cost) => {
  let changes = 0;
  for (let i = 0; i < count; i++) if (governor.sample(cost)) changes++;
  return changes;
};

test("normal cadence, one shader compile and a suspended tab keep native output", () => {
  const g = new ResolutionGovernor();
  assert.equal(sample(g, 100, 16.67), 0);
  assert.equal(g.sample(244), false);
  assert.equal(sample(g, 20, 1400), 0);
  assert.equal(sample(g, 120, 16.67), 0);
  assert.equal(g.scale, 1);
});

test("sustained pressure is bounded and recovers with hysteresis", () => {
  const g = new ResolutionGovernor();
  assert.equal(sample(g, 40, 33), 0);
  assert.equal(sample(g, 300, 33), 3);
  assert.equal(g.scale, 0.625);
  assert.equal(sample(g, 300, 16.67), 0);
  assert.equal(sample(g, 200, 16.67), 1);
  assert.equal(g.scale, 0.75);
  assert.equal(sample(g, 2000, 16.67), 2);
  g.reset();
  assert.equal(g.scale, 1);
  assert.equal(sample(g, 40, 33), 0);
});
