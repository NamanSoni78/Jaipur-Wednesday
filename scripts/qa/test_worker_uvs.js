#!/usr/bin/env node
/**
 * test_worker_uvs.js — BUG-0011 wall-UV QA harness (work order WO-B, V0.1.1)
 *
 * Runs the REAL chunk worker (public/workers/chunkWorker.js — plain classic
 * worker source, evaluated unmodified inside a `vm` sandbox with `self` /
 * `postMessage` / `fetch` stubs) on REAL world data (heightmap.bin,
 * manifest.json, atlas/atlas.json, chunks/c13_13.json.gz) and asserts that
 * every emitted building wall quad samples the facade atlas legally:
 *
 *   1. all 4 uv pairs of a quad land inside ONE facade tile of the atlas
 *      grid — u wraps mod 1 every facadeTileWorldWidthM (4 m);
 *   2. all 4 v coords sit inside ONE floor band (floorsPerTile = 2, so one
 *      band = 0.5 of tile v; floorM = 3.2);
 *   3. the quad's v span <= one band;
 *   4. the per-quad index pattern stays [i+1, i, i+2,  i, i+3, i+2];
 *   5. a tall building shows the 2-floor v-band pattern repeat
 *      ([0..0.5), [0.5..1), [0..0.5), ...) stacked at 3.2 m per floor.
 *
 * Node stdlib only (fs, path, zlib, vm). No network, no dev server, no git.
 *
 * Usage:
 *   node scripts/qa/test_worker_uvs.js [workerPath] [i] [j] [ring]
 *   (workerPath is optional and auto-detected; defaults: the real
 *    public/workers/chunkWorker.js, chunk c13_13, ring 1)
 *
 * Prints a stats table and ends with "UV QA: PASS" (exit 0) or
 * "UV QA: FAIL <reason>" (exit 1).
 */
"use strict";

const fs = require("fs");
const path = require("path");
const vm = require("vm");
const zlib = require("zlib");

const ROOT = path.resolve(__dirname, "..", "..");
const WORLD = path.join(ROOT, "public", "world");
// args: [workerPath] [i] [j] [ring] — workerPath only when it is an existing
// .js file, so "node test_worker_uvs.js 13 13 1" also works without a path
const ARGS = process.argv.slice(2);
const WORKER =
  ARGS.length > 0 && ARGS[0].endsWith(".js") && fs.existsSync(ARGS[0])
    ? path.resolve(ARGS.shift())
    : path.join(ROOT, "public", "workers", "chunkWorker.js");
const CI = ARGS[0] !== undefined ? parseInt(ARGS[0], 10) : 13;
const CJ = ARGS[1] !== undefined ? parseInt(ARGS[1], 10) : 13;
const RING = ARGS[2] !== undefined ? parseInt(ARGS[2], 10) : 1;

const FLOOR_M = 3.2; // atlas.json params.floorM — mirrors the worker constants
const TILE_W_M = 4.0; // atlas.json params.facadeTileWorldWidthM
const EPS = 1e-6;
const BAND_EPS = 1e-6; // relative (tile-v fraction) tolerance for shared band-edge pixels
// world-space eps when locating the demo wall column. Worker output pos is a
// Float32Array: quantization at |x| ~ 4000 m is up to ~2.4e-4, so match well
// above that but far below the 1 cm footprint-data granularity.
const MATCH_EPS = 0.005;

/* ----------------------------- worker sandbox ----------------------------- */

// the real worker fetches CHUNKS_URL + "c<i>_<j>.json.gz"; serve the real
// gzipped chunk file straight from disk
function harnessFetch(url) {
  const m = /c(\d+)_(\d+)\.json\.gz$/.exec(String(url));
  if (!m) return Promise.reject(new Error("harness fetch stub: unexpected URL " + url));
  const file = path.join(WORLD, "chunks", "c" + m[1] + "_" + m[2] + ".json.gz");
  if (!fs.existsSync(file)) {
    return Promise.resolve({ status: 404, ok: false, arrayBuffer: () => Promise.resolve(new ArrayBuffer(0)) });
  }
  const buf = fs.readFileSync(file);
  const ab = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength);
  return Promise.resolve({ status: 200, ok: true, arrayBuffer: () => Promise.resolve(ab) });
}

