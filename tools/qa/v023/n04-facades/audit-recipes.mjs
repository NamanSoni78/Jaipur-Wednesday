import { registerHooks } from "node:module";
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { finishElevations } from "../../../../src/game/objects/elevations.ts";
import { stripBuriedFaces, compactShell } from "../../../../src/game/objects/shellFaces.ts";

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
const { sourceGeometry } = await import("../../../../src/game/objects/sourceCity.ts");
hook.deregister();

const catalog = "public/assets/objects/catalog/";
const world = "public/world/part2/";
const decode = (p) => JSON.parse(readFileSync(p, "utf8"));

const counts = new Map();
const zoneCounts = new Map();
for (const zone of readdirSync(world).filter((z) => /^z\d\d$/.test(z))) {
  const dir = world + zone + "/chunks/";
  for (const f of readdirSync(dir).filter((f) => /^c\d+_\d+\.json$/.test(f))) {
    for (const { ref } of decode(dir + f).placements) {
      counts.set(ref, (counts.get(ref) ?? 0) + 1);
      if (!zoneCounts.has(ref)) zoneCounts.set(ref, new Set());
      zoneCounts.get(ref).add(zone);
    }
  }
}

const rows = [];
for (const f of readdirSync(catalog, { recursive: true }).sort()) {
  if (!f.endsWith(".json")) continue;
  const r = decode(catalog + f);
  const inst = counts.get(r.id) ?? 0;
  if (!inst || !r.bbox || r.bbox[1] < 4) continue;
  const isBuilding =
    r.tags?.includes("building") ||
    /\.(building|bldg|bazaar|residential|house|shophouse|apartment)\./.test(r.id);
  if (!isBuilding) continue;
  const excluded = /palace|temple|monument|haveli_arch|fort\.|mosque|landmark|station|bridge|shrine|tower|gatehouse/.test(
    r.id,
  );
  const paneIdx = r.materials.findIndex(
    (m) => m.emissive && !m.transparent && !/sign|neon|led_|lightbox/.test(m.tex ?? ""),
  );
  const lodStats = [];
  for (let lod = 0; lod < 3; lod++) {
    const gRaw = sourceGeometry(r, lod, 1).opaque;
    if (!gRaw) {
      lodStats.push(null);
      continue;
    }
    const rawTris = gRaw.index.count / 3;
    const rawVerts = gRaw.attributes.position.count;
    const gPipe = gRaw.clone();
    const stripped = stripBuriedFaces(gPipe, (lod === 0 ? r.parts : lod === 1 ? (r.lod1?.length ? r.lod1 : r.parts) : (r.lod2?.length ? r.lod2 : r.lod1?.length ? r.lod1 : r.parts)));
    const afterStripTris = gPipe.index.count / 3;
    finishElevations(gPipe, r, 1);
    const afterElevTris = gPipe.index.count / 3;
    const addedTris = afterElevTris - afterStripTris;
    const compactedVerts = stripped ? compactShell(gPipe) : 0;
    lodStats.push({
      rawTris,
      rawVerts,
      stripped,
      afterStripTris,
      addedTris,
      finalTris: gPipe.index.count / 3,
      finalVerts: gPipe.attributes.position.count,
      compactedVerts,
    });
  }
  rows.push({
    id: r.id,
    inst,
    zones: zoneCounts.get(r.id).size,
    bbox: r.bbox.map((v) => +v.toFixed(2)),
    excluded,
    paneIdx,
    matCount: r.materials.length,
    mats: r.materials.map((m) => m.tex ?? m.color ?? (m.emissive ? "emissive" : "plain")),
    lod: lodStats,
  });
}

rows.sort((a, b) => b.inst - a.inst);
console.log(`Total placed building recipes (h>=4m): ${rows.length}`);
console.log(`Excluded by landmark/tower regex: ${rows.filter((r) => r.excluded).length}`);
console.log(`Eligible (not excluded): ${rows.filter((r) => !r.excluded).length}`);
console.log(`Eligible with paneIdx >= 0: ${rows.filter((r) => !r.excluded && r.paneIdx >= 0).length}`);
console.log(`Eligible with paneIdx < 0: ${rows.filter((r) => !r.excluded && r.paneIdx < 0).length}`);

console.log("\n=== TOP 25 MOST-PLACED ELIGIBLE RECIPES ===");
for (const r of rows.filter((x) => !x.excluded).slice(0, 25)) {
  const l0 = r.lod[0], l1 = r.lod[1], l2 = r.lod[2];
  console.log(
    `${String(r.inst).padStart(5)}x | ${r.id.padEnd(45)} | bbox=${JSON.stringify(r.bbox).padEnd(18)} | pane=${String(r.paneIdx).padStart(2)} | L0:${l0?.rawTris}->${l0?.afterStripTris}(+${l0?.addedTris}) L1:${l1?.rawTris}->${l1?.afterStripTris}(+${l1?.addedTris}) L2:${l2?.rawTris}->${l2?.afterStripTris}(+${l2?.addedTris})`,
  );
}

console.log("\n=== RAMGANJ & LANDMARK NEGATIVE CONTROLS ===");
for (const r of rows.filter((x) => /ramganj|hawa|palace|temple|fort|mosque|monument|tower/.test(x.id)).slice(0, 15)) {
  const l0 = r.lod[0], l1 = r.lod[1], l2 = r.lod[2];
  console.log(
    `${String(r.inst).padStart(5)}x | excl=${r.excluded ? "Y" : "N"} | ${r.id.padEnd(45)} | bbox=${JSON.stringify(r.bbox).padEnd(18)} | L0:${l0?.rawTris}(+${l0?.addedTris}) L1:${l1?.rawTris}(+${l1?.addedTris}) L2:${l2?.rawTris}(+${l2?.addedTris})`,
  );
}

// Aggregate triangle budget across all placements per LOD
console.log("\n=== AGGREGATE TRIANGLES ACROSS ALL ELIGIBLE PLACEMENTS (with stripBuriedFaces) ===");
for (let lod = 0; lod < 3; lod++) {
  let rawT = 0, stripT = 0, addedT = 0, finalT = 0, affected = 0, sitesAffected = 0;
  for (const r of rows) {
    if (r.excluded || !r.lod[lod]) continue;
    rawT += r.inst * r.lod[lod].rawTris;
    stripT += r.inst * r.lod[lod].afterStripTris;
    addedT += r.inst * r.lod[lod].addedTris;
    finalT += r.inst * r.lod[lod].finalTris;
    if (r.lod[lod].addedTris > 0) {
      affected++;
      sitesAffected += r.inst;
    }
  }
  console.log(
    `LOD ${lod}: raw=${rawT.toLocaleString()} afterStrip=${stripT.toLocaleString()} added=${addedT.toLocaleString()} (${((100 * addedT) / rawT).toFixed(2)}% of raw, ${((100 * addedT) / stripT).toFixed(2)}% of stripped) | affectedRecipes=${affected} sites=${sitesAffected.toLocaleString()}`,
  );
}
