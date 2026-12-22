import { readFileSync, readdirSync } from "node:fs";
import { hf, recipes, bake } from "../map-input.mjs";
import { carriagewayLinks } from "../../../../src/engine/roadJoints.ts";
import { alignFrontages } from "../../../../src/game/objects/frontage.ts";
import { fitTerraces } from "../../../../src/game/objects/terraces.ts";
import { applyLayout } from "../../../../src/game/objects/lotLayout.ts";

const read = (p) => JSON.parse(readFileSync(p, "utf8"));
const ground = (x, z) => hf.groundMeshHeightAt(x, z);
const plan = read("src/game/objects/lotFit.json");

const isPanel = (p) => p.g.recipeId.startsWith("walls_gates.wall.");
const isPost = (p) => p.g.recipeId.startsWith("walls_gates.pillar.");
const isDoor = (p) => p.g.recipeId.startsWith("doors.");
const isRoof = (p) => p.g.recipeId.startsWith("theme.roof.");
const clamp = (x, lo, hi) => Math.max(lo, Math.min(x, hi));

function classifyCandidates(chunk) {
  const kits = new Map();
  const excluded = new Set();
  const excludedReasons = new Map();
  for (const layer of chunk.layers) {
    for (const g of layer.groups) {
      if (!g.sources) continue;
      const box = recipes.get(g.recipeId)?.bbox;
      const allowed = /^(walls_gates\.(wall|pillar)\.|doors\.|theme\.roof\.|rooftop\.)/.test(g.recipeId);
      const m = g.matrices;
      for (let i = 0; i < g.count; i++) {
        const id = g.sources[i];
        if (!id || id >= 0x80000000) continue;
        if (!allowed || !box) {
          excluded.add(id);
          if (!excludedReasons.has(id)) excludedReasons.set(id, g.recipeId);
          continue;
        }
        const k = i * 16;
        const sx = Math.hypot(m[k], m[k + 2]);
        if (!sx) {
          excluded.add(id);
          excludedReasons.set(id, "zero_sx");
          continue;
        }
        if (!kits.has(id)) kits.set(id, []);
        kits.get(id).push({
          g, k,
          x: m[k + 12], y: m[k + 13], z: m[k + 14],
          c: m[k] / sx, s: -m[k + 2] / sx,
          w: box[0] * sx, h: box[1] * m[k + 5],
          d: box[2] * Math.hypot(m[k + 8], m[k + 10]),
          u: 0, v: 0,
        });
      }
    }
  }
  const results = [];
  for (const [id, parts] of kits) {
    const panels = parts.filter(isPanel);
    const posts = parts.filter(isPost);
    const doors = parts.filter(isDoor);
    const roofs = parts.filter(isRoof);
    if (!posts.length || !panels.length) continue;

    if (excluded.has(id)) { results.push({ id, status: "reject", reason: "excluded_recipe", extra: excludedReasons.get(id), parts }); continue; }
    if (parts.length > 80) { results.push({ id, status: "reject", reason: "too_many_parts", parts }); continue; }
    if (doors.length > 1) { results.push({ id, status: "reject", reason: "multi_door", parts }); continue; }
    if (!doors.length && !roofs.length) { results.push({ id, status: "reject", reason: "no_door_or_roof", parts }); continue; }

    const basis = panels[0], { c, s } = basis;
    for (const p of parts) {
      const dx = p.x - basis.x, dz = p.z - basis.z;
      p.u = dx * c - dz * s;
      p.v = dx * s + dz * c;
    }
    const structure = [...panels, ...posts];
    if (structure.some((p) => Math.max(Math.abs(p.c * c + p.s * s), Math.abs(p.c * s - p.s * c)) < 0.998)) {
      results.push({ id, status: "reject", reason: "non_orthogonal", parts }); continue;
    }
    let left = Infinity, right = -Infinity, back = Infinity, front = -Infinity;
    const floor = Math.min(...structure.map((p) => p.y));
    for (const p of structure) {
      const half = isPost(p) ? 0 : p.w / 2;
      const a = half * Math.abs(c * p.c + s * p.s), b = half * Math.abs(c * p.s - s * p.c);
      left = Math.min(left, p.u - a); right = Math.max(right, p.u + a);
      back = Math.min(back, p.v - b); front = Math.max(front, p.v + b);
    }
    const strip = front - back < 0.4;
    if (strip) back = front - 1.42;
    const w = right - left, d = front - back, midU = (left + right) / 2, midV = (back + front) / 2;
    if (w < 2.5 || d < 1.3 || w > 14 || d > 14 || w * d > 135) {
      results.push({ id, status: "reject", reason: "footprint_bounds", w, d, parts }); continue;
    }
    if (panels.some((p) => Math.abs(p.c * c + p.s * s) > 0.9
      ? Math.min(Math.abs(p.v - back), Math.abs(p.v - front)) > 0.36
      : Math.min(Math.abs(p.u - left), Math.abs(p.u - right)) > 0.36)) {
      results.push({ id, status: "reject", reason: "internal_partition", w, d, parts }); continue;
    }
    const world = (u, v) => ({ x: basis.x + u * c + v * s, z: basis.z - u * s + v * c });
    const centre = world(midU, midV);
    const heights = [left, right].flatMap((u) => [back, front].map((v) => { const q = world(u, v); return ground(q.x, q.z); }));
    const datum = ground(centre.x, centre.z);
    const relief = Math.max(...heights) - Math.min(...heights);
    const stacks = [];
    for (const p of structure) {
      const col = stacks.find((a) => Math.hypot(p.u - a[0].u, p.v - a[0].v) < 0.08);
      if (col) col.push(p); else stacks.push([p]);
    }
    for (const col of stacks) col.sort((a, b) => a.y - b.y);
    const slope = Math.abs(datum - floor) > 1.75 || relief > 2.6 || stacks.some(([p]) => p.y - floor > 1.75);
    const offsets = new Map();
    let levels = Math.max(...stacks.filter((a) => isPanel(a[0])).map((a) => a.length));
    if (slope) {
      if (strip) { results.push({ id, status: "reject", reason: "slope_strip", relief, centre, parts }); continue; }
      if (relief < 1.2 || relief > 7.5) { results.push({ id, status: "reject", reason: "slope_relief_range", relief, centre, w, d, parts }); continue; }
      if (doors.length !== 1) { results.push({ id, status: "reject", reason: "slope_no_single_door", relief, centre, w, d, parts }); continue; }
      if (panels.length < 3) { results.push({ id, status: "reject", reason: "slope_few_panels", relief, centre, w, d, parts }); continue; }
      const doorDy = doors[0].y - ground(doors[0].x, doors[0].z);
      if (Math.abs(doorDy) > 0.9) { results.push({ id, status: "reject", reason: "slope_door_grade", relief, doorDy, centre, w, d, parts }); continue; }
      let valid = true, maxStackErr = 0;
      for (const col of stacks) {
        const first = col[0];
        const dy = first.y - ground(first.x, first.z);
        const offset = Math.max(0, Math.round(dy / 2.2));
        const err = Math.abs(dy - offset * 2.2);
        maxStackErr = Math.max(maxStackErr, err);
        if (err > 0.94) valid = false;
        offsets.set(first, offset);
        if (isPanel(first)) levels = Math.max(levels, offset + col.length);
      }
      if (!valid) { results.push({ id, status: "reject", reason: "slope_stack_align", relief, maxStackErr, centre, w, d, parts }); continue; }
      if (levels < 2) { results.push({ id, status: "reject", reason: "slope_levels_lt2", relief, centre, w, d, parts }); continue; }
    }
    const course = (p) => offsets.get(p) ?? 0;
    if (!Number.isFinite(levels) || levels > 4 || levels < 1 ||
      stacks.some((a) => a.length + course(a[0]) > levels ||
        a.some((p, i) => p.h < 1.3 || p.h > 3.2 || (i > 0 && Math.abs(p.y - a[i - 1].y - 2.2) > 0.8)))) {
      results.push({ id, status: "reject", reason: "stack_spacing_or_levels", slope, relief, levels, centre, w, d, parts }); continue;
    }
    const doorstep = (slope ? ground(doors[0].x, doors[0].z) : datum) - 0.1;
    const base = slope ? clamp(Math.max(...heights) + 0.85 - levels * 2.88, doorstep, doorstep + 0.34) : doorstep;
    const rise = slope ? clamp((Math.max(...heights) + 1 - base) / levels, 2.56, 2.88)
      : clamp((Math.max(...panels.map((p) => p.y + p.h)) - base) / levels, 2.42, 2.88);
    if (slope && (base + levels * rise < Math.max(...heights) + 0.55 || base - Math.min(...heights) > 5.2)) {
      results.push({ id, status: "reject", reason: "slope_height_or_drop", relief, levels, base, maxH: Math.max(...heights), minH: Math.min(...heights), centre, w, d, parts }); continue;
    }
    const top = base + levels * rise;
    if (parts.some((p) =>
      p.y < (slope ? ground(p.x, p.z) : base) - 2 ||
      p.y > (slope ? ground(p.x, p.z) + levels * rise : top) + 2.5 ||
      Math.abs(p.u - midU) > w / 2 + 2 || Math.abs(p.v - midV) > d / 2 + 2)) {
      results.push({ id, status: "reject", reason: "part_bounds_outlier", slope, relief, centre, w, d, parts }); continue;
    }
    results.push({ id, status: strip ? "strip" : (slope ? "slope_shell" : "flat_shell"), relief, levels, w, d, centre });
  }
  return results;
}

