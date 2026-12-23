// Benchmark Try A (bounded group translations + physical penalties + fine refinement)
// vs Try B (connected-cluster joint solver + 1-hop movable neighbor coordination)
// against the exact original overlap-audit.mjs scorer.
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import assert from "node:assert/strict";
import { hf, recipes, bake } from "../map-input.mjs";
import { alignFrontages, penetration } from "../../../../src/game/objects/frontage.ts";
import { carriagewayLinks } from "../../../../src/engine/roadJoints.ts";
import { fitTerraces } from "../../../../src/game/objects/terraces.ts";
import { centre, applyLayout } from "../../../../src/game/objects/lotLayout.ts";

const world = "public/world/part2/";
const ground = (x, z) => hf.groundMeshHeightAt(x, z);
const round = (n) => Math.round(n * 10000) / 10000;
const panel = /^(walls_gates\.(wall|pillar)|theme\.wall|interior_arch\.wall)\./;
const house = /\.(bldg|building|shophouse|house|bazaar|residential|housing|villa|office|apartment)\./;

function lot(chunk, a, zone) {
  const parts = a.members.map(({ group: g, k }) => ({ g, k }));
  const core = chunk.terraces?.get(a.source);
  const blocks = [];
  const doors = [];
  let solid = false,
    panels = 0;
  for (const { g, k } of parts) {
    const r = recipes.get(g.recipeId),
      m = g.matrices;
    if (!r.bbox) continue;
    if (g.recipeId.startsWith("doors.")) {
      const sx = Math.hypot(m[k], m[k + 2]);
      doors.push({
        x: m[k + 12],
        y: m[k + 13],
        z: m[k + 14],
        c: m[k] / sx,
        s: -m[k + 2] / sx,
        h: r.bbox[1] * m[k + 5],
      });
    }
    if (panel.test(r.id)) panels++;
    else if (house.test(r.id) || r.tags?.includes("building")) solid = true;
    else continue;
    const sx = Math.hypot(m[k], m[k + 2]);
    blocks.push({
      x: m[k + 12],
      z: m[k + 14],
      w: (sx * r.bbox[0]) / 2,
      d: (Math.hypot(m[k + 8], m[k + 10]) * r.bbox[2]) / 2,
      c: m[k] / sx,
      s: -m[k + 2] / sx,
    });
  }
  if (!solid && !core && panels < 2) {
    if (!a.fixed || a.w < 1 || a.d < 1) return;
    const flatPaving = parts.length > 0 && parts.every(({ g }) => {
      const r = recipes.get(g.recipeId);
      return r?.bbox && r.bbox[1] <= 0.35 && /plaza|paving/i.test(g.recipeId);
    });
    if (flatPaving) return;
    return { x: a.x, z: a.z, w: a.w, d: a.d, c: a.c, s: a.s, fixed: true, obstacle: true };
  }
  if (core) for (const b of core) blocks.push({ ...b, w: b.w / 2, d: b.d / 2 });
  const { c, s } = core?.[0] ?? a;
  let left = Infinity,
    right = -Infinity,
    back = Infinity,
    front = -Infinity;
  for (const b of blocks) {
    const du = b.x * c - b.z * s,
      dv = b.x * s + b.z * c;
    const cosine = Math.abs(c * b.c + s * b.s),
      sine = Math.abs(c * b.s - s * b.c);
    const u = cosine * b.w + sine * b.d,
      v = sine * b.w + cosine * b.d;
    left = Math.min(left, du - u);
    right = Math.max(right, du + u);
    back = Math.min(back, dv - v);
    front = Math.max(front, dv + v);
  }
  const u = (left + right) / 2,
    v = (back + front) / 2,
    origin = centre(parts);
  const w = (right - left) / 2,
    d = (front - back) / 2;
  const x = u * c + v * s,
    z = v * c - u * s;
  const ordinaryKit =
    core &&
    a.source > 0 &&
    parts.length <= 80 &&
    parts.every(
      ({ g }) =>
        /^(walls_gates\.(wall|pillar)|doors|theme\.roof|rooftop)\./.test(g.recipeId) &&
        !recipes.get(g.recipeId).tags?.includes("landmark"),
    );
  const fixed =
    (a.fixed && !ordinaryKit) ||
    Math.max(w, d) > 14 ||
    Math.min(w, d) < 0.6 ||
    (!ordinaryKit && Math.abs(a.y - ground(x, z)) > 1.8);
  // Standalone thin non-protected wall strip (fixed only due to min(w,d)<0.6)
  const thinWallStrip =
    fixed &&
    a.source > 0 &&
    Math.max(w, d) <= 14 &&
    Math.min(w, d) < 0.6 &&
    Math.abs(a.y - ground(x, z)) <= 1.8 &&
    parts.every(({ g }) => panel.test(g.recipeId) && !recipes.get(g.recipeId).tags?.includes("landmark"));
  return {
    x,
    z,
    c,
    s,
    w,
    d,
    origin,
    doors,
    hasCore: Boolean(core),
    name: parts.map((p) => p.g.recipeId).sort()[0],
    source: a.source,
    count: parts.length,
    chunk: chunk.key,
    zone,
    fixed,
    thinWallStrip,
    key: chunk.key + ":" + a.source,
  };
}

