// Exercise the fallback interpreter with the same indexed buffers as the
// browser. Node strips TS but does not resolve Next's extensionless imports.
import { registerHooks } from "node:module";
import { readFileSync, readdirSync, existsSync } from "node:fs";
import assert from "node:assert/strict";
import { seatArchFaces } from "../../../src/game/objects/archFaces.ts";
const hook = registerHooks({
  resolve(path, ctx, next) {
    if (
      path.startsWith("./") &&
      ctx.parentURL?.includes("/src/game/objects/") &&
      existsSync(new URL(path + ".ts", ctx.parentURL))
    )
      return next(path + ".ts", ctx);
    return next(path, ctx);
  },
});
const { sourceGeometry } = await import("../../../src/game/objects/sourceCity.ts");
hook.deregister();
const catalog = "public/assets/objects/catalog/",
  world = "public/world/part2/";
const decode = (p) => JSON.parse(readFileSync(p, "utf8"));
const counts = new Map(),
  districts = new Map();
for (const zone of readdirSync(world).filter((z) => /^z\d\d$/.test(z))) {
  const dir = world + zone + "/chunks/";
  const local = new Map();
  districts.set(zone, local);
  for (const f of readdirSync(dir).filter((f) => /^c\d+_\d+\.json$/.test(f))) {
    for (const { ref } of decode(dir + f).placements) {
      counts.set(ref, (counts.get(ref) ?? 0) + 1);
      local.set(ref, (local.get(ref) ?? 0) + 1);
    }
  }
}
const summary = {};
const touched = new Set();
for (const f of readdirSync(catalog, { recursive: true }).sort()) {
  if (!f.endsWith(".json")) continue;
  const recipe = decode(catalog + f);
  if (!counts.has(recipe.id) || !recipe.parts?.some((p) => p.op === "extrude")) continue;
  for (let lod = 0; lod < 3; lod++) {
    const g = sourceGeometry(recipe, lod, 1).opaque;
    if (!g) continue;
    const idx = g.index.array.slice();
    const repairs = seatArchFaces(g, recipe.id);
    if (!repairs) continue;
    assert.equal(idx.length, g.index.count);
    const a = (summary[lod] ??= { recipes: 0, pairs: 0, placements: 0, classes: {} });
    a.recipes++;
    a.pairs += repairs;
    a.placements += counts.get(recipe.id);
    const key = recipe.id.split(".")[0];
    a.classes[key] = (a.classes[key] ?? 0) + repairs;
    const { position: p, normal: n } = g.attributes;
    for (let j = 0; j < idx.length; j += 3) {
      const [s, t, r] = g.index.array.subarray(j, j + 3);
      if (s === idx[j] && t === idx[j + 1] && r === idx[j + 2]) continue;
      const e = [0, 1, 2].map((i) => p.getComponent(t, i) - p.getComponent(s, i));
      const v = [0, 1, 2].map((i) => p.getComponent(r, i) - p.getComponent(s, i));
      const area = e.reduce(
        (sum, x, i) => sum + n.getComponent(s, (i + 2) % 3) * (x * v[(i + 1) % 3] - e[(i + 1) % 3] * v[i]),
        0,
      );
      assert.ok(area > 0, recipe.id + " " + j + " " + area);
    }
    for (const [zone, items] of districts) if (items.has(recipe.id)) touched.add(zone);
    g.dispose();
  }
}
console.log(JSON.stringify({ districts: touched.size, levels: summary }, null, 2));
