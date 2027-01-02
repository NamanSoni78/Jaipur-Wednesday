// Consecutive road-tagged Kota pads are sparse stations of the same walk.
// Match both bearings and the source road or continuous named sidewalk. Keep ambiguous, isolated,
// elevated and private slabs and protect water, walls and street entrances.
import { readFileSync, writeFileSync } from "node:fs";
import assert from "node:assert/strict";
import { survey } from "./pavement-survey.mjs";
import { hf } from "./map-input.mjs";
import { lotIndex } from "./overlap-audit.mjs";
import { blocked } from "./pavement-audit.mjs";
import { surfaceKey } from "../../../src/game/objects/streetSurface.ts";
const pads = [],
  entries = [],
  routes = new Map();
const grade = (x, z) => hf.groundMeshHeightAt(x, z);
const { lots, water, tiles } = survey(false, {
  inspect(chunk, doors, source) {
    for (const e of doors) entries.push({ x: e.x, z: e.z, c: e.nz, s: e.nx, w: 0.67, d: 0.22 });
    for (const p of source.placements) {
      const palace =
        p.src === "new" &&
        /^G4 flush red-oxide palace walkway in c\d+_\d+$/.test(p.why ?? "") &&
        /^roads\.footpath\.(red_oxide|kota)_2x5m$/.test(p.ref);
      if (!palace && (!/^roads\.footpath\.(kota|paver|red_oxide)_2x5m$/.test(p.ref) || !/^rd\d+$/.test(p.src)))
        continue;
      // Some full-height arterial pads are uniformly trimmed in plan
      // at intersections. Reject risers and nonuniform or tiny inserts.
      const scale = p.scale ?? 1;
      const flat =
        scale === 1 ||
        (Array.isArray(scale) && scale[1] === 1 && scale[0] === scale[2] && scale[0] >= 0.85 && scale[0] <= 1);
      const park = /walking path|jogging path|lakefront promenade|garden walkway/i.test(p.why ?? "");
      if (
        !park &&
        !palace &&
        (!/continuous .*?(?:footpath|sidewalk)/i.test(p.why ?? "") ||
          /bridge|elevated|flyover|stairs|ramp|drain|tree pit/i.test(p.why) ||
          !flat)
      )
        continue;
      const [x, y, z] = p.pos.map(Math.fround);
      if (Math.abs(grade(x, z) - y) > 0.6) continue;
      const a = ((p.rotY ?? 0) * Math.PI) / 180;
      // A named arterial may change road ordinal at every junction.
      // Do not use a shared anonymous description as a street name.
      const name =
        !park &&
        p.why.match(/^Continuous arterial pedestrian sidewalk along (.+?) \(\+0\.16m\) in c\d+_\d+$/i)?.[1];
      const route =
        name && !/unnamed|unknown|^rd\d+|^road$/i.test(name)
          ? "sidewalk/" + name
          : chunk.key + "/" + p.src + "/" + park;
      if (!routes.has(route)) routes.set(route, []);
      const station = {
        key: chunk.key,
        route,
        park,
        palace,
        x,
        z,
        c: Math.cos(a),
        s: Math.sin(a),
        id: surfaceKey(x, z, 1),
      };
      pads.push(station);
      routes.get(route).push(station);
    }
  },
});
const obstacles = lotIndex([...water, ...entries]);
const out = {},
  used = new Set(),
  links = [];
