import assert from "node:assert/strict";
import test from "node:test";
import { casterChanged, trackShadowWork } from "../../../src/engine/shadowWork.ts";

test("only live near chunks request a shadow refresh on attachment or retirement", () => {
  assert.equal(casterChanged(1, true, true), true);
  assert.equal(casterChanged(1, false, true), false);
  assert.equal(casterChanged(1, true, false), false);
  for (const ring of [2, 3]) assert.equal(casterChanged(ring, true, true), false);
});

test("shadow accounting preserves renderer totals and counts multiple views", () => {
  const render = { calls: 13, triangles: 72 };
  const shadowMap = {
    render(lights, scene, camera) {
      assert.equal(this, shadowMap);
      assert.equal(scene, "world");
      assert.equal(camera, "viewer");
      render.calls += lights.length;
      render.triangles += 48 * lights.length;
    },
  };
  const work = trackShadowWork({ info: { render }, shadowMap });
  shadowMap.render([], "world", "viewer");
  assert.deepEqual(work, { draws: 0, triangles: 0 });
  shadowMap.render([1, 2], "world", "viewer");
  render.calls += 4;
  render.triangles += 64;
  shadowMap.render([1], "world", "viewer");
  assert.deepEqual(work, { draws: 3, triangles: 144 });
  assert.deepEqual(render, { calls: 20, triangles: 280 });
});
