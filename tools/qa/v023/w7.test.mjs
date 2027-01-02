import test from "node:test";
import assert from "node:assert/strict";
import { Contact } from "../../../src/engine/contact.ts";
import { pedestrianSurfaces, locate, population, routes } from "../../../src/game/life/routes.ts";

test("district contacts survive 80m, clear on eviction, and leave local data alone", () => {
  const c = new Contact(512), u = {};
  c.bind(u);
  const foot = {x:80,z:0,w:2,d:3,c:1,s:0,sides:0};
  c.begin(0,0,1,[{feet:[foot]}]);
  const data = u.uDistrictFeet.value.image.data;
  assert.equal(data[256*512+416],255);
  assert.ok(u.uFeet.value.image.data.every(v => v === 0));
  c.begin(0,0,2,[]);
  assert.ok(data.every(v => v === 0));
  c.dispose();
});

test("rotated water apron stays on two separate dry treads", () => {
  const paths = [];
  pedestrianSurfaces(paths,"handmade_z08.jalmahal.water.apron.a",
    Float32Array.of(0,0,-1,0, 0,1,0,0, 1,0,0,0, 10,28,20,1),0);
  assert.equal(routes(paths).length,2);
  const cast = population(paths,10,20,12);
  assert.equal(cast.length,4);
  for (const a of cast) {
    assert.equal(a.kind,"walker");
    for (let t=0;t<60;t+=.25) {
      const {x,z} = locate(a,t);
      assert.ok(Math.abs(z-20) <= 2.5);
      assert.ok(a.street.deck === 29.3 ? x>7.9 && x<9.76 : x>9.76 && x<10.97);
    }
  }
});

test("palace landings cap pedestrian density and never spawn traffic", () => {
  const paths = [];
  for (let x=0;x<96;x+=12)
    pedestrianSurfaces(paths,"handmade_p5w10.ground.plaza_kota.a",
      Float32Array.of(1,0,0,0, 0,1,0,0, 0,0,1,0, x,200,0,1),0);
  for (const cap of [12,24,48]) {
    const cast = population(paths,0,0,cap);
    assert.equal(cast.length,cap);
    assert.ok(cast.every(a => a.kind==="walker" && !a.cross));
  }
  assert.deepEqual(population(paths,500,0,48),[]);
});

test("Statue Circle visitors stay between coping and bollards", () => {
  const paths = [];
  pedestrianSurfaces(paths,"handmade_z30.landmark.statue_circle_plaza.a",
    Float32Array.of(1,0,0,0, 0,1,0,0, 0,0,1,0, 53,44,3923,1),0);
  const visitors = population(paths,53,3923,48);
  assert.equal(visitors.length,12);
  for (const a of visitors) for (let t=0;t<120;t++) {
    const {x,z} = locate(a,t);
    const r = Math.hypot(x-53,z-3923);
    assert.ok(r>5.75 && r<7);
  }
});
