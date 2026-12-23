import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { hf, recipes, bake } from "../map-input.mjs";
import { carriagewayLinks } from "../../../../src/engine/roadJoints.ts";
import { alignFrontages } from "../../../../src/game/objects/frontage.ts";
import { fitTerraces } from "../../../../src/game/objects/terraces.ts";
import { applyLayout } from "../../../../src/game/objects/lotLayout.ts";
import { masonry } from "../../../../src/engine/masonry.ts";

const read = (p) => JSON.parse(readFileSync(p, "utf8"));
const ground = (x, z) => hf.groundMeshHeightAt(x, z);
const plan = read("src/game/objects/lotFit.json");

function loadChunk(zone, key) {
  const tile = bake(read(`public/world/part2/${zone}/chunks/${key}.json`));
  alignFrontages(tile, recipes, ground, carriagewayLinks);
  const stats = fitTerraces(tile, recipes, ground);
  const applied = applyLayout(tile, recipes, ground, plan);
  return { tile, stats, applied };
}

function measureSource(tile, id) {
  const blocks = tile.terraces?.get(id);
  const core = blocks?.find((b) => b.finish === "core");
  const ledge = blocks?.find((b) => b.finish === "ledge");
  const doors = [];
  const wallLevels = new Set();
  const roofs = [];
  const fixtures = [];
  for (const g of tile.layers[0].groups) {
    if (!g.sources) continue;
    const m = g.matrices;
    for (let i = 0; i < g.count; i++) {
      if (g.sources[i] !== id) continue;
      const k = i * 16;
      const x = m[k + 12], y = m[k + 13], z = m[k + 14];
      const gr = ground(x, z);
      if (g.recipeId.startsWith("doors.")) doors.push({ x, y, z, gr, err: y - gr });
      else if (g.recipeId.startsWith("walls_gates.wall.")) wallLevels.add(y.toFixed(3));
      else if (g.recipeId.startsWith("theme.roof.")) roofs.push({ x, y, z });
      else if (g.recipeId.startsWith("rooftop.")) fixtures.push({ x, y, z });
    }
  }
  let worstCornerGap = -Infinity, minG = Infinity, maxG = -Infinity;
  if (core) {
    const bot = core.y - core.h / 2;
    for (const fu of [-0.5, 0, 0.5]) {
      for (const fv of [-0.5, 0, 0.5]) {
        const u = fu * core.w, v = fv * core.d;
        const wx = core.x + core.c * u + core.s * v;
        const wz = core.z - core.s * u + core.c * v;
        const g = ground(wx, wz);
        minG = Math.min(minG, g);
        maxG = Math.max(maxG, g);
        worstCornerGap = Math.max(worstCornerGap, bot - g);
      }
    }
  }
  return { core, ledge, doors, wallLevels, roofs, fixtures, worstCornerGap, minG, maxG };
}

test("regression: previously buried/floating doors across z15/c10_10, z15/c10_9, z15/c11_9 sit within 0.15m of grade", () => {
  // Real failures found across three different chunks:
  // z15/c10_10: id=103 (-0.644m), id=194 (-0.614m), id=196 (-0.167m)
  // z15/c10_9:  id=96 (-0.517m), id=124 (-0.511m, slope shell), id=4 (+0.223m floating)
  // z15/c11_9:  id=474 (-0.536m), id=469 (+0.361m floating)
  const cases = [
    ["z15", "c10_10", [103, 194, 183, 189, 190]],
    ["z15", "c10_9", [96, 124, 4]],
    ["z15", "c11_9", [474, 469]],
  ];
  for (const [zone, key, ids] of cases) {
    const { tile, applied } = loadChunk(zone, key);
    assert.equal(applied, plan[key].length, `${zone}/${key} must preserve all lotFit.json guards`);
    for (const id of ids) {
      const m = measureSource(tile, id);
      assert.ok(m.core, `${zone}/${key} id=${id} must be fitted`);
      assert.equal(m.doors.length, 1, `${zone}/${key} id=${id} must have 1 door`);
      assert.ok(
        Math.abs(m.doors[0].err) <= 0.15,
        `${zone}/${key} id=${id} door threshold error ${m.doors[0].err.toFixed(3)}m exceeds 0.15m`,
      );
      assert.ok(
        m.worstCornerGap <= 0,
        `${zone}/${key} id=${id} downhill foundation gap ${m.worstCornerGap.toFixed(3)}m`,
      );
      assert.ok(
        m.core.y + m.core.h / 2 >= m.maxG + 0.5,
        `${zone}/${key} id=${id} uphill roof buried (margin ${(m.core.y + m.core.h / 2 - m.maxG).toFixed(2)}m)`,
      );
    }
  }
});

