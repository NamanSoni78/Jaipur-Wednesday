import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import * as T from "three";
import { profileOf, readProfiles, reverseFront } from "./street-profiles.mjs";
import { bake } from "./map-input.mjs";
import { streetDoors, entryBins, nearbyDoors } from "../../../src/game/objects/streetDoors.ts";
import { addStreetPorch, markStreetPanel } from "../../../src/game/objects/streetPorch.ts";
import { approach, blocksEntry } from "../../../src/game/objects/thresholds.ts";
import { footprint } from "../../../src/engine/contact.ts";
const read = path => JSON.parse(readFileSync(path));
const profiles = read("src/game/objects/streetProfiles.json");
const basic = "handmade_z16.residential.townhouse_3f.a";
const flat = () => 0;
const kit = (ref=basic, pos=[0,0,0]) => ({ ref, pos, src:"b2" });
const chunk = (...placements) => bake({ chunk:"c10_10", placements });
const turn = [[3,0,0,0,basic]];

test("profiles measure only attributable exterior panels, never a shutter or a second ambiguous entrance", () => {
  assert.deepEqual(profiles, readProfiles());
  assert.ok(profiles[basic].door);
  assert.equal(profiles["handmade_p5w19.bldg.kiosk_shop_1f.a"].door, undefined);
  const raw = read("public/assets/objects/catalog/handmade_z16/" + basic + ".json");
  const q = raw.parts.find(p => raw.materials[p.mat]?.tex?.includes("teak") && p.size?.[1] > 2);
  raw.parts.push({ ...q, pos:[1,q.pos[1],q.pos[2]] });
  assert.equal(profileOf(raw).door, undefined);
  raw.parts.at(-1).pos[2] *= -1;
  assert.equal(profileOf(raw).front, undefined);
});

test("a half turn is rigid, rejects stale coordinates and does not reverse a multi-part kit", () => {
  const entries = [], sample = chunk(kit());
  assert.equal(streetDoors(sample,profiles,turn,flat,entries), 1);
  const e = entries[0], m = sample.layers[0].groups[0].matrices;
  assert.equal(m[0]*m[10]-m[2]*m[8], 1);
  assert.equal(e.key,"c10_10/3");
  assert.equal(e.nz,-1);
  assert.ok(Math.abs(e.x-.95)<.001 && e.z===-2.4);
  assert.equal(streetDoors(sample,profiles,turn,flat,[]),0);
  assert.equal(streetDoors(chunk(kit(basic,[.5,0,0])),profiles,turn,flat,[]),0);
  assert.equal(streetDoors(chunk(kit()),profiles,[[3,0,0,0,"another"]],flat,[]),0);
  const split = [];
  assert.equal(streetDoors(chunk(kit(),kit("decor.shelf")),profiles,turn,flat,split),0);
  assert.equal(split.length,0);
  assert.ok(Number.isFinite(approach(e,e.x,1.55,-4,0,1)));
  assert.equal(approach(e,e.x,1.55,0,0,-1),Infinity);
  const foot = footprint({id:basic},m,0);
  assert.equal(blocksEntry(foot,e.x,-4,e),false);
  assert.equal(blocksEntry({...foot,z:-6},e.x,-4,e),true);
});

test("undersized, sunken or unsupported thresholds never offer a furnished room", () => {
  for (const a of [{ ...kit(),scale:[.5,1,1] },{ ...kit(),scale:[1,.6,1] },
                    kit(basic,[0,.65,0]),kit(basic,[0,-.8,0]),{...kit(),src:"rd1"}]) {
    const entries = [];
    streetDoors(chunk(a),profiles,undefined,flat,entries);
    assert.deepEqual(entries,[]);
  }
});

