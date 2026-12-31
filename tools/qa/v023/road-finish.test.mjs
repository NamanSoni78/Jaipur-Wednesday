import { test } from "node:test";
import assert from "node:assert/strict";
import * as T from "three";
import { roadWear } from "../../../src/game/objects/roadWear.ts";
import { retireTarDecals } from "../../../src/game/objects/roadGrid.ts";

test("binder wear is feathered, sparse and has no hard-edged tiles", () => {
  const map = roadWear();
  const { data, width } = map.image;
  const at = (x, z) => data[4 * ((x % width) + (z % width) * width) + 3];
  let feather = 0,
    marked = 0,
    abrupt = 0;
  for (let x = 0; x < width; ++x)
    for (let z = 0; z < width; ++z) {
      const alpha = at(x, z);
      if (alpha === 0) continue;
      marked++;
      if (alpha < 100) feather++;
      for (const next of [at(x + 1, z), at(x, z + 1)]) if (Math.abs(alpha - next) > 140) abrupt++;
    }
  assert.ok(marked > 2000 && feather > marked / 4);
  assert.ok(abrupt < 0.001 * marked);
  map.dispose();
});

const recipe = {
  id: "roads.seg.service_5m_10m_patched",
  materials: [
    { tex: "roads/asphalt_patched_a" },
    {},
    {},
    {},
    { tex: "roads/asphalt_fresh_a" },
    { tex: "roads/crack_net_cutout" },
  ],
};
function batch(quads) {
  const points = [],
    styles = [],
    indices = [];
  for (const [slot, w, d, rise = 0] of quads) {
    const i = styles.length;
    points.push(0, 0, 0, w, 0, 0, w, rise, d, 0, rise, d);
    indices.push(i, i + 1, i + 2, i, i + 2, i + 3);
    for (let v = 0; v < 4; v++) styles.push(371 + slot);
  }
  const g = new T.BufferGeometry();
  g.setAttribute("aStyle", new T.Uint16BufferAttribute(styles, 1));
  g.setAttribute("position", new T.Float32BufferAttribute(points, 3));
  g.setIndex(indices);
  return g;
}
test("only small planar patch quads vanish, preserving the deck, paint, raised surfaces and other cutouts", () => {
  const opaque = batch([
    [0, 5, 10],
    [4, 1.4, 0.95],
    [2, 0.1, 1],
    [4, 4, 7],
    [4, 1, 1, 0.5],
    [4, 0.95, 1.35],
  ]);
  const cutout = batch([
    [5, 1.6, 1.6],
    [1, 0.5, 0.5],
  ]);
  const buckets = { opaque, cutout };
  retireTarDecals({ ...recipe, id: "roads.seg.service_5m_10m_dashed" }, 371, buckets);
  assert.equal(opaque.index.count, 36);
  retireTarDecals(recipe, 371, buckets);
  assert.deepEqual(
    Array.from(opaque.index.array).filter((_, i) => i % 6 === 0),
    [0, 8, 12, 16],
  );
  assert.equal(buckets.cutout.index.count, 6);
  assert.equal(buckets.cutout.index.getX(0), 4);
  cutout.dispose();
  buckets.cutout = batch([[5, 1.6, 1.6]]);
  let disposed = false;
  buckets.cutout.addEventListener("dispose", () => (disposed = true));
  retireTarDecals(recipe, 371, buckets);
  assert.equal(buckets.cutout, undefined);
  assert.ok(disposed);
  assert.equal(opaque.index.count, 24);
  opaque.dispose();
});
