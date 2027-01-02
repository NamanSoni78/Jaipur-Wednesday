// node --experimental-strip-types tools/qa/v023/divider-audit.mjs [--write]
// Survey the finished lot layout and source carriageways before patching
// any gaps. Run pavement-audit next. No change to the imported map or kits.
import { writeFileSync, readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import assert from "node:assert/strict";
import { survey } from "./pavement-survey.mjs";
import { recipes, hf } from "./map-input.mjs";
import { lotIndex } from "./overlap-audit.mjs";
import { roadAxes, pairedAxes, singleAxes } from "./carriageways.mjs";
import { penetration } from "../../../src/game/objects/frontage.ts";
import { slabKey } from "../../../src/game/objects/sharedDeck.ts";
import { dividedLanes } from "../../../src/engine/divided.ts";
const grade = (x, z) => hf.groundMeshHeightAt(x, z);
const cm = (n) => Math.round(100 * n);
const angle = (a, b) => Math.round(10000 * Math.atan2(b.x - a.x, b.z - a.z));
const distance = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
const point = (x, z) => ({ x, z, c: 1, s: 0, w: 0.01, d: 0.01 });
const along = (r, p) => (p.x - r.x) * r.s + (p.z - r.z) * r.c;
const across = (r, p) => (p.x - r.x) * r.c - (p.z - r.z) * r.s;
const parallel = (a, b) => Math.abs(a.c * b.c + a.s * b.s);
function captureSlabs(slabs, chunk) {
  for (const layer of chunk.layers)
    for (const g of layer.groups) {
      const r = recipes.get(g.recipeId);
      if (!r?.slab) continue;
      const m = g.matrices;
      for (let i = 0; i < g.count; i++) {
        const k = i * 16,
          x = m[k + 12],
          z = m[k + 14],
          y = m[k + 13],
          c = m[k],
          s = -m[k + 2],
          sx = Math.hypot(c, s);
        slabs.push({
          key: chunk.key,
          id: g.recipeId,
          src: g.sources?.[i] ?? 0,
          x,
          z,
          c: c / sx,
          s: s / sx,
          y,
          w: (r.slab[0] * sx) / 2,
          d: (r.slab[2] * Math.hypot(m[k + 8], m[k + 10])) / 2,
        });
      }
    }
}

export function compileDividers({ tiles, lots, extra, water, slabs }) {
  const { all, runs } = roadAxes(tiles.values());
  const roads = lotIndex(all),
    nearby = lotIndex(slabs),
    barriers = lotIndex([...water, ...extra]);
  const plans = {},
    seen = new Set(),
    byName = {};
  let removed = 0,
    covered = 0,
    raised = 0,
    groups = 0,
    fringe = 0;
  const reasons = { grade: 0, protected: 0, noSlab: 0 };
  const tileFor = (key) => (plans[key] ??= { sections: [] });
  const good = (s) => Math.abs(s.y - grade(s.x, s.z)) < 0.7;
  const pairs = pairedAxes(runs);
  let singleMetres = 0;
  for (const { name, path, single } of [...pairs, ...singleAxes(runs, pairs)]) {
    const axes = new Set();
    for (const p of path) for (const a of [p.from, p.to]) axes.add(a.key + ":" + a.ordinal);
    const heading = (k) => angle(path[Math.max(k - 1, 0)], path[Math.min(k + 1, path.length - 1)]);
    const panels = [];
    for (let k = 1; k < path.length; k++) {
      const a = path[k - 1],
        b = path[k],
        len = distance(a, b);
      const r = {
        x: (a.x + b.x) / 2,
        z: (a.z + b.z) / 2,
        c: (b.z - a.z) / len,
        s: (b.x - a.x) / len,
        w: Math.max(a.half, b.half),
        d: len * 0.5 + 0.86,
      };
      const minHalf = Math.max(7.1, Math.max(a.width, b.width) * 0.5 + 0.46);
      const support = nearby(r, 9).filter(
        (s) =>
          parallel(s, r) > 0.944 &&
          Math.abs(across(r, s)) <= (single ? 0.65 : r.w + 0.62) &&
          Math.abs(along(r, s)) < r.d + s.d + 5 &&
          good(s) &&
          axes.has(s.key + ":" + (s.src - 0x80000001)),
      );
      if (!support.length) {
        panels.push(null);
        reasons.noSlab++;
        continue;
      }
      if (
        Math.abs(grade(a.x, a.z) - grade(b.x, b.z)) > len * 0.155 ||
        Math.abs(grade(r.x + r.w * r.c, r.z - r.w * r.s) - grade(r.x - r.w * r.c, r.z + r.w * r.s)) > 0.36 * r.w
      ) {
        panels.push(null);
        reasons.grade++;
        continue;
      }
      const avoid = [...lots(r, 1), ...barriers(r, 1)];
      while (r.w >= minHalf && avoid.some((f) => penetration(r, f, 0.24)))
        r.w = Math.round((r.w - 0.1) * 10) * 0.1;
      if (r.w + 0.0001 < minHalf) {
        panels.push(null);
        reasons.protected++;
        continue;
      }
      // Only an actual cross-link through the midpoint warrants a break in
      // the divider. Side streets ending in the outside lane are not links.
      const core = { ...r, w: 0.66, d: len * 0.5 + 0.15 };
      const crossing =
        roads(core, 9).some(
          (l) => parallel(l, r) < 0.84 && penetration(core, { ...l, w: Math.min(7, l.width / 2) }, 0.66),
        ) || nearby(core, 1).some((s) => parallel(s, r) < 0.86 && good(s) && penetration(core, s, 0.55));
      panels.push({ a, b, k, r, len, heading0: heading(k - 1), heading1: heading(k), support, crossing });
    }
    let current = [];
    function finish() {
      const corridor = current;
      current = [];
      // Leave intact two-way routes and short fans untouched. Require
      // substantial surviving four-lane geometry along this same pair.
      if (
        corridor.length < 12 ||
        corridor.filter((q) => q.support.some((s) => s.w > 6.5)).length <
          (single ? 0.62 : 0.16) * corridor.length
      )
        return;
      const spans = corridor.map((q) => q.r);
      const index = lotIndex(spans);
      function onDeck(x, z, align) {
        return index(point(x, z), 0.1).some(
          (r) =>
            parallel(align, r) > 0.92 &&
            Math.abs(across(r, { x, z })) < r.w &&
            Math.abs(along(r, { x, z })) < r.d,
        );
      }
      const retire = new Set();
      for (const { r } of corridor)
        for (const s of nearby(r, 1)) {
          if (seen.has(s) || retire.has(s) || !good(s) || (s.src > 0 && s.src < 0x80000001)) continue;
          const mapped = axes.has(s.key + ":" + (s.src - 0x80000001));
          if (!mapped && s.src) continue;
          if (
            parallel(s, r) < 0.936 ||
            Math.abs(across(r, s)) > r.w - 0.12 ||
            Math.abs(along(r, s)) > r.d + s.d
          )
            continue;
          // Verify both tips of every removed centreline, after rounding,
          // including terminal slabs next to an unpaired stretch.
          if ([-1, 0, 1].every((t) => onDeck(s.x + t * s.d * s.s, s.z + t * s.d * s.c, s))) retire.add(s);
        }
      if (retire.size < 4) return;
      for (const s of retire) {
        const plan = tileFor(s.key);
        const cut = (plan.cut ??= {});
        const fields = slabKey(s.src, s.x, s.z, s.c, s.s).split(":").map(Number);
        (cut[s.id] ??= []).push(...fields);
        seen.add(s);
        removed++;
      }
      groups++;
      const widths = corridor.map(({ r, a }) => Math.min(r.w, a.half));
      widths.push(Math.min(corridor.at(-1).r.w, corridor.at(-1).b.half));
      for (let j = 1; j < widths.length; j++)
        widths[j] = Math.min(widths[j], corridor[j - 1].r.w, widths[j - 1] + 0.3);
      for (let j = widths.length - 2; j >= 0; j--) widths[j] = Math.min(widths[j], widths[j + 1] + 0.3);
      // Omit islands shorter than 12 metres between neighbouring crossings.
      let last = -1;
      for (let j = 0; j <= corridor.length; j++)
        if (j === corridor.length || corridor[j].crossing) {
          if (j - last <= 3) for (let k = last + 1; k < j; k++) corridor[k].crossing = true;
          last = j;
        }
      let at = 0;
      for (const [j, { a, b, r, len, heading0, heading1, crossing }] of corridor.entries()) {
        covered += len;
        if (single) singleMetres += len;
        byName[name] = (byName[name] ?? 0) + len;
        const divider = crossing
          ? 0
          : 1 +
            (!j || corridor[j - 1].crossing ? 2 : 0) +
            (j === corridor.length - 1 || corridor[j + 1].crossing ? 4 : 0);
        if (divider) raised += len;
        const ix = Math.floor((r.x + 4000) / 400),
          iz = Math.floor((r.z + 4000) / 400);
        const rx = Math.abs(r.c) * r.w + Math.abs(r.s) * r.d + 6.4,
          rz = Math.abs(r.s) * r.w + Math.abs(r.c) * r.d + 6.4;
        for (let i = ix - 1; i <= ix + 1; i++)
          for (let k = iz - 1; k <= iz + 1; k++) {
            const tile = tiles.get("c" + i + "_" + k);
            if (
              !tile ||
              tile.x0 > r.x + rx ||
              tile.x0 + 400 < r.x - rx ||
              tile.z0 > r.z + rz ||
              tile.z0 + 400 < r.z - rz
            )
              continue;
            const own = i === ix && k === iz;
            const dest = tileFor(tile.key);
            const row = [
              cm(a.x),
              cm(a.z),
              cm(b.x),
              cm(b.z),
              Math.round(widths[j] * 10),
              Math.round(widths[j + 1] * 10),
              divider + (own ? 8 : 0),
              cm(at),
              heading0,
              heading1,
            ];
            dest.sections.push(row);
            if (!own) fringe++;
          }
        at += len;
      }
    }
    for (const item of panels)
      if (item) current.push(item);
      else finish();
    finish();
  }
  let n = 0;
  for (const [key, plan] of Object.entries(plans)) {
    assert.ok(plan.sections.length, key + " empty plan");
    const { paint, pavement } = dividedLanes(plan.sections);
    assert.ok(pavement.every(Number.isFinite));
    for (const [j, lane] of paint.entries()) {
      if (!lane.owner) continue;
      const w = pavement[6 * j + 4] * 0.5,
        d = pavement[6 * j + 5] * 0.5 + 0.46;
      const r = { ...lane.axis, w, d };
      assert.ok(
        ![...lots(r, 1), ...barriers(r, 1)].some((f) => penetration(r, f, 0.229)),
        key + " obstruction",
      );
      n++;
    }
  }
  const metres = (n) => Math.round(n * 10) / 10;
  for (const k of Object.keys(byName)) byName[k] = metres(byName[k]);
  const report = {
    tiles: Object.keys(plans).length,
    groups,
    sections: n,
    fringe,
    replacedSlabs: removed,
    carriagewayMetres: metres(covered),
    singleAxisMetres: metres(singleMetres),
    medianMetres: metres(raised),
    excludedPanels: reasons,
    byName,
  };
  return { plans, report };
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const slabs = [];
  const world = survey(false, { paired: false, inspect: (chunk) => captureSlabs(slabs, chunk) });
  const { plans, report } = compileDividers({ ...world, slabs });
  const output = (file, obj) => {
    const data =
      "{\n" +
      Object.entries(obj)
        .map(([k, v]) => '  "' + k + '": ' + JSON.stringify(v))
        .join(",\n") +
      "\n}\n";
    if (process.argv.includes("--write")) writeFileSync(file, data);
    else assert.ok(readFileSync(file, "utf8") === data, file + " stale");
  };
  output("src/engine/deckPlans.json", plans);
  output("fleet/part6/w7/dividers.json", report);
  console.log(report);
}
