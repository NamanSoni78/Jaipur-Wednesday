#!/usr/bin/env node
// N06 Road & Highway longitudinal seam inventory across real Jaipur chunks.
import { readFileSync, readdirSync } from "node:fs";
import { hf, recipes, bake } from "../map-input.mjs";
import { joinRoadSpans } from "../../../../src/game/objects/roadSpans.ts";

const height = (x, z) => hf.heightAt(x, z);
const ground = (x, z) => hf.groundMeshHeightAt(x, z);

// Build chunkKey -> filepath index from public/world/part2/z*/chunks/
const chunkFiles = new Map();
const worldRoot = "public/world/part2/";
for (const z of readdirSync(worldRoot).sort()) {
  if (!/^z\d+$/.test(z)) continue;
  const dir = `${worldRoot}${z}/chunks`;
  let files;
  try { files = readdirSync(dir); } catch { continue; }
  for (const f of files) {
    if (!f.endsWith(".json")) continue;
    const key = f.replace(/\.json$/, "");
    chunkFiles.set(key, `${dir}/${f}`);
  }
}

function loadChunk(key) {
  const path = chunkFiles.get(key);
  if (!path) return null;
  const raw = JSON.parse(readFileSync(path, "utf8"));
  const baked = bake(raw);
  // Tag layer as "roads" and add colors so joinRoadSpans processes it identically to runtime
  for (const l of baked.layers) {
    l.layer = "roads";
    l.totalInstances = l.groups.reduce((n, g) => n + g.count, 0);
    for (const g of l.groups) {
      g.colors = new Float32Array(g.count * 3).fill(1);
    }
  }
  return baked;
}

function extractSpans(chunk) {
  const spans = [];
  for (const layer of chunk.layers) {
    if (layer.layer !== "roads") continue;
    for (const group of layer.groups) {
      if (!group.recipeId.startsWith("roads.seg.")) continue;
      const r = recipes.get(group.recipeId);
      if (!r) continue;
      const size = r.slab;
      if (!size) continue;
      const m = group.matrices;
      for (let i = 0; i < group.count; i++) {
        const k = i * 16;
        const x = m[k + 12], y = m[k + 13], z = m[k + 14];
        const sx = Math.hypot(m[k], m[k + 2]);
        const sz = Math.hypot(m[k + 8], m[k + 10]);
        if (sz < 1e-6 || sx < 1e-6) continue;
        const s = m[k + 8] / sz;
        const c = m[k + 10] / sz;
        const width = size[0] * sx;
        const length = size[2] * sz;
        const id = group.sources ? group.sources[i] : 0;
        const h = height(x, z);
        const g = ground(x, z);
        spans.push({
          recipeId: group.recipeId,
          id,
          x, y, z, s, c, width, length, sx, sz,
          h, g,
          dy: y - h,
          elevated: Math.abs(y - h) > 1.25,
          group,
          idx: i,
        });
      }
    }
  }
  return spans;
}

function inspectArea(label, cx, cz, radius = 65) {
  const ci = Math.floor((cx + 4000) / 400);
  const cj = Math.floor((cz + 4000) / 400);
  const key = `c${ci}_${cj}`;
  console.log(`\n=== AREA: ${label} around (${cx}, ${cz}) chunk ${key} ===`);
  const chunk = loadChunk(key);
  if (!chunk) { console.log("  No chunk found"); return; }
  const before = extractSpans(chunk);
  const joined = joinRoadSpans(chunk, recipes, height);
  const after = extractSpans(joined);

  const nearBefore = before.filter(sp => Math.hypot(sp.x - cx, sp.z - cz) < radius);
  const nearAfter = after.filter(sp => Math.hypot(sp.x - cx, sp.z - cz) < radius);
  console.log(`  Spans in radius ${radius}m: ${nearBefore.length}`);
  nearBefore.sort((a, b) => a.z - b.z || a.x - b.x);
  for (let i = 0; i < Math.min(nearBefore.length, 30); i++) {
    const b = nearBefore[i];
    const a = nearAfter.find(x => x.recipeId === b.recipeId && x.idx === b.idx && x.id === b.id);
    const dLen = a ? (a.length - b.length).toFixed(2) : "NA";
    console.log(
      `  [${i}] id=0x${b.id.toString(16)} ${b.recipeId} pos=(${b.x.toFixed(1)},${b.y.toFixed(2)},${b.z.toFixed(1)}) ` +
      `dir=(${b.s.toFixed(3)},${b.c.toFixed(3)}) w=${b.width.toFixed(2)} l=${b.length.toFixed(2)} (+${dLen}) dy=${b.dy.toFixed(2)} ${b.elevated ? "ELEV" : ""}`
    );
  }
}

