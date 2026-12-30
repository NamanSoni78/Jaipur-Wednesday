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

import { stripMixedShell } from "../../../src/game/objects/shellFaces.ts";

test("opaque box culling works on either side of an unrelated curved water tank", () => {
  const tank = new T.CylinderGeometry(.3,.3,.8,12).translate(0,1.1,0);
  for (const slot of [0,1,2]) {
    const parts = [new T.BoxGeometry(), new T.BoxGeometry().translate(1,0,0)];
    parts.splice(slot,0,tank);
    const g = mergeGeometries(parts);
    const old = g.index.count;
    assert.equal(stripMixedShell(g),4);
    assert.equal(g.index.count,old-12);
    const start = slot*24;
    const ids = Array.from(g.index.array).filter(i=>i>=start && i<start+tank.attributes.position.count);
    assert.deepEqual(ids, Array.from(tank.index.array,i=>i+start));
  }
});

test("a movable pier can neither hide another face nor lose a face of its own", () => {
  const g = boxes([cube(0),cube(1),cube(2)]);
  const old = g.index;
  assert.equal(stripMixedShell(g,[[1,0,0]]),0);
  assert.equal(g.index,old);
  assert.equal(stripMixedShell(g,[[0,0,0]]),4);
  assert.equal(g.index.count,96);
});

test("incomplete quads and rotated or separated boxes do not seal a wall", () => {
  const g = boxes([cube(0),cube(1)]);
  // Two triangles that share an edge but leave a gap in the +Y face.
  g.index.array.set([8,10,9,8,10,11],12);
  assert.equal(stripMixedShell(g),0);
  assert.equal(stripMixedShell(boxes([cube(0),cube(1.00001)])),0);
  assert.equal(stripMixedShell(boxes([cube(0),cube(1)]).rotateY(.001)),0);
});
