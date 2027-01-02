import type { BakedChunkResult } from "../game/objects/part2Worker";
import type { RenderRecipe } from "../game/objects/packedCity";

export interface Backing {
  x: number;
  y: number;
  z: number;
  c: number;
  s: number;
  w: number;
  h: number;
  d: number;
  stone: boolean;
  finish?: "core" | "ledge" | "bay" | "step" | "dado" | "pier" | "jamb";
  palette?: number;
  levels?: number;
  rise?: number;
  insetLamp?: boolean;
  shell?: number;
}
interface Panel {
  x: number;
  y: number;
  z: number;
  c: number;
  s: number;
  w: number;
  h: number;
  id: string;
}

// Only the authored panel transforms participate. Never reinstate a
// suppressed footprint or assume two nearby sources share a building.
export function masonry(
  chunk: BakedChunkResult,
  recipes: ReadonlyMap<string, RenderRecipe>,
  grade: (x: number, z: number) => number,
) {
  const groups = new Map<number, Panel[]>();
  const out: Backing[] = [];
  if (chunk.terraces) for (const blocks of chunk.terraces.values()) out.push(...blocks);
  for (const layer of chunk.layers) {
    if (layer.layer !== "buildings") continue;
    for (const g of layer.groups) {
      const id = g.recipeId;
      if (
        !g.sources ||
        !/^(theme\.wall\.|walls_gates\.(wall|gate)\.|heritage\.(arch|haveli|fort\.(wall|merlon))\.|interior_arch\.(wall|arch)\.|rooftop\.parapet\.|doors\.frame\.)/.test(
          id,
        )
      )
        continue;
      const box = recipes.get(id)?.bbox;
      if (!box) continue;
      const m = g.matrices;
      for (let i = 0; i < g.count; i++) {
        const key = g.sources[i];
        if (!key || key >= 0x80000000 || chunk.terraces?.has(key)) continue;
        const a = i * 16,
          scale = Math.hypot(m[a], m[a + 2]);
        if (!scale) continue;
        const list = groups.get(key) ?? [];
        list.push({
          x: m[a + 12],
          y: m[a + 13],
          z: m[a + 14],
          c: m[a] / scale,
          s: -m[a + 2] / scale,
          w: box[0] * scale,
          h: box[1] * Math.abs(m[a + 5]),
          id,
        });
        groups.set(key, list);
      }
    }
  }
  for (const list of groups.values()) {
    if (list.length < 2) continue;
    const fort = list.some((p) => p.id.startsWith("heritage.fort.wall."));
    if (fort) {
      for (const p of list) {
        if (!p.id.startsWith("heritage.fort.merlon.")) continue;
        const floor = grade(p.x, p.z) - 0.45,
          h = p.y - floor;
        if (h < 1 || h > 9) continue;
        out.push({ ...p, y: floor + h / 2, w: p.w + 0.15, h, d: 0.83, stone: true });
      }
    }
    // Recess a continuous backing behind each stack of upper storeys.
    // Nearby collinear panels define its width. Perpendicular wings are
    // independent, so the backing cannot stretch across an open courtyard.
    const used = new Set<Panel>();
    list.sort((a, b) => a.y - b.y || a.x - b.x || a.z - b.z);
    for (const p of list) {
      if (used.has(p) || p.id.startsWith("heritage.fort.") || p.h < 1.5 || p.w < 1.4) continue;
      const floor = grade(p.x, p.z);
      if (Math.abs(p.y - floor) > 1.4) continue;
      const aligned: Panel[] = [];
      let left = -p.w / 2,
        right = p.w / 2,
        top = p.y + p.h,
        raised = false;
      for (const q of list) {
        if (used.has(q) || q.id.startsWith("heritage.fort.") || q.y < p.y - 1 || q.y > p.y + 16) continue;
        const dx = q.x - p.x,
          dz = q.z - p.z;
        const u = dx * p.c - dz * p.s;
        if (
          Math.abs(p.s * q.s + p.c * q.c) < 0.965 ||
          Math.abs(dx * p.s + dz * p.c) > 0.85 ||
          Math.abs(u) > (fort ? 7 : 4.5)
        )
          continue;
        aligned.push(q);
        left = Math.min(left, u - q.w / 2);
        right = Math.max(right, u + q.w / 2);
        top = Math.max(top, q.y + q.h * 0.85);
        if (q.y > p.y + 1.25 && Math.abs(u) < (p.w + q.w) * 0.5) raised = true;
      }
      if (!raised || right - left > 18) continue;
      const u = (right + left) / 2,
        d = fort ? 0.86 : 1.35;
      const offset = d * 0.5 + 0.24;
      const low = Math.min(floor, p.y) - 0.65;
      out.push({
        x: p.x + u * p.c - offset * p.s,
        z: p.z - u * p.s - offset * p.c,
        y: (low + top) / 2,
        c: p.c,
        s: p.s,
        w: right - left,
        h: top - low,
        d,
        stone: fort,
      });
      for (const q of aligned) used.add(q);
    }
  }
  return out;
}