function loadWorker(workerPath) {
  const ctx = {
    outbox: [],
    errors: [],
    self: {
      location: { href: "http://localhost:3000/workers/chunkWorker.js" },
      postMessage(msg) {
        ctx.outbox.push(msg);
      },
      onmessage: null,
    },
  };
  const sandbox = {
    self: ctx.self,
    console,
    URL,
    TextDecoder,
    Blob,
    Response,
    DecompressionStream,
    fetch: harnessFetch,
  };
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(workerPath, "utf8"), sandbox, { filename: workerPath });
  if (typeof ctx.self.onmessage !== "function") {
    throw new Error("worker source did not install self.onmessage");
  }
  return ctx;
}

// fire-and-forget (init posts no reply)
function call(ctx, msg) {
  const p = ctx.self.onmessage({ data: msg });
  if (p && typeof p.catch === "function") p.catch((e) => ctx.errors.push(e));
}

// post a build message and wait for the worker's {type:"done"} reply
async function buildAndWait(ctx, msg, timeoutMs) {
  const n0 = ctx.outbox.length;
  const t0 = Date.now();
  call(ctx, msg);
  while (ctx.outbox.length === n0 && ctx.errors.length === 0 && Date.now() - t0 < (timeoutMs || 60000)) {
    await new Promise((r) => setTimeout(r, 5));
  }
  if (ctx.errors.length > 0) throw ctx.errors[0];
  if (ctx.outbox.length === n0) throw new Error("timeout: worker posted no done message");
  return ctx.outbox[ctx.outbox.length - 1];
}

/* ------------------------------ chunk helpers ------------------------------ */

function ringArea(pts) {
  let a = 0;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    a += pts[j][0] * pts[i][1] - pts[i][0] * pts[j][1];
  }
  return a / 2;
}

// tallest / most-floors building of the chunk, with world-space footprint
function pickDemoBuilding(chunk, X0, Z0) {
  let best = null;
  for (const b of chunk.b || []) {
    const p = b.p || [];
    if (p.length < 6) continue;
    const hM = (b.h || 200) / 100;
    const floors = b.f || Math.max(1, Math.round(hM / FLOOR_M)); // same formula as the worker
    if (!best || floors > best.floors || (floors === best.floors && hM > best.hM)) {
      const pts = [];
      for (let k = 0; k + 1 < p.length; k += 2) pts.push([X0 + p[k] / 100, Z0 + p[k + 1] / 100]);
      best = { hM, floors, pts };
    }
  }
  return best;
}

/* ---------------------------------- main ---------------------------------- */

