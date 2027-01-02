import {test} from "node:test";
import assert from "node:assert/strict";
import {houseStyle,plans,canStand} from "../../../src/engine/roomPlan.ts";

test("neighbouring homes keep their own stable layout and independent textile schemes",()=>{
  const keys=[75,76,77].map(n=>"c10_10/"+n);
  assert.deepEqual(keys.map(k=>houseStyle(k).plan),plans);
  for(const key of keys)assert.deepEqual(houseStyle(key),houseStyle(key));
  const styles=new Set(Array.from({length:100},(_,i)=>JSON.stringify(houseStyle("c10_10/"+i))));
  assert.equal(styles.size,9);
});

test("each layout blocks its own furniture and preserves a path to the windows",()=>{
  for(const plan of plans){
    assert.ok(canStand(plan,0,2.82));
    for(let z=-2.95;z<=2.83;z+=.05)assert.ok(canStand(plan,-1.45,z));
    assert.ok(!canStand(plan,-2.3,-.46));
    assert.ok(!canStand(plan,0,-3.1));
  }
  assert.ok(!canStand("salon",0,0));
  assert.ok(!canStand("study",2.7,-.4));
  assert.ok(!canStand("study",0,-.6));
  assert.ok(!canStand("bedroom",1,-.8));
  assert.ok(!canStand("bedroom",2.6,1));
  assert.ok(canStand("bedroom",0,0));
});

import {RoomRefresh} from "../../../src/engine/roomRefresh.ts";

test("an idle room reuses its presented image and keeps a bounded refresh interval",()=>{
  const refresh=new RoomRefresh();
  let submissions=0;
  for(let t=0;t<1000;t+=10) if(refresh.needsDraw(t,0,1))submissions++;
  assert.equal(submissions,2);
  assert.equal(refresh.skipped,98);
});

test("input, re-entry, exposure and sky changes bypass the idle timer",()=>{
  const refresh=new RoomRefresh();
  assert.equal(refresh.needsDraw(0,.5,1),true);
  assert.equal(refresh.needsDraw(1,.5,1),false);
  refresh.invalidate();
  assert.equal(refresh.needsDraw(2,.5,1),true);
  assert.equal(refresh.needsDraw(3,.51,1),true);
  assert.equal(refresh.needsDraw(4,.51,.98),true);
  for(let t=5;t<20;t++) {
    refresh.invalidate();
    assert.equal(refresh.needsDraw(t,.51,.98),true);
  }
  assert.equal(refresh.needsDraw(21,.51,.98),false);
});

test("two visits reuse the same pigment, with four ranges independent of the furniture layout",async()=>{
 const {roomFinish}=await import("../../../src/engine/roomPlan.ts");
 const ranges=new Set(),streets=new Set();
 for(let i=0;i<1200;i++){
   const k="c10_10/"+i;
   const x=roomFinish(k),style=houseStyle(k);
   assert.deepEqual(x,roomFinish(k));
   assert.ok(x.art>=0&&x.art<1&&x.range>=0&&x.range<4);
   ranges.add([x.range,style.palette,style.plan].join(":"));streets.add(x.street);
 }
 assert.equal(ranges.size,36);
 assert.ok(streets.size>100);
});
