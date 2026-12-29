import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync, readdirSync } from "node:fs";
import { bake, hf } from "./map-input.mjs";
import { markedRoads } from "../../../src/engine/markedRoads.ts";

const dash = "roads.mark.center_white_dash_5m";
const path = "handmade_p5w21.paving.sidewalk_paver_10m.a";
const point = (ref, x, z, rotY = 0, y = 0) => ({ ref, pos: [x, y, z], rotY });
function build(data) {
  const chunk = bake(data);
  const l = chunk.layers[0];
  l.totalInstances = 0;
  for (const g of l.groups) {
    g.colors = new Float32Array(g.count * 3);
    l.totalInstances += g.count;
  }
  chunk.totalPlacements = l.totalInstances;
  return chunk;
}
const infer = (placements) =>
  markedRoads(build({ chunk: "fixture", placements }), () => 0);
test("isolated paint, crossing marks and bridge decks cannot create a street", () => {
  const base = [point(path, 8.45, 0), point(dash, 0, 0)];
  assert.equal(infer(base), undefined);
  assert.equal(infer([...base, point(dash, 0, 9, 90)]), undefined);
  assert.equal(infer([...base, point(dash, 0, 9, 0, 4)]), undefined);
  assert.equal(
    infer([point(path, 3, 0), point(dash, 0, 0), point(dash, 0, 9)]),
    undefined,
  );
});
test("require opposing traffic alignment through both halves of a turn bay", () => {
  const base = [
    point(path, 8.45, 0),
    point(path, 8.45, 24),
    point(dash, 0, 0),
    point(dash, 0, 24),
  ];
  assert.equal(infer(base), undefined);
  base.push(point(dash, 7.5, 6, 180));
  assert.equal(infer(base), undefined);
  base.push(point(dash, 7.5, 18, 180));
  const { spans } = infer(base);
  assert.equal(spans.length, 4);
  assert.ok(spans[0].axis.z + spans[0].length / 2 > 12);
  assert.ok(spans[1].axis.z - spans[1].length / 2 < 12);
});
test("keep the outer footpath and cached transforms while clearing a lane", () => {
  const chunk = build({
    chunk: "fixture",
    placements: [
      point(dash, 0, 0),
      point(dash, 0, 9),
      point(path, 0.8, 4),
      point(path, 8.45, 4),
    ],
  });
  const saved = structuredClone(chunk);
  const { visual } = markedRoads(chunk, () => 0);
  assert.deepEqual(chunk, saved);
  assert.equal(visual.totalPlacements, 3);
  assert.ok(Math.abs(visual.layers[0].groups[1].matrices[12] - 8.45) < 0.001);
});
test("Waterworks alignment and surrounding z26 tiles yield finite at-grade strips", () => {
  const dir = "public/world/part2/z26/chunks/";
  let tiles = 0,
    runs = 0,
    removed = 0;
  for (const file of readdirSync(dir).filter((f) =>
    /^c\d+_\d+\.json$/.test(f),
  )) {
    const city = build(JSON.parse(readFileSync(dir + file)));
    const r = markedRoads(city, (x, z) => hf.groundMeshHeightAt(x, z));
    if (!r) continue;
    tiles++;
    runs += r.spans.length;
    removed += city.totalPlacements - r.visual.totalPlacements;
    for (const { axis, length } of r.spans) {
      assert.ok(
        Number.isFinite(axis.x + axis.z) && length > 0 && length <= 26.65,
      );
      assert.ok(Math.abs(Math.hypot(axis.c, axis.s) - 1) < 1e-6);
    }
    if (city.key === "c2_14") assert.equal(r.spans.length, 69);
  }
  assert.deepEqual([tiles, runs, removed], [7, 349, 185]);
});
