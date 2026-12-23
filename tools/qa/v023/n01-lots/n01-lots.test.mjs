import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { applyLayout } from "../../../../src/game/objects/lotLayout.ts";
import { alignFrontages, penetration } from "../../../../src/game/objects/frontage.ts";
import { fitTerraces } from "../../../../src/game/objects/terraces.ts";
import { carriagewayLinks } from "../../../../src/engine/roadJoints.ts";

const readJson = (p) => JSON.parse(readFileSync(p, "utf8"));

function makeRotatedPart(recipeId, id, x, y, z, rad, sx = 1, sy = 1, sz = 1) {
  const c = Math.cos(rad), s = Math.sin(rad);
  return {
    recipeId,
    sources: [id],
    count: 1,
    reach: 6,
    matrices: Float32Array.from([
      c * sx, 0, -s * sx, 0,
      0, sy, 0, 0,
      s * sz, 0, c * sz, 0,
      x, y, z, 1,
    ]),
  };
}

function boxFromPart(group, idx, bbox) {
  const k = idx * 16, m = group.matrices;
  const sx = Math.hypot(m[k], m[k + 2]);
  const sz = Math.hypot(m[k + 8], m[k + 10]);
  return {
    x: m[k + 12],
    z: m[k + 14],
    c: m[k] / sx,
    s: -m[k + 2] / sx,
    w: (bbox[0] * sx) / 2,
    d: (bbox[2] * sz) / 2,
  };
}

test("rotated two-tile seam fixture separates identically in forward and reverse load order", () => {
  const recipes = new Map([
    ["walls_gates.wall.test", { id: "walls_gates.wall.test", bbox: [6, 3, 4] }],
    ["signage.shop.arch.bazaar.a", { id: "signage.shop.arch.bazaar.a", bbox: [2, 1.2, 0.16] }],
    ["doors.panel.carved.haveli_double_portal", { id: "doors.panel.carved.haveli_double_portal", bbox: [1.5, 2.2, 0.2] }],
  ]);
  const ground = (x, z) => 50 + 0.02 * (x - 200) + 0.01 * z;
  const radA = (37 * Math.PI) / 180;
  const radB = (127 * Math.PI) / 180;
  const layout = {
    c10_10: [[10, 2, 199.1, 100.0, -2.4, -1.1, 1]],
    c11_10: [[20, 1, 201.4, 100.5, 2.1, 0.8, 1]],
  };

  function buildAndApply(order) {
    const out = {};
    for (const key of order) {
      if (key === "c10_10") {
        const wall = makeRotatedPart("walls_gates.wall.test", 10, 199.1, ground(199.1, 100.0), 100.0, radA);
        const door = makeRotatedPart("doors.panel.carved.haveli_double_portal", 10, 199.1, ground(199.1, 100.0), 100.0, radA);
        const core = { x: 199.1, y: ground(199.1, 100.0) + 1.5, z: 100.0, c: Math.cos(radA), s: Math.sin(radA), w: 6, d: 4, h: 3, finish: "core" };
        const chunk = { key: "c10_10", layers: [{ groups: [wall, door], sphere: [199, 50, 100, 15] }], terraces: new Map([[10, [core]]]) };
        assert.equal(applyLayout(chunk, recipes, ground, layout), 1);
        out.A = { box: boxFromPart(wall, 0, [6, 3, 4]), doorY: door.matrices[13], core };
      } else {
        const wall = makeRotatedPart("walls_gates.wall.test", 20, 201.4, ground(201.4, 100.5), 100.5, radB);
        const chunk = { key: "c11_10", layers: [{ groups: [wall], sphere: [201, 50, 100, 15] }] };
        assert.equal(applyLayout(chunk, recipes, ground, layout), 1);
        out.B = { box: boxFromPart(wall, 0, [6, 3, 4]) };
      }
    }
    return out;
  }

  const fwd = buildAndApply(["c10_10", "c11_10"]);
  const rev = buildAndApply(["c11_10", "c10_10"]);
  assert.deepEqual(fwd, rev);
  assert.equal(penetration(fwd.A.box, fwd.B.box, 0), undefined);
  // Core downhill foundation reaches below ground
  const gCenter = ground(fwd.A.core.x, fwd.A.core.z);
  assert.ok(fwd.A.core.y - fwd.A.core.h / 2 <= gCenter);
});