test("only a clear, unambiguous back-to-street approach can justify a half turn", () => {
  const a = { c:1,s:0,x:0,z:0,w:3,d:2,count:1,source:1 };
  const road = { ...a, z:-6,w:2,d:7,c:0,s:1,road:true };
  assert.equal(reverseFront(a,profiles[basic],[road],flat),true);
  for (const other of [{...road,z:7},{...a,d:.4,z:-3},{...a,w:.25,x:.75,d:.4,z:-3}])
    assert.equal(reverseFront(a,profiles[basic],[road,other],flat),false);
  assert.equal(reverseFront(a,profiles[basic],[road],(x,z)=>z/2),false);
  assert.equal(reverseFront({ ...a,fixed:true },profiles[basic],[road],flat),false);
});

test("entry bins visit candidates across negative and positive boundaries only once", () => {
  const entries = [-400, -16, -.1, 0, 15.99, 16, 401].map(x => ({x,z:-.1}));
  const bins = entryBins(entries), hit = [];
  nearbyDoors(bins, 0, 1, 4, e => hit.push(e));
  assert.equal(hit.length,4);
  assert.equal(new Set(hit).size,4);
  assert.ok(hit.includes(entries[2]) && hit.includes(entries[3]));
  nearbyDoors(bins, -397, 0, 4, e => assert.equal(e,entries[0]));
});

test("apartment porches have outward triangles, fit the original envelope and mark only the door front", () => {
  for (const floors of [3,4]) {
    const id = "handmade_z18.res.colony_apt_" + floors + "f.a";
    const { bbox } = read("public/assets/objects/catalog/handmade_z18/" + id + ".json");
    const g = new T.BoxGeometry(1,1,1);
    const start = g.index.count;
    g.setAttribute("aStyle", new T.Uint16BufferAttribute(new Uint16Array(g.attributes.position.count),1));
    addStreetPorch(g, 7, profiles[id]);
    const size = g.index.count;
    addStreetPorch(g, 7, profiles[id]);
    assert.equal(size,g.index.count);
    assert.ok(size > start && size <= start + 60*3);
    const { position, normal } = g.attributes;
    for(let i=start;i<size;i+=3) {
      const point = n => new T.Vector3().fromBufferAttribute(position,g.index.getX(i+n));
      const a = point(0), b = point(1), c = point(2);
      assert.ok([a,b,c].every(p => p.z <= bbox[2]/2));
      const n = new T.Vector3().fromBufferAttribute(normal,g.index.getX(i));
      assert.ok(b.sub(a).cross(c.sub(a)).dot(n) > 0);
    }
    g.setAttribute("aPane",new T.Uint8BufferAttribute(new Uint8Array(position.count),1,true));
    markStreetPanel(g,profiles[id]);
    assert.equal(g.attributes.aPane.array.filter(x => x === 255).length,4);
  }
});

import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { streetLod } from "../../../src/game/objects/streetLod.ts";
import { compactShell } from "../../../src/game/objects/shellFaces.ts";

function facade(id, offset=8) {
  const recipe = read("public/assets/objects/catalog/" + id.split(".")[0] + "/" + id + ".json");
  const g = mergeGeometries(recipe.parts.filter(p => p.op === "box" && !p.rot).map(b => {
    const box = new T.BoxGeometry(...b.size).translate(...b.pos);
    const style = new Uint16Array(box.attributes.position.count).fill(offset + b.mat);
    return box.setAttribute("aStyle", new T.Uint16BufferAttribute(style, 1));
  }));
  const rails = addStreetPorch(g,offset,profiles[id]);
  g.setAttribute("aPane", new T.Uint8BufferAttribute(new Uint8Array(g.attributes.position.count),1,true));
  markStreetPanel(g,profiles[id]);
  return { g,recipe,rails,offset };
}
function depth(g, x, y) {
  const mesh = new T.Mesh(g,new T.MeshBasicMaterial({side:T.DoubleSide}));
  const ray = new T.Raycaster(new T.Vector3(x,y,30),new T.Vector3(0,0,-1));
  return ray.intersectObject(mesh)[0]?.point.z ?? -Infinity;
}
test("Bani veranda keeps both lintel supports and an unobstructed approach at eye level", () => {
  const id = "handmade_p5w22.bldg.bani_villa_2f";
  const {g} = facade(id);
  for (const x of [-.65,0,.65]) assert.ok(Math.abs(depth(g,x,1.6)-profiles[id].door[2])<.001);
  for (const x of [-1.44,1.44]) assert.ok(Math.abs(depth(g,x,1.6)-6.36)<.001);
  assert.equal(g.attributes.aPane.array.filter(x=>x===254).length,16);
  assert.equal(g.attributes.aPane.array.filter(x=>x===255).length,4);
});

