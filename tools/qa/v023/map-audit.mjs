// Offline scan of authored chunks using the runtime solvers. Links are
// proposals before neighbour fringes and the terrain obstacle veto.
import assert from "node:assert/strict";
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { Heightfield } from "../../../src/engine/heightfield.ts";
import { carriagewayLinks } from "../../../src/engine/roadJoints.ts";
import { fitTerraces } from "../../../src/game/objects/terraces.ts";
import { alignFrontages } from "../../../src/game/objects/frontage.ts";
const hf = new Heightfield(Uint8Array.from(readFileSync("public/world/heightmap.bin")).buffer, 1024, 8000);
const root = "public/assets/objects/catalog/";
const read = (p) => JSON.parse(readFileSync(p, "utf8"));
const recipes = new Map();
for (const f of readdirSync(root, { recursive: true }).sort()) {
  if (!f.endsWith(".json")) continue;
  const { id, bbox, tags, parts } = read(root + f);
  if (id) recipes.set(id, { id, bbox, tags, slab: id.startsWith("roads.seg.") ? parts[0].size : null });
}
function bake({ chunk: key, placements }) {
  const groups = [];
  for (const [recipeId, ps] of Map.groupBy(placements, (p) => p.ref)) {
    const count = ps.length,
      matrices = new Float32Array(16 * count),
      sources = new Uint32Array(count);
    ps.forEach(({ pos, rotY = 0, scale = 1, src }, i) => {
      const [x, y, z] = Array.isArray(scale) ? scale : [scale, scale, scale],
        a = (rotY * Math.PI) / 180,
        c = Math.cos(a),
        s = Math.sin(a);
      matrices.set([x * c, 0, -x * s, 0, 0, y, 0, 0, z * s, 0, z * c, 0, ...pos, 1], 16 * i);
      const match = /^(rd|b)(\d+)$/.exec(src);
      if (match) sources[i] = +match[2] + 1 + (match[1] === "rd" ? 0x80000000 : 0);
    });
    groups.push({ recipeId, matrices, sources, count });
  }
  return { key, layers: [{ groups, sphere: [0, 0, 0, 300] }] };
}
// Check every member independently against its pre-solve transform.
// Report a representative position per site, including vertical-only fixes.
const moves = ["zone,chunk,source,member,count,x,y,z,dx,dy,dz"];
function inspect(zone, chunk, originals) {
  const sites = new Map();
  for (const group of chunk.layers[0].groups) {
    const before = originals.get(group);
    for (let i = 0; i < group.count; i++) {
      const k = 16 * i + 12;
      const offset = [0, 1, 2].map((j) => group.matrices[k + j] - before[k + j]);
      const id = group.sources[i];
      if (!id || id >= 0x80000000) {
        assert.ok(offset.every((x) => x === 0));
        continue;
      }
      const site = sites.get(id);
      if (site) {
        assert.ok(offset.every((x, j) => Math.abs(x - site.offset[j]) < 0.0003));
        site.count++;
      } else {
        sites.set(id, { offset, count: 1, member: group.recipeId, pos: Array.from(before.slice(k, k + 3)) });
      }
    }
  }
  for (const [id, { offset, count, member, pos }] of sites) {
    if (offset.every((x) => x === 0)) continue;
    assert.ok(Math.hypot(offset[0], offset[2]) <= 2 && Math.abs(offset[1]) <= 0.761);
    moves.push(
      [zone, chunk.key, "b" + (id - 1), member, count, ...[...pos, ...offset].map((n) => n.toFixed(4))].join(
        ",",
      ),
    );
  }
}
// Horizontal distance from the door pivot to the nearest surviving wall
// rectangle of the same site. This is a clearance proxy, not a collision
// test for the carved frame, pillars, stairs or legacy decorative backing.
const doors = ["zone,chunk,source,beforePanels,afterPanels,afterWithCore"];
function doorAudit(zone, chunk) {
  if (!chunk.terraces) return;
  const groups = new Map();
  for (const g of chunk.layers[0].groups) {
    const wall = g.recipeId.startsWith("walls_gates.wall.");
    if (!wall && !g.recipeId.startsWith("doors.")) continue;
    const box = recipes.get(g.recipeId).bbox,
      m = g.matrices;
    for (let i = 0; i < g.count; i++) {
      const id = g.sources[i],
        k = i * 16;
      if (!chunk.terraces.has(id)) continue;
      if (!groups.has(id)) groups.set(id, { walls: [] });
      const site = groups.get(id);
      if (!wall) {
        site.door = { m, k };
        continue;
      }
      const sx = Math.hypot(m[k], m[k + 2]);
      site.walls.push({
        x: m[k + 12],
        z: m[k + 14],
        c: m[k] / sx,
        s: -m[k + 2] / sx,
        w: sx * box[0],
        d: Math.hypot(m[k + 8], m[k + 10]) * box[2],
      });
    }
  }
  for (const [id, { walls, door }] of groups) {
    if (!door) continue;
    const { m, k } = door;
    const ox = m[k + 12],
      oz = m[k + 14];
    const beforeX = originalDoors.get(m)[k + 12],
      beforeZ = originalDoors.get(m)[k + 14];
    const distance = (x, z) => (box) => {
      const dx = x - box.x,
        dz = z - box.z;
      return Math.hypot(
        Math.max(0, Math.abs(dx * box.c - dz * box.s) - box.w / 2),
        Math.max(0, Math.abs(dx * box.s + dz * box.c) - box.d / 2),
      );
    };
    const core = chunk.terraces.get(id).find((b) => b.finish === "core");
    const before = Math.min(...walls.map(distance(beforeX, beforeZ)));
    const after = Math.min(...walls.map(distance(ox, oz)));
    const supported = Math.min(after, distance(ox, oz)(core));
    assert.ok(Number.isFinite(before + after + supported));
    doors.push(
      [zone, chunk.key, "b" + (id - 1), before.toFixed(4), after.toFixed(4), supported.toFixed(4)].join(","),
    );
  }
}
const originalDoors = new WeakMap();
const world = "public/world/part2/",
  zones = {},
  total = {};
