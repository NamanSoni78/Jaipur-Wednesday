import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { faceGantry, gantry } from "../../../src/game/objects/citySigns.ts";
import { compactShell } from "../../../src/game/objects/shellFaces.ts";

const source = JSON.parse(
  readFileSync("public/assets/objects/catalog/handmade_z26/" + gantry + ".json", "utf8"),
);
const base = 379;
function signs(parts) {
  const quads = [];
  for (const p of parts.filter((t) => t.op === "box")) {
    const [x, y, z] = p.pos;
    for (const sign of p.mirror === "x" ? [1, -1] : [1]) {
      const g = new T.BoxGeometry(...p.size).translate(sign * x, y, z);
      g.setAttribute(
        "aStyle",
        new T.BufferAttribute(new Uint16Array(g.attributes.position.count).fill(base + p.mat), 1),
      );
      quads.push(g);
    }
  }
  return mergeGeometries(quads);
}
test("two clear boards face each approach in all three gantry LODs", () => {
  for (const parts of [source.parts, source.lod1, source.lod2]) {
    const g = signs(parts);
    const n = g.index.count;
    assert.equal(faceGantry(g, base), true);
    assert.equal(g.index.count, n - 72);
    assert.equal(compactShell(g), 48);
    assert.equal(faceGantry(g, base), false);
    const { position: p, normal, aStyle } = g.attributes;
    for (const x of [-1, 1])
      for (const z of [-1, 1]) {
        const face = [];
        for (let i = 0; i < p.count; i++) {
          assert.notEqual(aStyle.getX(i), base + 3);
          if (
            aStyle.getX(i) === base + 2 &&
            z * normal.getZ(i) > 0.99 &&
            z * p.getZ(i) > 0.29 &&
            x * p.getX(i) > 0
          )
            face.push(new T.Vector3().fromBufferAttribute(p, i));
        }
        assert.equal(face.length, 4);
        const b = new T.Box3().setFromPoints(face);
        assert.ok(Math.abs(b.max.x - b.min.x - 5.2) < 0.0001);
        assert.ok(Math.abs(b.max.y - b.min.y - 1.55) < 0.0001);
        assert.ok(Math.abs(b.max.z - z * 0.31) < 0.0001);
      }
  }
});
test("a different sign kit cannot lose quads or change style addresses", () => {
  const g = signs(source.parts.filter((t) => t.pos[1] !== 6.72));
  const old = g.index,
    bytes = g.attributes.aStyle.array.slice();
  assert.equal(faceGantry(g, base), false);
  assert.equal(g.index, old);
  assert.deepEqual(g.attributes.aStyle.array, bytes);
});