test("regression: steep uphill-door hillside house z15/c10_10 id=185 is recovered with level storeys and closed downhill foundation", () => {
  const { tile, applied } = loadChunk("z15", "c10_10");
  assert.equal(applied, plan["c10_10"].length, "z15/c10_10 lotFit.json guards must stay intact");
  const m = measureSource(tile, 185);
  assert.ok(m.core, "z15/c10_10 id=185 should be recovered as a fitted hillside shell");
  assert.equal(m.wallLevels.size, 3, "id=185 must have 3 level storeys");
  assert.equal(m.doors.length, 1);
  assert.ok(Math.abs(m.doors[0].err) <= 0.15, `id=185 door err ${m.doors[0].err.toFixed(3)}m`);
  assert.ok(m.worstCornerGap <= -0.1, `id=185 downhill foundation must embed below grade`);
  assert.ok(m.roofs.length >= 1 && m.fixtures.length >= 1);
  const top = m.core.y + m.core.h / 2;
  assert.ok(Math.abs(m.fixtures[0].y - (top + 0.105)) < 0.02, "rooftop clothesline must sit on roof slab");
});

test("synthetic: missing ground-floor column, steep slope, strip, mixed-use and landmark negative controls", () => {
  const wall = "walls_gates.wall.test",
    pier = "walls_gates.pillar.test",
    door = "doors.panel.test",
    roof = "theme.roof.test",
    temple = "heritage.temple.test";
  const r = new Map(
    [
      [wall, [3, 2.2, 0.28]],
      [pier, [0.34, 2.2, 0.34]],
      [door, [1.4, 2.1, 0.16]],
      [roof, [3, 0.72, 3]],
      [temple, [4, 5, 4]],
    ].map(([id, bbox]) => [id, { id, bbox }]),
  );
  const piece = (recipeId, x, y, z, angle = 0, id = 1) => {
    const c = Math.cos(angle), s = Math.sin(angle);
    return {
      recipeId, count: 1, reach: 2, sources: [id],
      matrices: Float32Array.from([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, x, y, z, 1]),
    };
  };

  // 1. Steep slope with missing bottom panel on downhill column (offset=1)
  const steepGrade = (x, z) => x * 0.45 + z * 0.2;
  const steepGroups = [
    // Uphill wall (x=2): 2 storeys at ground
    piece(wall, 2, steepGrade(2, 0), 0, Math.PI / 2),
    piece(wall, 2, steepGrade(2, 0) + 2.2, 0, Math.PI / 2),
    // Downhill wall (x=-2): ground panel missing! Only upper panel at grade + 2.2
    piece(wall, -2, steepGrade(-2, 0) + 2.2, 0, -Math.PI / 2),
    // Front wall (z=2): 2 storeys
    piece(wall, 0, steepGrade(0, 2), 2, 0),
    piece(wall, 0, steepGrade(0, 2) + 2.2, 2, 0),
    // Corner posts
    piece(pier, 2, steepGrade(2, 2), 2, 0),
    piece(pier, -2, steepGrade(-2, 2), 2, 0),
    piece(pier, 2, steepGrade(2, -2), -2, 0),
    piece(pier, -2, steepGrade(-2, -2), -2, 0),
    // Door on uphill front-right
    piece(door, 0.5, steepGrade(0.5, 2.5), 2.5, 0),
    piece(roof, 0, steepGrade(0, 0) + 4.4, 0, 0),
  ];
  const steepChunk = { layers: [{ layer: "buildings", groups: steepGroups, sphere: [0, 0, 0, 15] }] };
  const steepStats = fitTerraces(steepChunk, r, steepGrade);
  assert.equal(steepStats.shells, 1, "steep missing-column house must fit");
  const steepCore = masonry(steepChunk, r, steepGrade).find((b) => b.finish === "core");
  const doorG = steepGroups[9].matrices;
  assert.ok(Math.abs(doorG[13] - steepGrade(doorG[12], doorG[14])) <= 0.15, "steep door within 0.15m of grade");
  assert.ok(steepCore.y - steepCore.h / 2 < steepGrade(-2, -2) - 0.2, "downhill corner embedded below grade");

  // 2. Negative control: mixed-use / landmark source must be rejected untouched
  const mixedGroups = [
    piece(wall, 0, 0, 2), piece(wall, 0, 2.2, 2),
    piece(wall, 0, 0, -2, Math.PI), piece(wall, 0, 2.2, -2, Math.PI),
    piece(pier, 2, 0, 2), piece(pier, -2, 0, 2),
    piece(door, 0, 0, 2.5),
    piece(temple, 0, 0, 0),
  ];
  const beforeMixed = mixedGroups.map((g) => g.matrices.slice());
  const mixedChunk = { layers: [{ layer: "buildings", groups: mixedGroups, sphere: [0, 0, 0, 15] }] };
  assert.equal(fitTerraces(mixedChunk, r, () => 0).shells, 0);
  assert.deepEqual(mixedGroups.map((g) => g.matrices), beforeMixed);

  // 3. Negative control: extreme cliff (> 7.5m relief) must stay rejected
  const cliffGrade = (x) => x * 2.5;
  const cliffGroups = [
    piece(wall, 0, cliffGrade(0), 2), piece(wall, 0, cliffGrade(0) + 2.2, 2),
    piece(wall, 0, cliffGrade(0), -2, Math.PI), piece(wall, 0, cliffGrade(0) + 2.2, -2, Math.PI),
    piece(pier, 2, cliffGrade(2), 2), piece(pier, -2, cliffGrade(-2), 2),
    piece(door, 0, cliffGrade(0), 2.5),
  ];
  const cliffChunk = { layers: [{ layer: "buildings", groups: cliffGroups, sphere: [0, 0, 0, 15] }] };
  assert.equal(fitTerraces(cliffChunk, r, cliffGrade).shells, 0);
});

