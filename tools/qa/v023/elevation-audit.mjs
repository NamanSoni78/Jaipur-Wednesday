// Exercise the fallback interpreter with the same indexed buffers as the
// browser. Node strips TS but does not resolve Next's extensionless imports.
import { registerHooks } from "node:module";
import { readFileSync, readdirSync, existsSync, writeFileSync } from "node:fs";
import assert from "node:assert/strict";
import { finishElevations } from "../../../src/game/objects/elevations.ts";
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
const summary = [];
for (const f of readdirSync(catalog, { recursive: true }).sort()) {
  if (!f.endsWith(".json")) continue;
  const r = decode(catalog + f);
  if (
    !counts.has(r.id) ||
    !r.bbox ||
    r.bbox[1] < 4 ||
    !(
      r.tags?.includes("building") ||
      /\.(building|bldg|bazaar|residential|house|shophouse|apartment)\./.test(r.id)
    )
  )
    continue;
  for (let lod = 0; lod < 3; lod++) {
    const g = sourceGeometry(r, lod, 1).opaque;
    if (!g) continue;
    const initial = g.index.count / 3;
    const y = g.attributes.position.array.slice();
    finishElevations(g, r, 1);
    const count = g.index.count / 3;
    const { position, normal, aStyle, uv } = g.attributes;
    assert.ok(count <= initial * 1.035 + 1e-6, r.id);
    assert.ok(
      [normal, uv, aStyle].every((a) => a.count === position.count),
      r.id,
    );
    assert.ok(
      g.index.array.every((i) => i < position.count),
      r.id,
    );
    assert.ok(position.array.every(Number.isFinite), r.id);
    for (let k = y.length / 3; k < position.count; k++) assert.ok(r.materials[aStyle.getX(k) - 1]);
    const extended = y.some((n, i) => n !== position.array[i]);
    finishElevations(g, r, 1);
    assert.equal(count, g.index.count / 3);
    summary.push({ id: r.id, lod, initial, added: count - initial, extended, instances: counts.get(r.id) });
  }
}
for (let lod = 0; lod < 3; lod++) {
  const rows = summary.filter((r) => r.lod === lod);
  const withWindows = rows.filter((r) => r.added > 0);
  const withPlinth = rows.filter((r) => r.extended);
  const sites = (a) => a.reduce((sum, r) => sum + r.instances, 0);
  console.log(
    JSON.stringify({
      lod,
      recipes: rows.length,
      windows: withWindows.length,
      windowSites: sites(withWindows),
      plinths: withPlinth.length,
      plinthSites: sites(withPlinth),
      maxTrianglePct: Math.max(...rows.map((r) => (100 * r.added) / r.initial)),
    }),
  );
}

// Each row evaluates one detail level for the entire zone. The renderer
// selects levels per instance. Summing levels would triple-count sites.
if (process.argv[2]) {
  const lines = [
    "zone,lod,eligiblePlacements,plinths,windowSites,addedBays,originalTriangles,addedTriangles",
  ];
  for (const [zone, local] of districts)
    for (const lod of [0, 1, 2]) {
      const agg = [0, 0, 0, 0, 0, 0];
      for (const r of summary) {
        if (r.lod !== lod) continue;
        const n = local.get(r.id) ?? 0;
        agg[0] += n;
        if (r.extended) agg[1] += n;
        if (r.added > 0) agg[2] += n;
        agg[3] += (n * r.added) / 4;
        agg[4] += n * r.initial;
        agg[5] += n * r.added;
      }
      lines.push([zone, lod, ...agg].join(","));
    }
  writeFileSync(process.argv[2], lines.join("\n") + "\n");
}
