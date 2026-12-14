#!/usr/bin/env node
import { strict as assert } from "node:assert";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { crc32 } from "node:zlib";
import ts from "typescript";
import { evaluate_recipe, Terrain } from "../../../src/wasm/pkg/jw_chunk.js";
import * as oracle from "./oracle.mjs";
import { openPack, mergedBytes } from "./packed.mjs";
import { checkTextures } from "./textures.mjs";

const asset = openPack(process.argv[2]);
const { generation, pageSize, recipes, sourceCount, sourcePages, catalogOnly } = asset.manifest;
const compare = (actual, expected, name) => {
  const a = oracle.bytes(actual),
    b = oracle.bytes(expected);
  if (!a.equals(b)) {
    const i = a.findIndex((v, j) => v !== b[j]);
    throw Error(
      name + " mismatch at byte " + (i < 0 ? a.length : i) + " (" + a.length + " vs " + b.length + ")",
    );
  }
};

// Authoring round-trip includes provenance, optional unknown fields, original
// PNGs and JSON whitespace. Only render data uses a lossy texture format.
const sources = new Set();
for (let i = 0; i < sourcePages; i++) {
  const data = asset.pack("source-" + i);
  assert.equal(data.toString("ascii", 0, 4), "JWPK");
  assert.equal(data.readUInt16LE(4), 1);
  assert.equal(data.readUInt16LE(6), 4);
  assert.equal(data.readUInt32LE(8), generation);
  assert.equal(data.readUInt32LE(12), i);
  assert.equal(data.readUInt32LE(16), data.length - 24);
  assert.equal(data.readUInt32LE(20), crc32(data.subarray(24)));
  let p = 24;
  while (p < data.length) {
    const a = data.readUInt32LE(p),
      b = data.readUInt32LE(p + 4);
    p += 8;
    const file = data.toString("utf8", p, p + a);
    assert.match(file, /^public\/(world|assets\/objects)\/[\w./ -]+$/);
    assert(!file.includes("..") && !sources.has(file));
    sources.add(file);
    p += a;
    compare(data.subarray(p, p + b), readFileSync(file), file);
    p += b;
  }
  assert.equal(p, data.length);
}
assert.equal(sources.size, sourceCount);
console.log("Source bytes PASS", sources.size, "files");

const input = oracle.ids.map(oracle.recipe);
assert.equal(input.length, recipes);
assert.equal(asset.catalog.length, recipes);
let styleBase = 1;
for (const [i, r] of input.entries()) {
  const meta = asset.catalog[i];
  assert.equal(r.id, meta.id);
  assert.equal(meta.styleBase, styleBase);
  assert.equal(meta.hasVariants, !!r.variants?.length);
  assert.deepEqual(meta.bbox, r.bbox);
  assert.deepEqual(meta.materials, r.materials);
  assert.deepEqual(meta.anchors, r.anchors ?? null);
  assert.deepEqual(meta.tags, r.tags);
  styleBase += r.materials.length;
}
const vectors = JSON.parse(readFileSync("rust/crates/jw-geo/tests/vectors.json", "utf8"));
for (const v of vectors) {
  const data = oracle.geometryBytes(oracle.evaluateGeometry(v.recipe, v.lod));
  assert.equal(crc32(data), v.crc32);
  compare(evaluate_recipe(Buffer.from(JSON.stringify(v.recipe)), v.lod), data, "fixture " + v.recipe.id);
}
console.log("Operation vectors PASS", vectors.length);
for (const lod of [0, 1, 2]) {
  const hash = createHash("sha256");
  for (let i = 0; i < recipes; i += pageSize) {
    const page = asset.page(lod, i / pageSize);
    const ids = [];
    const merged = [];
    for (let index = i; index < Math.min(i + pageSize, recipes); index++) {
      const recipe = input[index],
        tag = recipe.id + " LOD" + lod;
      const geom = oracle.evaluateGeometry(recipe, lod);
      const expected = oracle.geometryBytes(geom);
      compare(page.geometry(index), expected, "native " + tag);
      const file = oracle.objects + "/catalog/" + recipe.category + "/" + recipe.id + ".json";
      compare(evaluate_recipe(readFileSync(file), lod), expected, "WASM " + tag);
      hash.update(expected);
      ids.push(index);
      merged.push(mergedBytes(index, recipe, geom, asset.catalog[index].styleBase));
    }
    compare(
      page.build(Uint32Array.from(ids)),
      Buffer.concat([oracle.u32([ids.length]), ...merged]),
      "GPU buckets page " + i,
    );
    page.free();
  }
  console.log("Native, WASM and merged buffers PASS LOD" + lod, recipes, hash.digest("hex"));
}

