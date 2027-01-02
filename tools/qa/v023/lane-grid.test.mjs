import {test} from "node:test";
import assert from "node:assert/strict";
import {BoxGeometry,Uint16BufferAttribute} from "three";
import {roadGrid} from "../../../src/game/objects/roadGrid.ts";

function grid(width,lod,split){
  const geometry=new BoxGeometry(width,.12,10);
  const count=geometry.attributes.position.count;
  geometry.setAttribute("aStyle",new Uint16BufferAttribute(new Uint16Array(count).fill(7),1));
  const mesh=roadGrid(geometry,lod,split);
  const {position,normal,aStyle}=mesh.attributes;
  const cuts=new Set();
  for(let i=0;i<position.count;i++){
    if(normal.getY(i)>.99)cuts.add(Math.round(position.getZ(i)*1e6)/1e6);
    assert.equal(aStyle.getX(i),7);
  }
  assert.equal(roadGrid(mesh,lod,split),mesh);
  mesh.dispose();
  return [...cuts].sort((a,b)=>a-b);
}
test("split lane kerbs, edge paint and tar follow the same longitudinal cuts",()=>{
  for(const lod of [0,1]){
    const deck=grid(7,lod,true);
    assert.deepEqual(grid(.15,lod,true),deck);
    assert.deepEqual(grid(.12,lod,true),deck);
    assert.equal(deck.length,lod===0?9:5);
    assert.equal(deck[0],-5);
    assert.equal(deck.at(-1),5);
  }
  assert.equal(grid(7,0,false).length,5);
  assert.deepEqual(grid(7,2,true),[-5,5]);
});
