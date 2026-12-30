import { test } from "node:test";
import assert from "node:assert/strict";
import * as T from "three";
import { archedPane, bakeRoom, bedCover, curtain, eyeBox, pillow, stamp } from "../../../src/engine/roomMesh.ts";
import { canStand, plans } from "../../../src/engine/roomPlan.ts";

const part = (shape, pattern, x, y, z, only) => ({
  shape, pattern, only, color: 0x833444, matrix:new T.Matrix4().makeTranslation(x,y,z),
});

test("the baked sight volume encloses every standing camera and the seat", () => {
  const sample = new T.Vector3();
  for (const plan of plans) {
    for (let x=-170;x<=290;x+=2) for (let z=-310;z<=310;z+=3) {
      if (canStand(plan,x/100,z/100))
        assert.ok(eyeBox.containsPoint(sample.set(x/100,1.57,z/100)));
    }
  }
  assert.ok(eyeBox.containsPoint(sample.set(-2.16,1.33,-.42)));
});

test("room baking removes wall backs but retains all visible faces in their original order", () => {
  const shape = new T.BoxGeometry(1,.75,1);
  const walls = [
    part(shape,"spine",3.52,1.56,0,"study"),
    part(shape,"print",3.52,1.56,0,"bedroom"),
    part(shape,"teaTable",0,.46,0,"salon"),
  ];
  const shelf=bakeRoom(walls,"study",[0x833444]);
  const prints=bakeRoom(walls,"bedroom",[0x112233]);
  const table=bakeRoom(walls,"salon",[]);
  for (const geo of [shelf,prints,table]) {
    assert.ok(geo.index.count > 0 && geo.index.count < shape.index.count);
    const {position:p,normal:n,roomPattern:q} = geo.attributes;
    assert.equal(n.count,p.count);
    assert.equal(q.count,p.count);
    const count=geo.index.count;
    for (let i=0;i<count;i+=3) {
      const points = [0,1,2].map(j=>new T.Vector3().fromBufferAttribute(p,geo.index.getX(i+j)));
      const face = new T.Triangle(...points);
      assert.ok(face.getArea()>0);
      const norm=face.getNormal(new T.Vector3());
      assert.ok(norm.dot(new T.Vector3().fromBufferAttribute(n,geo.index.getX(i)))>.9999);
      if (geo!==table) assert.ok(norm.x<.001);
      else assert.ok(norm.y>-.001);
    }
  }
  const q = shelf.attributes.roomPattern;
  assert.equal(q.getZ(0),stamp.spine);
  assert.equal(q.getW(0),0);
  assert.equal(prints.attributes.roomPattern.getW(0),-1);
  const unchanged = bakeRoom(walls,"study",[0x833444]);
  assert.deepEqual(unchanged.index.array,shelf.index.array);
  assert.deepEqual(unchanged.attributes.position.array,shelf.attributes.position.array);
});

test("curtains retain every pleat, clear the sill and meet under the rail", () => {
  const ends=[];
  for (const sign of [-1,1]) {
    const shape=curtain(sign);
    const item=part(shape,"cloth",sign*2.464,1.545,-3.144);
    item.matrix.scale(new T.Vector3(.83,2.837,.112));
    const cloth=bakeRoom([item],"salon",[]);
    assert.equal(cloth.index.count,shape.index.count);
    const {position:p,roomPattern:q} = cloth.attributes;
    let left=Infinity, right=-Infinity;
    for(let i=0;i<p.count;i++) {
      assert.equal(q.getZ(i),stamp.cloth);
      assert.ok(p.getZ(i)>-3.21 && p.getZ(i)<-3.06);
      assert.ok(p.getY(i)>.08 && p.getY(i)<3);
      assert.ok(p.getX(i)*sign>1.86);
      const x=sign*1.493+q.getX(i)*3.018;
      left=Math.min(left,x);
      right=Math.max(right,x);
    }
    ends.push([left,right]);
  }
  assert.ok(ends[0][1]>ends[1][0] && ends[0][0]<-2.5 && ends[1][1]>2.5);
});

test("pillow seams are closed, with opposing normals and loft above the edges", () => {
  const g=pillow();
  const {position:p,normal:n}=g.attributes;
  const side=p.count/2;
  for (let i=0;i<side;i++) {
    assert.equal(p.getX(i),p.getX(i+side));
    assert.equal(p.getZ(i),p.getZ(i+side));
    if (i%9===0 || i%9===8 || i<9 || i>=side-9) assert.equal(p.getY(i),p.getY(i+side));
  }
  const top=Math.floor(side/2), bottom=top+side;
  assert.ok(p.getY(top)-p.getY(bottom)>.98);
  assert.ok(n.getY(top)>.94 && n.getY(bottom)<-.94);
});

test("the glass and shutter outline fits between the spring and stone crown", () => {
  const g=archedPane();
  g.computeBoundingBox();
  assert.equal(g.boundingBox.min.x,-.5);
  assert.equal(g.boundingBox.max.x,.5);
  assert.ok(Math.abs(g.boundingBox.max.y*1.72+1.65-2.786)<.001);
  assert.ok(g.index.count/3<=24);
});

test("the printed bed cover returns down the foot and sides without holes or a seam over the top", () => {
  const shape=bedCover();
  const {position:p,uv}=shape.attributes;
  const edgeCount=new Map();
  const idx=shape.index.array;
  for(let i=0; i<idx.length; i+=3) {
    const triangle = Array.from(idx.slice(i,i+3));
    assert.ok(new T.Triangle(...triangle.map(k=>new T.Vector3().fromBufferAttribute(p,k))).getArea()>1e-6);
    for(let j=0;j<3;j++) {
      const key=[triangle[j],triangle[(j+1)%3]].sort((a,b)=>a-b).join(",");
      edgeCount.set(key,(edgeCount.get(key)??0)+1);
    }
  }
  for(const [key,count] of edgeCount) {
    assert.ok(count===1 || count===2);
    if (count===1) for (const i of key.split(",").map(Number))
      assert.ok([0,1].includes(uv.getX(i)) || [0,1].includes(uv.getY(i)));
  }
  shape.computeBoundingBox();
  const {min,max}=shape.boundingBox;
  assert.ok(max.y>.06 && min.y<-.28);
  assert.ok(min.z < -1.09 && max.z > 1.09 && min.x<-.79);
  assert.ok(idx.length/3 < 440);
});
