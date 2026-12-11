#!/usr/bin/env node
/**
 * tools/part2/scaling_lab.mjs — Part 2 Placement-Batch Scaling Lab (W31).
 *
 * Benchmarks real Part-2 zone data at 1, 5, 15, and 30 merged zones across
 * multiple camera viewpoints and compares batching strategies:
 *   - S0 (baseline):    per (chunk × recipe × variant × materialPart) InstancedMesh
 *   - S1 (merge-var):   per (chunk × recipe × materialPart) using instanceColor
 *   - S2 (ring-pool):   cross-chunk pooled per (ring × recipe × materialPart)
 *   - S3 (mat-merge):   cross-chunk pooled per (ring × materialSignature) static/batched merge
 *   - S4 (hybrid):      S2 for high-instance recipes (N >= K) + S3 material-signature merge
 *                       for low-instance recipes (N < K) per ring
 *
 * Outputs detailed JSON + human-readable tables for fleet/reports/part2-w31-report.md.
 */

import fs from "node:fs";
import path from "node:path";

const ROOT = process.cwd();
const PART2_DIR = path.join(ROOT, "public/world/part2");
const CATALOG_DIR = path.join(ROOT, "public/assets/objects/catalog");
const TEX_DIR = path.join(ROOT, "public/assets/objects/tex");
const INDEX_PATH = path.join(ROOT, "public/assets/objects/index.json");
const ZONES_PATH = path.join(PART2_DIR, "zones.json");

const CHUNK_SIZE_M = 400;
const HALF_WORLD_M = 4000;

function loadJson(p) {
  return JSON.parse(fs.readFileSync(p, "utf8"));
}

const index = loadJson(INDEX_PATH);
const zonesIdx = loadJson(ZONES_PATH);

// Cache recipe summaries: { matCount, lod0Parts, lod1Parts, lod2Parts, lod0Tris, lod1Tris, lod2Tris, textures, matSigs }
const recipeMeta = new Map();

function partTris(p) {
  const seg = Math.max(3, Math.round(p.seg ?? 12));
  let t = 0;
  switch (p.op) {
    case "box": t = 12; break;
    case "plane": t = 2; break;
    case "cyl": {
      const rT = p.size?.[0] ?? 0.5;
      const rB = p.size?.[1] ?? 0.5;
      let c = seg * 2;
      if (p.capped !== false) {
        if (rT > 0) c += seg;
        if (rB > 0) c += seg;
      }
      t = c;
      break;
    }
    case "cone": {
      const r = p.size?.[0] ?? 0.5;
      t = seg + (p.capped !== false && r > 0 ? seg : 0);
      break;
    }
    case "sphere": t = 2 * seg * seg; break;
    case "lathe": t = Math.max(0, (p.profile?.length ?? 0) - 1) * seg * 2; break;
    case "extrude": {
      const n = p.shape?.length ?? 0;
      const bands = p.bevel === true ? 3 : 1;
      t = n < 3 ? 0 : bands * n * 2 + 2 * (n - 2);
      break;
    }
    case "tube": t = Math.max(0, (p.path?.length ?? 0) - 1) * Math.max(3, Math.round(p.seg ?? 4)) * 2; break;
    case "raw": t = Math.floor((p.indices?.length ?? 0) / 3); break;
    default: t = 0;
  }
  return p.mirror ? t * 2 : t;
}

function matSig(spec) {
  return JSON.stringify([
    spec?.tex ?? null,
    spec?.color ?? "#ffffff",
    spec?.roughness ?? 0.85,
    spec?.metalness ?? 0,
    spec?.emissive ?? null,
    spec?.emissiveIntensity ?? 1,
    spec?.transparent === true,
    spec?.opacity ?? 1,
    spec?.alphaTest ?? 0,
    spec?.side ?? "front",
  ]);
}

function getRecipeMeta(id) {
  const hit = recipeMeta.get(id);
  if (hit) return hit;
  const cat = index.objects[id]?.category ?? id.split(".")[0];
  const filePath = path.join(CATALOG_DIR, cat, `${id}.json`);
  if (!fs.existsSync(filePath)) {
    const empty = {
      id,
      cat,
      lodParts: [0, 0, 0],
      lodTris: [0, 0, 0],
      lodMatSigs: [[], [], []],
      textures: [],
      variantsLen: 0,
    };
    recipeMeta.set(id, empty);
    return empty;
  }
  const r = loadJson(filePath);
  const mats = r.materials ?? [];
  const texSet = new Set();
  for (const m of mats) {
    if (m?.tex) texSet.add(m.tex);
  }
  const getLod = (lod) => {
    let parts = r.parts ?? [];
    if (lod === 1 && r.lod1?.length) parts = r.lod1;
    if (lod === 2) {
      if (r.lod2?.length) parts = r.lod2;
      else if (r.lod1?.length) parts = r.lod1;
    }
    const usedMats = new Set();
    let tris = 0;
    for (const p of parts) {
      usedMats.add(p.mat ?? 0);
      tris += partTris(p);
    }
    const sigs = [...usedMats].map((mi) => matSig(mats[mi] ?? {}));
    return { matCount: usedMats.size, tris, sigs };
  };
  const l0 = getLod(0);
  const l1 = getLod(1);
  const l2 = getLod(2);
  const meta = {
    id,
    cat,
    lodParts: [l0.matCount, l1.matCount, l2.matCount],
    lodTris: [l0.tris, l1.tris, l2.tris],
    lodMatSigs: [l0.sigs, l1.sigs, l2.sigs],
    textures: [...texSet],
    variantsLen: r.variants?.length ?? 0,
  };
  recipeMeta.set(id, meta);
  return meta;
}

