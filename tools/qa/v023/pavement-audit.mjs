// node --experimental-strip-types tools/qa/v023/pavement-audit.mjs [--write]
// Regenerate street widths and sparse receiver infill from the licensed
// Jaipur centreline data already shipped in public/world/chunks.
import { writeFileSync, readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
import { survey, roadWay } from "./pavement-survey.mjs";
import { lotIndex } from "./overlap-audit.mjs";
import { connectedApproaches, supportedEnds, vacancies } from "./missing-streets.mjs";
import { contains } from "./house-fit.mjs";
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
// A contour road can have a gentle longitudinal profile but sit on an
// unusable cross-slope. Only cut an unoccupied corridor on the narrow
// access network. End ramps and the shoulder must fit inside the tile.
function benchOK(g, tile, obstacles) {
  if (g.cl !== 7 || g.metres !== 3.5 || g.length < 6 || g.length > 120) return false;
  const n = Math.ceil(g.length / 1.5);
  let previous;
  for (let i = 0; i <= n; i++) {
    const x = g.a.x + ((g.b.x - g.a.x) * i) / n,
      z = g.a.z + ((g.b.z - g.a.z) * i) / n;
    if (Math.min(x - tile.x0, z - tile.z0, tile.x0 + 400 - x, tile.z0 + 400 - z) < 4.5) return false;
    const h = grade(x, z);
    if (i && Math.abs(previous - h) > (0.16 * g.length) / n + 0.005) return false;
    for (const u of [-2.5, 2.5]) {
      if (Math.abs(grade(x + g.c * u, z - g.s * u) - h) > 1.08) return false;
    }
    previous = h;
  }
  const sweep = {
    x: (g.a.x + g.b.x) / 2,
    z: (g.a.z + g.b.z) / 2,
    c: g.c,
    s: g.s,
    w: 4.55,
    // The lateral bank extends beyond the tyre surface. At a dead end,
    // use the shorter end ramp and feather into protected footings.
    d: g.length / 2 + 2.75,
  };
  return !obstacles.some((b) => blocked(sweep, b, 0.23));
}
// Re-evaluate the actual union after the main pass. A new junction may
// now anchor a previously isolated road. Only use that evidence once.
// Where the ground rolls sharply across a residential road we also need
// a constrained grade line. Store the two heights with the terrain plan,
// not the pavement mask, so these cannot seed any further connections.
export function gradeLine(box, tile, grade) {
  const { x, z, c, s, w, d } = box;
  const reach = d - 0.46 - 0.2 * w;
  if (reach < 2 || reach > 45 || w > 2.5) return;
  const h = (v, u = 0) => grade(x + s * v + c * u, z + c * v - s * u);
  const low = Math.round(h(-reach) * 100),
    high = Math.round(h(reach) * 100);
  if (Math.abs(high - low) > 30 * reach) return;
  // A parabolic vertical curve through the measured mid-station. Bound
  // its steepest tangent (at either end) to a 15 percent grade.
  const allowance = Math.max(0, Math.floor((30 * reach - Math.abs(high - low)) / 4));
  const crown = Math.max(-allowance, Math.min(allowance, Math.round(h(0) * 100 - (low + high) / 2)));
  const steps = Math.ceil(2 * reach);
  for (let i = 0; i <= steps; i++) {
    const t = i / steps,
      v = (2 * t - 1) * reach;
    const a = x + s * v - tile.x0,
      b = z + c * v - tile.z0;
    if (Math.min(a, b, 400 - a, 400 - b) < 1.25) return;
    const y = (low + (high - low) * t + 4 * crown * t * (1 - t)) * 0.01;
    if (Math.abs(h(v) - y) > 1.32) return;
    for (const u of [-w, w]) if (Math.abs(h(v, u) - y) > 1.58) return;
  }
  return [low, high, crown];
}
// Short, already marked hillside lanes can follow a steep longitudinal
// grade. Require continuous evidence and check crossfall separately.
// A plausible nearby centreline on its own is insufficient.
export function paintedApproach(g, clues) {
  if (g.cl < 5 || g.cl > 6 || g.metres > 6 || g.length > 64) return false;
  const stations = [];
  for (const p of clues) {
    if (!p.mark || Math.abs(p.c * g.c + p.s * g.s) < 0.99) continue;
    const x = p.x - g.a.x,
      z = p.z - g.a.z;
    if (Math.abs(x * g.c - z * g.s) > 0.36) continue;
    const t = x * g.s + z * g.c;
    if (t >= -1 && t <= g.length + 1) stations.push(t);
  }
  stations.sort((a, b) => a - b);
  return (
    stations.length >= 2 &&
    stations.at(-1) - stations[0] >= 3.5 &&
    stations[0] < 6 &&
    g.length - stations.at(-1) < 6 &&
    stations.every((v, i) => !i || v - stations[i - 1] < 6.5)
  );
}
function steepApproach(g, w) {
  const n = Math.ceil(g.length);
  let previous = grade(g.a.x, g.a.z);
  for (let i = 0; i <= n; i++) {
    const x = g.a.x + (g.s * i * g.length) / n,
      z = g.a.z + (g.c * i * g.length) / n;
    const y = grade(x, z);
    if (Math.abs(previous - y) > (0.275 * g.length) / n + 0.001) return false;
    for (const sign of [-1, 1]) {
      const u = w * 0.5 * sign;
      if (Math.abs(grade(x + g.c * u, z - g.s * u) - y) > 0.16 * Math.abs(u) + 0.02) return false;
    }
    previous = y;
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
          Math.abs(dx * r.c - dz * r.s) < r.w + (kind === 5 ? 3.1 : r.w >= 7 && d > 2 ? 6.1 : 2.15)
        );
      }),
    )
  )
    return true;
  if (kind === 5) return false;
  if (kind === 1) return centre > 0.1 || (hit >= 2 && deep > 0);
  if (kind === 3) return centre > 0.24 && hit >= 3;
  return covered === 9;
}

