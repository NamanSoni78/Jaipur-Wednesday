import { readFileSync, readdirSync } from "node:fs";
import { hf, recipes, bake } from "../map-input.mjs";
import { fitTerraces } from "../../../../src/game/objects/terraces.ts";
import { masonry } from "../../../../src/engine/masonry.ts";

const PANEL_RE = /^(theme\.wall\.|walls_gates\.(wall|gate)\.|heritage\.(arch|haveli|fort\.(wall|merlon))\.|interior_arch\.(wall|arch)\.|rooftop\.parapet\.|doors\.frame\.)/;
const OPAQUE_WALL_RE = /^(theme\.wall\.|walls_gates\.wall\.|heritage\.haveli\.|interior_arch\.wall\.)/;
const VOID_RE = /^(walls_gates\.gate\.|heritage\.arch\.|interior_arch\.arch\.|doors\.)/;

const zones = readdirSync("public/world/part2").filter((z) => /^z\d+$/.test(z)).sort();
const grade = (x, z) => hf.heightAt(x, z);

function pointInOBB(px, py, pz, b, pad = 0) {
  if (py < b.y - b.h / 2 - pad || py > b.y + b.h / 2 + pad) return false;
  const dx = px - b.x, dz = pz - b.z;
  const u = dx * b.c - dz * b.s;
  const v = dx * b.s + dz * b.c;
  return Math.abs(u) <= b.w / 2 + pad && Math.abs(v) <= b.d / 2 + pad;
}

// Segment vs OBB intersection in 3D (slab method in box local space)
function segmentHitsOBB(ax, ay, az, bx, by, bz, box, shrink = 0.02) {
  const hw = Math.max(0.01, box.w / 2 - shrink);
  const hh = Math.max(0.01, box.h / 2 - shrink);
  const hd = Math.max(0.01, box.d / 2 - shrink);
  const dax = ax - box.x, daz = az - box.z;
  const dbx = bx - box.x, dbz = bz - box.z;
  const p0 = [dax * box.c - daz * box.s, ay - box.y, dax * box.s + daz * box.c];
  const p1 = [dbx * box.c - dbz * box.s, by - box.y, dbx * box.s + dbz * box.c];
  const ext = [hw, hh, hd];
  let tmin = 0, tmax = 1;
  for (let i = 0; i < 3; i++) {
    const d = p1[i] - p0[i];
    if (Math.abs(d) < 1e-9) {
      if (p0[i] < -ext[i] || p0[i] > ext[i]) return false;
    } else {
      let t1 = (-ext[i] - p0[i]) / d;
      let t2 = (ext[i] - p0[i]) / d;
      if (t1 > t2) [t1, t2] = [t2, t1];
      tmin = Math.max(tmin, t1);
      tmax = Math.min(tmax, t2);
      if (tmin > tmax) return false;
    }
  }
  return tmin <= tmax && tmax >= 0 && tmin <= 1;
}

// Approximate overlap volume of two OBBs using 2D sampling in XZ * vertical overlap
function obbOverlapVolume(a, b) {
  const y0 = Math.max(a.y - a.h / 2, b.y - b.h / 2);
  const y1 = Math.min(a.y + a.h / 2, b.y + b.h / 2);
  if (y1 <= y0 + 0.01) return 0;
  const radA = Math.hypot(a.w / 2, a.d / 2);
  const radB = Math.hypot(b.w / 2, b.d / 2);
  if (Math.hypot(a.x - b.x, a.z - b.z) >= radA + radB) return 0;
  // Exact 2D convex polygon intersection (Sutherland-Hodgman)
  const poly = (o) => {
    const hw = o.w / 2, hd = o.d / 2;
    return [[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd]].map(([u, v]) => [
      o.x + u * o.c + v * o.s,
      o.z - u * o.s + v * o.c,
    ]);
  };
  let subject = poly(a);
  const clip = poly(b);
  for (let i = 0; i < 4; i++) {
    const [x1, z1] = clip[i];
    const [x2, z2] = clip[(i + 1) % 4];
    const ex = x2 - x1, ez = z2 - z1;
    // CCW or CW? Check orientation of clip[2]
    const [x3, z3] = clip[(i + 2) % 4];
    const sign = (ex * (z3 - z1) - ez * (x3 - x1)) >= 0 ? 1 : -1;
    const inside = ([px, pz]) => sign * (ex * (pz - z1) - ez * (px - x1)) >= -1e-9;
    const out = [];
    for (let j = 0; j < subject.length; j++) {
      const S = subject[j];
      const E = subject[(j + 1) % subject.length];
      const sIn = inside(S), eIn = inside(E);
      if (eIn) {
        if (!sIn) out.push(intersect(S, E, [x1, z1], [x2, z2]));
        out.push(E);
      } else if (sIn) {
        out.push(intersect(S, E, [x1, z1], [x2, z2]));
      }
    }
    subject = out;
    if (subject.length < 3) return 0;
  }
  let area = 0;
  for (let i = 0; i < subject.length; i++) {
    const [x1, z1] = subject[i];
    const [x2, z2] = subject[(i + 1) % subject.length];
    area += x1 * z2 - x2 * z1;
  }
  return (Math.abs(area) / 2) * (y1 - y0);
}
function intersect([x1, y1], [x2, y2], [x3, y3], [x4, y4]) {
  const denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4);
  if (Math.abs(denom) < 1e-12) return [x1, y1];
  const t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom;
  return [x1 + t * (x2 - x1), y1 + t * (y2 - y1)];
}

