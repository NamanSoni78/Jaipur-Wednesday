// Casebook analyzer for all 50 positive afterM rows from stock overlap-audit.
// Inspects exact member recipes, Y extents, fixed reasons, part-to-part 3D overlaps,
// nearby roads/buildings, and why each pair remained after stock lotFit.json.
import { readFileSync, readdirSync, mkdirSync, writeFileSync } from "node:fs";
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
const protectedSite =
  /landmark|temple|mosque|palace|monument|fort\.|ghat|bridge|ruin|railway|gatehouse|tomb|shrine|plaza|pavilion/;

// Parse stock overlap.csv to get the 50 positive afterM pairs
const csvLines = readFileSync("fleet/part6/w7/overlap.csv", "utf8").trim().split("\n");
const header = csvLines[0].split(",");
const targetPairs = [];
const neededChunks = new Set();
for (const line of csvLines.slice(1)) {
  const cols = line.split(",");
  const row = Object.fromEntries(header.map((h, i) => [h, cols[i]]));
  if (Number(row.afterM) > 0.001) {
    targetPairs.push(row);
    neededChunks.add(`${row.zoneA}/${row.chunkA}`);
    neededChunks.add(`${row.zoneB}/${row.chunkB}`);
  }
}
targetPairs.sort((a, b) => Number(b.afterM) - Number(a.afterM));

const stockPlan = JSON.parse(readFileSync("src/game/objects/lotFit.json", "utf8"));

function parseSource(s) {
  if (s.startsWith("b")) return Number(s.slice(1)) + 1;
  if (s.startsWith("anonymous")) return Number(s.slice("anonymous".length));
  return Number(s);
}

