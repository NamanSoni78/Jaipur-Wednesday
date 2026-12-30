import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import assert from "node:assert/strict";
import { hf, recipes, bake } from "./map-input.mjs";
import { alignFrontages } from "../../../src/game/objects/frontage.ts";
import { carriagewayLinks } from "../../../src/engine/roadJoints.ts";
import { fitTerraces } from "../../../src/game/objects/terraces.ts";
import { parallelLanes } from "../../../src/game/objects/parallelLanes.ts";
import { applyLayout } from "../../../src/game/objects/lotLayout.ts";
import { approachBins, nearbyObstacles, streetDoors, entryBins, nearbyDoors } from "../../../src/game/objects/streetDoors.ts";
import { fitServiceEnds } from "../../../src/game/objects/serviceEnds.ts";
import { seatEntrances } from "../../../src/game/objects/entrances.ts";
import { fitThresholds, approach, blocksEntry, entranceHeading } from "../../../src/game/objects/thresholds.ts";
import { houseStyle } from "../../../src/engine/roomPlan.ts";
import { footprint } from "../../../src/engine/contact.ts";

const read = path => JSON.parse(readFileSync(path));
const { lotFit, streetProfiles, streetTurns } = Object.fromEntries(
  ["lotFit", "streetProfiles", "streetTurns"].map(k => [k, read("src/game/objects/" + k + ".json")]),
);
const ground = (x, z) => hf.groundMeshHeightAt(x, z);
const root = "public/world/part2/";
const zones = {}, doors = [], grid = new Map(), candidates = [];
const cell = x => Math.floor(x / 12);
function bins(x, z, r, visit) {
  for (let i = cell(x-r); i <= cell(x+r); i++)
    for (let j = cell(z-r); j <= cell(z+r); j++) visit(i * 1024 + j);
}
function obstacle(b) {
  bins(b.x, b.z, b.w+b.d, k => {
    if (!grid.has(k)) grid.set(k, []);
    grid.get(k).push(b);
  });
}
let chunks = 0, rotated = 0, maxVisited = 0;
const keys = new Set();
for (const zone of readdirSync(root).filter(z => /^z\d\d$/.test(z)).sort()) {
  const dir = root + zone + "/chunks/";
  const row = zones[zone] = { turned: 0, panels: 0, clear: 0 };
  for (const f of readdirSync(dir).filter(f => /^c\d+_\d+\.json$/.test(f)).sort()) {
    const chunk = bake(read(dir + f));
    chunks++;
    const lookup = new Map();
    for (const layer of chunk.layers)
      for (const g of layer.groups) {
        g.colors = new Float32Array(g.count * 3);
        if (streetProfiles[g.recipeId]) for (const id of g.sources) lookup.set(id, g.recipeId);
      }
    parallelLanes(chunk, recipes, ground);
    alignFrontages(chunk, recipes, ground, carriagewayLinks);
    fitTerraces(chunk, recipes, ground);
    applyLayout(chunk, recipes, ground, lotFit);
    fitServiceEnds(chunk, recipes, ground);
    seatEntrances(chunk, recipes, ground);
    const existing = fitThresholds(chunk, recipes, ground);
    const entries = [], turns = streetTurns[chunk.key] ?? [];
    const count = streetDoors(chunk, streetProfiles, turns, ground, entries);
    assert.equal(count, turns.length, chunk.key + " stale turn");
    rotated += count;
    row.turned += count;
    row.panels += entries.length;
    for (const blocks of chunk.terraces?.values() ?? [])
      for (const b of blocks) if (b.finish === "core") obstacle({ ...b, w:b.w/2, d:b.d/2 });
    for (const layer of chunk.layers)
      for (const g of layer.groups)
        for (let i=0; i<g.count; i++) {
          const b = footprint(recipes.get(g.recipeId), g.matrices, i*16);
          if (b && b.w>=1 && b.d>=1 && !g.recipeId.includes("viaduct_pier")) obstacle(b);
        }
    candidates.push(...existing, ...entries);
    for (const e of entries) {
      const id = Number(e.key.split("/")[1]);
      assert.ok(!keys.has(e.key));
      keys.add(e.key);
      const x = e.x + 2.45 * e.nx, z = e.z + 2.45 * e.nz, y = hf.heightAt(x, z) + 1.55;
      doors.push({ e, zone, recipe:lookup.get(id), turned:turns.some(r => r[0]===id),
        x, y, z, heading:entranceHeading(e), plan:houseStyle(e.key).plan });
    }
  }
}
assert.equal(chunks, 400);
const plans = {}, photos = [], index = entryBins(candidates);
let maxWalls = 0;
const walls = approachBins([], 0, [...new Set([...grid.values()].flat())]);
for (const d of doors) {
  const { e, x, y, z } = d;
  let seen = false, visited = 0, nearest, best = Infinity;
  nearbyDoors(index, x, z, 4, candidate => {
    seen ||= candidate === e;
    visited++;
    const dist = approach(candidate, x, y, z, -e.nx, -e.nz);
    if (dist < best && !nearbyObstacles(walls,x,z)?.some(b => blocksEntry(b,x,z,candidate))) {
      best = dist;
      nearest = candidate;
    }
  });
  assert.ok(seen);
  maxVisited = Math.max(maxVisited, visited);
  maxWalls = Math.max(maxWalls, nearbyObstacles(walls,x,z)?.length ?? 0);
  if (!Number.isFinite(approach(e, x, y, z, -e.nx, -e.nz))) continue;
  let blocked = false;
  bins(x, z, 3, k => {
    if (grid.get(k)?.some(b => blocksEntry(b, x, z, e))) blocked = true;
  });
  assert.equal(blocked, !!nearbyObstacles(walls,x,z)?.some(b => blocksEntry(b,x,z,e)));
  if (blocked || nearest !== e) continue;
  zones[d.zone].clear++;
  plans[d.plan] = (plans[d.plan] ?? 0) + 1;
  photos.push(d);
}
const summary = { chunks, rotated, panels: doors.length, clear: photos.length, maxVisited, maxWalls, plans, zones };
const report = "fleet/part6/w7/street-entries.json";
if (process.argv.includes("--write")) writeFileSync(report, JSON.stringify(summary, null, 2) + "\n");
else assert.deepEqual(summary, read(report));
if (process.env.ENTRY_PROBES) writeFileSync(process.env.ENTRY_PROBES, JSON.stringify(photos));
console.log({ chunks, rotated, panels:doors.length, clear:photos.length, plans, maxVisited });
