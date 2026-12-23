import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { masonry } from "../../../../src/engine/masonry.ts";
import { fitTerraces } from "../../../../src/game/objects/terraces.ts";
import { hf, recipes as worldRecipes, bake } from "../map-input.mjs";

const synthRecipes = new Map(
  [
    ["walls_gates.wall.pink_fresh.h250_w3", [3, 2.5, 0.29]],
    ["walls_gates.wall.pink_fresh.h250_w1", [1, 2.5, 0.29]],
    ["walls_gates.wall.stone_rubble.broken_gap", [3, 2.0, 0.3]],
    ["walls_gates.gate.wicket_pedestrian.bars_100", [1.4, 2.2, 0.2]],
    ["interior_arch.arch.double_arcade_3m.a", [3.0, 3.0, 0.4]],
    ["heritage.arch.cusped_portal.a", [2.6, 3.0, 0.5]],
    ["doors.frame.stone.double_portal", [2.2, 2.7, 0.3]],
    ["heritage.fort.wall.rampart.a", [4, 3.5, 0.9]],
    ["heritage.fort.merlon.run.b", [3, 1.2, 0.5]],
    ["theme.wall.pink_bazaar.a", [3, 2.5, 0.25]],
    ["rooftop.parapet.coping.sandstone_2m", [2.04, 1.07, 0.26]],
    ["heritage.haveli.parapet.jali.a", [2.5, 1.05, 0.24]],
    ["doors.special.collapsible.shopfront_double", [2.4, 2.5, 0.2]],
  ].map(([id, bbox]) => [id, { id, bbox }]),
);

function mat(x, y, z, angle = 0, sx = 1, sy = 1, sz = 1) {
  const c = Math.cos(angle), s = Math.sin(angle);
  return [sx * c, 0, -sx * s, 0, 0, sy, 0, 0, sz * s, 0, sz * c, 0, x, y, z, 1];
}

function makeChunk(items, terraces) {
  const byId = new Map();
  for (const it of items) {
    const arr = byId.get(it.id) ?? [];
    arr.push(it);
    byId.set(it.id, arr);
  }
  const groups = [];
  for (const [recipeId, list] of byId) {
    const matrices = new Float32Array(list.length * 16);
    const sources = new Uint32Array(list.length);
    list.forEach((it, i) => {
      matrices.set(mat(it.x, it.y, it.z, it.a ?? 0, it.sx ?? 1, it.sy ?? 1, it.sz ?? 1), i * 16);
      sources[i] = it.src ?? 1;
    });
    groups.push({ recipeId, count: list.length, matrices, sources });
  }
  const chunk = { layers: [{ layer: "buildings", groups, sphere: [0, 0, 0, 40] }] };
  if (terraces) chunk.terraces = terraces;
  return chunk;
}

function segmentHitsOBB(ax, ay, az, bx, by, bz, box, shrink = 0.01) {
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

function obbOverlapVolume(a, b) {
  const y0 = Math.max(a.y - a.h / 2, b.y - b.h / 2);
  const y1 = Math.min(a.y + a.h / 2, b.y + b.h / 2);
  if (y1 <= y0 + 0.01) return 0;
  const poly = (o) => {
    const hw = o.w / 2, hd = o.d / 2;
    return [[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd]].map(([u, v]) => [
      o.x + u * o.c + v * o.s,
      o.z - u * o.s + v * o.c,
    ]);
  };
  const intersect = ([x1, y1], [x2, y2], [x3, y3], [x4, y4]) => {
    const denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4);
    if (Math.abs(denom) < 1e-12) return [x1, y1];
    const t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom;
    return [x1 + t * (x2 - x1), y1 + t * (y2 - y1)];
  };
  let subject = poly(a);
  const clip = poly(b);
  for (let i = 0; i < 4; i++) {
    const [x1, z1] = clip[i], [x2, z2] = clip[(i + 1) % 4], [x3, z3] = clip[(i + 2) % 4];
    const ex = x2 - x1, ez = z2 - z1;
    const sign = ex * (z3 - z1) - ez * (x3 - x1) >= 0 ? 1 : -1;
    const inside = ([px, pz]) => sign * (ex * (pz - z1) - ez * (px - x1)) >= -1e-9;
    const out = [];
    for (let j = 0; j < subject.length; j++) {
      const S = subject[j], E = subject[(j + 1) % subject.length];
      const sIn = inside(S), eIn = inside(E);
      if (eIn) { if (!sIn) out.push(intersect(S, E, [x1, z1], [x2, z2])); out.push(E); }
      else if (sIn) out.push(intersect(S, E, [x1, z1], [x2, z2]));
    }
    subject = out;
    if (subject.length < 3) return 0;
  }
  let area = 0;
  for (let i = 0; i < subject.length; i++) {
    const [x1, z1] = subject[i], [x2, z2] = subject[(i + 1) % subject.length];
    area += x1 * z2 - x2 * z1;
  }
  return (Math.abs(area) / 2) * (y1 - y0);
}