test("synthetic: strip, convex ridge/gully mid-edge support, and attachment after scale/rotation/applyLayout", () => {
  const wall = "walls_gates.wall.test",
    pier = "walls_gates.pillar.test",
    door = "doors.panel.test",
    roof = "theme.roof.test",
    tank = "rooftop.tank.test",
    sign = "signage.biz.test";
  const r = new Map(
    [
      [wall, [3, 2.2, 0.28]],
      [pier, [0.34, 2.2, 0.34]],
      [door, [1.4, 2.1, 0.16]],
      [roof, [3, 0.72, 3]],
      [tank, [1, 1.1, 1]],
      [sign, [1.6, 0.55, 0.08]],
    ].map(([id, bbox]) => [id, { id, bbox }]),
  );
  const piece = (recipeId, x, y, z, angle = 0, id = 1) => {
    const c = Math.cos(angle), s = Math.sin(angle);
    return {
      recipeId, count: 1, reach: 2, sources: [id],
      matrices: Float32Array.from([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, x, y, z, 1]),
    };
  };

  // 1. Strip elevation (front wall only, no returns) stays shallow strip
  const stripGroups = [
    piece(wall, 0, 0, 2), piece(wall, 0, 2.2, 2),
    piece(pier, 2, 0, 2), piece(pier, -2, 0, 2),
    piece(door, 0, 0, 2.6),
  ];
  const stripChunk = { layers: [{ layer: "buildings", groups: stripGroups, sphere: [0, 0, 0, 12] }] };
  const stripStats = fitTerraces(stripChunk, r, () => 0);
  assert.equal(stripStats.strips, 1);
  assert.equal(stripStats.shells, 0);
  assert.ok(stripChunk.terraces.get(1)[0].d < 1.5);

  // 2. Concave mid-edge gully: corners at 0m, mid-front dips to -0.8m
  const gullyGrade = (x, z) => (Math.abs(x) < 0.5 && z > 1.5 ? -0.8 : 0);
  const gullyGroups = [
    piece(wall, 0, 0, 2), piece(wall, 0, 2.2, 2),
    piece(wall, 0, 0, -2, Math.PI), piece(wall, 0, 2.2, -2, Math.PI),
    piece(pier, 2, 0, 2), piece(pier, -2, 0, 2),
    piece(door, 0, -0.8, 2.4),
    piece(roof, 0, 4.4, 0),
    piece(tank, 0.6, 5.1, 0),
    piece(sign, 0, 1.9, 2.7, 0, 0),
  ];
  const gullyChunk = { key: "c10_10", layers: [{ layer: "buildings", groups: gullyGroups, sphere: [0, 0, 0, 15] }] };
  const gullyStats = fitTerraces(gullyChunk, r, gullyGrade);
  assert.equal(gullyStats.shells, 1);
  assert.equal(gullyStats.mounted, 1);
  const core = gullyChunk.terraces.get(1).find((b) => b.finish === "core");
  const ledge = gullyChunk.terraces.get(1).find((b) => b.finish === "ledge");
  // Core bottom must extend below the -0.8m mid-edge gully
  assert.ok(core.y - core.h / 2 < -0.8 - 0.3, `core bottom ${core.y - core.h / 2} must embed below -0.8m gully`);
  // Eave stays inside existing +0.48m envelope
  assert.ok(ledge.w <= core.w + 0.60 && ledge.d <= core.d + 0.60);
  // Apply lot move + scale and verify roof, tank, sign remain attached
  const cx = gullyGroups.slice(0, 9).reduce((s, g) => s + g.matrices[12], 0) / 9;
  const cz = gullyGroups.slice(0, 9).reduce((s, g) => s + g.matrices[14], 0) / 9;
  const applied = applyLayout(gullyChunk, r, gullyGrade, { c10_10: [[1, 9, +cx.toFixed(4), +cz.toFixed(4), 1.5, -1.0, 0.9]] });
  assert.equal(applied, 1);
  const topAfter = core.y + core.h / 2;
  assert.ok(Math.abs(gullyGroups[8].matrices[13] - (topAfter + 0.105)) < 0.03, "tank must remain on roof after applyLayout");
  assert.ok(Math.abs(gullyGroups[9].matrices[14] - (gullyGroups[0].matrices[14] + 0.14 + 0.012)) < 0.05, "sign must remain attached to wall after applyLayout");
});

