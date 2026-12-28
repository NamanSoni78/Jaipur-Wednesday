import type { BakedChunkResult } from "./part2Worker";
import type { RenderRecipe } from "./packedCity";

export interface Entrance {
  key: string;
  x: number;
  y: number;
  z: number;
  nx: number;
  nz: number;
}

// Run once, after all horizontal layout changes and before batching.
// Preserve lintels and a minimum clear height. Bridge the low side of
// a sloping threshold with stone rather than leaving the frame suspended.
export function fitThresholds(
  chunk: BakedChunkResult,
  recipes: ReadonlyMap<string, RenderRecipe>,
  ground: (x: number, z: number) => number,
) {
  const entries: Entrance[] = [];
  if (!chunk.terraces?.size) return entries;
  const lifts = new Map<number, number>();
  for (const layer of chunk.layers) {
    let growth = 0;
    for (const g of layer.groups) {
      if (!g.sources || !g.recipeId.startsWith("doors.")) continue;
      const box = recipes.get(g.recipeId)?.bbox;
      if (!box) continue;
      const m = g.matrices;
      let extra = 0;
      for (let i = 0; i < g.count; i++) {
        const id = g.sources[i],
          blocks = chunk.terraces.get(id);
        if (!blocks) continue;
        const k = i * 16,
          x = m[k + 12],
          y = m[k + 13],
          z = m[k + 14],
          h = m[k + 5] * box[1];
        const width = Math.hypot(m[k], m[k + 2]) * box[0],
          sz = Math.hypot(m[k + 8], m[k + 10]);
        if (sz <= 0 || width < 0.65 || h < 1.74) continue;
        const nx = m[k + 8] / sz,
          nz = m[k + 10] / sz;
        const grade = (u: number, v: number) =>
          ground(x + u * nz + v * nx, z - u * nx + v * nz);
        const centre = grade(0, 0),
          left = grade(-width / 2, 0),
          right = grade(width / 2, 0);
        const target = Math.min(
          centre + 0.14,
          Math.max(centre - 0.04, left - 0.12, right - 0.12),
        );
        const delta = Math.max(-0.38, Math.min(target - y, h - 1.75));
        let sill = y;
        if (Math.abs(delta) > 0.065) {
          m[k + 13] += delta;
          m[k + 5] *= (h - delta) / h;
          sill = m[k + 13];
          extra = Math.max(extra, Math.abs(delta));
        }
        // Use the uphill jamb and lip as well as the centre. Move the
        // entire kit when its lintel leaves no room to shorten the frame.
        const half = width / 2;
        const high = Math.max(
          left,
          right,
          grade(-half, 0.14),
          grade(half, 0.14),
        );
        const crossSlope = Math.abs(left - right) > 0.12;
        const steep = high - sill > 0.145 && crossSlope;
        const originalLift = centre - sill - 0.04;
        const lift = steep
          ? Math.min(0.74, centre + 0.6 - sill, high + 0.016 - sill)
          : originalLift > 0.12 && originalLift <= 0.25
            ? originalLift
            : 0;
        const fitted = blocks.some((b) => b.finish === "core");
        if (lift > 0.005 && fitted) {
          lifts.set(id, lift);
          sill += lift;
          for (const b of blocks) {
            if (b.finish === "core") {
              b.h += lift;
              b.y += lift / 2;
            } else b.y += lift;
          }
        }
        const stepped = steep && fitted && sill - centre > 0.1;
        if (stepped) {
          // Solid, independently founded sandstone courses. The uphill
          // end dies into the bank and the lower end always meets grade.
          const top = sill + 0.002;
          // The ground moves with the end of the flight. Fit equal
          // risers to the actual nosing, including its 9 mm overhang.
          let count = 1,
            run = 0.275,
            rise = 0;
          let best = Infinity;
          fit: for (let n = 1; n <= 5; n++) {
            for (const depth of [0.275, 0.25, 0.3, 0.23]) {
              const drop = (top - grade(0, n * depth + 0.009)) / n;
              const error = Math.max(0, drop - 0.17, 0.07 - drop);
              if (error < best) {
                best = error;
                count = n;
                run = depth;
                rise = Math.max(0.07, Math.min(0.17, drop));
                if (!error) break fit;
              }
            }
          }
          for (let j = 0; j < count; j++) {
            const front = (j + 1) * run;
            const back = j === 0 ? -0.16 : j * run;
            const mid = (front + back) / 2;
            const tread = top - j * rise;
            const w = width + 0.22 + j * 0.08;
            const low =
              Math.min(
                tread - 0.08,
                ...[-w / 2, 0, w / 2].flatMap((u) => [
                  grade(u, back),
                  grade(u, front),
                ]),
              ) - 0.1;
            const base = {
              x: x + nx * mid,
              z: z + nz * mid,
              c: nz,
              s: nx,
              stone: true,
              finish: "step" as const,
            };
            blocks.push(
              {
                ...base,
                w,
                h: tread - 0.055 - low,
                d: front - back,
                y: (tread - 0.055 + low) / 2,
              },
              {
                ...base,
                w: w + 0.036,
                h: 0.055,
                d: front - back + 0.018,
                y: tread - 0.0275,
                palette: 1,
              },
            );
          }
        } else {
          const depth = Math.min(0.48, box[2] * sz + 0.18);
          const low = Math.min(
            centre,
            left,
            right,
            grade(-width / 2, depth / 2),
            grade(width / 2, depth / 2),
          );
          if (sill - low > 0.065) {
            const bottom = low - 0.12;
            const top = Math.max(
              sill + 0.01,
              Math.min(sill + 0.13, Math.max(left, right, centre) + 0.035),
            );
            blocks.push({
              x,
              y: (top + bottom) / 2,
              z,
              w: width + 0.08,
              h: top - bottom,
              d: depth,
              c: nz,
              s: nx,
              stone: true,
              finish: "ledge",
            });
          }
        }
        if ((stepped || Math.abs(centre - sill) < 0.24) && h - delta >= 1.74)
          entries.push({ key: chunk.key + "/" + id, x, y: sill, z, nx, nz });
      }
      if (g.reach !== undefined) g.reach += extra;
      growth = Math.max(growth, extra);
    }
    layer.sphere[3] += growth;
  }
  if (lifts.size)
    for (const layer of chunk.layers) {
      let radius = 0;
      for (const g of layer.groups) {
        if (!g.sources) continue;
        let growth = 0;
        for (let i = 0; i < g.count; i++) {
          const lift = lifts.get(g.sources[i]);
          if (!lift) continue;
          g.matrices[i * 16 + 13] += lift;
          growth = Math.max(growth, lift);
        }
        if (g.reach !== undefined) g.reach += growth;
        radius = Math.max(radius, growth);
      }
      layer.sphere[3] += radius;
    }
  // Some untagged projecting windows were authored at street level.
  // Only remount one when it obstructs an entry and there is a real
  // upper panel on that same face, large enough to take the full bay.
  for (const layer of chunk.layers)
    for (const g of layer.groups) {
      if (!g.recipeId.startsWith("stairs_balconies.jharokhas.")) continue;
      const box = recipes.get(g.recipeId)?.bbox;
      if (!box || !g.sources) continue;
      const m = g.matrices;
      let growth = 0;
      for (let i = 0; i < g.count; i++) {
        if (g.sources[i]) continue;
        const k = 16 * i,
          x = m[k + 12],
          y = m[k + 13],
          z = m[k + 14];
        const sx = Math.hypot(m[k], m[k + 2]),
          sz = Math.hypot(m[k + 8], m[k + 10]);
        const width = box[0] * sx,
          height = box[1] * m[k + 5];
        if (!width || !height || !sz) continue;
        let best = Infinity,
          target: Omit<Entrance, "key"> | undefined;
        for (const e of entries) {
          const { nx, nz } = e;
          const front = (x - e.x) * nx + (z - e.z) * nz;
          if (
            front < 0 ||
            front > 1.3 ||
            Math.abs(y - e.y) > 1 ||
            Math.abs((x - e.x) * nz - (z - e.z) * nx) > width / 2 + 0.65 ||
            Math.abs(m[k + 8] * nx + m[k + 10] * nz) < 0.9 * sz
          )
            continue;
          const id = Number(e.key.split("/").pop());
          for (const l of chunk.layers)
            for (const panel of l.groups) {
              if (
                !panel.recipeId.startsWith("walls_gates.wall.") ||
                !panel.sources
              )
                continue;
              const size = recipes.get(panel.recipeId)?.bbox;
              if (!size) continue;
              const p = panel.matrices;
              for (let j = 0; j < panel.count; j++) {
                if (panel.sources[j] !== id) continue;
                const t = 16 * j,
                  px = p[t + 12],
                  py = p[t + 13],
                  pz = p[t + 14];
                const depth = Math.hypot(p[t + 8], p[t + 10]);
                if (
                  py - e.y < 1.9 ||
                  py - e.y > 3.3 ||
                  size[1] * p[t + 5] < height + 0.08 ||
                  Math.hypot(p[t], p[t + 2]) * size[0] < width + 0.1 ||
                  Math.abs(p[t + 8] * nx + p[t + 10] * nz) < 0.998 * depth ||
                  Math.abs((px - e.x) * nx + (pz - e.z) * nz) > 0.45
                )
                  continue;
                const distance = Math.hypot(px - x, pz - z);
                if (distance > 2 || distance >= best) continue;
                best = distance;
                const shift = (depth * size[2]) / 2 + sz * box[2] * 0.35;
                target = {
                  x: px + nx * shift,
                  y: py + 0.07,
                  z: pz + nz * shift,
                  nx,
                  nz,
                };
              }
            }
        }
        if (!target) continue;
        growth = Math.max(
          growth,
          Math.hypot(target.x - x, target.y - y, target.z - z),
        );
        m[k] = target.nz * sx;
        m[k + 2] = -target.nx * sx;
        m[k + 8] = target.nx * sz;
        m[k + 10] = target.nz * sz;
        m[k + 12] = target.x;
        m[k + 13] = target.y;
        m[k + 14] = target.z;
      }
      if (g.reach !== undefined) g.reach += growth;
      layer.sphere[3] += growth;
    }
  return entries;
}