// --- 6 DISTINCT PANEL ASSEMBLIES ---

test("Assembly 1: 3-bay continuous multi-storey wall merges cleanly without fragmentation or top sky leak", () => {
  const id = "walls_gates.wall.pink_fresh.h250_w3";
  const chunk = makeChunk([
    { id, x: -3, y: 0, z: 0 }, { id, x: 0, y: 0, z: 0 }, { id, x: 3, y: 0, z: 0 },
    { id, x: -3, y: 2.5, z: 0 }, { id, x: 0, y: 2.5, z: 0 }, { id, x: 3, y: 2.5, z: 0 },
  ]);
  const backs = masonry(chunk, synthRecipes, () => 0);
  assert.equal(backs.length, 1, "Continuous 9m 3-bay wall should produce 1 seamless backing");
  assert.ok(backs[0].w >= 8.9 && backs[0].w <= 9.1, `Expected width ~9m, got ${backs[0].w}`);
  assert.ok(backs[0].y + backs[0].h / 2 >= 4.85, "Backing must reach upper wall top without sky leak");
  assert.ok(backs[0].y - backs[0].h / 2 < -0.5, "Backing must ground below grade");
});

test("Assembly 2: L-shape corner closes cleanly without overlapping duplicate volume", () => {
  const id = "walls_gates.wall.pink_fresh.h250_w3";
  // South wall facing +Z (a=0) from x=0..6, z=3; East wall facing +X (a=PI/2) from z=0..3, x=6
  const chunk = makeChunk([
    { id, x: 1.5, y: 0, z: 3, a: 0 }, { id, x: 4.5, y: 0, z: 3, a: 0 },
    { id, x: 1.5, y: 2.5, z: 3, a: 0 }, { id, x: 4.5, y: 2.5, z: 3, a: 0 },
    { id, x: 6, y: 0, z: 1.5, a: Math.PI / 2 }, { id, x: 6, y: 2.5, z: 1.5, a: Math.PI / 2 },
  ]);
  const backs = masonry(chunk, synthRecipes, () => 0);
  assert.equal(backs.length, 2, "L-shape should emit 2 perpendicular backings");
  const overlap = obbOverlapVolume(backs[0], backs[1]);
  assert.ok(overlap < 0.08, `L-corner backings must not overlap heavily (got ${overlap.toFixed(3)} m3)`);
});

