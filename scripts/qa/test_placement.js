#!/usr/bin/env node
/**
 * test_placement.js — W11 BUG-0025 building placement QA harness.
 *
 * Runs the REAL chunkWorker.js across 6 hill chunks + 1 flat chunk,
 * reconstructs the EXACT rendered 51x51 ground mesh triangle height at every
 * ground-resting building's perimeter (corners + midpoints), and verifies:
 *   - max visible wall sink < 0.05 m (5 cm) across all hill chunks
 *   - max floating gap (plinth bottom above ground mesh) <= 0.05 m
 */
"use strict";

const fs = require("fs");
const path = require("path");
const vm = require("vm");
const zlib = require("zlib");

const ROOT = path.resolve(__dirname, "..", "..");
const WORLD = path.join(ROOT, "public", "world");
const WORKER = path.join(ROOT, "public", "workers", "chunkWorker.js");

function harnessFetch(url) {
  const m = /c(\d+)_(\d+)\.json\.gz$/.exec(String(url));
  if (!m) return Promise.reject(new Error("unexpected URL " + url));
  const file = path.join(WORLD, "chunks", `c${m[1]}_${m[2]}.json.gz`);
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
      postMessage(msg) { ctx.outbox.push(msg); },
      onmessage: null,
    },
  };
  const sandbox = { self: ctx.self, console, URL, TextDecoder, Blob, Response, DecompressionStream, fetch: harnessFetch };
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(workerPath, "utf8"), sandbox, { filename: workerPath });
  return ctx;
}

async function buildChunk(ctx, i, j, ring = 1) {
  const n0 = ctx.outbox.length;
  const p = ctx.self.onmessage({ data: { type: "build", i, j, ring } });
  if (p && p.catch) p.catch((e) => ctx.errors.push(e));
  while (ctx.outbox.length === n0 && !ctx.errors.length) {
    await new Promise((r) => setTimeout(r, 2));
  }
  if (ctx.errors.length) throw ctx.errors[0];
  return ctx.outbox[ctx.outbox.length - 1];
}

function makeHeightSampler(hmBuf, res, sizeM) {
  const H = new Uint16Array(hmBuf);
  const half = sizeM / 2;
  return function heightAt(wx, wz) {
    const fx = Math.max(0, Math.min(res - 1.0001, ((wx + half) / sizeM) * (res - 1)));
    const fz = Math.max(0, Math.min(res - 1.0001, ((wz + half) / sizeM) * (res - 1)));
    const cx = fx | 0, cz = fz | 0;
    const tx = fx - cx, tz = fz - cz;
    const i = cz * res + cx;
    const top = H[i] + (H[i + 1] - H[i]) * tx;
    const bot = H[i + res] + (H[i + res + 1] - H[i + res]) * tx;
    return (top + (bot - top) * tz) / 100;
  };
}

function groundMeshY(wx, wz, heightAt, chunkSize = 400, N = 51) {
  const half = 4000;
  const ci = Math.max(0, Math.min(19, Math.floor((wx + half) / chunkSize)));
  const cj = Math.max(0, Math.min(19, Math.floor((wz + half) / chunkSize)));
  const X0 = -half + ci * chunkSize;
  const Z0 = -half + cj * chunkSize;
  const step = chunkSize / (N - 1);
  const gx = Math.max(0, Math.min(N - 2, Math.floor((wx - X0) / step)));
  const gz = Math.max(0, Math.min(N - 2, Math.floor((wz - Z0) / step)));
  const lx = Math.max(0, Math.min(1, (wx - (X0 + gx * step)) / step));
  const lz = Math.max(0, Math.min(1, (wz - (Z0 + gz * step)) / step));
  const x0 = X0 + gx * step, z0 = Z0 + gz * step;
  const y00 = heightAt(x0, z0) + 0.02;
  const y10 = heightAt(x0 + step, z0) + 0.02;
  const y01 = heightAt(x0, z0 + step) + 0.02;
  const y11 = heightAt(x0 + step, z0 + step) + 0.02;
  if (lx + lz <= 1) return y00 + lx * (y10 - y00) + lz * (y01 - y00);
  return y11 + (1 - lx) * (y01 - y11) + (1 - lz) * (y10 - y11);
}

