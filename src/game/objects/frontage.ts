import type { BakedChunkResult, BakedRecipeGroup } from "./part2Worker";
import type { RenderRecipe } from "./packedCity";

type Member = { group: BakedRecipeGroup; k: number };
export type Box = { x: number; z: number; c: number; s: number; w: number; d: number };
export type Site = Box & { members: Member[]; source: number; y: number; fixed: boolean };
const wall = /^(walls_gates\.wall\.|theme\.wall\.|heritage\.haveli\.|interior_arch\.wall\.)/;
const building = /\.(bldg|building|shophouse|house|bazaar|residential|housing|shop|villa|office|apartment)\./;
const protectedSite =
  /landmark|temple|mosque|palace|monument|fort\.|ghat|bridge|ruin|railway|gatehouse|tomb|shrine|plaza|pavilion/;
const cell = (x: number, z: number) => Math.floor(x / 16) * 1024 + Math.floor(z / 16);
const extent = (b: Box, x: number, z: number) =>
  Math.abs(b.c * x - b.s * z) * b.w + Math.abs(b.s * x + b.c * z) * b.d;

// Minimum translation along a separating axis. Work in the actual local
// frames, so a rotated shop doesn't acquire an oversized axis-aligned lot.
export function penetration(a: Box, b: Box, pad: number) {
  let depth = Infinity,
    nx = 0,
    nz = 0;
  for (const basis of [a, b])
    for (let side = 0; side < 2; side++) {
      const x = side ? basis.s : basis.c,
        z = side ? basis.c : -basis.s;
      const signed = (a.x - b.x) * x + (a.z - b.z) * z;
      const gap = extent(a, x, z) + extent(b, x, z) + pad - Math.abs(signed);
      if (gap <= 0) return;
      if (gap < depth) {
        depth = gap;
        nx = signed < 0 ? -x : x;
        nz = signed < 0 ? -z : z;
      }
    }
  return { depth, nx, nz };
}

function footprint(m: Float32Array, k: number, width: number, depth: number): Box {
  const scale = Math.hypot(m[k], m[k + 2]) || 1;
  return {
    x: m[k + 12],
    z: m[k + 14],
    c: m[k] / scale,
    s: -m[k + 2] / scale,
    w: width * scale * 0.5,
    d: depth * Math.hypot(m[k + 8], m[k + 10]) * 0.5,
  };
}

