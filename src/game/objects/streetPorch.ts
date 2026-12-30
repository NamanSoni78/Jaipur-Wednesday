import * as T from "three";
import type { StreetProfile } from "./streetDoors";

// Resident Z18 apartment kits have no door in the ground-floor stair
// bay. Insert the stonework into their shared opaque geometry rather
// than allocating a scene object or a new material for each apartment.
export function addStreetPorch(g: T.BufferGeometry, base: number, profile?: StreetProfile) {
  if (!profile || (!profile.door && !profile.rails) || !g.index || g.userData.streetPorch) return;
  const coarse = new Set<number>();
  const originalSize = g.index.count;
  const [x, y, z, w, h] = profile.door ?? [];
  const position: number[] = [], normal: number[] = [], uv: number[] = [];
  const styles: number[] = [], indices: number[] = [];
  const vertexCount = g.attributes.position.count;
  const face = (cx: number, cy: number, cz: number, axis: number, sign: number,
                width: number, height: number, mat: number) => {
    const start = vertexCount + styles.length;
    // The local U,V axes are cyclic permutations of X,Y,Z.
    for (const [u, v] of [[0,0],[1,0],[1,1],[0,1]]) {
      const p = [cx, cy, cz], n = [0, 0, 0];
      p[(axis+1)%3] += (u-.5)*width*sign;
      p[(axis+2)%3] += (v-.5)*height;
      n[axis] = sign;
      position.push(...p);
      normal.push(...n);
      uv.push(u, v);
      styles.push(base + mat);
    }
    indices.push(start,start+1,start+2,start,start+2,start+3);
  };
  // Sink returns into the plinth and the existing stairwell. Do not
  // submit the back faces or the bottoms of the embedded steps.
  const block = (cx: number, lo: number, hi: number, front: number, width: number,
                 depth: number, mat: number, top: boolean, bottom: boolean) => {
    face(cx, (lo+hi)/2, front, 2, 1, width, hi-lo, mat);
    for (const side of [-1,1])
      face(cx+side*width/2, (lo+hi)/2, front-depth/2, 0, side, hi-lo, depth, mat);
    if (top) face(cx, hi, front-depth/2, 1, 1, depth, width, mat);
    if (bottom) face(cx, lo, front-depth/2, 1, -1, depth, width, mat);
  };
  // Match the eight corners, rather than the authored part index.
  // Source, delivery-pack and reduced meshes may order boxes differently.
  const p = g.attributes.position, style = g.attributes.aStyle;
  function boxVertices(box: number[]) {
    const [x, y, z, w, h, d, mat] = box;
    const result: number[] = [];
    let mask = 0;
    for (let i = 0; i < p.count; i++) {
      if (style.getX(i) !== base+mat) continue;
      const u = p.getX(i)-x, v = p.getY(i)-y, t = p.getZ(i)-z;
      if (Math.abs(Math.abs(u)-w/2) > .002 || Math.abs(Math.abs(v)-h/2) > .002 ||
          Math.abs(Math.abs(t)-d/2) > .002) continue;
      mask |= 1 << ((u>0 ? 1:0) + (v>0 ? 2:0) + (t>0 ? 4:0));
      result.push(i);
    }
    return mask===255 ? result : [];
  }
  if (profile.porch) {
    face(x, y+h/2, z, 2, 1, w, h, 1);
    block(x, -.7, 0, z+.59, w+.69, .89, 2, true, false);
    block(x, -.02, y, z+.33, w+.55, .77, 1, true, false);
    for (const side of [-1,1])
      block(x+side*(w/2+.10), y, y+h, z+.135, .205, .69, 2, false, false);
    block(x, y+h, y+h+.33, z+.18, w+.49, .71, 2, true, true);
    block(x, y+h+.33, y+h+.53, z+.58, w+.82, 1.13, 1, true, true);
  } else if (profile.door && profile.frame !== undefined && profile.front === 1) {
    const mat = profile.frame;
    const plane = z+(profile.facing ?? 0);
    // Cover a conflicting inset with the door itself, inset between solid
    // returns. A normal, unobstructed panel keeps its original geometry.
    if (profile.facing) face(x, y+h/2, plane, 2, 1, w, h, mat);
    for (const side of [-1,1])
      block(x+side*(w/2+.058), y-.03, y+h, plane+.062, .123, .43, mat, false, false);
    block(x, y+h-.01, y+h+.12, plane+.126, w+.32, .49, mat, true, true);
    if (profile.pier) {
      // A villa veranda put a structural column directly on the entry
      // axis. Move that entire post to one side and support the opposite
      // side, with the same material, footprint and lintel height.
      const [,cy,cz,width,height,depth,stone] = profile.pier;
      const vertices = boxVertices(profile.pier);
      const off = w/2+.69;
      if (vertices.length) {
        for (const i of vertices) p.setX(i,p.getX(i)-off);
        block(x+off,cy-height/2,cy+height/2,cz+depth/2,width,depth,stone,false,false);
        face(x+off,cy,cz-depth/2,2,-1,width,height,stone);
      }
    }
  }
  for (const rail of profile.rails ?? []) {
    const vertices = boxVertices(rail);
    if (!vertices.length) continue;
    const [cx,cy,cz,width,height,depth,mat] = rail;
    const top = cy+height/2, bottom = cy-height/2, cap = top-.085;
    // Keep the original cap and replace the opaque sheet below with
    // uprights. Both sides and shadows see real space between posts.
    for (const i of vertices) if (p.getY(i)<cy) p.setY(i,cap);
    const spans = Math.min(13,Math.max(3, Math.round(width/.534)));
    for (let j=0;j<=spans;j++) {
      const mid = cx+(j/spans-.5)*(width-.076);
      const size = j===0 || j===spans ? .076 : .047;
      for (const side of [-1,1]) {
        // Omit alternate internal bars only in the reduced index list.
        // Keep the cap and both vertical end supports at all distances.
        if (j % 2 && j < spans) coarse.add(originalSize + indices.length);
        face(mid,(cap+bottom)/2,cz+side*depth*.36,2,side,size,cap-bottom,mat);
        if (j===0 || j===spans)
          face(mid+side*size/2,(cap+bottom)/2,cz,0,side,cap-bottom,depth*.72,mat);
      }
    }
  }
  if (!indices.length) return;
  for (const [name, values] of Object.entries({ position, normal, uv, aStyle: styles })) {
    const attribute = g.getAttribute(name);
    const Type = name === "aStyle" ? Uint16Array : Float32Array;
    const next = new Type(attribute.array.length + values.length);
    next.set(attribute.array);
    next.set(values, attribute.array.length);
    g.setAttribute(name, new T.BufferAttribute(next, attribute.itemSize, attribute.normalized));
  }
  const index = new Uint32Array(g.index.count + indices.length);
  index.set(g.index.array);
  index.set(indices, g.index.count);
  g.setIndex(new T.BufferAttribute(index, 1));
  g.boundingBox = null;
  g.boundingSphere = null;
  g.userData.streetPorch = true;
  return coarse;
}

