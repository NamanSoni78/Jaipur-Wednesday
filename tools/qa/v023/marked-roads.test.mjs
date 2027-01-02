import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync, readdirSync } from "node:fs";
import { bake, hf } from "./map-input.mjs";
import { markedRoads } from "../../../src/engine/markedRoads.ts";

const dash = "roads.mark.center_white_dash_5m";
const path = "handmade_p5w21.paving.sidewalk_paver_10m.a";
const point = (ref, x, z, rotY = 0, y = 0) => ({ ref, pos: [x, y, z], rotY });
function build(data) {
  const chunk = bake(data);
  const l = chunk.layers[0];
  l.totalInstances = 0;
  for (const g of l.groups) {
    g.colors = new Float32Array(g.count * 3);
    l.totalInstances += g.count;
  }
  chunk.totalPlacements = l.totalInstances;
  return chunk;
}
const infer = (placements) =>
  markedRoads(build({ chunk: "fixture", placements }), () => 0);
test("isolated paint, crossing marks and bridge decks cannot create a street", () => {
  const base = [point(path, 8.45, 0), point(dash, 0, 0)];
  assert.equal(infer(base), undefined);
  assert.equal(infer([...base, point(dash, 0, 9, 90)]), undefined);
  assert.equal(infer([...base, point(dash, 0, 9, 0, 4)]), undefined);
  assert.equal(
    infer([point(path, 3, 0), point(dash, 0, 0), point(dash, 0, 9)]),
    undefined,
  );
});
test("require opposing traffic alignment through both halves of a turn bay", () => {
  const base = [
    point(path, 8.45, 0),
    point(path, 8.45, 24),
    point(dash, 0, 0),
    point(dash, 0, 24),
  ];
  assert.equal(infer(base), undefined);
  base.push(point(dash, 7.5, 6, 180));
  assert.equal(infer(base), undefined);
  base.push(point(dash, 7.5, 18, 180));
  const { spans } = infer(base);
  assert.equal(spans.length, 4);
  assert.ok(spans[0].axis.z + spans[0].length / 2 > 12);
  assert.ok(spans[1].axis.z - spans[1].length / 2 < 12);
});
test("keep the outer footpath and cached transforms while clearing a lane", () => {
  const chunk = build({
    chunk: "fixture",
    placements: [
      point(dash, 0, 0),
      point(dash, 0, 9),
      point(path, 0.8, 4),
      point(path, 8.45, 4),
    ],
  });
  const saved = structuredClone(chunk);
  const { visual } = markedRoads(chunk, () => 0);
  assert.deepEqual(chunk, saved);
  assert.equal(visual.totalPlacements, 3);
  assert.ok(Math.abs(visual.layers[0].groups[1].matrices[12] - 8.45) < 0.001);
});
test("Waterworks alignment and surrounding z26 tiles yield finite at-grade strips", () => {
  const dir = "public/world/part2/z26/chunks/";
  let tiles = 0,
    runs = 0,
    removed = 0;
  for (const file of readdirSync(dir).filter((f) =>
    /^c\d+_\d+\.json$/.test(f),
  )) {
    const city = build(JSON.parse(readFileSync(dir + file)));
    const r = markedRoads(city, (x, z) => hf.groundMeshHeightAt(x, z));
    if (!r) continue;
    tiles++;
    runs += r.spans.length;
    removed += city.totalPlacements - r.visual.totalPlacements;
    for (const { axis, length } of r.spans) {
      assert.ok(
        Number.isFinite(axis.x + axis.z) && length > 0 && length <= 26.65,
      );
      assert.ok(Math.abs(Math.hypot(axis.c, axis.s) - 1) < 1e-6);
    }
    if (city.key === "c2_14") assert.equal(r.spans.length, 69);
  }
  assert.deepEqual([tiles, runs, removed], [7, 349, 185]);
});

import { paintLanes } from "../../../src/engine/lanePaint.ts";

