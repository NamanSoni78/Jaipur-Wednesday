// Compile a sparse, load-order independent fit for close neighbouring houses.
// Re-run with --write after changes to the world. Default mode verifies the
// committed offsets against the decoded geometry and every adjacent chunk.
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
import { hf, recipes, bake } from "./map-input.mjs";
import { alignFrontages, penetration } from "../../../src/game/objects/frontage.ts";
import { carriagewayLinks } from "../../../src/engine/roadJoints.ts";
import { fitTerraces } from "../../../src/game/objects/terraces.ts";
import { centre, applyLayout } from "../../../src/game/objects/lotLayout.ts";
import { parallelLanes } from "../../../src/game/objects/parallelLanes.ts";
import { markedRoads } from "../../../src/engine/markedRoads.ts";
import { compileProfiles } from "./street-profiles.mjs";
import { ordinaryBuilding, setback, yieldSpace } from "./setbacks.mjs";
const world = "public/world/part2/";
const target = "src/game/objects/lotFit.json";
const ground = (x, z) => hf.groundMeshHeightAt(x, z);
const round = (n) => Math.round(n * 10000) / 10000;
const panel = /^(walls_gates\.(wall|pillar)|theme\.wall|interior_arch\.wall)\./;
const house = /\.(bldg|building|shophouse|house|bazaar|residential|housing|villa|office|apartment)\./;
function lot(chunk, a, zone) {
  const parts = a.members.map(({ group: g, k }) => ({ g, k }));
  const core = chunk.terraces?.get(a.source);
  const blocks = [];
  let solid = false,
    panels = 0;
  for (const { g, k } of parts) {
    const r = recipes.get(g.recipeId),
      m = g.matrices;
    if (!r.bbox) continue;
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
  // Judge the finished footprint. A single remaining wall can be too
  // thin before terrace fitting. A fitted core has actual depth, and
  // the door style alone does not make a home a protected temple.
  const ordinaryKit = core && a.source > 0 && parts.length <= 80 &&
    parts.every(({ g }) => /^(walls_gates\.(wall|pillar)|doors|theme\.roof|rooftop)\./.test(g.recipeId)
      && !recipes.get(g.recipeId).tags?.includes("landmark"));
  const fixed = (a.fixed && !ordinaryKit) || Math.max(w, d) > 14 ||
    Math.min(w, d) < 0.6 || (!ordinaryKit && Math.abs(a.y - ground(x, z)) > 1.8);
  return {
    x,
    z,
    c,
    s,
    w,
    d,
    origin,
    name: parts.map((p) => p.g.recipeId).sort()[0],
    source: a.source,
    count: parts.length,
    chunk: chunk.key,
    zone,
    fixed,
    key: chunk.key + ":" + a.source,
  };
}
function load(layout, visit) {
  const houses = [],
    obstacles = [];
  let chunks = 0,
    applied = 0;
  for (const zone of readdirSync(world)
    .filter((z) => /^z\d\d$/.test(z))
    .sort()) {
    const dir = world + zone + "/chunks/";
    for (const f of readdirSync(dir)
      .filter((f) => /^c\d+_\d+\.json$/.test(f))
      .sort()) {
      chunks++;
      const source = JSON.parse(readFileSync(dir + f));
      const chunk = bake(source);
      // Match the loader's feeder-road alignment before measuring lots.
      for (const layer of chunk.layers) {
        layer.totalInstances = 0;
        for (const g of layer.groups) {
          g.colors = new Float32Array(g.count * 3);
          layer.totalInstances += g.count;
        }
      }
      parallelLanes(chunk, recipes, ground);
      const marked = markedRoads(chunk, ground);
      for (const { axis, length } of marked?.spans ?? [])
        obstacles.push({ ...axis, w: 3.75, d: length / 2, road: true, obstacle: true });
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
            road: true,
          });
      });
      fitTerraces(chunk, recipes, ground);
      if (layout) applied += applyLayout(chunk, recipes, ground, layout);
      for (const site of sites) {
        const b = lot(chunk, site, zone);
        if (b) (b.obstacle ? obstacles : houses).push(b);
      }
      visit?.(chunk, zone, source);
    }
  }
  assert.equal(chunks, 400);
  if (layout) assert.equal(applied, Object.values(layout).flat().length);
  return { houses, obstacles };
}
export { index as lotIndex };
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
function solve({ houses, obstacles }) {
  const near = index([...houses, ...obstacles]);
  const active = houses.filter(
    (a) => !a.fixed && near(a, 0.12).some((b) => !b.obstacle && penetration(a, b, 0.12)),
  );
  for (const a of active) {
    a.start = { ...a };
    a.neighbours = near(a, 13);
  }
  // Try a shared displacement first. Only tighten horizontal dimensions
  // on a later sweep if translation alone failed. Never change storey height.
  for (let pass = 0; pass < 4; pass++)
    for (const a of pass % 2 ? [...active].reverse() : active) {
      const start = a.start;
      const hits = a.neighbours.map((b) => ({ b, hit: penetration(a, b, b.obstacle ? 0.25 : 0.12) }));
      const conflicts = hits.filter(({ b, hit }) => hit && !b.obstacle);
      if (!conflicts.length) continue;
      let best = Infinity,
        choice;
      function trial(dx, dz, scale) {
        const distance = Math.hypot(dx, dz);
        if (distance > 6 || Math.abs(ground(start.x + dx, start.z + dz) - ground(start.x, start.z)) > 0.58)
          return;
        let score = distance * 0.021 + (1 - scale) * 0.84;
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
        if (score < best) {
          best = score;
          choice = { ...option, scale };
        }
      }
      const x = a.x - start.x,
        z = a.z - start.z;
      trial(x, z, a.scale ?? 1);
      for (const scale of pass < 2 ? [1] : [1, 0.94, 0.88, 0.82]) {
        for (const { hit } of conflicts) {
          const len = hit.depth + 0.015;
          for (const f of [1, 0.75, 0.5, 0.25]) trial(x + hit.nx * len * f, z + hit.nz * len * f, scale);
        }
        // Diagonal exits are needed when several rotated neighbours meet.
        const steps = pass < 2 ? 12 : 24;
        for (let i = 0; i < steps; i++) {
          const angle = (2 * Math.PI * i) / steps;
          for (let r = 0; r <= (pass === 0 ? 3 : 6); r += 0.375) {
            if (r * 0.021 + (1 - scale) * 0.84 >= best) break;
            trial(Math.cos(angle) * r, Math.sin(angle) * r, scale);
          }
        }
      }
      if (choice) Object.assign(a, choice);
    }
  // A coarse radial sweep can miss a narrow opening between two lots.
  // Revisit only unresolved sites, keeping the size, road buffer, grade
  // and original six metre displacement limit. Do not trade one collision
  // for another or increase penetration into an existing obstacle.
  for (const a of active) {
    const clashes = a.neighbours.filter(
      (b) => !b.obstacle && penetration(a, b, 0),
    );
    if (!clashes.length) continue;
    const { start } = a;
    const floor = ground(start.x, start.z);
    const limits = a.neighbours.map((b) => {
      const pad = b.obstacle ? 0.25 : 0.04;
      return { b, pad, depth: penetration(a, b, pad)?.depth ?? 0 };
    });
    const candidate = { ...a };
    let best = Infinity,
      move;
    for (let i = -75; i <= 75; i++)
      for (let j = -75; j <= 75; j++) {
        if (i * i + j * j > 75 * 75) continue;
        candidate.x = start.x + i * 0.08;
        candidate.z = start.z + j * 0.08;
        const cost = (candidate.x - a.x) ** 2 + (candidate.z - a.z) ** 2;
        if (
          cost >= best ||
          Math.abs(ground(candidate.x, candidate.z) - floor) > 0.58
        )
          continue;
        if (
          limits.some(({ b, pad, depth }) => {
            const hit = penetration(candidate, b, pad);
            return hit && (!b.obstacle || hit.depth > depth);
          })
        )
          continue;
        move = { x: candidate.x, z: candidate.z };
        best = cost;
      }
    if (move) Object.assign(a, move);
  }
  // Tight rows sometimes have space only if two neighbours give way
  // together. Pre-filter each set of moves against all other obstacles,
  // then pick the closest pair that clears both lots in the same step.
  function exits(a, other) {
    const { start } = a,
      choices = [];
    const nearby = a.neighbours
      .filter((b) => b !== other)
      .map((b) => {
        const pad = b.obstacle ? 0.25 : 0.04;
        return { b, pad, limit: penetration(a, b, pad)?.depth ?? 0 };
      });
    const floor = ground(start.x, start.z);
    for (let i = -15; i <= 15; i++)
      for (let j = -15; j <= 15; j++) {
        const cost = i * i + j * j;
        if (cost > 225) continue;
        const x = a.x + i * 0.14,
          z = a.z + j * 0.14;
        if (
          Math.hypot(x - start.x, z - start.z) > 6 ||
          Math.abs(ground(x, z) - floor) > 0.58
        )
          continue;
        const option = { x, z, c: a.c, s: a.s, w: a.w, d: a.d, cost };
        if (
          nearby.some(({ b, pad, limit }) => {
            const hit = penetration(option, b, pad);
            return hit && (hit.depth > limit || !b.obstacle);
          })
        )
          continue;
        choices.push(option);
      }
    return choices.sort((a, b) => a.cost - b.cost);
  }
  for (const a of active) {
    if (!a.neighbours.some((b) => !b.obstacle && penetration(a, b, 0)))
      continue;
    let best = Infinity,
      move;
    for (const b of a.neighbours) {
      if (!b.start || !penetration(a, b, 2.2)) continue;
      const left = exits(a, b),
        right = exits(b, a);
      for (const p of left) {
        if (p.cost >= best) break;
        for (const q of right) {
          if (p.cost + q.cost >= best) break;
          if (penetration(p, q, 0.04)) continue;
          best = p.cost + q.cost;
          move = { p, q, b };
        }
      }
    }
    if (move) {
      a.x = move.p.x;
      a.z = move.p.z;
      move.b.x = move.q.x;
      move.b.z = move.q.z;
    }
  }
  // A commercial "plaza" can be a repeated building kit, separate from
  // a public square. Try a translation only for single-building kits
  // after ordinary houses have settled. Do not move multi-part sites.
  const settled = index([...houses, ...obstacles]);
  for (const a of houses) {
    if (a.count !== 1 || a.source <= 0) continue;
    const kiosk = !a.fixed && /\.kiosk_shop_1f\./.test(a.name);
    const plaza = a.fixed && /\.(bldg|comm)\.(market|highway|corner)_plaza_\d+f\./.test(a.name);
    if (!kiosk && !plaza) continue;
    const tags = recipes.get(a.name)?.tags ?? [];
    if (!tags.includes("building") || tags.some(t => /landmark|heritage|religious/.test(t))) continue;
    const nearby = settled(a, 13);
    // A kiosk can sit on a bus bay from the adjacent chunk even when
    // the in-chunk road fit was clean. Require a clear landing on all sides.
    if (!nearby.some(b => (kiosk ? b.road : !b.obstacle) && penetration(a,b,0))) continue;
    const limits = nearby.map(b => ({
      b, allowed: b.obstacle && !kiosk ? (penetration(a,b,.25)?.depth ?? 0) : 0
    }));
    const origin = a.start ?? a;
    const floor = ground(a.x,a.z);
    let best = Infinity, move;
    for (let i=-60;i<=60;i++) for (let j=-60;j<=60;j++) {
      const distance = Math.hypot(i,j)*.1;
      if(distance>(kiosk ? 3 : 6) || distance>=best) continue;
      const x=a.x+i*.1, z=a.z+j*.1;
      const dy = ground(x,z)-floor;
      if(Math.abs(dy)>.58 || Math.hypot(x-origin.x,z-origin.z)>6 ||
         Math.abs(ground(x,z)-ground(origin.x,origin.z))>.58) continue;
      const candidate={...a,x,z};
      if(limits.some(({b,allowed})=>(penetration(candidate,b,b.obstacle ? .25 : .12)?.depth??0)>allowed))continue;
      const cost=distance + Math.abs(dy);
      if(cost>=best) continue;
      best=cost;
      move={x,z};
    }
    if(move){
      if(!a.start) {
        a.start={...a};
        active.push(a);
      }
      Object.assign(a,move);
    }
  }
  // Resolve road-only conflicts the original house-to-house pass never
  // considered. Rebuild the grid after the plaza moves. The query margin
  // covers the entire possible displacement of both footprints.
  const ordinary = a => !a.obstacle && ordinaryBuilding(a, recipes.get(a.name));
  const relocate = (a, move) => {
    if (!a.start) {
      a.start = { ...a };
      active.push(a);
    }
    Object.assign(a, move);
  };
  // Prefer a full 32 cm verge. At tight corners accept a narrower but
  // positive 16 cm gap rather than rescale the architecture.
  for (const [tandem, margin] of [[false, .32], [true, .32], [true, .16]]) {
    const streets = index([...houses, ...obstacles]);
    for (const a of houses) {
      if (!ordinary(a)) continue;
      if (!streets(a, 0).some(b => b.road && penetration(a, b, 0))) continue;
      const move = setback(a, streets(a, 13), ground, 6, true, margin);
      if (move) relocate(a, move);
      else if (tandem) {
        const pair = yieldSpace(a, streets, ordinary, ground, margin);
        if (!pair) continue;
        relocate(a, pair.target);
        relocate(pair.b, pair.second);
      }
    }
  }
  // Last resort for oversized detached kiosks pinched between two
  // streets. Keep both axes proportional, the structure at least three
  // metres wide, the original storey height and the same street side.
  const tight = index([...houses, ...obstacles]);
  for (const a of houses) {
    if (!ordinary(a) || !/kiosk/.test(a.name) || (a.scale ?? 1) < 1) continue;
    if (!tight(a, 0).some(b => b.road && penetration(a, b, 0))) continue;
    const others = tight(a, 13);
    for (const scale of [.96, .92]) {
      const w = a.w * scale, d = a.d * scale;
      if (Math.min(w, d) < 1.5) break;
      const box = { ...a, w, d };
      const clear = others.every(b => !penetration(box, b, b.road ? .16 : b.obstacle ? .25 : .10));
      const move = clear ? { x: a.x, z: a.z } : setback(box, others, ground, 6, true, .16);
      if (!move) continue;
      relocate(a, { ...move, w, d, scale });
      break;
    }
  }
  const plan = {};
  for (const a of active) {
    const { origin: o, start } = a,
      scale = a.scale ?? 1;
    const dx = round(a.x - start.x + (start.x - o.x) * (1 - scale)),
      dz = round(a.z - start.z + (start.z - o.z) * (1 - scale));
    if (!dx && !dz && scale === 1) continue;
    (plan[a.chunk] ??= []).push([a.source, a.count, round(o.x), round(o.z), dx, dz, scale]);
  }
  return plan;
}
// Other map surveys must use the fitted, post-turn geometry here as well.
export function fittedLots(visit) {
  const {houses, obstacles} = load(JSON.parse(readFileSync(target)), visit);
  return index([...houses, ...obstacles.filter(b => !b.road)]);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) runAudit();