function inspectLot(chunk, a, zone) {
  const parts = a.members.map(({ group: g, k }) => ({ g, k }));
  const core = chunk.terraces?.get(a.source);
  const blocks = [];
  let solid = false,
    panels = 0;
  let minY = Infinity,
    maxY = -Infinity;
  const recipeCounts = {};
  const tags = new Set();
  const doors = [];
  const allBoxes3D = [];

  for (const { g, k } of parts) {
    const r = recipes.get(g.recipeId),
      m = g.matrices;
    recipeCounts[g.recipeId] = (recipeCounts[g.recipeId] ?? 0) + 1;
    for (const t of r?.tags ?? []) tags.add(t);
    if (!r?.bbox) continue;
    const sx = Math.hypot(m[k], m[k + 2]);
    const sy = m[k + 5];
    const sz = Math.hypot(m[k + 8], m[k + 10]);
    const y0 = m[k + 13];
    const y1 = y0 + r.bbox[1] * sy;
    minY = Math.min(minY, y0);
    maxY = Math.max(maxY, y1);
    const box3d = {
      recipeId: g.recipeId,
      x: m[k + 12],
      z: m[k + 14],
      w: (sx * r.bbox[0]) / 2,
      d: (sz * r.bbox[2]) / 2,
      c: m[k] / sx,
      s: -m[k + 2] / sx,
      y0,
      y1,
    };
    allBoxes3D.push(box3d);
    if (g.recipeId.startsWith("doors.")) {
      doors.push({ recipeId: g.recipeId, x: round(m[k + 12]), y: round(y0), z: round(m[k + 14]), grade: round(ground(m[k + 12], m[k + 14])) });
    }
    if (panel.test(r.id)) panels++;
    else if (house.test(r.id) || r.tags?.includes("building")) solid = true;
    else continue;
    blocks.push(box3d);
  }
  if (!solid && !core && panels < 2) return null;
  if (core) {
    for (const b of core) {
      blocks.push({ ...b, w: b.w / 2, d: b.d / 2, y0: b.y - b.h / 2, y1: b.y + b.h / 2, recipeId: `terrace.${b.finish}` });
      allBoxes3D.push({ ...b, w: b.w / 2, d: b.d / 2, y0: b.y - b.h / 2, y1: b.y + b.h / 2, recipeId: `terrace.${b.finish}` });
      minY = Math.min(minY, b.y - b.h / 2);
      maxY = Math.max(maxY, b.y + b.h / 2);
    }
  }
  const { c, s } = core?.[0] ?? a;
  let left = Infinity, right = -Infinity, back = Infinity, front = -Infinity;
  for (const b of blocks) {
    const du = b.x * c - b.z * s, dv = b.x * s + b.z * c;
    const cosine = Math.abs(c * b.c + s * b.s), sine = Math.abs(c * b.s - s * b.c);
    const u = cosine * b.w + sine * b.d, v = sine * b.w + cosine * b.d;
    left = Math.min(left, du - u); right = Math.max(right, du + u);
    back = Math.min(back, dv - v); front = Math.max(front, dv + v);
  }
  const u = (left + right) / 2, v = (back + front) / 2;
  const origin = centre(parts);
  const w = (right - left) / 2, d = (front - back) / 2;
  const x = u * c + v * s, z = v * c - u * s;
  const ordinaryKit = Boolean(
    core && a.source > 0 && parts.length <= 80 &&
    parts.every(({ g }) => /^(walls_gates\.(wall|pillar)|doors|theme\.roof|rooftop)\./.test(g.recipeId)
      && !recipes.get(g.recipeId).tags?.includes("landmark"))
  );
  const fixedReasons = [];
  if (a.source < 0) fixedReasons.push("anonymous_source");
  if (parts.length > 80) fixedReasons.push(`parts=${parts.length}>80`);
  for (const { g } of parts) {
    const r = recipes.get(g.recipeId);
    if (protectedSite.test(r.id)) fixedReasons.push(`protected:${r.id}`);
    if (r.tags?.includes("landmark")) fixedReasons.push(`landmark:${r.id}`);
  }
  if (Math.max(w, d) > 14) fixedReasons.push(`maxWD=${round(Math.max(w, d))}>14`);
  if (Math.min(w, d) < 0.6) fixedReasons.push(`minWD=${round(Math.min(w, d))}<0.6`);
  if (Math.max(a.w, a.d) > 14) fixedReasons.push(`siteMaxWD=${round(Math.max(a.w, a.d))}>14`);
  if (Math.min(a.w, a.d) < 0.65) fixedReasons.push(`siteMinWD=${round(Math.min(a.w, a.d))}<0.65`);
  if (!ordinaryKit && Math.abs(a.y - ground(x, z)) > 1.8) fixedReasons.push(`elevDiff=${round(a.y - ground(x, z))}`);
  const fixed = (a.fixed && !ordinaryKit) || Math.max(w, d) > 14 ||
    Math.min(w, d) < 0.6 || (!ordinaryKit && Math.abs(a.y - ground(x, z)) > 1.8);

  return {
    zone, chunk: chunk.key, source: a.source, key: `${chunk.key}:${a.source}`,
    x: round(x), z: round(z), w: round(w), d: round(d), c: round(c), s: round(s),
    yMin: round(minY), yMax: round(maxY), grade: round(ground(x, z)),
    count: parts.length, hasCore: Boolean(core), ordinaryKit, fixed,
    fixedReasons: [...new Set(fixedReasons)].slice(0, 6),
    recipes: recipeCounts, tags: [...tags], doors, blocks, allBoxes3D,
  };
}

// Load needed chunks BEFORE and AFTER stock lotFit.json
const chunkDataBefore = new Map();
const chunkDataAfter = new Map();
const chunkRoads = new Map();

for (const zc of [...neededChunks].sort()) {
  const [zone, ck] = zc.split("/");
  const raw = JSON.parse(readFileSync(`${world}${zone}/chunks/${ck}.json`, "utf8"));
  for (const [isAfter, map] of [[false, chunkDataBefore], [true, chunkDataAfter]]) {
    const chunk = bake(raw);
    let sites, roadsOut = [];
    alignFrontages(chunk, recipes, ground, carriagewayLinks, (all, roads) => {
      sites = all;
      for (let i = 0; i < roads.length; i += 6) {
        roadsOut.push({ x: roads[i], z: roads[i + 1], c: roads[i + 2], s: roads[i + 3], w: roads[i + 4] / 2, d: roads[i + 5] / 2 });
      }
    });
    fitTerraces(chunk, recipes, ground);
    if (isAfter) applyLayout(chunk, recipes, ground, stockPlan);
    const lots = new Map();
    for (const s of sites) {
      const info = inspectLot(chunk, s, zone);
      if (info) lots.set(info.source, info);
    }
    map.set(zc, lots);
    if (!isAfter) chunkRoads.set(zc, roadsOut);
  }
}