function load(layout, reverseOrder = false) {
  const houses = [],
    obstacles = [];
  let applied = 0;
  let zones = readdirSync(world)
    .filter((z) => /^z\d\d$/.test(z))
    .sort();
  if (reverseOrder) zones = zones.reverse();
  for (const zone of zones) {
    const dir = world + zone + "/chunks/";
    let files = readdirSync(dir)
      .filter((f) => /^c\d+_\d+\.json$/.test(f))
      .sort();
    if (reverseOrder) files = files.reverse();
    for (const f of files) {
      const chunk = bake(JSON.parse(readFileSync(dir + f)));
      let sites;
      alignFrontages(chunk, recipes, ground, carriagewayLinks, (all, roads) => {
        sites = all;
        for (let i = 0; i < roads.length; i += 6)
          obstacles.push({
            x: roads[i],
            z: roads[i + 1],
            c: roads[i + 2],
            s: roads[i + 3],
            w: roads[i + 4] / 2,
            d: roads[i + 5] / 2,
            obstacle: true,
          });
      });
      fitTerraces(chunk, recipes, ground);
      if (layout) applied += applyLayout(chunk, recipes, ground, layout);
      for (const site of sites) {
        const b = lot(chunk, site, zone);
        if (b) (b.obstacle ? obstacles : houses).push(b);
      }
    }
  }
  if (layout) assert.equal(applied, Object.values(layout).flat().length);
  return { houses, obstacles };
}

function index(items) {
  const grid = new Map();
  function bins(a, margin, visit) {
    const rx = Math.abs(a.w * a.c) + Math.abs(a.d * a.s) + margin;
    const rz = Math.abs(a.w * a.s) + Math.abs(a.d * a.c) + margin;
    for (let x = Math.floor((a.x - rx) / 16); x <= Math.floor((a.x + rx) / 16); x++)
      for (let z = Math.floor((a.z - rz) / 16); z <= Math.floor((a.z + rz) / 16); z++) visit(x * 1024 + z);
  }
  for (const b of items)
    bins(b, 0, (k) => {
      if (!grid.has(k)) grid.set(k, []);
      grid.get(k).push(b);
    });
  return (a, margin) => {
    const near = new Set();
    bins(a, margin, (k) => {
      for (const b of grid.get(k) ?? []) if (b !== a) near.add(b);
    });
    return [...near];
  };
}

function measure({ houses, obstacles }) {
  const near = index([...houses, ...obstacles]),
    pairs = new Map();
  for (const a of houses)
    for (const b of near(a, 0)) {
      if (!b.obstacle && a.key >= b.key) continue;
      const hit = penetration(a, b, 0);
      if (!hit) continue;
      const id = a.key + "/" + (b.key ?? [b.x, b.z, b.w, b.d, b.c, b.s].join(","));
      pairs.set(id, { a, b, depth: hit.depth });
    }
  return pairs;
}

