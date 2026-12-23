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
  finish?: "core" | "ledge";
}

interface Panel {
  x: number;
  y: number;
  z: number;
  c: number;
  s: number;
  w: number;
  h: number;
  d: number;
  id: string;
  parapet: boolean;
}

interface Opening {
  x: number;
  y: number;
  z: number;
  c: number;
  s: number;
  w: number;
  h: number;
  portal: boolean;
}

interface Span {
  u0: number;
  u1: number;
  low: number;
  top: number;
}

interface Candidate extends Backing {
  rx: number;
  rz: number;
  u0: number;
  u1: number;
  low: number;
  top: number;
  recess: number;
}

const OPAQUE_RE =
  /^(theme\.wall\.|walls_gates\.wall\.|heritage\.(haveli|fort\.(wall|merlon))\.|interior_arch\.wall\.|rooftop\.parapet\.)/;
const OPENING_RE =
  /^(walls_gates\.gate\.|heritage\.(arch|haveli\.doorway)\.|interior_arch\.arch\.|doors\.frame\.|doors\.special\.collapsible\.)/;
const PORTAL_RE =
  /^(walls_gates\.gate\.|heritage\.arch\.|interior_arch\.arch\.|doors\.special\.collapsible\.)/;

function isOpeningRecipe(id: string): boolean {
  return OPENING_RE.test(id) || id.includes(".broken_gap");
}

function isOpaqueRecipe(id: string): boolean {
  return OPAQUE_RE.test(id) && !isOpeningRecipe(id);
}

// Subtract a horizontal-vertical opening rectangle [ou0, ou1] x [oy0, oy1] from a list of 2D wall spans.
function subtractOpening(spans: Span[], ou0: number, ou1: number, oy0: number, oy1: number): Span[] {
  const next: Span[] = [];
  for (const sp of spans) {
    if (ou1 <= sp.u0 + 0.02 || ou0 >= sp.u1 - 0.02 || oy1 <= sp.low + 0.02 || oy0 >= sp.top - 0.02) {
      next.push(sp);
      continue;
    }
    if (ou0 > sp.u0 + 0.35) {
      next.push({ u0: sp.u0, u1: Math.min(sp.u1, ou0), low: sp.low, top: sp.top });
    }
    if (ou1 < sp.u1 - 0.35) {
      next.push({ u0: Math.max(sp.u0, ou1), u1: sp.u1, low: sp.low, top: sp.top });
    }
    const mid0 = Math.max(sp.u0, ou0);
    const mid1 = Math.min(sp.u1, ou1);
    if (mid1 - mid0 >= 0.35 && sp.top - oy1 >= 0.55) {
      next.push({ u0: mid0, u1: mid1, low: Math.max(sp.low, oy1), top: sp.top });
    }
  }
  return next;
}

function segmentHitsOBB(
  ax: number,
  ay: number,
  az: number,
  bx: number,
  by: number,
  bz: number,
  box: Backing,
  pad = 0,
): boolean {
  const hw = Math.max(0.01, box.w / 2 + pad);
  const hh = Math.max(0.01, box.h / 2 + pad);
  const hd = Math.max(0.01, box.d / 2 + pad);
  const dax = ax - box.x;
  const daz = az - box.z;
  const dbx = bx - box.x;
  const dbz = bz - box.z;
  const p0 = [dax * box.c - daz * box.s, ay - box.y, dax * box.s + daz * box.c];
  const p1 = [dbx * box.c - dbz * box.s, by - box.y, dbx * box.s + dbz * box.c];
  const ext = [hw, hh, hd];
  let tmin = 0;
  let tmax = 1;
  for (let i = 0; i < 3; i++) {
    const d = p1[i] - p0[i];
    if (Math.abs(d) < 1e-9) {
      if (p0[i] < -ext[i] || p0[i] > ext[i]) return false;
    } else {
      let t1 = (-ext[i] - p0[i]) / d;
      let t2 = (ext[i] - p0[i]) / d;
      if (t1 > t2) [t1, t2] = [t2, t1];
      tmin = Math.max(tmin, t1);
      tmax = Math.min(tmax, t2);
      if (tmin > tmax) return false;
    }
  }
  return tmin <= tmax && tmax >= 0 && tmin <= 1;
}