function measureSeams(spans) {
  const cell = (x, z) => Math.floor(x / 32) * 1024 + Math.floor(z / 32);
  const grid = new Map();
  for (let i = 0; i < spans.length; i++) {
    const k = cell(spans[i].x, spans[i].z);
    if (!grid.has(k)) grid.set(k, []);
    grid.get(k).push(i);
  }
  const seams = [];
  const reasons = new Map();
  const bump = (r) => reasons.set(r, (reasons.get(r) ?? 0) + 1);

  for (let i = 0; i < spans.length; i++) {
    const a = spans[i];
    if (a.elevated || a.width < 2.5 || a.length < 2 || a.length > 25) continue;
    const k = cell(a.x, a.z);
    for (let dxC = -1; dxC <= 1; dxC++) {
      for (let dzC = -1; dzC <= 1; dzC++) {
        const list = grid.get(k + dxC * 1024 + dzC);
        if (!list) continue;
        for (const j of list) {
          if (j <= i) continue;
          const b = spans[j];
          if (b.elevated || b.width < 2.5 || b.length < 2 || b.length > 25) continue;
          const dx = b.x - a.x, dz = b.z - a.z;
          const dist = Math.hypot(dx, dz);
          if (dist < 0.25 || dist > 32) continue;
          const dot = Math.abs(a.s * b.s + a.c * b.c);
          if (dot < 0.85) continue;
          const alongA = dx * a.s + dz * a.c;
          const acrossA = Math.abs(dx * a.c - dz * a.s);
          const acrossB = Math.abs(dx * b.c - dz * b.s);
          const minW = Math.min(a.width, b.width);
          const maxW = Math.max(a.width, b.width);
          if (Math.max(acrossA, acrossB) > Math.max(1.5, minW * 0.35)) continue;
          const gap = dist - 0.5 * (a.length + b.length);
          if (gap < -0.5 || gap > 12) continue;

          const signA = alongA >= 0 ? 1 : -1;
          const alongB = -dx * b.s - dz * b.c;
          const signB = alongB >= 0 ? 1 : -1;
          const ax = a.x + signA * 0.5 * a.length * a.s;
          const az = a.z + signA * 0.5 * a.length * a.c;
          const bx = b.x + signB * 0.5 * b.length * b.s;
          const bz = b.z + signB * 0.5 * b.length * b.c;
          const endDist = Math.hypot(bx - ax, bz - az);
          const ay = ground(ax, az);
          const by = ground(bx, bz);
          const hStep = Math.abs(ay - by);
          const sameParent = a.id > 0x80000000 && a.id === b.id;
          const widthRatio = maxW / minW;
          const angleDeg = (Math.acos(Math.min(1, dot)) * 180) / Math.PI;

          // Only count nearest facing seam per pair (avoid counting 2-hop pairs!)
          // Quick check: if gap > 0.05 and dist < 24
          seams.push({
            a, b, gap, endDist, hStep, sameParent, widthRatio, angleDeg,
            sameRecipe: a.recipeId === b.recipeId,
          });
          if (gap > 0.05) {
            if (!sameParent) bump("diff_parent");
            if (angleDeg > 5.73) bump("curve_gt_5.7deg");
            if (widthRatio > 1.08) bump("width_diff_gt_8pct");
            if (Math.max(acrossA, acrossB) > 1.15) bump("lateral_gt_1.15m");
            if (a.length > 20 || b.length > 20) bump("len_gt_20m");
            if (sameParent && angleDeg <= 5.73 && widthRatio <= 1.08 && Math.max(acrossA, acrossB) <= 1.15) {
              bump("same_parent_blocked_or_residual");
            }
          }
        }
      }
    }
  }
  return { seams, reasons };
}

inspectArea("Tonk Road median", 985, 3750, 65);
inspectArea("West Highway seam", -1180, 3006, 65);
inspectArea("West Highway crossing", -1080, 3017, 65);
inspectArea("Ramganj market", 2228, 1494, 55);

console.log("\n=== FULL-MAP SWEEP ===");
let totalSpans = 0, elevSpans = 0;
let beforeGaps = [], afterGaps = [];
let beforeOpen = 0, afterOpen = 0;
let diffParentOpen = 0, sameParentOpen = 0;
const allReasons = new Map();
let chunksScanned = 0;

for (const key of chunkFiles.keys()) {
  const chunk = loadChunk(key);
  if (!chunk) continue;
  chunksScanned++;
  const sb = extractSpans(chunk);
  totalSpans += sb.length;
  elevSpans += sb.filter(s => s.elevated).length;
  const mb = measureSeams(sb);
  for (const s of mb.seams) {
    if (s.gap > 0.05) {
      beforeOpen++;
      beforeGaps.push(s.endDist);
    }
  }
  const joined = joinRoadSpans(chunk, recipes, height);
  const sa = extractSpans(joined);
  const ma = measureSeams(sa);
  for (const s of ma.seams) {
    if (s.gap > 0.05) {
      afterOpen++;
      afterGaps.push(s.endDist);
      if (s.sameParent) sameParentOpen++;
      else diffParentOpen++;
    }
  }
  for (const [k, v] of ma.reasons) allReasons.set(k, (allReasons.get(k) ?? 0) + v);
}

const pct = (arr, p) => {
  if (!arr.length) return 0;
  const s = [...arr].sort((a, b) => a - b);
  return s[Math.min(s.length - 1, Math.floor(s.length * p))];
};

console.log(`Chunks scanned: ${chunksScanned}, total road.seg spans: ${totalSpans} (elevated: ${elevSpans})`);
console.log(`Open longitudinal pairs (>0.05m) BEFORE joinRoadSpans: ${beforeOpen} (p50=${pct(beforeGaps, 0.5).toFixed(3)}m, p95=${pct(beforeGaps, 0.95).toFixed(3)}m, max=${pct(beforeGaps, 1).toFixed(3)}m)`);
console.log(`Open longitudinal pairs (>0.05m) AFTER current joinRoadSpans: ${afterOpen} (sameParent=${sameParentOpen}, diffParent=${diffParentOpen}) (p50=${pct(afterGaps, 0.5).toFixed(3)}m, p95=${pct(afterGaps, 0.95).toFixed(3)}m, max=${pct(afterGaps, 1).toFixed(3)}m)`);
console.log("Reasons remaining open after current joinRoadSpans:", Object.fromEntries(allReasons));