// Non-glass surfaces normally have a zero pane seed. Reuse its spare
// byte to identify the single outside face of a closed wooden panel.
// Author UVs in panel coordinates once so scale and yaw cannot skew it.
export function markStreetPanel(g: T.BufferGeometry, profile?: StreetProfile) {
  if (!profile || !g.index || g.userData.doorPanel) return;
  const { position: p, normal: n, uv, aPane } = g.attributes;
  // Some repeated residential kits use a black slate insert as glazing.
  // Reserve the next-to-last byte for those measured outward faces.
  for (const [x,y,z,w,h,d] of profile.panes ?? []) {
    for (let i=0; i<p.count; i++) {
      if (n.getZ(i)<.99 || Math.abs(p.getZ(i)-z-d/2)>.003 ||
          Math.abs(Math.abs(p.getX(i)-x)-w/2)>.003 ||
          Math.abs(Math.abs(p.getY(i)-y)-h/2)>.003) continue;
      aPane.setX(i,254/255);
    }
  }
  if (!profile.door || !profile.front) return;
  const [x, y, plane, w, h] = profile.door;
  const z = plane+(profile.facing ?? 0);
  const idx = g.index.array;
  for (let i = 0; i + 5 < idx.length; i += 6) {
    if (n.getZ(idx[i]) * profile.front < .999) continue;
    let corners = 0;
    for (let j = i; j < i + 6; j++) {
      const k = idx[j], u = (p.getX(k)-x)/w+.5, v = (p.getY(k)-y)/h;
      if (Math.abs(p.getZ(k)-z) > .008 || Math.abs(u-Math.round(u)) > .008 ||
          Math.abs(v-Math.round(v)) > .008 || u < -.008 || u > 1.008 || v < -.008 || v > 1.008)
        break;
      corners |= 1 << (Math.round(u)+2*Math.round(v));
    }
    if (corners !== 15) continue;
    for (let j = i; j < i + 6; j++) {
      const k = idx[j];
      aPane.setX(k, 1);
      uv.setXY(k, (p.getX(k)-x) / w + .5, (p.getY(k)-y) / h);
    }
    aPane.needsUpdate = uv.needsUpdate = true;
    g.userData.doorPanel = true;
    return;
  }
}
