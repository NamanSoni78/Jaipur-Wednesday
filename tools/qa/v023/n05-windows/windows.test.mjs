import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import ts from "typescript";
import * as THREE from "three";

const ROOT = resolve(".");

function loadTranspiled() {
  const dir = mkdtempSync(join(tmpdir(), "n05-atlas-test-"));
  const files = [
    ["src/game/objects/roadWear.ts", "roadWear.mjs"],
    ["src/engine/contact.ts", "contact.mjs"],
    ["src/engine/nightField.ts", "nightField.mjs"],
    ["src/game/objects/roadGrid.ts", "roadGrid.mjs"],
    ["src/game/objects/surfaceTable.ts", "surfaceTable.mjs"],
    ["src/game/objects/part2Atlas.ts", "part2Atlas.mjs"],
  ];
  for (const [srcRel, outName] of files) {
    let src = readFileSync(join(ROOT, srcRel), "utf8");
    src = src
      .replace(/from\s+["']\.\/roadWear["']/g, 'from "./roadWear.mjs"')
      .replace(/from\s+["']@\/engine\/contact["']/g, 'from "./contact.mjs"')
      .replace(/from\s+["']@\/engine\/nightField["']/g, 'from "./nightField.mjs"')
      .replace(/from\s+["']\.\/roadGrid["']/g, 'from "./roadGrid.mjs"')
      .replace(/from\s+["']\.\/surfaceTable["']/g, 'from "./surfaceTable.mjs"')
      .replace(/from\s+["']three["']/g, `from "${pathToFileURL(join(ROOT, "node_modules/three/build/three.module.js")).href}"`);
    const js = ts.transpileModule(src, {
      compilerOptions: {
        module: ts.ModuleKind.ESNext,
        target: ts.ScriptTarget.ES2022,
      },
    }).outputText;
    writeFileSync(join(dir, outName), js);
  }
  return dir;
}

const TMP = loadTranspiled();
const { Part2TextureArray } = await import(pathToFileURL(join(TMP, "part2Atlas.mjs")).href);
const { SurfaceTable } = await import(pathToFileURL(join(TMP, "surfaceTable.mjs")).href);
test.after(() => rmSync(TMP, { recursive: true, force: true }));

function compileUber(bucket = "opaque", packed = undefined) {
  const atlas = new Part2TextureArray(64, 32, 1, packed);
  const mat = atlas.materials[bucket];
  const shader = {
    uniforms: {},
    vertexShader: `#include <common>\n#include <begin_vertex>\n#include <color_vertex>`,
    fragmentShader: `#include <common>\n#include <color_fragment>\n#include <map_fragment>\n#include <roughnessmap_fragment>\n#include <metalnessmap_fragment>\n#include <normal_fragment_maps>\n#include <lights_fragment_maps>\n#include <emissivemap_fragment>`,
  };
  mat.onBeforeCompile(shader, {});
  atlas.dispose();
  return shader;
}

function extractResidentialBranch(frag) {
  const start = frag.indexOf("if (vPane.x < 1.5)");
  assert.ok(start >= 0, "Expected residential branch `if (vPane.x < 1.5)` in fragment shader");
  const elseIdx = frag.indexOf("} else {", start);
  assert.ok(elseIdx > start, "Expected shop `} else {` after residential branch");
  return frag.slice(start, elseIdx);
}

test("source and packed paths compile all three buckets without new attributes, uniforms, or opaque texture fetches", () => {
  const mockPacked = {
    arrays: {
      regular: new THREE.DataArrayTexture(new Uint8Array(64 * 64 * 4 * 2), 64, 64, 2),
      large: new THREE.DataArrayTexture(new Uint8Array(64 * 64 * 4 * 2), 64, 64, 2),
      slots: new Map([["windows/glass_tinted_dusty_a", 1]]),
      bytes: 65536,
    },
    recipes: new Map(),
  };

  for (const [label, packed] of [
    ["source", undefined],
    ["packed", mockPacked],
  ]) {
    for (const bucket of ["opaque", "cutout", "transparent"]) {
      const sh = compileUber(bucket, packed);
      const attrs = [...sh.vertexShader.matchAll(/attribute\s+\w+\s+(\w+)\s*;/g)].map((m) => m[1]);
      assert.deepEqual(attrs.sort(), ["aPane", "aStyle"], `${label}/${bucket} must not add vertex attributes`);
      const uKeys = Object.keys(sh.uniforms).sort();
      assert.deepEqual(uKeys, ["uLarge", "uStyle", "uTexArray"], `${label}/${bucket} must not add uniforms`);
      const res = extractResidentialBranch(sh.fragmentShader);
      assert.doesNotMatch(
        res,
        /\b(texture|texelFetch|sampleLayer)\s*\(/,
        `${label}/${bucket} residential branch must not add texture fetches`,
      );
    }
  }
});

test("negative control: shop displays, broad ribbons, unlit glass, and palace piers remain preserved", () => {
  const sh = compileUber("opaque");
  const frag = sh.fragmentShader;
  assert.match(frag, /if\s*\(\s*vPane\.x\s*>\s*\.5\s*&&\s*\(vPane\.x\s*<\s*2\.5\s*\|\|\s*vPane\.x\s*>\s*3\.5\)\s*\)/);
  assert.match(frag, /bool\s+broad\s*=\s*vPane\.x\s*>\s*3\.5/);
  assert.match(frag, /float\s+shelves\s*=/);
  assert.match(frag, /vec3\s+cloth\s*=/);
  assert.match(frag, /float\s+tube\s*=/);
  assert.match(frag, /if\s*\(\s*vPane\.z\s*>\s*\.5\s*\)/);
});

test("regression: residential shader guards degenerate normals, bounds curtains at grazing angles, anti-aliases detail, and uses Fresnel glass without flat blowout", () => {
  const sh = compileUber("opaque");
  const frag = sh.fragmentShader;
  const res = extractResidentialBranch(frag);

  // 1. Guard degenerate normals before normalize(cross(up, worldN))
  assert.doesNotMatch(
    frag,
    /vec3\s+right\s*=\s*normalize\(\s*cross\(\s*vec3\(\s*0\.,\s*1\.,\s*0\.\s*\)\s*,\s*worldN\s*\)\s*\)/,
    "Must guard degenerate horizontal cross product before normalizing",
  );

  // 2. Curtains must be bounded to local room coordinates so grazing slopes cannot flood the pane
  assert.doesNotMatch(
    res,
    /1\.\s*-\s*smoothstep\(\s*width\s*-\s*\.02\s*,\s*width\s*\+\s*\.02\s*,\s*min\(\s*fabric\.x\s*,\s*1\.\s*-\s*fabric\.x\s*\)\s*\)/,
    "Baseline unbounded curtain drape floods pane at grazing angles",
  );

  // 3. Anti-aliased fine details (fwidth-based fade for folds/mullions)
  assert.match(res, /\bfwidth\s*\(/, "Residential branch must use fwidth() to fade fine details before aliasing");

  // 4. Fresnel glass reflection modulation
  assert.match(res, /fresnel|pow\(\s*1\.\s*-\s*/, "Residential branch must apply view-angle Fresnel glass response");

  // 5. No flat additive blowout on residential panes (line 526 baseline bug)
  assert.match(
    frag,
    /if\s*\(\s*isHome\s*\)\s*\{\s*totalEmissiveRadiance\s*\+=\s*reveal\s*\*\s*homeOut\s*;/,
    "Residential panes must route through dedicated room-driven homeOut without flat additive blowout",
  );
});

test("real residential catalog recipes classify to vPane.x=1 with distinct bay seeds while shops classify to vPane.x=2", () => {
  const table = new SurfaceTable();
  const homeRecipe = JSON.parse(
    readFileSync("public/assets/objects/catalog/handmade_p5w10/handmade_p5w10.bldg.chuna_mohalla.a.json", "utf8"),
  );
  const shopRecipe = JSON.parse(
    readFileSync("public/assets/objects/catalog/handmade_p5w10/handmade_p5w10.bldg.pink_bazaar.a.json", "utf8"),
  );

  const homeBase = table.register(homeRecipe);
  const shopBase = table.register(shopRecipe);

  const halfToFloat = THREE.DataUtils.fromHalfFloat;
  const data = table.texture.image.data;
  const homePaneClasses = homeRecipe.materials.map((_, i) => halfToFloat(data[(homeBase + i) * 16 + 12]));
  const shopPaneClasses = shopRecipe.materials.map((_, i) => halfToFloat(data[(shopBase + i) * 16 + 12]));

  assert.ok(homePaneClasses.includes(1), `Expected residential recipe to have vPane.x=1, got ${homePaneClasses}`);
  assert.ok(!homePaneClasses.includes(2), `Residential recipe must not classify as shop`);
  assert.ok(shopPaneClasses.includes(2), `Expected shop recipe to have vPane.x=2, got ${shopPaneClasses}`);

  // Verify preparePanes produces distinct deterministic bay seeds across separated window quads
  const g = new THREE.BufferGeometry();
  const pos = [];
  const styles = [];
  const idx = [];
  const paneMatIdx = homePaneClasses.indexOf(1);
  for (let b = 0; b < 4; b++) {
    const x0 = b * 2.5;
    const baseV = b * 4;
    pos.push(x0, 2, 0, x0 + 1.2, 2, 0, x0 + 1.2, 3.4, 0, x0, 3.4, 0);
    styles.push(homeBase + paneMatIdx, homeBase + paneMatIdx, homeBase + paneMatIdx, homeBase + paneMatIdx);
    idx.push(baseV, baseV + 1, baseV + 2, baseV, baseV + 2, baseV + 3);
  }
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("aStyle", new THREE.Uint16BufferAttribute(styles, 1));
  g.setIndex(idx);
  table.preparePanes(g);
  const aPane = g.getAttribute("aPane");
  const seeds = new Set([0, 1, 2, 3].map((b) => aPane.getX(b * 4)));
  assert.equal(seeds.size, 4, "Four separated bays must receive four distinct deterministic bay seeds");
});