function physicalPenalty(a, dx, dz, scale, hits) {
  const start = a.start;
  const o = a.origin;
  const pdx = round(dx + (start.x - o.x) * (1 - scale));
  const pdz = round(dz + (start.z - o.z) * (1 - scale));
  const dy = ground(o.x + pdx, o.z + pdz) - ground(o.x, o.z);
  if (Math.abs(dy) > 0.72) return Infinity;
  let pen = 0;
  // Downhill corner unsupported wall check
  const cx = start.x + dx,
    cz = start.z + dz,
    w = start.w * scale,
    d = start.d * scale;
  const gCenter = ground(cx, cz);
  for (const su of [-1, 1]) {
    for (const sv of [-1, 1]) {
      const px = cx + start.c * (su * w) + start.s * (sv * d);
      const pz = cz - start.s * (su * w) + start.c * (sv * d);
      const drop = gCenter - ground(px, pz);
      if (drop > 1.4) pen += (drop - 1.4) * 0.25;
    }
  }
  // Door sill & entrance clearance check
  const shiftX = dx + (start.x - o.x) * (1 - scale);
  const shiftZ = dz + (start.z - o.z) * (1 - scale);
  for (const dr of a.doors) {
    const nx = o.x + shiftX + (dr.x - o.x) * scale;
    const nz = o.z + shiftZ + (dr.z - o.z) * scale;
    const sillDelta = Math.abs(ground(nx, nz) - 0.04 - (dr.y + dy));
    if (sillDelta > 0.42) pen += (sillDelta - 0.42) * 0.6;
    // Entrance clearance box 0.65m in front of door
    const ex = nx + dr.s * 0.65,
      ez = nz + dr.c * 0.65;
    const ebox = { x: ex, z: ez, w: 0.45, d: 0.45, c: dr.c, s: dr.s };
    for (const { b } of hits) {
      if (b.obstacle) continue;
      const eh = penetration(ebox, b, 0);
      if (eh && eh.depth > 0.15) pen += eh.depth * 0.18;
    }
  }
  return pen;
}