function partOverlap3D(lotA, lotB) {
  let maxDepth2D = 0, maxDepth3D = 0, pairs3D = 0, pairs2D = 0;
  let minVertGap = Infinity;
  let worstPair = null;
  for (const a of lotA.blocks) {
    for (const b of lotB.blocks) {
      const hit = penetration(a, b, 0);
      if (!hit) continue;
      pairs2D++;
      maxDepth2D = Math.max(maxDepth2D, hit.depth);
      const yOverlap = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0);
      if (yOverlap > 0.01) {
        pairs3D++;
        if (hit.depth > maxDepth3D) {
          maxDepth3D = hit.depth;
          worstPair = { a: a.recipeId, b: b.recipeId, depth: round(hit.depth), yOverlap: round(yOverlap), aY: [round(a.y0), round(a.y1)], bY: [round(b.y0), round(b.y1)] };
        }
      } else {
        minVertGap = Math.min(minVertGap, -yOverlap);
      }
    }
  }
  return { pairs2D, maxDepth2D: round(maxDepth2D), pairs3D, maxDepth3D: round(maxDepth3D), minVertGap: minVertGap === Infinity ? null : round(minVertGap), worstPair };
}

function classifyPair(row, a, b, p3d) {
  const aIsAnon = a.source < 0, bIsAnon = b.source < 0;
  const anon = aIsAnon ? a : bIsAnon ? b : null;
  const nonAnon = aIsAnon ? b : bIsAnon ? a : null;
  const anonRecipes = anon ? Object.keys(anon.recipes) : [];
  const aRecipes = Object.keys(a.recipes);
  const bRecipes = Object.keys(b.recipes);
  const hasHeritage = [...aRecipes, ...bRecipes].some((r) => /^heritage\./.test(r) || /temple|mosque|fort|palace/.test(r));

  if (anon && anonRecipes.every((r) => /^(stairs_balconies\.jharokhas|signage\.shop|lights\.post)\./.test(r))) {
    if (p3d.pairs3D === 0 && p3d.minVertGap !== null) return "stacked_attachment_no_3d_hit";
    return "untagged_attachment_as_anonymous_building";
  }
  if (hasHeritage) {
    if (p3d.pairs3D === 0) return "heritage_aabb_false_positive";
    return "heritage_compound_or_protected";
  }
  if (p3d.pairs2D === 0) return "obb_courtyard_false_positive";
  if (p3d.pairs3D === 0) return "stacked_floors_vertical_sep";
  if (Number(row.afterM) <= 0.15 && p3d.maxDepth3D <= 0.15) return "wall_sharing_shallow";
  if (row.chunkA !== row.chunkB) return "seam_true_penetration";
  return "true_occupied_volume";
}

