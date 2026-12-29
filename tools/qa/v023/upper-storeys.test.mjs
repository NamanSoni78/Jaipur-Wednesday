import { test } from "node:test";
import assert from "node:assert/strict";
import { upperStoreys, closePanelJoints } from "../../../src/engine/upperStoreys.ts";
import { seatEntrances } from "../../../src/game/objects/entrances.ts";

const wall = "walls_gates.wall.brick_red.h220_w3";
const door = "doors.special.barn.godown_double";
const recipes = new Map([[wall, {bbox:[3,2.2,.3]}],[door, {bbox:[2.24,2.4,.18]}]]);
function fixture() {
  const group = (recipeId, id, ...points) => ({
    recipeId, sources:new Uint32Array(points.map(()=>id)), count:points.length,
    matrices:Float32Array.from(points.flatMap(([x,y,z])=>[0,0,-1,0,0,1,0,0,1,0,0,0,x,y,z,1])),
    colors:Float32Array.from(points.flatMap((_,i)=>[i+1,i+2,i+3])), reach:5,
  });
  const panel=group(wall,1,[2,2.2,0],[2,0,0]);
  const frame=group(door,1,[3.8,0,1.1]);
  const chunk={totalPlacements:3,layers:[{groups:[panel,frame],totalInstances:3,sphere:[0,0,0,6]}]};
  return {chunk,panel,frame};
}
test("a rotated upper panel becomes one supported bay, leaving the ground course and cache intact",()=>{
  const {chunk,panel,frame}=fixture();
  chunk.terraces = new Map([[1,[{x:0,z:0,finish:"core"},{y:4.4,finish:"ledge"},{y:2.2,finish:"ledge"}]]]);
  const walls=[];
  const view=upperStoreys(chunk,recipes,walls);
  assert.equal(walls.length,2);
  assert.equal(walls[0].finish,"bay");
  assert.ok(walls[1].x>2 && walls[1].x-walls[1].d/2<2.15);
  assert.equal(view.layers[0].groups[1],frame);
  assert.equal(view.layers[0].totalInstances,2);
  assert.equal(view.totalPlacements,2);
  assert.deepEqual([...view.layers[0].groups[0].colors],[2,3,4]);
  assert.equal(panel.count,2);
  assert.equal(chunk.totalPlacements,3);
  assert.equal(seatEntrances(chunk,recipes,()=>0),0);
});
test("a detached doorway seats at grade and within its own wall returns",()=>{
  const {chunk,frame}=fixture();
  assert.equal(seatEntrances(chunk,recipes,()=>0),1);
  const m=frame.matrices;
  assert.ok(Math.abs(m[12]-2.166)<1e-5 && Math.abs(m[13]+.04)<1e-5);
  assert.ok(Math.abs(m[14])+1.12<1.5);
  assert.ok(frame.reach>6 && chunk.layers[0].sphere[3]>7);
  assert.equal(seatEntrances(chunk,recipes,()=>0),0);
});
test("no guessed mounting on a different house, single panel, landmark or steep plot",()=>{
  for (const mode of ["foreign","one","landmark","steep"]) {
    const {chunk,panel,frame}=fixture();
    if(mode==="foreign")frame.sources[0]=2;
    if(mode==="one")panel.sources[0]=2;
    const catalog=new Map(recipes);
    if(mode==="landmark")catalog.set(wall,{bbox:[3,2.2,.3],tags:["landmark"]});
    const before=frame.matrices.slice();
    assert.equal(seatEntrances(chunk,catalog,x=>mode==="steep"?x-3.8:0),0);
    assert.deepEqual(frame.matrices,before);
    assert.equal(upperStoreys(chunk,catalog,[]),chunk);
  }
});
test("deep setbacks require a third aligned course and centered entrance",()=>{
  const {chunk,frame,panel}=fixture();
  frame.matrices[12]=6.3;
  frame.matrices[14]=0;
  assert.equal(seatEntrances(chunk,recipes,()=>0),0);
  const third=structuredClone(panel);
  third.count=1;
  third.matrices[13]=4.4;
  chunk.layers[0].groups.push(third);
  frame.matrices[14]=0.4;
  assert.equal(seatEntrances(chunk,recipes,()=>0),0);
  frame.matrices[14]=0;
  assert.equal(seatEntrances(chunk,recipes,()=>0),1);
});

test("a painted boundary panel under a verified slab becomes solid plaster with a shallow stone course",()=>{
  const {chunk,panel}=fixture();
  panel.recipeId=wall.replace("brick_red","brick_painted");
  const catalog=new Map([[panel.recipeId,recipes.get(wall)]]);
  const blocks=[{x:0,z:0,finish:"core"},{y:4.4,finish:"ledge"}];
  chunk.terraces=new Map([[1,blocks]]);
  assert.equal(upperStoreys(chunk,catalog,[]),chunk);
  blocks.push({y:2.2,finish:"ledge"});
  const walls=[];
  const view=upperStoreys(chunk,catalog,walls);
  assert.deepEqual(walls.map(b=>b.finish),["bay","ledge","dado"]);
  assert.equal(walls[2].d,recipes.get(wall).bbox[2]);
  assert.equal(view.totalPlacements,1);
  assert.equal(chunk.totalPlacements,3);
});