test("Assembly 3: Opposed parallel walls stay inside source envelope without crossing or overlapping", () => {
  const id = "walls_gates.wall.pink_fresh.h250_w3";
  // Narrow 2.8m building: front wall at z=+1.4 facing +Z (a=0), back wall at z=-1.4 facing -Z (a=PI)
  const chunk = makeChunk([
    { id, x: 0, y: 0, z: 1.4, a: 0 }, { id, x: 0, y: 2.5, z: 1.4, a: 0 },
    { id, x: 0, y: 0, z: -1.4, a: Math.PI }, { id, x: 0, y: 2.5, z: -1.4, a: Math.PI },
  ]);
  const backs = masonry(chunk, synthRecipes, () => 0);
  assert.equal(backs.length, 2, "Opposed walls must remain separate backings");
  for (const b of backs) {
    assert.ok(b.z - b.d / 2 >= -1.42 && b.z + b.d / 2 <= 1.42, `Backing must stay inside [-1.4, 1.4], got z=${b.z} d=${b.d}`);
  }
  const overlap = obbOverlapVolume(backs[0], backs[1]);
  assert.ok(overlap < 0.05, `Opposed wall backings must not overlap (got ${overlap.toFixed(3)} m3)`);
});

test("Assembly 4: Rotated 37-deg wall with mixed 3m and 1m panels gets unified backing", () => {
  const w3 = "walls_gates.wall.pink_fresh.h250_w3";
  const w1 = "walls_gates.wall.pink_fresh.h250_w1";
  const a = (37 * Math.PI) / 180;
  const c = Math.cos(a), s = Math.sin(a);
  const pt = (u, y) => ({ x: u * c, y, z: -u * s, a });
  const chunk = makeChunk([
    { id: w3, ...pt(-2, 0) }, { id: w1, ...pt(0, 0) }, { id: w3, ...pt(2, 0) },
    { id: w3, ...pt(-2, 2.5) }, { id: w1, ...pt(0, 2.5) }, { id: w3, ...pt(2, 2.5) },
  ]);
  const backs = masonry(chunk, synthRecipes, () => 0);
  assert.equal(backs.length, 1, "Rotated 3m+1m+3m run should merge into 1 backing");
  assert.ok(backs[0].w >= 6.9 && backs[0].w <= 7.1, `Expected width ~7m, got ${backs[0].w}`);
});

test("Assembly 5: Sloped ground wall stays grounded at both uphill and downhill ends", () => {
  const id = "walls_gates.wall.pink_fresh.h250_w3";
  const grade = (x) => x * 0.25; // drops 1.5m across 6m
  const chunk = makeChunk([
    { id, x: -1.5, y: grade(-1.5), z: 0 }, { id, x: 1.5, y: grade(1.5), z: 0 },
    { id, x: -1.5, y: grade(-1.5) + 2.5, z: 0 }, { id, x: 1.5, y: grade(1.5) + 2.5, z: 0 },
  ]);
  const backs = masonry(chunk, synthRecipes, grade);
  assert.ok(backs.length >= 1);
  const minBottom = Math.min(...backs.map((b) => b.y - b.h / 2));
  assert.ok(minBottom <= grade(-3) - 0.3, `Downhill underside must seat below downhill grade (${grade(-3)}), got ${minBottom}`);
});

test("Assembly 6: Fort wall and fort merlons preserve dedicated stone treatment", () => {
  const chunk = makeChunk([
    { id: "heritage.fort.wall.rampart.a", x: 0, y: 0, z: 0 },
    { id: "heritage.fort.merlon.run.b", x: 0, y: 4.0, z: 0 },
  ]);
  const backs = masonry(chunk, synthRecipes, () => 0);
  assert.equal(backs.length, 1);
  assert.equal(backs[0].stone, true);
  assert.ok(backs[0].d >= 0.8 && backs[0].d <= 0.9);
});

// --- 4 INTENTIONAL VOIDS ---