// Part 1: Detailed trace of z15/c10_10 sources 183, 189, 190, 196
console.log("=== PART 1: z15/c10_10 TRACE (183, 189, 190, 196) ===");
{
  const tile = bake(read("public/world/part2/z15/chunks/c10_10.json"));
  const beforePos = new Map();
  for (const g of tile.layers[0].groups) {
    for (let i = 0; i < g.count; i++) {
      const id = g.sources[i];
      if (![183, 189, 190, 196].includes(id)) continue;
      if (!beforePos.has(id)) beforePos.set(id, []);
      const k = i * 16, m = g.matrices;
      beforePos.get(id).push({ recipe: g.recipeId, x: m[k+12], y: m[k+13], z: m[k+14], sy: m[k+5], g, k });
    }
  }
  alignFrontages(tile, recipes, ground, carriagewayLinks);
  fitTerraces(tile, recipes, ground);
  const applied = applyLayout(tile, recipes, ground, plan);
  console.log(`z15/c10_10 applied layout rows: ${applied}/${plan[tile.key]?.length ?? 0}`);
  for (const id of [183, 189, 190, 196]) {
    const row = plan[tile.key]?.find((r) => r[0] === id);
    const blocks = tile.terraces?.get(id) ?? [];
    const core = blocks.find((b) => b.finish === "core");
    const corners = core ? [-core.w/2, core.w/2].flatMap(u => [-core.d/2, core.d/2].map(v => {
      const wx = core.x + core.c*u + core.s*v, wz = core.z - core.s*u + core.c*v;
      return { wx, wz, g: ground(wx, wz) };
    })) : [];
    const minG = Math.min(...corners.map(c => c.g)), maxG = Math.max(...corners.map(c => c.g));
    const coreBot = core ? core.y - core.h/2 : NaN;
    const coreTop = core ? core.y + core.h/2 : NaN;
    console.log(`\nSource ${id}: parts=${beforePos.get(id).length} layoutRow=${JSON.stringify(row ?? null)}`);
    console.log(`  core: center=(${core.x.toFixed(2)}, ${core.z.toFixed(2)}) w=${core.w.toFixed(2)} d=${core.d.toFixed(2)} bot=${coreBot.toFixed(2)} top=${coreTop.toFixed(2)} cornerGrade=[${minG.toFixed(2)}..${maxG.toFixed(2)}] relief=${(maxG-minG).toFixed(2)} botMargin=${(minG - coreBot).toFixed(3)}m topAboveMaxG=${(coreTop - maxG).toFixed(2)}m`);
    for (const p of beforePos.get(id)) {
      const m = p.g.matrices, k = p.k;
      const fx = m[k+12], fy = m[k+13], fz = m[k+14];
      const fg = ground(fx, fz);
      const isD = p.recipe.startsWith("doors.");
      if (isD || p.recipe.startsWith("theme.roof.") || p.recipe.startsWith("rooftop.")) {
        console.log(`  ${p.recipe}: orig=(${p.x.toFixed(2)},${p.y.toFixed(2)},${p.z.toFixed(2)}) -> final=(${fx.toFixed(2)},${fy.toFixed(2)},${fz.toFixed(2)}) grade=${fg.toFixed(2)} err=${(fy-fg).toFixed(3)}m`);
      }
    }
  }
}

