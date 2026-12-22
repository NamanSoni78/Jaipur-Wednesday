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
