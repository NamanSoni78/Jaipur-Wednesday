import * as T from "three";
import type { Plan } from "./roomPlan";

// Stamps are local to the room material. Keep them independent of dimensions
// so resizing a cushion or a cabinet cannot change the adjacent material.
export const stamp = {
  plain: 0, rug: 1, floor: 2, painting: 3, cushion: 4, spine: 5, reading: 6,
  page: 7, quilt: 8, bedside: 9, headboard: 10, pillow: 11, teaTable: 12,
  vase: 13, bolster: 14, arm: 15, tea: 16, cup: 17, cloth: 18, print: 19,
  border: 20, pocket: 21, oak: 22, granite: 23, ceramic: 24, copper: 25,
  kFloor: 26, window: 27, light: 28, rack: 29, work: 30, stream: 31, bowl: 32,
  clothRunner: 33, glass: 34, iron: 35, dinner: 36, trim: 37, plaster: 38, ceiling: 39,
} as const;
export type Pattern = keyof typeof stamp;
export type Furnishing = {
  shape: T.BufferGeometry; matrix: T.Matrix4; color: number; only?: Plan;
  pattern: Pattern;
};

function marking(kind: Pattern, nx: number, ny: number, nz: number) {
  switch (kind) {
    case "tea": return ny > .99 ? stamp.tea : stamp.cup;
    case "painting":
    case "print": return Math.abs(nx) > .99 ? stamp[kind] : 0;
    case "spine": return nx < -.99 ? stamp.spine : 0;
    case "headboard": return nx < -.96 ? stamp.headboard : 0;
    case "arm": return Math.abs(nz) > .99 ? stamp.arm : 0;
    case "rug":
    case "floor":
    case "border":
    case "page":
    case "teaTable": return ny > .99 ? stamp[kind] : 0;
    default: return stamp[kind];
  }
}

// These bounds enclose every walkable eye, including the seated view.
// For each outward triangle test the furthest point along its normal.
// A negative distance means the whole room sees only its back face.
export const eyeBox = new T.Box3(new T.Vector3(-2.24, 1.18, -3.1), new T.Vector3(2.95, 1.73, 3.10));
function facesRoom(a: T.Vector3, b: T.Vector3, c: T.Vector3, n: T.Vector3, t: T.Vector3, sight:T.Box3) {
  n.subVectors(b,a).cross(t.subVectors(c,a));
  const {min,max} = sight;
  return (n.x >= 0 ? max.x : min.x)*n.x + (n.y >= 0 ? max.y : min.y)*n.y +
    (n.z >= 0 ? max.z : min.z)*n.z >= a.dot(n) - 1e-7;
}

// Bake a plan once on its first approach. The three textile colours remain
// uniforms. Re-entering a different house never duplicates its furniture.
export function bakeRoom(parts: Furnishing[], plan: Plan, dyes: number[], sight = eyeBox) {
  const p: number[] = [], normals: number[] = [], colors: number[] = [];
  const pattern: number[] = [], indices: number[] = [];
  const normalMatrix = new T.Matrix3(), tint = new T.Color();
  const n = new T.Vector3(), t = new T.Vector3();
  const points: T.Vector3[] = [];
  let map = new Int32Array(0);
  for (const item of parts) {
    if (item.only && item.only !== plan) continue;
    const {shape, matrix, color} = item;
    const {position: pos, normal, uv} = shape.attributes;
    const index = shape.index?.array, count = index?.length ?? pos.count;
    const fabric = dyes.indexOf(color);
    normalMatrix.getNormalMatrix(matrix);
    tint.setHex(color);
    if (map.length < pos.count) map = new Int32Array(pos.count);
    map.fill(-1, 0, pos.count);
    for (let i=0; i<pos.count; i++) {
      (points[i] ??= new T.Vector3()).fromBufferAttribute(pos,i).applyMatrix4(matrix);
    }
    for (let i=0; i<count; i+=3) {
      const a=index?.[i] ?? i, b=index?.[i+1] ?? i+1, c=index?.[i+2] ?? i+2;
      if (item.pattern !== "cloth" && item.pattern !== "pocket" && !facesRoom(points[a],points[b],points[c],n,t,sight)) continue;
      for (let j=i; j<i+3; j++) {
        const v=index?.[j] ?? j;
        if (map[v] < 0) {
          map[v] = p.length/3;
          const q = points[v];
          p.push(q.x,q.y,q.z);
          n.fromBufferAttribute(normal,v);
          const code=marking(item.pattern,n.x,n.y,n.z);
          n.applyNormalMatrix(normalMatrix);
          normals.push(n.x,n.y,n.z);
          colors.push(tint.r,tint.g,tint.b);
          let u=pos.getZ(v), w=pos.getY(v);
          if (code===stamp.arm || code===stamp.cup) u=pos.getX(v);
          if (code===stamp.tea) { u=pos.getX(v); w=pos.getZ(v); }
          if (code===stamp.cloth || code===stamp.quilt) { u=uv.getX(v)-.5; w=uv.getY(v)-.5; }
          pattern.push(u,w,code,fabric);
        }
        indices.push(map[v]);
      }
    }
  }
  const g = new T.BufferGeometry();
  g.name = "Interior " + plan;
  g.setAttribute("position",new T.Float32BufferAttribute(p,3));
  g.setAttribute("normal",new T.Float32BufferAttribute(normals,3));
  g.setAttribute("color",new T.Float32BufferAttribute(colors,3));
  g.setAttribute("roomPattern",new T.Float32BufferAttribute(pattern,4));
  g.setIndex(indices);
  g.computeBoundingSphere();
  return g;
}

