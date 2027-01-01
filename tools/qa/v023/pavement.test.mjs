import { laneFinish } from "../../../src/engine/laneFinish.ts";
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { vacancies, anchored, supportedEnds } from "./missing-streets.mjs";
import { roadInfill, completePavement } from "../../../src/engine/pavement.ts";
import { fitRoadWidths } from "../../../src/game/objects/roadWidths.ts";
import { surfaceKey, surfaceKind, clearRoadSurface } from "../../../src/game/objects/streetSurface.ts";

const read = (path) => JSON.parse(readFileSync(path));
const street = (x, z, w, d, c = 1, s = 0) => ({ x, z, c, s, w, d });
const pt = (x, z) => ({ x, z });
test("union of reversed, nested and crossing slabs leaves exactly the measured bare interval", () => {
  const a = pt(-4, -30),
    b = pt(-4, 29.5);
  const roads = [
    street(-4, -24, 2, 6),
    street(-4, -24, 1, 4, -1),
    street(-4, -11, 2, 7),
    street(-3, 18, 12, 6, 0, 1),
  ];
  const [g] = vacancies(a, b, roads);
  assert.equal(vacancies(a, b, roads).length, 1);
  assert.ok(Math.abs(g.a.z + 3.7) < 1e-8);
  assert.ok(Math.abs(g.b.z - 6.16) < 1e-8);
  assert.ok(g.from && g.to);
  assert.equal(g.to.width, 0);
  const [back] = vacancies(b, a, roads.reverse());
  assert.ok(Math.abs(back.length - g.length) < 1e-8);
  assert.equal(vacancies(pt(13, -2), pt(13, 2), roads)[0].length, 4);
});

test("anchored paths cross tile cuts but ignore dangling spurs, parallel roads and closed unbuilt blocks", () => {
  const edge = (a, b, from = false, to = false) => ({ a, b, from, to });
  const west = edge(pt(-7, 4), pt(0, 4), true),
    east = edge(pt(0, 4), pt(6, 6), false, true);
  const orphan = edge(pt(0, 4), pt(0, 13));
  const isolated = edge(pt(0, 13.04), pt(20, 13.04), false, true);
  const loop = [edge(pt(1, 0), pt(2, 0)), edge(pt(2, 0), pt(1, 1)), edge(pt(1, 1), pt(1, 0))];
  assert.deepEqual(anchored([west, orphan, east, isolated, ...loop]), [west, east]);
  assert.deepEqual(anchored([west, isolated]), []);
});

test("a recovered segment is geometrically identical in either adjacent receiver and never modifies input", () => {
  const left = roadInfill(-400, -400, [3950, 2150, 4000, 2140, 50]);
  const right = roadInfill(0, -400, [-50, 2150, 0, 2140, 50]);
  assert.deepEqual(left, right);
  const deck = Float64Array.from([-20, 15, 1, 0, 5, 10]);
  assert.equal(completePavement(deck, [], new Float64Array()), deck);
  const res = completePavement(deck, [3, 4, 0, 1, 5, 6], right);
  assert.deepEqual(res.slice(12), left);
  assert.deepEqual(res.slice(0, 6), deck);
  assert.equal(res.length, 18);
  assert.equal(deck.length, 6);
});

const lane = "roads.seg.service_5m_5m",
  highway = "roads.seg.4l_14m_10m_median",
  pad = "roads.footpath.kota_2x2m";