// Measure texture file dimensions / GPU VRAM (RGBA8 + mipmaps ≈ w*h*4 * 1.333)
const texVramCache = new Map();
function estimateTexBytes(texId) {
  if (texVramCache.has(texId)) return texVramCache.get(texId);
  const p = path.join(TEX_DIR, `${texId}.png`);
  let bytes = 64 * 64 * 4 * 1.333; // fallback 64x64
  if (fs.existsSync(p)) {
    const fd = fs.openSync(p, "r");
    const buf = Buffer.alloc(24);
    fs.readSync(fd, buf, 0, 24, 0);
    fs.closeSync(fd);
    if (buf[0] === 0x89 && buf[1] === 0x50) {
      const w = buf.readUInt32BE(16);
      const h = buf.readUInt32BE(20);
      bytes = Math.round(w * h * 4 * 1.333);
    }
  }
  texVramCache.set(texId, bytes);
  return bytes;
}

// Load all 400 chunks across all 30 zones
console.log("Loading all 30 zones...");
const t0 = performance.now();
const allChunks = new Map(); // "cX_Y" -> { i, j, zoneId, cx, cz, placements, jsonBytes }
const zoneChunks = new Map();

for (const z of zonesIdx.zones) {
  const list = [];
  for (const ck of z.chunks) {
    const m = /^c(\d+)_(\d+)$/.exec(ck);
    if (!m) continue;
    const i = Number(m[1]);
    const j = Number(m[2]);
    const fp = path.join(PART2_DIR, z.id, "chunks", `${ck}.json`);
    if (!fs.existsSync(fp)) continue;
    const rawStr = fs.readFileSync(fp, "utf8");
    const data = JSON.parse(rawStr);
    const rec = {
      key: ck,
      i,
      j,
      zoneId: z.id,
      cx: -HALF_WORLD_M + CHUNK_SIZE_M * (i + 0.5),
      cz: -HALF_WORLD_M + CHUNK_SIZE_M * (j + 0.5),
      placements: data.placements ?? [],
      jsonBytes: Buffer.byteLength(rawStr),
    };
    allChunks.set(ck, rec);
    list.push(rec);
  }
  zoneChunks.set(z.id, list);
}
console.log(`Loaded ${allChunks.size} chunks in ${(performance.now() - t0).toFixed(0)} ms`);

// Analyze global chunk stats
let totalPlacements = 0;
const counts = [];
const perChunkDistinctRecipes = [];
const perChunkDistinctRefVar = [];
const globalRecipes = new Set();
const globalTextures = new Set();
let maxChunk = null;

for (const c of allChunks.values()) {
  const n = c.placements.length;
  totalPlacements += n;
  counts.push(n);
  if (!maxChunk || n > maxChunk.placements.length) maxChunk = c;
  const rSet = new Set();
  const rvSet = new Set();
  for (const p of c.placements) {
    rSet.add(p.ref);
    rvSet.add(`${p.ref}|${p.variant ?? ""}`);
    globalRecipes.add(p.ref);
    const meta = getRecipeMeta(p.ref);
    for (const tx of meta.textures) globalTextures.add(tx);
  }
  perChunkDistinctRecipes.push(rSet.size);
  perChunkDistinctRefVar.push(rvSet.size);
}

counts.sort((a, b) => a - b);
perChunkDistinctRecipes.sort((a, b) => a - b);
perChunkDistinctRefVar.sort((a, b) => a - b);
const pct = (arr, p) => arr[Math.min(arr.length - 1, Math.floor(arr.length * p))];

