// Replay the runtime placement order over the authored map, without WebGL.
import { readFileSync, readdirSync } from "node:fs";
import assert from "node:assert/strict";
import { hf, recipes, bake } from "./map-input.mjs";
import { alignFrontages } from "../../../src/game/objects/frontage.ts";
import { carriagewayLinks } from "../../../src/engine/roadJoints.ts";
import { fitTerraces } from "../../../src/game/objects/terraces.ts";
import { applyLayout } from "../../../src/game/objects/lotLayout.ts";
import { seatEntrances } from "../../../src/game/objects/entrances.ts";
import { upperStoreys } from "../../../src/engine/upperStoreys.ts";

const world = "public/world/part2/";
const layout = JSON.parse(readFileSync("src/game/objects/lotFit.json"));
const ground = (x,z) => hf.groundMeshHeightAt(x,z);
const zones = {};
const totals = {chunks:0, bays:0, doors:0};
for (const zone of readdirSync(world).filter(z=>/^z\d\d$/.test(z)).sort()) {
  const dir = world + zone + "/chunks/";
  const stats = zones[zone] = {chunks:0, bays:0, doors:0};
  for (const f of readdirSync(dir).filter(f=>/^c\d+_\d+\.json$/.test(f))) {
    const chunk = bake(JSON.parse(readFileSync(dir+f)));
    stats.chunks++;
    chunk.totalPlacements = 0;
    for (const layer of chunk.layers) {
      layer.totalInstances = 0;
      for (const g of layer.groups) {
        g.colors = new Float32Array(g.count * 3);
        layer.totalInstances += g.count;
      }
      chunk.totalPlacements += layer.totalInstances;
    }
    alignFrontages(chunk, recipes, ground, carriagewayLinks);
    fitTerraces(chunk, recipes, ground);
    applyLayout(chunk, recipes, ground, layout);
    stats.doors += seatEntrances(chunk, recipes, ground);
    const walls = [];
    const view = upperStoreys(chunk, recipes, walls);
    const bays = chunk.totalPlacements - view.totalPlacements;
    assert.equal(walls.length, bays*2);
    for (let i=0; i<walls.length; i+=2) {
      const bay=walls[i], shade=walls[i+1];
      assert.equal(bay.finish,"bay");
      assert.equal(shade.finish,"ledge");
      assert.ok(Math.hypot(bay.x-shade.x,bay.z-shade.z) < (bay.d+shade.d)/2);
    }
    stats.bays += bays;
  }
  for (const k of Object.keys(totals)) totals[k] += stats[k];
}
assert.equal(totals.chunks,400);
assert.ok(totals.bays && totals.doors);
console.log(JSON.stringify({totals,zones},null,2));