// Run once on newly decoded, privately owned buffers, before lights,
// contacts, masonry, bounds and LOD selection consume their transforms.
export function alignFrontages(
  chunk: BakedChunkResult,
  recipes: ReadonlyMap<string, RenderRecipe>,
  ground: (x: number, z: number) => number,
  connect: (spans: Float64Array) => number[],
  inspect?: (sites: Site[], roads: number[]) => void,
) {
  const spans: number[] = [];
  const groups = new Map<number, Member[]>(),
    grid = new Map<number, Box[]>(),
    sites: Site[] = [];
  const stats = {
    sites: 0,
    moved: 0,
    grounded: 0,
    roadConflicts: 0,
    roadResolved: 0,
    buildingConflicts: 0,
    buildingResolved: 0,
  };
  function index(b: Box) {
    const rx = extent(b, 1, 0) + 2,
      rz = extent(b, 0, 1) + 2;
    for (let i = Math.floor((b.x - rx) / 16); i <= Math.floor((b.x + rx) / 16); i++)
      for (let j = Math.floor((b.z - rz) / 16); j <= Math.floor((b.z + rz) / 16); j++) {
        const key = i * 1024 + j;
        if (!grid.has(key)) grid.set(key, []);
        grid.get(key)!.push(b);
      }
  }
  let anonymous = -1;
  for (const layer of chunk.layers)
    for (const group of layer.groups) {
      const r = recipes.get(group.recipeId);
      if (!r) continue;
      const slab = group.recipeId.startsWith("roads.seg.") ? ("slab" in r ? r.slab : r.parts[0]?.size) : null;
      for (let i = 0; i < group.count; i++) {
        const k = i * 16,
          m = group.matrices,
          id = group.sources?.[i] ?? 0;
        if (slab) {
          const b = footprint(m, k, slab[0], slab[2]);
          if (Math.abs(ground(b.x, b.z) - m[k + 13]) < 1.25) {
            index(b);
            spans.push(b.x, b.z, b.c, b.s, 2 * b.w, 2 * b.d);
          }
          continue;
        }
        if (id >= 0x80000000) continue;
        if (!id) {
          if (building.test(r.id) || protectedSite.test(r.id) || r.tags?.includes("building"))
            groups.set(anonymous--, [{ group, k }]);
          continue;
        }
        if (!groups.has(id)) groups.set(id, []);
        groups.get(id)!.push({ group, k });
      }
    }
  const links = connect(Float64Array.from(spans));
  for (let i = 0; i < links.length; i += 6)
    index({
      x: links[i],
      z: links[i + 1],
      c: links[i + 2],
      s: links[i + 3],
      w: links[i + 4] / 2,
      d: links[i + 5] / 2,
    });
  for (const [source, members] of groups) {
    let basis: Box | undefined,
      y = Infinity,
      fixed = source < 0;
    const boxes: Box[] = [];
    for (const { group, k } of members) {
      const r = recipes.get(group.recipeId)!;
      if (protectedSite.test(r.id) || r.tags?.includes("landmark")) fixed = true;
      if (
        !r.bbox ||
        !(wall.test(r.id) || building.test(r.id) || r.tags?.includes("building") || protectedSite.test(r.id))
      )
        continue;
      const b = footprint(group.matrices, k, r.bbox[0], r.bbox[2]);
      if (!basis || basis.w * basis.d < b.w * b.d) basis = b;
      boxes.push(b);
      y = Math.min(y, group.matrices[k + 13]);
    }
    if (!basis) continue;
    const { c, s } = basis;
    let left = Infinity,
      right = -Infinity,
      front = -Infinity,
      back = Infinity;
    for (const b of boxes) {
      const u = b.x * c - b.z * s,
        v = b.x * s + b.z * c,
        w = extent(b, c, -s),
        d = extent(b, s, c);
      left = Math.min(left, u - w);
      right = Math.max(right, u + w);
      front = Math.max(front, v + d);
      back = Math.min(back, v - d);
    }
    const u = (left + right) / 2,
      v = (front + back) / 2;
    const site: Site = {
      source,
      members,
      x: u * c + v * s,
      z: v * c - u * s,
      c,
      s,
      w: (right - left) * 0.5,
      d: (front - back) * 0.5,
      y,
      fixed,
    };
    if (Math.min(site.w, site.d) < 0.65 || Math.max(site.w, site.d) > 14 || members.length > 80)
      site.fixed = true;
    sites.push(site);
    index(site);
  }
  const match = /^c(\d+)_(\d+)$/.exec(chunk.key);
  if (!match) return stats;
  const cx = +match[1] * 400 - 3800,
    cz = +match[2] * 400 - 3800;
  const moved = new Set<BakedRecipeGroup>();
  for (const a of sites.sort((a, b) => a.source - b.source)) {
    stats.sites++;
    if (a.fixed) continue;
    const level = ground(a.x, a.z);
    if (Math.abs(level - a.y) > 0.75) continue;
    const near = new Set<Box>(),
      radius = Math.ceil((Math.hypot(a.w, a.d) + 2) / 16);
    const key = cell(a.x, a.z);
    for (let i = -radius; i <= radius; i++)
      for (let j = -radius; j <= radius; j++) {
        const list = grid.get(key + i * 1024 + j);
        if (list) for (const b of list) if (a !== b) near.add(b);
      }
    // Footprint boxes include projecting eaves. Allow shallow overlap there,
    // retain clearance to the pavement, and never push a neighbour in turn.
    const pad = (b: Box) => ("members" in b ? -0.32 : 0.32);
    const conflicts = new Map<Box, number>();
    const candidates = [{ x: 0, z: 0 }];
    let road = false,
      building = false;
    for (const b of near) {
      const hit = penetration(a, b, pad(b));
      if (!hit) continue;
      if ("members" in b) building = true;
      else road = true;
      conflicts.set(b, hit.depth);
      if (hit.depth <= 1.97)
        candidates.push({ x: hit.nx * (hit.depth + 0.02), z: hit.nz * (hit.depth + 0.02) });
    }
    stats.roadConflicts += Number(road);
    stats.buildingConflicts += Number(building);
    let dx = 0,
      dz = 0,
      best = Infinity,
      roadsLeft = road,
      buildingsLeft = building;
    for (const step of candidates) {
      const trial = { ...a, x: a.x + step.x, z: a.z + step.z };
      const distance = Math.hypot(step.x, step.z);
      if (
        distance &&
        (Math.abs(trial.x - cx) + extent(a, 1, 0) > 199.5 ||
          Math.abs(trial.z - cz) + extent(a, 0, 1) > 199.5 ||
          Math.abs(ground(trial.x, trial.z) - level) > 0.42)
      )
        continue;
      let cost = distance * 0.04,
        rb = false,
        bb = false;
      for (const b of near) {
        const hit = penetration(trial, b, pad(b));
        if (!hit) continue;
        if (hit.depth > (conflicts.get(b) ?? 0) + 0.0001) {
          cost = Infinity;
          break;
        }
        if ("members" in b) bb = true;
        else rb = true;
        cost += hit.depth * ("members" in b ? 1 : 3);
      }
      if (cost < best) {
        best = cost;
        dx = step.x;
        dz = step.z;
        roadsLeft = rb;
        buildingsLeft = bb;
      }
    }
    stats.roadResolved += Number(road && !roadsLeft);
    stats.buildingResolved += Number(building && !buildingsLeft);
    const shift = ground(a.x + dx, a.z + dz) - level;
    // Retain hand-authored split levels. For a single solid shell seat the
    // origin just below the rendered mesh, within a bounded grade correction.
    const adjustment = membersGroundable(a) ? Math.max(-0.34, Math.min(0.34, level - a.y - 0.045)) : 0;
    const dy = shift + (Math.abs(adjustment) > 0.06 ? adjustment : 0);
    if (!dx && !dz && !dy) continue;
    stats.moved += Number(!!(dx || dz));
    stats.grounded += Number(Math.abs(adjustment) > 0.06);
    a.x += dx;
    a.z += dz;
    for (const { group, k } of a.members) {
      const m = group.matrices;
      m[k + 12] += dx;
      m[k + 13] += dy;
      m[k + 14] += dz;
      moved.add(group);
    }
  }
  for (const layer of chunk.layers) {
    if (layer.groups.some((g) => moved.has(g))) layer.sphere[3] += 2.25;
    for (const g of layer.groups) if (moved.delete(g) && g.reach !== undefined) g.reach += 2.25;
  }
  if (inspect) inspect(sites, spans.concat(links));
  return stats;
}
function membersGroundable(a: Site) {
  return a.members.length === 1 && building.test(a.members[0].group.recipeId);
}