// Part 2: 400-chunk scan
console.log("\n=== PART 2: 400-CHUNK FULL SCAN ===");
const world = "public/world/part2/";
const counts = {};
const doorErrors = [];
const unsupportedCorners = [];
const buriedRoofs = [];
const rejectedSamples = {};

for (const zone of readdirSync(world).filter((f) => /^z\d\d$/.test(f)).sort()) {
  const dir = world + zone + "/chunks/";
  for (const f of readdirSync(dir).filter((f) => /^c\d+_\d+\.json$/.test(f)).sort()) {
    const chunk = bake(read(dir + f));
    alignFrontages(chunk, recipes, ground, carriagewayLinks);
    const cls = classifyCandidates(chunk);
    for (const r of cls) {
      const key = r.status === "reject" ? `reject:${r.reason}` : `fit:${r.status}`;
      counts[key] = (counts[key] ?? 0) + 1;
      if (r.status === "reject" && !["excluded_recipe", "no_door_or_roof", "multi_door", "too_many_parts", "non_orthogonal", "footprint_bounds", "internal_partition"].includes(r.reason)) {
        if (!rejectedSamples[r.reason]) rejectedSamples[r.reason] = [];
        rejectedSamples[r.reason].push({ zone, chunk: chunk.key, id: r.id, relief: r.relief, w: r.w, d: r.d, centre: r.centre, doorDy: r.doorDy, maxStackErr: r.maxStackErr, levels: r.levels });
      }
    }
    fitTerraces(chunk, recipes, ground);
    applyLayout(chunk, recipes, ground, plan);

    if (!chunk.terraces) continue;
    const statusById = new Map(cls.map((r) => [r.id, r.status]));
    for (const [id, blocks] of chunk.terraces) {
      const core = blocks.find((b) => b.finish === "core");
      if (!core) continue;
      const coreBot = core.y - core.h / 2;
      const coreTop = core.y + core.h / 2;
      let maxCornerG = -Infinity, minCornerG = Infinity;
      for (const u of [-core.w / 2, core.w / 2]) {
        for (const v of [-core.d / 2, core.d / 2]) {
          const wx = core.x + core.c * u + core.s * v;
          const wz = core.z - core.s * u + core.c * v;
          const g = ground(wx, wz);
          maxCornerG = Math.max(maxCornerG, g);
          minCornerG = Math.min(minCornerG, g);
          if (coreBot > g + 0.001) {
            unsupportedCorners.push({ zone, chunk: chunk.key, id, gap: coreBot - g, wx, wz, status: statusById.get(id) });
          }
        }
      }
      if (coreTop < maxCornerG + 0.4) {
        buriedRoofs.push({ zone, chunk: chunk.key, id, margin: coreTop - maxCornerG, relief: maxCornerG - minCornerG, x: core.x, z: core.z, status: statusById.get(id) });
      }
    }
    for (const g of chunk.layers[0].groups) {
      if (!g.recipeId.startsWith("doors.") || !g.sources) continue;
      const m = g.matrices;
      for (let i = 0; i < g.count; i++) {
        const id = g.sources[i];
        if (!chunk.terraces.has(id)) continue;
        const k = i * 16;
        const x = m[k + 12], y = m[k + 13], z = m[k + 14];
        const gr = ground(x, z);
        const err = y - gr;
        const layoutRow = plan[chunk.key]?.find((r) => r[0] === id);
        doorErrors.push({
          zone, chunk: chunk.key, id, x, y, z, gr, err, absErr: Math.abs(err),
          status: statusById.get(id), moved: Boolean(layoutRow),
        });
      }
    }
  }
}

