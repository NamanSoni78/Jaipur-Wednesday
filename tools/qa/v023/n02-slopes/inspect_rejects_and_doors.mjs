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

const world = "public/world/part2/";

// Inspect all 47 interesting rejected candidates + all 108 doors with |err| > 0.15
const pboDetails = [];
const otherRejectDetails = [];
const doorBreakdown = { flat_unmoved: 0, flat_moved: 0, slope_unmoved: 0, slope_moved: 0, strip_unmoved: 0, strip_moved: 0 };
const doorCauses = [];

for (const zone of readdirSync(world).filter((f) => /^z\d\d$/.test(f)).sort()) {
  const dir = world + zone + "/chunks/";
  for (const f of readdirSync(dir).filter((f) => /^c\d+_\d+\.json$/.test(f)).sort()) {
    const chunk = bake(read(dir + f));
    alignFrontages(chunk, recipes, ground, carriagewayLinks);

    // Pre-fit snapshot of parts by source
    const kits = new Map();
    const excluded = new Set();
    for (const layer of chunk.layers) {
      for (const g of layer.groups) {
        if (!g.sources) continue;
        const box = recipes.get(g.recipeId)?.bbox;
        const allowed = /^(walls_gates\.(wall|pillar)\.|doors\.|theme\.roof\.|rooftop\.)/.test(g.recipeId);
        const m = g.matrices;
        for (let i = 0; i < g.count; i++) {
          const id = g.sources[i];
          if (!id || id >= 0x80000000) continue;
          if (!allowed || !box) { excluded.add(id); continue; }
          const k = i * 16, sx = Math.hypot(m[k], m[k + 2]);
          if (!sx) { excluded.add(id); continue; }
          if (!kits.has(id)) kits.set(id, []);
          kits.get(id).push({
            g, k, recipe: g.recipeId,
            x: m[k+12], y: m[k+13], z: m[k+14],
            c: m[k]/sx, s: -m[k+2]/sx,
            w: box[0]*sx, h: box[1]*m[k+5], d: box[2]*Math.hypot(m[k+8], m[k+10]),
            u: 0, v: 0,
          });
        }
      }
    }

    fitTerraces(chunk, recipes, ground);
    const preLayoutDoors = new Map();
    if (chunk.terraces) {
      for (const g of chunk.layers[0].groups) {
        if (!g.recipeId.startsWith("doors.") || !g.sources) continue;
        for (let i = 0; i < g.count; i++) {
          const id = g.sources[i];
          if (!chunk.terraces.has(id)) continue;
          const k = i * 16, m = g.matrices;
          preLayoutDoors.set(id, { x: m[k+12], y: m[k+13], z: m[k+14], err: m[k+13] - ground(m[k+12], m[k+14]) });
        }
      }
    }
    applyLayout(chunk, recipes, ground, plan);

    // Analyze rejected kits that passed basic checks
    for (const [id, parts] of kits) {
      if (chunk.terraces?.has(id) || excluded.has(id) || parts.length > 80) continue;
      const panels = parts.filter(isPanel), posts = parts.filter(isPost), doors = parts.filter(isDoor);
      if (!posts.length || panels.length < 1 || doors.length > 1 || (!doors.length && !parts.some(isRoof))) continue;
      const basis = panels[0], { c, s } = basis;
      for (const p of parts) {
        const dx = p.x - basis.x, dz = p.z - basis.z;
        p.u = dx * c - dz * s; p.v = dx * s + dz * c;
      }
      const structure = [...panels, ...posts];
      if (structure.some((p) => Math.max(Math.abs(p.c * c + p.s * s), Math.abs(p.c * s - p.s * c)) < 0.998)) continue;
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
      if (w < 2.5 || d < 1.3 || w > 14 || d > 14 || w * d > 135) continue;
      if (panels.some((p) => Math.abs(p.c * c + p.s * s) > 0.9
        ? Math.min(Math.abs(p.v - back), Math.abs(p.v - front)) > 0.36
        : Math.min(Math.abs(p.u - left), Math.abs(p.u - right)) > 0.36)) continue;

      const worldPt = (u, v) => ({ x: basis.x + u * c + v * s, z: basis.z - u * s + v * c });
      const centre = worldPt(midU, midV);
      const heights = [left, right].flatMap((u) => [back, front].map((v) => { const q = worldPt(u, v); return ground(q.x, q.z); }));
      const datum = ground(centre.x, centre.z);
      const relief = Math.max(...heights) - Math.min(...heights);
      const stacks = [];
      for (const p of structure) {
        const col = stacks.find((a) => Math.hypot(p.u - a[0].u, p.v - a[0].v) < 0.08);
        if (col) col.push(p); else stacks.push([p]);
      }
      for (const col of stacks) col.sort((a, b) => a.y - b.y);
      const slope = Math.abs(datum - floor) > 1.75 || relief > 2.6 || stacks.some(([p]) => p.y - floor > 1.75);
      const inPlan = Boolean(plan[chunk.key]?.find((r) => r[0] === id));

      // Check which part(s) caused rejection
      if (zone === "z15" && chunk.key === "c10_10" && id === 185) {
        console.log("=== z15/c10_10 id=185 DETAILED ===");
        console.log({ w: +w.toFixed(2), d: +d.toFixed(2), relief: +relief.toFixed(2), datum: +datum.toFixed(2), heights: heights.map(h=>+h.toFixed(2)), slope, inPlan, partsCount: parts.length });
        for (const p of parts) {
          const g = ground(p.x, p.z);
          console.log(`  ${p.recipe.padEnd(42)} u=${p.u.toFixed(2)} v=${p.v.toFixed(2)} y=${p.y.toFixed(2)} grade=${g.toFixed(2)} dy=${(p.y-g).toFixed(2)} h=${p.h.toFixed(2)}`);
        }
      }

      // Check part_bounds_outlier details
      let levels = Math.max(...stacks.filter((a) => isPanel(a[0])).map((a) => a.length));
      const offsets = new Map();
      let stackOk = true;
      if (slope) {
        if (strip || relief < 1.2 || relief > 7.5 || doors.length !== 1 || panels.length < 3 || Math.abs(doors[0].y - ground(doors[0].x, doors[0].z)) > 0.9) {
          otherRejectDetails.push({ zone, chunk: chunk.key, id, why: "slope_gate", relief: +relief.toFixed(2), panels: panels.length, doors: doors.length, strip, inPlan, x: +centre.x.toFixed(1), z: +centre.z.toFixed(1) });
          continue;
        }
        for (const col of stacks) {
          const first = col[0], dy = first.y - ground(first.x, first.z);
          const off = Math.max(0, Math.round(dy / 2.2));
          if (Math.abs(dy - off * 2.2) > 0.94) stackOk = false;
          offsets.set(first, off);
          if (isPanel(first)) levels = Math.max(levels, off + col.length);
        }
      }
      const course = (p) => offsets.get(p) ?? 0;
      if (!stackOk || levels < 1 || levels > 4 || (slope && levels < 2) ||
        stacks.some((a) => a.length + course(a[0]) > levels || a.some((p, i) => p.h < 1.3 || p.h > 3.2 || (i > 0 && Math.abs(p.y - a[i-1].y - 2.2) > 0.8)))) {
        const badStacks = stacks.filter((a) => a.length + course(a[0]) > levels || a.some((p, i) => p.h < 1.3 || p.h > 3.2 || (i > 0 && Math.abs(p.y - a[i-1].y - 2.2) > 0.8)));
        otherRejectDetails.push({ zone, chunk: chunk.key, id, why: "stack_check", slope, relief: +relief.toFixed(2), levels, badCount: badStacks.length, sampleY: badStacks[0]?.map(p=>`${p.recipe.split('.')[1]}:${p.y.toFixed(2)}`), inPlan, x: +centre.x.toFixed(1), z: +centre.z.toFixed(1) });
        continue;
      }
      const doorstep = (slope ? ground(doors[0].x, doors[0].z) : datum) - 0.1;
      const base = slope ? clamp(Math.max(...heights) + 0.85 - levels * 2.88, doorstep, doorstep + 0.34) : doorstep;
      const rise = slope ? clamp((Math.max(...heights) + 1 - base) / levels, 2.56, 2.88) : clamp((Math.max(...panels.map((p) => p.y + p.h)) - base) / levels, 2.42, 2.88);
      if (slope && (base + levels * rise < Math.max(...heights) + 0.55 || base - Math.min(...heights) > 5.2)) {
        otherRejectDetails.push({ zone, chunk: chunk.key, id, why: "slope_height_or_drop", relief: +relief.toFixed(2), levels, topMargin: +(base + levels*rise - Math.max(...heights)).toFixed(2), drop: +(base - Math.min(...heights)).toFixed(2), inPlan, x: +centre.x.toFixed(1), z: +centre.z.toFixed(1) });
        continue;
      }
      const top = base + levels * rise;
      const outliers = parts.filter((p) =>
        p.y < (slope ? ground(p.x, p.z) : base) - 2 ||
        p.y > (slope ? ground(p.x, p.z) + levels * rise : top) + 2.5 ||
        Math.abs(p.u - midU) > w / 2 + 2 || Math.abs(p.v - midV) > d / 2 + 2
      );
      if (outliers.length) {
        pboDetails.push({
          zone, chunk: chunk.key, id, slope, strip, relief: +relief.toFixed(2), levels, inPlan,
          x: +centre.x.toFixed(1), z: +centre.z.toFixed(1),
          outliers: outliers.map((p) => ({
            r: p.recipe,
            du: +(Math.abs(p.u - midU) - w/2).toFixed(2),
            dv: +(Math.abs(p.v - midV) - d/2).toFixed(2),
            dyLo: +(p.y - (slope ? ground(p.x, p.z) : base)).toFixed(2),
            dyHi: +(p.y - (slope ? ground(p.x, p.z) + levels * rise : top)).toFixed(2),
          })),
        });
      }
    }

    // Analyze doors with |err| > 0.15 post-applyLayout
    if (!chunk.terraces) continue;
    for (const g of chunk.layers[0].groups) {
      if (!g.recipeId.startsWith("doors.") || !g.sources) continue;
      const m = g.matrices;
      for (let i = 0; i < g.count; i++) {
        const id = g.sources[i];
        if (!chunk.terraces.has(id)) continue;
        const k = i * 16;
        const x = m[k+12], y = m[k+13], z = m[k+14];
        const gr = ground(x, z), err = y - gr;
        if (Math.abs(err) <= 0.15) continue;
        const pre = preLayoutDoors.get(id);
        const moved = Boolean(plan[chunk.key]?.find((r) => r[0] === id));
        const core = chunk.terraces.get(id).find((b) => b.finish === "core");
        const strip = core.d < 1.5;
        // Check if it was slope or flat
        const corners = [-core.w/2, core.w/2].flatMap(u => [-core.d/2, core.d/2].map(v => ground(core.x+core.c*u+core.s*v, core.z-core.s*u+core.c*v)));
        const relief = Math.max(...corners) - Math.min(...corners);
        doorCauses.push({
          zone, chunk: chunk.key, id, moved, strip, relief: +relief.toFixed(2),
          preErr: +pre.err.toFixed(3), postErr: +err.toFixed(3),
          doorY: +y.toFixed(2), grade: +gr.toFixed(2), coreBot: +(core.y - core.h/2).toFixed(2),
          x: +x.toFixed(1), z: +z.toFixed(1),
        });
      }
    }
  }
}