function solveTryA({ houses, obstacles }) {
  // Sort deterministically by key for load-order independence
  const sorted = [...houses].sort((a, b) => (a.key < b.key ? -1 : a.key > b.key ? 1 : 0));
  const near = index([...sorted, ...obstacles]);
  const active = sorted.filter((a) => {
    const conf = near(a, 0.12).filter((b) => !b.obstacle && penetration(a, b, 0.12));
    if (!conf.length) return false;
    if (!a.fixed) return true;
    // Allow translation-only for standalone thin wall strips crossing a tile seam
    if (a.thinWallStrip && conf.some((b) => b.chunk !== a.chunk)) return true;
    return false;
  });
  for (const a of active) {
    a.start = { ...a };
    a.neighbours = near(a, 15);
  }
  for (let pass = 0; pass < 5; pass++) {
    const order = pass % 2 ? [...active].reverse() : active;
    for (const a of order) {
      const start = a.start;
      const hits = a.neighbours.map((b) => ({ b, hit: penetration(a, b, b.obstacle ? 0.25 : 0.12) }));
      const conflicts = hits.filter(({ b, hit }) => hit && !b.obstacle);
      if (!conflicts.length) continue;
      const maxR = pass === 0 ? 3 : pass === 1 ? 6 : 9.0;
      const scales = a.thinWallStrip ? [1] : pass < 2 ? [1] : [1, 0.94, 0.88, 0.82];
      let best = Infinity,
        choice;
      function trial(dx, dz, scale) {
        const distance = Math.hypot(dx, dz);
        if (distance > maxR) return;
        const dyStart = Math.abs(ground(start.x + dx, start.z + dz) - ground(start.x, start.z));
        if (dyStart > 0.58) return;
        let score = distance * 0.021 + (distance > 6 ? (distance - 6) * 0.06 : 0) + (1 - scale) * 0.96;
        if (score >= best) return;
        const option = {
          x: start.x + dx,
          z: start.z + dz,
          w: start.w * scale,
          d: start.d * scale,
          c: start.c,
          s: start.s,
        };
        for (const { b, hit } of hits) {
          const next = penetration(option, b, b.obstacle ? 0.25 : 0.12);
          if (!next) continue;
          if (!hit || next.depth > hit.depth + 0.00001) return;
          if (!b.obstacle) score += 0.25 + next.depth + next.depth * next.depth * 0.2;
          if (score >= best) return;
        }
        const phys = physicalPenalty(a, dx, dz, scale, hits);
        if (!Number.isFinite(phys)) return;
        score += phys;
        if (score < best) {
          best = score;
          choice = { ...option, scale };
        }
      }
      const x = a.x - start.x,
        z = a.z - start.z;
      trial(x, z, a.scale ?? 1);
      for (const scale of scales) {
        for (const { hit } of conflicts) {
          const len = hit.depth + 0.02;
          for (const f of [1.25, 1, 0.75, 0.5, 0.25]) trial(x + hit.nx * len * f, z + hit.nz * len * f, scale);
        }
        const steps = pass < 2 ? 16 : 32;
        for (let i = 0; i < steps; i++) {
          const angle = (2 * Math.PI * i) / steps;
          const ca = Math.cos(angle),
            sa = Math.sin(angle);
          for (let r = 0; r <= maxR; r += 0.375) {
            if (r * 0.021 + (1 - scale) * 0.96 >= best) break;
            trial(ca * r, sa * r, scale);
          }
        }
      }
      // Fine local refinement around best choice
      if (choice) {
        for (const step of [0.18, 0.06, 0.02]) {
          const bx = choice.x - start.x,
            bz = choice.z - start.z,
            bs = choice.scale;
          for (let ix = -1; ix <= 1; ix++)
            for (let iz = -1; iz <= 1; iz++) {
              if (!ix && !iz) continue;
              trial(bx + ix * step, bz + iz * step, bs);
            }
        }
        Object.assign(a, choice);
      }
    }
  }
  return buildPlan(active);
}