test("distant apartments retain both door panels, the aerial silhouette, glass and open rail caps", () => {
  for (const floors of [3,4]) {
    const id = "handmade_z18.res.colony_apt_" + floors + "f.a";
    const {g, recipe, rails, offset} = facade(id);
    const p = profiles[id], [x,y,z,w,h] = p.door;
    const count = g.index.count;
    const lod = streetLod(g,recipe,offset,rails);
    assert.ok(lod && lod.index.count<.86*count);
    assert.ok(compactShell(lod)>0);
    assert.equal(g.index.count,count);
    for (const geo of [g,lod]) {
      for (const sx of [-.25,.25]) assert.ok(Math.abs(depth(geo,x+w*sx,y+.5*h)-z)<.001);
      geo.computeBoundingBox();
      assert.ok(geo.boundingBox.equals(g.boundingBox));
      for(const [cx,cy,cz,width,height,thickness] of p.rails) {
        assert.ok(depth(geo,cx,cy+height/2-.038) >= cz+thickness/2-.001);
        assert.ok(depth(geo,cx-width/2+.038,cy) > cz);
        assert.ok(depth(geo,cx-width/2+.18,cy) < cz-.1);
      }
    }
    const panes = geometry => {
      const {position:p, normal:n, aStyle:m} = geometry.attributes;
      const idx=geometry.index.array;
      const glass = [];
      for (let i=0;i<idx.length;i+=6) {
        const a=idx[i];
        if (!recipe.materials[m.getX(a)-offset].emissive || Math.abs(n.getY(a))>.01) continue;
        const q=Array.from(idx.slice(i,i+6),k=>new T.Vector3().fromBufferAttribute(p,k));
        const span=new T.Box3().setFromPoints(q).getSize(new T.Vector3());
        if (Math.max(span.x,span.z)>.4) glass.push(q);
      }
      return glass;
    };
    assert.ok(panes(g).length>12);
    assert.deepEqual(panes(lod), panes(g));
  }
});

test("the turn index is typed and each transformed source has one measured frontage", () => {
  const turns = read("src/game/objects/streetTurns.json");
  for (const rows of Object.values(turns)) {
    assert.equal(rows.length,new Set(rows.map(r=>r[0])).size);
    for(const r of rows) {
      assert.ok(r.length===5 && r.slice(0,4).every(Number.isFinite));
      assert.ok(profiles[r[4]].front);
    }
  }
});

test("an approach at a cell corner sees a rotated wall in the next bin without scanning a distant colony", async () => {
  const {approachBins,nearbyObstacles} = await import("../../../src/game/objects/streetDoors.ts");
  for(const origin of [-16,0,32]) {
    for(let i=0; i<32; i++) {
      const a=i*Math.PI/16, c=Math.cos(a), s=Math.sin(a);
      const e={x:origin+4*c,z:origin+4*s};
      const core={x:origin+3.6*c,z:origin+3.6*s,c,s,w:.32,d:1};
      const wall={...core,x:origin+1.2*c,z:origin+1.2*s};
      const distant={...wall,x:origin+32};
      const bins=approachBins([core,distant],1,[wall,distant]);
      const near=nearbyObstacles(bins,origin,origin);
      assert.deepEqual(near,[core,wall]);
      assert.ok(near.every(b=>blocksEntry(b,origin,origin,e)));
    }
  }
});
