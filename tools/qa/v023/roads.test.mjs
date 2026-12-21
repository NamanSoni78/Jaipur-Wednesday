import test from "node:test";
import assert from "node:assert/strict";
import { junctionAprons } from "../../../src/engine/roadJoints.ts";
import { roadWear } from "../../../src/game/objects/roadWear.ts";

const road = [0, 0, 1, 0, 7, 10];
const make = (...others) => Float64Array.from([road, ...others].flat());

test("junction underlay reaches a short T approach, preserving both road slabs", () => {
  const input = make([0, 12, 0, 1, 6, 14]);
  const out = junctionAprons(input);
  assert.deepEqual(out.slice(0, 12), input);
  assert.equal(out.length, 18);
  assert.equal(out[13], 7);
  assert.ok(out[13] + out[17]/2 >= 9);
});

test("a change of width uses the narrower carriageway", () => {
  const input = make([.65, 13, -1, 0, 5, 10]);
  const out = junctionAprons(input);
  assert.ok(out.length > input.length);
  for (let i=12; i<out.length; i+=6) assert.equal(out[i+4], 5);
});

test("no spur into a parallel lane, offset crossing, distant road or footpath", () => {
  for (const r of [[6,12,1,0,7,10],[10,10,0,1,5,8],[0,18,1,0,7,10],[0,12,1,0,2,10]]) {
    const input = make(r);
    assert.equal(junctionAprons(input), input);
  }
});

test("asphalt maps are deterministic with sparse sealant and patch marks", () => {
  const a=roadWear(), b=roadWear();
  assert.deepEqual(a.image.data, b.image.data);
  for(const channel of [2,3]){
    let marked=0;
    for(let i=channel; i<a.image.data.length; i+=4) if(a.image.data[i]) marked++;
    assert.ok(marked>100 && marked<512*512*.12);
  }
  a.dispose(); b.dispose();
});
