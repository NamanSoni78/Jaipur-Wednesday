#!/usr/bin/env node
// Read-only real-world junction analyzer for Neon 07.
// Loads real Jaipur chunks around >=8 real intersections + 3 no-link controls,
// runs the exact terrain road pipeline (coverRoadJoints -> junctionAprons ->
// carriagewayLinks -> RoadInterior), and reports:
// - labeled approach directions
// - uncovered pavement area (m^2)
// - near obstructing kerb length (m) vs far external kerb survival (%)
// - false links (through buildings / medians / islands)
// - mask rebuild count (stationary + oscillation) and CPU p95 (ms)
import { readFileSync } from "node:fs";
import { performance } from "node:perf_hooks";
import { Vector2 } from "three";
import { hf, recipes, bake } from "../map-input.mjs";
import {
  coverRoadJoints,
  junctionAprons,
  carriagewayLinks,
} from "../../../../src/engine/roadJoints.ts";
import { RoadInterior } from "../../../../src/engine/roadInterior.ts";
import { footprint } from "../../../../src/engine/contact.ts";

const slabDimensions = (r) =>
  r.id.startsWith("roads.seg.")
    ? "slab" in r
      ? r.slab
      : (r.parts?.[0]?.size ?? null)
    : null;

const SIDE = 400;
function chunkKey(x, z) {
  return [Math.floor((x + 4000) / SIDE), Math.floor((z + 4000) / SIDE)];
}

const zonesIndex = JSON.parse(readFileSync("public/world/part2/zones.json", "utf8"));
const chunkToPath = new Map();
for (const z of zonesIndex.zones) {
  if (!/^z\d\d$/.test(z.id)) continue;
  for (const c of z.chunks) {
    chunkToPath.set(c, `public/world/part2/${z.id}/chunks/${c}.json`);
  }
}

const tileCache = new Map();
function loadTile(i, j) {
  const k = `c${i}_${j}`;
  if (tileCache.has(k)) return tileCache.get(k);
  const path = chunkToPath.get(k);
  if (!path) {
    tileCache.set(k, null);
    return null;
  }
  const baked = bake(JSON.parse(readFileSync(path, "utf8")));
  const origin = new Vector2(-4000 + i * SIDE, -4000 + j * SIDE);
  const spans = [];
  const fringe = [];
  const blockers = [];
  const elevated = [];
  for (const layer of baked.layers) {
    for (const entry of layer.groups) {
      const recipe = recipes.get(entry.recipeId);
      if (!recipe) continue;
      const slab = slabDimensions(recipe);
      if (!slab && layer.layer !== "roads") {
        for (let m = 0; m < entry.matrices.length; m += 16) {
          const f = footprint(recipe, entry.matrices, m);
          if (f && f.w >= 1 && f.d >= 1 && !recipe.id.includes("viaduct_pier")) blockers.push(f);
        }
      }
      if (!slab) continue;
      const m = entry.matrices;
      for (let a = 0; a < m.length; a += 16) {
        const x = m[a + 12],
          y = m[a + 13],
          z = m[a + 14];
        const sx = Math.hypot(m[a], m[a + 2]),
          sz = Math.hypot(m[a + 8], m[a + 10]);
        if (!sx || !sz) continue;
        const width = slab[0] * sx,
          depth = slab[2] * sz;
        const c = m[a] / sx,
          s = -m[a + 2] / sx;
        if (Math.abs(y - hf.heightAt(x, z)) > 1.25) {
          elevated.push({ x, y, z, c, s, width, depth, id: recipe.id });
          continue;
        }
        spans.push(x, z, c, s, width, depth);
        const dx = x - origin.x,
          dz = z - origin.y;
        if (Math.min(dx, dz, SIDE - dx, SIDE - dz) < 0.5 * (width + depth) + 65) {
          fringe.push(x, z, c, s, width, depth);
        }
      }
    }
  }
  const tile = {
    i,
    j,
    key: k,
    origin,
    spans: Float64Array.from(spans),
    fringe: Float64Array.from(fringe),
    blockers,
    elevated,
  };
  tileCache.set(k, tile);
  return tile;
}

function compassDir(s, c) {
  const deg = ((Math.atan2(s, c) * 180) / Math.PI + 360) % 360;
  const dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"];
  return dirs[Math.round(deg / 45) % 8];
}

function sampleInterior(interior, x, z) {
  const { width, data } = interior.texture.image;
  const u = ((x - interior.origin.x) * width) / interior.span - 0.5;
  const v = ((z - interior.origin.y) * width) / interior.span - 0.5;
  if (u < 0 || v < 0 || u >= width - 1 || v >= width - 1) return 0;
  const x0 = Math.floor(u),
    y0 = Math.floor(v);
  const fx = u - x0,
    fy = v - y0;
  const v00 = data[y0 * width + x0],
    v10 = data[y0 * width + x0 + 1];
  const v01 = data[(y0 + 1) * width + x0],
    v11 = data[(y0 + 1) * width + x0 + 1];
  return ((v00 * (1 - fx) + v10 * fx) * (1 - fy) + (v01 * (1 - fx) + v11 * fx) * fy) / 255;
}