async function main() {
  const failures = [];
  const check = (ok, label, detail) => {
    console.log("  [ " + (ok ? "ok" : "FAIL") + " ] " + label + (ok ? "" : " — " + (detail || "")));
    if (!ok) failures.push(label + (detail ? " (" + detail + ")" : ""));
    return ok;
  };

  // real inputs
  const manifest = JSON.parse(fs.readFileSync(path.join(WORLD, "manifest.json"), "utf8"));
  const atlas = JSON.parse(fs.readFileSync(path.join(WORLD, "atlas", "atlas.json"), "utf8"));
  const chunkPath = path.join(WORLD, "chunks", "c" + CI + "_" + CJ + ".json.gz");
  const chunk = JSON.parse(zlib.gunzipSync(fs.readFileSync(chunkPath)).toString("utf8"));
  const hmFile = fs.readFileSync(path.join(WORLD, "heightmap.bin"));
  const heightBuffer = hmFile.buffer.slice(hmFile.byteOffset, hmFile.byteOffset + hmFile.byteLength);

  // facade tile grid geometry — mirrors initAtlas() in the worker
  const tilePx = atlas.tilePx || 512;
  const facadeGridPx = (atlas.facades && atlas.facades.gridPx) || atlas.gridPx || 2048;
  const cols = Math.max(1, Math.round(facadeGridPx / tilePx));
  const rows = Math.max(1, Math.round(facadeGridPx / tilePx));
  const inset = 2 / facadeGridPx;
  const TW = 1 / cols;
  const TH = 1 / rows;
  const floorsPerTile = (atlas.params && atlas.params.floorsPerTile) || 2;
  const bandFrac = 1 / floorsPerTile; // v fraction of one floor band inside a tile

  console.log("=".repeat(78));
  console.log(" Jaipur Wednesday — BUG-0011 wall-UV QA (real worker, real chunk data)");
  console.log("=".repeat(78));
  console.log(" worker            : " + path.relative(ROOT, WORKER));
  console.log(
    " chunk             : c" + CI + "_" + CJ + " (ring " + RING + ")  buildings in data: " + (chunk.b || []).length,
  );
  console.log(
    " facade atlas      : " +
      facadeGridPx +
      "px grid, " +
      tilePx +
      "px tiles -> " +
      cols +
      "x" +
      rows +
      " tiles, inset " +
      inset.toFixed(6),
  );
  console.log(
    " facade layout     : floorsPerTile=" + floorsPerTile + ", floorM=" + FLOOR_M + "m, tileWidth=" + TILE_W_M + "m",
  );

  // ---- run the REAL worker: init (exactly the src/engine/chunkStreamer.ts
  // shape) then build
  const ctx = loadWorker(WORKER);
  call(ctx, {
    type: "init",
    heightBuffer,
    res: manifest.heightmap.res,
    worldSizeM: manifest.sizeM,
    manifest,
    atlas,
  });
  const done = await buildAndWait(ctx, { type: "build", i: CI, j: CJ, ring: RING });
  if (!done || done.type !== "done" || done.i !== CI || done.j !== CJ || done.ring !== RING) {
    throw new Error("unexpected done message shape: " + JSON.stringify(done && done.type));
  }

  const B = done.buildings; // walls ONLY (roof caps/gables go to the roofs mesh)
  const pos = B.pos;
  const uv = B.uv;
  const idx = B.idx;
  const quadCount = pos.length / 12;
  const X0 = -manifest.sizeM / 2 + manifest.chunkSizeM * CI;
  const Z0 = -manifest.sizeM / 2 + manifest.chunkSizeM * CJ;

  console.log("-".repeat(78));
  console.log(
    " buildings mesh    : " +
      quadCount +
      " wall quads | " +
      pos.length / 3 +
      " verts | " +
      idx.length +
      " indices",
  );
  console.log(
    " roofs mesh        : " +
      done.roofs.pos.length / 3 +
      " verts | " +
      done.roofs.idx.length +
      " indices (unchanged path)",
  );

  if (quadCount === 0) {
    // expected emittable count: valid footprints, minus the worker's ring>=3
    // tiny-building drop (footprint area < 60 m^2)
    let emittable = 0;
    for (const b of chunk.b || []) {
      const p = b.p || [];
      if (p.length < 6) continue;
      const pts = [];
      for (let k = 0; k + 1 < p.length; k += 2) pts.push([X0 + p[k] / 100, Z0 + p[k + 1] / 100]);
      if (pts.length < 3) continue;
      if (RING >= 3 && Math.abs(ringArea(pts)) < 60) continue;
      emittable++;
    }
    if (emittable === 0) {
      console.log(
        " (no buildings left to emit at ring " + RING + ": " +
          (chunk.b || []).length + " in source data, all below the emit threshold)",
      );
      console.log("UV QA: PASS");
    } else {
      console.log(
        "UV QA: FAIL worker emitted no building wall geometry (" +
          emittable + " of " + (chunk.b || []).length + " buildings in data should emit)",
      );
      process.exitCode = 1;
    }
    return;
  }

  /* ---- per-quad UV validation ---- */
  const badTile = []; // uv pairs not in one tile
  const badBand = []; // v not inside one floor band
  const badSpan = []; // v span > one band
  const badIdx = []; // index pattern broken
  const bandCounts = [0, 0];
  let vSpanMin = Infinity;
  let vSpanMax = -Infinity;
  let uMin = Infinity;
  let uMax = -Infinity;

  for (let q = 0; q < quadCount; q++) {
    const vs = [];
    const us = [];
    for (let k = 0; k < 4; k++) {
      us.push(uv[(q * 4 + k) * 2]);
      vs.push(uv[(q * 4 + k) * 2 + 1]);
    }
    // one-tile containment (u wrap correctness)
    const tx0 = Math.floor(us[0] / TW);
    const ty0 = Math.floor(vs[0] / TH);
    let oneTile = true;
    for (let k = 1; k < 4; k++) {
      if (Math.floor(us[k] / TW) !== tx0 || Math.floor(vs[k] / TH) !== ty0) oneTile = false;
    }
    if (!oneTile) badTile.push(q);
    // v span + band containment: all 4 v inside ONE floor band of the tile.
    // Band edges are SHARED pixels (band 0's top == band 1's bottom), so a
    // quad merely touching the boundary from either side is clean; only a
    // quad straddling into both bands fails.
    const vmin = Math.min.apply(null, vs);
    const vmax = Math.max.apply(null, vs);
    const span = vmax - vmin;
    if (span > bandFrac * TH + EPS) badSpan.push(q);
    if (span < vSpanMin) vSpanMin = span;
    if (span > vSpanMax) vSpanMax = span;
    const relMin = (vmin - ty0 * TH) / TH;
    const relMax = (vmax - ty0 * TH) / TH;
    let quadBand = -1;
    for (let k = 0; k < floorsPerTile; k++) {
      if (relMin >= k * bandFrac - BAND_EPS && relMax <= (k + 1) * bandFrac + BAND_EPS) {
        quadBand = k;
        break;
      }
    }
    if (quadBand < 0) badBand.push(q);
    else bandCounts[quadBand]++;
    for (const u of us) {
      if (u < uMin) uMin = u;
      if (u > uMax) uMax = u;
    }
    // index pattern [i+1, i, i+2,  i, i+3, i+2]
    const i0 = q * 4;
    const expect = [i0 + 1, i0, i0 + 2, i0, i0 + 3, i0 + 2];
    for (let k = 0; k < 6; k++) {
      if (idx[q * 6 + k] !== expect[k]) {
        badIdx.push(q);
        break;
      }
    }
  }

  console.log("-".repeat(78));
  console.log(" STATS");
  console.log(
    "   total wall quads        : " +
      quadCount +
      "  (avg " +
      (quadCount / Math.max(1, (chunk.b || []).length)).toFixed(2) +
      " per building)",
  );
  console.log(
    "   quads per floor band    : band 0 (floors 0,2,4..) = " +
      bandCounts[0] +
      "   band 1 (floors 1,3,5..) = " +
      bandCounts[1],
  );
  console.log(
    "   v-span per quad         : min " +
      vSpanMin.toFixed(5) +
      "  max " +
      vSpanMax.toFixed(5) +
      "   (limit: one band = " +
      (bandFrac * TH).toFixed(5) +
      " + " +
      EPS +
      ")",
  );
  console.log("   u range (atlas space)   : " + uMin.toFixed(5) + " .. " + uMax.toFixed(5) + "  (wrapped every " + TILE_W_M + " m)");

  /* ---- demo: tallest building, one wall column bottom -> top ---- */
  const demo = pickDemoBuilding(chunk, X0, Z0);
  const demoLines = [];
  let demoCountOk = false;
  let demoStackOk = false;
  let demoBandsOk = false;
  // ring 3+ RDP-simplifies footprints (0.3 m), so exact vertex matching for
  // the demo column is only reliable at rings 1-2
  const demoEligible = RING < 3;
  if (demo && demoEligible) {
    const ring2 = ringArea(demo.pts) < 0 ? demo.pts.slice().reverse() : demo.pts; // mirrors the worker
    let eBest = 0;
    let bestLen = -1;
    for (let e = 0; e < ring2.length; e++) {
      const a = ring2[e];
      const c = ring2[(e + 1) % ring2.length];
      const L = Math.hypot(c[0] - a[0], c[1] - a[1]);
      if (L > bestLen) {
        bestLen = L;
        eBest = e;
      }
    }
    const a = ring2[eBest];
    const c = ring2[(eBest + 1) % ring2.length];
    const dx = (c[0] - a[0]) / bestLen;
    const dz = (c[1] - a[1]) / bestLen;
    const segs = Math.max(1, Math.ceil(bestLen / TILE_W_M)); // mirrors the fix
    const segLen = bestLen / segs;
    const expA = [a[0], a[1]];
    const expB = [a[0] + dx * segLen, a[1] + dz * segLen];
    const column = [];
    for (let q = 0; q < quadCount; q++) {
      if (
        Math.abs(pos[q * 12] - expA[0]) < MATCH_EPS &&
        Math.abs(pos[q * 12 + 2] - expA[1]) < MATCH_EPS &&
        Math.abs(pos[q * 12 + 3] - expB[0]) < MATCH_EPS &&
        Math.abs(pos[q * 12 + 5] - expB[1]) < MATCH_EPS
      ) {
        column.push(q);
      }
    }
    column.sort((q1, q2) => pos[q1 * 12 + 1] - pos[q2 * 12 + 1]);
    console.log(
      "   tallest building        : h=" +
        demo.hM.toFixed(2) +
        "m, floors=" +
        demo.floors +
        " — one wall column (" +
        bestLen.toFixed(1) +
        "m edge, " +
        segs +
        " u-segment(s)), strips bottom -> top:",
    );
    const baseY = column.length ? pos[column[0] * 12 + 1] : 0;
    demoCountOk = column.length === demo.floors;
    demoStackOk = demoCountOk;
    demoBandsOk = demoCountOk;
    for (let k = 0; k < column.length; k++) {
      const q = column[k];
      const y0 = pos[q * 12 + 1];
      const y1 = pos[q * 12 + 10];
      const vs = [];
      for (let v4 = 0; v4 < 4; v4++) vs.push(uv[(q * 4 + v4) * 2 + 1]);
      const ty = Math.floor(vs[0] / TH);
      const lo = (Math.min.apply(null, vs) - ty * TH) / TH;
      const hi = (Math.max.apply(null, vs) - ty * TH) / TH;
      let band = -1;
      for (let bk = 0; bk < floorsPerTile; bk++) {
        if (lo >= bk * bandFrac - BAND_EPS && hi <= (bk + 1) * bandFrac + BAND_EPS) {
          band = bk;
          break;
        }
      }
      demoLines.push(
        "      floor " +
          k +
          "   y +" +
          (y0 - baseY).toFixed(2) +
          "m .. +" +
          (y1 - baseY).toFixed(2) +
          "m   tile-v band [" +
          lo.toFixed(2) +
          " .. " +
          hi.toFixed(2) +
          ")",
      );
      if (k < demo.floors - 1 && Math.abs(y0 - (baseY + k * FLOOR_M)) > 1e-4) demoStackOk = false;
      if (k === demo.floors - 1 && Math.abs(y1 - (baseY + demo.hM)) > 1e-4) demoStackOk = false;
      if (band !== k % 2) demoBandsOk = false;
    }
    for (const line of demoLines) console.log(line);
    if (column.length === demo.floors && demo.floors >= 4) {
      console.log("      ^ pattern repeats every 2 floors (floor 0 and floor 2 share band 0)");
    }
  } else if (demo) {
    console.log(
      "   tallest building        : h=" +
        demo.hM.toFixed(2) +
        "m, floors=" +
        demo.floors +
        " (strip-stack demo skipped at ring " +
        RING +
        ": footprints are RDP-simplified)",
    );
  }

  /* ---- checks ---- */
  console.log("-".repeat(78));
  console.log(" CHECKS");
  check(
    uv.length === (pos.length / 3) * 2 && idx.length === quadCount * 6 && pos.length % 12 === 0,
    "buildings mesh is pure wall quads (pos%12==0, uv/idx lengths consistent)",
  );
  check(
    badTile.length === 0,
    "every wall quad: all 4 uv pairs inside ONE facade tile (u wrap works)",
    badTile.length + " quads leave their tile, first: quad #" + badTile[0],
  );
  check(
    badBand.length === 0,
    "every wall quad: all 4 v coords inside ONE floor band (" + bandFrac + " of tile v)",
    badBand.length + " quads straddle a band boundary, first: quad #" + badBand[0],
  );
  check(
    badSpan.length === 0,
    "every wall quad: v span <= one floor band (" + (bandFrac * TH).toFixed(5) + " + " + EPS + ")",
    badSpan.length + " quads exceed it, first: quad #" + badSpan[0],
  );
  check(
    badIdx.length === 0,
    "index pattern per quad preserved: [i+1, i, i+2,  i, i+3, i+2]",
    badIdx.length + " quads differ, first: quad #" + badIdx[0],
  );
  if (demoEligible) {
    check(
      demoCountOk,
      "tallest building wall column has exactly floors=" + (demo ? demo.floors : "?") + " stacked strips",
      "found " + demoLines.length + " strips",
    );
    check(
      demoStackOk,
      "strips stacked at " + FLOOR_M + " m per floor, last strip closes at top (base+h)",
    );
    check(
      demoBandsOk,
      "strip v-bands alternate 0,1,0,1,... from the bottom (2-floor tile pattern repeat)",
    );
  } else {
    console.log(
      "  [skip] tallest-building strip-stack demo (ring " +
        RING +
        " RDP-simplifies footprints; per-quad UV checks above still apply)",
    );
  }

  if (failures.length === 0) {
    console.log("UV QA: PASS");
  } else {
    const reasons = failures.slice(0, 3).join("; ");
    console.log("UV QA: FAIL " + reasons + (failures.length > 3 ? " (+ " + (failures.length - 3) + " more)" : ""));
    process.exitCode = 1;
  }
}

main().catch((e) => {
  console.error("UV QA: FAIL harness error — " + (e && e.stack ? e.stack : e));
  process.exitCode = 1;
});