test("the road mask stays single-channel away from painted ground", () => {
  const m = new Uint8Array(256*256);
  const axis = {x:-50, z:200, c:1, s:0};
  const strip = {axis,origin:axis,length:10,inward:-1};
  assert.equal(paintLanes(m,0,0,256,[]),m);
  assert.equal(paintLanes(m,0,0,256,[strip]),m);
});

test("sub-texel lane distances survive a mirrored divider and a tile seam", () => {
  const low = {x:396.25,z:200,c:1,s:0}, high = {x:403.75,z:200,c:-1,s:0};
  const pair = [low,high].map(axis=>({axis,origin:axis,length:18,inward:1}));
  for (const n of [256,768]) {
    const step = 400/n;
    const original = Uint8Array.from({length:n*n},(_,i)=>i%256);
    const tiles = [0,400].map(x=>paintLanes(original,x,0,n,pair));
    for (const data of tiles) {
      assert.equal(data.length,original.length*4);
      assert.ok(original.every((r,i)=>data[i*4]===r));
    }
    function median(i) {
      const data = tiles[i>=n?1:0];
      const k = (n*(n/2)+i%n)*4;
      assert.ok(data[k+2]>0);
      return (data[k+1]-128+(data[k+2]-223)/56)/10;
    }
    for(let x=-7.2;x<=7.2;x+=.013) {
      const i=n+x/step-.5, f=i-Math.floor(i);
      const value=median(Math.floor(i))*(1-f)+median(Math.floor(i)+1)*f;
      assert.ok(Math.abs(value-x)<=.001);
    }
  }
});

test("keep isolated paint, unsupported footpaths, flyovers and source references", () => {
  const patch="handmade_p5w21.paving.asphalt_short_5m.a";
  const raw=build({chunk:"fixture", placements:[
    point(dash,0,0),point(dash,0,9),point(dash,62,9),point(path,8.45,4),
    point(path,8.45,10),point(patch,0,4),point(patch,0,4,0,5),point(patch,17,9),
  ]});
  for(const g of raw.layers[0].groups) g.sources=Uint32Array.from({length:g.count},(_,i)=>300+i);
  const old=structuredClone(raw);
  const {visual}=markedRoads(raw,()=>0,true);
  assert.deepEqual(raw,old);
  assert.equal(visual.totalPlacements,4);
  const sources=id=>Array.from(visual.layers[0].groups.find(g=>g.recipeId===id).sources);
  assert.deepEqual(sources(dash),[302]);
  assert.deepEqual(sources(path),[301]);
  assert.deepEqual(sources(patch),[301,302]);
});

test("the integrated road surface replaces exactly the certified z26 instances", () => {
  const dir="public/world/part2/z26/chunks/";
  const removed={tiles:0,spans:0,marks:0,walks:0,asphalt:0};
  for (const file of readdirSync(dir).filter(f=>/^c\d+_\d+\.json$/.test(f))) {
    const raw=build(JSON.parse(readFileSync(dir+file)));
    const r=markedRoads(raw,(x,z)=>hf.groundMeshHeightAt(x,z),true);
    if(!r)continue;
    removed.tiles++;
    removed.spans+=r.spans.length;
    const kept=new Map(r.visual.layers[0].groups.map(g=>[g.recipeId,g]));
    for(const g of raw.layers[0].groups) {
      const loss=g.count-(kept.get(g.recipeId)?.count??0);
      if(!loss)continue;
      if(g.recipeId===dash)removed.marks+=loss;
      else if(g.recipeId.includes("sidewalk_paver"))removed.walks+=loss;
      else if(g.recipeId.includes("asphalt_short_"))removed.asphalt+=loss;
      else assert.fail(g.recipeId);
    }
  }
  assert.deepEqual(removed,{tiles:7,spans:349,marks:349,walks:453,asphalt:99});
});

