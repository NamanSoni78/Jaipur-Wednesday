/**
 * selfcheck_geometry.mjs — unit-style geometry check of the pure interpreter.
 *
 * Evaluates the two gold-standard samples at every LOD and prints tris /
 * merged parts / evaluated bounds vs the declared bbox. Run with:
 *
 *   node --experimental-strip-types \
 *     research/qa/part1-objectlab/selfcheck_geometry.mjs
 *
 * Node >= 22.6 (type stripping; no build step). The ts-resolve.mjs hook in
 * this folder maps bundler-style extensionless imports (./types) to .ts so
 * the interpreter's own sources load unmodified. Exit 1 if any evaluated
 * bound overshoots the declared bbox by > 2 cm or tri counts disagree with
 * partTriCount().
 */
import { register } from "node:module";
import { readFile } from "node:fs/promises";

register(new URL("./ts-resolve.mjs", import.meta.url));

const { evaluateGeometry, partTriCount, lodParts } = await import(
  "../../../src/game/objects/interpreter.ts",
);
const door = JSON.parse(
  await readFile(
    new URL("../../../public/assets/objects/catalog/samples/samples.door.wood.panel.a.json", import.meta.url),
    "utf8",
  ),
);
const wall = JSON.parse(
  await readFile(
    new URL("../../../public/assets/objects/catalog/samples/samples.wall.plaster.panel.a.json", import.meta.url),
    "utf8",
  ),
);

const TOL = 0.02;
let failures = 0;

for (const [name, recipe] of [["door", door], ["wall", wall]]) {
  for (const lod of [0, 1, 2]) {
    const ev = evaluateGeometry(recipe, lod);
    const [W, H, D] = recipe.bbox;
    const w = ev.bounds.max[0] - ev.bounds.min[0];
    const h = ev.bounds.max[1] - ev.bounds.min[1];
    const d = ev.bounds.max[2] - ev.bounds.min[2];
    const merged = ev.parts.map((p) => `mat${p.mat}:${p.indices.length / 3}t/${p.positions.length / 3}v`).join(" ");
    const sumParts = lodParts(recipe, lod).reduce((a, p) => a + partTriCount(p), 0);
    const fitOk =
      ev.bounds.min[0] >= -W / 2 - TOL && ev.bounds.max[0] <= W / 2 + TOL &&
      ev.bounds.min[1] >= 0 - TOL && ev.bounds.max[1] <= H + TOL &&
      ev.bounds.min[2] >= -D / 2 - TOL && ev.bounds.max[2] <= D / 2 + TOL;
    const trisOk = sumParts === ev.tris;
    const ok = fitOk && trisOk;
    if (!ok) failures++;
    console.log(
      `${ok ? "OK  " : "FAIL"} ${name} lod${lod}: tris=${ev.tris}` +
      ` (partTriCount sum ${sumParts}) parts[${ev.parts.length}] { ${merged} }` +
      ` eval bounds ${w.toFixed(3)} x ${h.toFixed(3)} x ${d.toFixed(3)}` +
      ` (declared ${W} x ${H} x ${D}) fit=${fitOk} tris=${trisOk}`,
    );
  }
}
console.log(failures === 0 ? "SELFCHECK PASS (0 failures)" : `SELFCHECK FAIL (${failures})`);
process.exit(failures === 0 ? 0 : 1);
