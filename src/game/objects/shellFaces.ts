import * as T from "three";
import type { PartRecipe } from "./types";

// Only closed, opaque source boxes participate. The interpreter writes six
// independent quads per box. Derive bounds from the actual float positions,
// so two almost touching walls cannot accidentally open a crack.
export function stripBuriedFaces(g: T.BufferGeometry, parts: PartRecipe[]) {
  const index = g.index;
  if (!index || !index.count || index.count % 36 || index.count > 36 * 384 ||
      parts.some(p => p.op !== "box" || p.rot?.some(angle => angle !== 0))) return 0;
  const count = index.count / 36;
  const pos = g.attributes.position, normal = g.attributes.normal;
  if (count < 2 || pos.count !== count * 24 || !normal) return 0;
  const boxes: T.Box3[] = [];
  const point = new T.Vector3();
  for (let i = 0; i < count; i++) {
    const box = new T.Box3();
    for (let j = 0; j < 24; j++) box.expandByPoint(point.fromBufferAttribute(pos, i * 24 + j));
    boxes.push(box);
  }
  const kept: number[] = [];
  const face = new T.Box3(), outward = new T.Vector3();
  for (let i = 0; i < index.count; i += 6) {
    face.makeEmpty();
    for (let j = 0; j < 6; j++) face.expandByPoint(point.fromBufferAttribute(pos, index.getX(i + j)));
    outward.fromBufferAttribute(normal, index.getX(i));
    const axis = outward.x ? "x" : outward.y ? "y" : "z";
    // Cover the full rectangle AND extend through it in the outward
    // direction. Coincident external paint and partially covered edges stay.
    const buried = boxes.some(b => b.containsBox(face) &&
      (outward[axis] > 0 ? b.max[axis] > face.max[axis] : b.min[axis] < face.min[axis]));
    if (!buried) for (let j = 0; j < 6; j++) kept.push(index.getX(i + j));
  }
  if (!kept.length || kept.length === index.count) return 0;
  g.setIndex(new T.BufferAttribute(new Uint32Array(kept), 1));
  return (index.count - kept.length) / 3;
}

// Run only once all face-indexed elevation and glass attributes are baked.
// Preserve source order and copy raw values, including normalized byte data.
export function compactShell(g: T.BufferGeometry) {
  const index = g.index;
  const count = g.attributes.position.count;
  const attributes = Object.entries(g.attributes);
  if (!index || attributes.some(([, a]) => !(a instanceof T.BufferAttribute) || a.count !== count)) return 0;
  const map = new Uint32Array(count);
  for (const i of index.array) map[i] = 1;
  let size = 0;
  for (let i = 0; i < count; i++) if (map[i]) map[i] = ++size;
  if (size === count) return 0;
  for (const [name, a] of attributes) {
    const n = a.itemSize;
    const compact = a.array.slice(0, n * size);
    for (let i = 0; i < count; i++) if (map[i])
      for (let j = 0; j < n; j++) compact[(map[i] - 1) * n + j] = a.array[i * n + j];
    g.setAttribute(name, new T.BufferAttribute(compact, n, a.normalized));
  }
  g.setIndex(new T.BufferAttribute(index.array.map(i => map[i] - 1), 1));
  return count - size;
}

// A water tank, dome or angled awning makes the source parts list unsuitable
// for stripBuriedFaces. Recognise only the actual six closed, axis-aligned
// quads produced by the box op inside the mixed opaque buffer. The same
// check works for packed city chunks which omit the parts list entirely.
export function stripMixedShell(g: T.BufferGeometry, moving: number[][] = []) {
  const ids=g.index?.array;
  const {position:p,normal:n}=g.attributes;
  if (!ids || ids.length<72 || ids.length>36*512 || !p || !n) return 0;
  const solids: {start:number; bounds:T.Box3; canCover:boolean}[]=[];
  const axes=["x","y","z"] as const;
  const vertex=new T.Vector3(), normal=new T.Vector3();
  scan: for (let i=0;i+35<ids.length;i+=3) {
    if (n.getX(ids[i])!==1 || n.getX(ids[i+6])!==-1 ||
        n.getY(ids[i+12])!==1 || n.getY(ids[i+18])!==-1 ||
        n.getZ(ids[i+24])!==1 || n.getZ(ids[i+30])!==-1) continue;
    const min=new T.Vector3(p.getX(ids[i+6]),p.getY(ids[i+18]),p.getZ(ids[i+30]));
    const max=new T.Vector3(p.getX(ids[i]),p.getY(ids[i+12]),p.getZ(ids[i+24]));
    if (!(max.x>min.x && max.y>min.y && max.z>min.z)) continue;
    for(let f=0;f<6;f++){
      const axis=axes[f>>1], sign=f%2 ? -1:1;
      const u=axes[((f>>1)+1)%3], v=axes[((f>>1)+2)%3];
      let first=0,second=0;
      for(let j=0;j<6;j++) {
        const k=ids[i+f*6+j];
        vertex.fromBufferAttribute(p,k);
        normal.fromBufferAttribute(n,k);
        if (normal[axis]!==sign || normal[u] || normal[v] ||
            vertex[axis] !== (sign===1?max:min)[axis] ||
            (vertex[u]!==min[u] && vertex[u]!==max[u]) ||
            (vertex[v]!==min[v] && vertex[v]!==max[v])) continue scan;
        const bit=1<<((vertex[u]===max[u]?1:0)+(vertex[v]===max[v]?2:0));
        if (j<3) first|=bit;
        else second|=bit;
      }
      // Require two non-degenerate triangles sharing a diagonal, never
      // just two overlapping triangles whose bounds happen to coincide.
      const diagonal=first&second;
      if ((first|second)!==15 || (diagonal!==6 && diagonal!==9) ||
          first===diagonal || second===diagonal) continue scan;
    }
    const bounds=new T.Box3(min,max);
    const canCover=!moving.some(b =>
      Math.abs(min.x+max.x-2*b[0])<.005 && Math.abs(min.y+max.y-2*b[1])<.005 &&
      Math.abs(min.z+max.z-2*b[2])<.005);
    solids.push({start:i,bounds,canCover});
    i+=33;
  }
  if (solids.length<2) return 0;
  const face=new T.Box3(), keep:number[]=[];
  let copied=0;
  for (const solid of solids) for (let f=0;f<6;f++) {
    if (!solid.canCover) break;
    const axis=axes[f>>1], positive=f%2===0;
    face.copy(solid.bounds);
    if (positive) face.min[axis]=face.max[axis];
    else face.max[axis]=face.min[axis];
    if (!solids.some(other=>other!==solid && other.canCover && other.bounds.containsBox(face) &&
        (positive ? other.bounds.max[axis]>face.max[axis] : other.bounds.min[axis]<face.min[axis]))) continue;
    const end=solid.start+f*6;
    for(let i=copied;i<end;i++)keep.push(ids[i]);
    copied=end+6;
  }
  if (!copied) return 0;
  for(let i=copied;i<ids.length;i++)keep.push(ids[i]);
  if (!keep.length) return 0;
  g.setIndex(new T.BufferAttribute(new Uint32Array(keep),1));
  return (ids.length-keep.length)/3;
}