function syncCandidate(cand: Candidate): void {
  const uMid = (cand.u0 + cand.u1) / 2;
  const offset = cand.recess + cand.d * 0.5;
  cand.x = cand.rx + uMid * cand.c - offset * cand.s;
  cand.z = cand.rz - uMid * cand.s - offset * cand.c;
  cand.y = (cand.low + cand.top) / 2;
  cand.w = cand.u1 - cand.u0;
  cand.h = cand.top - cand.low;
}

function projectCornersInto(b: Backing, a: Backing): { minU: number; maxU: number; minV: number; maxV: number } {
  const hw = b.w / 2;
  const hd = b.d / 2;
  let minU = Infinity;
  let maxU = -Infinity;
  let minV = Infinity;
  let maxV = -Infinity;
  for (const su of [-1, 1]) {
    for (const sv of [-1, 1]) {
      const wx = b.x + su * hw * b.c + sv * hd * b.s;
      const wz = b.z - su * hw * b.s + sv * hd * b.c;
      const dx = wx - a.x;
      const dz = wz - a.z;
      const u = dx * a.c - dz * a.s;
      const v = dx * a.s + dz * a.c;
      if (u < minU) minU = u;
      if (u > maxU) maxU = u;
      if (v < minV) minV = v;
      if (v > maxV) maxV = v;
    }
  }
  return { minU, maxU, minV, maxV };
}

function isMostlyContained(a: Backing, b: Backing): boolean {
  if (a.y - a.h / 2 < b.y - b.h / 2 - 0.25 || a.y + a.h / 2 > b.y + b.h / 2 + 0.25) return false;
  const hw = a.w * 0.42;
  const hd = a.d * 0.42;
  const pts: [number, number][] = [
    [0, 0],
    [-hw, -hd],
    [hw, -hd],
    [hw, hd],
    [-hw, hd],
  ];
  let inside = 0;
  for (const [u, v] of pts) {
    const px = a.x + u * a.c + v * a.s;
    const pz = a.z - u * a.s + v * a.c;
    const dx = px - b.x;
    const dz = pz - b.z;
    const bu = dx * b.c - dz * b.s;
    const bv = dx * b.s + dz * b.c;
    if (Math.abs(bu) <= b.w / 2 + 0.05 && Math.abs(bv) <= b.d / 2 + 0.05) inside++;
  }
  return inside >= 4;
}

function clearOpening(cand: Candidate, o: Opening): boolean {
  const midY = o.y + Math.min(o.h * 0.5, 1.3);
  const ax = o.x + 1.0 * o.s;
  const az = o.z + 1.0 * o.c;
  const bx = o.x - 1.5 * o.s;
  const bz = o.z - 1.5 * o.c;
  if (!segmentHitsOBB(ax, midY, az, bx, midY, bz, cand, 0.04)) return true;

  // If the opening ray only clips the rear of a deeper backing (e.g. an opposed gate
  // across a narrow alley or room), clamp backing depth before lifting or culling it.
  if (cand.d > 0.36) {
    const origD = cand.d;
    cand.d = 0.35;
    syncCandidate(cand);
    if (!segmentHitsOBB(ax, midY, az, bx, midY, bz, cand, 0.05)) {
      let lo = 0.35;
      let hi = origD;
      for (let iter = 0; iter < 6; iter++) {
        const mid = (lo + hi) * 0.5;
        cand.d = mid;
        syncCandidate(cand);
        if (!segmentHitsOBB(ax, midY, az, bx, midY, bz, cand, 0.05)) lo = mid;
        else hi = mid;
      }
      cand.d = lo;
      syncCandidate(cand);
      return true;
    }
    cand.d = origD;
    syncCandidate(cand);
  }

  if (cand.top - (o.y + o.h + 0.06) >= 0.55) {
    cand.low = Math.max(cand.low, o.y + o.h + 0.06);
    syncCandidate(cand);
  } else {
    const ou = (o.x - cand.rx) * cand.c - (o.z - cand.rz) * cand.s;
    const clearance = Math.max(o.w * 0.5, 0.85) + 0.1;
    if (ou - clearance - cand.u0 >= 0.45 && cand.u1 - (ou + clearance) < 0.45) {
      cand.u1 = Math.min(cand.u1, ou - clearance);
      syncCandidate(cand);
    } else if (cand.u1 - (ou + clearance) >= 0.45 && ou - clearance - cand.u0 < 0.45) {
      cand.u0 = Math.max(cand.u0, ou + clearance);
      syncCandidate(cand);
    } else {
      return false;
    }
  }
  return !segmentHitsOBB(ax, midY, az, bx, midY, bz, cand, 0.02);
}

