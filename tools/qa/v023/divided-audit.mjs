// Count only new 3D spans, independently of terrain-mask extensions.
import { readFileSync, readdirSync } from "node:fs";
import assert from "node:assert/strict";
import { bake, recipes, hf } from "./map-input.mjs";
import { joinRoadSpans } from "../../../src/game/objects/roadSpans.ts";
const root = "public/world/part2";
let chunks = 0,
  added = 0;
const omissions = [];
const sites = [],
  shifts = [];
for (const zone of readdirSync(root)
  .filter((z) => /^z\d\d$/.test(z))
  .sort()) {
  const dir = root + "/" + zone + "/chunks/";
  for (const file of readdirSync(dir)
    .filter((f) => /^c\d+_\d+\.json$/.test(f))
    .sort()) {
    const raw = JSON.parse(readFileSync(dir + file, "utf8"));
    raw.placements = raw.placements.filter((p) =>
      p.ref.startsWith("roads.seg."),
    );
    const tile = bake(raw);
    tile.layers[0].layer = "roads";
    for (const g of tile.layers[0].groups)
      g.colors = new Float32Array(g.count * 3);
    const result = joinRoadSpans(tile, recipes, (x, z) => hf.heightAt(x, z));
    chunks++;
    for (const g of result.layers[0].groups) {
      let before = tile.layers[0].groups.find(
        (t) => t.recipeId === g.recipeId,
      );
      // Match the one known redundant island plate separately. Keep
      // the original addition and shift checks on every surviving span.
      if (tile.key === "c12_19" && g.recipeId === "roads.seg.1l_5m_plain" && g.count < before.count) {
        const original = before.matrices;
        const index = before.sources.findIndex((id,i) =>
          id === 0x80000001 && Math.abs(original[16*i+12]-990.6)<.001 &&
          Math.abs(original[16*i+14]-3755.36)<.001);
        assert.ok(index >= 0);
        assert.equal(g.count, before.count - 1);
        const keep = (_,i) => i !== index;
        assert.deepEqual(g.sources, before.sources.filter(keep));
        omissions.push([tile.key,g.recipeId,990.6,3755.36]);
        before = {...before, count:before.count-1,
          matrices:original.filter((_,i) => Math.floor(i/16)!==index)};
      }
      for (let i = 0; i < before.count; i++) {
        const k = i * 16,
          m = before.matrices,
          dest = g.matrices;
        const lateral =
          ((dest[k + 12] - m[k + 12]) * m[k] +
            (dest[k + 14] - m[k + 14]) * m[k + 2]) /
          Math.hypot(m[k], m[k + 2]);
        if (Math.abs(lateral) > 0.01)
          shifts.push([
            zone,
            tile.key,
            g.recipeId,
            m[k + 12],
            m[k + 14],
            +lateral.toFixed(3),
          ]);
      }
      const delta = g.count - before.count;
      assert.ok(delta >= 0);
      for (let i = before.count; i < g.count; i++) {
        const k = 16 * i;
        sites.push([
          zone,
          tile.key,
          g.recipeId,
          ...Array.from(g.matrices.slice(k + 12, k + 15), (v) => +v.toFixed(2)),
        ]);
      }
      added += delta;
    }
  }
}
assert.equal(chunks, 400);
assert.equal(omissions.length, 1);
console.log(JSON.stringify({ chunks, added, sites, shifts, omissions }, null, 2));
