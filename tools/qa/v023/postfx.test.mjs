import { test } from "node:test";
import assert from "node:assert/strict";
import { registerHooks } from "node:module";
import { PerspectiveCamera, Scene } from "three";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";

const hook = registerHooks({
  resolve(path, ctx, next) {
    if (ctx.parentURL?.includes("/src/engine/") && path.startsWith("./"))
      return next(path + ".ts", ctx);
    return next(path, ctx);
  },
});
const { createPostFX } = await import("../../../src/engine/postfx.ts");
hook.deregister();

function stack(t) {
  // SMAA starts two texture loads. Neither test needs browser image decoding.
  const old = globalThis.Image;
  globalThis.Image = class {};
  try {
    const fx = createPostFX({ getPixelRatio: () => 1 }, new Scene(), new PerspectiveCamera(), 800, 500, 1);
    t.after(() => fx.dispose());
    return fx;
  } finally {
    if (old === undefined) delete globalThis.Image;
    else globalThis.Image = old;
  }
}

test("exactly one output transform survives grade and tier switches", (t) => {
  const fx = stack(t);
  const passes = fx.composer.passes;
  const grade = passes.at(-1);
  const output = passes.find(p => p instanceof OutputPass);
  assert.ok(!output.enabled && grade.enabled && grade.material.toneMapped);
  for (const enabled of [false, true, false, true]) {
    fx.setGradeEnabled(enabled);
    assert.equal(passes.filter(p => p.enabled).at(-1), enabled ? grade : output);
    assert.equal(output.enabled, !enabled);
    assert.equal(fx.gradeEnabled, enabled);
  }
});

test("AO uses three draws and follows both composer buffers without texture feedback", (t) => {
  const fx = stack(t);
  const ao = fx.composer.passes.find(p => p instanceof GTAOPass);
  fx.setAOIntensity(.41);
  for (const tier of ["high", "ultra"]) {
    fx.setTier(tier);
    const { readBuffer, writeBuffer } = fx.composer;
    const submissions = [];
    let target;
    ao.render({
      getClearColor() {}, getClearAlpha() { return 1; }, setClearColor() {}, setClearAlpha() {}, clear() {},
      setRenderTarget(rt) { target = rt; },
      render(mesh) { submissions.push([target, mesh.material]); },
    }, writeBuffer, readBuffer, 0, false);
    assert.equal(submissions.length, 3);
    assert.equal(submissions[2][0], writeBuffer);
    const u = submissions[2][1].uniforms;
    assert.equal(u.sceneColor.value, readBuffer.texture);
    assert.equal(u.tDiffuse.value, ao.pdRenderTarget.texture);
    assert.equal(u.strength.value, .41);
    assert.equal(ao.depthTexture, readBuffer.depthTexture);
    fx.setSize(1024, 640);
  }
});

test("the scene starts with depth after odd swaps, resizes and an AO retry", (t) => {
  const fx = stack(t);
  const composer = fx.composer;
  const depth = composer.readBuffer.depthTexture;
  assert.ok(depth);
  let attempts = 0;
  t.mock.method(console, "warn", () => {});
  fx.setAO(true);
  composer.render = () => {
    assert.equal(composer.readBuffer.depthTexture, depth);
    assert.equal(composer.readBuffer.depthBuffer, true);
    assert.equal(composer.writeBuffer.depthTexture, null);
    assert.equal(composer.writeBuffer.depthBuffer, false);
    assert.equal(composer.readBuffer.width, composer.writeBuffer.width);
    composer.swapBuffers();
    if (++attempts === 1) throw new Error("simulate AO failure");
  };
  fx.render();
  assert.equal(fx.aoActive, false);
  fx.setSMAA(false);
  fx.setPixelRatio(.75);
  fx.setSize(1200, 800);
  fx.render();
  assert.equal(attempts, 3);
  assert.equal(composer.writeBuffer.width, 900);
});
