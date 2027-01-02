// The input is an existing building source in a single 400 m chunk.
// Sum independent placement witnesses so worker partitions and recipe
// iteration order cannot affect the match.
export function shellWitness(id: string, x: number, y: number, z: number) {
  let code = 0;
  for (let k = 0; k < id.length; k++) code = (Math.imul(code, 31) + id.charCodeAt(k)) | 0;
  return (code + 31 * Math.round(x * 100) + 97 * Math.round(y * 100) + 131 * Math.round(z * 100)) & 65535;
}
export const wallPanel = /^(walls_gates\.wall|interior_arch\.wall|theme\.wall)\./;
export const structural =
  /^(walls_gates\.(wall|pillar|coping)|interior_arch\.(wall|floor|ceiling|column)|theme\.wall)\./;

import type { BakedChunkResult, BakedRecipeGroup } from "./part2Worker";
import type { RenderRecipe } from "./packedCity";
import type { Backing } from "../../engine/masonry";
import type { Entrance } from "./thresholds";

type Shell = {
  x: number;
  z: number;
  c: number;
  s: number;
  w: number;
  d: number;
  floor: number;
  bottom: number;
  rise: number;
  levels: number;
  flags: number;
  source: number;
};
export type ShellPlans = Record<string, number[][]>;
const clamp = (value: number, half: number) => Math.max(-half, Math.min(half, value));

