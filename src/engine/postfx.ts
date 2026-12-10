/**
 * postfx.ts — EffectComposer stack (SPEC-ENGINE §5):
 * RenderPass -> GTAOPass (try/catch, silently skippable) -> UnrealBloomPass
 * -> SMAAPass -> OutputPass. Half-float render targets, ACESFilmic tone
 * mapping applied by OutputPass, resize/pixel-ratio aware.
 *
 * Bloom strength is fed per frame from the sky anchor state (engine.ts).
 */

import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { SMAAPass } from "three/addons/postprocessing/SMAAPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { LOOK_PRESETS } from "./sky";

export interface PostFXSystem {
  readonly composer: EffectComposer;
  readonly aoActive: boolean;
  render(): void;
  setSize(width: number, height: number): void;
  setPixelRatio(ratio: number): void;
  setAO(on: boolean): void;
  setBloom(on: boolean): void;
  setBloomStrength(strength: number): void;
  dispose(): void;
}

export function createPostFX(
  renderer: THREE.WebGLRenderer,
  scene: THREE.Scene,
  camera: THREE.Camera,
  width: number,
  height: number,
  pixelRatio: number,
): PostFXSystem {
  const target = new THREE.WebGLRenderTarget(
    Math.max(2, Math.floor(width * pixelRatio)),
    Math.max(2, Math.floor(height * pixelRatio)),
    {
      type: THREE.HalfFloatType,
      samples: 0, // SMAA handles edges; MSAA would double the cost
      depthBuffer: true,
    },
  );
  const composer = new EffectComposer(renderer, target);
  composer.setPixelRatio(pixelRatio);
  composer.setSize(width, height);

  composer.addPass(new RenderPass(scene, camera));

  // GTAO — wrapped per spec: if it throws on this GPU, skip AO, don't crash
  let gtao: GTAOPass | null = null;
  try {
    gtao = new GTAOPass(scene, camera, width, height);
    gtao.updateGtaoMaterial({
      radius: LOOK_PRESETS.gtao.radius,
      distanceExponent: LOOK_PRESETS.gtao.distanceExponent,
      thickness: LOOK_PRESETS.gtao.thickness,
    });
    gtao.blendIntensity = LOOK_PRESETS.gtao.blendIntensity;
    composer.addPass(gtao);
  } catch (err) {
    console.warn("[postfx] GTAOPass unavailable, AO skipped:", (err as Error).message);
    gtao = null;
  }

  const bloom = new UnrealBloomPass(
    new THREE.Vector2(width, height),
    0.22,
    LOOK_PRESETS.bloom.radius,
    LOOK_PRESETS.bloom.threshold,
  );
  composer.addPass(bloom);

  composer.addPass(new SMAAPass());

  const output = new OutputPass();
  composer.addPass(output);

  return {
    composer,
    get aoActive(): boolean {
      return gtao !== null && gtao.enabled;
    },
    render() {
      try {
        composer.render();
      } catch (err) {
        // spec: if GTAO explodes on this GPU mid-render, skip AO, don't crash
        if (gtao && gtao.enabled) {
          console.warn("[postfx] GTAO render failed, disabling AO:", (err as Error).message);
          gtao.enabled = false;
          composer.render();
        } else {
          throw err;
        }
      }
    },
    setSize(w: number, h: number) {
      composer.setSize(w, h);
    },
    setPixelRatio(ratio: number) {
      composer.setPixelRatio(ratio);
    },
    setAO(on: boolean) {
      if (gtao) gtao.enabled = on;
    },
    setBloom(on: boolean) {
      bloom.enabled = on;
    },
    setBloomStrength(strength: number) {
      bloom.strength = strength;
    },
    dispose() {
      composer.dispose();
      target.dispose();
    },
  };
}
