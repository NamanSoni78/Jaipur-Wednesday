import type { BakedChunkResult } from "./part2Worker";
import type { Entrance } from "./thresholds";

export interface StreetProfile {
  /** Local centre x/z and full base width/depth, excluding balconies. */
  base?: number[];
  /** Panel centre x, sill height, outer z, clear width and height. */
  door?: number[];
  front?: number;
  porch?: number;
  frame?: number;
  facing?: number;
  pier?: number[];
  rails?: number[][];
  panes?: number[][];
}
export type StreetTurn = [source: number, x: number, z: number, yaw: number, recipe: string];
export type StreetProfiles = Record<string, StreetProfile>;

/**
 * Only one complete solid per source. The compiled turn list is measured
 * after the lot solver and is guarded against a changed input transform.
 * A half turn preserves the footprint, winding, scale and batch bounds.
 */
export function streetDoors(
  chunk: BakedChunkResult,
  profiles: StreetProfiles,
  turns: StreetTurn[] | undefined,
  ground: (x: number, z: number) => number,
  entries: Entrance[],
) {
  const pending = turns && new Map(turns.map(row => [row[0], row]));
  if (!pending && !chunk.layers.some(l => l.groups.some(g => profiles[g.recipeId]?.door))) return 0;
  const counts = new Map<number, number>();
  for (const layer of chunk.layers)
    for (const g of layer.groups) {
      if (!g.sources) continue;
      for (const source of g.sources)
        if (source && source < 0x80000000) counts.set(source, (counts.get(source) ?? 0) + 1);
    }
  let rotated = 0;
  for (const layer of chunk.layers)
    for (const g of layer.groups) {
      const profile = profiles[g.recipeId];
      if (!profile?.front || !g.sources || (!profile.door && !pending)) continue;
      const m = g.matrices;
      for (let i = 0; i < g.count; i++) {
        const source = g.sources[i];
        if (counts.get(source) !== 1 || chunk.terraces?.has(source)) continue;
        const k = i * 16;
        const turn = pending?.get(source);
        if (turn && turn[4] === g.recipeId && Math.hypot(m[k + 12] - turn[1], m[k + 14] - turn[2]) < .04 &&
            Math.cos(Math.atan2(-m[k + 2], m[k]) - turn[3]) > .99999) {
          m[k] *= -1;
          m[k + 2] *= -1;
          m[k + 8] *= -1;
          m[k + 10] *= -1;
          rotated++;
        }
        if (!profile.door || !profile.base) continue;
        const [u, bottom, plane, w, h] = profile.door;
        const sx = Math.hypot(m[k], m[k + 2]);
        const sz = Math.hypot(m[k + 8], m[k + 10]);
        if (w * sx < .72 || h * m[k + 5] < 1.75 || sz < .1) continue;
        const side = profile.front;
        // Measure from the outside of the sill. The building's own plinth
        // should not block a recessed door, but its neighbours still can.
        const v = side * Math.max(side * plane + (profile.facing ?? 0), side * profile.base[1] + profile.base[3] / 2);
        const x = m[k + 12] + u * m[k] + v * m[k + 8];
        const z = m[k + 14] + u * m[k + 2] + v * m[k + 10];
        const y = m[k + 13] + bottom * m[k + 5];
        const nx = m[k + 8] * side / sz, nz = m[k + 10] * side / sz;
        const step = y - ground(x, z);
        if (step < -.12 || step > .74 || Math.abs(y - ground(x + 1.3 * nx, z + 1.3 * nz)) > .88) continue;
        entries.push({ key: chunk.key + "/" + source, x, y, z, nx, nz });
      }
    }
  return rotated;
}

// Build once per resident tile. Movement queries visit the bins intersecting
// the interaction or shader warmup radius, even across a tile boundary.
const cell = (x: number) => Math.floor(x / 16);
export function entryBins(entries: Entrance[]) {
  const bins = new Map<number, Entrance[]>();
  for (const e of entries) {
    const key = cell(e.x) * 1024 + cell(e.z);
    const list = bins.get(key);
    if (list) list.push(e);
    else bins.set(key, [e]);
  }
  return bins;
}

export function nearbyDoors(
  bins: Map<number, Entrance[]>,
  x: number, z: number, range: number,
  visit: (e: Entrance) => void,
) {
  for (let i = cell(x - range); i <= cell(x + range); i++)
    for (let j = cell(z - range); j <= cell(z + range); j++) {
      const list = bins.get(i * 1024 + j);
      if (list) for (const e of list) visit(e);
    }
}

// Index the oriented box's axis-aligned extent plus the full four metre
// interaction radius. Each query only visits the eye's cell. Reuse the
// existing footprints, since the mask also needs them for road clipping.
type Obstacle = { x: number; z: number; c: number; s: number; w: number; d: number };
export function approachBins(cores: Obstacle[], coreCount: number, walls: Obstacle[]) {
  const bins = new Map<number, Obstacle[]>();
  function add(b: Obstacle) {
    const rx = Math.abs(b.c) * b.w + Math.abs(b.s) * b.d + 4.001;
    const rz = Math.abs(b.s) * b.w + Math.abs(b.c) * b.d + 4.001;
    for (let i = cell(b.x - rx); i <= cell(b.x + rx); i++)
      for (let j = cell(b.z - rz); j <= cell(b.z + rz); j++) {
        const key = i * 1024 + j, list = bins.get(key);
        if (list) list.push(b);
        else bins.set(key, [b]);
      }
  }
  for (let i = 0; i < coreCount; i++) add(cores[i]);
  for (const wall of walls) add(wall);
  return bins;
}

export function nearbyObstacles(bins: ReturnType<typeof approachBins>, x: number, z: number) {
  return bins.get(cell(x) * 1024 + cell(z));
}
