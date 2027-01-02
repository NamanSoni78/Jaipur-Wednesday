import { readFileSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { gunzipSync } from "node:zlib";
import assert from "node:assert/strict";
import { lotFrame, contains, doorwayAxis, inscribe, insetHome } from "./house-fit.mjs";
import { survey } from "./pavement-survey.mjs";
import { recipes, hf } from "./map-input.mjs";
import { lotIndex } from "./overlap-audit.mjs";
import { collect } from "./verge-audit.mjs";
import { penetration } from "../../../src/game/objects/frontage.ts";
import { roadInfill } from "../../../src/engine/pavement.ts";
import { fitShells, shellWitness, wallPanel, structural } from "../../../src/game/objects/houseShell.ts";
const read = (p) => JSON.parse(readFileSync(p));
const infill = read("src/engine/streetInfill.json"),
  verge = read("src/game/objects/streetVerge.json");
const cm = (n) => Math.round(n * 100),
  grade = (x, z) => hf.groundMeshHeightAt(x, z);
const supported = /^z(04|05|07|09|15|23|25)$/;
const protectedId =
  /\.bldg\.|\.building\.|\.house\.|\.villa\.|\.shophouse\.|palace|station|landmark|school|\.hospital\.|mosque\.dome|\.temple\.|\.fort\.|\.shrine\./;
function kits(chunk, zone, candidates, placements) {
  if (!supported.test(zone)) return;
  const { i, j, b } = JSON.parse(gunzipSync(readFileSync("public/world/chunks/" + chunk.key + ".json.gz")));
  const homes = new Set(),
    frontages = new Set();
  for (const p of placements) {
    if (!/^b\d+$/.test(p.src) || !wallPanel.test(p.ref)) continue;
    const reason = p.why ?? "";
    if (
      /facade rebuilding plot|storey .*primary ground|masonry wall of 4-wall enclosed|footprint b\d+.*matching local facade rhythm|floor .*perimeter wall .*4-wall/i.test(
        reason,
      ) &&
      !/compound|gatehouse|boundary|garden|school|temple|mosque|fort |retaining|palace|hospital|commercial|shop|workshop|kiosk|hotel/i.test(
        reason,
      )
    )
      frontages.add(Number(p.src.slice(1)));
  }
  if (zone === "z05" || zone === "z07" || zone === "z09" || zone === "z15")
    for (const p of placements) {
      if (!/^b\d+$/.test(p.src) || !wallPanel.test(p.ref)) continue;
      if (
        /residential|house |dwelling|home |artisan home|labour colony/i.test(p.why ?? "") &&
        !/compound wall|boundary wall|school|mosque|temple|retaining|palace|hospital/i.test(p.why ?? "")
      )
        homes.add(Number(p.src.slice(1)));
    }
  const groups = new Map();
  for (const layer of chunk.layers)
    for (const g of layer.groups) {
      const m = g.matrices,
        r = recipes.get(g.recipeId);
      if (!r) continue;
      for (let n = 0; n < g.count; n++) {
        const id = (g.sources?.[n] ?? 0) - 1;
        if (id < 0 || !b[id] || chunk.terraces?.has(id + 1)) continue;
        const k = n * 16,
          x = m[k + 12],
          z = m[k + 14],
          y = m[k + 13],
          sx = Math.hypot(m[k], m[k + 2]),
          sz = Math.hypot(m[k + 8], m[k + 10]),
          sy = m[k + 5];
        const p = {
          x,
          z,
          y,
          c: m[k] / sx,
          s: -m[k + 2] / sx,
          w: (r.bbox[0] * sx) / 2,
          d: (r.bbox[2] * sz) / 2,
          h: r.bbox[1] * sy,
          id: g.recipeId,
        };
        const list = groups.get(id) ?? [];
        list.push(p);
        groups.set(id, list);
      }
    }
  for (const [id, parts] of groups) {
    if (parts.some(({ id }) => protectedId.test(id) || recipes.get(id).tags?.includes("building"))) continue;
    if (!parts.some((p) => wallPanel.test(p.id))) continue;
    if ((zone === "z09" || zone === "z15") && !homes.has(id)) continue;
    candidates.push({
      frontage: frontages.has(id) && b[id].h >= 340 && b[id].f >= 2,
      single: homes.has(id) && b[id].h >= 340,
      zone,
      key: chunk.key,
      id,
      x0: i * 400 - 4000,
      z0: j * 400 - 4000,
      parts,
      b: b[id],
    });
  }
}
export function compileHouses({ tiles, candidates, props, lots, water, entrances }) {
  const roads = [];
  for (const t of tiles.values())
    for (const a of [t.pavement, roadInfill(t.x0, t.z0, infill[t.key] ?? [])])
      for (let k = 0; k < a.length; k += 6) {
        const x = a[k],
          z = a[k + 1],
          w = a[k + 4] / 2,
          d = a[k + 5] / 2 + 0.46;
        if (Math.abs(x - t.x0 - 200) > 200 + w + d || Math.abs(z - t.z0 - 200) > 200 + w + d) continue;
        roads.push({ x, z, c: a[k + 2], s: a[k + 3], w, d, road: true });
      }
  const planted = props.map((p) => {
    const list = verge[p.key]?.[p.id];
    if (list)
      for (let k = 0; k < list.length; k += 5)
        if (p.src === list[k] && cm(p.x) === list[k + 1] && cm(p.z) === list[k + 2])
          return { ...p, x: list[k + 3] * 0.01, z: list[k + 4] * 0.01 };
    return p;
  });
  const avoid = lotIndex([...planted, ...water, ...entrances]),
    paved = lotIndex(roads);
  const counts = {},
    reject = {},
    chosen = [],
    blocks = new Map();
  const refused = (why) => (reject[why] = (reject[why] ?? 0) + 1);
  const local = (x, z) => Math.floor(x / 16) * 1024 + Math.floor(z / 16);
  function nearby(site) {
    const n = [];
    for (let i = -2; i <= 2; i++)
      for (let j = -2; j <= 2; j++) {
        const a = blocks.get(local(site.x, site.z) + i * 1024 + j);
        if (a) n.push(...a);
      }
    return n;
  }
  const eligible = candidates.filter(
    ({ zone, parts }) => supported.test(zone) && parts.some((p) => wallPanel.test(p.id)),
  );
  eligible.sort((a, b) => a.key.localeCompare(b.key, "en") || a.id - b.id);
  const queue = [...eligible];
  let inset = 0,
    facades = 0;
  // Reserve all previously accepted shells, projections and approaches
  // before testing any secondary candidate, including across tile seams.
  for (const candidate of queue) {
    const { key, id, parts, b, x0, z0, zone, single, frontage, second } = candidate;
    const walls = parts.filter((p) => wallPanel.test(p.id));
    if (!second && walls.length === 1 && frontage && !single) {
      queue.push({ ...candidate, single: true, second: true });
      continue;
    }
    if (
      (walls.length < 2 && !single) ||
      parts.some(
        (p) =>
          protectedId.test(p.id) ||
          /^(lights|heritage\.(?:mosque|fort|temple)|walls_gates\.gate\.fort|handmade_p5w)/.test(p.id),
      ) ||
      b.h < 275 ||
      b.mh > 30
    ) {
      refused("unsupported");
      continue;
    }
    const site = lotFrame(b.p, x0, z0);
    if (!site || site.w > 16 || site.d > 16) {
      refused("polygon");
      continue;
    }
    const anchor = {
      x: walls.reduce((v, p) => v + p.x, 0) / walls.length,
      z: walls.reduce((v, p) => v + p.z, 0) / walls.length,
    };
    const source = id + 1;
    const near = paved(site, 32);
    const facing = doorwayAxis(site, near, walls[0]);
    const obstacles = [
      ...lots(site, 1).filter((o) => !(o.chunk === key && o.source === source)),
      ...avoid(site, 1).filter((o) => !(o.key === key && o.src === source)),
      ...near.filter((r) => penetration(site, r, 1)),
      ...nearby(site),
    ];
    // Retry the same surveyed lot with a smaller span when the uphill
    // wall would be buried or the down-slope foundation left exposed.
    const low = Math.min(...walls.map((p) => p.y));
    let min,
      floor,
      fx,
      fz,
      attempts = 0;
    const roof = parts.filter((p) => p.id.startsWith("rooftop."));
    const accept = (box) => {
      attempts++;
      const { x, z, c, s, w, d } = box;
      fx = x + s * d;
      fz = z + c * d;
      floor = grade(fx, fz);
      if (Math.abs(low - floor) > 1.5) return false;
      min = floor;
      let max = floor;
      for (const u of [-w, 0, w])
        for (const v of [-d, 0, d]) {
          const y = grade(x + c * u + s * v, z - s * u + c * v);
          min = Math.min(min, y);
          max = Math.max(max, y);
          if (max - min > 1.45 || max - floor > 0.54) return false;
        }
      return true;
    };
    const r =
      (!second || (frontage && walls.length === 1) ? inscribe(facing, anchor, obstacles, accept) : undefined) ??
      (second ? insetHome(facing, anchor, obstacles, accept) : undefined);
    if (!r && !second) {
      queue.push({ ...candidate, second: true });
      continue;
    }
    if (!r) {
      refused(attempts ? "slope" : "noClearance");
      continue;
    }
    const height = Math.max(...walls.map((p) => p.y + p.h - floor));
    const levels = Math.max(
      1,
      Math.min(b.f ?? 1, 3, single && walls.length === 1 ? (b.f ?? 1) : Math.round(height / 2.23)),
    );
    const rise = Math.round(100 * Math.max(2.84, Math.min(3.54, (b.h * 0.01) / Math.max(1, b.f ?? 1))));
    if (
      roof.some(
        (p) => 2 * p.w > 2 * r.w + 0.02 || 2 * p.d > 2 * r.d + 0.02 || Math.hypot(p.x - r.x, p.z - r.z) > 8.6,
      )
    ) {
      refused("roof");
      continue;
    }
    const checksum = parts.reduce((n, p) => n + shellWitness(p.id, p.x, p.y, p.z), 0) & 65535;
    const front = { x: fx + 0.86 * r.s, z: fz + 0.86 * r.c, s: r.s, c: r.c, w: Math.min(1.2, r.w), d: 0.86 };
    const clear = !obstacles.some((f) => !f.road && penetration(front, f, 0.16));
    const arc = parts.some((p) => p.id.startsWith("heritage.haveli.court.corner."));
    const extent = arc ? 0.31 : 0.19;
    const ledge = { x: fx + extent * r.s, z: fz + extent * r.c, s: r.s, c: r.c, w: r.w, d: extent };
    const shade = !obstacles.some((f) => penetration(ledge, f, 0.14));
    const entry =
      clear &&
      [-0.7, 0.7].every(
        (u) => Math.abs(grade(fx + u * r.c + 0.8 * r.s, fz - u * r.s + 0.8 * r.c) - floor) < 0.14,
      );
    const flags =
      (shade ? 1 : 0) + (entry ? 2 : 0) + (roof.some((p) => p.id.startsWith("rooftop.parapet.")) ? 4 : 0);
    const row = [
      source,
      parts.length,
      checksum,
      cm(r.x - x0),
      cm(r.z - z0),
      r.yaw,
      cm(2 * r.w),
      cm(2 * r.d),
      cm(floor),
      cm(min - 0.31),
      rise,
      levels,
      flags,
    ];
    const record = { ...r, row, zone, key, source, poly: site.poly, parts, front, ledge };
    if (second) {
      inset++;
      if (frontage && walls.length === 1) facades++;
    }
    chosen.push(record);
    const list = blocks.get(local(r.x, r.z)) ?? [];
    list.push(r);
    if (shade) list.push(ledge);
    if (entry) list.push(front);
    blocks.set(local(r.x, r.z), list);
    const stats = (counts[zone] ??= { homes: 0, panels: 0, rooftop: 0, entries: 0, shades: 0 });
    stats.homes++;
    stats.panels += parts.filter((p) => structural.test(p.id)).length;
    stats.rooftop += roof.length;
    if (entry) stats.entries++;
    if (shade) stats.shades++;
  }
  const completed = lotIndex(chosen),
    output = {};
  for (const r of chosen) {
    assert.ok(contains(r.poly, r, 0.12));
    assert.ok(!paved(r, 0.2).some((f) => penetration(r, f, 0.16)), r.key + " road");
    assert.ok(!completed(r, 0.2).some((f) => penetration(r, f, 0.16)), r.key + " adjacent shell");
    assert.ok(
      !lots(r, 0.2).some((f) => !(f.chunk === r.key && f.source === r.source) && penetration(r, f, 0.16)),
      r.key + " existing house",
    );
    (output[r.key] ??= []).push(r.row);
  }
  const sum = (k) => Object.values(counts).reduce((n, v) => n + v[k], 0);
  const report = {
    surveyed: eligible.length,
    inset,
    facades,
    tiles: Object.keys(output).length,
    fitted: chosen.length,
    panels: sum("panels"),
    roofFixtures: sum("rooftop"),
    entrances: sum("entries"),
    shades: sum("shades"),
    counts,
    reject,
  };
  return { report, output, chosen };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const props = [],
    entrances = [],
    candidates = [],
    chunks = [];
  const world = survey(false, {
    inspect: (chunk, doors, source, zone) => {
      collect(chunk, doors, source, props, entrances);
      if (!supported.test(zone)) return;
      kits(chunk, zone, candidates, source.placements);
      chunks.push(chunk);
    },
  });
  const { output, report } = compileHouses({ ...world, candidates, props, entrances });
  let applied = 0,
    entries = 0;
  for (const chunk of chunks) {
    const rows = output[chunk.key];
    if (!rows) continue;
    const { x0, z0 } = world.tiles.get(chunk.key);
    const result = fitShells(chunk, recipes, rows, x0, z0, true);
    assert.equal(result?.count, rows.length, chunk.key + " missing source");
    applied += result.count;
    entries += result.entries.length;
    const seen = new Set();
    for (const entry of result.entries) {
      assert.ok(!seen.has(entry.key));
      seen.add(entry.key);
      assert.ok(Math.abs(Math.hypot(entry.nx, entry.nz) - 1) < 1e-7);
    }
    assert.ok(result.walls.every((w) => w.w > 0 && w.d > 0 && w.h > 0));
    const far = fitShells(chunk, recipes, rows, x0, z0, false);
    assert.deepEqual(far.entries, result.entries);
  }
  assert.equal(applied, report.fitted);
  assert.equal(entries, report.entrances);
  for (const [file, obj] of [
    ["src/game/objects/housePlans.json", output],
    ["fleet/part6/w7/house-shells.json", report],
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