test("Void 1: Open gate between two multi-storey wall wings stays 100% unblocked", () => {
  const wall = "walls_gates.wall.pink_fresh.h250_w3";
  const gate = "walls_gates.gate.wicket_pedestrian.bars_100";
  const chunk = makeChunk([
    { id: wall, x: -2.5, y: 0, z: 0 }, { id: wall, x: -2.5, y: 2.5, z: 0 },
    { id: gate, x: 0, y: 0, z: 0 },
    { id: wall, x: 2.5, y: 0, z: 0 }, { id: wall, x: 2.5, y: 2.5, z: 0 },
  ]);
  const backs = masonry(chunk, synthRecipes, () => 0);
  assert.equal(backs.length, 2, "Gate must split the wall into 2 flanking backings");
  for (const b of backs) {
    assert.equal(segmentHitsOBB(0, 1.1, 1.0, 0, 1.1, -1.5, b), false, "Gate passage must not be blocked");
  }
});

test("Void 2: Ground-floor double arcade stays open while upper opaque storey above it stays backed", () => {
  const arch = "interior_arch.arch.double_arcade_3m.a";
  const wall = "walls_gates.wall.pink_fresh.h250_w3";
  const chunk = makeChunk([
    { id: arch, x: 0, y: 0, z: 0 },
    { id: wall, x: 0, y: 3.0, z: 0 },
  ]);
  const backs = masonry(chunk, synthRecipes, () => 0);
  for (const b of backs) {
    assert.equal(segmentHitsOBB(0, 1.5, 1.0, 0, 1.5, -1.5, b), false, "Arcade opening must remain traversable");
  }
  const upperHit = backs.some((b) => segmentHitsOBB(0, 4.2, 0, 0, 4.2, -1.5, b));
  assert.equal(upperHit, true, "Upper opaque wall above arcade must still be backed");
});

test("Void 3: Heritage arch / stone portal stays unblocked", () => {
  const wall = "walls_gates.wall.pink_fresh.h250_w3";
  const portal = "doors.frame.stone.double_portal";
  const chunk = makeChunk([
    { id: wall, x: -2.6, y: 0, z: 0 }, { id: wall, x: -2.6, y: 2.5, z: 0 },
    { id: portal, x: 0, y: 0, z: 0 },
    { id: wall, x: 2.6, y: 0, z: 0 }, { id: wall, x: 2.6, y: 2.5, z: 0 },
  ]);
  const backs = masonry(chunk, synthRecipes, () => 0);
  for (const b of backs) {
    assert.equal(segmentHitsOBB(0, 1.3, 1.0, 0, 1.3, -1.5, b), false, "Stone portal must remain open");
  }
});

test("Void 4: Open courtyard between opposed walls and detached wing alley stay unblocked", () => {
  const wall = "walls_gates.wall.pink_fresh.h250_w3";
  // Courtyard 8m deep + 2.4m alley gap between two collinear wings
  const chunk = makeChunk([
    { id: wall, x: -2.7, y: 0, z: 4, a: 0 }, { id: wall, x: -2.7, y: 2.5, z: 4, a: 0 },
    { id: wall, x: 2.7, y: 0, z: 4, a: 0 }, { id: wall, x: 2.7, y: 2.5, z: 4, a: 0 },
    { id: wall, x: 0, y: 0, z: -4, a: Math.PI }, { id: wall, x: 0, y: 2.5, z: -4, a: Math.PI },
  ]);
  const backs = masonry(chunk, synthRecipes, () => 0);
  for (const b of backs) {
    assert.equal(segmentHitsOBB(0, 1.5, 5.0, 0, 1.5, -2.0, b), false, "Alley and courtyard center must remain open");
  }
});

// --- NEGATIVE CONTROLS & REAL WORLD DATA ---

test("Negative controls: empty IDs, road IDs, and existing terrace cores are never duplicated", () => {
  const wall = "walls_gates.wall.pink_fresh.h250_w3";
  const existingCore = { x: 10, y: 2, z: 10, c: 1, s: 0, w: 4, h: 5, d: 4, stone: false, finish: "core" };
  const chunk = makeChunk([
    { id: wall, x: 0, y: 0, z: 0, src: 0 }, { id: wall, x: 0, y: 2.5, z: 0, src: 0 },
    { id: wall, x: 5, y: 0, z: 0, src: 0x80000001 }, { id: wall, x: 5, y: 2.5, z: 0, src: 0x80000001 },
    { id: wall, x: 10, y: 0, z: 12, src: 7 }, { id: wall, x: 10, y: 2.5, z: 12, src: 7 },
  ], new Map([[7, [existingCore]]]));
  const backs = masonry(chunk, synthRecipes, () => 0);
  assert.equal(backs.length, 1);
  assert.strictEqual(backs[0], existingCore);
});

