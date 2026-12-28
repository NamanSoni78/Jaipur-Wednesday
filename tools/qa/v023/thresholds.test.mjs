import { test } from "node:test";
import assert from "node:assert/strict";
import { fitThresholds, approach, blocksEntry, entranceHeading } from "../../../src/game/objects/thresholds.ts";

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

test("headroom-limited slopes lift the matching kit with a fixed foundation bottom",()=>{
  const {chunk,matrices:m}=fixture();
  const core={finish:"core",y:1.5,h:5};
  const ledge={finish:"ledge",y:2.5};
  chunk.terraces.set(1,[core,ledge]);
  const roof={recipeId:"roof",count:2,sources:[1,2],matrices:Float32Array.of(...m,...m),reach:1};
  chunk.layers[0].groups.push(roof);
  const [e]=fitThresholds(chunk,recipes,()=>.75);
  assert.ok(Math.abs(.75-e.y-.04)<1e-5);
  assert.ok(Math.abs(m[13]-e.y)<1e-5);
  assert.ok(Math.abs(m[5]*2.3-1.75)<1e-5);
  assert.ok(Math.abs(core.y-core.h/2+1)<1e-5);
  assert.ok(Math.abs(ledge.y-2.66)<1e-5);
  assert.ok(Math.abs(roof.matrices[13]-.16)<1e-5 && roof.reach>1.15);
  assert.equal(roof.matrices[29],0);
});

test("preparation range does not grant entry from the street",()=>{
  const {chunk}=fixture();
  const [e]=fitThresholds(chunk,recipes,()=>0);
  assert.equal(approach(e,20,1.6,8,-1,0,10),64);
  assert.equal(approach(e,20,1.6,8,-1,0),Infinity);
});

test("reject side-on interaction around a corner and test a rotated intervening building",()=>{
  const e={x:0,z:0,y:0,nx:0,nz:1,key:"a"};
  assert.equal(approach(e,2,1.5,.25,-1,0),Infinity);
  const c=Math.SQRT1_2;
  const wall={x:0,z:1.4,w:1,d:.15,c,s:c};
  assert.equal(blocksEntry(wall,0,3,e),true);
  assert.equal(blocksEntry({...wall,x:2},0,3,e),false);
  assert.equal(blocksEntry({...wall,z:-1,c:1,s:0,d:1},0,3,e),false);
  assert.equal(blocksEntry({...wall,c:1,s:0},0,3,e),true);
});

test("camera probes face the entrance in each quadrant",()=>{
  for(const a of [-2.32,-1.46,.74,2.5]){
    const e={x:0,y:0,z:0,nx:Math.sin(a),nz:Math.cos(a),key:"test"};
    const yaw=entranceHeading(e)*Math.PI/180;
    const d2=approach(e,2*e.nx,1.55,2*e.nz,Math.sin(yaw),-Math.cos(yaw));
    assert.ok(Math.abs(d2-4)<1e-6);
  }
});

test("a downhill approach fits the last riser to grade and keeps the foundation seated",()=>{
  const {chunk,matrices}=fixture();
  const core={finish:"core",h:4,y:1};
  const blocks=[core];
  chunk.terraces.set(1,blocks);
  const grade=(x,z)=>.4*(z-8)-.18*(x-12);
  const [door]=fitThresholds(chunk,recipes,grade);
  assert.ok(door.y>.38 && Math.abs(matrices[13]-door.y)<1e-5);
  assert.ok(Math.abs(core.y-core.h/2+1)<1e-5);
  const caps=blocks.filter(b=>b.finish==="step" && b.palette===1);
  assert.ok(caps.length>=3 && caps.length<=5);
  let last=door.y+.002;
  for(const [i,cap] of caps.entries()){
    const top=cap.y+cap.h/2;
    if(i===0)assert.ok(Math.abs(top-last)<1e-5);
    else assert.ok(last-top>.069 && last-top<=.171);
    last=top;
  }
  const end=caps.at(-1);
  const drop=last-grade(end.x+end.d/2,end.z);
  assert.ok(drop>.069 && drop<.171);
});

test("only unowned projecting windows obstructing a portal move to a matching upper panel",()=>{
  for (const [owner,wallId,expected] of [[0,1,true],[0,2,false],[3,1,false]]) {
    const {chunk,matrices}=fixture();
    const arch="stairs_balconies.jharokhas.test",wall="walls_gates.wall.test";
    const catalog=new Map([...recipes,[arch,{bbox:[1.8,2.3,.76]}],[wall,{bbox:[3,2.6,.28]}]]);
    const group=(recipeId,id,x,y)=>{
      const m=matrices.slice();
      m[12]=x; m[13]=y;
      return {recipeId,count:1,sources:[id],matrices:m,reach:1};
    };
    const bay=group(arch,owner,12.8,0);
    chunk.layers[0].groups.push(bay,group(wall,wallId,11.84,2.5));
    fitThresholds(chunk,catalog,()=>0);
    assert.ok(Math.abs(bay.matrices[13]-(expected?2.57:0))<.001);
    assert.equal(bay.reach>3,expected);
  }
});
