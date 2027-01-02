import * as T from "three";
import type { PlaceableRecipe } from "./types";

// A kit's authored LOD can be a sealed box without a single window. Build
// the intermediate geometry from the finished facade instead. Keep the
// crown, projecting balconies, every window front, rail ends and door.
// The existing per-instance distance bands and hysteresis select it.
export function streetLod(
  g: T.BufferGeometry, r: PlaceableRecipe, base: number,
  uprights: ReadonlySet<number> | undefined,
) {
  const src = g.index?.array;
  if (!src || src.length % 6 || src.length < 180) return;
  const glass = new Set<number>();
  // Never use a thin side as evidence by itself. A glass material must
  // belong exclusively to upright, thin rectangular inserts on this kit.
  r.materials.forEach((m, i) => {
    if (!/glass_tinted|glass_pane|glass\/pane|stone_slate_dark/.test(m.tex ?? "") &&
        (!m.emissive || m.transparent)) return;
    const parts = r.parts.filter(p => p.mat === i);
    if (parts.length && parts.every(p => {
      if (p.op !== "box" || p.rot || !p.size) return false;
      const [w, h, d] = p.size;
      return Math.min(w,d) <= .16 && Math.max(w,d) > .4 && h > .4;
    })) glass.add(base+i);
  });
  if (!uprights?.size && !glass.size) return;
  const { position: p, aStyle: style } = g.attributes;
  const keep: number[] = [];
  for (let i=0; i<src.length; i+=6) {
    if (uprights?.has(i)) continue;
    if (glass.has(style.getX(src[i]))) {
      let x0=Infinity, y0=Infinity, z0=Infinity, x1=-Infinity, y1=-Infinity, z1=-Infinity;
      for (let j=i; j<i+6; j++) {
        const v=src[j], x=p.getX(v), y=p.getY(v), z=p.getZ(v);
        x0=Math.min(x0,x); x1=Math.max(x1,x);
        y0=Math.min(y0,y); y1=Math.max(y1,y);
        z0=Math.min(z0,z); z1=Math.max(z1,z);
      }
      // Both large sides stay, including panes on the ends of buildings.
      if (y1-y0 < .001 || Math.max(x1-x0,z1-z0) < .161) continue;
    }
    for (let j=i; j<i+6; j++) keep.push(src[j]);
  }
  // Skip tiny gains. A second geometry has a resident buffer cost.
  if (keep.length < 36 || keep.length > .855 * src.length) return;
  const lod = new T.BufferGeometry();
  for (const [name, a] of Object.entries(g.attributes)) lod.setAttribute(name, a);
  lod.setIndex(new T.BufferAttribute(new Uint32Array(keep), 1));
  return lod;
}