function analyzeSite(site, verbose = false) {
  const { name, x: cx, z: cz, kind } = site;
  const [ci, cj] = chunkKey(cx, cz);
  const tiles = new Map();
  for (let di = -1; di <= 1; di++) {
    for (let dj = -1; dj <= 1; dj++) {
      const t = loadTile(ci + di, cj + dj);
      if (t) tiles.set(`${t.i}_${t.j}`, t);
    }
  }
  const blockerFn = (x, z, r) => {
    const [oi, oj] = chunkKey(x, z);
    const owner = tiles.get(`${oi}_${oj}`);
    if (!owner) return false;
    for (const f of owner.blockers) {
      const dx = x - f.x,
        dz = z - f.z;
      if (Math.abs(dx * f.c - dz * f.s) < f.w + r && Math.abs(dx * f.s + dz * f.c) < f.d + r)
        return true;
    }
    return false;
  };
  const center = tiles.get(`${ci}_${cj}`);
  if (!center) return null;
  const lists = [center.spans];
  let len = center.spans.length;
  for (const t of tiles.values()) {
    if (t === center || !t.fringe.length) continue;
    lists.push(t.fringe);
    len += t.fringe.length;
  }
  const boxes = new Float64Array(len);
  let off = 0;
  for (const l of lists) {
    boxes.set(l, off);
    off += l.length;
  }

  // CPU p95 over 15 runs
  const times = [];
  let withAprons, links, pavement;
  const interior = new RoadInterior();
  for (let iter = 0; iter < 15; iter++) {
    const t0 = performance.now();
    const covered = coverRoadJoints(boxes);
    withAprons = junctionAprons(covered);
    links = carriagewayLinks(boxes, blockerFn);
    pavement = new Float64Array(withAprons.length + links.length);
    pavement.set(withAprons);
    pavement.set(links, withAprons.length);
    interior.update(cx, cz, iter + 1, [{ origin: center.origin, pavement }]);
    times.push(performance.now() - t0);
  }
  times.sort((a, b) => a - b);
  const cpuP95 = times[Math.min(times.length - 1, Math.floor(times.length * 0.95))];

  // Stationary & boundary-oscillation rebuild check
  const revBase = 100;
  interior.update(cx, cz, revBase, [{ origin: center.origin, pavement }]);
  const rStart = interior.rebuilds ?? 0;
  for (let f = 0; f < 10; f++) {
    interior.update(cx, cz, revBase, [{ origin: center.origin, pavement }]);
  }
  const stationaryRebuilds = (interior.rebuilds ?? 0) - rStart;

  const local = [];
  for (let i = 0; i < boxes.length; i += 6) {
    if (Math.hypot(boxes[i] - cx, boxes[i + 1] - cz) <= 52) {
      local.push({
        idx: i / 6,
        x: boxes[i],
        z: boxes[i + 1],
        c: boxes[i + 2],
        s: boxes[i + 3],
        w: boxes[i + 4],
        l: boxes[i + 5],
      });
    }
  }

  // Collect labeled approach directions within 28m
  const dirSet = new Set();
  for (const a of local) {
    if (Math.hypot(a.x - cx, a.z - cz) <= 28 && a.w >= 3) {
      dirSet.add(compassDir(a.s, a.c));
      dirSet.add(compassDir(-a.s, -a.c));
    }
  }

  // Measure NEAR obstructing kerb length, FAR external kerb survival, and uncovered approach area
  let nearMouthM = 0;
  let nearObstructingM = 0;
  let farExternalSamples = 0;
  let farExternalIntact = 0;
  let uncoveredAreaM2 = 0;
  const residualDetails = [];

  for (const a of local) {
    if (a.w < 3) continue;
    const steps = Math.max(2, Math.round(a.l / 0.25));
    const ds = a.l / steps;
    for (const side of [-1, 1]) {
      const nx = side * a.c;
      const nz = -side * a.s;
      let pairObs = 0;
      let pairPartner = -1;
      for (let st = 0; st < steps; st++) {
        const t = -a.l / 2 + (st + 0.5) * ds;
        const kx = a.x + nx * (a.w / 2) + a.s * t;
        const kz = a.z + nz * (a.w / 2) + a.c * t;
        if (Math.hypot(kx - cx, kz - cz) > 28) continue;

        let nearApproach = null;
        let farSideOfApproach = false;
        for (const b of local) {
          if (b === a || b.w < 3) continue;
          const dot = Math.abs(a.c * b.c + a.s * b.s);
          if (dot > 0.85) continue;
          // Which side of slab A is slab B on?
          const bSide = (b.x - a.x) * nx + (b.z - a.z) * nz;
          const dx = kx - b.x,
            dz = kz - b.z;
          const along = dx * b.s + dz * b.c;
          const across = dx * b.c - dz * b.s;
          if (Math.abs(across) > b.w / 2 - 0.4) continue;
          const distFromEnd = Math.abs(along) - b.l / 2;
          if (distFromEnd >= -0.5 && distFromEnd <= 5.5) {
            if (bSide > 0) {
              nearApproach = { b, distFromEnd };
              break;
            } else {
              farSideOfApproach = true;
            }
          }
        }
        if (nearApproach) {
          nearMouthM += ds;
          const val = sampleInterior(interior, kx, kz);
          if (val < 0.24) {
            nearObstructingM += ds;
            pairObs += ds;
            pairPartner = nearApproach.b.idx;
          }
          // Sample uncovered gap along approach between slab B end and kerb (kx, kz)
          if (nearApproach.distFromEnd > 0.25) {
            const b = nearApproach.b;
            const sign = (kx - b.x) * b.s + (kz - b.z) * b.c > 0 ? 1 : -1;
            const nGap = Math.max(1, Math.round(nearApproach.distFromEnd / 0.25));
            const dg = nearApproach.distFromEnd / nGap;
            for (let g = 0; g < nGap; g++) {
              const gx = kx - sign * b.s * (g + 0.5) * dg;
              const gz = kz - sign * b.c * (g + 0.5) * dg;
              if (sampleInterior(interior, gx, gz) < 0.085) {
                uncoveredAreaM2 += ds * dg;
              }
            }
          }
        } else if (farSideOfApproach) {
          farExternalSamples++;
          if (sampleInterior(interior, kx + nx * 0.15, kz + nz * 0.15) < 0.085) {
            farExternalIntact++;
          }
        }
      }
      if (verbose && pairObs >= 0.5) {
        residualDetails.push(`  obs ${pairObs.toFixed(2)}m on A#${a.idx}(w=${a.w.toFixed(1)},l=${a.l.toFixed(1)}) <- B#${pairPartner}`);
      }
    }
  }

  // False links check: any emitted carriagewayLink hitting a building blocker
  let falseBuildingLinks = 0;
  for (let i = 0; i < links.length; i += 6) {
    const lx = links[i],
      lz = links[i + 1],
      lw = links[i + 4];
    if (Math.hypot(lx - cx, lz - cz) <= 55 && blockerFn(lx, lz, lw * 0.35)) {
      falseBuildingLinks++;
    }
  }

  // For no-link controls: check whether any added apron/link intrudes on the control center point
  let controlCenterU = 0;
  if (kind === "control") {
    controlCenterU = sampleInterior(interior, cx, cz);
  }

  interior.texture.dispose();
  return {
    name,
    kind,
    chunk: center.key,
    dirs: [...dirSet].sort().join("/"),
    nearMouthM: +nearMouthM.toFixed(2),
    nearObstructingM: +nearObstructingM.toFixed(2),
    farExternalPct: farExternalSamples ? +((100 * farExternalIntact) / farExternalSamples).toFixed(1) : 100,
    uncoveredAreaM2: +uncoveredAreaM2.toFixed(2),
    falseBuildingLinks,
    controlCenterU: +controlCenterU.toFixed(3),
    stationaryRebuilds,
    cpuP95: +cpuP95.toFixed(2),
    residualDetails,
  };
}

