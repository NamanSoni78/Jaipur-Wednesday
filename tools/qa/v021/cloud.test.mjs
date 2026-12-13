import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { cloudPixels, cloudNoise } from "../../../src/engine/cloudNoise.ts";
import { cloud_field, initSync } from "../../../src/wasm/pkg/jw_chunk.js";

test("cloud field is identical in WASM and the JS fallback", () => {
  initSync({ module: readFileSync("src/wasm/pkg/jw_chunk_bg.wasm") });
  for (const seed of [0, 0x4a57, 0xffffffff]) {
    const a = cloudPixels(seed),
      b = cloud_field(seed);
    assert.equal(b.length, 256 * 256 * 4);
    assert.equal(Buffer.compare(a, b), 0);
    const map = cloudNoise(b);
    assert.equal(map.generateMipmaps, true);
    assert.equal(map.image.width, 256);
    map.dispose();
  }
});
