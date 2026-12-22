#!/usr/bin/env node
// Deep N06 audit: nearest-neighbor longitudinal seams, roadGrid tessellation,
// paint strips, grade discontinuities, and elevated/divided controls across all 400 chunks.
import { readFileSync, readdirSync } from "node:fs";
import * as THREE from "three";
import { hf, recipes, bake } from "../map-input.mjs";
import { joinRoadSpans } from "../../../../src/game/objects/roadSpans.ts";
import { roadGrid } from "../../../../src/game/objects/roadGrid.ts";

const height = (x, z) => hf.heightAt(x, z);
const ground = (x, z) => hf.groundMeshHeightAt(x, z);

// 1. Inspect all roads.seg.* recipes (parts, paint, kerbs, LODs)
console.log("=== 1. ROADS.SEG.* RECIPES AUDIT ===");
const roadDir = "public/assets/objects/catalog/roads/";
const segFiles = readdirSync(roadDir).filter(f => f.startsWith("roads.seg.") && f.endsWith(".json")).sort();
let paintCount = 0, kerbCount = 0, lod1Count = 0, lod2Count = 0, nonBoxCount = 0;
const sampleRecipes = [];
for (const f of segFiles) {
  const r = JSON.parse(readFileSync(roadDir + f, "utf8"));
  const mats = r.materials || [];
  const hasPaint = mats.some(m => !m.tex && /^#(e4dfd2|fff|f[0-9a-f]{5})$/i.test(m.color ?? ""));
  const hasKerb = mats.some(m => m.tex?.includes("kerb"));
  if (hasPaint) paintCount++;
  if (hasKerb) kerbCount++;
  if (r.lod1?.length) lod1Count++;
  if (r.lod2?.length) lod2Count++;
  const nonBox = (r.parts || []).filter(p => p.op !== "box").length;
  if (nonBox) nonBoxCount++;
  if (["roads.seg.2l_7m_10m_dashed.json", "roads.seg.4l_14m_10m_median.json", "roads.seg.4l_14m_5m_median.json", "roads.seg.service_5m_10m_dashed.json"].includes(f)) {
    sampleRecipes.push({
      id: r.id,
      parts: r.parts.length,
      lod1: r.lod1?.length ?? 0,
      lod2: r.lod2?.length ?? 0,
      slab: r.parts[0]?.size,
      paintParts: r.parts.filter(p => {
        const m = mats[p.mat];
        return m && !m.tex && /^#(e4dfd2|fff|f[0-9a-f]{5})$/i.test(m.color ?? "");
      }).map(p => ({ pos: p.pos, size: p.size })),
    });
  }
}
console.log(`Total roads.seg.* recipes: ${segFiles.length}, withPaint=${paintCount}, withKerb=${kerbCount}, hasLod1=${lod1Count}, hasLod2=${lod2Count}, nonBoxParts=${nonBoxCount}`);
for (const sr of sampleRecipes) {
  console.log(`  ${sr.id}: parts=${sr.parts} lod1=${sr.lod1} lod2=${sr.lod2} slab=${JSON.stringify(sr.slab)} paintParts=${sr.paintParts.length}`);
  if (sr.paintParts.length) console.log(`    paint:`, sr.paintParts.slice(0, 4));
}

// 2. Load all 400 chunks and measure TRUE NEAREST-NEIGHBOR longitudinal seams
const chunkFiles = new Map();
const worldRoot = "public/world/part2/";
for (const z of readdirSync(worldRoot).sort()) {
  if (!/^z\d+$/.test(z)) continue;
  const dir = `${worldRoot}${z}/chunks`;
  let files;
  try { files = readdirSync(dir); } catch { continue; }
  for (const f of files) {
    if (!f.endsWith(".json")) continue;
    chunkFiles.set(f.replace(/\.json$/, ""), `${dir}/${f}`);
  }
}

function loadChunk(key) {
  const raw = JSON.parse(readFileSync(chunkFiles.get(key), "utf8"));
  const baked = bake(raw);
  for (const l of baked.layers) {
    l.layer = "roads";
    l.totalInstances = l.groups.reduce((n, g) => n + g.count, 0);
    for (const g of l.groups) g.colors = new Float32Array(g.count * 3).fill(1);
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
      if (!r?.slab) continue;
      const m = group.matrices;
      for (let i = 0; i < group.count; i++) {
        const k = i * 16;
        const x = m[k + 12], y = m[k + 13], z = m[k + 14];
        const sx = Math.hypot(m[k], m[k + 2]);
        const sz = Math.hypot(m[k + 8], m[k + 10]);
        if (sz < 1e-6 || sx < 1e-6) continue;
        const s = m[k + 8] / sz, c = m[k + 10] / sz;
        const width = r.slab[0] * sx, length = r.slab[2] * sz;
        const id = group.sources ? group.sources[i] : 0;
        const h = height(x, z);
        spans.push({ recipeId: group.recipeId, id, x, y, z, s, c, width, length, dy: y - h, elevated: Math.abs(y - h) > 1.25 });
      }
    }
  }
  return spans;
}

