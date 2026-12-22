import { readFileSync, readdirSync } from "node:fs";
import { hf, recipes, bake } from "../map-input.mjs";
import { fitTerraces } from "../../../../src/game/objects/terraces.ts";
import { masonry } from "../../../../src/engine/masonry.ts";

const PANEL_RE = /^(theme\.wall\.|walls_gates\.(wall|gate)\.|heritage\.(arch|haveli|fort\.(wall|merlon))\.|interior_arch\.(wall|arch)\.|rooftop\.parapet\.|doors\.frame\.)/;
const VOID_RE = /^(walls_gates\.gate\.|heritage\.arch\.|interior_arch\.arch\.|doors\.)/;

const zones = readdirSync("public/world/part2").filter((z) => /^z\d+$/.test(z)).sort();
const grade = (x, z) => hf.heightAt(x, z);

let totalChunks = 0;
let terraceSources = 0;
let terraceBackings = 0;
let unclaimedGroups = 0;
let unclaimedGroupsGe2 = 0;
let currentFallbackBackings = 0;
let fortGroups = 0;
let fortMerlonBackings = 0;

// Failure / geometry breakdown for unclaimed non-fort groups with >= 2 panels
const stats = {
  totalNonFort: 0,
  withBackings: 0,
  zeroBackings: 0,
  totalPanels: 0,
  backedPanelsEst: 0,
  unbackedSingleStorey: 0,
  unbackedMultiStorey: 0,
  hasVoidRecipe: 0,
  wideRunOver18m: 0,
  collinearGap45to9: 0,
  lShapeOrCorner: 0,
  opposedWalls: 0,
  rotatedNonAxis: 0,
  highStartAboveGrade: 0,
  narrowOrShortPanel: 0,
};

// Track interesting real-world sites for inspection
const examples = {
  unbackedMultiStorey: [],
  wideRuns: [],
  lShapes: [],
  opposedWalls: [],
  voidsAndGates: [],
  forts: [],
  highStart: [],
  nearCorridors: [],
};

const corridorCenters = [
  { name: "ward15", x: 156, z: 330 },
  { name: "ramganj", x: 2228, z: 1474 },
  { name: "east_seam", x: 2700, z: 2000 },
  { name: "north_lots", x: 250, z: 280 },
  { name: "hawa_mahal", x: 1400, z: 1480 },
  { name: "nahargarh", x: -340, z: 550 },
  { name: "jal_mahal", x: 2175, z: -2175 },
];