// A concave lake or narrow diagonal canal can have a large dry area in
// its bounds. Require a clear perimeter and an exterior centre before
// accepting pavement anywhere in the bbox.
export function blocked(r, b, pad) {
  if (!penetration(r, b, pad)) return false;
  return !b.shoreline || b.shoreline.length < 3 || !contains(b.shoreline, r, pad + 0.12, false);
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
      if (g.length > 155 && g.cl > 4 && !(g.support >= 4 && g.from && g.to)) {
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
        // Where just the outer lip meets a wall, try an asymmetric
        // shoulder. Retain the surveyed centre and at least 0.8 m of
        // pavement on either side. Check the rounded polygon at grade.
        function tryPanel(w, offset) {
          const dx = part.c * offset,
            dz = -part.s * offset;
          const span = offset
            ? { ...part, a: { x: part.a.x + dx, z: part.a.z + dz }, b: { x: part.b.x + dx, z: part.b.z + dz } }
            : part;
          const row = [...coords(span, tile.x0, tile.z0), w];
          if (row[0] === row[2] && row[1] === row[3]) return false;
          const panel = box(roadInfill(tile.x0, tile.z0, row));
          panel.d += 0.46;
          if (!gradeOK(span, w * 0.1)) return false;
          reason = "barrier";
          if (obstacles.some((b) => blocked(panel, b, 0.23))) return false;
          candidate.push({ ...part, row, panel, offset, span });
          return true;
        }
        for (let w = width; w >= minimum; w = Math.max(minimum, w - 3)) {
          if (tryPanel(w, 0)) return;
          if (w === minimum) break;
        }
        const narrow = Math.max(26, Math.round(width * 0.48));
        for (const w of new Set([minimum, narrow])) {
          const edge = Math.min(0.82, w * 0.05 - 0.89, (width - w) * 0.05);
          if (w < minimum && tryPanel(w, 0)) return;
          for (const amount of [0.28, 0.54, 0.82]) {
            if (amount > edge + 0.001) break;
            if (tryPanel(w, amount) || tryPanel(w, -amount)) return;
          }
        }
        if (part === g && reason === "grade" && benchOK(part, tile, obstacles)) {
          const row = [...r, 35];
          const panel = box(roadInfill(tile.x0, tile.z0, row));
          panel.d += 0.46;
          candidate.push({ ...part, row, panel, offset: 0, span: part, bench: true });
          return;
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
  const benches = {},
    contours = {};
  const output = {},
    byZone = {};
  let fringe = 0;
  for (const g of keep) {
    const tile = tiles.get(g.key);
    if (g.bench) {
      const item = (benches[g.key] ??= { rows: [], guards: [] });
      item.rows.push(...g.row);
      // Keep the level verge only on stretches clear of nearby buildings
      // and protected features. Freestanding lamp posts follow the cut.
      const wide = { ...g.panel, w: 9, d: g.panel.d + 9 };
      const near = [...lots(wide, 1), ...other(wide, 1)];
      for (const b of near) {
        if ((b.w > 0.5 || b.d > 0.5 || b.shoreline) && blocked(wide, b, 0.23))
          item.guards.push([b.x, b.z, b.c, b.s, b.w, b.d]);
      }
    }
    append(g, tile);
  }
  function append(g, tile) {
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
        dest.push(...coords(g.span, t.x0, t.z0), g.row[4]);
      }
  }
  const secondary = [];
  for (const t of tiles.values()) {
    const original = records(t.pavement);
    const surface = [...original, ...records(roadInfill(t.x0, t.z0, output[t.key] ?? []))];
    const decks = lotIndex(original);
    for (const g of gaps(t, surface)) {
      if (g.cl > 6 || g.length > 92) continue;
      const paint = paintedApproach(g, t.clues);
      if (!g.from && !g.to && !paint) continue;
      const r = coords(g, t.x0, t.z0);
      if (r[0] === r[2] && r[1] === r[3]) continue;
      const q = area(g.a, g.b);
      const obstacles = [...lots(q, 12), ...other(q, 12)];
      const width = paint ? 50 : widthFor(g);
      const min = Math.max(26, Math.round(0.56 * width));
      for (const w of new Set([width, 50, 42, 35, 31, min])) {
        if (w > width || w < min) continue;
        const row = [...r, w];
        const panel = box(roadInfill(t.x0, t.z0, row));
        panel.d += 0.46;
        if (obstacles.some((o) => blocked(panel, o, 0.23))) continue;
        const flat = gradeOK(g, w * 0.1);
        let profile;
        const steep = !flat && paint && steepApproach(g, w * 0.1);
        if (!flat && !steep) {
          if (g.cl < 5 || g.metres > 6 || w < 31 || benches[g.key]) continue;
          profile = gradeLine(panel, t, grade);
          if (!profile) continue;
          // Keep the transition away from other rigid decks. End caps
          // share the original height at the surveyed contact.
          const inner = { ...panel, d: panel.d - 1.22 };
          if (decks(inner, 1).some((o) => penetration(inner, o, 0.08))) continue;
        }
        secondary.push({ ...g, row, span: g, offset: 0, panel, profile, steep });
        break;
      }
    }
  }
  for (const g of secondary) {
    const t = tiles.get(g.key);
    if (g.profile) {
      const item = (contours[g.key] ??= { rows: [], guards: [], levels: [] });
      const wide = { ...g.panel, w: 11, d: g.panel.d + 11 };
      for (const b of [...lots(wide, 1), ...other(wide, 1)]) {
        if ((b.w > 0.5 || b.d > 0.5 || b.shoreline) && blocked(wide, b, 0.23))
          item.guards.push([b.x, b.z, b.c, b.s, b.w, b.d]);
      }
      item.rows.push(...g.row);
      item.levels.push(...g.profile);
    }
    keep.push(g);
    append(g, t);
  }
  for (const r of Object.values(byZone)) r.metres = Math.round(r.metres * 10) / 10;
  const remaining = [],
    clear = {},
    retired = [0, 0, 0, 0, 0];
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
      assert.ok(![...lots(p, 1), ...other(p, 1)].some((b) => blocked(p, b, 0.219)), t.key);
      p.d -= 0.46;
    }
    remaining.push(...gaps(t, [...records(t.pavement), ...extras]));
  }
  const report = {
    ...stats,
    overlaysChecked: checked,
    retired: {
      paving: retired[0],
      tar: retired[1],
      kerb: retired[2],
      asphalt: retired[3],
      sidewalk: retired[4],
    },
    uncoveredBeforeMetres: measure(all),
    uncoveredAfterMetres: measure(remaining),
    recoveredMetres: measure(keep),
    supportedByPaintOrPavers: keep.filter((g) => g.support).length,
    sections: keep.length,
    reconnected: secondary.length,
    steep: secondary.filter((g) => g.steep).length,
    contoured: secondary.filter((g) => g.profile).length,
    benches: keep.filter((g) => g.bench).length,
    offsetShoulders: keep.filter((g) => g.offset).length,
    fringe,
    receivers: Object.keys(output).length,
    rejected: { ...rejected, unanchored: candidate.length - keep.length + secondary.length },
    byZone,
  };
  return { output, report, keep, remaining, clear, benches, contours };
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
  const { output, report, clear, benches, contours } = compile(world);
  save("src/engine/streetContours.json", contours);
  save("src/engine/roadBenches.json", benches);
  save("src/game/objects/streetOverlays.json", clear);
  save("src/game/objects/streetWidths.json", world.plan);
  save("src/engine/streetInfill.json", output);
  save("fleet/part6/w7/pavement.json", report);
  console.log(report);
}