if (!catalogOnly) {
  const hash = createHash("sha256");
  const keys = [...oracle.sources.keys()].sort();
  assert.deepEqual(asset.manifest.chunks, keys);
  let placements = 0,
    ranges = 0;
  const table = oracle.table(input);
  for (const key of keys) {
    const p = oracle.placements(key);
    placements += p.length;
    const reference = await oracle.bakeChunk(key, p, table);
    const expected = oracle.batchBytes(reference);
    const bytes = asset.pack(key);
    const actual = asset.decode(key, bytes);
    // Strip worker-only distance bounds and independently compute the
    // maximum reach from the JS loader's exact sphere and range formulas.
    const packed = asset.resident(key, bytes);
    const u = new Uint32Array(packed.buffer, packed.byteOffset, packed.byteLength / 4);
    const f = new Float32Array(packed.buffer, packed.byteOffset, packed.byteLength / 4);
    const [cx, cz] = key
      .slice(1)
      .split("_")
      .map((v) => Number(v) * 400 - 3800);
    let at = 2,
      start = 0;
    const slices = [];
    for (let l = 0; l < u[1]; l++) {
      const groups = u[at + 2];
      at += 7;
      for (let g = 0; g < groups; g++) {
        const [w, h, d] = input[u[at++]].bbox;
        const count = u[at++];
        slices.push(packed.subarray(4 * start, 4 * at));
        const reach = f[at++];
        start = at;
        let far = 0;
        for (let j = 0; j < count; j++, at += 16) {
          const r =
            0.5 *
            Math.hypot(
              w * Math.hypot(f[at], f[at + 2]),
              h * f[at + 5],
              d * Math.hypot(f[at + 8], f[at + 10]),
            );
          const offset = Math.hypot(f[at + 12] - cx, f[at + 14] - cz);
          far = Math.max(far, offset + Math.max(95, r * 190) * 1.08 + r + 1);
        }
        assert(reach >= far && reach - far < 0.4, key + " nonconservative reach " + reach + " vs " + far);
        at += 3 * count;
        ranges++;
      }
    }
    assert.equal(at + p.length, u.length);
    slices.push(packed.subarray(4 * start, 4 * at));
    for (const layer of reference.layers) {
      for (const g of layer.groups) {
        compare(u.subarray(at, at + g.count), g.sources, "provenance " + key);
        at += g.count;
      }
    }
    assert.equal(at, u.length);
    compare(Buffer.concat(slices), expected, "worker with reach " + key);
    compare(actual, expected, "chunk " + key);
    hash.update(actual);
  }
  assert.equal(placements, asset.manifest.placements);
  console.log("Worker bounds, provenance and canonical bytes PASS", ranges, "groups");
  console.log(
    "WASM transforms, tints, layers and bounds PASS",
    keys.length,
    "chunks",
    placements,
    "placements",
    hash.digest("hex"),
  );

  const js = ts.transpileModule(readFileSync("src/engine/heightfield.ts", "utf-8"), {
    compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
  }).outputText;
  const { Heightfield } = await import("data:text/javascript;base64," + Buffer.from(js).toString("base64"));
  const raw = readFileSync("public/world/heightmap.bin");
  const h = new Heightfield(Uint8Array.from(raw).buffer, 1024, 8000);
  const terrain = Terrain.from_pack(asset.pack("height"), generation);
  const points = [
    [-4000, -4000],
    [4000, 4000],
    [-4001, 3900],
    [12000, -6000],
    [0, 0],
    [150, 53],
    [1974.9, -2305.1],
    [-990, 3358],
    [1485, 2221],
    [-326, 539],
    [1400, 1477],
  ];
  let seed = 0x20261212;
  const next = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296 - 0.5) * 8000;
  for (let i = 0; i < 4096; i++) points.push([next(), next()]);
  for (const [x, z] of points) {
    assert.equal(terrain.height(x, z), h.heightAt(x, z));
    for (const n of [51, 26]) assert.equal(terrain.surface(x, z, 400, n), h.groundMeshHeightAt(x, z, 400, n));
  }
  const lattice = h.lattice(1000);
  assert.equal(Buffer.compare(Buffer.from(terrain.lattice(1000).buffer), Buffer.from(lattice.buffer)), 0);
  const spans = [],
    queries = [];
  for (let i = 0; i < 512; i++) {
    const x = next() / 19 - 1000,
      z = next() / 19 + 3400,
      a = next() / 20;
    const w = 3 + (i % 8),
      d = [5, 10][i % 2];
    spans.push(x, z, Math.cos(a), Math.sin(a), w, d);
    queries.push(x, h.heightAt(x, z) + (i % 6) / 20, z, a * (180 / Math.PI), w, 0.04, d);
  }
  const boxes = Float64Array.from(spans);
  for (const edge of [128, 256, 512, 768]) {
    const mask = h.roadMask(-1200, 3200, edge, boxes);
    const compiled = terrain.road_mask(-1200, 3200, edge, boxes);
    assert.equal(Buffer.compare(compiled, mask), 0);
  }
  const samples = Float64Array.from(queries);
  const expected = h.grades(samples),
    actual = terrain.grade(samples);
  assert.equal(actual.length, expected.length);
  for (let i = 0; i < actual.length; i++) assert.ok(Math.abs(actual[i] - expected[i]) < 1e-9);
  console.log("Grade PASS", lattice.length, "mesh vertices, four mask sizes and 512 rotated footprints");
  terrain.free();
  console.log("Height PASS", points.length, "queries × bilinear, 51 and 26");
}
await checkTextures(asset, sources);
console.log("JWPK parity PASS");