let totalFallbackBacks = 0;
let totalTerraceBacks = 0;
let blockedGates = 0;
let blockedArches = 0;
let blockedDoors = 0;
let blockedOpeningsTotal = 0;
let unsupportedWallLen = 0;
let supportedWallLen = 0;
let totalOpaqueMultiPanels = 0;
let unsupportedMultiPanels = 0;
let duplicateFallbackVol = 0;
let duplicateTerraceVol = 0;
let overlappingFallbackPairs = 0;
let worstGap = 0;

const blockedSamples = [];
const unsupportedSamples = [];
const overlapSamples = [];

for (const zone of zones) {
  const dir = `public/world/part2/${zone}/chunks`;
  let files;
  try { files = readdirSync(dir).filter((f) => f.endsWith(".json")).sort(); } catch { continue; }
  for (const file of files) {
    const raw = JSON.parse(readFileSync(`${dir}/${file}`, "utf8"));
    const chunk = bake(raw);
    chunk.layers[0].layer = "buildings";
    fitTerraces(chunk, recipes, grade);
    const tCount = chunk.terraces ? [...chunk.terraces.values()].reduce((a, b) => a + b.length, 0) : 0;
    const allBacks = masonry(chunk, recipes, grade);
    const terraceBacks = allBacks.slice(0, tCount);
    const fbBacks = allBacks.slice(tCount);
    totalTerraceBacks += terraceBacks.length;
    totalFallbackBacks += fbBacks.length;

    // Collect unclaimed voids and opaque walls per source
    const bySource = new Map();
    for (const g of chunk.layers[0].groups) {
      if (!g.sources) continue;
      const box = recipes.get(g.recipeId)?.bbox;
      if (!box) continue;
      const m = g.matrices;
      for (let i = 0; i < g.count; i++) {
        const key = g.sources[i];
        if (!key || key >= 0x80000000 || chunk.terraces?.has(key)) continue;
        const isVoid = VOID_RE.test(g.recipeId);
        const isWall = OPAQUE_WALL_RE.test(g.recipeId);
        if (!isVoid && !isWall) continue;
        const a = i * 16;
        const sx = Math.hypot(m[a], m[a + 2]);
        if (!sx) continue;
        const item = {
          id: g.recipeId, isVoid, isWall,
          x: m[a + 12], y: m[a + 13], z: m[a + 14],
          c: m[a] / sx, s: -m[a + 2] / sx,
          w: box[0] * sx, h: box[1] * Math.abs(m[a + 5]), d: box[2] * Math.hypot(m[a + 8], m[a + 10]),
        };
        const arr = bySource.get(key) ?? [];
        arr.push(item);
        bySource.set(key, arr);
      }
    }

    // Check openings against fallback backings (segment through opening normal, ±1.2m)
    for (const [key, items] of bySource) {
      const walls = items.filter((p) => p.isWall);
      const voids = items.filter((p) => p.isVoid);

      for (const v of voids) {
        const midY = v.y + Math.min(v.h * 0.5, 1.3);
        // Trace segment from front (+1.0m) to back (-1.5m) along local Z (s, c)
        const ax = v.x + 1.0 * v.s, az = v.z + 1.0 * v.c;
        const bx = v.x - 1.5 * v.s, bz = v.z - 1.5 * v.c;
        const hit = fbBacks.find((b) => segmentHitsOBB(ax, midY, az, bx, midY, bz, b));
        if (hit) {
          blockedOpeningsTotal++;
          if (v.id.startsWith("walls_gates.gate.")) blockedGates++;
          else if (v.id.includes(".arch.")) blockedArches++;
          else blockedDoors++;
          if (blockedSamples.length < 15) {
            blockedSamples.push({ zone, chunk: file.replace(".json", ""), key, recipe: v.id, x: +v.x.toFixed(1), z: +v.z.toFixed(1), hitW: +hit.w.toFixed(2), hitH: +hit.h.toFixed(2) });
          }
        }
      }

      // Check multi-storey opaque wall support
      if (walls.length < 2) continue;
      const yMin = Math.min(...walls.map((w) => w.y));
      const yMax = Math.max(...walls.map((w) => w.y));
      if (yMax - yMin <= 1.25) continue;

      for (const w of walls) {
        totalOpaqueMultiPanels++;
        // Check if panel center has a backing behind it (either -normal or +normal within 1.4m)
        const midY = w.y + w.h * 0.5;
        const p1x = w.x - 0.8 * w.s, p1z = w.z - 0.8 * w.c;
        const p2x = w.x + 0.8 * w.s, p2z = w.z + 0.8 * w.c;
        const backed = fbBacks.some((b) =>
          segmentHitsOBB(w.x, midY, w.z, p1x, midY, p1z, b, 0) ||
          segmentHitsOBB(w.x, midY, w.z, p2x, midY, p2z, b, 0)
        );
        if (backed) {
          supportedWallLen += w.w;
        } else {
          unsupportedWallLen += w.w;
          unsupportedMultiPanels++;
          if (w.w > worstGap) worstGap = w.w;
          if (unsupportedSamples.length < 15 && w.w >= 2.0) {
            unsupportedSamples.push({ zone, chunk: file.replace(".json", ""), key, recipe: w.id, x: +w.x.toFixed(1), y: +w.y.toFixed(1), z: +w.z.toFixed(1), w: +w.w.toFixed(2), h: +w.h.toFixed(2), nWalls: walls.length });
          }
        }
      }
    }

    // Check duplicate/overlapping fallback backing volumes
    for (let i = 0; i < fbBacks.length; i++) {
      for (let j = i + 1; j < fbBacks.length; j++) {
        const vol = obbOverlapVolume(fbBacks[i], fbBacks[j]);
        if (vol > 0.05) {
          overlappingFallbackPairs++;
          duplicateFallbackVol += vol;
          if (overlapSamples.length < 10 && vol > 1.0) {
            overlapSamples.push({ zone, chunk: file.replace(".json", ""), x: +fbBacks[i].x.toFixed(1), z: +fbBacks[i].z.toFixed(1), vol: +vol.toFixed(2) });
          }
        }
      }
      for (let j = 0; j < terraceBacks.length; j++) {
        const vol = obbOverlapVolume(fbBacks[i], terraceBacks[j]);
        if (vol > 0.05) duplicateTerraceVol += vol;
      }
    }
  }
}

console.log(JSON.stringify({
  totalTerraceBacks,
  totalFallbackBacks,
  blockedOpeningsTotal,
  blockedGates,
  blockedArches,
  blockedDoors,
  totalOpaqueMultiPanels,
  unsupportedMultiPanels,
  supportedWallLenM: +supportedWallLen.toFixed(1),
  unsupportedWallLenM: +unsupportedWallLen.toFixed(1),
  worstExposedPanelW: +worstGap.toFixed(2),
  overlappingFallbackPairs,
  duplicateFallbackVolM3: +duplicateFallbackVol.toFixed(1),
  duplicateTerraceVolM3: +duplicateTerraceVol.toFixed(1),
  blockedSamples,
  unsupportedSamples,
  overlapSamples,
}, null, 2));