for (const zone of zones) {
  const dir = `public/world/part2/${zone}/chunks`;
  let files;
  try { files = readdirSync(dir).filter((f) => f.endsWith(".json")).sort(); } catch { continue; }
  for (const file of files) {
    totalChunks++;
    const raw = JSON.parse(readFileSync(`${dir}/${file}`, "utf8"));
    const chunk = bake(raw); chunk.layers[0].layer = "buildings";
    fitTerraces(chunk, recipes, grade);
    const tCount = chunk.terraces ? [...chunk.terraces.values()].reduce((a, b) => a + b.length, 0) : 0;
    terraceSources += chunk.terraces?.size ?? 0;
    terraceBackings += tCount;

    const allBackings = masonry(chunk, recipes, grade);
    const fallbackBackings = allBackings.slice(tCount);
    currentFallbackBackings += fallbackBackings.length;

    // Reconstruct unclaimed groups exactly as masonry() does
    const groups = new Map();
    const allSourceRecipes = new Map();
    for (const layer of chunk.layers) {
      if (layer.layer !== "buildings") continue;
      for (const g of layer.groups) {
        if (!g.sources) continue;
        const id = g.recipeId;
        const box = recipes.get(id)?.bbox;
        const m = g.matrices;
        for (let i = 0; i < g.count; i++) {
          const key = g.sources[i];
          if (!key || key >= 0x80000000 || chunk.terraces?.has(key)) continue;
          let rset = allSourceRecipes.get(key);
          if (!rset) { rset = new Set(); allSourceRecipes.set(key, rset); }
          rset.add(id);
          if (!PANEL_RE.test(id) || !box) continue;
          const a = i * 16;
          const scale = Math.hypot(m[a], m[a + 2]);
          if (!scale) continue;
          const list = groups.get(key) ?? [];
          list.push({
            x: m[a + 12], y: m[a + 13], z: m[a + 14],
            c: m[a] / scale, s: -m[a + 2] / scale,
            w: box[0] * scale, h: box[1] * Math.abs(m[a + 5]), d: box[2] * Math.hypot(m[a + 8], m[a + 10]),
            id,
          });
          groups.set(key, list);
        }
      }
    }

    for (const [key, list] of groups) {
      unclaimedGroups++;
      if (list.length < 2) continue;
      unclaimedGroupsGe2++;
      const fort = list.some((p) => p.id.startsWith("heritage.fort.wall."));
      if (fort) {
        fortGroups++;
        const merlons = list.filter((p) => p.id.startsWith("heritage.fort.merlon."));
        fortMerlonBackings += merlons.length;
        if (examples.forts.length < 8) {
          examples.forts.push({ zone, file, key, n: list.length, merlons: merlons.length, x: Math.round(list[0].x), z: Math.round(list[0].z) });
        }
        continue;
      }

      stats.totalNonFort++;
      stats.totalPanels += list.length;

      // Measure current masonry() output for this single group
      const subChunk = {
        layers: [{
          layer: "buildings",
          groups: list.map((p) => ({
            recipeId: p.id, count: 1, sources: [key],
            matrices: Float32Array.from([p.c, 0, -p.s, 0, 0, p.h / (recipes.get(p.id).bbox[1] || 1), 0, 0, p.s, 0, p.c, 0, p.x, p.y, p.z, 1]),
          })),
        }],
      };
      // Approximate by matching fallbackBackings near group bbox
      let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity, minY = Infinity, maxY = -Infinity;
      for (const p of list) {
        minX = Math.min(minX, p.x - p.w / 2); maxX = Math.max(maxX, p.x + p.w / 2);
        minZ = Math.min(minZ, p.z - p.w / 2); maxZ = Math.max(maxZ, p.z + p.w / 2);
        minY = Math.min(minY, p.y); maxY = Math.max(maxY, p.y + p.h);
      }
      const cx = (minX + maxX) / 2, cz = (minZ + maxZ) / 2;
      const nearbyBacks = fallbackBackings.filter((b) => Math.abs(b.x - cx) < (maxX - minX) / 2 + 3 && Math.abs(b.z - cz) < (maxZ - minZ) / 2 + 3);
      if (nearbyBacks.length > 0) stats.withBackings++;
      else stats.zeroBackings++;

      const ys = list.map((p) => p.y);
      const ySpan = Math.max(...ys) - Math.min(...ys);
      const isMulti = ySpan > 1.25;
      const rset = allSourceRecipes.get(key) ?? new Set();
      const hasVoid = [...rset].some((r) => VOID_RE.test(r));
      if (hasVoid) stats.hasVoidRecipe++;

      // Check orientation diversity
      let hasPerp = false, hasOpposed = false, hasRotated = false;
      const p0 = list[0];
      if (Math.abs(p0.c) < 0.99 && Math.abs(p0.s) < 0.99) hasRotated = true;
      for (const p of list) {
        const dot = p.c * p0.c + p.s * p0.s;
        if (Math.abs(dot) < 0.2) hasPerp = true;
        if (dot < -0.96) {
          const perpDist = Math.abs((p.x - p0.x) * p0.s + (p.z - p0.z) * p0.c);
          if (perpDist > 1.2) hasOpposed = true;
        }
      }
      if (hasPerp) stats.lShapeOrCorner++;
      if (hasOpposed) stats.opposedWalls++;
      if (hasRotated) stats.rotatedNonAxis++;

      const spanXZ = Math.max(maxX - minX, maxZ - minZ);
      if (spanXZ > 18) stats.wideRunOver18m++;

      const ground0 = grade(p0.x, p0.z);
      const allHighStart = list.every((p) => Math.abs(p.y - grade(p.x, p.z)) > 1.4);
      if (allHighStart) stats.highStartAboveGrade++;

      if (nearbyBacks.length === 0) {
        if (isMulti) stats.unbackedMultiStorey++;
        else stats.unbackedSingleStorey++;
      }

      const summary = {
        zone, file: file.replace(".json", ""), key, n: list.length, backs: nearbyBacks.length,
        cx: +cx.toFixed(1), cz: +cz.toFixed(1),
        spanX: +(maxX - minX).toFixed(1), spanZ: +(maxZ - minZ).toFixed(1),
        yMin: +minY.toFixed(1), yMax: +maxY.toFixed(1),
        isMulti, hasPerp, hasOpposed, hasVoid, allHighStart,
        recipes: [...rset].slice(0, 6),
      };

      for (const cc of corridorCenters) {
        if (Math.hypot(cx - cc.x, cz - cc.z) < 120 && examples.nearCorridors.length < 40) {
          if (nearbyBacks.length === 0 || hasPerp || hasVoid || spanXZ > 16) {
            examples.nearCorridors.push({ loc: cc.name, dist: Math.round(Math.hypot(cx - cc.x, cz - cc.z)), ...summary });
          }
        }
      }

      if (nearbyBacks.length === 0 && isMulti && examples.unbackedMultiStorey.length < 15) examples.unbackedMultiStorey.push(summary);
      if (spanXZ > 18 && isMulti && examples.wideRuns.length < 10) examples.wideRuns.push(summary);
      if (hasPerp && isMulti && examples.lShapes.length < 10) examples.lShapes.push(summary);
      if (hasOpposed && isMulti && examples.opposedWalls.length < 10) examples.opposedWalls.push(summary);
      if (hasVoid && examples.voidsAndGates.length < 10) examples.voidsAndGates.push(summary);
      if (allHighStart && isMulti && examples.highStart.length < 10) examples.highStart.push(summary);
    }
  }
}

console.log(JSON.stringify({
  totalChunks,
  terraceSources,
  terraceBackings,
  unclaimedGroups,
  unclaimedGroupsGe2,
  currentFallbackBackings,
  fortGroups,
  fortMerlonBackings,
  stats,
  examples: {
    unbackedMultiStorey: examples.unbackedMultiStorey.slice(0, 8),
    wideRuns: examples.wideRuns.slice(0, 6),
    lShapes: examples.lShapes.slice(0, 6),
    opposedWalls: examples.opposedWalls.slice(0, 6),
    voidsAndGates: examples.voidsAndGates.slice(0, 6),
    highStart: examples.highStart.slice(0, 6),
    nearCorridors: examples.nearCorridors.slice(0, 20),
  },
}, null, 2));
