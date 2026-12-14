import {test} from 'node:test';
import assert from 'node:assert/strict';
import {masonry} from '../../../src/engine/masonry.ts';

test('only aligned, anchored panels of one building receive backing',()=>{
  const recipeId='theme.wall.test';
  const recipes=new Map([[recipeId,{bbox:[3,2.5,.18]}]]);
  const run=(source,x,z,y=3)=>{
    const matrix=(x,y,z)=>[1,0,0,0,0,1,0,0,0,0,1,0,x,y,z,1];
    const matrices=Float32Array.from([...matrix(0,0,0),...matrix(x,y,z)]);
    const group={recipeId,count:2,matrices,sources:[1,source]};
    return masonry({layers:[{layer:'buildings',groups:[group]}]},recipes,()=>0);
  };
  const [wall]=run(1,0,0);
  assert.ok(wall.z+wall.d/2<0 && wall.y-wall.h/2<0);
  for(const args of [[2,0,0],[0,0,0],[1,0,2],[1,6,0],[1,0,0,20],[1,1,0,0]])
    assert.deepEqual(run(...args),[]);
});