function ringArea(pts) {
  let a = 0;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) a += pts[j][0] * pts[i][1] - pts[i][0] * pts[j][1];
  return a / 2;
}

async function main() {
  const manifest = JSON.parse(fs.readFileSync(path.join(WORLD, "manifest.json"), "utf8"));
  const atlas = JSON.parse(fs.readFileSync(path.join(WORLD, "atlas", "atlas.json"), "utf8"));
  const hmFile = fs.readFileSync(path.join(WORLD, "heightmap.bin"));
  const heightBuffer = hmFile.buffer.slice(hmFile.byteOffset, hmFile.byteOffset + hmFile.byteLength);
  const heightAt = makeHeightSampler(heightBuffer, manifest.heightmap.res, manifest.sizeM);

  const ctx = loadWorker(WORKER);
  ctx.self.onmessage({
    data: { type: "init", heightBuffer: heightBuffer.slice(0), res: manifest.heightmap.res, worldSizeM: manifest.sizeM, manifest, atlas },
  });

  const testChunks = [
    [9, 11, "fort_approach (-245,473)", true],
    [16, 6, "east_ridge (2694,-1576)", true],
    [10, 10, "nahargarh_south", true],
    [11, 8, "jaigarh_slope", true],
    [15, 7, "man_sagar_east_hill", true],
    [8, 12, "west_foothills", true],
    [13, 13, "walled_city_flat (1359,1477)", false],
  ];

  let totalBuildings = 0;
  let hillBuildings = 0;
  let maxSinkHill = -Infinity;
  let maxFloatHill = -Infinity;
  let sinksOver5cm = 0;
  let floatsOver5cm = 0;
  const allSinks = [];

  for (const [ci, cj, label, isHill] of testChunks) {
    const chunkPath = path.join(WORLD, "chunks", `c${ci}_${cj}.json.gz`);
    const chunk = JSON.parse(zlib.gunzipSync(fs.readFileSync(chunkPath)).toString("utf8"));
    const done = await buildChunk(ctx, ci, cj, 1);
    const B = done.buildings;
    const R = done.roofs;
    const X0 = -4000 + 400 * ci;
    const Z0 = -4000 + 400 * cj;

    // Index plinth vertical vertices by (vx, vz) -> minY from R (horizontal normals only)
    const plinthMinY = new Map();
    const rpos = R.pos, rnor = R.nor;
    for (let v = 0; v < rpos.length / 3; v++) {
      if (Math.abs(rnor[v * 3 + 1]) > 0.1) continue;
      const k = `${Math.round(rpos[v * 3] * 20)},${Math.round(rpos[v * 3 + 2] * 20)}`;
      const y = rpos[v * 3 + 1];
      if (!plinthMinY.has(k) || y < plinthMinY.get(k)) plinthMinY.set(k, y);
    }

    // Index wall quads by directed edge segment (ax,az -> bx,bz) -> min wall base Y
    const edgeWallY = new Map();
    const pos = B.pos;
    for (let q = 0; q < pos.length / 12; q++) {
      const ax = pos[q * 12], ay = pos[q * 12 + 1], az = pos[q * 12 + 2];
      const bx = pos[q * 12 + 3], bz = pos[q * 12 + 5];
      const ek = `${Math.round(ax * 20)},${Math.round(az * 20)}|${Math.round(bx * 20)},${Math.round(bz * 20)}`;
      if (!edgeWallY.has(ek) || ay < edgeWallY.get(ek)) edgeWallY.set(ek, ay);
    }

    let cMaxSink = -Infinity, cMaxFloat = -Infinity;
    const bs = (chunk.b || []).filter((b) => !(b.mh && b.mh > 0) && (b.p || []).length >= 6);
    totalBuildings += bs.length;
    if (isHill) hillBuildings += bs.length;

    for (const b of bs) {
      const p = b.p;
      let pts = [];
      for (let k = 0; k + 1 < p.length; k += 2) pts.push([X0 + p[k] / 100, Z0 + p[k + 1] / 100]);
      if (ringArea(pts) < 0) pts = pts.slice().reverse();

      // Recover this building's exact emitted wall base Y from its first edge's first segment
      let bWallY = Infinity;
      let bPlinthY = Infinity;
      for (let e = 0; e < pts.length; e++) {
        const a = pts[e], c = pts[(e + 1) % pts.length];
        const eLen = Math.hypot(c[0] - a[0], c[1] - a[1]);
        if (eLen < 0.01) continue;
        const segs = Math.max(1, Math.ceil(eLen / 4.0));
        const bx = a[0] + (c[0] - a[0]) / segs;
        const bz = a[1] + (c[1] - a[1]) / segs;
        const ek = `${Math.round(a[0] * 20)},${Math.round(a[1] * 20)}|${Math.round(bx * 20)},${Math.round(bz * 20)}`;
        if (edgeWallY.has(ek)) {
          bWallY = edgeWallY.get(ek);
          break;
        }
      }
      for (const [px, pz] of pts) {
        const pk = `${Math.round(px * 20)},${Math.round(pz * 20)}`;
        if (plinthMinY.has(pk) && plinthMinY.get(pk) < bPlinthY) bPlinthY = plinthMinY.get(pk);
      }
      if (!isFinite(bWallY)) continue;
      const lowestY = isFinite(bPlinthY) ? Math.min(bWallY, bPlinthY) : bWallY;

      for (let e = 0; e < pts.length; e++) {
        const a = pts[e], c = pts[(e + 1) % pts.length];
        for (const [wx, wz] of [a, [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2]]) {
          const gmY = groundMeshY(wx, wz, heightAt);
          const sink = gmY - bWallY;
          const flt = lowestY - gmY;
          if (sink > cMaxSink) cMaxSink = sink;
          if (flt > cMaxFloat) cMaxFloat = flt;
          if (isHill) {
            if (sink > maxSinkHill) maxSinkHill = sink;
            if (flt > maxFloatHill) maxFloatHill = flt;
            if (sink > 0.05) sinksOver5cm++;
            if (flt > 0.05) floatsOver5cm++;
          }
          allSinks.push(sink);
        }
      }
    }

    console.log(
      `c${String(ci).padStart(2)}_${String(cj).padStart(2)} ${label.padEnd(28)} bld=${String(bs.length).padStart(4)} ` +
      `maxSink=${cMaxSink.toFixed(4)}m  maxFloat=${cMaxFloat.toFixed(4)}m`
    );
  }

  allSinks.sort((a, b) => a - b);
  const p50 = allSinks[Math.floor(allSinks.length * 0.5)] || 0;
  const p95 = allSinks[Math.floor(allSinks.length * 0.95)] || 0;
  console.log("-".repeat(82));
  console.log(`Ground-resting buildings checked: ${totalBuildings} (6 hill chunks: ${hillBuildings})`);
  console.log(`Sink depth (groundMeshY - wallBaseY): P50=${p50.toFixed(4)}m P95=${p95.toFixed(4)}m MAX_HILL=${maxSinkHill.toFixed(4)}m`);
  console.log(`Hill samples sunk >5cm: ${sinksOver5cm}  |  Max float gap: ${maxFloatHill.toFixed(4)}m (>5cm: ${floatsOver5cm})`);
  const pass = maxSinkHill < 0.05 && maxFloatHill <= 0.05;
  console.log(`PLACEMENT QA: ${pass ? "PASS" : "FAIL"}`);
  if (!pass) process.exitCode = 1;
}

main().catch((e) => { console.error(e); process.exit(1); });
