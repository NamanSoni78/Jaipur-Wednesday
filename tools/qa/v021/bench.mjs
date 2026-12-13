#!/usr/bin/env node
// Compare core CPU work on identical source chunks, separate from HTTPS,
// decompression, material uploads or rendering. Run parity before timing.
import { strict as assert } from "node:assert";
import { writeFileSync } from "node:fs";
import { cpus } from "node:os";
import { openPack } from "./packed.mjs";
import * as oracle from "./oracle.mjs";

const pack = openPack();
const count = Number(process.env.N || 15);
const lod = Number(process.env.LOD || 0);
const keys = (process.env.CHUNKS || "c11_15,c11_9,c12_15").split(",");
const out = {
  node: process.version,
  cpu: cpus()[0].model,
  iterations: count,
  lod,
  generation: pack.manifest.generation,
  rows: [],
};
const round = (x) => Math.round(x * 1000) / 1000;
const median = (arr) => round(arr.slice().sort((a, b) => a - b)[Math.floor(arr.length / 2)]);
const usage = process.threadCpuUsage?.bind(process) ?? process.cpuUsage.bind(process);
let checksum = 0;
for (const key of keys) {
  const p = oracle.placements(key);
  const ids = [...new Set(p.map((pl) => pl.ref))];
  const recipes = ids.map(oracle.recipe);
  const meta = oracle.table(recipes);
  const groups = new Map();
  for (const id of ids) {
    const index = oracle.recipeIndex.get(id);
    const page = Math.floor(index / pack.manifest.pageSize);
    if (!groups.has(page)) groups.set(page, []);
    groups.get(page).push(index);
  }
  const pages = [...groups].map(([no, ids]) => [pack.page(lod, no), Uint32Array.from(ids)]);
  const packed = pack.pack(key);
  let jsInstances = 0;
  async function js(geo) {
    const result = await oracle.bakeChunk(key, p, meta);
    jsInstances = result.totalPlacements;
    let bytes = 0;
    if (geo)
      for (const r of recipes) {
        const geom = oracle.evaluateGeometry(r, lod);
        bytes += geom.tris + geom.parts.length;
      }
    return bytes + jsInstances;
  }
  function wasm(geo) {
    const batch = pack.resident(key, packed);
    let bytes = batch.byteLength;
    if (geo) for (const [page, ids] of pages) bytes += page.build(ids).byteLength;
    return bytes;
  }
  const expected = oracle.batchBytes(await oracle.bakeChunk(key, p, meta));
  assert(oracle.bytes(pack.decode(key, packed)).equals(expected));
  const row = { key, placements: p.length, recipes: ids.length, pages: pages.length };
  for (const geo of [true, false]) {
    const measurements = { js: [], wasm: [] };
    const inner = geo ? 2 : 16;
    for (let i = -3; i < count; i++) {
      for (const path of i % 2 ? ["js", "wasm"] : ["wasm", "js"]) {
        const t0 = performance.now(),
          u0 = usage();
        for (let sample = 0; sample < inner; sample++) checksum += path === "js" ? await js(geo) : wasm(geo);
        const u = usage(u0);
        const dt = performance.now() - t0;
        if (i >= 0) measurements[path].push([round(dt / inner), round((u.user + u.system) / 1000 / inner)]);
      }
    }
    const summary = (index) => {
      const js = median(measurements.js.map((m) => m[index]));
      const wasm = median(measurements.wasm.map((m) => m[index]));
      return { js, wasm, speedup: round(js / wasm) };
    };
    const name = geo ? "meshAndChunk" : "chunkOnly";
    row[name] = { inner, wall: summary(0), cpu: summary(1), measurements };
    console.log(
      key,
      p.length,
      "placements",
      ids.length,
      "recipes",
      name,
      "median ms wall",
      row[name].wall,
      "CPU",
      row[name].cpu,
    );
  }
  for (const [page] of pages) page.free();
  out.rows.push(row);
}
assert(checksum > 0);
if (process.env.OUT) writeFileSync(process.env.OUT, JSON.stringify(out, null, 2) + "\n");