console.log("\n=== GLOBAL 30-ZONE CITY STATS ===");
console.log(`Total placements: ${totalPlacements.toLocaleString()}`);
console.log(`Chunks: ${allChunks.size}`);
console.log(`Placements/chunk: min=${counts[0]}, p50=${pct(counts, 0.5)}, p95=${pct(counts, 0.95)}, max=${counts[counts.length - 1]} (${maxChunk.key} in ${maxChunk.zoneId})`);
console.log(`Distinct recipes/chunk: p50=${pct(perChunkDistinctRecipes, 0.5)}, p95=${pct(perChunkDistinctRecipes, 0.95)}, max=${perChunkDistinctRecipes[perChunkDistinctRecipes.length - 1]}`);
console.log(`Distinct (recipe×variant)/chunk: p50=${pct(perChunkDistinctRefVar, 0.5)}, p95=${pct(perChunkDistinctRefVar, 0.95)}, max=${perChunkDistinctRefVar[perChunkDistinctRefVar.length - 1]}`);
console.log(`Global distinct recipes used: ${globalRecipes.size} / ${Object.keys(index.objects).length}`);
console.log(`Global distinct textures used: ${globalTextures.size}`);
let totalTexVram = 0;
for (const tx of globalTextures) totalTexVram += estimateTexBytes(tx);
console.log(`Estimated ALL used textures VRAM (RGBA8+mips): ${(totalTexVram / (1024 * 1024)).toFixed(2)} MB`);

// Simulate camera ring views at increasing merged zone counts (1, 5, 15, 30)
// Viewpoints:
//  - Old City Dense Core (Hawa Mahal / Johari Bazaar: approx x=1200, z=1000)
//  - Densest chunk in the city (maxChunk)
//  - Jal Mahal (spawn: x=995, z=-1490)
const VIEWPOINTS = [
  { name: "Densest Chunk", x: maxChunk.cx, z: maxChunk.cz },
  { name: "Old City Core (c13_13)", x: -4000 + 400 * 13.5, z: -4000 + 400 * 13.5 },
  { name: "Jal Mahal Spawn (c12_6)", x: -4000 + 400 * 12.5, z: -4000 + 400 * 6.5 },
];

// Scale subsets: pick zones closest to viewpoint for 1, 5, 15, 30 so scaling tests realistic local density!
function analyzeView(vp, zoneSubsetSet, r1M = 580, r2M = 1250, r3M = 2000) {
  const rings = { 1: [], 2: [], 3: [] };
  for (const c of allChunks.values()) {
    if (!zoneSubsetSet.has(c.zoneId)) continue;
    const dist = Math.hypot(c.cx - vp.x, c.cz - vp.z);
    if (dist <= r1M) rings[1].push(c);
    else if (dist <= r2M) rings[2].push(c);
    else if (dist <= r3M) rings[3].push(c);
  }

  const evalRings = (ringList) => {
    let placements = 0;
    let tris = 0;
    let s0Draws = 0; // per (chunk × recipe × variant × matPart)
    let s1Draws = 0; // per (chunk × recipe × matPart)
    const s2Keys = new Set(); // per (lod × recipe × matPart)
    const s3Keys = new Set(); // per (lod × matSig)
    const s2Counts = new Map(); // key -> instance count (for hybrid)
    const recipeSet = new Set();
    const texSet = new Set();
    let jsonBytes = 0;

    for (const r of ringList) {
      const lod = r - 1;
      for (const c of rings[r]) {
        jsonBytes += c.jsonBytes;
        const cRV = new Set();
        const cR = new Set();
        for (const p of c.placements) {
          placements++;
          const meta = getRecipeMeta(p.ref);
          tris += meta.lodTris[lod];
          recipeSet.add(p.ref);
          for (const tx of meta.textures) texSet.add(tx);

          const rvk = `${p.ref}|${p.variant ?? ""}`;
          if (!cRV.has(rvk)) {
            cRV.add(rvk);
            s0Draws += meta.lodParts[lod];
          }
          if (!cR.has(p.ref)) {
            cR.add(p.ref);
            s1Draws += meta.lodParts[lod];
          }
          const sigs = meta.lodMatSigs[lod];
          for (let pi = 0; pi < sigs.length; pi++) {
            const k2 = `${lod}|${p.ref}|${pi}`;
            s2Keys.add(k2);
            s2Counts.set(k2, (s2Counts.get(k2) ?? 0) + 1);
            s3Keys.add(`${lod}|${sigs[pi]}`);
          }
        }
      }
    }

    // S4: Hybrid — instanced for count >= 4, merged-by-material for count < 4
    let s4Instanced = 0;
    const s4MergedMats = new Set();
    for (const r of ringList) {
      const lod = r - 1;
      for (const c of rings[r]) {
        for (const p of c.placements) {
          const meta = getRecipeMeta(p.ref);
          const sigs = meta.lodMatSigs[lod];
          for (let pi = 0; pi < sigs.length; pi++) {
            const k2 = `${lod}|${p.ref}|${pi}`;
            if ((s2Counts.get(k2) ?? 0) < 4) {
              s4MergedMats.add(`${lod}|${sigs[pi]}`);
            }
          }
        }
      }
    }
    for (const [, cnt] of s2Counts) {
      if (cnt >= 4) s4Instanced++;
    }

    let texBytes = 0;
    for (const tx of texSet) texBytes += estimateTexBytes(tx);
    // Instance matrix + color buffer bytes: 64B mat4 + 12B rgb = 76B per placement * avg 2 parts
    const instBufMb = (placements * 76 * 2) / (1024 * 1024);

    return {
      chunks: ringList.reduce((a, r) => a + rings[r].length, 0),
      placements,
      tris,
      distinctRecipes: recipeSet.size,
      distinctTextures: texSet.size,
      texVramMb: +(texBytes / (1024 * 1024)).toFixed(2),
      instBufMb: +instBufMb.toFixed(2),
      jsonMb: +(jsonBytes / (1024 * 1024)).toFixed(2),
      s0Draws,
      s1Draws,
      s2Draws: s2Keys.size,
      s3Draws: s3Keys.size,
      s4Draws: s4Instanced + s4MergedMats.size,
    };
  };

  return {
    r1: evalRings([1]),
    r12: evalRings([1, 2]),
    r123: evalRings([1, 2, 3]),
  };
}

