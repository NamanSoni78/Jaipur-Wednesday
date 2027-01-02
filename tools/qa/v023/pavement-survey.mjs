// Rebuild the same at-grade footprints and receiver masks as a fully
// resident map. Source road ordinals restart in each 400 metre chunk.
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import assert from "node:assert/strict";
import { fittedLots } from "./overlap-audit.mjs";
import { hf, recipes } from "./map-input.mjs";
import { surfaceKind, surfaceKey } from "../../../src/game/objects/streetSurface.ts";
import { fitRoadWidths } from "../../../src/game/objects/roadWidths.ts";
import { fitServiceEnds } from "../../../src/game/objects/serviceEnds.ts";
import { seatEntrances } from "../../../src/game/objects/entrances.ts";
import { fitThresholds } from "../../../src/game/objects/thresholds.ts";
import { streetDoors } from "../../../src/game/objects/streetDoors.ts";
import { sharedDeck } from "../../../src/game/objects/sharedDeck.ts";
import { dividedLanes } from "../../../src/engine/divided.ts";
import { markedRoads, setbackFixtures } from "../../../src/engine/markedRoads.ts";
import { footprint } from "../../../src/engine/contact.ts";
import { coverRoadJoints, junctionAprons, carriagewayLinks } from "../../../src/engine/roadJoints.ts";
const read = (p) => JSON.parse(readFileSync(p));
const avenues = read("src/engine/avenuePlan.json");
const profiles = read("src/game/objects/streetProfiles.json");
const turns = read("src/game/objects/streetTurns.json");
const grade = (x, z) => hf.groundMeshHeightAt(x, z);
const owner = (x, z) => "c" + Math.floor((x + 4000) / 400) + "_" + Math.floor((z + 4000) / 400);
const deci = (n) => Math.round(10 * n);

// The road identifier alone is insufficient. Adjacent parallel lanes,
// an elevated deck or an unrelated artist-authored road must stay put.
export function matchesLine(x, z, c, s, pts) {
  for (let n = 0; n + 3 < pts.length; n += 2) {
    const ax = pts[n] * 0.01,
      az = pts[n + 1] * 0.01,
      ex = pts[n + 2] * 0.01 - ax,
      ez = pts[n + 3] * 0.01 - az,
      d = Math.hypot(ex, ez);
    if (d < 0.5 || Math.abs((ez * c + ex * s) / d) < 0.975) continue;
    const u = Math.min(1, Math.max(0, ((x - ax) * ex + (z - az) * ez) / (d * d)));
    if (Math.hypot(x - ax - u * ex, z - az - u * ez) < 0.45) return true;
  }
  return false;
}

export function roadWay(line) {
  return (
    line && line.cl <= 7 && line.w >= 340 && !/\b(?:Metro (?:Orange|Pink) Line|Trail)\b/i.test(line.nm ?? "")
  );
}