console.log(`\n=== PART_BOUNDS_OUTLIER (${pboDetails.length}) ===`);
const outlierTypes = {};
for (const d of pboDetails) {
  for (const o of d.outliers) {
    const k = `${o.r.split(".")[0]}:${o.du>2?"du":""}${o.dv>2?"dv":""}${o.dyLo<-2?"dyLo":""}${o.dyHi>2.5?"dyHi":""}`;
    outlierTypes[k] = (outlierTypes[k] ?? 0) + 1;
  }
}
console.log("Outlier breakdown:", outlierTypes);
for (const d of pboDetails.slice(0, 12)) {
  console.log(`  ${d.zone}/${d.chunk} id=${d.id} slope=${d.slope} strip=${d.strip} relief=${d.relief} levels=${d.levels} inPlan=${d.inPlan} outliers=${JSON.stringify(d.outliers)}`);
}

console.log(`\n=== OTHER REJECTS (${otherRejectDetails.length}) ===`);
for (const d of otherRejectDetails) console.log(" ", JSON.stringify(d));

console.log(`\n=== DOORS > 0.15m POST-APPLYLAYOUT (${doorCauses.length}) ===`);
const preBad = doorCauses.filter((d) => Math.abs(d.preErr) > 0.15).length;
const postOnlyBad = doorCauses.filter((d) => Math.abs(d.preErr) <= 0.15).length;
const buried = doorCauses.filter((d) => d.postErr < -0.15).length;
const floating = doorCauses.filter((d) => d.postErr > 0.15).length;
console.log(`  pre-layout already >0.15m: ${preBad}, became >0.15m only after applyLayout: ${postOnlyBad}`);
console.log(`  buried (<-0.15m): ${buried}, floating (>+0.15m): ${floating}`);
console.log("  Sample post-only bad (moved by applyLayout):");
for (const d of doorCauses.filter((d) => Math.abs(d.preErr) <= 0.15).slice(0, 8)) {
  console.log(`    ${d.zone}/${d.chunk} id=${d.id} relief=${d.relief} preErr=${d.preErr} -> postErr=${d.postErr}`);
}
console.log("  Sample floating (>+0.15m):");
for (const d of doorCauses.filter((d) => d.postErr > 0.15).slice(0, 8)) {
  console.log(`    ${d.zone}/${d.chunk} id=${d.id} moved=${d.moved} relief=${d.relief} preErr=${d.preErr} -> postErr=${d.postErr}`);
}
