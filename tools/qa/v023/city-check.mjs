// Detailed disposition of every surveyed tile. Gap lengths are per
// source centreline and may overlap at parallel or duplicate ways.
import { readFileSync, writeFileSync } from "node:fs";
import assert from "node:assert/strict";
import { survey, roadWay } from "./pavement-survey.mjs";
import { compile, blocked } from "./pavement-audit.mjs";
import { lotIndex } from "./overlap-audit.mjs";
import { hf } from "./map-input.mjs";
import { penetration } from "../../../src/game/objects/frontage.ts";

const world = survey();
const { keep, report, remaining } = compile(world);
const fixtures = lotIndex(world.extra),
  water = lotIndex(world.water);
const rows = {},
  counts = {},
  metres = {},
  homes = JSON.parse(readFileSync("src/game/objects/housePlans.json"));
const round = (x) => Math.round(100 * x) / 100;
let length = 0;
for (const t of world.tiles.values()) {
  const plans = homes[t.key] ?? [];
  const row = {
    zone: t.zone,
    ways: t.rd.length,
    checked: 0,
    length: 0,
    infill: 0,
    houses: plans.length,
    entries: plans.filter((r) => r[12] & 2).length,
    gaps: [],
  };
  for (const line of t.rd) {
    if (!roadWay(line)) continue;
    row.checked++;
    for (let i = 2; i < line.pts.length; i += 2)
      row.length += Math.hypot(line.pts[i] - line.pts[i - 2], line.pts[i + 1] - line.pts[i - 1]) * 0.01;
  }
  length += row.length;
  row.length = round(row.length);
  rows[t.key] = row;
}
for (const g of keep) rows[g.key].infill++;
for (const g of remaining) {
  const { a, b, c, s } = g;
  // These are independent diagnostic flags at the residual midpoint.
  // Classification is a triage hint. No classified segment becomes road.
  const r = { x: (a.x + b.x) / 2, z: (a.z + b.z) / 2, c, s, w: 1.25, d: g.length / 2 + 0.68 };
  const flags = [];
  if (world.lots(r, 1).some((o) => penetration(r, o, 0.23))) flags.push("lot");
  if (water(r, 1).some((o) => blocked(r, o, 0.23))) flags.push("water");
  if (fixtures(r, 1).some((o) => penetration(r, o, 0.23))) flags.push("feature");
  if (Math.abs(hf.groundMeshHeightAt(a.x, a.z) - hf.groundMeshHeightAt(b.x, b.z)) > g.length * 0.16)
    flags.push("grade");
  if (!flags.length) flags.push("review");
  const k = flags[0];
  counts[k] = (counts[k] ?? 0) + 1;
  metres[k] = (metres[k] ?? 0) + g.length;
  rows[g.key].gaps.push([
    g.ordinal,
    round(a.x),
    round(a.z),
    round(b.x),
    round(b.z),
    round(g.length),
    flags.join("+"),
  ]);
}
for (const k in metres) metres[k] = round(metres[k]);
const total = (f) => Object.values(rows).reduce((n, row) => n + f(row), 0);
const summary = {
  tiles: Object.keys(rows).length,
  ways: total((t) => t.ways),
  checked: total((t) => t.checked),
  metres: round(length),
  withGaps: total((t) => Number(t.gaps.length > 0)),
  intervals: remaining.length,
  uncovered: report.uncoveredAfterMetres,
  counts,
  metresByFirstFlag: metres,
};
assert.equal(summary.tiles, 400);
assert.equal(summary.ways, report.mappedRoads);
assert.equal(
  total((t) => t.infill),
  report.sections,
);
assert.equal(
  total((t) => t.gaps.length),
  remaining.length,
);
const file = "fleet/part6/w7/city-check.json";
const data =
  "{\n" +
  Object.entries({ summary, fields: ["roadOrdinal", "ax", "az", "bx", "bz", "metres", "flags"], ...rows })
    .map(([k, v]) => "  " + JSON.stringify(k) + ": " + JSON.stringify(v))
    .join(",\n") +
  "\n}\n";
if (process.argv.includes("--write")) writeFileSync(file, data);
else assert.ok(readFileSync(file, "utf8") === data, "stale map inspection");
console.log(summary);