test("regression: untagged AC unit on hillside house z15/c10_10 id=185 mounts flush and lifts with its host panel", () => {
  const { tile } = loadChunk("z15", "c10_10");
  // Find the untagged windows.ac.drip.pipe next to id=185's west wall
  const acGroup = tile.layers[0].groups.find((g) => g.recipeId === "windows.ac.drip.pipe");
  assert.ok(acGroup, "z15/c10_10 should contain windows.ac.drip.pipe");
  let found = null;
  for (let i = 0; i < acGroup.count; i++) {
    if (acGroup.sources?.[i]) continue;
    const k = i * 16;
    const x = acGroup.matrices[k + 12], y = acGroup.matrices[k + 13], z = acGroup.matrices[k + 14];
    if (Math.hypot(x - 269.3, z - 59.7) < 2.0) {
      found = { x, y, z };
      break;
    }
  }
  assert.ok(found, "id=185 west-wall AC unit must exist");
  // Before Try C it sat at y=82.26 (4.01m below the lifted wall panel) and x=268.85 (0.64m detached).
  // After mounting it should lift above y=85.5 and seat onto the wall plane (x > 269.1).
  assert.ok(found.y > 85.5, `id=185 AC unit should lift with host wall, got y=${found.y.toFixed(2)}`);
  assert.ok(found.x > 269.1, `id=185 AC unit should seat flush against west wall, got x=${found.x.toFixed(2)}`);
});
