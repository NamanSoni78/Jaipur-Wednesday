import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { joinRoadSpans } from "../../../src/game/objects/roadSpans.ts";
import { bake, recipes, hf } from "./map-input.mjs";

const highway = "roads.seg.4l_14m_10m_median";
const flank = "roads.seg.2l_7m_10m_dashed";
const short = "roads.seg.4l_14m_5m_median";
const slab = (ref, x, z, src = "rd0", y = 0) => ({
  ref,
  pos: [x, y, z],
  src,
  rotY: 0,
});
function layout(placements, grade = () => 0) {
  const tile = bake({ chunk: "test", placements });
  const layer = tile.layers[0];
  layer.layer = "roads";
  for (const g of layer.groups)
    g.colors = new Float32Array(3 * g.count).fill(0.7);
  const snapshot = structuredClone(tile);
  const view = joinRoadSpans(tile, recipes, grade);
  assert.deepEqual(tile, snapshot);
  return (id) => view.layers[0].groups.find((g) => g.recipeId === id);
}
const sample = [
  slab(highway, 0, -17),
  slab(highway, 0, 17),
  slab(flank, -7.4, 0, "rd1"),
  slab(flank, 7.4, 0, "rd2"),
];
test("paired carriageways meet both median ends with clear centre and consistent paint axes", () => {
  for (const input of [sample, sample.slice().reverse()]) {
    const g = layout(input)(flank);
    assert.equal(g.count, 6);
    assert.equal(g.colors.length, 18);
    assert.equal(g.sources.length, 6);
    const ends = [];
    for (let i = 2; i < 6; i++) {
      const m = g.matrices.slice(i * 16, i * 16 + 16);
      const end = Math.sign(m[14]);
      assert.ok(Math.abs(Math.abs(m[12] + end * 5 * m[8]) - 4) < 0.01);
      assert.ok(Math.abs(m[14] + end * 5 * m[10] - end * 12) < 0.03);
      assert.ok(Math.abs(Math.abs(m[12] - end * 5 * m[8]) - 7.4) < 0.01);
      assert.ok(Math.abs(m[14] - end * 5 * m[10] - end * 2.5) < 0.01);
      assert.ok(m[0] * m[10] - m[2] * m[8] > 0);
      ends.push(Math.sign(m[12]) + ":" + end);
    }
    assert.equal(new Set(ends).size, 4);
  }
});
test("no split inferred from missing, raised, conflicting or unrelated spans", () => {
  for (const input of [
    sample.slice(0, 3),
    [...sample.slice(0, 3), slab(flank, 7.4, 0, "rd2", 5)],
    [...sample, { ...slab(flank, 0, 4, "rd3"), rotY: 90 }],
    [sample[0], { ...sample[1], src: "rd8" }, ...sample.slice(2)],
    [...sample.slice(0, 3), slab(flank, 7.4, 1, "rd2")],
  ])
    assert.equal(
      layout(input)(flank).count,
      input.filter((p) => p.ref === flank).length,
    );
});
test("a displaced short median requires aligned full-length neighbours on both sides", () => {
  const a = slab(highway, 0, -10),
    b = slab(short, 2, 0),
    c = slab(highway, 0, 10);
  assert.equal(layout([a, b, c])(short).matrices[12], 0);
  for (const input of [
    [a, b],
    [b, c],
    [a, b, slab(highway, 0.6, 10)],
    [a, b, { ...c, src: "rd1" }],
  ])
    assert.equal(layout(input)(short).matrices[12], 2);
});
test("real Tonk corridor closes the 4→2+2 split and re-centres the next divider", () => {
  const data = JSON.parse(
    readFileSync("public/world/part2/z30/chunks/c12_19.json", "utf8"),
  );
  const ps = data.placements.filter((p) => p.ref.startsWith("roads.seg."));
  const view = layout(ps, (x, z) => hf.heightAt(x, z));
  assert.equal(view(flank).count, ps.filter((p) => p.ref === flank).length + 4);
  const i = ps
    .filter((p) => p.ref === short)
    .findIndex((p) => p.pos[0] === 998.198);
  assert.ok(Math.abs(view(short).matrices[i * 16 + 12] - 996.06) < 0.03);
});

test("split easing preserves the end cuts, road width and clearance around the island",()=>{
  const g=layout(sample)(flank);
  for(let i=2;i<6;i++) {
    const m=g.matrices.subarray(16*i,16*i+16);
    const shear=m[0]*m[8]+m[2]*m[10];
    const track=(t,x)=>m[12]+m[0]*(x+10*shear*(t*t*(3-2*t)-t))+m[8]*(10*t-5);
    assert.ok(Math.abs(shear)>.01);
    assert.equal(track(0,0),m[12]-5*m[8]);
    assert.equal(track(1,0),m[12]+5*m[8]);
    assert.ok(Math.abs(track(.25,0)-track(0,0))<Math.abs(shear)*2);
    for(let j=0;j<=16;j++) {
      const t=j/16;
      assert.ok(Math.abs(track(t,0))>3.98);
      assert.ok(Math.abs(track(t,3.5)-track(t,-3.5)-7)<.00001);
    }
  }
});

test("only a complete split can retire its own parallel at-grade island filler", () => {
  const id = "roads.seg.1l_5m_plain";
  const filler = slab(id, 0, -7);
  assert.equal(layout([...sample, filler])(id), undefined);
  for (const input of [
    [...sample.slice(0,3),filler],
    [...sample,{...filler,rotY:90}],
    [...sample,{...filler,src:"rd5"}],
    [...sample,slab(id,0,-7,"rd0",.8)],
  ]) assert.equal(layout(input)(id).count, 1);
  const retained = layout([...sample,filler,slab(id,18,70,"rd5")])(id);
  assert.equal(retained.count,1);
  assert.equal(retained.matrices[14],70);
  assert.equal(retained.sources[0],0x80000006);
});
