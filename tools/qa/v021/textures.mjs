import { strict as assert } from "node:assert";
import sharp from "sharp";
import { read } from "three/addons/libs/ktx-parse.module.js";
import { decode_atlas } from "../../../src/wasm/pkg/jw_chunk.js";

// Decode base levels independently. Measure only visible colour, since RGB
// behind fully transparent alpha is intentionally unconstrained in BC7.
// BC7 partitions 0–15. Rows are four texels each, read least significant bit first.
const partitions = [
  0xcccc, 0x8888, 0xeeee, 0xecc8, 0xc880, 0xfeec, 0xfec8, 0xec80, 0xc800, 0xffec, 0xfe80, 0xe800, 0xffe8,
  0xff00, 0xfff0, 0xf000,
];
const weights = {
  2: [0, 21, 43, 64],
  3: [0, 9, 18, 27, 37, 46, 55, 64],
  4: [0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64],
};
export function decodeBC7(data, n) {
  const out = new Uint8Array(n * n * 4);
  let bit = 0;
  const bits = (k) => {
    const i = bit >> 3;
    const v = ((data[i] | (data[i + 1] << 8)) >>> (bit & 7)) & ((1 << k) - 1);
    bit += k;
    return v;
  };
  const values = new Uint8Array(16);
  const indices = new Uint8Array(16);
  for (let y = 0; y < n; y += 4)
    for (let x = 0; x < n; x += 4) {
      let mode = 0;
      while (mode < 8 && bits(1) === 0) mode++;
      assert(mode === 6 || mode === 5 || mode === 4 || mode === 1);
      const count = mode === 1 ? 4 : 2;
      const code = mode === 1 ? bits(6) : 0;
      assert(code < partitions.length);
      if (mode === 5 || mode === 4) assert.equal(bits(mode === 4 ? 3 : 2), 0);
      for (let c = 0; c < 4; c++)
        for (let j = 0; j < count; j++) {
          if (mode === 4) {
            const v = bits(c === 3 ? 6 : 5);
            values[4 * j + c] = c === 3 ? (v << 2) | (v >> 4) : (v << 3) | (v >> 2);
          } else
            values[4 * j + c] = mode === 1 ? (c === 3 ? 255 : bits(6)) : bits(mode === 5 && c === 3 ? 8 : 7);
        }
      if (mode === 1 || mode === 6) {
        const p = [bits(1), bits(1)];
        for (let j = 0; j < count; j++) {
          for (let c = 0; c < (mode === 6 ? 4 : 3); c++) {
            const q = 4 * j + c;
            values[q] = values[q] * 2 + p[mode === 1 ? j >> 1 : j];
          }
        }
      }
      if (mode !== 6 && mode !== 4)
        for (let j = 0; j < count; j++)
          for (let c = 0; c < 3; c++) {
            const v = values[4 * j + c];
            values[4 * j + c] = (v << 1) | (v >> 6);
          }
      const size = mode === 6 ? 4 : mode === 1 ? 3 : 2;
      for (let i = 0; i < 16; i++)
        indices[i] = weights[size][bits(size - Number(!i || (mode === 1 && i === 15)))];
      for (let i = 0; i < 16; i++) {
        const row = y + (i >> 2),
          col = x + (i & 3);
        const index = 4 * (row * n + col);
        const base = mode === 1 ? ((partitions[code] >> i) & 1) * 8 : 0;
        for (let c = 0; c < 4; c++) {
          const w =
            c === 3 && mode === 4
              ? weights[3][bits(i ? 3 : 2)]
              : mode === 5 && c === 3
                ? weights[2][bits(i ? 2 : 1)]
                : indices[i];
          if (row < n && col < n)
            out[index + c] = ((64 - w) * values[base + c] + w * values[base + 4 + c] + 32) >> 6;
        }
      }
      assert.equal(bit % 128, 0);
    }
  assert.equal(bit, data.length * 8);
  return out;
}
function compareBC7(data, n, source, stats) {
  const out = decodeBC7(data, n);
  for (let i = 0; i < out.length; i += 4) {
    const alpha = source[i + 3],
      decoded = out[i + 3];
    stats.alpha += (decoded - alpha) ** 2;
    stats.disagreements += Number(decoded >= 115 !== alpha >= 115);
    stats.texels++;
    if (!alpha) continue;
    for (let j = 0; j < 3; j++) stats.rgb += (out[i + j] - source[i + j]) ** 2;
    stats.count += 3;
  }
}
export async function checkTextures(asset, sources) {
  let total = 0;
  const visited = new Set();
  const stats = { rgb: 0, count: 0, alpha: 0, texels: 0, disagreements: 0 };
  for (const t of asset.manifest.textures) {
    const { edge, names, bytes, mips } = t;
    const data = decode_atlas(asset.pack("a" + edge), asset.manifest.generation, edge);
    const ktx = read(data);
    assert.equal(ktx.vkFormat, 146);
    assert.equal(ktx.dataFormatDescriptor[0].colorModel, 134);
    assert.equal(ktx.dataFormatDescriptor[0].transferFunction, 2);
    assert.equal(ktx.pixelWidth, edge);
    assert.equal(ktx.pixelHeight, edge);
    assert.equal(ktx.layerCount, names.length);
    assert.equal(ktx.levels.length, Math.log2(edge) + 1);
    assert.equal(names[0], "");
    assert.deepEqual(
      ktx.levels.map((l) => l.levelData.byteLength),
      mips,
    );
    assert.equal(
      bytes,
      mips.reduce((a, b) => a + b),
    );
    for (const [index, len] of mips.entries())
      assert.equal(len, Math.ceil((edge >> index) / 4) ** 2 * 16 * names.length);
    total += bytes;
    for (let layer = 1; layer < names.length; layer++) {
      const file = "public/assets/objects/tex/" + names[layer] + ".png";
      assert(sources.has(file) && !visited.has(file));
      visited.add(file);
      const raw = await sharp(file).flip().ensureAlpha().raw().toBuffer();
      assert.equal(raw.length, edge * edge * 4);
      const stride = edge * edge;
      compareBC7(ktx.levels[0].levelData.subarray(layer * stride, (layer + 1) * stride), edge, raw, stats);
    }
  }
  const expected = [...sources].filter(
    (p) => p.startsWith("public/assets/objects/tex/") && p.endsWith(".png"),
  );
  assert.equal(expected.length, visited.size);
  const psnr = 10 * Math.log10((255 ** 2 * stats.count) / stats.rgb);
  console.log(
    "KTX2 BC7",
    visited.size,
    "PNGs",
    total,
    "GPU bytes",
    psnr.toFixed(2),
    "dB visible RGB PSNR",
    (stats.alpha / stats.texels) ** 0.5,
    "alpha RMSE",
    stats.disagreements,
    "cutout disagreements /",
    stats.texels,
  );
  assert(psnr >= 30 && stats.disagreements === 0, "BC7 quality regression");
  if (!asset.manifest.catalogOnly) await checkTerrain(asset);
}

