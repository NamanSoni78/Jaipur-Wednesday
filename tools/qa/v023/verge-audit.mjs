// node --experimental-strip-types tools/qa/v023/verge-audit.mjs [--write]
// Fit freestanding ground furniture only after the final lane boundaries
// have been composed. Never adjust an attached shop fixture, bridge, tree
// well, overhead cable, transit pier, signal assembly or gate.
import { writeFileSync, readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import assert from "node:assert/strict";
import { survey } from "./pavement-survey.mjs";
import { recipes, hf } from "./map-input.mjs";
import { lotIndex } from "./overlap-audit.mjs";
import { fitVerges } from "../../../src/game/objects/vergeFit.ts";
import { roadInfill } from "../../../src/engine/pavement.ts";
import { penetration } from "../../../src/game/objects/frontage.ts";

const grade = (x, z) => hf.groundMeshHeightAt(x, z);
const cm = (n) => Math.round(n * 100);
function kind(id) {
  if (id.startsWith("lights.post.")) return "lamp";
  if (id.startsWith("vegetation.tree.")) return "tree";
  if (id.startsWith("street.bench.")) return "bench";
  if (id.startsWith("market.cart.")) return "cart";
  if (id.startsWith("street.waste.")) return "bin";
  if (id.startsWith("vegetation.potted.")) return "pot";
  if (id.startsWith("signage.reg.")) return "sign";
}
export function collect(chunk, doors, source, props, entrances) {
  for (const { x, z, nx, nz } of doors) {
    entrances.push({ x: x + nx * 1.46, z: z + nz * 1.46, c: nz, s: nx, w: 1.07, d: 1.74 });
  }
  const locked = new Set();
  const signature = (id, x, z) => [id, cm(x), cm(z)].join(":");
  for (const p of source.placements)
    if (
      kind(p.ref) &&
      (/^b\d+$/.test(p.src) ||
        /median|central divider|viaduct|flyover|bridge[- ]deck|roof|attached|planter|traffic island|tree pit|gatepost|roundabout|temple|shrine|fountain|statue|ghat|premises|courtyard|plaza|park bench/i.test(
          p.why ?? "",
        ))
    )
      locked.add(signature(p.ref, p.pos[0], p.pos[2]));
  for (const layer of chunk.layers)
    for (const g of layer.groups) {
      const id = g.recipeId,
        category = kind(id),
        r = recipes.get(id);
      if (!r?.bbox || r.slab || /^roads\.(surf|mark|footpath|kerb)\.|^handmade_p5w21\.paving\./.test(id))
        continue;
      if (
        !category &&
        !/^(?:power_infra|lights|street|vegetation|signage|market|vehicles|water|heritage|handmade_p5w\d+\.(?:street|infra|road)|walls_gates|utility)\./.test(
          id,
        )
      )
        continue;
      const m = g.matrices;
      for (let i = 0; i < g.count; i++) {
        const k = 16 * i,
          x = m[k + 12],
          z = m[k + 14],
          y = m[k + 13],
          sx = Math.hypot(m[k], m[k + 2]),
          sz = Math.hypot(m[k + 8], m[k + 10]);
        const diff = Math.abs(y - grade(x, z)),
          src = g.sources?.[i] ?? 0;
        if (sx < 0.01 || sz < 0.01 || diff > 1.4 || r.bbox[1] * m[k + 5] < 0.23) continue;
        const c = m[k] / sx,
          s = -m[k + 2] / sx;
        const movable =
          !!category && !(src > 0 && src < 0x80000001) && diff < 0.53 && !locked.has(signature(id, x, z));
        let w = (r.bbox[0] * sx) / 2,
          d = (r.bbox[2] * sz) / 2;
        // Check the base of a cantilevered light or the tree trunk against
        // pavement, but its full envelope against a new building or lamp.
        const clearance = category === "lamp" ? 0.29 : category === "tree" ? 0.39 : 0;
        if (w > 50 || d > 50) continue;
        props.push({ x, y, z, c, s, w, d, clearance, movable, category, key: chunk.key, id, src });
      }
    }
}
const infill = JSON.parse(readFileSync("src/engine/streetInfill.json"));
const footprint = (p) => (p.clearance ? { ...p, w: p.clearance, d: p.clearance } : p);
const cross = (a, p) => (p.x - a.x) * a.c - (p.z - a.z) * a.s;
const reach = (a, p) => p.w * Math.abs(p.c * a.c + p.s * a.s) + p.d * Math.abs(p.s * a.c - p.c * a.s);

export function compileVerges({ props, entrances, tiles, water, lots, extra }) {
  const roads = [];
  for (const tile of tiles.values()) {
    for (const array of [tile.pavement, roadInfill(tile.x0, tile.z0, infill[tile.key] ?? [])])
      for (let k = 0; k < array.length; k += 6) {
        const x = array[k],
          z = array[k + 1],
          w = array[k + 4] / 2,
          d = array[k + 5] / 2 + 0.46,
          c = array[k + 2],
          s = array[k + 3];
        // Include an apron if it reaches the tile even with a remote pivot.
        if (Math.abs(x - tile.x0 - 200) > 200 + w + d || Math.abs(z - tile.z0 - 200) > 200 + w + d) continue;
        roads.push({ x, z, c, s, w, d, repair: array !== tile.pavement });
      }
  }
  const near = lotIndex(roads),
    street = lotIndex(props),
    restricted = lotIndex([...entrances, ...water, ...extra]);
  const occupied = [],
    changed = new Set(),
    plan = {},
    items = [],
    counts = {};
  const moved = [];
  const reserved = new Set();
  const key = (p) => [p.key, p.id, p.src, cm(p.x), cm(p.z)].join("/");
  const unique = new Set();
  for (const p of props)
    if (p.movable) {
      if (unique.has(key(p))) reserved.add(key(p));
      unique.add(key(p));
    }
  for (const p of props) {
    if (!p.movable || reserved.has(key(p))) continue;
    const base = footprint(p);
    const hits = [];
    let deep = 0;
    for (const r of near(base, 0.2)) {
      const contact = penetration(base, r, 0);
      if (!contact || contact.depth < 0.095) continue;
      hits.push(r);
      deep = Math.max(deep, contact.depth);
    }
    if (!hits.length) continue;
    const stats = (counts[p.category] ??= { inRoad: 0, cleared: 0, remaining: 0 });
    stats.inRoad++;
    items.push({ p, base, hits, deep, stats });
  }
  // Place the most exposed obstacles first. Make deterministic use of
  // any remaining space between the shopfront and the outside kerb.
  items.sort((a, b) => b.deep - a.deep);
  let maxShift = 0,
    covered = 0,
    old = 0;
  for (const { p, base, hits, stats } of items) {
    const limit = p.category === "lamp" ? 10.5 : p.category === "tree" ? 8.6 : 7.5;
    const road = near(base, limit + 1);
    const furniture = street(p, limit + 1);
    const block = [...lots(p, limit + 1), ...restricted(p, limit + 1)];
    let best;
    // Do not separate a market stall from loose goods, or a tree from
    // a planter. Lights intentionally placed on an intact median stay.
    if (
      (p.category === "cart" &&
        furniture.some(
          (q) => /^market\.(goods|display|shop|service)\./.test(q.id) && penetration(p, q, 0.2),
        )) ||
      (p.category === "tree" &&
        furniture.some((q) => /flowerbed|tree_pit|planter/.test(q.id) && penetration(base, q, 0.08))) ||
      (p.category === "lamp" && hits.some((r) => !r.repair && r.w > 7.46 && Math.abs(cross(r, p)) < 0.48))
    ) {
      stats.remaining++;
      continue;
    }
    const choices = [];
    for (const r of hits) {
      const u = cross(r, p);
      const offset = r.w + reach(r, base) + 0.57;
      for (const sign of [1, -1]) {
        const shift = sign * offset - u;
        if (Math.abs(shift) > limit) continue;
        for (const pad of [0, 0.51, 1.25, 2.12, 3.4]) {
          const du = shift + sign * pad;
          for (const dv of [0, 0.7, -0.7, 1.42, -1.42, 2.25, -2.25, 3.4, -3.4, 4.7, -4.7, 6.2, -6.2]) {
            const distance = Math.hypot(du, dv);
            if (distance > limit) continue;
            const x = cm(p.x + r.c * du + r.s * dv) * 0.01,
              z = cm(p.z - r.s * du + r.c * dv) * 0.01;
            choices.push({
              x,
              z,
              distance,
              cost: distance + pad * 0.21 + Math.abs(dv) * 0.16 + (u * sign < -0.35 ? 1.8 : 0),
            });
          }
        }
      }
    }
    const done = new Set();
    function* ordered() {
      yield* choices.sort((a, b) => a.cost - b.cost);
      // A three-way intersection may have no axis-aligned exit. Search
      // the narrow wedges between roads while staying on a real verge.
      for (let radius = 0.65; radius <= limit; radius += 0.34) {
        const n = Math.ceil((2 * Math.PI * radius) / 0.36);
        for (let j = 0; j < n; j++) {
          const t = (j * 2 * Math.PI) / n;
          yield {
            x: cm(p.x + radius * Math.cos(t)) * 0.01,
            z: cm(p.z + radius * Math.sin(t)) * 0.01,
            radial: true,
          };
        }
      }
    }
    for (const q of ordered()) {
      const { x, z } = q;
      const spot = cm(x) * 1000000 + cm(z);
      if (done.has(spot)) continue;
      done.add(spot);
      const b = { ...base, x, z };
      if (road.some((r) => penetration(b, r, 0.39))) continue;
      if (q.radial && !road.some((r) => penetration(b, r, 1.6))) continue;
      const y = grade(x, z);
      if (Math.abs(y - p.y) > 0.68) continue;
      const shell = { ...p, x, z, y };
      if (block.some((f) => penetration(shell, f, 0.27))) continue;
      if (furniture.some((f) => !changed.has(f) && penetration(shell, f, 0.24))) continue;
      if (occupied.some((f) => Math.abs(f.x - x) < 12 && Math.abs(f.z - z) < 12 && penetration(shell, f, 0.31)))
        continue;
      // Avoid straddling a cut bank or leaving a bench leg suspended.
      const limitY = p.clearance ? 0.14 : 0.109;
      let flat = true;
      for (const u of [-b.w, b.w])
        for (const v of [-b.d, b.d]) {
          if (Math.abs(grade(x + u * p.c + v * p.s, z - u * p.s + v * p.c) - y) > limitY) flat = false;
        }
      if (!flat) continue;
      best = shell;
      break;
    }
    if (!best) {
      stats.remaining++;
      continue;
    }
    changed.add(p);
    occupied.push(best);
    moved.push({ p, best });
    const dist = Math.hypot(p.x - best.x, p.z - best.z);
    maxShift = Math.max(maxShift, dist);
    stats.cleared++;
    if (hits.every((r) => r.repair)) covered++;
    else old++;
    const row = (plan[p.key] ??= {});
    (row[p.id] ??= []).push(p.src, cm(p.x), cm(p.z), cm(best.x), cm(best.z));
  }
  const final = lotIndex([...props.filter((p) => !changed.has(p)), ...occupied]);
  for (const b of occupied) {
    const base = footprint(b);
    assert.ok(!near(base, 0.5).some((r) => penetration(base, r, 0.38)), b.key + " lane");
    assert.ok(!final(b, 0.5).some((q) => penetration(b, q, 0.23)), b.key + " furniture");
    assert.ok(
      ![...lots(b, 0.5), ...restricted(b, 0.5)].some((q) => penetration(b, q, 0.26)),
      b.key + " building",
    );
  }
  const report = {
    tiles: Object.keys(plan).length,
    checkedEntrances: entrances.length,
    eligibleIntrusions: items.length,
    cleared: moved.length,
    existing: old,
    repaired: covered,
    maximumShiftM: cm(maxShift) / 100,
    remaining: items.length - moved.length,
    counts,
  };
  return { plan, report, moved };
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const props = [],
    entrances = [],
    chunks = [];
  const world = survey(false, {
    inspect: (chunk, doors, source) => {
      collect(chunk, doors, source, props, entrances);
      // The fit only reads these private worker groups. Keep the matching
      // matrices alive for a full replay after the map-wide search.
      const groups = chunk.layers.flatMap((l) => l.groups).filter((g) => kind(g.recipeId));
      if (groups.length) chunks.push({ key: chunk.key, layers: [{ groups, sphere: [0, 0, 0, 300] }] });
    },
  });
  const { plan, report } = compileVerges({ ...world, props, entrances });
  const applied = chunks.reduce((n, chunk) => n + fitVerges(chunk, plan[chunk.key], grade), 0);
  assert.equal(applied, report.cleared, "every surveyed fixture must resolve in the runtime");
  for (const [file, obj] of [
    ["src/game/objects/streetVerge.json", plan],
    ["fleet/part6/w7/verges.json", report],
  ]) {
    const data =
      "{\n" +
      Object.entries(obj)
        .map(([k, v]) => '  "' + k + '": ' + JSON.stringify(v))
        .join(",\n") +
      "\n}\n";
    if (process.argv.includes("--write")) writeFileSync(file, data);
    else assert.ok(readFileSync(file, "utf8") === data, file + " stale");
  }
  console.log(report);
}