const entries = [];
for (let i = 0; i < targetPairs.length; i++) {
  const row = targetPairs[i];
  const sA = parseSource(row.sourceA), sB = parseSource(row.sourceB);
  const zcA = `${row.zoneA}/${row.chunkA}`, zcB = `${row.zoneB}/${row.chunkB}`;
  const aBefore = chunkDataBefore.get(zcA)?.get(sA);
  const bBefore = chunkDataBefore.get(zcB)?.get(sB);
  const aAfter = chunkDataAfter.get(zcA)?.get(sA);
  const bAfter = chunkDataAfter.get(zcB)?.get(sB);
  const p3d = partOverlap3D(aAfter, bAfter);
  const planA = (stockPlan[row.chunkA] ?? []).find((r) => r[0] === sA) ?? null;
  const planB = (stockPlan[row.chunkB] ?? []).find((r) => r[0] === sB) ?? null;
  const category = classifyPair(row, aAfter, bAfter, p3d);

  // Check nearest road to A and B
  const nearestRoad = (lot, zc) => {
    let minD = Infinity;
    for (const rd of chunkRoads.get(zc) ?? []) {
      const hit = penetration(lot, rd, 3.0);
      if (hit) minD = Math.min(minD, 3.0 - hit.depth);
    }
    return minD === Infinity ? ">3m" : `${round(minD)}m`;
  };

  entries.push({
    rank: i + 1,
    seam: row.chunkA !== row.chunkB,
    beforeM: Number(row.beforeM),
    afterM: Number(row.afterM),
    category,
    part3D: p3d,
    sideA: {
      id: `${row.zoneA}/${row.chunkA}:${row.sourceA}`,
      fixed: row.fixedA === "true",
      fixedReasons: aBefore.fixedReasons,
      pos: [aAfter.x, aAfter.z],
      size: [round(aAfter.w * 2), round(aAfter.d * 2)],
      yRange: [aAfter.yMin, aAfter.yMax],
      grade: aAfter.grade,
      count: aAfter.count,
      hasCore: aAfter.hasCore,
      ordinaryKit: aAfter.ordinaryKit,
      stockMove: planA ? { dx: planA[4], dz: planA[5], scale: planA[6] } : null,
      roadClearance: nearestRoad(aAfter, zcA),
      topRecipes: Object.entries(aAfter.recipes).sort((x, y) => y[1] - x[1]).slice(0, 4),
    },
    sideB: {
      id: `${row.zoneB}/${row.chunkB}:${row.sourceB}`,
      fixed: row.fixedB === "true",
      fixedReasons: bBefore.fixedReasons,
      pos: [bAfter.x, bAfter.z],
      size: [round(bAfter.w * 2), round(bAfter.d * 2)],
      yRange: [bAfter.yMin, bAfter.yMax],
      grade: bAfter.grade,
      count: bAfter.count,
      hasCore: bAfter.hasCore,
      ordinaryKit: bAfter.ordinaryKit,
      stockMove: planB ? { dx: planB[4], dz: planB[5], scale: planB[6] } : null,
      roadClearance: nearestRoad(bAfter, zcB),
      topRecipes: Object.entries(bAfter.recipes).sort((x, y) => y[1] - x[1]).slice(0, 4),
    },
  });
}

mkdirSync("research/qa/part6-w7/n01-lots", { recursive: true });
writeFileSync("research/qa/part6-w7/n01-lots/casebook.json", JSON.stringify(entries, null, 2) + "\n");

// Print summary by category
const byCat = {};
for (const e of entries) {
  byCat[e.category] = (byCat[e.category] ?? 0) + 1;
}
console.log("=== CASEBOOK SUMMARY (50 positive afterM pairs) ===");
console.table(byCat);

console.log("\n=== TOP 20 & ALL NON-ATTACHMENT CASES ===");
for (const e of entries) {
  if (e.rank <= 20 || e.seam || !e.category.includes("attachment")) {
    console.log(
      `#${String(e.rank).padStart(2)} ${e.afterM.toFixed(4)}m (${e.beforeM.toFixed(4)}m) [${e.category}]${e.seam ? " **SEAM**" : ""}\n` +
      `   A: ${e.sideA.id} fixed=${e.sideA.fixed} (${e.sideA.fixedReasons.join(",") || "movable"}) pos=(${e.sideA.pos}) sz=${e.sideA.size.join("x")} y=[${e.sideA.yRange}] move=${JSON.stringify(e.sideA.stockMove)} road=${e.sideA.roadClearance} recipes=${e.sideA.topRecipes.map(r => r.join("x")).join(", ")}\n` +
      `   B: ${e.sideB.id} fixed=${e.sideB.fixed} (${e.sideB.fixedReasons.join(",") || "movable"}) pos=(${e.sideB.pos}) sz=${e.sideB.size.join("x")} y=[${e.sideB.yRange}] move=${JSON.stringify(e.sideB.stockMove)} road=${e.sideB.roadClearance} recipes=${e.sideB.topRecipes.map(r => r.join("x")).join(", ")}\n` +
      `   3D: pairs2D=${e.part3D.pairs2D} max2D=${e.part3D.maxDepth2D}m pairs3D=${e.part3D.pairs3D} max3D=${e.part3D.maxDepth3D}m vertGap=${e.part3D.minVertGap} worst=${JSON.stringify(e.part3D.worstPair)}`
    );
  }
}
