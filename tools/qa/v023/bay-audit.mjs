// Replay the runtime placement order over the authored map, without WebGL.
import { readFileSync, readdirSync } from "node:fs";
import assert from "node:assert/strict";
import { hf, recipes, bake } from "./map-input.mjs";
import { alignFrontages } from "../../../src/game/objects/frontage.ts";
import { carriagewayLinks } from "../../../src/engine/roadJoints.ts";
import { fitTerraces } from "../../../src/game/objects/terraces.ts";
import { parallelLanes } from "../../../src/game/objects/parallelLanes.ts";
import { fitServiceEnds } from "../../../src/game/objects/serviceEnds.ts";
import { applyLayout } from "../../../src/game/objects/lotLayout.ts";
import { seatEntrances } from "../../../src/game/objects/entrances.ts";
import { fitThresholds } from "../../../src/game/objects/thresholds.ts";
import { upperStoreys } from "../../../src/engine/upperStoreys.ts";

const world = "public/world/part2/";
const layout = JSON.parse(readFileSync("src/game/objects/lotFit.json"));
const ground = (x,z) => hf.groundMeshHeightAt(x,z);
const zones = {};
const totals = {chunks:0, bays:0, doors:0};
const keys=new Set();
const steps={entrances:0,treads:0,raisedSupported:0,unsupported:0,maxDrop:0,over20cm:0,buriedLast:0};
function checkSteps(chunk) {
  for (const layer of chunk.layers) for (const g of layer.groups) {
    if(!g.recipeId.startsWith("doors."))continue;
    g.sources.forEach((id,i)=>{
      const kit=chunk.terraces?.get(id);
      if(!kit)return;
      const blocks=kit.filter(b=>b.finish==="step");
      const m=g.matrices,k=i*16;
      const raised=m[k+13]-ground(m[k+12],m[k+14])>.15;
      if(!blocks.length) {
        if(raised)steps.unsupported++;
        return;
      }
      assert.equal(blocks.length%2,0);
      let previous=m[k+13]+.002;
      for(let j=0;j<blocks.length;j+=2) {
        const b=blocks[j],cap=blocks[j+1], top=cap.y+cap.h/2;
        assert.ok(Math.abs(cap.y-cap.h/2-b.y-b.h/2)<.0001);
        assert.ok(Math.abs(top-previous)<.171);
        assert.ok(b.y-b.h/2<=ground(b.x,b.z)+.001);
        for(const u of [-b.w/2,b.w/2])for(const v of [-b.d/2,b.d/2]){
          assert.ok(b.y-b.h/2<=ground(b.x+b.c*u+b.s*v,b.z-b.s*u+b.c*v)+.001);
        }
        assert.ok(cap.w>b.w && cap.d>b.d && cap.x===b.x && cap.z===b.z);
        if(!j)assert.ok(Math.abs(top-m[k+13])<.004);
        previous=top;
      }
      const last=blocks.at(-1);
      const drop=previous-ground(last.x+last.s*last.d/2,last.z+last.c*last.d/2);
      steps.maxDrop=Math.max(steps.maxDrop,drop);
      if(drop>.20)steps.over20cm++;
      if(drop<0)steps.buriedLast++;
      if(raised)steps.raisedSupported++;
      steps.treads+=blocks.length/2;
      steps.entrances++;
    });
  }
}
const report={piers:0,panels:0,doors:0,eligible:0,thresholds:0,before:[],after:[]};
function scan(chunk,rows){
  for(const layer of chunk.layers)for(const g of layer.groups){
    if(!g.recipeId.startsWith("doors."))continue;
    g.sources.forEach((id,i)=>{
      if(!chunk.terraces?.has(id))return;
      const m=g.matrices,k=i*16,box=recipes.get(g.recipeId).bbox;
      const grade=u=>ground(m[k+12]+u*m[k],m[k+14]+u*m[k+2])-m[k+13];
      rows.push({centre:grade(0),edge:Math.max(grade(-box[0]/2),grade(box[0]/2)),height:box[1]*m[k+5]});
    });
  }
}
for (const zone of readdirSync(world).filter(z=>/^z\d\d$/.test(z)).sort()) {
  const dir = world + zone + "/chunks/";
  const stats = zones[zone] = {chunks:0, bays:0, doors:0};
  for (const f of readdirSync(dir).filter(f=>/^c\d+_\d+\.json$/.test(f))) {
    const chunk = bake(JSON.parse(readFileSync(dir+f)));
    stats.chunks++;
    chunk.totalPlacements = 0;
    for (const layer of chunk.layers) {
      layer.totalInstances = 0;
      for (const g of layer.groups) {
        g.colors = new Float32Array(g.count * 3);
        layer.totalInstances += g.count;
      }
      chunk.totalPlacements += layer.totalInstances;
    }
    const feeders=parallelLanes(chunk, recipes, ground);
    if (feeders && process.argv.includes("--service")) (report.parallelLanes ??= {})[chunk.key]=feeders;
    alignFrontages(chunk, recipes, ground, carriagewayLinks);
    fitTerraces(chunk, recipes, ground);
    applyLayout(chunk, recipes, ground, layout);
    const ends = fitServiceEnds(chunk, recipes, ground);
    if (process.argv.includes("--service")) report.serviceEnds = (report.serviceEnds ?? 0) + ends;
    stats.doors += seatEntrances(chunk, recipes, ground);
    if(process.argv.includes("--thresholds")){
      scan(chunk,report.before);
      const count=()=>[...chunk.terraces?.values()??[]].reduce((n,b)=>n+b.length,0);
      const start=count();
      const entries=fitThresholds(chunk,recipes,ground);
      for(const e of entries){
        assert.ok(!keys.has(e.key));
        keys.add(e.key);
      }
      report.eligible+=entries.length;
      report.thresholds+=count()-start;
      scan(chunk,report.after);
      checkSteps(chunk);
    }
    const walls = [];
    const view = upperStoreys(chunk, recipes, walls);
    const bays = chunk.totalPlacements - view.totalPlacements;
    const panels=walls.filter(b=>b.finish==="dado");
    report.panels+=panels.length;
    for(const panel of panels)assert.ok(panel.w>=2 && panel.h>=2.2 && panel.d>0);
    const upper=[];
    let piers=0;
    for(let i=0;i<walls.length;i++){
      const foot=walls[i];
      if(foot.finish==="dado")continue;
      if(walls[i+1]?.finish!=="pier"){upper.push(foot);continue;}
      const shaft=walls[++i], cap=walls[++i];
      assert.ok(foot.finish==="ledge" && cap.finish==="ledge");
      assert.ok(shaft.w<foot.w && shaft.d<foot.d && shaft.h>0);
      assert.ok(Math.abs(foot.y+foot.h/2-shaft.y+shaft.h/2)<1e-5);
      assert.ok(Math.abs(shaft.y+shaft.h/2-cap.y+cap.h/2)<1e-5);
      piers++;
    }
    report.piers+=piers;
    assert.equal(upper.length,(bays-panels.length-piers)*2);
    for (let i=0; i<upper.length; i+=2) {
      const bay=upper[i], shade=upper[i+1];
      assert.equal(bay.finish,"bay");
      assert.equal(shade.finish,"ledge");
      assert.ok(Math.hypot(bay.x-shade.x,bay.z-shade.z) < (bay.d+shade.d)/2);
    }
    stats.bays += bays-panels.length-piers;
  }
  for (const k of Object.keys(totals)) totals[k] += stats[k];
}
assert.equal(totals.chunks,400);
assert.ok(totals.bays && totals.doors);
if(process.argv.includes("--thresholds")){
  report.doors=report.before.length;
  assert.equal(report.after.length,report.doors);
  for (const phase of ["before","after"]){
    const doors=report[phase];
    report[phase]={
      centreBuriedOver16cm:doors.filter(d=>d.centre>.16).length,
      centreRaisedOver15cm:doors.filter(d=>d.centre<-.15).length,
      edgeBuriedOver16cm:doors.filter(d=>d.edge>.16).length,
      worstCentreMetres:Math.max(...doors.map(d=>d.centre)),
      minHeightMetres:Math.min(...doors.map(d=>d.height))
    };
  }
  assert.equal(report.after.edgeBuriedOver16cm,0);
  assert.ok(report.panels>0);
  assert.ok(report.after.minHeightMetres>1.749);
  assert.ok(report.after.centreBuriedOver16cm<report.before.centreBuriedOver16cm);
  assert.equal(steps.unsupported,0);
  assert.equal(steps.over20cm,0);
  assert.equal(steps.buriedLast,0);
  assert.ok(steps.maxDrop<=.171);
  assert.equal(steps.raisedSupported,report.after.centreRaisedOver15cm);
  console.log(JSON.stringify({chunks:totals.chunks,steps,...report},null,2));
}else console.log(JSON.stringify({totals,zones},null,2));