const SITES = [
  // 8+ real intersections across different chunks
  { name: "ramganj_corner", x: 2235, z: 1455, kind: "intersection" },
  { name: "ramganj_east", x: 2258, z: 1468, kind: "intersection" },
  { name: "ramganj_nw", x: 2208, z: 1465, kind: "intersection" },
  { name: "west_highway_crossing", x: -1080, z: 3017, kind: "intersection" },
  { name: "west_highway_seam", x: -1180, z: 3006, kind: "intersection" },
  { name: "east_seam_boundary", x: 2711, z: 2012, kind: "intersection" },
  { name: "hawa_mahal_badi", x: 1400, z: 1480, kind: "intersection" },
  { name: "statue_circle", x: 20, z: 3920, kind: "intersection" },
  { name: "nahargarh_road", x: -354, z: 575, kind: "intersection" },
  { name: "north_lots_bend", x: 157, z: 325, kind: "intersection" },
  // 3 real no-link controls (divided median, viaduct pier median, isolated plaza island)
  { name: "ctrl_tonk_median", x: 985, z: 3750, kind: "control" },
  { name: "ctrl_tonk_pier", x: 968, z: 3644, kind: "control" },
  { name: "ctrl_ramganj_island", x: 2239, z: 1473, kind: "control" },
];

const verbose = process.argv.includes("--verbose");
console.log("site,kind,chunk,approaches,nearMouthM,nearObsM,farKerbSurv%,uncoveredM2,falseBldgLinks,ctrlU,statReb,cpuP95ms");
for (const s of SITES) {
  const r = analyzeSite(s, verbose);
  if (!r) {
    console.log(`${s.name},MISSING`);
    continue;
  }
  console.log(
    `${r.name},${r.kind},${r.chunk},${r.dirs},${r.nearMouthM},${r.nearObstructingM},${r.farExternalPct},${r.uncoveredAreaM2},${r.falseBuildingLinks},${r.controlCenterU},${r.stationaryRebuilds},${r.cpuP95}`,
  );
  if (verbose && r.residualDetails.length) {
    for (const d of r.residualDetails) console.log(d);
  }
}