import { setbackFixtures } from "../../../src/engine/markedRoads.ts";
const plan=JSON.parse(readFileSync("src/engine/avenuePlan.json","utf8"));
test("a stale or elevated fixture cannot be moved on the strength of a ground survey", () => {
  const pole="lights.post.twin.highway.led.a";
  const raw=build({chunk:"fixture",placements:[point(pole,0,4),point(pole,0,5,0,7)]});
  const saved=structuredClone(raw);
  assert.equal(setbackFixtures(raw,{move:[[pole,.01,4,2,4],[pole,0,5,2,5]]},()=>0),0);
  assert.deepEqual(raw,saved);
  assert.equal(setbackFixtures(raw,{move:[[pole,0,4,2,4]]},x=>x*.1),1);
  const m=raw.layers[0].groups[0].matrices;
  assert.equal(m[12],2);
  assert.ok(Math.abs(m[13]-.2)<1e-6);
  assert.ok(raw.layers[0].sphere[3]>=302);
  assert.equal(setbackFixtures(raw,{move:[[pole,0,4,2,4]]},x=>x*.1),0);
});

test("the surveyed avenues share their median and taper across chunk boundaries",()=>{
  const grade=(x,z)=>hf.groundMeshHeightAt(x,z);
  let applied=0, metres=0, omitted=0, moves=0, seams=0;
  const ends=new Map();
  for(const [key,actions] of Object.entries(plan)) {
    const raw=build(JSON.parse(readFileSync("public/world/part2/z26/chunks/"+key+".json","utf8")));
    moves+=setbackFixtures(raw,actions,grade);
    const old=structuredClone(raw);
    const {spans,visual}=markedRoads(raw,grade,true,actions);
    assert.deepEqual(raw,old);
    const filled=spans.filter(t=>t.width);
    assert.equal(filled.length,actions.sections?.length??0);
    for(const [i,[x,z,tx,tz,w0,w1]] of (actions.sections??[]).entries()){
      const t=filled[i];
      applied++;
      const dist=Math.hypot(tx-x,tz-z);
      metres+=dist;
      assert.ok(dist>8&&dist<11);
      assert.ok(Math.min(w0,w1)>=6.25);
      assert.ok(Math.abs(w0-w1)<=.331);
      const a=t.axis;
      for(const [px,pz,w] of [[x,z,w0],[tx,tz,w1]]) {
        assert.ok(Math.abs((px-a.x)*a.c-(pz-a.z)*a.s)<.001);
        assert.ok(Math.abs((px-a.x)*a.s+(pz-a.z)*a.c)<=t.length/2);
        const id=px+","+pz;
        const neighbour=ends.get(id);
        if(neighbour) {
          assert.equal(w,neighbour.w);
          assert.ok(a.c*neighbour.a.c+a.s*neighbour.a.s>.99);
          if (neighbour.key!==key) seams++;
          ends.delete(id);
        } else ends.set(id,{w,a,key});
      }
    }
    for(const [id,x,z] of actions.omit??[]){
      const group=visual.layers[0].groups.find(g=>g.recipeId===id);
      if(group) for(let j=0;j<group.count;j++)
        assert.ok(Math.hypot(group.matrices[16*j+12]-x,group.matrices[16*j+14]-z)>.01);
      omitted++;
    }
    for(const [,,x,y,z,c,s,scale] of actions.gantry??[]){
      const g=visual.layers[0].groups.find(g=>g.recipeId.endsWith(".highway_gantry_4l.a"));
      let i=0;
      for(;i<g.count;i++)if(Math.hypot(g.matrices[16*i+12]-x,g.matrices[16*i+14]-z)<.01)break;
      assert.ok(i<g.count);
      for(const h of [-7.55,7.55]){
        const rise=grade(x+c*h*scale,z-s*h*scale)-y;
        assert.ok(rise>=0 && rise<.68);
      }
    }
  }
  assert.deepEqual([applied,Math.round(metres),moves,omitted,ends.size],[200,1880,52,785,10]);
  assert.ok(seams>=4);
});
test("a survey cannot replace the road in a different tile",()=>{
  const raw=build({chunk:"fixture", placements:[
    point(dash,0,0),point(dash,0,9),point(path,8.45,4)]});
  const local=markedRoads(raw,()=>0,true);
  assert.deepEqual(markedRoads(raw,()=>0,true,plan.c2_14),local);
});
