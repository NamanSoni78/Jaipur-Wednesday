// Recover missing pieces in the legacy roads, whose individual lane
// markers, footpath blocks and lights survived the zone conversion.
// Compile this once across the complete map, independent of streaming order.
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import assert from "node:assert/strict";
import { hf, recipes, bake } from "./map-input.mjs";
import { fittedLots } from "./overlap-audit.mjs";
import { penetration } from "../../../src/game/objects/frontage.ts";
import { markedRoads } from "../../../src/engine/markedRoads.ts";
const dir = "public/world/part2/z26/chunks/";
const grade = (x, z) => hf.groundMeshHeightAt(x, z);
const round = (n) => Math.round(n * 1000) / 1000;
const all = [],
  detail = [],
  chunks = [];
for (const f of readdirSync(dir)
  .filter((f) => /^c\d+_\d+\.json$/.test(f))
  .sort()) {
  const raw = JSON.parse(readFileSync(dir + f, "utf8"));
  const chunk = bake(raw);
  for (const layer of chunk.layers) {
    layer.totalInstances = 0;
    for (const g of layer.groups) {
      g.colors = new Float32Array(g.count * 3);
      layer.totalInstances += g.count;
    }
  }
  const r = markedRoads(chunk, grade, true);
  if (!r) continue;
  chunks.push(chunk);
  for (const span of r.spans) all.push({ ...span, key: chunk.key });
  for (const p of raw.placements) {
    const [x, y, z] = p.pos,
      yaw = ((p.rotY ?? 0) * Math.PI) / 180;
    if (Math.abs(grade(x, z) - y) > 0.75) continue;
    const [w, , d] = recipes.get(p.ref)?.bbox ?? [0.5, 0.5, 0.5];
    const [sx, , sz] = Array.isArray(p.scale) ? p.scale : Array(3).fill(p.scale ?? 1);
    detail.push({
      x,
      y,
      z,
      w: (w * sx) / 2,
      d: (d * sz) / 2,
      c: Math.cos(yaw),
      s: Math.sin(yaw),
      ref: p.ref,
      key: chunk.key,
    });
  }
}

const side = (a, t) => (t.x - a.x) * a.c - (t.z - a.z) * a.s;
const at = (a, t) => (t.x - a.x) * a.s + (t.z - a.z) * a.c;
const mid = all.map((t) => ({
  ...t.origin,
  x: t.origin.x + t.inward * t.origin.c * 3.75,
  z: t.origin.z - t.inward * t.origin.s * 3.75,
  t,
}));
let unseen = new Set(mid),
  axes = [];
while (unseen.size) {
  const first = unseen.values().next().value;
  unseen.delete(first);
  const chain = [first];
  for (const a of chain) {
    for (const b of unseen) {
      if (
        Math.abs(a.c * b.c + a.s * b.s) < 0.99 ||
        Math.abs(at(a, b)) > 35 ||
        Math.max(Math.abs(side(a, b)), Math.abs(side(b, a))) > 2.25
      )
        continue;
      chain.push(b);
      unseen.delete(b);
    }
  }
  const v = { x: first.x, z: first.z, c: 0, s: 0 };
  for (const p of chain) {
    const h = Math.sign(first.c * p.c + first.s * p.s);
    v.c += p.c * h;
    v.s += p.s * h;
  }
  const l = Math.hypot(v.c, v.s);
  v.c /= l;
  v.s /= l;
  chain.sort((a, b) => at(v, a) - at(v, b));
  v.x = chain[0].x;
  v.z = chain[0].z;
  const byHalf = [-1, 1].map((d) => chain.filter((p) => Math.sign(side(v, p.t.origin) - side(v, p)) === d));
  axes.push({ chain, v, byHalf });
}
const nearby = fittedLots(),
  corridors = [],
  plan = {},
  covered = new Set();