// Find true reciprocal nearest-neighbor longitudinal seams (same parent)
function findReciprocalSeams(spans, sameParentOnly = true) {
  const byParent = new Map();
  for (let i = 0; i < spans.length; i++) {
    const sp = spans[i];
    if (sp.elevated || sp.width < 2.5 || sp.length < 3 || sp.length > 20) continue;
    if (sameParentOnly && sp.id <= 0x80000000) continue;
    const key = sameParentOnly ? sp.id : 0;
    if (!byParent.has(key)) byParent.set(key, []);
    byParent.get(key).push(i);
  }

  // For each span end (front=+1, back=-1), find nearest aligned neighbor on that side
  const nearest = new Int32Array(spans.length * 2).fill(-1);
  const bestDist = new Float64Array(spans.length * 2).fill(Infinity);

  for (const list of byParent.values()) {
    if (sameParentOnly && list.length > 512) continue;
    for (let li = 0; li < list.length; li++) {
      const i = list[li];
      const a = spans[i];
      for (let lj = 0; lj < list.length; lj++) {
        if (li === lj) continue;
        const j = list[lj];
        const b = spans[j];
        const dx = b.x - a.x, dz = b.z - a.z;
        const dist = Math.hypot(dx, dz);
        if (dist < 0.25 || dist > 32) continue;
        const alongA = dx * a.s + dz * a.c;
        const gap = Math.abs(alongA) - 0.5 * (a.length + b.length);
        if (gap > 12 || gap < -2) continue;
        const acrossA = Math.abs(dx * a.c - dz * a.s);
        const acrossB = Math.abs(dx * b.c - dz * b.s);
        const minW = Math.min(a.width, b.width);
        if (Math.max(acrossA, acrossB) > Math.max(1.5, minW * 0.32)) continue;
        const dot = Math.abs(a.s * b.s + a.c * b.c);
        if (dot < 0.90) continue; // > 25 deg
        const endA = i * 2 + (alongA > 0 ? 1 : 0);
        const alongB = -dx * b.s - dz * b.c;
        const endB = j * 2 + (alongB > 0 ? 1 : 0);
        if (dist < bestDist[endA]) {
          bestDist[endA] = dist;
          nearest[endA] = endB;
        }
      }
    }
  }

  const seams = [];
  for (let ea = 0; ea < nearest.length; ea++) {
    const eb = nearest[ea];
    if (eb <= ea || nearest[eb] !== ea) continue;
    const i = ea >> 1, j = eb >> 1;
    const signA = ea & 1 ? 1 : -1;
    const signB = eb & 1 ? 1 : -1;
    const a = spans[i], b = spans[j];
    const ax = a.x + signA * 0.5 * a.length * a.s;
    const az = a.z + signA * 0.5 * a.length * a.c;
    const bx = b.x + signB * 0.5 * b.length * b.s;
    const bz = b.z + signB * 0.5 * b.length * b.c;
    const endDist = Math.hypot(bx - ax, bz - az);
    const dot = Math.abs(a.s * b.s + a.c * b.c);
    const angleDeg = (Math.acos(Math.min(1, dot)) * 180) / Math.PI;
    const widthRatio = Math.max(a.width, b.width) / Math.min(a.width, b.width);
    const dx = b.x - a.x, dz = b.z - a.z;
    const along = Math.abs(dx * a.s + dz * a.c);
    const gap = along - 0.5 * (a.length + b.length);
    const acrossMax = Math.max(Math.abs(dx * a.c - dz * a.s), Math.abs(dx * b.c - dz * b.s));
    const ay = ground(ax, az), by = ground(bx, bz);
    const hStep = Math.abs(ay - by);
    // Slope along each span near the endpoint
    const dStep = 0.5;
    const slopeA = (ground(ax, az) - ground(ax - signA * dStep * a.s, az - signA * dStep * a.c)) / dStep;
    const slopeB = (ground(bx - signB * dStep * b.s, bz - signB * dStep * b.c) - ground(bx, bz)) / dStep;
    const slopeDiff = Math.abs(slopeA - slopeB);
    seams.push({ a, b, gap, endDist, angleDeg, widthRatio, acrossMax, hStep, slopeDiff });
  }
  return seams;
}

