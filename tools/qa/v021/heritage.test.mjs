import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { prepareSandstone } from "../../../src/engine/heritage.ts";

test("area 3 sandstone faces wind outward without moving a landmark or altering its colors", async () => {
  const loader = new GLTFLoader();
  for (const filename of ["hawa_mahal", "jantar_misra", "jantar_samrat", "jantar_jaiprakash"]) {
    const data = readFileSync("public/world/heroes/a3_" + filename + ".glb");
    const gltf = await loader.parseAsync(
      data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength),
      "",
    );
    const mesh = gltf.scene.children[0],
      g = mesh.geometry;
    const { position: p, color } = g.attributes;
    const old = { index: g.index.array.slice(), position: p.array.slice(), colors: color.array.slice() };
    const palace = filename === "hawa_mahal";
    const count = prepareSandstone(g, palace);
    assert.ok(count > 0, filename);
    const n = g.attributes.normal;
    if (palace) {
      assert.ok(count >= 204);
      assert.equal(n.getX(0), -1);
      assert.equal(n.getX(4), 1);
      assert.equal(n.getZ(8), -1);
      assert.equal(n.getY(16), 1);
      let surfaces = 0;
      for (let i = 0; i < p.count; i++) if (g.attributes.aScreen.getZ(i) > 0) surfaces++;
      assert.equal(surfaces, 85 * 4);
    }
    const changed = g.index.array.reduce((sum, v, i) => sum + Number(v !== old.index[i]), 0);
    assert.equal(changed, 8 * count);
    assert.deepEqual(p.array, old.position);
    assert.deepEqual(color.array, old.colors);
    assert.equal(prepareSandstone(g, palace), 0);
  }
});