const covers = [];
for (const { chain, v, byHalf } of axes) {
  if (byHalf.some((list) => list.length < 5)) continue;
  const start = at(v, chain[0]) - 2.8,
    end = at(v, chain.at(-1)) + 2.8;
  const sample = (list, x) => {
    let j = 1;
    while (j < list.length - 1 && at(v, list[j]) < x) j++;
    const a = list[j - 1],
      b = list[j];
    const t = Math.max(0, Math.min(1, (x - at(v, a)) / (at(v, b) - at(v, a))));
    return side(v, a) * (1 - t) + side(v, b) * t;
  };
  const value = (i, x) =>
    (sample(byHalf[i], x - 15) + sample(byHalf[i], x) * 2 + sample(byHalf[i], x + 15)) * 0.25;
  const centre = (x) => (value(0, x) + value(1, x)) * 0.5;
  const edge = (x) => 7.5 + (value(1, x) - value(0, x)) * 0.5;
  const point = (x, u = centre(x)) => ({ x: v.x + v.s * x + v.c * u, z: v.z + v.c * x - v.s * u });
  const cuts = Math.round((end - start) / 9.4),
    span = (end - start) / cuts;
  const profile = [];

  for (let j = 0; j < cuts; j++) {
    const x = start + j * span,
      y = x + span;
    const a = point(x),
      b = point(y);
    const d = Math.hypot(b.x - a.x, b.z - a.z),
      c = (b.z - a.z) / d,
      s = (b.x - a.x) / d;
    const target = Math.max(6.1, Math.min(8.4, edge((x + y) * 0.5)));
    const deck = { x: (a.x + b.x) / 2, z: (a.z + b.z) / 2, c, s, w: target, d: d / 2 + 0.42 };

    const clear = nearby(deck, 4);
    const hit = (a) => clear.filter((t) => penetration(a, t, 0.21));
    let shift = 0,
      width = target;
    if (hit(deck).length) {
      // Find a line through the opening between the actual frontage
      // envelopes, allowing a two metre shift to retain two through lanes.
      let score = -1;
      for (let i = -40; i <= 40; i++) {
        const u = i * 0.05;
        const test = { ...deck, x: deck.x + c * u, z: deck.z - s * u };
        do {
          if (!hit(test).length) {
            const fit = test.w - 0.23 * Math.abs(u);
            if (fit > score) {
              score = fit;
              shift = u;
              width = test.w;
            }
            break;
          }
          test.w -= 0.05;
        } while (test.w >= 3.8);
      }
    }
    profile.push({ x, shift, width, target, hit });
  }
  // A gradual change in width and centre is easier to read and drive than
  // stepping sideways for one lot. Spread each correction over 4+ stations.
  const stations = Array.from({ length: cuts + 1 }, (_, j) => {
    const x = start + j * span;
    let shift = 0,
      w = Math.min(8.45, edge(x));
    for (let i = 0; i < profile.length; i++) {
      const st = profile[i],
        away = Math.max(0, Math.abs(j - i - 0.5) - 0.5);
      const u = st.shift * Math.max(0, 1 - away / 4.8) ** 2;
      if (Math.abs(u) > Math.abs(shift)) shift = u;
      w = Math.min(w, st.width + 0.33 * away);
    }
    return { ...point(x, centre(x) + shift), w };
  });
  const run = stations.slice(1).map((b, j) => {
    const a = stations[j],
      d = Math.hypot(b.x - a.x, b.z - a.z);
    const c = (b.z - a.z) / d,
      s = (b.x - a.x) / d;
    const calc = () => ({
      x: (a.x + b.x) / 2,
      z: (a.z + b.z) / 2,
      c,
      s,
      w: Math.max(a.w, b.w),
      d: d / 2 + 0.4,
    });
    while (profile[j].hit(calc()).length) {
      const width = Math.max(a.w, b.w) - 0.035;
      a.w = Math.min(a.w, width);
      b.w = Math.min(b.w, width);
      assert.ok(width > 3.75);
    }
    return { calc, a, b };
  });
  for (let k = 0; k < 2; k++) {
    for (let i = 0; i < cuts; i++) stations[i + 1].w = Math.min(stations[i + 1].w, stations[i].w + 0.33);
    for (let i = cuts; i > 0; i--) stations[i - 1].w = Math.min(stations[i - 1].w, stations[i].w + 0.33);
  }
  for (const [i, { calc, a, b }] of run.entries()) {
    const deck = calc();
    const distance = Math.min(...chain.map((p) => Math.hypot(deck.x - p.x, deck.z - p.z)));
    // A station must be evidenced by paint on at least one side. Both
    // directions must be represented in this component of the survey.
    assert.ok(distance <= 17);
    assert.equal(nearby(deck, 0.15).filter((t) => penetration(t, deck, 0.15)).length, 0);
    for (const [u, v] of [
      [0, 0],
      [deck.w, -deck.w],
    ]) {
      const y = (p, r) => grade(p.x + r * deck.c, p.z - r * deck.s);
      for (const side of [u, v]) assert.ok(Math.abs(y(a, side) - y(b, side)) / (2 * deck.d) < 0.15);
    }
    const key = "c" + Math.floor((deck.x + 4000) / 400) + "_" + Math.floor((deck.z + 4000) / 400);
    assert.ok(
      chunks.some((t) => t.key === key),
      key,
    );
    ((plan[key] ??= {}).sections ??= []).push([a.x, a.z, b.x, b.z, a.w, b.w].map(round));
    covers.push(deck);
  }
  console.log(
    chain.length,
    run.length,
    round(end - start),
    "m, narrowest",
    round(Math.min(...stations.map((t) => t.w))),
    "widest",
    round(Math.max(...stations.map((t) => t.w))),
  );
  for (const t of chain) covered.add(t.t);
  corridors.push({ chain, v, byHalf, start, end, point, run });
}
const asphalt = [
  ...covers,
  ...all
    .filter((t) => !covered.has(t))
    .map((t) => ({ ...t.axis, w: 3.75, d: t.length / 2, inward: t.inward })),
];
for (const chunk of chunks) {
  const local = all.filter((t) => t.key === chunk.key);
  const keep = local.filter((t) => !covered.has(t));
  (plan[chunk.key] ??= {}).pin = [local.length, round(local[0].origin.x), round(local[0].origin.z)];
  if (keep.length) plan[chunk.key].keep = keep.map((t) => [round(t.origin.x), round(t.origin.z)]);
}
const decor = detail.filter((t) => !/^(roads\.|handmade_p5w21\.paving\.)/.test(t.ref));
const foot = (t) => {
  const radius = t.ref.startsWith("lights.post.")
    ? 0.235
    : /^(signage.reg|vegetation.tree)/.test(t.ref)
      ? 0.35
      : undefined;
  return radius ? { ...t, w: radius, d: radius } : t;
};
const fixtures = decor.map(foot);
const lateral = (a, t) => (t.x - a.x) * a.c - (t.z - a.z) * a.s;
const longitudinal = (a, t) => (t.x - a.x) * a.s + (t.z - a.z) * a.c;
const near = (a, t, r = 0.1) => Math.abs(longitudinal(a, t)) < a.d + r && Math.abs(lateral(a, t)) < a.w + r;
const moved = [],
  missed = [];
