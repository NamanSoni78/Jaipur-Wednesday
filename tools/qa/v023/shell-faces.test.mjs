import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { stripBuriedFaces } from "../../../src/game/objects/shellFaces.ts";

function boxes(parts) {
  return mergeGeometries(parts.map(p => new T.BoxGeometry(...p.size).translate(...p.pos)));
}
const cube = (x, size = 1) => ({ op: "box", size: [size,size,size], pos: [x,0,0] });

test("sealed party walls disappear while an exterior seam or gap stays intact", () => {
  for (const [x, removed] of [[0,0], [1,4], [1.0001,0]]) {
    const parts = [cube(0), cube(x)];
    const g = boxes(parts);
    assert.equal(stripBuriedFaces(g, parts), removed);
    assert.equal(g.index.count, 72 - removed * 3);
  }
});
test("a hidden cube can be culled but a projecting window keeps its exposed front", () => {
  const hidden = [cube(0, 3),cube(0)];
  assert.equal(stripBuriedFaces(boxes(hidden), hidden), 12);
  const window = [cube(0, 3),cube(1.5)];
  assert.equal(stripBuriedFaces(boxes(window), window), 2);
  window[1].rot = [0, 1, 0];
  assert.equal(stripBuriedFaces(boxes(window), window), 0);
});
test("Ramganj retains each street-facing pane and its complete roof outline", () => {
  const recipe = JSON.parse(readFileSync(
    "public/assets/objects/catalog/handmade_z22/handmade_z22.building.ramganj_bazaar_bay.a.json","utf8"));
  assert.equal(recipe.lod2.length, 1);
  const g = boxes(recipe.parts);
  const removed = stripBuriedFaces(g, recipe.parts);
  assert.ok(removed > 0);
  const kept = new Set(g.index.array);
  const windowIds = recipe.parts.flatMap((p, i) =>
    recipe.materials[p.mat].emissive && p.pos[2] > 2 ? [i] : []);
  assert.ok(windowIds.length);
  for (const i of windowIds) {
    for (let v=16;v<20;v++) assert.ok(kept.has(i*24+v));
  }
  const y = g.attributes.position;
  assert.equal(Math.max(...Array.from(kept, i => y.getY(i))), Math.fround(recipe.bbox[1]));
});

test("packing keeps every drawn vertex and normalized style value in triangle order", async () => {
  const { compactShell } = await import("../../../src/game/objects/shellFaces.ts");
  const parts = [cube(0), cube(1)];
  const g = boxes(parts);
  g.setAttribute("style", new T.BufferAttribute(Uint8Array.from({length:48}, (_, i) => i * 5), 1, true));
  stripBuriedFaces(g, parts);
  const stream = () => Array.from(g.index.array, i => Object.values(g.attributes).flatMap(
    a => Array.from(a.array.slice(i*a.itemSize,(i+1)*a.itemSize))));
  const before = stream();
  assert.equal(compactShell(g), 8);
  assert.equal(g.attributes.style.normalized, true);
  assert.deepEqual(stream(), before);
  assert.equal(compactShell(g), 0);
});
