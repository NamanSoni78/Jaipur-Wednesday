import { readFileSync, readdirSync } from "node:fs";
import { hf, recipes, bake } from "../map-input.mjs";
import { carriagewayLinks } from "../../../../src/engine/roadJoints.ts";
import { alignFrontages } from "../../../../src/game/objects/frontage.ts";
import { fitTerraces } from "../../../../src/game/objects/terraces.ts";
import { applyLayout } from "../../../../src/game/objects/lotLayout.ts";

const read = (p) => JSON.parse(readFileSync(p, "utf8"));
const ground = (x, z) => hf.groundMeshHeightAt(x, z);
const plan = read("src/game/objects/lotFit.json");

const world = "public/world/part2/";

// 1. Check mid-edge foundation gaps (sampling 5x5 grid around perimeter of core)
// 2. Check panel-vs-core underside exposure on downhill side
// 3. Check door seating & roof/fixture attachment after applyLayout
// 4. Inspect the 4 stack_check kits & sample of part_bounds_outlier kits
let midEdgeGaps = 0, worstMidEdgeGap = 0;
let panelHangingBelowCore = 0, roofDetached = 0, fixtureDetached = 0;
let doorWallGapOver10cm = 0, worstDoorWallGap = 0;
let postLayoutDoorOver15 = 0;
let uphillWallBuriedCount = 0;

const specificRejects = [
  ["z15", "c10_10", 155],
  ["z15", "c10_10", 114],
  ["z15", "c11_9", 98],
  ["z15", "c11_9", 146],
  ["z15", "c10_9", 127],
  ["z15", "c10_10", 430],
  ["z15", "c10_10", 142],
];

for (const [zone, chunkKey, targetId] of specificRejects) {
  const chunk = bake(read(`${world}${zone}/chunks/${chunkKey}.json`));
  alignFrontages(chunk, recipes, ground, carriagewayLinks);
  console.log(`\n=== REJECT DETAIL: ${zone}/${chunkKey} id=${targetId} ===`);
  for (const g of chunk.layers[0].groups) {
    if (!g.sources) continue;
    const box = recipes.get(g.recipeId)?.bbox;
    for (let i = 0; i < g.count; i++) {
      if (g.sources[i] !== targetId) continue;
      const k = i * 16, m = g.matrices;
      const x = m[k+12], y = m[k+13], z = m[k+14];
      const gr = ground(x, z);
      const sx = Math.hypot(m[k], m[k+2]);
      console.log(`  ${g.recipeId.padEnd(44)} pos=(${x.toFixed(2)},${y.toFixed(2)},${z.toFixed(2)}) g=${gr.toFixed(2)} dy=${(y-gr).toFixed(2)} h=${(box[1]*m[k+5]).toFixed(2)} w=${(box[0]*sx).toFixed(2)}`);
    }
  }
}

// Now scan all 400 chunks for geometry/attachment/foundation/roof defects after applyLayout
const worstDoorsByChunk = new Map();
for (const zone of readdirSync(world).filter((f) => /^z\d\d$/.test(f)).sort()) {
  const dir = world + zone + "/chunks/";
  for (const f of readdirSync(dir).filter((f) => /^c\d+_\d+\.json$/.test(f)).sort()) {
    const chunk = bake(read(dir + f));
    alignFrontages(chunk, recipes, ground, carriagewayLinks);
    fitTerraces(chunk, recipes, ground);
    applyLayout(chunk, recipes, ground, plan);
    if (!chunk.terraces) continue;

    for (const [id, blocks] of chunk.terraces) {
      const core = blocks.find((b) => b.finish === "core");
      if (!core) continue;
      const coreBot = core.y - core.h / 2;
      const coreTop = core.y + core.h / 2;
      // Check 9 points around perimeter (corners + mid-edges + center)
      for (const fu of [-0.5, 0, 0.5]) {
        for (const fv of [-0.5, 0, 0.5]) {
          const u = fu * core.w, v = fv * core.d;
          const wx = core.x + core.c * u + core.s * v;
          const wz = core.z - core.s * u + core.c * v;
          const g = ground(wx, wz);
          if (coreBot > g + 0.001) {
            midEdgeGaps++;
            worstMidEdgeGap = Math.max(worstMidEdgeGap, coreBot - g);
          }
        }
      }
      // Check fixtures & roofs for this source
      for (const g of chunk.layers[0].groups) {
        if (!g.sources) continue;
        for (let i = 0; i < g.count; i++) {
          if (g.sources[i] !== id) continue;
          const k = i * 16, m = g.matrices;
          const x = m[k+12], y = m[k+13], z = m[k+14];
          if (g.recipeId.startsWith("rooftop.")) {
            const err = Math.abs(y - (coreTop + 0.105));
            if (err > 0.05) fixtureDetached++;
          } else if (g.recipeId.startsWith("theme.roof.")) {
            const dx = x - core.x, dz = z - core.z;
            const u = dx * core.c - dz * core.s, v = dx * core.s + dz * core.c;
            if (Math.abs(u) > core.w / 2 + 0.5 || Math.abs(v) > core.d / 2 + 0.5 || Math.abs(y - coreTop) > 0.4) {
              roofDetached++;
            }
          } else if (g.recipeId.startsWith("doors.")) {
            const gr = ground(x, z);
            const err = Math.abs(y - gr);
            if (err > 0.15) {
              postLayoutDoorOver15++;
              const ck = `${zone}/${chunk.key}`;
              worstDoorsByChunk.set(ck, (worstDoorsByChunk.get(ck) ?? 0) + 1);
            }
          }
        }
      }
    }
  }
}

console.log("\n=== 400-CHUNK GEOMETRY & ATTACHMENT CHECK ===");
console.log({ midEdgeGaps, worstMidEdgeGap, roofDetached, fixtureDetached, postLayoutDoorOver15 });
console.log("Chunks with >0.15m door errors:", [...worstDoorsByChunk.entries()].sort((a,b)=>b[1]-a[1]));