console.log("\nCandidate counts by status/reason:");
for (const [k, v] of Object.entries(counts).sort((a, b) => b[1] - a[1])) {
  console.log(`  ${k.padEnd(32)} ${v}`);
}

doorErrors.sort((a, b) => a.absErr - b.absErr);
const n = doorErrors.length;
const pct = (p) => doorErrors[Math.min(n - 1, Math.floor(n * p))];
const over15 = doorErrors.filter((d) => d.absErr > 0.15);
const over30 = doorErrors.filter((d) => d.absErr > 0.30);
console.log(`\nPost-applyLayout door threshold errors (n=${n}):`);
console.log(`  median=${pct(0.5).absErr.toFixed(4)}m  p95=${pct(0.95).absErr.toFixed(4)}m  p99=${pct(0.99).absErr.toFixed(4)}m  worst=${doorErrors[n-1].absErr.toFixed(4)}m`);
console.log(`  >0.15m: ${over15.length} (${(100*over15.length/n).toFixed(1)}%)   >0.30m: ${over30.length}`);
console.log("\nWorst 15 doors post-applyLayout:");
for (const d of doorErrors.slice(-15).reverse()) {
  console.log(`  ${d.zone}/${d.chunk} id=${d.id} (${d.status}, moved=${d.moved}) err=${d.err.toFixed(3)}m pos=(${d.x.toFixed(1)},${d.z.toFixed(1)})`);
}

