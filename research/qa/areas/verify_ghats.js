#!/usr/bin/env node
/**
 * verify_ghats.js — W2 mission-4 deterministic geometry verification.
 *
 * Drives the REAL chunk worker (vm-sandbox technique from
 * scripts/qa/test_worker_uvs.js) on the real chunk data, then verifies
 * EVERY w2s ghat record individually:
 *   - wall vertices are emitted on the record's own footprint edges
 *   - their max y == worker base (min-corner terrain - 0.4) + h/100
 *   - their min y sinks to/below the base (no floating walls)
 * Also reports the per-chunk vertex totals so "nothing rendered"
 * cannot hide. No browser — pure worker-output ground truth.
 *
 * Usage: node research/qa/areas/verify_ghats.js
 */
"use strict";
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const zlib = require("zlib");

const ROOT = path.resolve(__dirname, "..", "..", "..");
const WORLD = path.join(ROOT, "public", "world");
const WORKER = path.join(ROOT, "public", "workers", "chunkWorker.js");
const CHUNKS = ["c14_2", "c14_3", "c14_4", "c15_1", "c15_2", "c16_1", "c16_2"];
const CS = 400, WORLD_M = 8000, HRES = 1024;
const EDGE_EPS = 0.45;   // m — vertex lies within this of a footprint edge
const TOP_EPS = 0.30;    // m — wall-top tolerance (float32 pos quantization)

function harnessFetch(url) {
  const m = /c(\d+)_(\d+)\.json\.gz$/.exec(String(url));
  if (!m) return Promise.reject(new Error("unexpected URL " + url));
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
      postMessage(msg) { ctx.outbox.push(msg); },
      onmessage: null,
    },
  };
  const sandbox = {
    self: ctx.self, console, URL, TextDecoder, Blob, Response,
    DecompressionStream, fetch: harnessFetch,
  };
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(workerPath, "utf8"), sandbox, { filename: workerPath });
  return ctx;
}

function call(ctx, msg) {
  const p = ctx.self.onmessage({ data: msg });
  if (p && typeof p.catch === "function") p.catch((e) => ctx.errors.push(e));
}

async function buildAndWait(ctx, msg, timeoutMs) {
  const n0 = ctx.outbox.length;
  const t0 = Date.now();
  call(ctx, msg);
  while (ctx.outbox.length === n0 && ctx.errors.length === 0 && Date.now() - t0 < (timeoutMs || 60000)) {
    await new Promise((r) => setTimeout(r, 5));
  }
  if (ctx.errors.length > 0) throw ctx.errors[0];
  if (ctx.outbox.length === n0) throw new Error("timeout: worker posted no done");
  return ctx.outbox[ctx.outbox.length - 1];
}

// worker-identical bilinear heightAt (meters, world frame)
const HM = fs.readFileSync(path.join(WORLD, "heightmap.bin"));
function heightAt(wx, wz) {
  const fx = Math.min(Math.max(((wx + WORLD_M / 2) / WORLD_M) * (HRES - 1), 0), HRES - 1.0001);
  const fz = Math.min(Math.max(((wz + WORLD_M / 2) / WORLD_M) * (HRES - 1), 0), HRES - 1.0001);
  const cx = Math.floor(fx), cz = Math.floor(fz);
  const tx = fx - cx, tz = fz - cz;
  const i = cz * HRES + cx;
  const rd = (k) => HM.readUInt16LE(k * 2);
  const a = rd(i), b = rd(i + 1), c = rd(i + HRES), d = rd(i + HRES + 1);
  const top = a + (b - a) * tx, bot = c + (d - c) * tx;
  return (top + (bot - top) * tz) / 100;
}

function segDist(px, pz, ax, az, bx, bz) {
  const dx = bx - ax, dz = bz - az;
  const l2 = dx * dx + dz * dz;
  const t = l2 === 0 ? 0 : Math.max(0, Math.min(1, ((px - ax) * dx + (pz - az) * dz) / l2));
  return Math.hypot(px - (ax + t * dx), pz - (az + t * dz));
}