// Complete the visual projection of an existing, incomplete house. The
// original worker buffers remain available on stream-out or a far LOD.
// Never change the pose of another source or of an attached landmark.
export function fitShells(
  chunk: BakedChunkResult,
  recipes: ReadonlyMap<string, RenderRecipe>,
  rows: readonly number[][] | undefined,
  x0: number,
  z0: number,
  detail: boolean,
) {
  if (!rows?.length) return;
  const witness = new Map<number, { count: number; sum: number; hasLeaf: boolean }>();
  for (const [id] of rows) witness.set(id, { count: 0, sum: 0, hasLeaf: false });
  for (const layer of chunk.layers)
    for (const g of layer.groups) {
      if (!g.sources) continue;
      for (let i = 0; i < g.count; i++) {
        const match = witness.get(g.sources[i]);
        if (!match) continue;
        const k = i * 16,
          m = g.matrices;
        match.count++;
        if (
          /^(doors\.(flush|indian|panel|special)|glass\.door)\./.test(g.recipeId) &&
          (recipes.get(g.recipeId)?.bbox[1] ?? 0) * m[k + 5] > 1.5
        )
          match.hasLeaf = true;
        match.sum = (match.sum + shellWitness(g.recipeId, m[k + 12], m[k + 13], m[k + 14])) & 65535;
      }
    }
  const shells = new Map<number, Shell>();
  const walls: Backing[] = [],
    entries: Entrance[] = [];
  for (const [source, n, check, ix, iz, angle, width, depth, datum, base, storey, levels, flags] of rows) {
    const match = witness.get(source);
    if (!match || match.count !== n || match.sum !== check || chunk.terraces?.has(source)) continue;
    const x = x0 + ix * 0.01,
      z = z0 + iz * 0.01,
      w = width * 0.01,
      d = depth * 0.01;
    const c = Math.cos(angle * 0.0001),
      s = Math.sin(angle * 0.0001);
    const floor = datum * 0.01,
      bottom = base * 0.01,
      rise = storey * 0.01,
      top = floor + levels * rise;
    const color = (source * 73 + Math.round(Math.abs(x + z) * 13)) % 6;
    const room = { x, z, c, s, w, d, floor, bottom, rise, levels, flags, source };
    shells.set(source, room);
    const common = { c, s, stone: false };
    const part = (
      u: number,
      v: number,
      y: number,
      width: number,
      h: number,
      depth: number,
      finish: Backing["finish"],
    ) => {
      walls.push({ ...common, x: x + u * c + v * s, z: z - u * s + v * c, y, w: width, h, d: depth, finish });
    };
    walls.push({
      ...common,
      x,
      z,
      y: (top + bottom) * 0.5,
      w,
      d,
      h: top - bottom,
      finish: "core",
      levels,
      rise,
      shell: color + 1 + (match.hasLeaf ? 7 : 0),
    });
    // The measured roof plane also supports the cisterns and rooftop
    // parapets below. Keep it at both LODs to avoid a floating tank.
    part(0, 0, top + 0.08, w + 0.18, 0.16, d + 0.18, "ledge");
    if (detail) {
      if (!(flags & 4) && w > 4 && color % 3 !== 0) {
        // A projecting fascia with short returns, set along the edge of the
        // roof. Reserved rim is only 9 cm outside the measured box.
        const parapet = color % 2 === 0 ? 0.39 : 0.56;
        const mid = top + 0.156 + parapet * 0.5;
        part(0, d / 2 + 0.004, mid, w + 0.15, parapet, 0.147, "pier");
        for (const side of [-1, 1])
          part(side * (w / 2 + 0.009), d / 2 - 0.47, mid, 0.13, parapet, 0.802, "pier");
      }
      if (levels > 1) part(0, 0, floor + rise, w + 0.13, 0.145, d + 0.13, "ledge");
      if (flags & 1) part(0, d / 2 + 0.154, floor + 2.44, Math.min(w, 3.1), 0.148, 0.414, "ledge");
      if (flags & 2) {
        part(0, d / 2 + 0.126, floor - 0.033, 1.75, 0.19, 0.374, "step");
        for (const side of [-1, 1]) part(side * 0.7, d / 2 + 0.034, floor + 1.19, 0.126, 2.38, 0.153, "jamb");
      }
    }
    if (flags & 2)
      entries.push({
        key: chunk.key + "/" + source,
        x: x + s * (d / 2 + 0.032),
        z: z + c * (d / 2 + 0.032),
        nx: s,
        nz: c,
        y: floor + 0.062,
      });
  }
  if (!shells.size) return;
  let retired = 0,
    roofCount = 0;
  const layers = chunk.layers
    .map((layer) => {
      let removed = 0,
        growth = 0;
      const groups: BakedRecipeGroup[] = [];
      for (const g of layer.groups) {
        const id = g.recipeId,
          box = recipes.get(id)?.bbox;
        if (!g.sources || !box || !g.sources.some((k) => shells.has(k))) {
          groups.push(g);
          continue;
        }
        const m = g.matrices,
          matrices = m.slice(),
          colors = g.colors.slice(),
          sources = g.sources.slice();
        let count = 0,
          reach = 0;
        for (let i = 0; i < g.count; i++) {
          const a = shells.get(g.sources[i]);
          const k = i * 16,
            j = count * 16;
          // Replace the structural envelopes together. Mount ornament, glazing
          // and utilities on the finished house. No new shop asset is inferred.
          if (a && structural.test(id)) {
            removed++;
            continue;
          }
          matrices.set(m.subarray(k, k + 16), j);
          colors.set(g.colors.subarray(i * 3, i * 3 + 3), count * 3);
          sources[count] = g.sources[i];
          count++;
          if (!a) continue;
          const { x, z, c, s, w, d, floor, rise, levels } = a;
          const dx = m[k + 12] - x,
            dz = m[k + 14] - z;
          const u = dx * c - dz * s,
            v = dx * s + dz * c;
          const sx = Math.hypot(m[k], m[k + 2]),
            sz = Math.hypot(m[k + 8], m[k + 10]);
          const halfW = box[0] * sx * 0.5,
            halfD = box[2] * sz * 0.5;
          const anchor = (du: number, dv: number, y: number, yaw = 0) => {
            const cp = [c, -s, -c, s][yaw],
              sp = [s, c, -s, -c][yaw];
            matrices[j] = cp * sx;
            matrices[j + 2] = -sp * sx;
            matrices[j + 8] = sp * sz;
            matrices[j + 10] = cp * sz;
            matrices[j + 12] = x + c * du + s * dv;
            matrices[j + 14] = z - s * du + c * dv;
            matrices[j + 13] = y;
            reach = Math.max(
              reach,
              Math.hypot(matrices[j + 12] - m[k + 12], y - m[k + 13], matrices[j + 14] - m[k + 14]),
            );
          };
          if (id.startsWith("heritage.haveli.court.corner.")) {
            // The origin of this L-shaped arcade is in the court. Put the
            // outer return at a corner, never across the centre of the door.
            if (w / 2 > 1.81 * sz + 1.08 && a.flags & 1)
              anchor(-w / 2 + 0.85 * sz, d / 2 - 0.71 * sx, floor + 0.02, 1);
            else anchor(-w / 2 + 1.15 * sx, -d / 2 + 1.15 * sz, floor + 0.02);
            continue;
          }
          if (id.startsWith("rooftop.") || id.startsWith("stairs_balconies.pergolas.")) {
            const rim = id.startsWith("rooftop.parapet.");
            anchor(
              clamp(u, Math.max(0, w / 2 - halfW - 0.049)),
              rim ? d / 2 - halfD : clamp(v, Math.max(0, d / 2 - halfD - 0.049)),
              floor + rise * levels + 0.154,
            );
            roofCount++;
            continue;
          }
          const door = /^(doors|glass\.door|walls_gates\.gate)\./.test(id);
          const window = /^(windows|heritage\.haveli\.jharokha|stairs_balconies\.jharokhas)\./.test(id);
          const sign = /^(handmade_z23\.sign|signage|lights\.shop|soft_cloth\.display)\./.test(id);
          const canopy =
            /^(soft_cloth\.awning|market\.struct|stairs_balconies\.chajjas|heritage\.bracket)\./.test(id);
          const balcony = /^(stairs_balconies\.(railings|balconies)|heritage\.haveli\.court\.balcony)\./.test(
            id,
          );
          const arch = /^(heritage\.(arch|haveli|pillar)|interior_arch\.arch)\./.test(id);
          const accessory = /^(micro_details|glass|market|furniture|soft_cloth|vegetation)\./.test(id);
          if (door || window || sign || canopy || arch || balcony || accessory) {
            const upper = levels > 1 && m[k + 13] - floor > 1.3;
            const h = box[1] * m[k + 5];
            // Keep the approach to the front panel free of exhibits. Put large
            // equipment and side displays inside the shop, below the first floor.
            if (id.startsWith("heritage.pillar.") || id.startsWith("heritage.bracket.")) {
              const pillar = id.startsWith("heritage.pillar.");
              const offset = Math.min(w * 0.5 - halfW, 1.32);
              anchor(
                (u < 0 ? -1 : 1) * Math.max(0, offset),
                d / 2 - 0.02,
                floor + (pillar ? 0.01 : Math.max(1.48, 2.39 - h)),
              );
            } else if (door || arch) anchor(0, d / 2 + 0.014, floor + 0.038);
            else if (sign) anchor(0, d / 2 + 0.054, floor + Math.max(2.28, rise - 0.27 - h * 0.56));
            else if (canopy) anchor(0, d / 2 + 0.026, floor + Math.max(2.21, rise - 0.48 - h * 0.45));
            else if (balcony) anchor(0, d / 2 + 0.05, floor + (levels > 1 ? rise + 0.115 : rise - 0.25));
            else if (window)
              anchor(
                0,
                upper ? d / 2 + 0.018 : -d / 2 - 0.018,
                floor + (upper ? rise : 0) + Math.max(0.22, (rise - h) * 0.56),
                upper ? 0 : 2,
              );
            else if (id.startsWith("micro_details."))
              anchor(
                clamp(u, Math.max(0, w / 2 - halfW)),
                -d / 2 - 0.015,
                floor + Math.max(0, Math.min(rise * levels - h, m[k + 13] - floor)),
                2,
              );
            else
              anchor(
                clamp(u, Math.max(0, w / 2 - halfW - 0.03)),
                clamp(v, Math.max(0, d / 2 - halfD - 0.03)),
                floor + 0.06,
              );
          }
        }
        if (!count) continue;
        growth = Math.max(growth, reach);
        groups.push({
          ...g,
          count,
          matrices: matrices.subarray(0, count * 16),
          colors: colors.subarray(0, count * 3),
          sources: sources.subarray(0, count),
          reach: g.reach === undefined ? undefined : g.reach + reach,
        });
      }
      retired += removed;
      const sphere = layer.sphere.slice() as [number, number, number, number];
      sphere[3] += growth;
      return { ...layer, groups, sphere, totalInstances: layer.totalInstances - removed };
    })
    .filter((l) => l.groups.length);
  return {
    visual: { ...chunk, layers, totalPlacements: chunk.totalPlacements - retired },
    walls,
    entries,
    retired,
    roofCount,
    count: shells.size,
  };
}
