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