test("negative control: protected heritage compound refuses movement", () => {
  const plan = readJson("src/game/objects/lotFit.json");
  const csv = readFileSync("fleet/part6/w7/overlap.csv", "utf8").trim().split("\n").slice(1);
  // Heritage temple compound z23/c12_15:b646 (source 647) and b653 (source 654) must stay unmoved
  const c12 = plan["c12_15"] ?? [];
  assert.equal(c12.find((r) => r[0] === 647), undefined, "protected heritage b646 must not move");
  assert.equal(c12.find((r) => r[0] === 654), undefined, "protected heritage b653 must not move");
  // Market plaza z18/c4_11:b218 (source 219) and corner plaza z24/c14_15:b248 (source 249) must stay unmoved
  assert.equal((plan["c4_11"] ?? []).find((r) => r[0] === 219), undefined, "protected market plaza b218 must not move");
  assert.equal((plan["c14_15"] ?? []).find((r) => r[0] === 249), undefined, "protected corner plaza b248 must not move");
  // Verify heritage.temple.* rows remain marked fixed
  const templeRows = csv.filter((l) => l.includes(",heritage.temple."));
  assert.ok(templeRows.length > 0);
  for (const r of templeRows) {
    const c = r.split(",");
    if (c[3].startsWith("heritage.temple.")) assert.equal(c[10], "true");
    if (c[7].startsWith("heritage.temple.")) assert.equal(c[11], "true");
  }
});

test("both previously failing tile-seam pairs separate in forward and reverse load order", async () => {
  const { bake, recipes, hf } = await import("../map-input.mjs");
  const ground = (x, z) => hf.groundMeshHeightAt(x, z);
  const plan = readJson("src/game/objects/lotFit.json");

  function evalPair(pair) {
    return pair.map(([zone, key, srcId]) => {
      const tile = bake(readJson(`public/world/part2/${zone}/chunks/${key}.json`));
      alignFrontages(tile, recipes, ground, carriagewayLinks);
      fitTerraces(tile, recipes, ground);
      if (plan[key]?.length) assert.equal(applyLayout(tile, recipes, ground, plan), plan[key].length);
      const boxes = [];
      for (const layer of tile.layers) {
        for (const g of layer.groups) {
          if (!g.sources) continue;
          const r = recipes.get(g.recipeId);
          if (!r?.bbox) continue;
          for (let i = 0; i < g.count; i++) {
            if (g.sources[i] === srcId) boxes.push(boxFromPart(g, i, r.bbox));
          }
        }
      }
      assert.ok(boxes.length > 0, `expected parts for ${zone}/${key}:${srcId}`);
      return boxes;
    });
  }

  // Seam #6: z18/c4_11:b218 (source 219) <-> z14/c5_11:b6 (source 7)
  const seam6 = [["z18", "c4_11", 219], ["z14", "c5_11", 7]];
  const s6Fwd = evalPair(seam6);
  const s6Rev = evalPair(seam6.slice().reverse()).reverse();
  assert.deepEqual(s6Fwd, s6Rev);
  for (const a of s6Fwd[0]) for (const b of s6Fwd[1]) {
    assert.equal(penetration(a, b, 0), undefined, "seam c4_11:b218 <-> c5_11:b6 must not penetrate");
  }

  // Seam #14: z23/c13_15:b691 (source 692) <-> z24/c14_15:b248 (source 249)
  const seam14 = [["z23", "c13_15", 692], ["z24", "c14_15", 249]];
  const s14Fwd = evalPair(seam14);
  const s14Rev = evalPair(seam14.slice().reverse()).reverse();
  assert.deepEqual(s14Fwd, s14Rev);
  for (const a of s14Fwd[0]) for (const b of s14Fwd[1]) {
    assert.equal(penetration(a, b, 0), undefined, "seam c13_15:b691 <-> c14_15:b248 must not penetrate");
  }
});

test("overlap audit acceptance targets are met with zero regressions", () => {
  const overview = readJson("fleet/part6/w7/overlap.json");
  assert.ok(overview.after.overlaps <= 35, `raw overlaps ${overview.after.overlaps} must be <= 35`);
  assert.ok(overview.after.deep < 36, `deep overlaps ${overview.after.deep} must be < 36`);
  assert.equal(overview.after.seams, 0, `seam overlaps ${overview.after.seams} must be 0`);
  assert.equal(overview.worse, 0, `worsened pairs ${overview.worse} must be 0`);
});