// Return facing distance squared, with a strict front-side and eye-height check.
export function approach(
  e: Entrance,
  x: number,
  y: number,
  z: number,
  fx: number,
  fz: number,
  range = 4,
) {
  const dx = x - e.x,
    dz = z - e.z,
    d2 = dx * dx + dz * dz;
  if (
    d2 > range * range ||
    y < e.y + 0.25 ||
    y > e.y + 2.95 ||
    dx * e.nx + dz * e.nz < Math.max(0.16, 0.52 * Math.sqrt(d2)) ||
    -(dx * fx + dz * fz) < 0.78 * Math.sqrt(d2)
  )
    return Infinity;
  return d2;
}

// Segment vs rotated building footprint. End just short of the jamb so
// recessed entries don't reject their own backing masonry.
export function blocksEntry(
  f: { x: number; z: number; c: number; s: number; w: number; d: number },
  x: number,
  z: number,
  e: Entrance,
) {
  const ox = x - f.x,
    oz = z - f.z,
    span = f.w + f.d + 4;
  if (Math.abs(ox) > span || Math.abs(oz) > span) return false;
  const dx = e.x - x,
    dz = e.z - z;
  const u = ox * f.c - oz * f.s,
    v = ox * f.s + oz * f.c;
  const du = dx * f.c - dz * f.s,
    dv = dx * f.s + dz * f.c;
  let lo = 0,
    hi = 1 - 0.15 / Math.max(0.16, Math.hypot(dx, dz));
  if (Math.abs(du) < 1e-6) {
    if (Math.abs(u) >= f.w) return false;
  } else {
    const a = (-f.w - u) / du,
      b = (f.w - u) / du;
    lo = Math.max(lo, Math.min(a, b));
    hi = Math.min(hi, Math.max(a, b));
  }
  if (Math.abs(dv) < 1e-6) {
    if (Math.abs(v) >= f.d) return false;
  } else {
    const a = (-f.d - v) / dv,
      b = (f.d - v) / dv;
    lo = Math.max(lo, Math.min(a, b));
    hi = Math.min(hi, Math.max(a, b));
  }
  return lo < hi;
}

// FreeCam looks down -Z at heading zero. The door normal points
// outwards, so the target direction is its negative.
export function entranceHeading(e: Entrance) {
  return (-Math.atan2(e.nx, e.nz) * 180) / Math.PI;
}