for (const t of fixtures) {
  if (!/^(lights\.post|market\.(display|cart|shop)|vegetation\.tree|signage\.(reg|hoarding))\./.test(t.ref))
    continue;
  const a = asphalt
    .filter((a) => near(a, t, 0.08))
    .sort((a, b) => Math.abs(lateral(a, t)) - Math.abs(lateral(b, t)))[0];
  if (!a) continue;
  let best,
    cost = 12;
  for (const back of [0, 0.5, 1, 1.5, 2, 3])
    for (const along of [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5]) {
      const side =
        (a.inward ? -a.inward : Math.sign(lateral(a, t))) * (a.w + 0.55 + Math.max(t.w, t.d) + back) -
        lateral(a, t);
      const dx = side * a.c + along * a.s,
        dz = -side * a.s + along * a.c;
      const v = { ...t, x: t.x + dx, z: t.z + dz };
      const y = grade(v.x, v.z);
      const loss = Math.hypot(dx, dz) + 0.32 * Math.abs(along);
      if (
        loss >= cost ||
        Math.abs(t.y - y) > 0.78 ||
        nearby(v, 0.32).some((p) => penetration(v, p, 0.32)) ||
        asphalt.some((p) => penetration(v, p, 0.4)) ||
        fixtures.some(
          (p) => p !== t && Math.abs(p.x - v.x) < 24 && Math.abs(p.z - v.z) < 24 && penetration(v, p, 0.2),
        ) ||
        detail.some((p) => p.ref.startsWith("roads.seg.") && penetration(v, p, 0.34))
      )
        continue;
      best = v;
      cost = loss;
    }
  if (!best) {
    missed.push([t.ref, t.x, t.z]);
    continue;
  }
  const record = [t.ref, round(t.x), round(t.z), round(best.x), round(best.z)];
  ((plan[t.key] ??= {}).move ??= []).push(record);
  moved.push(record);
  t.x = best.x;
  t.z = best.z;
}
// Gantry bases are mirrored 7.55 m from the origin. Fit them over the
// carriageway with both concrete pads on level, unoccupied footpaths.
const bridges = [],
  unfitted = [],
  shared = [];