function solveTryB({ houses, obstacles }) {
  const sorted = [...houses].sort((a, b) => (a.key < b.key ? -1 : a.key > b.key ? 1 : 0));
  const near = index([...sorted, ...obstacles]);
  // Phase 1: run Try A on initially active lots
  const activeSet = new Set();
  for (const a of sorted) {
    const conf = near(a, 0.12).filter((b) => !b.obstacle && penetration(a, b, 0.12));
    if (!conf.length) continue;
    if (!a.fixed || (a.thinWallStrip && conf.some((b) => b.chunk !== a.chunk))) {
      activeSet.add(a);
    }
  }
  const active = [...activeSet];
  for (const a of active) {
    a.start = { ...a };
    a.neighbours = near(a, 15);
  }

  function optimizeOne(a, maxR, scales, stepsOverride = 0) {
    const start = a.start;
    const hits = a.neighbours.map((b) => ({ b, hit: penetration(a, b, b.obstacle ? 0.25 : 0.12) }));
    const conflicts = hits.filter(({ b, hit }) => hit && !b.obstacle);
    if (!conflicts.length) return false;
    let best = Infinity,
      choice;
    function trial(dx, dz, scale) {
      const distance = Math.hypot(dx, dz);
      if (distance > maxR) return;
      if (Math.abs(ground(start.x + dx, start.z + dz) - ground(start.x, start.z)) > 0.58) return;
      let score = distance * 0.021 + (distance > 6 ? (distance - 6) * 0.06 : 0) + (1 - scale) * 0.96;
      if (score >= best) return;
      const option = {
        x: start.x + dx,
        z: start.z + dz,
        w: start.w * scale,
        d: start.d * scale,
        c: start.c,
        s: start.s,
      };
      for (const { b, hit } of hits) {
        const next = penetration(option, b, b.obstacle ? 0.25 : 0.12);
        if (!next) continue;
        if (!hit || next.depth > hit.depth + 0.00001) return;
        if (!b.obstacle) score += 0.25 + next.depth + next.depth * next.depth * 0.2;
        if (score >= best) return;
      }
      const phys = physicalPenalty(a, dx, dz, scale, hits);
      if (!Number.isFinite(phys)) return;
      score += phys;
      if (score < best) {
        best = score;
        choice = { ...option, scale };
      }
    }
    const x = a.x - start.x,
      z = a.z - start.z;
    trial(x, z, a.scale ?? 1);
    for (const scale of scales) {
      for (const { hit } of conflicts) {
        const len = hit.depth + 0.02;
        for (const f of [1.25, 1, 0.75, 0.5, 0.25]) trial(x + hit.nx * len * f, z + hit.nz * len * f, scale);
      }
      const steps = stepsOverride || (maxR <= 3 ? 16 : 32);
      for (let i = 0; i < steps; i++) {
        const angle = (2 * Math.PI * i) / steps;
        const ca = Math.cos(angle),
          sa = Math.sin(angle);
        for (let r = 0; r <= maxR; r += 0.375) {
          if (r * 0.021 + (1 - scale) * 0.96 >= best) break;
          trial(ca * r, sa * r, scale);
        }
      }
    }
    if (choice) {
      for (const step of [0.18, 0.06, 0.02]) {
        const bx = choice.x - start.x,
          bz = choice.z - start.z,
          bs = choice.scale;
        for (let ix = -1; ix <= 1; ix++)
          for (let iz = -1; iz <= 1; iz++) {
            if (!ix && !iz) continue;
            trial(bx + ix * step, bz + iz * step, bs);
          }
      }
      const changed = Math.hypot(choice.x - a.x, choice.z - a.z) > 0.001 || (choice.scale ?? 1) !== (a.scale ?? 1);
      Object.assign(a, choice);
      return changed;
    }
    return false;
  }

  for (let pass = 0; pass < 5; pass++) {
    const order = pass % 2 ? [...active].reverse() : active;
    for (const a of order) {
      const maxR = pass === 0 ? 3 : pass === 1 ? 6 : 9.0;
      const scales = a.thinWallStrip ? [1] : pass < 2 ? [1] : [1, 0.94, 0.88, 0.82];
      optimizeOne(a, maxR, scales, pass < 2 ? 16 : 32);
    }
  }

  // Phase 2: Connected-cluster joint solver + 1-hop movable neighbor coordination
  // Find all still-conflicting active lots
  function currentConflicts(a) {
    return a.neighbours
      .map((b) => ({ b, hit: penetration(a, b, 0) }))
      .filter(({ b, hit }) => !b.obstacle && hit && hit.depth > 0.001);
  }

  function ensureActive(c) {
    if (!activeSet.has(c)) {
      c.start = { ...c };
      c.neighbours = near(c, 15);
      activeSet.add(c);
      active.push(c);
    }
  }

  function validMoveForBlocker(c, dx, dz, scale, ignoreSet) {
    const start = c.start;
    const dist = Math.hypot(dx, dz);
    if (dist > 9.0) return null;
    if (Math.abs(ground(start.x + dx, start.z + dz) - ground(start.x, start.z)) > 0.55) return null;
    const opt = {
      x: start.x + dx,
      z: start.z + dz,
      w: start.w * scale,
      d: start.d * scale,
      c: start.c,
      s: start.s,
    };
    for (const b of c.neighbours) {
      if (ignoreSet.has(b)) continue;
      const prev = penetration(c, b, b.obstacle ? 0.25 : 0.12);
      const next = penetration(opt, b, b.obstacle ? 0.25 : 0.12);
      if (next && (!prev || next.depth > prev.depth + 0.00001)) return null;
    }
    const phys = physicalPenalty(c, dx, dz, scale, []);
    if (!Number.isFinite(phys)) return null;
    return { ...opt, scale };
  }

  for (let roundIdx = 0; roundIdx < 4; roundIdx++) {
    let anyImproved = false;
    const stuck = active.filter((a) => currentConflicts(a).length > 0);
    for (const a of stuck) {
      const confs = currentConflicts(a);
      if (!confs.length) continue;
      const depthBefore = confs.reduce((s, x) => s + x.hit.depth, 0);

      // 2a. Simultaneous push-apart for movable-movable pairs
      for (const { b, hit } of confs) {
        if (b.fixed) continue;
        ensureActive(b);
        const len = hit.depth + 0.15;
        for (const [fa, fb] of [
          [0.5, -0.5],
          [0.7, -0.3],
          [0.3, -0.7],
          [0.85, -0.15],
          [0.15, -0.85],
        ]) {
          for (const scA of [a.scale ?? 1, 0.88, 0.82]) {
            for (const scB of [b.scale ?? 1, 0.88, 0.82]) {
              const candA = validMoveForBlocker(
                a,
                a.x - a.start.x + hit.nx * len * fa,
                a.z - a.start.z + hit.nz * len * fa,
                scA,
                new Set([b]),
              );
              const candB = validMoveForBlocker(
                b,
                b.x - b.start.x + hit.nx * len * fb,
                b.z - b.start.z + hit.nz * len * fb,
                scB,
                new Set([a]),
              );
              if (!candA || !candB) continue;
              const abHit = penetration(candA, candB, 0.12);
              if (abHit && abHit.depth >= hit.depth - 0.01) continue;
              Object.assign(a, candA);
              Object.assign(b, candB);
              anyImproved = true;
              break;
            }
            if (currentConflicts(a).reduce((s, x) => s + x.hit.depth, 0) < depthBefore - 0.01) break;
          }
          if (currentConflicts(a).reduce((s, x) => s + x.hit.depth, 0) < depthBefore - 0.01) break;
        }
      }

      // 2b. 1-hop movable neighbor coordination: find nearby movable neighbor C blocking a's escape
      const stillConfs = currentConflicts(a);
      if (!stillConfs.length) continue;
      const blockers = a.neighbours.filter(
        (c) => !c.obstacle && !c.fixed && c !== a && Math.hypot(c.x - a.x, c.z - a.z) < 14,
      );
      for (const c of blockers) {
        ensureActive(c);
        const savedC = { x: c.x, z: c.z, w: c.w, d: c.d, scale: c.scale ?? 1 };
        const savedA = { x: a.x, z: a.z, w: a.w, d: a.d, scale: a.scale ?? 1 };
        const beforeA = currentConflicts(a).reduce((s, x) => s + x.hit.depth, 0);
        // Try shifting C away from A in 12 directions, up to 3.5m
        const dirX = c.x - a.x,
          dirZ = c.z - a.z;
        const baseAng = Math.atan2(dirZ, dirX);
        let bestJoint = null;
        for (const dAng of [0, 0.35, -0.35, 0.7, -0.7, 1.1, -1.1, 1.57, -1.57]) {
          const ang = baseAng + dAng;
          for (const r of [1.0, 2.0, 3.0, 4.0]) {
            const candC = validMoveForBlocker(
              c,
              savedC.x - c.start.x + Math.cos(ang) * r,
              savedC.z - c.start.z + Math.sin(ang) * r,
              savedC.scale,
              new Set([a]),
            );
            if (!candC) continue;
            Object.assign(c, candC);
            Object.assign(a, savedA);
            optimizeOne(a, 9.0, a.thinWallStrip ? [1] : [1, 0.94, 0.88, 0.82]);
            // Verify C has no new overlap with A either!
            const caHit = penetration(a, c, 0.12);
            const afterA = currentConflicts(a).reduce((s, x) => s + x.hit.depth, 0);
            if (!caHit && afterA < beforeA - 0.02) {
              const cost = afterA * 10 + r * 0.05;
              if (!bestJoint || cost < bestJoint.cost) {
                bestJoint = {
                  cost,
                  candC,
                  candA: { x: a.x, z: a.z, w: a.w, d: a.d, scale: a.scale ?? 1 },
                };
              }
            }
            Object.assign(c, savedC);
            Object.assign(a, savedA);
          }
        }
        if (bestJoint) {
          Object.assign(c, bestJoint.candC);
          Object.assign(a, bestJoint.candA);
          anyImproved = true;
          if (currentConflicts(a).length === 0) break;
        }
      }
    }
    if (!anyImproved) break;
  }

  return buildPlan(active);
}