// Only the authored panel transforms participate. Never reinstate a
// suppressed footprint or assume two nearby sources share a building.
export function masonry(
  chunk: BakedChunkResult,
  recipes: ReadonlyMap<string, RenderRecipe>,
  grade: (x: number, z: number) => number,
) {
  const groups = new Map<number, Panel[]>();
  const openingsByKey = new Map<number, Opening[]>();
  const chunkPortals: Opening[] = [];
  const out: Backing[] = [];
  const terraceBoxes: Backing[] = [];
  if (chunk.terraces) {
    for (const blocks of chunk.terraces.values()) {
      for (const b of blocks) {
        out.push(b);
        terraceBoxes.push(b);
      }
    }
  }

  for (const layer of chunk.layers) {
    if (layer.layer !== "buildings") continue;
    for (const g of layer.groups) {
      const id = g.recipeId;
      if (!g.sources) continue;
      const opaque = isOpaqueRecipe(id);
      const opening = !opaque && isOpeningRecipe(id);
      if (!opaque && !opening) continue;
      const box = recipes.get(id)?.bbox;
      if (!box) continue;
      const m = g.matrices;
      const portal = opening && PORTAL_RE.test(id);
      for (let i = 0; i < g.count; i++) {
        const key = g.sources[i];
        if (!key || key >= 0x80000000 || chunk.terraces?.has(key)) continue;
        const a = i * 16;
        const scale = Math.hypot(m[a], m[a + 2]);
        if (!scale) continue;
        const c = m[a] / scale;
        const s = -m[a + 2] / scale;
        const w = box[0] * scale;
        const h = box[1] * Math.abs(m[a + 5]);
        if (opening) {
          const op: Opening = { x: m[a + 12], y: m[a + 13], z: m[a + 14], c, s, w, h, portal };
          const list = openingsByKey.get(key) ?? [];
          list.push(op);
          openingsByKey.set(key, list);
          if (portal) chunkPortals.push(op);
        } else {
          const d = box[2] * Math.hypot(m[a + 8], m[a + 10]);
          const list = groups.get(key) ?? [];
          list.push({
            x: m[a + 12],
            y: m[a + 13],
            z: m[a + 14],
            c,
            s,
            w,
            h,
            d,
            id,
            parapet: id.includes(".parapet."),
          });
          groups.set(key, list);
        }
      }
    }
  }

  // Sort chunk portals deterministically for reload-order invariance.
  chunkPortals.sort((a, b) => a.x - b.x || a.z - b.z || a.y - b.y);

  const sortedKeys = Array.from(groups.keys()).sort((a, b) => a - b);
  const allFallbackCandidates: Candidate[] = [];

  for (const key of sortedKeys) {
    const list = groups.get(key)!;
    const openings = openingsByKey.get(key) ?? [];
    if (list.length + openings.length < 2) continue;

    // Preserve dedicated fort wall & merlon treatment intact.
    const fort = list.some((p) => p.id.startsWith("heritage.fort.wall."));
    if (fort) {
      const merlons = list
        .filter((p) => p.id.startsWith("heritage.fort.merlon."))
        .sort((a, b) => a.x - b.x || a.z - b.z || a.y - b.y);
      for (const p of merlons) {
        const floor = grade(p.x, p.z) - 0.45;
        const h = p.y - floor;
        if (h < 1 || h > 9) continue;
        out.push({ x: p.x, y: floor + h / 2, z: p.z, c: p.c, s: p.s, w: p.w + 0.15, h, d: 0.83, stone: true });
      }
    }

    // Canonical deterministic sort for reload-order invariance.
    const walls = list
      .filter((p) => !p.id.startsWith("heritage.fort.") && (p.parapet ? p.h >= 0.65 : p.h >= 1.2) && p.w >= 0.85)
      .sort((a, b) => a.c - b.c || a.s - b.s || a.x - b.x || a.z - b.z || a.y - b.y || a.id.localeCompare(b.id));
    if (!walls.length) continue;

    // Cluster into same-facing collinear planes (positive dot product keeps opposed walls separate).
    const planes: { ref: Panel; panels: Panel[] }[] = [];
    for (const p of walls) {
      let best: { ref: Panel; panels: Panel[] } | null = null;
      let bestDist = 0.65;
      for (const pl of planes) {
        const dot = pl.ref.c * p.c + pl.ref.s * p.s;
        if (dot < 0.965) continue;
        const perp = Math.abs((p.x - pl.ref.x) * pl.ref.s + (p.z - pl.ref.z) * pl.ref.c);
        if (perp <= bestDist) {
          bestDist = perp;
          best = pl;
        }
      }
      if (best) best.panels.push(p);
      else planes.push({ ref: p, panels: [p] });
    }

    const candidates: Candidate[] = [];
    for (const pl of planes) {
      const { c, s } = pl.ref;
      const rx = pl.ref.x;
      const rz = pl.ref.z;
      const proj = pl.panels
        .map((p) => {
          const dx = p.x - rx;
          const dz = p.z - rz;
          const u = dx * c - dz * s;
          return { p, u, u0: u - p.w / 2, u1: u + p.w / 2 };
        })
        .sort((a, b) => a.u0 - b.u0 || a.p.y - b.p.y);

      const planeOpenings = openings
        .map((o) => {
          const dx = o.x - rx;
          const dz = o.z - rz;
          const perp = dx * s + dz * c;
          const dot = Math.abs(o.c * c + o.s * s);
          const u = dx * c - dz * s;
          return { o, perp, dot, u, u0: u - o.w / 2, u1: u + o.w / 2 };
        })
        .filter((item) => item.dot >= 0.85 && Math.abs(item.perp) <= 1.45);

      // Merge contiguous intervals (gap <= 0.78m bridges structural pillars without bridging alleys/entrances >= 0.85m).
      const runs: (typeof proj)[] = [];
      let cur: typeof proj = [];
      let curMaxU = -Infinity;
      for (const item of proj) {
        if (!cur.length || item.u0 <= curMaxU + 0.78) {
          cur.push(item);
          curMaxU = Math.max(curMaxU, item.u1);
        } else {
          runs.push(cur);
          cur = [item];
          curMaxU = item.u1;
        }
      }
      if (cur.length) runs.push(cur);

      const boundedRuns: (typeof proj)[] = [];
      for (const run of runs) {
        const minU = run[0].u0;
        const maxU = Math.max(...run.map((r) => r.u1));
        if (maxU - minU <= 18) {
          boundedRuns.push(run);
          continue;
        }
        let seg: typeof proj = [];
        let segStart = run[0].u0;
        for (const item of run) {
          if (seg.length && item.u1 - segStart > 18) {
            boundedRuns.push(seg);
            seg = [item];
            segStart = item.u0;
          } else {
            seg.push(item);
          }
        }
        if (seg.length) boundedRuns.push(seg);
      }

      for (const run of boundedRuns) {
        const u0 = run[0].u0;
        const u1 = Math.max(...run.map((r) => r.u1));
        if (u1 - u0 < 1.35 || u1 - u0 > 18) continue;

        const groundWalls = run.filter(
          (r) => !r.p.parapet && r.p.h >= 1.4 && Math.abs(r.p.y - grade(r.p.x, r.p.z)) <= 1.4,
        );
        const runOpenings = planeOpenings.filter((o) => o.u1 >= u0 - 0.25 && o.u0 <= u1 + 0.25);
        const groundOpenings = runOpenings.filter((o) => Math.abs(o.o.y - grade(o.o.x, o.o.z)) <= 1.4);

        if (!groundWalls.length && !groundOpenings.length) continue;

        const baseMinY = Math.min(
          ...groundWalls.map((r) => r.p.y),
          ...groundOpenings.map((o) => o.o.y),
        );

        let raised = false;
        let top = -Infinity;
        for (const r of run) {
          if (r.p.y < baseMinY - 1 || r.p.y > baseMinY + 16) continue;
          const panelTop = r.p.parapet ? r.p.y + r.p.h * 0.55 : r.p.y + r.p.h - 0.04;
          top = Math.max(top, panelTop);
          if (!r.p.parapet && r.p.h >= 1.4 && r.p.y > baseMinY + 1.25) {
            const supportedByWall = groundWalls.some(
              (g) => Math.abs(r.u - g.u) < (r.p.w + g.p.w) * 0.5 + 0.4,
            );
            const supportedByOpening = groundOpenings.some(
              (o) => Math.abs(r.u - o.u) < (r.p.w + o.o.w) * 0.5 + 0.4,
            );
            if (supportedByWall || supportedByOpening) raised = true;
          } else if (r.p.parapet && r.p.y > baseMinY + 1.4) {
            const supportedByWall = groundWalls.some(
              (g) => g.p.h >= 1.6 && Math.abs(r.u - g.u) < (r.p.w + g.p.w) * 0.5 + 0.4,
            );
            if (supportedByWall) raised = true;
          }
        }
        if (!raised || !Number.isFinite(top)) continue;

        const g0 = grade(rx + u0 * c, rz - u0 * s);
        const gMid = grade(rx + ((u0 + u1) / 2) * c, rz - ((u0 + u1) / 2) * s);
        const g1 = grade(rx + u1 * c, rz - u1 * s);
        const low = Math.min(g0, gMid, g1, baseMinY) - 0.65;

        let spans: Span[] = [{ u0, u1, low, top }];
        for (const op of runOpenings) {
          spans = subtractOpening(spans, op.u0 - 0.06, op.u1 + 0.06, op.o.y - 0.1, op.o.y + op.o.h + 0.06);
        }

        const baseD = fort ? 0.86 : 1.35;
        const recess = 0.24;
        for (const sp of spans) {
          const sw = sp.u1 - sp.u0;
          const sh = sp.top - sp.low;
          if (sw < 0.45 || sh < 0.55) continue;
          const hasOpaque = run.some(
            (r) =>
              !r.p.parapet &&
              r.u1 > sp.u0 + 0.1 &&
              r.u0 < sp.u1 - 0.1 &&
              r.p.y + r.p.h > sp.low + 0.1 &&
              r.p.y < sp.top - 0.1,
          );
          if (!hasOpaque) continue;
          const cand: Candidate = {
            x: 0,
            y: 0,
            z: 0,
            c,
            s,
            w: sw,
            h: sh,
            d: baseD,
            stone: fort,
            rx,
            rz,
            u0: sp.u0,
            u1: sp.u1,
            low: sp.low,
            top: sp.top,
            recess,
          };
          syncCandidate(cand);
          candidates.push(cand);
        }
      }
    }

    // Return-evidence Pass 1: Clamp opposed parallel backings inside the source envelope.
    for (let i = 0; i < candidates.length; i++) {
      const a = candidates[i];
      for (let j = i + 1; j < candidates.length; j++) {
        const b = candidates[j];
        const dot = a.c * b.c + a.s * b.s;
        if (dot > -0.965) continue;
        if (a.top <= b.low + 0.1 || b.top <= a.low + 0.1) continue;
        const dx = b.rx - a.rx;
        const dz = b.rz - a.rz;
        const sep = -(dx * a.s + dz * a.c);
        if (sep <= 0.45 || sep >= 3.6) continue;
        const bu = (b.x - a.rx) * a.c - (b.z - a.rz) * a.s;
        if (bu + b.w / 2 <= a.u0 + 0.05 || bu - b.w / 2 >= a.u1 - 0.05) continue;
        const maxEach = Math.max(0.28, (sep - a.recess - b.recess - 0.06) * 0.5);
        if (a.d > maxEach) {
          a.d = maxEach;
          syncCandidate(a);
        }
        if (b.d > maxEach) {
          b.d = maxEach;
          syncCandidate(b);
        }
      }
    }

    // Return-evidence Pass 2: Trim overlapping perpendicular L-corner backings cleanly.
    candidates.sort((a, b) => b.w * b.h * b.d - a.w * a.h * a.d);
    for (let i = 0; i < candidates.length; i++) {
      const primary = candidates[i];
      if (primary.w < 0.4) continue;
      for (let j = i + 1; j < candidates.length; j++) {
        const sec = candidates[j];
        if (sec.w < 0.4) continue;
        if (primary.top <= sec.low + 0.1 || sec.top <= primary.low + 0.1) continue;
        const absDot = Math.abs(primary.c * sec.c + primary.s * sec.s);
        if (absDot > 0.25) continue;
        const proj = projectCornersInto(primary, sec);
        if (proj.maxV <= -sec.d / 2 + 0.02 || proj.minV >= sec.d / 2 - 0.02) continue;
        if (proj.maxU <= -sec.w / 2 + 0.02 || proj.minU >= sec.w / 2 - 0.02) continue;
        const secMidU = (sec.u0 + sec.u1) / 2;
        const pMinU = secMidU + proj.minU;
        const pMaxU = secMidU + proj.maxU;
        if (pMinU <= sec.u0 + 0.05 && pMaxU < sec.u1 - 0.35) {
          sec.u0 = Math.max(sec.u0, pMaxU + 0.02);
          syncCandidate(sec);
        } else if (pMaxU >= sec.u1 - 0.05 && pMinU > sec.u0 + 0.35) {
          sec.u1 = Math.min(sec.u1, pMinU - 0.02);
          syncCandidate(sec);
        } else {
          const trimLeft = pMaxU - sec.u0;
          const trimRight = sec.u1 - pMinU;
          if (trimLeft <= trimRight && sec.u1 - (pMaxU + 0.02) >= 0.4) {
            sec.u0 = pMaxU + 0.02;
            syncCandidate(sec);
          } else if (pMinU - 0.02 - sec.u0 >= 0.4) {
            sec.u1 = pMinU - 0.02;
            syncCandidate(sec);
          }
        }
      }
    }

    // Same-source 3D opening protection.
    for (const cand of candidates) {
      if (cand.w < 0.4 || cand.h < 0.5) continue;
      let valid = true;
      for (const o of openings) {
        if (!clearOpening(cand, o)) {
          valid = false;
          break;
        }
      }
      if (valid && cand.w >= 0.4 && cand.h >= 0.5) allFallbackCandidates.push(cand);
    }
  }

  // Chunk-level portal protection (prevent adjacent-source backings from sealing any gate or arch)
  // and redundant hidden-volume culling against terrace cores and larger sibling backings.
  const kept: Backing[] = [];
  allFallbackCandidates.sort(
    (a, b) => b.w * b.h * b.d - a.w * a.h * a.d || a.x - b.x || a.z - b.z || a.y - b.y,
  );
  for (const cand of allFallbackCandidates) {
    let blocked = false;
    for (const o of chunkPortals) {
      if (Math.abs(o.x - cand.x) > cand.w * 0.5 + 3.5 || Math.abs(o.z - cand.z) > cand.w * 0.5 + 3.5) continue;
      if (!clearOpening(cand, o)) {
        blocked = true;
        break;
      }
    }
    if (blocked || cand.w < 0.4 || cand.h < 0.5) continue;
    for (const tb of terraceBoxes) {
      const tbLow = tb.y - tb.h / 2;
      const tbTop = tb.y + tb.h / 2;
      const yOverlap = Math.min(cand.top, tbTop) - Math.max(cand.low, tbLow);
      if (yOverlap < cand.h * 0.65) continue;
      const maxR = (cand.w + cand.d + tb.w + tb.d) * 0.6;
      if (Math.abs(cand.x - tb.x) > maxR || Math.abs(cand.z - tb.z) > maxR) continue;
      const proj = projectCornersInto(tb, cand);
      if (proj.maxV <= -cand.d / 2 + 0.04 || proj.minV >= cand.d / 2 - 0.04) continue;
      if (proj.maxU <= -cand.w / 2 + 0.04 || proj.minU >= cand.w / 2 - 0.04) continue;
      const candMidU = (cand.u0 + cand.u1) / 2;
      const pMinU = candMidU + proj.minU;
      const pMaxU = candMidU + proj.maxU;
      if (
        proj.minU <= -cand.w * 0.35 &&
        proj.maxU >= cand.w * 0.35 &&
        proj.minV <= -cand.d / 2 + 0.06 &&
        proj.maxV < cand.d / 2 - 0.3
      ) {
        const newD = cand.d / 2 - proj.maxV - 0.02;
        if (newD >= 0.3 && newD < cand.d - 0.02) {
          cand.d = newD;
          syncCandidate(cand);
        }
      } else if (pMinU <= cand.u0 + 0.08 && pMaxU < cand.u1 - 0.4) {
        cand.u0 = Math.max(cand.u0, pMaxU + 0.02);
        syncCandidate(cand);
      } else if (pMaxU >= cand.u1 - 0.08 && pMinU > cand.u0 + 0.4) {
        cand.u1 = Math.min(cand.u1, pMinU - 0.02);
        syncCandidate(cand);
      }
    }
    if (cand.w < 0.4 || cand.h < 0.5) continue;
    const box: Backing = {
      x: cand.x,
      y: cand.y,
      z: cand.z,
      c: cand.c,
      s: cand.s,
      w: cand.w,
      h: cand.h,
      d: cand.d,
      stone: cand.stone,
    };
    if (terraceBoxes.some((tb) => isMostlyContained(box, tb))) continue;
    if (kept.some((kb) => isMostlyContained(box, kb))) continue;
    kept.push(box);
  }
  out.push(...kept);

  return out;
}
