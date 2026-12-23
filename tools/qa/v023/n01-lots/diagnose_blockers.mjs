// Deep diagnostic for all movable and seam pairs in the 50-pair casebook.
// Checks: (1) which anonymous-* jharokhas/signs are matched by lotLayout's `extra` face-host logic,
// (2) exact neighborhood & grade/distance constraints around the 2 seam pairs and 4 both-movable pairs.
import { readFileSync } from "node:fs";
import { hf, recipes, bake } from "../map-input.mjs";
import { alignFrontages, penetration } from "../../../../src/game/objects/frontage.ts";
import { carriagewayLinks } from "../../../../src/engine/roadJoints.ts";
import { fitTerraces } from "../../../../src/game/objects/terraces.ts";
import { applyLayout, lotMembers } from "../../../../src/game/objects/lotLayout.ts";

const world = "public/world/part2/";
const ground = (x, z) => hf.groundMeshHeightAt(x, z);
const round = (n) => Math.round(n * 10000) / 10000;
const stockPlan = JSON.parse(readFileSync("src/game/objects/lotFit.json", "utf8"));
const casebook = JSON.parse(readFileSync("research/qa/part6-w7/n01-lots/casebook.json", "utf8"));

// Check z15 chunks for anonymous attachment ownership
for (const ck of ["c10_10", "c11_9", "c11_10"]) {
  const raw = JSON.parse(readFileSync(`${world}z15/chunks/${ck}.json`, "utf8"));
  const chunkBefore = bake(raw);
  alignFrontages(chunkBefore, recipes, ground, carriagewayLinks);
  fitTerraces(chunkBefore, recipes, ground);

  const chunkAfter = bake(raw);
  let sitesAfter;
  alignFrontages(chunkAfter, recipes, ground, carriagewayLinks, (all) => { sitesAfter = all; });
  fitTerraces(chunkAfter, recipes, ground);
  applyLayout(chunkAfter, recipes, ground, stockPlan);

  // Build map of untagged jharokhas/signs before vs after
  const movedUntagged = [];
  for (let li = 0; li < chunkBefore.layers.length; li++) {
    for (let gi = 0; gi < chunkBefore.layers[li].groups.length; gi++) {
      const gb = chunkBefore.layers[li].groups[gi];
      const ga = chunkAfter.layers[li].groups[gi];
      if (!/^(signage\.|windows\.arch|stairs_balconies\.jharokhas|lights\.post)\./.test(gb.recipeId)) continue;
      for (let i = 0; i < gb.count; i++) {
        if (gb.sources?.[i]) continue;
        const k = i * 16;
        const dx = ga.matrices[k + 12] - gb.matrices[k + 12];
        const dz = ga.matrices[k + 14] - gb.matrices[k + 14];
        if (Math.hypot(dx, dz) > 0.001) {
          movedUntagged.push({
            recipeId: gb.recipeId,
            bx: round(gb.matrices[k + 12]), bz: round(gb.matrices[k + 14]),
            ax: round(ga.matrices[k + 12]), az: round(ga.matrices[k + 14]),
            dx: round(dx), dz: round(dz),
          });
        }
      }
    }
  }
  const relevant = casebook.filter((e) => e.sideA.id.includes(ck) && e.sideA.id.includes("anonymous"));
  console.log(`\n=== z15/${ck}: ${relevant.length} anonymous residual pairs, ${movedUntagged.length} untagged attachments moved by applyLayout ===`);
  for (const e of relevant) {
    const [ax, az] = e.sideA.pos;
    const m = movedUntagged.find((u) => Math.hypot(u.ax - ax, u.az - az) < 0.05);
    console.log(
      `  #${e.rank} ${e.sideA.id} (${e.sideA.topRecipes[0][0]}) <-> ${e.sideB.id} | ` +
      `before=${e.beforeM}m after=${e.afterM}m | ` +
      `anonMovedByApplyLayout=${m ? `YES (dx=${m.dx}, dz=${m.dz})` : "NO"} | ` +
      `hostMove=${JSON.stringify(e.sideB.stockMove)}`
    );
  }
}

// Check seam #6 (c4_11:b218 <-> c5_11:b6) grade & clearance around b6
console.log("\n=== SEAM #6 DETAIL: z18/c4_11:b218 <-> z14/c5_11:b6 ===");
{
  const e6 = casebook.find((e) => e.rank === 6);
  const b6x = e6.sideB.pos[0], b6z = e6.sideB.pos[1];
  const origX = b6x - e6.sideB.stockMove.dx, origZ = b6z - e6.sideB.stockMove.dz;
  console.log(`b6 orig=(${round(origX)}, ${round(origZ)}) grade=${round(ground(origX, origZ))}`);
  for (let dz = -5; dz >= -10; dz -= 0.5) {
    const g = ground(origX, origZ + dz);
    console.log(`  dz=${dz.toFixed(1)} -> pos=(${round(origX)}, ${round(origZ + dz)}) dy=${round(g - ground(origX, origZ))}`);
  }
}

// Check seam #14 (c13_15:b691 <-> c14_15:b248)
console.log("\n=== SEAM #14 DETAIL: z23/c13_15:b691 <-> z24/c14_15:b248 ===");
{
  const e14 = casebook.find((e) => e.rank === 14);
  console.log("A (b691):", JSON.stringify(e14.sideA));
  console.log("B (b248):", JSON.stringify(e14.sideB));
}
