import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync, readdirSync } from "node:fs";
import { bake, hf } from "./map-input.mjs";
import { paintedApproach } from "./pavement-audit.mjs";
import { markedRoads } from "../../../src/engine/markedRoads.ts";
import { clearRoadSurface } from "../../../src/game/objects/streetSurface.ts";
const read = (p) => JSON.parse(readFileSync(p));
test("a steep street needs a continuous run of paint along its centre", () => {
  const g = { cl: 6, metres: 5, a: { x: 0, z: 0 }, c: 1, s: 0, length: 21 };
  const paint = [2, 7, 12, 17].map((z) => ({ x: 0.1, z, c: -1, s: 0, mark: true }));
  assert.ok(paintedApproach(g, paint));
  for (const wrong of [{ mark: false }, { c: 0, s: 1 }, { x: 1 }])
    assert.ok(
      !paintedApproach(
        g,
        paint.map((p) => ({ ...p, ...wrong })),
      ),
    );
  assert.ok(!paintedApproach(g, [paint[0], paint[3]]));
  assert.ok(!paintedApproach({ ...g, cl: 2 }, paint));
});
test("sidewalk replacement preserves every paint anchor on both highway LODs", () => {
  const dir = "public/world/part2/z26/chunks/";
  const grade = (x, z) => hf.groundMeshHeightAt(x, z);
  const plan = read("src/engine/avenuePlan.json");
  const overlays = read("src/game/objects/streetOverlays.json");
  let removed = 0;
  for (const file of readdirSync(dir)
    .sort()
    .filter((f) => /^c\d+_\d+\.json$/.test(f))) {
    const chunk = bake(read(dir + file));
    for (const g of chunk.layers[0].groups) g.colors = new Float32Array(3 * g.count);
    const cuts = overlays[chunk.key]?.filter((k) => k % 8 === 5);
    if (!cuts?.length) continue;
    const spans = () => [true, false].map((near) => markedRoads(chunk, grade, near, plan[chunk.key])?.spans);
    const before = spans();
    removed += clearRoadSurface(chunk, cuts, grade);
    assert.deepEqual(spans(), before, chunk.key);
  }
  assert.ok(removed > 0);
});