for (const zone of readdirSync(world)
  .filter((f) => /^z\d\d$/.test(f))
  .sort()) {
  const dir = world + zone + "/chunks/",
    stats = (zones[zone] = { chunks: 0, atGrade: 0, links: 0, wideLinks: 0 });
  for (const f of readdirSync(dir)
    .filter((f) => /^c\d+_\d+\.json$/.test(f))
    .sort()) {
    stats.chunks++;
    const chunk = bake(read(dir + f));
    const originals = new Map(chunk.layers[0].groups.map((g) => [g, g.matrices.slice()]));
    const result = alignFrontages(
      chunk,
      recipes,
      (x, z) => hf.groundMeshHeightAt(x, z),
      (boxes) => {
        const links = carriagewayLinks(boxes);
        stats.atGrade += boxes.length / 6;
        stats.links += links.length / 6;
        for (let i = 4; i < links.length; i += 6) if (links[i] >= 12) stats.wideLinks++;
        return links;
      },
    );
    inspect(zone, chunk, originals);
    for (const g of chunk.layers[0].groups)
      if (g.recipeId.startsWith("doors.")) originalDoors.set(g.matrices, g.matrices.slice());
    Object.assign(
      result,
      fitTerraces(chunk, recipes, (x, z) => hf.groundMeshHeightAt(x, z)),
    );
    doorAudit(zone, chunk);
    for (const [k, v] of Object.entries(result)) stats[k] = (stats[k] ?? 0) + v;
  }
  for (const [k, v] of Object.entries(stats)) total[k] = (total[k] ?? 0) + v;
}
assert.equal(total.chunks, 400);
if (process.argv[2]) writeFileSync(process.argv[2], moves.join("\n") + "\n");
assert.equal(total.doors, doors.length - 1);
if (process.argv[3]) writeFileSync(process.argv[3], doors.join("\n") + "\n");
console.log(JSON.stringify({ total, zones }, null, 2));
