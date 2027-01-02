import * as T from "three";
import type { StreetProfile } from "./streetDoors";

// Window centre x/y/z, width/height/depth and material. The same
// dimensions are checked against the resident buffer. Simplified shells
// without the original shop window must never acquire floating posts.
const storefront: Record<string, number[]> = {
  "handmade_z26.bldg.showroom_compact_2f.a": [0,1.95,3.72,7.2,2.8,.16,4],
  "handmade_z26.bldg.highway_plaza_4f.a": [0,2.15,5.22,13.2,3,.16,4],
  "handmade_z26.bldg.highway_showroom_3f.a": [0,2,4.96,10.8,2.6,.12,4],
  "handmade_z26.bldg.bazaar_shophouse_2f.a": [0,1.65,3.12,3.4,2.45,.14,5],
  "handmade_z26.bldg.bazaar_shophouse_3f.a": [1.85,1.75,3.68,3,2.55,.14,5],
  "handmade_z26.bldg.kiosk_shop_1f.a": [0,1.55,1.66,2.2,1.8,.12,5],
};

// Resident Z18 apartment kits have no door in the ground-floor stair
// bay. Insert the stonework into their shared opaque geometry rather
// than allocating a scene object or a new material for each apartment.
export function addStreetPorch(g: T.BufferGeometry, base: number, profile?: StreetProfile, id = "") {
  const shop = storefront[id];
  if (!profile || (!profile.door && !profile.rails && !shop) || !g.index || g.userData.streetPorch) return;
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
  if (shop && boxVertices(shop).length) {
    const [cx,cy,cz,span,height,depth] = shop;
    const sill = cy-height/2, pane = cz+depth/2;
    const start = originalSize + indices.length;
    const top = cy+height/2;
    const kiosk = span<2.5, wide = span>4;
    const clear = wide ? 1.74 : 1.08;
    const lip = pane + (wide ? .15 : .11);
    if (kiosk) {
      // Short service hatch with a stone counter below the awning.
      block(cx,sill-.04,sill+.14,pane+.41,span+.28,.58,1,true,true);
    } else {
      // Rise in at most 18 cm increments. Bed both treads and the
      // full-width landing inside the existing plinth, never on air.
      const count = Math.ceil(sill/.18);
      for (let j=0;j<count;j++) {
        const v = lip+.245+.281*j;
        block(cx,-.32,sill*(1-j/count),v,clear+.96+j*.12,.562,0,true,false);
      }
      const head = Math.min(top-.08,sill+2.26);
      // Glazed leaves between a pair of solid metal returns. The narrow
      // centre stile matches the centreline of the clear display.
      for (const sign of [-1,1]) {
        block(cx+sign*(clear/2+.042),sill,head,lip,.084,.19,7,false,false);
        if (wide) {
          const handle = cx+sign*.124;
          block(handle,sill+.76,sill+1.43,lip+.05,.033,.053,3,true,true);
          face(handle,sill+1.095,lip-.003,2,-1,.033,.67,3);
          for(const h of [.835,1.355])
            face(handle,sill+h,lip-.058,1,1,.116,.033,3);
        }
      }
      block(cx,head,head+.096,lip+.016,clear+.204,.26,7,true,true);
      block(cx+(wide ? 0 : clear*.38),sill,head,pane+.046,wide?.049:.031,.065,7,false,false);
      if (span===7.2 || span===13.2) {
        // Glass canopy in dark metal trim, supported by the returns.
        const eave=top-.064, front=lip+.92;
        block(cx,eave,eave+.105,front,clear+1.74,1.23,7,true,true);
        face(cx,eave+.053,front+.006,2,1,clear+1.7,.045,3);
        for(const sign of [-1,1])
          block(cx+sign*(clear/2+.042),head+.096,eave,lip,.084,.19,7,false,false);
      }
    }
    // Keep the close detail out of a distant street's index buffer.
    // The underlying ribbon glass still has its shader frame at LOD1.
    for (let i=start;i<originalSize+indices.length;i+=6) coarse.add(i);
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