test("a fitted corner retains full vertical support and freestanding striped posts remain intact",()=>{
  const {chunk,panel}=fixture();
  panel.recipeId="walls_gates.pillar.painted_stripes.corner_220";
  panel.sources[0]=2;
  const catalog=new Map([[panel.recipeId,{bbox:[.54,2.2,.54]}]]);
  chunk.terraces=new Map([[1,[{finish:"core"}]]]);
  const walls=[];
  const view=upperStoreys(chunk,catalog,walls);
  assert.deepEqual(walls.map(b=>b.finish),["ledge","pier","ledge"]);
  assert.equal(walls[0].y-walls[0].h/2,0);
  assert.ok(Math.abs(walls[2].y+walls[2].h/2-2.2)<1e-6);
  assert.ok(walls.every(b=>b.x===2 && b.z===0 && b.stone));
  assert.deepEqual([...view.layers[0].groups[0].sources],[2]);
  assert.equal(panel.count,2);
});

test("lime and peeling infill keep their support, door and palette family",()=>{
  for(const kind of ["lime_white","pink_peeling"]){
    const {chunk,panel,frame}=fixture();
    panel.recipeId=wall.replace("brick_red",kind);
    const catalog=new Map([[panel.recipeId,recipes.get(wall)]]);
    chunk.terraces=new Map([[1,[{x:0,z:0,finish:"core"},{y:4.4,finish:"ledge"},{y:2.2,finish:"ledge"}]]]);
    const walls=[];
    const view=upperStoreys(chunk,catalog,walls);
    assert.equal(view.layers[0].groups[0],frame);
    const base=walls.find(w=>w.finish==="dado");
    assert.equal(base.palette>=4,kind==="lime_white");
    assert.equal(base.y-base.h/2,0);
    assert.equal(base.d,.3);
    assert.equal(walls.filter(w=>w.finish==="bay").length,1);
  }
});

test("stone posts must meet an upper slab, match its rise and sit on the fitted corner", () => {
  for (const family of ["masonry_square", "pilaster_wall", "with_lamp"]) {
    const {chunk,panel,frame}=fixture();
    panel.recipeId="walls_gates.pillar."+family+".test";
    const catalog=new Map([[panel.recipeId,{bbox:[.58,2.2,.58]}]]);
    const core={x:0,z:-2,c:0,s:1,w:4,d:4,finish:"core",rise:2.2};
    const slab={y:2.2,finish:"ledge"};
    chunk.terraces=new Map([[1,[core,{y:4.4,finish:"ledge"},slab]]]);
    const walls=[];
    const fitted=upperStoreys(chunk,catalog,walls);
    if(family==="with_lamp"){
      assert.equal(fitted,chunk);
      assert.equal(walls.length,0);
      continue;
    }
    assert.deepEqual(walls.map(b=>b.finish),["ledge","pier","ledge"]);
    assert.equal(fitted.layers[0].groups[1],frame);
    assert.equal(fitted.layers[0].groups[0].count,1);
    assert.equal(fitted.layers[0].groups[0].matrices[13],0);
    assert.equal(panel.count,2);
    for(const change of [{x:2},{z:0},{rise:2.5}]){
      chunk.terraces.get(1)[0]={...core,...change};
      assert.equal(upperStoreys(chunk,catalog,[]),chunk);
    }
  }
});

test("close both sides of rotated infill without enlarging the outer footprint", () => {
  const make=(z,s=1)=>({x:4,y:6,z,c:0,s,h:2.42,w:3,finish:"bay"});
  const a=make(0), b=make(3.24,-1), c=make(6.48);
  assert.equal(closePanelJoints([c,a,b]),2);
  assert.ok(Math.abs(a.z-a.w/2+1.5)<1e-6);
  assert.ok(Math.abs(a.z+a.w/2-b.z+b.w/2)<1e-6);
  assert.ok(Math.abs(c.z-c.w/2-b.z-b.w/2)<1e-6);
  assert.ok(Math.abs(c.z+c.w/2-7.98)<1e-6);
  assert.equal(closePanelJoints([a,b,c]),0);
  for (const delta of [{x:4.3},{y:3.58},{z:4},{s:0,c:1},{finish:"dado"}]){
    const row=[make(0),{...make(3.24),...delta}];
    const old=structuredClone(row);
    assert.equal(closePanelJoints(row),0);
    assert.deepEqual(row,old);
  }
});

test("a recessed light needs a fitted corner directly below a slab", () => {
  const {chunk,panel}=fixture();
  panel.recipeId="walls_gates.pillar.with_lamp.sandstone_lantern_250";
  const catalog=new Map([[panel.recipeId,{bbox:[.62,2.2,.62]}]]);
  const core={x:0,z:-2,c:0,s:1,w:4,d:4,finish:"core",rise:2.2};
  const blocks=[core,{y:4.4,finish:"ledge"}];
  chunk.terraces=new Map([[1,blocks]]);
  assert.equal(upperStoreys(chunk,catalog,[]),chunk);
  blocks.push({y:2.2,finish:"ledge"});
  const walls=[];
  const view=upperStoreys(chunk,catalog,walls);
  assert.equal(view.totalPlacements,2);
  assert.equal(walls.length,3);
  assert.equal(walls[1].insetLamp,true);
  assert.equal(walls[1].finish,"pier");
  assert.equal(walls[1].y,1.1);
  assert.equal(panel.count,2);
  core.x=2;
  assert.equal(upperStoreys(chunk,catalog,[]),chunk);
});