test("Real Jaipur chunks: z07/c12_3 arcades and z08/c15_4 wicket gate are unblocked, deterministic across reload order", () => {
  const grade = (x, z) => hf.heightAt(x, z);
  for (const [zone, file] of [["z07", "c12_3"], ["z08", "c15_4"], ["z15", "c10_10"]]) {
    const raw = JSON.parse(readFileSync(`public/world/part2/${zone}/chunks/${file}.json`, "utf8"));
    const chunk = bake(raw);
    chunk.layers[0].layer = "buildings";
    fitTerraces(chunk, worldRecipes, grade);
    const tCount = chunk.terraces ? [...chunk.terraces.values()].reduce((a, b) => a + b.length, 0) : 0;
    const backs = masonry(chunk, worldRecipes, grade);
    const fb = backs.slice(tCount);

    // Check zero blocked gates/arches in this chunk
    for (const g of chunk.layers[0].groups) {
      if (!g.sources || !/^(walls_gates\.gate\.|heritage\.arch\.|interior_arch\.arch\.)/.test(g.recipeId)) continue;
      const box = worldRecipes.get(g.recipeId)?.bbox;
      if (!box) continue;
      const m = g.matrices;
      for (let i = 0; i < g.count; i++) {
        const key = g.sources[i];
        if (!key || key >= 0x80000000 || chunk.terraces?.has(key)) continue;
        const a = i * 16, sx = Math.hypot(m[a], m[a + 2]);
        if (!sx) continue;
        const x = m[a + 12], y = m[a + 13], z = m[a + 14], c = m[a] / sx, s = -m[a + 2] / sx;
        const h = box[1] * Math.abs(m[a + 5]);
        const midY = y + Math.min(h * 0.5, 1.3);
        const hit = fb.find((b) => segmentHitsOBB(x + s, midY, z + c, x - 1.5 * s, midY, z - 1.5 * c, b, 0.02));
        assert.equal(hit, undefined, `${zone}/${file} key=${key} ${g.recipeId} must not be blocked`);
      }
    }

    // Reload determinism: reversed group order yields identical backing count
    const chunkRev = bake({ ...raw, placements: [...raw.placements].reverse() });
    chunkRev.layers[0].layer = "buildings";
    fitTerraces(chunkRev, worldRecipes, grade);
    const backsRev = masonry(chunkRev, worldRecipes, grade);
    assert.equal(backsRev.length, backs.length, `${zone}/${file} reload order must produce identical backing count`);
  }
});

// --- ROUND 2 REGRESSION TESTS ---

test("Round 2: Parapet-crowned tall ground walls (rooftop & heritage jali) receive backing without poking above parapet", () => {
  const wall = "walls_gates.wall.pink_fresh.h250_w3";
  const para = "rooftop.parapet.coping.sandstone_2m";
  const jali = "heritage.haveli.parapet.jali.a";
  const chunk = makeChunk([
    { id: wall, x: 0, y: 0, z: 0, src: 1 },
    { id: para, x: 0, y: 2.5, z: 0, src: 1 },
    { id: wall, x: 10, y: 0, z: 0, src: 2 },
    { id: jali, x: 10, y: 2.5, z: 0, src: 2 },
  ]);
  const backs = masonry(chunk, synthRecipes, () => 0);
  assert.equal(backs.length, 2, "Both parapet-crowned walls should receive 1 backing each");
  for (const b of backs) {
    assert.ok(b.y + b.h / 2 <= 3.15, `Backing top (${(b.y + b.h / 2).toFixed(2)}) must stay below parapet crest`);
    assert.ok(b.y + b.h / 2 >= 2.9, `Backing top (${(b.y + b.h / 2).toFixed(2)}) must reach wall top`);
  }
});