function buildPlan(active) {
  const plan = {};
  const sortedActive = [...active].sort((a, b) => (a.key < b.key ? -1 : a.key > b.key ? 1 : 0));
  for (const a of sortedActive) {
    const { origin: o, start } = a,
      scale = a.scale ?? 1;
    const dx = round(a.x - start.x + (start.x - o.x) * (1 - scale)),
      dz = round(a.z - start.z + (start.z - o.z) * (1 - scale));
    if (!dx && !dz && scale === 1) continue;
    (plan[a.chunk] ??= []).push([a.source, a.count, round(o.x), round(o.z), dx, dz, scale]);
  }
  return plan;
}

function evaluate(name, solveFn, reverseTest = false) {
  const t0 = Date.now();
  const base = load(null, false);
  const before = measure(base);
  const plan = solveFn(base);
  const after = measure(load(plan, false));
  const locked = new Set(base.houses.filter((a) => a.fixed).map((a) => a.key));
  const stats = (pairs) => {
    const rr = [...pairs.values()].filter((r) => !r.b.obstacle && r.depth > 0.001);
    return {
      overlaps: rr.length,
      deep: rr.filter((r) => r.depth > 0.32).length,
      seams: rr.filter((r) => r.a.chunk !== r.b.chunk).length,
      fixed: rr.filter((r) => locked.has(r.a.key) && locked.has(r.b.key)).length,
      depth: round(rr.reduce((s, r) => s + r.depth, 0)),
    };
  };
  const worse = [...after].filter(([key, r]) => r.depth > (before.get(key)?.depth ?? 0) + 0.002);
  const res = {
    name,
    ms: Date.now() - t0,
    adjusted: Object.values(plan).flat().length,
    scaled: Object.values(plan)
      .flat()
      .filter((r) => r[6] < 1).length,
    before: stats(before),
    after: stats(after),
    worse: worse.length,
  };
  console.log(JSON.stringify(res));
  if (worse.length) {
    console.log("  WORSE:", worse.slice(0, 5).map(([k, r]) => [k, round(r.depth), round(before.get(k)?.depth ?? 0)]));
  }
  if (reverseTest) {
    const baseRev = load(null, true);
    const planRev = solveFn(baseRev);
    const eq = JSON.stringify(plan) === JSON.stringify(planRev);
    console.log(`  Reverse-order byte identical: ${eq}`);
  }
  const rem = [...after.values()]
    .filter((r) => !r.b.obstacle && r.depth > 0.001)
    .sort((x, y) => y.depth - x.depth);
  console.log(`  Remaining (${rem.length}), seams (${rem.filter((r) => r.a.chunk !== r.b.chunk).length}):`);
  for (const r of rem.filter((x) => !locked.has(x.a.key) || !locked.has(x.b.key) || x.a.chunk !== x.b.chunk)) {
    console.log(
      `    ${r.a.zone}/${r.a.key}(fix=${locked.has(r.a.key)}) vs ${r.b.zone}/${r.b.key}(fix=${locked.has(r.b.key)}) depth=${round(r.depth)} seam=${r.a.chunk !== r.b.chunk}`,
    );
  }
  return { res, plan };
}

console.log("=== Running Solver Benchmark ===");
// evaluate("TryA_bounded_physical", solveTryA, true);
evaluate("TryB_cluster_joint", solveTryB, true);