function group(recipeId, rows) {
  const count = rows.length;
  return {
    recipeId,
    count,
    matrices: Float32Array.from(
      rows.flatMap(([x, y, z]) => [0.8, 0, -0.6, 0, 0, 1, 0, 0, 0.6, 0, 0.8, 0, x, y, z, 1]),
    ),
    sources: Uint32Array.from(rows.map((p) => p[3])),
    colors: Float32Array.from(rows.flatMap((_, i) => [i, 0, 1])),
    reach: 74,
  };
}
const chunk = (...groups) => {
  const totalPlacements = groups.reduce((n, g) => n + g.count, 0);
  return { totalPlacements, layers: [{ groups, totalInstances: totalPlacements }] };
};
const src = 0x80000003;
test("narrow only matched grade and source, keeping longitudinal span, reach, color, and layer count", () => {
  const g = group(highway, [
    [1, 0, 1, src - 1],
    [5, 0, 9, src],
    [10, 5, 12, src],
    [13, 0, 15, src],
  ]);
  const world = chunk(g, group(lane, [[0, 0, 0, src]]));
  const plan = [
    [2, 10, 10, 150, 50],
    [2, 50, 90, 150, 50],
    [2, 100, 120, 150, 50],
    [2, 130, 150, 175, 50],
  ];
  const recipes = new Map([
    [lane, { slab: [5, 0.12, 5] }],
    [highway, { slab: [15, 0.12, 10] }],
  ]);
  assert.equal(
    fitRoadWidths(chunk(g), recipes, plan, () => 0),
    0,
  );
  assert.equal(
    fitRoadWidths(world, recipes, plan, () => 0),
    1,
  );
  const [rest, matched] = world.layers[0].groups;
  assert.equal(rest.count, 3);
  assert.equal(matched.recipeId, lane);
  assert.equal(matched.reach, 74);
  const m = matched.matrices;
  assert.ok(Math.abs(5 * Math.hypot(m[0], m[2]) - 5) < 1e-6);
  assert.ok(Math.abs(5 * Math.hypot(m[8], m[10]) - 10) < 1e-6);
  assert.deepEqual([...matched.colors], [1, 0, 1]);
  assert.deepEqual([...matched.sources], [src]);
  assert.equal(world.layers[0].totalInstances, 5);
  assert.equal(
    fitRoadWidths(world, recipes, plan, () => 0),
    0,
  );
});

test("removing a surveyed infill tile preserves a landing, an elevated platform and protected ramp", () => {
  const steps = group(pad, [
    [2, 0.1, 5, src],
    [2, 0, 5, 31],
    [2, 4, 5, src],
    [7, 0.2, 9, src],
  ]);
  const ramp = group("roads.footpath.ped_ramp_straight", [[2, 0.05, 5, src]]);
  const world = chunk(steps, ramp);
  const edits = [surfaceKey(2, 5, surfaceKind(pad))];
  assert.equal(
    clearRoadSurface(world, edits, () => 0),
    1,
  );
  assert.equal(
    clearRoadSurface(world, edits, () => 0),
    0,
  );
  const [walk, kept] = world.layers[0].groups;
  assert.equal(kept, ramp);
  assert.deepEqual([...walk.sources], [31, src, src]);
  assert.deepEqual([...walk.colors], [1, 0, 1, 2, 0, 1, 3, 0, 1]);
  assert.equal(world.layers[0].totalInstances, 4);
  assert.equal(world.totalPlacements, 4);
});

test("packed street plan has finite spans, protected metro alignments and the measured KGB Ka Rasta bend", () => {
  const rows = read("src/engine/streetInfill.json");
  const plan = read("src/game/objects/streetWidths.json");
  assert.ok(Object.keys(rows).length >= 250);
  for (const [k, v] of Object.entries(rows)) {
    assert.equal(v.length % 5, 0);
    assert.ok(v.every(Number.isInteger));
    const pavement = roadInfill(0, 0, v);
    assert.ok(pavement.every(Number.isFinite), k);
    for (let i = 0; i < pavement.length; i += 6) {
      assert.ok(Math.abs(Math.hypot(pavement[i + 2], pavement[i + 3]) - 1) < 0.000001, k);
      assert.ok(pavement[i + 4] >= 2.5 && pavement[i + 4] <= 15, k);
    }
  }
  assert.ok(!plan.c12_19?.some(([ordinal]) => ordinal === 0));
  assert.equal(plan.c13_15.filter(([ordinal, , , , w]) => ordinal === 50 && w === 50).length, 3);
});

test("only repeated on-axis paint or the original road's stone sections can support a missing street", () => {
  const g = { a: pt(0, 0), b: pt(50, 0), c: 0, s: 1, length: 50, ordinal: 9 };
  const clues = Array.from({ length: 5 }, (_, i) => ({ x: i * 10 + 5, z: 0, c: 0, s: -1, ordinal: 9 }));
  for (const bad of [
    clues.slice(0, 1),
    clues.map((p) => ({ ...p, z: 1 })),
    clues.map((p) => ({ ...p, s: 0, c: 1 })),
    clues.map((p) => ({ ...p, ordinal: 8 })),
  ]) {
    assert.equal(anchored([supportedEnds(g, bad)]).length, 0);
  }
  for (const probes of [clues, clues.map((p) => ({ ...p, ordinal: undefined }))]) {
    const result = anchored([supportedEnds(g, probes)]);
    assert.equal(result.length, 1);
    assert.equal(result[0].support, 5);
  }
});

