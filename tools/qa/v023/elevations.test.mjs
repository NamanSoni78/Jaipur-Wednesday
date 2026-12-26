import { test } from "node:test";
import assert from "node:assert/strict";
import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { finishElevations } from "../../../src/game/objects/elevations.ts";
const recipe = { id: "city.bldg.house", bbox: [6, 9, 6], materials: [{}, { emissive: "#ffaa42" }] };
function fixture() {
  const boxes = [new T.BoxGeometry(6, 9, 6).translate(0, 4.5, 0)];
  for (let j = 0; j < 35; j++)
    boxes.push(new T.BoxGeometry(0.15, 0.33, 0.12).translate((j % 7) * 0.5, 1 + Math.floor(j / 7), 3.08));
  const g = mergeGeometries(boxes);
  g.setAttribute(
    "aStyle",
    new T.Uint16BufferAttribute(new Uint16Array(g.attributes.position.count).fill(12), 1),
  );
  return g;
}
test("only broad ground contacts extend below the mesh and original fronts stay untouched", () => {
  const g = fixture(),
    { position: p } = g.attributes;
  const initial = p.array.slice();
  finishElevations(g, recipe, 12);
  const { position: q } = g.attributes;
  let feet = 0;
  for (let i = 0; i < p.count; i++) {
    assert.equal(initial[i * 3], q.getX(i));
    assert.equal(initial[i * 3 + 2], q.getZ(i));
    if (initial[i * 3 + 1] === q.getY(i)) continue;
    assert.equal(initial[i * 3 + 1], 0);
    assert.ok(q.getY(i) < -0.9);
    feet++;
  }
  assert.ok(feet > 0);
  for (let i = p.count; i < q.count; i++) assert.ok(q.getZ(i) < 3);
});
test("windows use the existing palette, face outwards and fit the per-LOD budget", () => {
  const g = fixture(),
    initial = g.index.count;
  finishElevations(g, recipe, 12);
  assert.ok(g.index.count > initial && g.index.count <= initial * 1.035);
  const { position, normal, aStyle } = g.attributes;
  const point = (i) => new T.Vector3().fromBufferAttribute(position, i);
  for (let i = initial; i < g.index.count; i += 3) {
    const [a, b, c] = g.index.array.slice(i, i + 3);
    const dir = point(b)
      .sub(point(a))
      .cross(point(c).sub(point(a)))
      .normalize();
    assert.ok(dir.dot(new T.Vector3().fromBufferAttribute(normal, a)) > 0.99);
    assert.equal(aStyle.getX(a), (i - initial) % 12 < 6 ? 13 : 12);
  }
  const index = g.index;
  finishElevations(g, recipe, 12);
  assert.equal(g.index, index);
});
test("never add windows to a landmark, a road, or a wall with no pane material", () => {
  for (const r of [
    { ...recipe, id: "city.bldg.temple" },
    { ...recipe, id: "roads.seg.main" },
    { ...recipe, materials: [{}] },
  ]) {
    const g = fixture(),
      initial = g.index;
    finishElevations(g, r, 12);
    assert.equal(g.index, initial);
  }
});
