#!/usr/bin/env node
/**
 * v015 UV trace — build one real building through the actual worker and
 * dump every wall strip's (world Y, v-range, texel rows) so we can see
 * exactly which texel rows of the facade atlas each floor samples.
 */
"use strict";
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const zlib = require("zlib");

const ROOT = path.resolve(__dirname, "..", "..");
const WORLD = path.join(ROOT, "public", "world");
const CHUNK = process.argv[2] || "c13_13";
const IDX = parseInt(process.argv[3] || "341", 10);
const m = /^c(\d+)_(\d+)$/.exec(CHUNK);
const CI = parseInt(m[1]), CJ = parseInt(m[2]);

function harnessFetch(url) {
  const mm = /c(\d+)_(\d+)\.json\.gz$/.exec(String(url));
  if (!mm) return Promise.reject(new Error("unexpected URL " + url));
  const file = path.join(WORLD, "chunks", "c" + mm[1] + "_" + mm[2] + ".json.gz");
  const buf = fs.readFileSync(file);
  const ab = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength);
  return Promise.resolve({ status: 200, ok: true, arrayBuffer: () => Promise.resolve(ab) });
}

function loadWorker() {
  const ctx = {
    outbox: [], errors: [],
    self: {
      location: { href: "http://localhost:3000/workers/chunkWorker.js" },
      postMessage(msg) { ctx.outbox.push(msg); },
      onmessage: null,
    },
  };
  const sandbox = {
    self: ctx.self, console, URL, TextDecoder, Blob, Response,
    DecompressionStream, fetch: harnessFetch,
  };
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(path.join(ROOT, "public/workers/chunkWorker.js"), "utf8"),
    sandbox, { filename: "chunkWorker.js" });
  return ctx;
}

async function buildAndWait(ctx, msg, timeoutMs) {
  const n0 = ctx.outbox.length;
  const t0 = Date.now();
  const p = ctx.self.onmessage({ data: msg });
  if (p && p.catch) p.catch((e) => ctx.errors.push(e));
  while (ctx.outbox.length === n0 && ctx.errors.length === 0 && Date.now() - t0 < (timeoutMs || 60000)) {
    await new Promise((r) => setTimeout(r, 5));
  }
  if (ctx.errors.length) throw ctx.errors[0];
  if (ctx.outbox.length === n0) throw new Error("timeout");
  return ctx.outbox[ctx.outbox.length - 1];
}

async function main() {
  const manifest = JSON.parse(fs.readFileSync(path.join(WORLD, "manifest.json"), "utf8"));
  const atlas = JSON.parse(fs.readFileSync(path.join(WORLD, "atlas", "atlas.json"), "utf8"));
  const chunk = JSON.parse(zlib.gunzipSync(
    fs.readFileSync(path.join(WORLD, "chunks", `${CHUNK}.json.gz`))).toString("utf8"));

  const b = (chunk.b || [])[IDX];
  if (!b) { console.error(`no building idx ${IDX}`); process.exit(1); }
  console.log(`building idx=${IDX} t=${b.t} g=${b.g} f=${b.f} h=${(b.h || 200) / 100}m`);

  const hm = fs.readFileSync(path.join(WORLD, "heightmap.bin"));
  const heightBuffer = hm.buffer.slice(hm.byteOffset, hm.byteOffset + hm.byteLength);

  const ctx = loadWorker();
  const initP = ctx.self.onmessage({
    data: {
      type: "init", heightBuffer,
      hMin: manifest.heightmap.hMin, res: manifest.heightmap.res,
      worldSizeM: manifest.worldSizeM, manifest, atlas,
    },
  });
  if (initP && initP.catch) initP.catch((e) => { throw e; });

  const done = await buildAndWait(ctx, { type: "build", i: CI, j: CJ, ring: 1 });
  const B = done.buildings;
  const pos = B.pos, uv = B.uv, idx = B.idx;

  // locate our building's strips: footprint world polygon
  const CS = manifest.chunkSizeM, SZ = manifest.sizeM;
  const X0 = -SZ / 2 + CS * CI, Z0 = -SZ / 2 + CS * CJ;
  const pts = b.p.map((v, k) => (k % 2 === 0 ? X0 + v / 100 : Z0 + v / 100));
  const xs = pts.filter((_, k) => k % 2 === 0), zs = pts.filter((_, k) => k % 2 === 1);
  const minX = Math.min(...xs), maxX = Math.max(...xs);
  const minZ = Math.min(...zs), maxZ = Math.max(...zs);

  const tilePx = atlas.tilePx || 512;
  const gridPx = (atlas.facades && atlas.facades.gridPx) || 4096;
  const rowsN = Math.round(gridPx / tilePx);
  const tile = atlas.facades.tiles[b.t || "pink_plain"];

  const spans = new Map();
  for (let q = 0; q < idx.length; q += 6) {
    const i0 = idx[q], i1 = idx[q + 2];
    const wx = pos[i0 * 3], wz = pos[i0 * 3 + 2];
    if (wx < minX - 1 || wx > maxX + 1 || wz < minZ - 1 || wz > maxZ + 1) continue;
    const ya = pos[i0 * 3 + 1], yb = pos[i1 * 3 + 1];
    const va = uv[i0 * 2 + 1], vb = uv[i1 * 2 + 1];
    const lo = Math.min(ya, yb), hi = Math.max(ya, yb);
    const key = lo.toFixed(2) + ":" + hi.toFixed(2);
    if (!spans.has(key)) {
      spans.set(key, { ylo: lo, yhi: hi, v: [Math.min(va, vb), Math.max(va, vb)], n: 0 });
    }
    spans.get(key).n++;
  }
  const stripList = [...spans.values()].sort((a, b2) => b2.ylo - a.ylo);
  console.log(`building wall quads spans: ${stripList.length} distinct y-ranges`);
  for (const s of stripList.slice(0, 14)) {
    const tileY0 = tile.y / rowsN;
    const rowTop = Math.round((1 - (tileY0 + s.v[1])) * gridPx);
    const rowBot = Math.round((1 - (tileY0 + s.v[0])) * gridPx);
    const inTile = ((s.v[0] - tileY0) * rowsN).toFixed(2);
    console.log(
      `  y ${s.ylo.toFixed(1)}..${s.yhi.toFixed(1)}m (${(s.yhi - s.ylo).toFixed(1)}m)  v ${s.v[0].toFixed(4)}..${s.v[1].toFixed(4)}  tileRow(frac) ${inTile}/8  texels ${rowBot}..${rowTop}  quads=${s.n}`);
  }
}

main().catch((e) => { console.error(e); process.exit(1); });