function widths(chunk, { i, j, rd }) {
  const spans = new Map();
  for (const { groups } of chunk.layers)
    for (const g of groups) {
      const size = recipes.get(g.recipeId)?.slab;
      if (!size || !g.sources) continue;
      for (const id of g.sources) {
        const stats = spans.get(id) ?? { wide: 0, all: 0 };
        if (size[0] > 13) stats.wide += size[2];
        stats.all += size[2];
        spans.set(id, stats);
      }
    }
  const rows = [];
  for (const { groups } of chunk.layers)
    for (const g of groups) {
      const size = recipes.get(g.recipeId)?.slab;
      if (!size || size[0] < 7 || !g.sources) continue;
      const m = g.matrices;
      for (let a = 0; a < g.count; a++) {
        const ordinal = g.sources[a] - 0x80000001,
          line = rd[ordinal];
        if (!roadWay(line) || line.cl < 4 || line.w > 850) continue;
        const stats = spans.get(g.sources[a]);
        if (line.cl === 4 && stats.wide >= 0.8 * stats.all) continue;
        const k = 16 * a,
          x = m[k + 12],
          z = m[k + 14],
          scale = Math.hypot(m[k], m[k + 2]),
          w = size[0] * scale;
        if (w < 13.5 && (w < 6.75 || line.w > 500)) continue;
        if (Math.abs(m[k + 13] - grade(x, z)) >= 0.65 || Math.abs(scale - 1) > 0.01) continue;
        if (!matchesLine(x + 4000 - 400 * i, z + 4000 - 400 * j, m[k] / scale, -m[k + 2] / scale, line.pts))
          continue;
        rows.push([ordinal, deci(x), deci(z), deci(w), line.w >= 800 ? 70 : line.w >= 500 ? 50 : 35]);
      }
    }
  return rows;
}
export function survey(original = false, { inspect, paired = true } = {}) {
  const decks = paired && !original ? read("src/engine/deckPlans.json") : {};
  const tiles = new Map(),
    plan = {},
    extra = [],
    water = [];
  let changed = 0,
    all = 0,
    tracks = 0,
    rejected = 0;
  const lots = fittedLots((chunk, zone, source) => {
    const key = chunk.key;
    const data = JSON.parse(gunzipSync(readFileSync("public/world/chunks/" + key + ".json.gz")));
    const { i, j, rd, wa } = data;
    const x0 = i * 400 - 4000,
      z0 = j * 400 - 4000;
    for (const { p } of wa) {
      const xx = [],
        zz = [];
      for (let n = 0; n < p.length; n += 2) {
        xx.push(x0 + 0.01 * p[n]);
        zz.push(z0 + 0.01 * p[n + 1]);
      }
      const x = Math.min(...xx),
        z = Math.min(...zz),
        w = (Math.max(...xx) - x) / 2,
        d = (Math.max(...zz) - z) / 2;
      if (w > 0 && d > 0)
        water.push({ x: x + w, z: z + d, c: 1, s: 0, w, d, shoreline: xx.map((x, i) => ({ x, z: zz[i] })) });
    }
    fitServiceEnds(chunk, recipes, grade);
    seatEntrances(chunk, recipes, grade);
    if (avenues[key]) setbackFixtures(chunk, avenues[key], grade);
    const doors = fitThresholds(chunk, recipes, grade);
    streetDoors(chunk, profiles, turns[key], grade, doors);
    const edits = original ? [] : widths(chunk, data);
    const count = fitRoadWidths(chunk, recipes, edits, grade);
    if (count) plan[key] = edits;
    changed += count;
    rejected += edits.length - count;
    inspect?.(chunk, doors, source, zone);
    const deck = decks[key];
    if (deck) assert.ok(sharedDeck(chunk, deck, grade), key + " deck stale");
    const walks = new Set();
    const clues = [],
      protectedPads = new Set();
    // A few older tiles use 2 m pavers or a line of paint as the only
    // surviving indication of a mapped street. Distinguish explicitly
    // pedestrian surfaces from vehicle gap fills before using this evidence.
    for (const p of source.placements) {
      const mark = p.ref === "roads.mark.center_white_dash_5m";
      if (!mark && !surfaceKind(p.ref)) continue;
      const [xx, y, zz] = p.pos,
        x = Math.fround(xx),
        z = Math.fround(zz);
      const theta = ((p.rotY ?? 0) * Math.PI) / 180,
        c = Math.cos(theta),
        s = Math.sin(theta);
      const why = p.why ?? "";
      if (
        /walking path|jogging path|trek|trailhead|palace walkway|lakefront promenade|garden walkway/i.test(why)
      ) {
        protectedPads.add(surfaceKey(x, z, surfaceKind(p.ref)));
        const [w, , d] = recipes.get(p.ref).bbox;
        const scale = Array.isArray(p.scale) ? p.scale : [p.scale ?? 1, 1, p.scale ?? 1];
        extra.push({ x, z, c, s, w: (w * scale[0]) / 2, d: (d * scale[2]) / 2 });
        continue;
      }
      if (
        (/^rd\d+$/.test(p.src) || p.src === "new") &&
        /^roads\.footpath\.(kota|paver|red_oxide)_2x[25]m$/.test(p.ref) &&
        /^(Continuous .*?(pedestrian|sidewalk|footpath)|.*footpath slab bordering carriageway)|sidewalk (?:flanking|along)|footpath (?:flanking|along)/i.test(
          why,
        ) &&
        !/promenade|plaza|pilgrim|ramp|garden|trail|railway|temple|park |metro|tactile/i.test(why)
      )
        walks.add(surfaceKey(x, z, 1));
      const ordinal = /^rd(\d+)$/.exec(p.src);
      if (
        !mark &&
        (!ordinal ||
          !/galli|street module|asphalt|road surface|carriageway|roadbed|junction apron|road[- ]coverage/i.test(
            why,
          ))
      )
        continue;
      if (Math.abs(y - grade(x, z)) <= 0.55)
        clues.push({ x, z, c, s, mark, ordinal: ordinal ? +ordinal[1] : undefined });
    }
    const tile = { i, j, key, zone, x0, z0, rd, spans: [], fringe: [], blockers: [], overlays: [], clues };
    if (deck) tile.divided = dividedLanes(deck.sections).pavement;
    tiles.set(key, tile);
    tracks += rd.length;
    function add(x, z, c, s, w, d) {
      tile.spans.push(x, z, c, s, w, d);
      if (Math.min(x - x0, z - z0, 400 + x0 - x, 400 + z0 - z) < 0.5 * (w + d) + 65)
        tile.fringe.push(x, z, c, s, w, d);
    }
    // A sidewalk can be the sole lateral witness for a highway mark.
    // Retain it even when a different lane runs underneath the sidewalk.
    const anchors = [];
    for (const { groups } of chunk.layers)
      for (const group of groups) {
        if (group.recipeId !== "roads.mark.center_white_dash_5m") continue;
        const m = group.matrices;
        for (let k = 0; k < m.length; k += 16) {
          const len = Math.hypot(m[k], m[k + 2]);
          if (len > 0) anchors.push({ x: m[k + 12], z: m[k + 14], c: m[k] / len, s: -m[k + 2] / len });
        }
      }
    const marker = markedRoads(chunk, grade, true, avenues[key]);
    for (const layer of (marker?.visual ?? chunk).layers)
      for (const g of layer.groups) {
        const r = recipes.get(g.recipeId);
        if (!r) continue;
        const m = g.matrices;
        for (let k = 0; k < m.length; k += 16) {
          const x = m[k + 12],
            z = m[k + 14],
            y = m[k + 13];
          const sx = Math.hypot(m[k], m[k + 2]),
            sz = Math.hypot(m[k + 8], m[k + 10]);
          if (!sx || !sz) continue;
          const c = m[k] / sx,
            s = -m[k + 2] / sx;
          if (r.slab) {
            const w = r.slab[0] * sx,
              d = r.slab[2] * sz;
            if (Math.abs(y - hf.heightAt(x, z)) > 1.25) extra.push({ x, z, c, s, w: w / 2, d: d / 2 });
            else add(x, z, c, s, w, d);
            all++;
            continue;
          }
          const kind = surfaceKind(r.id);
          const src = g.sources?.[k / 16] ?? 0;
          if (
            kind === 5 &&
            anchors.some(
              (a) =>
                Math.abs(a.c * c + a.s * s) > 0.979 &&
                Math.abs((x - a.x) * a.s + (z - a.z) * a.c) < 11.1 &&
                Math.abs(Math.abs((x - a.x) * a.c - (z - a.z) * a.s) - 8.45) < 0.7,
            )
          )
            continue;
          if (
            kind &&
            (!src || src > 0x80000000) &&
            !protectedPads.has(surfaceKey(x, z, kind)) &&
            Math.abs(y - grade(x, z)) <= 0.65
          )
            tile.overlays.push({
              x,
              z,
              c,
              s,
              w: (r.bbox[0] * sx) / 2,
              d: (r.bbox[2] * sz) / 2,
              kind,
              id: surfaceKey(x, z, kind),
              streetWalk: kind === 5 || (kind === 1 && walks.has(surfaceKey(x, z, 1))),
            });
          const f = footprint(r, m, k);
          if (f && f.w >= 1 && f.d >= 1 && !r.id.includes("viaduct_pier")) tile.blockers.push(f);
          if (f && f.w > 0 && f.d > 0 && (Math.max(f.w, f.d) > 0.62 || r.id.startsWith("lights.post.")))
            extra.push(f);
          else if (
            r.bbox &&
            /\.bridge\.|\.rail\.|\.railway\.|ghat|\.plaza|promenade|\.pool\.|temple|\.lake\.|water\.apron|\.fountain\.|\.kiosk\.|\.gatehouse\.|\.statue\./.test(
              r.id,
            )
          )
            extra.push({ x, z, c, s, w: (r.bbox[0] * sx) / 2, d: (r.bbox[2] * sz) / 2 });
        }
      }
    for (const {
      axis: { x, z, c, s },
      length,
      width,
    } of marker?.spans ?? [])
      add(x, z, c, s, width ? width[0] + width[1] : 7.5, length);
  });
  assert.equal(tiles.size, 400);
  const blocked = (x, z, r) =>
    tiles.get(owner(x, z))?.blockers.some((f) => {
      const dx = x - f.x,
        dz = z - f.z;
      return Math.abs(dx * f.c - dz * f.s) < f.w + r && Math.abs(dx * f.s + dz * f.c) < f.d + r;
    });
  for (const tile of tiles.values()) {
    const spans = tile.spans.slice();
    for (let i = tile.i - 1; i <= tile.i + 1; i++)
      for (let j = tile.j - 1; j <= tile.j + 1; j++) {
        const other = tiles.get("c" + i + "_" + j);
        if (other && other !== tile) spans.push(...other.fringe);
      }
    const boxes = Float64Array.from(spans);
    const original = junctionAprons(coverRoadJoints(boxes));
    const links = carriagewayLinks(boxes, blocked);
    tile.pavement = new Float64Array(original.length + links.length + (tile.divided?.length ?? 0));
    tile.pavement.set(original);
    tile.pavement.set(links, original.length);
    if (tile.divided) tile.pavement.set(tile.divided, original.length + links.length);
  }
  return {
    tiles,
    lots,
    extra,
    water,
    plan,
    stats: { tiles: tiles.size, mappedRoads: tracks, slabs: all, changed, noKit: rejected },
  };
}