// Local unit cloth, suspended from a rod, gathered above the lower third.
// Normals follow the actual pleats. The hem is free to flare at the floor.
export function curtain(sign: number) {
  const g = new T.PlaneGeometry(1,1,24,6);
  const {position:p,uv} = g.attributes;
  for (let i=0; i<p.count; i++) {
    const u=uv.getX(i), v=uv.getY(i);
    const wrap=Math.exp(-Math.pow((v-.36)*6.2,2));
    const fold=Math.sin(8*Math.PI*u+.36*Math.sin(5*v+u*3));
    const width=1-.61*wrap+.14*(1-v);
    p.setXYZ(i,(u-.5)*width + sign*.19*wrap, v-.5+.008*fold*(1-v),
      (.39*fold+.06*Math.sin(12*u+v))*(1-.39*wrap));
  }
  g.computeVertexNormals();
  return g;
}

// Two shallow lenticular surfaces share the edge seam. The centre lofts
// above the four slightly compressed, piped corners of the pillow.
export function pillow() {
  const row=9, cols=7, points: number[]=[], ids:number[]=[];
  for (const side of [1,-1]) {
    const start=points.length/3;
    for (let j=0;j<cols;j++) for (let i=0;i<row;i++) {
      const x=2*i/(row-1)-1, z=2*j/(cols-1)-1;
      const raised=Math.pow(Math.max(0,(1-x*x)*(1-z*z)),.44);
      const edge=.036*Math.cos(4*x+1.5*z)*Math.cos(5*z);
      points.push(x*(.51-.037*z*z),edge+side*.50*raised,z*(.51-.03*x*x));
      if (i && j) {
        const v=start+j*row+i;
        if (side>0) ids.push(v-row-1,v-1,v, v-row-1,v,v-row);
        else ids.push(v-row-1,v,v-1, v-row-1,v-row,v);
      }
    }
  }
  const g=new T.BufferGeometry();
  g.setAttribute("position",new T.Float32BufferAttribute(points,3));
  g.setIndex(ids);
  g.computeVertexNormals();
  return g;
}

// Full-size arch inset in the voussoirs. Its spring line and crown match
// the jambs in the room. Both closed timber and open glass use this outline.
export function archedPane() {
  const path = new T.Shape();
  path.moveTo(-.5,-.5);
  path.lineTo(.5,-.5);
  for (let i=0;i<=20;i++) {
    const a=i*Math.PI/20;
    path.lineTo(.5*Math.cos(a),(.58+.556*Math.sin(a))/1.72);
  }
  path.closePath();
  return new T.ShapeGeometry(path);
}

// A continuous quilt surface over the mattress, rounded down at the foot
// and along the sides. UVs follow distance around the returns, so the
// printed border wraps over the edge instead of stretching vertically.
export function bedCover() {
  const foot = [
    [-.821,-.305,0],[-.813,-.151,.5],[-.792,-.021,.95],[-.762,.034,1],
    [-.704,.059,1],[-.54,.066,1],[-.3,.068,1],[-.06,.068,1],
    [.22,.063,1],[.44,.065,1],[.62,.059,1],[.713,.069,1],
    [.743,.043,1],[.742,-.037,1],
  ];
  const half = [[0,0],[.285,0],[.58,0],[.81,0],[.981,.009],[1.044,.033],
    [1.077,.091],[1.094,.205],[1.10,.354]];
  const sides = [...half.slice(1).reverse().map(([z,d])=>[-z,d]),...half];
  const dist = (rows: number[][]) => {
    let length=0;
    const values=rows.map(([u,v],i)=>{
      if(i) length+=Math.hypot(u-rows[i-1][0],v-rows[i-1][1]);
      return length;
    });
    return values.map(n=>n/length);
  };
  const u=dist(foot), v=dist(sides), pos:number[]=[], uv:number[]=[], indices:number[]=[];
  for (let j=0;j<sides.length;j++) {
    const [z,drop]=sides[j];
    for (let i=0;i<foot.length;i++) {
      const [x,y,top]=foot[i];
      const edge=Math.max(0,1-top,drop*2.5);
      const fold=Math.sin(z*15.2+Math.sin(x*5.6))*.019+Math.sin(x*21.)*.012;
      // Soft corner gussets turn both side seams into a common hem.
      const height=Math.min(y,.066-drop)+.004*Math.cos(z*11.+x*8.)+edge*.39*fold;
      pos.push(x+Math.min(0,y)*.09+(1-top)*fold,height,z+Math.sign(z)*drop*(.085+fold*1.65));
      uv.push(u[i],v[j]);
      if(i && j) {
        const k=pos.length/3-1, a=k-foot.length;
        indices.push(a-1,k-1,k, a-1,k,a);
      }
    }
  }
  const g=new T.BufferGeometry();
  g.setAttribute("position",new T.Float32BufferAttribute(pos,3));
  g.setAttribute("uv",new T.Float32BufferAttribute(uv,2));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}