// Sort zones by distance to Old City Core for 1/5/15/30 scale sweep
const coreVp = VIEWPOINTS[1];
const zoneDists = zonesIdx.zones.map((z) => {
  const chs = zoneChunks.get(z.id) ?? [];
  let minD = Infinity;
  for (const c of chs) minD = Math.min(minD, Math.hypot(c.cx - coreVp.x, c.cz - coreVp.z));
  return { id: z.id, minD };
}).sort((a, b) => a.minD - b.minD);

console.log("\n=== SCALING SWEEP (Old City Core c13_13: 1, 5, 15, 30 zones) ===");
const scaleReport = {};
for (const nZones of [1, 5, 15, 30]) {
  const subset = new Set(zoneDists.slice(0, nZones).map((z) => z.id));
  const res = analyzeView(coreVp, subset);
  scaleReport[`${nZones}_zones`] = res;
  console.log(`\n--- ${nZones} Zone(s) Merged ---`);
  for (const [k, v] of Object.entries(res)) {
    console.log(
      `  ${k.padEnd(4)}: chunks=${String(v.chunks).padStart(2)} placements=${String(v.placements).padStart(6)} tris=${(v.tris / 1e6).toFixed(2)}M ` +
      `recipes=${String(v.distinctRecipes).padStart(4)} tex=${String(v.distinctTextures).padStart(3)} (${v.texVramMb}MB) | ` +
      `DRAW CALLS: S0(base)=${v.s0Draws}  S1(noVar)=${v.s1Draws}  S2(pool)=${v.s2Draws}  S3(matMerge)=${v.s3Draws}  S4(hybrid)=${v.s4Draws}`
    );
  }
}

console.log("\n=== ALL-30 ZONES ACROSS VIEWPOINTS ===");
const all30 = new Set(zonesIdx.zones.map((z) => z.id));
const vpReport = {};
for (const vp of VIEWPOINTS) {
  const res = analyzeView(vp, all30);
  vpReport[vp.name] = res;
  console.log(`\n--- ${vp.name} ---`);
  for (const [k, v] of Object.entries(res)) {
    console.log(
      `  ${k.padEnd(4)}: chunks=${String(v.chunks).padStart(2)} placements=${String(v.placements).padStart(6)} tris=${(v.tris / 1e6).toFixed(2)}M ` +
      `recipes=${String(v.distinctRecipes).padStart(4)} tex=${String(v.distinctTextures).padStart(3)} (${v.texVramMb}MB) | ` +
      `DRAW CALLS: S0=${v.s0Draws}  S1=${v.s1Draws}  S2=${v.s2Draws}  S3=${v.s3Draws}  S4=${v.s4Draws}`
    );
  }
}

// Save JSON report for reference
const outPath = path.join(ROOT, "research/qa/part2-w31/scaling_lab_results.json");
fs.mkdirSync(path.dirname(outPath), { recursive: true });
fs.writeFileSync(outPath, JSON.stringify({
  totalPlacements,
  chunks: allChunks.size,
  globalDistinctRecipes: globalRecipes.size,
  globalDistinctTextures: globalTextures.size,
  globalTexVramMb: +(totalTexVram / (1024 * 1024)).toFixed(2),
  maxChunk: { key: maxChunk.key, zoneId: maxChunk.zoneId, placements: maxChunk.placements.length },
  scaleReport,
  vpReport,
}, null, 2));
console.log(`\nSaved scaling lab JSON to ${outPath}`);