async function checkTerrain(asset) {
  const root = "public/world/atlas/";
  const rgba = (name) =>
    sharp(root + name + ".png")
      .flip()
      .ensureAlpha()
      .raw()
      .toBuffer();
  for (const [key, srgb, layers, item] of [
    ["color", true, 6, 512],
    ["normals", false, 2, 513],
  ]) {
    const tile = asset.manifest.terrain[key];
    assert.equal(tile.item, item);
    assert.equal(tile.edge, 512);
    assert.equal(tile.layers, layers);
    const file = read(decode_atlas(asset.pack("a" + item), asset.manifest.generation, item));
    assert.equal(file.pixelWidth, 512);
    assert.equal(file.pixelHeight, 512);
    assert.equal(file.layerCount, layers);
    assert.equal(file.vkFormat, srgb ? 146 : 145);
    assert.equal(file.dataFormatDescriptor[0].transferFunction, srgb ? 2 : 1);
    assert.equal(file.levels.length, 10);
    assert.deepEqual(
      file.levels.map((l) => l.levelData.byteLength),
      tile.mips,
    );
    assert.equal(
      tile.bytes,
      tile.mips.reduce((a, b) => a + b, 0),
    );
    for (const [i, len] of tile.mips.entries())
      assert.equal(len, Math.ceil((512 >> i) / 4) ** 2 * 16 * layers);
    const atlas = await rgba(srgb ? "ground_atlas" : "ground_normal");
    assert.equal(atlas.length, 2048 * 2048 * 4);
    const scores = [];
    for (let layer = 0; layer < layers; layer++) {
      const source = !srgb && layer === 1 ? await rgba("water_normal") : Buffer.alloc(512 * 512 * 4);
      assert.equal(source.length, 512 * 512 * 4);
      if (srgb || layer === 0) {
        const i = srgb ? layer : 2;
        const left = (i % 4) * 512,
          bottom = (i >> 2) * 512;
        for (let row = 0; row < 512; row++) {
          const start = ((bottom + row) * 2048 + left) * 4;
          atlas.copy(source, row * 2048, start, start + 2048);
        }
      }
      const stride = 512 * 512;
      const stats = { rgb: 0, count: 0, alpha: 0, texels: 0, disagreements: 0 };
      compareBC7(file.levels[0].levelData.subarray(layer * stride, (layer + 1) * stride), 512, source, stats);
      assert.equal(stats.disagreements, 0);
      scores.push(10 * Math.log10((255 ** 2 * stats.count) / stats.rgb));
    }
    console.log(
      "KTX2 BC7 terrain",
      key,
      tile.bytes,
      "GPU bytes, per-layer PSNR dB",
      scores.map((v) => v.toFixed(2)).join(" "),
    );
    assert(
      scores.every((v) => v > 30),
      "terrain quality regression",
    );
  }
}
