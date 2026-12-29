import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync } from "node:fs";
import { bake, hf } from "./map-input.mjs";
import { tonkMetro } from "../../../src/engine/metro.ts";

const data = JSON.parse(
  readFileSync("public/world/part2/z30/chunks/c12_19.json"),
);
const grade = (x, z) => hf.groundMeshHeightAt(x, z);
function fixture() {
  const city = bake(data);
  const layer = city.layers[0];
  layer.layer = "buildings";
  layer.totalInstances = data.placements.length;
  const g = layer.groups.find((g) => g.recipeId.includes("metro_viaduct_pier"));
  return { city, layer, g };
}
test("Tonk viaduct joins seven spans above the measured road without modifying the cached kit", () => {
  const { city, layer, g } = fixture();
  const { blocks, visual, spans, soffit } = tonkMetro(city, grade);
  assert.equal(spans.length, 7);
  assert.equal(blocks.length, 82);
  assert.equal(layer.totalInstances - visual.layers[0].totalInstances, 8);
  assert.ok(layer.groups.includes(g));
  assert.ok(!visual.layers[0].groups.includes(g));
  for (const [i, a] of spans.entries()) {
    for (let j = -50; j <= 50; j++) {
      const t = (j * a.d) / 100;
      assert.ok(soffit - grade(a.x + a.s * t, a.z + a.c * t) > 7.2);
    }
    if (!i) continue;
    const b = spans[i - 1];
    assert.ok(
      Math.hypot(
        a.x - (a.s * a.d) / 2 - b.x - (b.s * b.d) / 2,
        a.z - (a.c * a.d) / 2 - b.z - (b.c * b.d) / 2,
      ) < 0.001,
    );
  }
});
test("leave partial, displaced or steep alignments untouched", () => {
  const { city, g } = fixture();
  assert.equal(
    tonkMetro(city, (_, z) => z),
    undefined,
  );
  g.matrices[12] += 50;
  assert.equal(tonkMetro(city, grade), undefined);
  g.count--;
  assert.equal(tonkMetro(city, grade), undefined);
});
