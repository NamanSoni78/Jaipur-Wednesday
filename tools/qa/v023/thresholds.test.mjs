import { test } from "node:test";
import assert from "node:assert/strict";
import { fitThresholds, approach } from "../../../src/game/objects/thresholds.ts";

const recipeId="doors.panel.house";
const recipes=new Map([[recipeId,{bbox:[2,2.3,.19]}]]);
function fixture(y=0) {
  const matrices=Float32Array.of(0,0,-1,0,0,1,0,0,1,0,0,0,12,y,8,1);
  const g={recipeId,count:1,sources:Uint32Array.of(1),matrices,reach:1};
  const chunk={key:"c0_0",terraces:new Map([[1,[]]]),layers:[{sphere:[0,0,0,5],groups:[g]}]};
  return {chunk,g,matrices};
}
test("sloping sill preserves lintel, has support and updates bounds",()=>{
  const {chunk,g,matrices:m}=fixture();
  const [e]=fitThresholds(chunk,recipes,(_,z)=>.23+(z-8)*.2);
  assert.equal(e.key,"c0_0/1");
  assert.ok(Math.abs(m[13]+m[5]*2.3-2.3)<1e-5);
  assert.ok(m[13]>.23 && g.reach>1 && chunk.layers[0].sphere[3]>5);
  const [stone]=chunk.terraces.get(1);
  assert.ok(stone.y-stone.h/2<.03 && stone.y+stone.h/2>=m[13]);
  assert.equal(stone.s,1);
});
test("minimum clear height and exclusion of severely buried or unmatched doors",()=>{
  const {chunk,matrices}=fixture();
  assert.equal(fitThresholds(chunk,recipes,()=>1.2).length,0);
  assert.ok(Math.abs(matrices[5]*2.3-1.75)<1e-5);
  const other=fixture();
  other.chunk.terraces.clear();
  assert.deepEqual(fitThresholds(other.chunk,recipes,()=>0),[]);
});
test("only a nearby front approach at eye level can activate a fitted home",()=>{
  const {chunk}=fixture();
  const [e]=fitThresholds(chunk,recipes,()=>0);
  assert.equal(approach(e,14,1.6,8,-1,0),4);
  for (const [x,y,fx] of [[10,1.6,1],[14,1.6,1],[14,5,-1],[19,1.6,-1]])
    assert.equal(approach(e,x,y,8,fx,0),Infinity);
});