test("Round 2: Collapsible shopfront gate stays 100% unblocked", () => {
  const wall = "walls_gates.wall.pink_fresh.h250_w3";
  const gate = "doors.special.collapsible.shopfront_double";
  const chunk = makeChunk([
    { id: wall, x: -3, y: 0, z: 0 }, { id: wall, x: -3, y: 2.5, z: 0 },
    { id: gate, x: 0, y: 0, z: 0 }, { id: wall, x: 0, y: 2.5, z: 0 },
    { id: wall, x: 3, y: 0, z: 0 }, { id: wall, x: 3, y: 2.5, z: 0 },
  ]);
  const backs = masonry(chunk, synthRecipes, () => 0);
  for (const b of backs) {
    assert.equal(segmentHitsOBB(0, 1.2, 1.0, 0, 1.2, -1.5, b), false, "Collapsible shopfront gate must remain open");
  }
});

test("Round 2: Opposed back wall behind wicket gate clamps depth instead of dropping ground floor (z08/c15_4 + z03/c10_1)", () => {
  const grade = (x, z) => hf.heightAt(x, z);
  const rawZ08 = JSON.parse(readFileSync("public/world/part2/z08/chunks/c15_4.json", "utf8"));
  const chunkZ08 = bake(rawZ08);
  chunkZ08.layers[0].layer = "buildings";
  fitTerraces(chunkZ08, worldRecipes, grade);
  const backsZ08 = masonry(chunkZ08, worldRecipes, grade);
  const backWall = backsZ08.find((b) => Math.hypot(b.x - 2083.1, b.z + 2109.8) < 1.2);
  assert.ok(backWall, "Back wall behind z08_wicket should retain a depth-clamped backing");
  assert.ok(backWall.d >= 0.35 && backWall.d <= 0.9, `Expected clamped depth in [0.35, 0.9], got ${backWall.d}`);
  assert.ok(backWall.y - backWall.h / 2 < 29.0, "Back wall backing must stay grounded on the ground floor");

  const rawZ03 = JSON.parse(readFileSync("public/world/part2/z03/chunks/c10_1.json", "utf8"));
  const chunkZ03 = bake(rawZ03);
  chunkZ03.layers[0].layer = "buildings";
  fitTerraces(chunkZ03, worldRecipes, grade);
  const backsZ03 = masonry(chunkZ03, worldRecipes, grade);
  const houseBacks = backsZ03.filter((b) => Math.hypot(b.x - 324, b.z + 3221) < 8);
  assert.ok(houseBacks.length >= 2, `z03/c10_1 parapet-crowned house should recover >=2 backings, got ${houseBacks.length}`);
});

test("Round 2: Partial terrace-core overlap is trimmed without altering the existing terrace block", () => {
  const wall = "walls_gates.wall.pink_fresh.h250_w3";
  const existingCore = { x: 0, y: 2.2, z: -1.1, c: 1, s: 0, w: 6, h: 5.5, d: 1.0, stone: false, finish: "core" };
  const chunk = makeChunk([
    { id: wall, x: 0, y: 0, z: 0, src: 2 },
    { id: wall, x: 0, y: 2.5, z: 0, src: 2 },
  ], new Map([[1, [existingCore]]]));
  const backs = masonry(chunk, synthRecipes, () => 0);
  assert.strictEqual(backs[0], existingCore, "Existing terrace core must not be altered");
  if (backs.length > 1) {
    const overlap = obbOverlapVolume(backs[1], existingCore);
    assert.ok(overlap < 0.05, `Trimmed fallback backing must not overlap terrace core (got ${overlap.toFixed(3)} m3)`);
  }
});
