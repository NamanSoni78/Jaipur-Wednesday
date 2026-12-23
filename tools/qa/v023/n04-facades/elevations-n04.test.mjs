import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { registerHooks } from "node:module";
import * as T from "three";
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

function loadRecipe(relPath) {
  return JSON.parse(readFileSync("public/assets/objects/catalog/" + relPath, "utf8"));
}

function checkGeometryContract(g, recipe, base, initialIdx) {
  const { position, normal, uv, aStyle } = g.attributes;
  const idx = g.index.array;
  assert.equal(idx.length % 6, 0, `${recipe.id}: index count must stay a multiple of 6 for preparePanes`);
  assert.equal(normal.count, position.count);
  assert.equal(uv.count, position.count);
  assert.equal(aStyle.count, position.count);
  assert.ok(position.array.every(Number.isFinite), `${recipe.id}: finite positions`);
  assert.ok(normal.array.every(Number.isFinite), `${recipe.id}: finite normals`);
  assert.ok(idx.length <= initialIdx * 1.035 + 1e-6, `${recipe.id}: within 3.5% triangle budget`);
  const pt = (i) => new T.Vector3().fromBufferAttribute(position, i);
  for (let i = initialIdx; i < idx.length; i += 3) {
    const a = idx[i],
      b = idx[i + 1],
      c = idx[i + 2];
    assert.ok(a < position.count && b < position.count && c < position.count);
    const matIdx = aStyle.getX(a) - base;
    assert.ok(matIdx >= 0 && matIdx < recipe.materials.length, `${recipe.id}: valid material style ${matIdx}`);
    const dir = pt(b).sub(pt(a)).cross(pt(c).sub(pt(a))).normalize();
    const na = new T.Vector3().fromBufferAttribute(normal, a);
    assert.ok(dir.dot(na) > 0.98, `${recipe.id}: triangle winding matches outward normal`);
  }
}

test("regression: real residential chajjas include downward-facing soffits visible from below", () => {
  const targets = [
    "handmade_z16/handmade_z16.residential.townhouse_3f.a.json",
    "handmade_p5w14/handmade_p5w14.bldg.purani_haveli_2f.a.json",
    "handmade_p5w15/handmade_p5w15.bldg.mohalla_house_2f.a.json",
    "handmade_z30/handmade_z30.bldg.townhouse_3f.a.json",
  ];
  for (const rel of targets) {
    const r = loadRecipe(rel);
    const g = sourceGeometry(r, 0, 10).opaque;
    const initialIdx = g.index.count;
    finishElevations(g, r, 10);
    assert.ok(g.index.count > initialIdx, `${r.id}: should add facade depth geometry`);
    checkGeometryContract(g, r, 10, initialIdx);
    let soffitTris = 0;
    const { normal } = g.attributes;
    for (let i = initialIdx; i < g.index.count; i += 3) {
      if (normal.getY(g.index.getX(i)) < -0.5) soffitTris++;
    }
    assert.ok(soffitTris >= 2, `${r.id}: must emit downward-facing chajja soffit triangles (got ${soffitTris})`);
  }
});

test("regression: glass showrooms and lampposts receive zero masonry facade additions", () => {
  for (const rel of [
    "handmade_z30/handmade_z30.bldg.showroom_glass_3f.a.json",
    "lights/lights.post.sodium.bazaar.a.json",
  ]) {
    const r = loadRecipe(rel);
    for (let lod = 0; lod < 3; lod++) {
      const g = sourceGeometry(r, lod, 5).opaque;
      if (!g) continue;
      const initialIdx = g.index.count;
      finishElevations(g, r, 5);
      assert.equal(g.index.count, initialIdx, `${r.id} LOD${lod}: must not add masonry facade geometry`);
    }
  }
});

test("negative controls: landmarks stay untouched and Ramganj shop preserves all authored openings", () => {
  for (const rel of [
    "handmade_p5w19/handmade_p5w19.bldg.temple_shrine_1f.a.json",
    "handmade_p5w16/handmade_p5w16.bldg.palace_wing.a.json",
    "handmade_p5w10/handmade_p5w10.bldg.fort_palace.a.json",
  ]) {
    const r = loadRecipe(rel);
    const g = sourceGeometry(r, 0, 1).opaque;
    const initialIdx = g.index.count;
    finishElevations(g, r, 1);
    assert.equal(g.index.count, initialIdx, `${r.id}: landmark must stay untouched`);
  }
  const ram = loadRecipe("handmade_z22/handmade_z22.building.ramganj_bazaar_bay.a.json");
  const gRam = sourceGeometry(ram, 0, 1).opaque;
  const stripped = stripBuriedFaces(gRam, ram.parts);
  const afterStrip = gRam.index.count;
  finishElevations(gRam, ram, 1);
  if (stripped) compactShell(gRam);
  checkGeometryContract(gRam, ram, 1, afterStrip);
  // Ensure no added geometry protrudes on the +Z authored shop front
  const { position } = gRam.attributes;
  const maxZ = ram.bbox[2] / 2;
  for (let i = afterStrip; i < gRam.index.count; i++) {
    assert.ok(position.getZ(gRam.index.getX(i)) <= maxZ + 0.01, "Ramganj front openings must remain clear");
  }
});

test("boundary: projection stays within refineCityBatch 0.38m cornice margin and idempotence holds", () => {
  const r = loadRecipe("handmade_z16/handmade_z16.residential.townhouse_3f.a.json");
  const g = sourceGeometry(r, 0, 1).opaque;
  const origBox = new T.Box3().setFromBufferAttribute(g.attributes.position);
  const initialIdx = g.index.count;
  finishElevations(g, r, 1);
  const newBox = new T.Box3().setFromBufferAttribute(g.attributes.position);
  assert.ok(newBox.max.x - origBox.max.x <= 0.38, "X+ projection within 0.38m");
  assert.ok(origBox.min.x - newBox.min.x <= 0.38, "X- projection within 0.38m");
  assert.ok(origBox.min.z - newBox.min.z <= 0.38, "Z- projection within 0.38m");
  assert.ok(newBox.max.z - origBox.max.z <= 0.02, "Z+ front unchanged");
  const afterFirst = g.index.count;
  finishElevations(g, r, 1);
  assert.equal(g.index.count, afterFirst, "idempotent on second call");
  assert.ok(afterFirst > initialIdx);
});