console.log(`\nUnsupported downhill corners: ${unsupportedCorners.length}`);
for (const u of unsupportedCorners.slice(0, 10)) {
  console.log(`  ${u.zone}/${u.chunk} id=${u.id} (${u.status}) gap=${u.gap.toFixed(3)}m at (${u.wx.toFixed(1)},${u.wz.toFixed(1)})`);
}

console.log(`\nLow/buried roofs (coreTop < maxCornerG + 0.4m): ${buriedRoofs.length}`);
buriedRoofs.sort((a, b) => a.margin - b.margin);
for (const b of buriedRoofs.slice(0, 10)) {
  console.log(`  ${b.zone}/${b.chunk} id=${b.id} (${b.status}) margin=${b.margin.toFixed(3)}m relief=${b.relief.toFixed(2)}m at (${b.x.toFixed(1)},${b.z.toFixed(1)})`);
}

console.log("\nRejected slope-related candidates (top samples per reason):");
for (const [reason, list] of Object.entries(rejectedSamples)) {
  console.log(`  ${reason}: ${list.length} total`);
  for (const s of list.slice(0, 5)) {
    console.log(`    ${s.zone}/${s.chunk} id=${s.id} relief=${s.relief?.toFixed(2)} w=${s.w?.toFixed(1)} d=${s.d?.toFixed(1)} doorDy=${s.doorDy?.toFixed(2)} stackErr=${s.maxStackErr?.toFixed(2)} at (${s.centre?.x.toFixed(1)},${s.centre?.z.toFixed(1)})`);
  }
}
