import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { bake, recipes, hf } from "./map-input.mjs";
import { parallelLanes } from "../../../src/game/objects/parallelLanes.ts";

const highway = "roads.seg.4l_14m_5m_median";
const feeder = "roads.seg.2l_7m_5m_dashed";
const piece = (ref, x, z, src, rotY = 0) => ({
  ref,
  pos: [x, 0, z],
  src,
  rotY,
});
function make(ps) {
  const tile = bake({ chunk: "test", placements: ps });
  for (const g of tile.layers[0].groups)
    g.colors = new Float32Array(g.count * 3).fill(0.5);
  return tile;
}
const main = Array.from({ length: 8 }, (_, i) =>
  piece(highway, 0, 5 * i, "rd0", 180),
);
const side = Array.from({ length: 8 }, (_, i) =>
  piece(i === 2 ? feeder : highway, 11, 5 * i, "rd1"),
);
test("a mixed feeder clears the through lanes without duplicating pieces", () => {
  const tile = make([...main, ...side].reverse());
  assert.equal(
    parallelLanes(tile, recipes, () => 0),
    8,
  );
  const groups = tile.layers[0].groups;
  assert.equal(
    groups.reduce((n, g) => n + g.count, 0),
    16,
  );
  for (const g of groups)
    for (let i = 0; i < g.count; i++) {
      const change = g.sources[i] === 0x80000002;
      assert.equal(g.recipeId, change ? feeder : highway);
      assert.ok(
        Math.abs(g.matrices[16 * i + 12] - (change ? 11.48 : 0)) < 1e-5,
      );
      assert.equal(g.colors[3 * i], 0.5);
    }
  assert.equal(
    parallelLanes(tile, recipes, () => 0),
    0,
  );
});
test("no inference from cross traffic, unrelated roads, decks or incomplete runs", () => {
  for (const ps of [
    [...main, ...side.slice(1, 5)],
    [...main, ...side.map((p) => ({ ...p, rotY: 90 }))],
    [...main, ...side.map((p) => ({ ...p, pos: [16, 0, p.pos[2]] }))],
    [...main, ...side.map((p) => ({ ...p, pos: [11, 3, p.pos[2]] }))],
    [...main, ...side, piece("roads.seg.4l_14m_10m_zebra", 11, 40, "rd1")],
    [...main, ...side, ...main.map((p) => ({ ...p, src: "rd2" }))],
  ]) {
    const tile = make(ps),
      prior = structuredClone(tile);
    assert.equal(
      parallelLanes(tile, recipes, () => 0),
      0,
    );
    assert.deepEqual(tile, prior);
  }
});
test("west highway keeps one median and closes each of the 20 feeder seams", () => {
  const raw = JSON.parse(
    readFileSync("public/world/part2/z29/chunks/c7_17.json", "utf8"),
  );
  const tile = make(raw.placements);
  assert.equal(
    parallelLanes(tile, recipes, (x, z) => hf.groundMeshHeightAt(x, z)),
    21,
  );
  const spans = [];
  for (const g of tile.layers[0].groups)
    for (let i = 0; i < g.count; i++) {
      if (g.sources[i] !== 0x8000001e || !g.recipeId.startsWith("roads.seg."))
        continue;
      assert.equal(g.recipeId, feeder);
      const m = g.matrices,
        k = i * 16;
      spans.push(
        [-1, 1].map((sign) => [
          m[k + 12] + sign * 2.5 * m[k + 8],
          m[k + 14] + sign * 2.5 * m[k + 10],
        ]),
      );
    }
  assert.equal(spans.length, 21);
  spans.sort((a, b) => a[0][0] - b[0][0]);
  for (let j = 1; j < spans.length; j++) {
    const [x, z] = spans[j - 1][1],
      [u, v] = spans[j][0];
    assert.ok(Math.hypot(x - u, z - v) < 0.001);
  }
});
