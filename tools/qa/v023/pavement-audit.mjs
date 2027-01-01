// node --experimental-strip-types tools/qa/v023/pavement-audit.mjs [--write]
// Regenerate street widths and sparse receiver infill from the licensed
// Jaipur centreline data already shipped in public/world/chunks.
import { writeFileSync, readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
import { survey, roadWay } from "./pavement-survey.mjs";
import { lotIndex } from "./overlap-audit.mjs";
import { connectedApproaches, supportedEnds, vacancies } from "./missing-streets.mjs";
import { hf } from "./map-input.mjs";
import { penetration } from "../../../src/game/objects/frontage.ts";
import { roadInfill } from "../../../src/engine/pavement.ts";

const grade = (x, z) => hf.groundMeshHeightAt(x, z);
function box(rows, k = 0) {
  return {
    x: rows[k],
    z: rows[k + 1],
    c: rows[k + 2],
    s: rows[k + 3],
    w: rows[k + 4] / 2,
    d: rows[k + 5] / 2,
  };
}
const area = (a, b) => ({
  x: (a.x + b.x) / 2,
  z: (a.z + b.z) / 2,
  w: Math.abs(a.x - b.x) / 2,
  d: Math.abs(a.z - b.z) / 2,
  c: 1,
  s: 0,
});
const measure = (a) => Math.round(a.reduce((n, g) => n + g.length, 0) * 10) / 10;

function gaps(tile, all) {
  const { x0, z0, rd } = tile;
  const near = lotIndex(all);
  const list = [];
  for (const [ordinal, { pts, w, cl }] of rd.entries()) {
    // Exclude foot-only ways, tracks and suspect sub-vehicle widths.
    if (!roadWay(rd[ordinal])) continue;
    for (let k = 0; k + 3 < pts.length; k += 2) {
      const a = { x: x0 + pts[k] * 0.01, z: z0 + pts[k + 1] * 0.01 };
      const b = { x: x0 + pts[k + 2] * 0.01, z: z0 + pts[k + 3] * 0.01 };
      for (const gap of vacancies(a, b, near(area(a, b), 0.5))) {
        list.push({ ...gap, key: tile.key, zone: tile.zone, ordinal, cl, metres: w * 0.01 });
      }
    }
  }
  return list;
}
function records(pavement) {
  const list = [];
  for (let i = 0; i < pavement.length; i += 6) list.push(box(pavement, i));
  return list;
}
function gradeOK(g, width) {
  const n = Math.ceil(g.length / 4);
  let last;
  for (let j = 0; j <= n; j++) {
    const x = g.a.x + ((g.b.x - g.a.x) * j) / n,
      z = g.a.z + ((g.b.z - g.a.z) * j) / n;
    const y = grade(x, z),
      dx = g.c * width * 0.5,
      dz = -g.s * width * 0.5;
    if (j && Math.abs(y - last) > (0.16 * g.length) / n + 0.02) return false;
    if (Math.abs(grade(x + dx, z + dz) - grade(x - dx, z - dz)) > 0.19 * width + 0.04) return false;
    last = y;
  }
  return true;
}
function widthFor(g) {
  const nominal = g.metres >= 14 ? 14 : g.metres >= 8 ? 7 : g.metres >= 5 ? 5 : 3.5;
  let w = Math.min(nominal, g.from?.width || 100, g.to?.width || 100);
  if (nominal === 14 && !g.from?.width && !g.to?.width) w = 7;
  return Math.round(w * 10);
}
const coords = ({ a, b }, x, z) => [
  Math.round((a.x - x) * 10),
  Math.round((a.z - z) * 10),
  Math.round((b.x - x) * 10),
  Math.round((b.z - z) * 10),
];
export function surfaceOverlaps(overlay, near) {
  const { x, z, c, s, w, d, kind } = overlay;
  const candidates = near(overlay, overlay.streetWalk ? 6.2 : 0.5);
  let centre = -Infinity,
    hit = 0,
    deep = 0,
    covered = 0;
  // Use both longitudinal ends as well as the centre. A long diagonal
  // footpath crossing a street may have both ends outside the asphalt.
  for (const u of [-0.83, 0, 0.83])
    for (const v of [-0.83, 0, 0.83]) {
      let depth = -Infinity;
      for (const r of candidates) {
        const dx = x + u * w * c + v * d * s - r.x,
          dz = z - u * w * s + v * d * c - r.z;
        depth = Math.max(
          depth,
          Math.min(r.w - Math.abs(dx * r.c - dz * r.s), r.d + 0.46 - Math.abs(dx * r.s + dz * r.c)),
        );
      }
      if (!u && !v) centre = depth;
      if (depth > 0.26) hit++;
      if (depth > 0.74) deep++;
      if (depth > -0.08) covered++;
    }
  // Raised 2 x 5 m sidewalk pieces placed at 10 m intervals flicker
  // against the graded shoulder. Only use the continuous terrain footway
  // when all three samples follow a parallel, at-grade road edge.
  if (
    overlay.streetWalk &&
    [-0.85, 0, 0.85].every((t) =>
      candidates.some((r) => {
        if (Math.abs(r.c * c + r.s * s) < 0.95) return false;
        const dx = x + t * d * s - r.x,
          dz = z + t * d * c - r.z;
        return (
          Math.abs(dx * r.s + dz * r.c) < r.d + 0.54 &&
          Math.abs(dx * r.c - dz * r.s) < r.w + (r.w >= 7 && d > 2 ? 6.1 : 2.15)
        );
      }),
    )
  )
    return true;
  if (kind === 1) return centre > 0.1 || (hit >= 2 && deep > 0);
  if (kind === 3) return centre > 0.24 && hit >= 3;
  return covered === 9;
}

export function compile({ tiles, extra, water, lots, stats }) {
  const other = lotIndex([...extra, ...water]);
  const candidate = [],
    rejected = { long: 0, grade: 0, barrier: 0, short: 0 };
  const all = [];
  for (const tile of tiles.values()) {
    const open = gaps(tile, records(tile.pavement));
    all.push(...open);
    for (const gap of open) {
      const g = supportedEnds(gap, tile.clues);
      if (g.length > 155 && !(g.support >= 4 && g.from && g.to)) {
        rejected.long++;
        continue;
      }
      // Previously one crossing, lamp or short bank vetoed an entire
      // street. Split the rejected interval and re-test each swept box,
      // retaining only fragments connected to the actual road network.
      function fit(part) {
        const width = widthFor(g);
        const r = coords(part, tile.x0, tile.z0);
        if (r[0] === r[2] && r[1] === r[3]) {
          rejected.short++;
          return;
        }
        const q = area(part.a, part.b);
        const obstacles = [...lots(q, 9), ...other(q, 9)];
        let reason = "grade";
        const minimum = Math.max(26, Math.round(width * 0.62));
        for (let w = width; w >= minimum; w = Math.max(minimum, w - 3)) {
          const row = [...r, w];
          const panel = box(roadInfill(tile.x0, tile.z0, row));
          panel.d += 0.46;
          if (gradeOK(part, w * 0.1)) {
            reason = "barrier";
            if (!obstacles.some((b) => penetration(panel, b, 0.23))) {
              candidate.push({ ...part, row, panel });
              return;
            }
          }
          if (w === minimum) break;
        }
        if (part.length < 4) {
          rejected[reason]++;
          return;
        }
        const mid = { x: (part.a.x + part.b.x) / 2, z: (part.a.z + part.b.z) / 2 };
        fit({ ...part, b: mid, to: undefined, length: part.length / 2 });
        fit({ ...part, a: mid, from: undefined, length: part.length / 2 });
      }
      fit(g);
    }
  }
  const keep = connectedApproaches(candidate);
  const output = {},
    byZone = {};
  let fringe = 0;
  for (const g of keep) {
    const tile = tiles.get(g.key);
    byZone[tile.zone] ??= { pieces: 0, metres: 0 };
    byZone[tile.zone].pieces++;
    byZone[tile.zone].metres += g.length;
    const { x, z, c, s, w, d } = g.panel;
    const rx = Math.abs(c) * w + Math.abs(s) * d + 4.1,
      rz = Math.abs(c) * d + Math.abs(s) * w + 4.1;
    for (let i = tile.i - 1; i <= tile.i + 1; i++)
      for (let j = tile.j - 1; j <= tile.j + 1; j++) {
        const t = tiles.get("c" + i + "_" + j);
        if (!t || t.x0 > x + rx || t.x0 + 400 < x - rx || t.z0 > z + rz || t.z0 + 400 < z - rz) continue;
        if (t !== tile) fringe++;
        const dest = (output[t.key] ??= []);
        dest.push(...coords(g, t.x0, t.z0), g.row[4]);
      }
  }
  for (const r of Object.values(byZone)) r.metres = Math.round(r.metres * 10) / 10;
  const remaining = [],
    clear = {},
    retired = [0, 0, 0, 0];
  let checked = 0;
  for (const tile of tiles.values()) {
    if (!tile.overlays.length) continue;
    const near = lotIndex([
      ...records(tile.pavement),
      ...records(roadInfill(tile.x0, tile.z0, output[tile.key] ?? [])),
    ]);
    const hidden = new Set();
    for (const overlay of tile.overlays) {
      checked++;
      if (!surfaceOverlaps(overlay, near)) continue;
      retired[overlay.kind - 1]++;
      hidden.add(overlay.id);
    }
    for (const overlay of tile.overlays) if (hidden.has(overlay.id)) assert.ok(surfaceOverlaps(overlay, near));
    if (hidden.size) clear[tile.key] = [...hidden].sort((a, b) => a - b);
  }
  for (const t of tiles.values()) {
    const rows = output[t.key];
    if (!rows) {
      remaining.push(...all.filter((g) => g.key === t.key));
      continue;
    }
    const surface = roadInfill(t.x0, t.z0, rows);
    assert.ok(surface.every(Number.isFinite));
    const extras = records(surface);
    for (const p of extras) {
      p.d += 0.46;
      assert.ok(![...lots(p, 1), ...other(p, 1)].some((b) => penetration(p, b, 0.219)), t.key);
      p.d -= 0.46;
    }
    remaining.push(...gaps(t, [...records(t.pavement), ...extras]));
  }
  const report = {
    ...stats,
    overlaysChecked: checked,
    retired: { paving: retired[0], tar: retired[1], kerb: retired[2], asphalt: retired[3] },
    uncoveredBeforeMetres: measure(all),
    uncoveredAfterMetres: measure(remaining),
    recoveredMetres: measure(keep),
    supportedByPaintOrPavers: keep.filter((g) => g.support).length,
    sections: keep.length,
    fringe,
    receivers: Object.keys(output).length,
    rejected: { ...rejected, unanchored: candidate.length - keep.length },
    byZone,
  };
  return { output, report, keep, remaining, clear };
}
function save(path, data) {
  const text =
    "{\n" +
    Object.entries(data)
      .map(([k, v]) => '  "' + k + '": ' + JSON.stringify(v))
      .join(",\n") +
    "\n}\n";
  if (process.argv.includes("--write")) writeFileSync(path, text);
  else assert.ok(readFileSync(path, "utf8") === text, path + " stale");
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const world = survey();
  const { output, report, clear } = compile(world);
  save("src/game/objects/streetOverlays.json", clear);
  save("src/game/objects/streetWidths.json", world.plan);
  save("src/engine/streetInfill.json", output);
  save("fleet/part6/w7/pavement.json", report);
  console.log(report);
}