const direction = (p, a, b) => Math.abs((b.x - a.x) * p.s + (b.z - a.z) * p.c);
const smooth = (a, b) => Math.abs(grade(a.x, a.z) - grade(b.x, b.z)) < 0.18 * Math.hypot(a.x - b.x, a.z - b.z);
const cm = (x) => Math.round(100 * x);
const ensure = (k) => (out[k] ??= { pads: [], path: [] });
for (const a of pads) {
  const candidates = [];
  for (const b of routes.get(a.route)) {
    if (a === b) continue;
    const x = b.x - a.x,
      z = b.z - a.z,
      d = Math.hypot(x, z);
    if (d < 3.6 || d > (a.park ? 21.5 : a.route.startsWith("sidewalk/") ? 36 : 12.5) || x * a.s + z * a.c <= 0)
      continue;
    if (direction(a, a, b) < 0.975 * d || direction(b, a, b) < 0.975 * d) continue;
    // Dual footways can share an ordinal. Reject diagonal shortcuts.
    if (
      !a.park &&
      (a.s * b.s + a.c * b.c < 0.97 || Math.abs(x * a.c - z * a.s) > 0.95 || Math.abs(x * b.c - z * b.s) > 0.95)
    )
      continue;
    // At wide junctions the sidewalk can lose several stations.
    // Above two normal pitches require near-collinearity and check
    // every four metres, including both sides of the junction.
    if (d > 21.5) {
      if (Math.abs(x * a.c - z * a.s) > 0.38 || Math.abs(x * b.c - z * b.s) > 0.38) continue;
      let prev = a,
        ok = true;
      const n = Math.ceil(d / 4);
      for (let j = 1; j <= n; j++) {
        const point = { x: a.x + (x * j) / n, z: a.z + (z * j) / n };
        if (!smooth(prev, point)) {
          ok = false;
          break;
        }
        prev = point;
      }
      if (!ok) continue;
    }
    candidates.push({ b, d, x, z });
  }
  candidates.sort((u, v) => u.d - v.d);
  if (!candidates.length) continue;
  const { b, d, x, z } = candidates[0];
  const mid = { x: (a.x + b.x) / 2, z: (a.z + b.z) / 2, c: z / d, s: x / d, w: 1.1, d: d / 2 + 0.35 };
  if (
    !smooth(a, mid) ||
    !smooth(mid, b) ||
    [...lots(mid, 1), ...obstacles(mid, 1)].some((o) => blocked(mid, o, 0.1))
  )
    continue;
  links.push({ a, b, d });
  used.add(a);
  used.add(b);
}
function stamp(x, z, x1, z1, oxide) {
  for (const t of tiles.values()) {
    if (
      t.x0 > Math.max(x, x1) + 3 ||
      t.x0 + 403 < Math.min(x, x1) ||
      t.z0 > Math.max(z, z1) + 3 ||
      t.z0 + 403 < Math.min(z, z1)
    )
      continue;
    const tile = ensure(t.key);
    // A single finish uniform covers this tile, including any border.
    if (tile.path.length) assert.equal(!!tile.oxide, !!oxide, t.key + " mixed footway materials");
    if (oxide) tile.oxide = true;
    tile.path.push(cm(x), cm(z), cm(x1), cm(z1));
  }
}
for (const { a, b } of links) stamp(a.x, a.z, b.x, b.z, a.palace);
for (const p of used) {
  ensure(p.key).pads.push(p.id);
  // Maintain the two end caps even on a short, single-link walk.
  stamp(p.x - 1.6 * p.s, p.z - 1.6 * p.c, p.x + 1.6 * p.s, p.z + 1.6 * p.c, p.palace);
}
const file = "src/engine/walkways.json";
const data =
  "{\n" +
  Object.entries(out)
    .map(([k, v]) => "  " + JSON.stringify(k) + ": " + JSON.stringify(v))
    .join(",\n") +
  "\n}\n";
if (process.argv.includes("--write")) writeFileSync(file, data);
else assert.ok(readFileSync(file, "utf8") === data, "stale walkways");
console.log({
  candidates: pads.length,
  pads: used.size,
  sidewalks: [...used].filter((p) => !p.park && !p.palace).length,
  palace: [...used].filter((p) => p.palace).length,
  links: links.length,
  extended: links.filter((p) => p.d > 21.5).length,
  tiles: Object.keys(out).length,
  metres: Math.round(links.reduce((n, l) => n + l.d, 0)),
});