async function main() {
  const manifest = JSON.parse(fs.readFileSync(path.join(WORLD, "manifest.json"), "utf8"));
  const atlas = JSON.parse(fs.readFileSync(path.join(WORLD, "atlas", "atlas.json"), "utf8"));
  const hmFile = fs.readFileSync(path.join(WORLD, "heightmap.bin"));
  const heightBuffer = hmFile.buffer.slice(hmFile.byteOffset, hmFile.byteOffset + hmFile.byteLength);

  let failures = 0, checked = 0;
  for (const cid of CHUNKS) {
    const [ci, cj] = cid.slice(1).split("_").map(Number);
    const chunk = JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(WORLD, "chunks", cid + ".json.gz"))));
    const recs = (chunk.b || []).filter((b) => b.w2s);
    if (recs.length === 0) { console.log(`[--]  ${cid}: no w2s records`); continue; }
    const ctx = loadWorker(WORKER);
    call(ctx, {
      type: "init", heightBuffer, res: manifest.heightmap.res,
      worldSizeM: manifest.sizeM, manifest, atlas,
    });
    const done = await buildAndWait(ctx, { type: "build", i: ci, j: cj, ring: 1 });
    const pos = done.buildings.pos;
    const x0 = -WORLD_M / 2 + CS * ci, z0 = -WORLD_M / 2 + CS * cj;

    let bad = 0;
    // all w2s footprints (world) — to attribute vertices at stair/line
    // junctions to the record they actually belong to
    const allPts = recs.map((rec) => {
      const pts = [];
      for (let k = 0; k < rec.p.length; k += 2) {
        pts.push([x0 + rec.p[k] / 100, z0 + rec.p[k + 1] / 100]);
      }
      return pts;
    });
    for (let ri = 0; ri < recs.length; ri++) {
      const rec = recs[ri];
      checked++;
      const pts = allPts[ri];
      // expected base/top (worker semantics: base = min corner terrain - 0.4;
      // cr:1 crenellated parapets add 1.0 m merlons above the wall top)
      const base = Math.min(...pts.map(([x, z]) => heightAt(x, z))) - 0.4;
      const top = base + (rec.h || 200) / 100 + (rec.cr ? 1.0 : 0.0);
      // emitted vertices on this record's edges (excluding vertices that
      // sit on ANOTHER w2s record's edges — stair blocks pierce the lines)
      const n = pts.length;
      const own = [];
      for (let k = 0; k < pos.length; k += 3) {
        const vx = pos[k], vz = pos[k + 2];
        let onEdge = false;
        for (let e = 0; e < n && !onEdge; e++) {
          const a = pts[e], b = pts[(e + 1) % n];
          // 0.65 m: merlon boxes straddle the OWN edge +/-0.55 m — their
          // top caps at (wall top + 0.95) must register as own geometry
          if (segDist(vx, vz, a[0], a[1], b[0], b[1]) < 0.65) onEdge = true;
        }
        if (!onEdge) continue;
        let foreign = false;
        for (let rj = 0; rj < allPts.length && !foreign; rj++) {
          if (rj === ri) continue;
          const q = allPts[rj];
          for (let e = 0; e < q.length && !foreign; e++) {
            const a = q[e], b = q[(e + 1) % q.length];
            // 0.9 m: merlon boxes straddle foreign edges +/-0.55 m; our own
            // records never run parallel-closer than ~3.6 m, so this only
            // excludes the deliberately-ambiguous stair/line junctions
            if (segDist(vx, vz, a[0], a[1], b[0], b[1]) < 0.9) foreign = true;
          }
          // merlon boxes overhang record CORNERS by up to ~1 m (MW/2 along
          // the edge + MD/2 across) — exclude that zone too
          for (let e = 0; e < q.length && !foreign; e++) {
            if (Math.hypot(vx - q[e][0], vz - q[e][1]) < 1.1) foreign = true;
          }
        }
        if (!foreign) own.push(pos[k + 1]);
      }
      if (own.length === 0) {
        console.log(`[FAIL] ${cid} record @(${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}): no emitted vertices on footprint`);
        bad++; failures++; continue;
      }
      const yMax = Math.max(...own), yMin = Math.min(...own);
      const topOk = Math.abs(yMax - top) <= TOP_EPS;
      const sunkOk = yMin <= base + 0.15;
      if (!topOk || !sunkOk) {
        console.log(`[FAIL] ${cid} record @(${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}): ` +
          `y ${yMin.toFixed(2)}..${yMax.toFixed(2)} expected base ${base.toFixed(2)} top ${top.toFixed(2)} ` +
          `[topOk=${topOk} sunkOk=${sunkOk}]`);
        bad++; failures++;
      }
    }
    console.log(`[${bad === 0 ? " ok " : "FAIL"}] ${cid}: ${recs.length} w2s records verified, ${bad} bad, ` +
      `${pos.length / 3} building verts total`);
  }
  console.log(failures === 0
    ? `GHAT GEOMETRY: PASS (${checked} records verified across ${CHUNKS.length} chunks)`
    : `GHAT GEOMETRY: FAIL (${failures}/${checked})`);
  process.exit(failures === 0 ? 0 : 1);
}

main().catch((e) => { console.error(e); process.exit(1); });