for (const t of detail.filter((t) => t.ref === "handmade_z26.infra.highway_gantry_4l.a")) {
  let best,
    cost = 52;
  for (const a of asphalt) {
    if (a.inward && t.key !== "c0_14") continue;
    const h = Math.sign(t.c * a.c + t.s * a.s);
    if (
      Math.abs(t.c * a.c + t.s * a.s) < 0.97 ||
      Math.abs(lateral(a, t)) > 24 ||
      Math.abs(longitudinal(a, t)) > 40
    )
      continue;
    for (const step of [-3, -2, -1, 0, 1, 2, 3]) {
      if (Math.abs(step) > a.d - 0.65) continue;
      const x = a.x + a.s * step,
        z = a.z + a.c * step;
      const feet = [];
      const loss = Math.hypot(x - t.x, z - t.z) + 0.5 * Math.abs(longitudinal(a, t) - step);
      if (
        loss >= cost ||
        bridges.some((b) => Math.hypot(b.x - x, b.z - z) < (b.c * t.c + b.s * t.s < -0.97 ? 14 : 26))
      )
        continue;
      const half = a.w + 1.23,
        sx = half / 7.55;
      for (const side of [-1, 1])
        feet.push({
          x: x + side * half * a.c,
          z: z - side * half * a.s,
          c: a.c,
          s: a.s,
          w: 0.475 * sx,
          d: 0.475,
        });
      const heights = feet.map((b) => grade(b.x, b.z));
      const y = Math.min(...heights) - 0.035;
      if (Math.max(...heights) - y > 0.66 || Math.hypot(t.x - x, t.z - z) > 37 || facesBlocked()) continue;
      function facesBlocked() {
        if (nearby(a, 2.1).some((p) => penetration({ ...a, x, z, w: half + 0.6, d: 0.7 }, p, 0.13)))
          return true;
        return feet.some(
          (b) =>
            asphalt.some((p) => penetration(b, p, 0.22)) ||
            fixtures.some(
              (p) =>
                !p.ref.includes("highway_gantry") &&
                Math.abs(p.x - x) < 30 &&
                Math.abs(p.z - z) < 30 &&
                penetration(b, p, 0.32),
            ) ||
            detail.some((p) => p.ref.startsWith("roads.seg.") && penetration(b, p, 0.12)),
        );
      }
      best = { x, y, z, c: h * a.c, s: h * a.s, feet, sx };
      cost = loss;
    }
  }
  if (!best) {
    // Each truss now has two directional faces. Opposite-facing signs
    // for the same road can share it when two pairs of pads would clash.
    const other = bridges.find(
      (b) =>
        b.key === t.key &&
        b.c * t.c + b.s * t.s < -0.99 &&
        Math.abs(longitudinal(b, t)) < 15 &&
        Math.abs(lateral(b, t)) < 24,
    );
    if (other) {
      const row = [t.ref, round(t.x), round(t.z)];
      ((plan[t.key] ??= {}).omit ??= []).push(row);
      shared.push(row);
    } else unfitted.push([t.x, t.z]);
    continue;
  }
  bridges.push({ ...best, key: t.key });
  const { x, y, z, c, s, sx } = best;
  const row = [t.x, t.z, x, y, z, c, s, sx].map(round);
  ((plan[t.key] ??= {}).gantry ??= []).push(row);
}
const changes = [];
for (const t of detail) {
  const paver = t.ref.includes(".paving.sidewalk_paver_10m.");
  const tar = t.ref.includes(".paving.asphalt_short_");
  const paint = t.ref === "roads.mark.center_white_dash_5m";
  if (paver || tar || paint) {
    if (paint && all.some((p) => Math.hypot(p.origin.x - t.x, p.origin.z - t.z) < 0.003)) continue;
    const supported = (v) =>
      covers.some((a) => {
        if (Math.abs(a.c * t.c + a.s * t.s) < 0.965) return false;
        const q = { x: t.x + t.s * v, z: t.z + t.c * v };
        return (
          Math.abs(longitudinal(a, q)) < a.d + 0.45 && Math.abs(lateral(a, q)) < a.w + (paver ? 5.7 : -0.35)
        );
      });
    if (supported(0) && (paver ? supported(4) || supported(-4) : true)) {
      const record = [t.ref, round(t.x), round(t.z)];
      ((plan[t.key] ??= {}).omit ??= []).push(record);
      changes.push(record);
    }
    continue;
  }
  if (
    !/^roads\.(kerb\.corner_inner_0_6m|seg\.(4l_14m_5m_(undivided|median)|service_5m_5m|2l_7m_5m_dashed))$/.test(
      t.ref,
    )
  )
    continue;
  // Only orphaned pieces on the same alignment. Do not remove any
  // crossing or an actual neighbour in the original road graph.
  if (
    !asphalt.some(
      (a) =>
        Math.abs(longitudinal(a, t)) < a.d &&
        Math.abs(lateral(a, t)) < (a.inward ? 1.9 : a.w - 0.6) &&
        Math.abs(a.c * t.c + a.s * t.s) > 0.99,
    )
  )
    continue;
  const slab = t.ref.startsWith("roads.seg.");
  if (
    slab &&
    detail.some(
      (p) =>
        p !== t &&
        p.ref.startsWith("roads.seg.") &&
        Math.abs(p.c * t.c + p.s * t.s) > 0.99 &&
        Math.abs(lateral(t, p)) < 1.5 &&
        Math.abs(longitudinal(t, p)) < 10,
    )
  )
    continue;
  if (
    slab &&
    ![-t.d, 0, t.d].every((v) => asphalt.some((a) => near(a, { x: t.x + t.s * v, z: t.z + t.c * v }, 0.2)))
  )
    continue;
  const record = [t.ref, round(t.x), round(t.z)];
  ((plan[t.key] ??= {}).omit ??= []).push(record);
  changes.push(record);
}
console.log({
  anchors: all.length,
  covered: covered.size,
  sections: covers.length,
  metres: round(covers.reduce((n, a) => n + a.d * 2 - 0.8, 0)),
  moved: moved.length,
  missed,
  gantries: bridges.length,
  shared: shared.length,
  unfitted,
  duplicates: changes.length,
  slabs: changes.filter((x) => x[0].startsWith("roads.seg.")).length,
});
const encoded =
  "{\n" +
  Object.keys(plan)
    .sort()
    .map((key) => "  " + JSON.stringify(key) + ": " + JSON.stringify(plan[key]))
    .join(",\n") +
  "\n}\n";
const path = "src/engine/avenuePlan.json";
if (process.argv.includes("--write")) writeFileSync(path, encoded);
else assert.equal(readFileSync(path, "utf8"), encoded);