function runAudit() {
const baseline = load();
const before = measure(baseline);
const plan = solve(baseline);
// Keep the compiler output diffable, one tile per line.
const encoded =
  "{\n" +
  Object.entries(plan)
    .map(([key, v]) => "  " + JSON.stringify(key) + ": " + JSON.stringify(v))
    .join(",\n") +
  "\n}\n";
const fitted = load(plan);
const after = measure(fitted);
// Keep the input eligibility for both columns. A narrowed lot may cross
// the width threshold after fitting, but it was movable during the solve.
const locked = new Set(baseline.houses.filter((a) => a.fixed).map((a) => a.key));
const stats = (pairs) => {
  const rr = [...pairs.values()].filter((r) => !r.b.obstacle && r.depth > 0.001);
  return {
    roadSites: new Set([...pairs.values()].filter(r => r.b.road && r.depth > .001).map(r => r.a.key)).size,
    kioskRoadSites: new Set([...pairs.values()].filter(r => r.b.road &&
      r.a.name.includes(".kiosk_shop_1f.") && r.depth>.001).map(r=>r.a.key)).size,
    overlaps: rr.length,
    deep: rr.filter((r) => r.depth > 0.32).length,
    seams: rr.filter((r) => r.a.chunk !== r.b.chunk).length,
    fixed: rr.filter((r) => locked.has(r.a.key) && locked.has(r.b.key)).length,
    depth: round(rr.reduce((s, r) => s + r.depth, 0)),
  };
};
const worse = [...after].filter(([key, r]) => r.depth > (before.get(key)?.depth ?? 0) + 0.002);
const overview = {
  sites: baseline.houses.length,
  adjusted: Object.values(plan).flat().length,
  scaled: Object.values(plan)
    .flat()
    .filter((r) => r[6] < 1).length,
  before: stats(before),
  after: stats(after),
  worse: worse.length,
};
console.log(overview);
if (worse.length) console.log(worse.slice(0, 5).map(([k, r]) => [k, r.depth, before.get(k)?.depth]));
assert.equal(worse.length, 0);
compileProfiles(fitted, index, ground, process.argv.includes("--write"));
// Compare an earlier guarded layout using exactly the same street
// inventory. This is separate from the original no-layout regression.
const reference = process.argv.find(v => v.startsWith("--against="))?.slice(10);
if (reference) {
  const previous = load(JSON.parse(readFileSync(reference)));
  const old = measure(previous);
  const moved = {}, previousByKey = new Map(previous.houses.map(a => [a.key, a]));
  let longest = 0;
  for (const a of fitted.houses) {
    const p = previousByKey.get(a.key);
    const distance = Math.hypot(p.x - a.x, p.z - a.z);
    if (distance <= .001 && Math.abs(p.w - a.w) <= .001) continue;
    moved[a.zone] = (moved[a.zone] ?? 0) + 1;
    longest = Math.max(longest, distance);
  }
  const regressions = [...after].filter(([key, r]) => r.depth > (old.get(key)?.depth ?? 0) + .002);
  console.log({ reference, previous: stats(old), current: stats(after),
    regressions: regressions.length, moved, longest: round(longest) });
  assert.equal(regressions.length, 0);
}
const audit = ["zoneA,chunkA,sourceA,exampleA,zoneB,chunkB,sourceB,exampleB,beforeM,afterM,fixedA,fixedB"];
function describe(b) {
  return [b.zone, b.chunk, b.source > 0 ? "b" + (b.source - 1) : "anonymous" + b.source, b.name];
}
for (const [id, { a, b, depth }] of before) {
  if (b.obstacle || depth <= 0.001) continue;
  audit.push(
    [...describe(a), ...describe(b), round(depth), round(after.get(id)?.depth ?? 0), a.fixed, b.fixed].join(
      ",",
    ),
  );
}
const csv = audit.join("\n") + "\n";
assert.ok(overview.after.overlaps < overview.before.overlaps);
const report = JSON.stringify(overview, null, 2) + "\n";
if (process.argv.includes("--write")) {
  writeFileSync("fleet/part6/w7/overlap.csv", csv);
  writeFileSync(target, encoded);
  writeFileSync("fleet/part6/w7/overlap.json", report);
} else {
  assert.equal(readFileSync(target, "utf8"), encoded);
  assert.equal(readFileSync("fleet/part6/w7/overlap.csv", "utf8"), csv);
  assert.equal(readFileSync("fleet/part6/w7/overlap.json", "utf8"), report);
}
}