test("tyre paths retain depth and phase through a tile cut, reverse and crossing", () => {
  const n = 400,
    bytes = new Uint8Array(n * n);
  const x = 200.5,
    z = 400;
  // 5 m road along Z. The centre is at x=200.5.
  const street = [x, z, 1, 0, 5, 20];
  const reverse = [x, z, -1, 0, 5, 20];
  const cross = [x, z, 0, 1, 5, 20];
  const asphalt = Uint8Array.from(bytes, () => 128);
  const bake = (a, z0 = 0, out) => laneFinish(asphalt, 0, z0, n, Float64Array.from(a), out);
  const at = (dst, i, j) => dst[(j * n + i) * 2 + 1];
  const back = bake(street);
  assert.equal(at(back, 200, 399), 1);
  assert.equal(at(back, 201, 399), 101);
  assert.equal(at(back, 199, 399), 101);
  assert.equal(at(back, 202, 399), 201);
  assert.equal(at(back, 209, 399), 0);
  assert.deepEqual(bake(reverse), back);
  assert.equal(at(bake(street, 400), 201, 0), 101);
  assert.deepEqual(bake([...street, ...cross]), bake([...cross, ...reverse]));
  const reused = bake(cross, 0, back);
  assert.equal(reused, back);
  assert.deepEqual(reused, bake(cross));
  for (let i = 0; i < n * n; i++) assert.equal(reused[i * 2], asphalt[i]);
  assert.equal(laneFinish(bytes, 0, 0, n, new Float64Array()), bytes);
});

test("a surveyed cul-de-sac must trace to paving without jumping a clipped obstruction", async () => {
  const { connectedApproaches } = await import("./missing-streets.mjs");
  const branch = (a,b,from,cl=5)=>({a:pt(0,a),b:pt(0,b),from,cl});
  const start=branch(0,9,true),end=branch(9,13);
  const after=branch(13.25,21),trail=branch(13,27,false,8);
  const closed=branch(32,37),back=branch(37,32);
  const found=connectedApproaches([end,after,trail,start,closed,back]);
  assert.deepEqual(new Set(found),new Set([start,end]));
});

test("the terrain footway can replace only supported parallel street pads", async () => {
  const {surfaceOverlaps}=await import("./pavement-audit.mjs");
  const near=()=>[street(0,0,3.5,10)];
  const slab={...street(5,0,1,2.5),kind:1,streetWalk:true};
  assert.ok(surfaceOverlaps(slab,near));
  assert.ok(!surfaceOverlaps({...slab,streetWalk:false},near));
  assert.ok(!surfaceOverlaps({...slab,z:10},near));
  assert.ok(!surfaceOverlaps({...slab,x:8},near));
});

test("a canal bend keeps its wet perimeter clear without reserving the dry side of its bounding box",async()=>{
 const {blocked}=await import("./pavement-audit.mjs");
 const bank={...street(5,5,5,5),shoreline:[pt(0,0),pt(10,0),pt(10,2),pt(2,2),pt(2,10),pt(0,10)]};
 assert.equal(blocked(street(6,6,1,2),bank,.23),false);
 assert.equal(blocked(street(1,6,.34,2),bank,.23),true);
 assert.equal(blocked(street(3,6,1,2),bank,.23),true);
 assert.equal(blocked(street(4,4,1,6),bank,.23),true);
 assert.equal(blocked(street(6,6,1,2),street(5,5,5,5),.23),true);
});

test("an access lane needs a paved contact on the same source and a continuous chain", async () => {
  const { connectedApproaches } = await import("./missing-streets.mjs");
  const span = (a,b,ordinal=1,key="c2_14") => ({a:pt(0,a), b:pt(0,b), cl:7, metres:3.5, key, ordinal});
  const start={...span(0,6),from:{width:3.5}}, mid=span(6,23), end=span(23,31);
  const other=span(31,45,2), nextTile=span(31,48,1,"c2_15"), isolated=span(32,40);
  const found=connectedApproaches([other,nextTile,isolated,end,mid,start]);
  assert.deepEqual(new Set(found),new Set([start,mid,end]));
});
