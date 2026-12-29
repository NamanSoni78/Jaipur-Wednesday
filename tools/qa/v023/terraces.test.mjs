import { test } from "node:test";
import assert from "node:assert/strict";
import { fitTerraces } from "../../../src/game/objects/terraces.ts";
import { masonry } from "../../../src/engine/masonry.ts";
const wall = "walls_gates.wall.test",
  pier = "walls_gates.pillar.test",
  door = "doors.panel.test",
  roof = "theme.roof.test",
  sign = "signage.biz.test",
  fixture = "rooftop.tank.test";
const recipes = new Map(
  [
    [wall, [3, 2, 0.28]],
    [pier, [0.34, 2, 0.34]],
    [door, [1.4, 2.1, 0.16]],
    [roof, [3, 0.72, 3]],
    [sign, [1.8, 0.6, 0.08]],
    [fixture, [1, 1.2, 1]],
  ].map(([id, bbox]) => [id, { id, bbox }]),
);
function piece(recipeId, x, y, z, angle = 0, id = 1) {
  const c = Math.cos(angle),
    s = Math.sin(angle);
  return {
    recipeId,
    count: 1,
    reach: 2,
    sources: [id],
    matrices: Float32Array.from([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, x, y, z, 1]),
  };
}
function kit() {
  return [
    piece(wall, 0, 0, 2),
    piece(wall, 0, 2, 2),
    piece(pier, 2, 0.22, 2),
    piece(pier, -2, 0.12, 2),
    piece(wall, 0, 0.15, -2, Math.PI),
    piece(wall, 0, 2.15, -2, Math.PI),
    piece(door, 0, 0, 2.9),
    piece(roof, 0, 4, 2),
    piece(fixture, 0, 4.72, 2),
    piece(sign, 0, 1.7, 2.8, 0, 0),
  ];
}
function solve(groups, grade = () => 0) {
  const chunk = { layers: [{ layer: "buildings", groups, sphere: [0, 0, 0, 10] }] };
  const stats = fitTerraces(chunk, recipes, grade);
  return { chunk, stats, boxes: masonry(chunk, recipes, grade) };
}
test("stacked panels share a supported roof, cornice, sill and hanging sign", () => {
  const g = kit(),
    { chunk, stats, boxes } = solve(g, (x, z) => x * 0.16);
  assert.equal(stats.shells, 1);
  assert.equal(stats.mounted, 1);
  const [core, cap] = boxes;
  assert.ok(core.y - core.h / 2 < -0.32);
  assert.equal(core.finish, "core");
  assert.equal(core.levels, 2);
  assert.ok(core.h > core.levels * core.rise + 0.31);
  assert.ok(Math.abs(core.y + core.h / 2 - core.rise - g[1].matrices[13]) < 1e-5);
  assert.equal(cap.finish, "ledge");
  assert.ok(Math.abs(g[1].matrices[13] - g[5].matrices[13]) < 1e-5);
  assert.ok(Math.abs(g[1].matrices[13] + 2 * g[1].matrices[5] - cap.y) < 0.02);
  assert.ok(Math.abs(g[6].matrices[14] - 2.158) < 0.001);
  assert.ok(Math.abs(g[7].matrices[14]) < 0.55);
  assert.ok(Math.abs(g[8].matrices[13] - cap.y - cap.h / 2) < 0.02);
  assert.ok(Math.abs(g[9].matrices[14] - 2.128) < 0.001);
  assert.ok(chunk.layers[0].sphere[3] > 10);
  assert.throws(() => fitTerraces(chunk, recipes, () => 0));
});
test("one surviving elevation never claims a complete lot", () => {
  const g = kit().filter((p, i) => i !== 4 && i !== 5);
  const { stats, boxes } = solve(g);
  assert.equal(stats.strips, 1);
  assert.ok(boxes[0].d < 1.5);
});
test("avoid a steep plot, an internal partition and a mixed site", () => {
  for (const [extra, grade] of [
    [[], (x) => x],
    [[piece(wall, 0, 0, 0)]],
    [[piece("heritage.temple", 1, 0, 0)]],
  ]) {
    const g = [...kit(), ...extra];
    const before = g.map((p) => p.matrices.slice());
    assert.equal(solve(g, grade).stats.shells, 0);
    assert.deepEqual(
      g.map((p) => p.matrices),
      before,
    );
  }
});
test("source identity is required and signs facing away stay fixed", () => {
  const g = kit();
  g[9] = piece(sign, 0, 1, 2.8, Math.PI, 0);
  const foreign = piece(door, 0, 0, 2.91, 0, 2);
  const before = foreign.matrices.slice();
  assert.equal(solve([...g, foreign]).stats.mounted, 0);
  assert.deepEqual(foreign.matrices, before);
});
test("rotation and translation preserve the fitted dimensions", () => {
  const g = kit(),
    local = solve(kit());
  for (const p of g) {
    const m = p.matrices;
    for (const k of [0, 8, 12]) [m[k], m[k + 2]] = [m[k + 2], -m[k]];
    m[12] += 145;
    m[14] += 250;
  }
  const rotated = solve(g);
  assert.equal(rotated.stats.shells, 1);
  assert.equal(rotated.boxes[0].w, local.boxes[0].w);
  assert.ok(Math.abs(g[6].matrices[12] - 147.158) < 0.001);
});

test("a doorway spanning a joint clears both panel faces",()=>{
  const g=kit();
  g[0]=piece(wall,-1.56,0,1.99);
  g[1]=piece(wall,-1.56,2,1.99);
  g.push(piece(wall,1.56,0,2.01));
  const {stats}=solve(g);
  assert.equal(stats.doors,1);
  assert.ok(Math.abs(g[6].matrices[14]-(2.01+.14+.018))<1e-5);
});