console.log("\n=== 2. TRUE RECIPROCAL SAME-PARENT SEAMS (400 CHUNKS) ===");
const beforeAll = [], afterAll = [];
const categoriesAfter = {
  closed_le_005: 0,
  overlap_lt_neg005: 0,
  open_straight_compat: 0,
  open_curve_5to15: 0,
  open_curve_gt15: 0,
  open_width_8to25: 0,
  open_width_gt25: 0,
  open_lateral_gt115: 0,
};

for (const key of chunkFiles.keys()) {
  const chunk = loadChunk(key);
  const sb = extractSpans(chunk);
  beforeAll.push(...findReciprocalSeams(sb, true));
  const joined = joinRoadSpans(chunk, recipes, height);
  const sa = extractSpans(joined);
  const seamsA = findReciprocalSeams(sa, true);
  afterAll.push(...seamsA);
  for (const s of seamsA) {
    if (s.gap < -0.05) categoriesAfter.overlap_lt_neg005++;
    else if (s.endDist <= 0.05) categoriesAfter.closed_le_005++;
    else if (s.widthRatio > 1.25) categoriesAfter.open_width_gt25++;
    else if (s.widthRatio > 1.08) categoriesAfter.open_width_8to25++;
    else if (s.angleDeg > 15) categoriesAfter.open_curve_gt15++;
    else if (s.angleDeg > 5.73) categoriesAfter.open_curve_5to15++;
    else if (s.acrossMax > 1.15) categoriesAfter.open_lateral_gt115++;
    else categoriesAfter.open_straight_compat++;
  }
}

const stats = (arr, fn) => {
  const v = arr.map(fn).sort((a, b) => a - b);
  if (!v.length) return "n=0";
  const p = q => v[Math.min(v.length - 1, Math.floor(v.length * q))];
  return `n=${v.length} p50=${p(0.5).toFixed(4)} p95=${p(0.95).toFixed(4)} max=${p(1).toFixed(4)}`;
};

// Compatible seams (widthRatio <= 1.08, angleDeg <= 15)
const compatBefore = beforeAll.filter(s => s.widthRatio <= 1.08 && s.angleDeg <= 15 && s.gap >= -0.05);
const compatAfter = afterAll.filter(s => s.widthRatio <= 1.08 && s.angleDeg <= 15 && s.gap >= -0.05);
console.log("Total reciprocal same-parent seams:", beforeAll.length);
console.log("After current joinRoadSpans breakdown:", categoriesAfter);
console.log("Compat (w<=8%, ang<=15deg) BEFORE endDist:", stats(compatBefore, s => s.endDist));
console.log("Compat (w<=8%, ang<=15deg) AFTER  endDist:", stats(compatAfter, s => s.endDist));
console.log("Compat (w<=8%, ang<=15deg) AFTER  hStep:  ", stats(compatAfter, s => s.hStep));
console.log("Compat (w<=8%, ang<=15deg) AFTER  slope:  ", stats(compatAfter, s => s.slopeDiff));

// Check worst remaining straight-compatible seams
const worstStraight = afterAll
  .filter(s => s.widthRatio <= 1.08 && s.angleDeg <= 5.73 && s.acrossMax <= 1.15 && s.endDist > 0.05)
  .sort((a, b) => b.endDist - a.endDist);
console.log(`\nRemaining open straight-compatible same-parent seams: ${worstStraight.length}`);
for (const s of worstStraight.slice(0, 10)) {
  console.log(`  pos=(${s.a.x.toFixed(1)},${s.a.z.toFixed(1)})->(${s.b.x.toFixed(1)},${s.b.z.toFixed(1)}) gap=${s.gap.toFixed(2)}m endDist=${s.endDist.toFixed(2)}m ang=${s.angleDeg.toFixed(2)}deg w=${s.a.width.toFixed(2)}/${s.b.width.toFixed(2)} across=${s.acrossMax.toFixed(2)}m`);
}
