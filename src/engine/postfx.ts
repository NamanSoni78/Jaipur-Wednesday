/**
 * postfx.ts — EffectComposer stack (SPEC-ENGINE §5, W14 look-dev overhaul):
 * RenderPass -> GTAOPass (try/catch, silently skippable)
 *   -> UnrealBloomPass (Jimenez soft-knee excess-only + HDR firefly clamp)
 *   -> SMAAPass (linear-srgb, pre-OutputPass per Three.js contract)
 *   -> OutputPass (ACESFilmic tone mapping + sRGB transfer, single pass)
 *   -> ColorGradePass (per-hour cinematic lift/gain/contrast/saturation/vignette)
 *
 * BUG-0021 root cause & fix:
 * Three.js UnrealBloomPass uses LuminosityHighPassShader which passes 100% of
 * pixel energy through a hard 0.01-wide step at threshold=0.9 with no upper
 * clamp. Three.js Sky outputs 2.0-6.0 linear HDR radiance across the sky dome
 * and up to ~60,800 on the solar disc, so threshold=0.9 bled the entire sky
 * and sun disc across all 5 Gaussian blur mips, drowning daytime city views in
 * a solid milk-white wash. Replacing the high-pass filter with a soft-knee,
 * excess-only, firefly-clamped extractor + dynamic sun-elevation threshold
 * eliminates sky wash while keeping night windows and streetlamps crisp.
 */

import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { SMAAPass } from "three/addons/postprocessing/SMAAPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { LOOK_PRESETS } from "./sky";

export interface BloomParams {
  strength: number;
  threshold: number;
  radius: number;
  knee: number;
  maxInput: number;
}

export interface ColorGradeParams {
  contrast: number;
  saturation: number;
  lift: readonly [number, number, number];
  gain: readonly [number, number, number];
  vignette: number;
}

export interface PostFXSystem {
  readonly composer: EffectComposer;
  readonly aoActive: boolean;
  readonly gradeEnabled: boolean;
  render(): void;
  setSize(width: number, height: number): void;
  setPixelRatio(ratio: number): void;
  setAO(on: boolean): void;
  setAOIntensity(intensity: number): void;
  setBloom(on: boolean): void;
  setBloomStrength(strength: number): void;
  setBloomParams(params: BloomParams): void;
  setSMAA(on: boolean): void;
  setColorGrade(params: ColorGradeParams): void;
  setGradeEnabled(on: boolean): void;
  dispose(): void;
}

/* ---------------- Soft-knee, excess-only, clamped bloom filter ---------------- */

const SoftKneeHighPassShader = {
  uniforms: {
    tDiffuse: { value: null as THREE.Texture | null },
    luminosityThreshold: { value: 2.2 },
    softKnee: { value: 0.45 },
    maxInput: { value: 6.0 },
  },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    uniform sampler2D tDiffuse;
    uniform float luminosityThreshold;
    uniform float softKnee;
    uniform float maxInput;
    varying vec2 vUv;

    void main() {
      vec3 c = texture2D(tDiffuse, vUv).rgb;
      // Guard NaN/Inf and clamp extreme HDR fireflies (e.g. solar disc ~60,800)
      c = clamp(c, vec3(0.0), vec3(maxInput));
      float br = max(c.r, max(c.g, c.b));
      float knee = max(0.001, softKnee);
      float rq = clamp(br - luminosityThreshold + knee, 0.0, 2.0 * knee);
      rq = (rq * rq) / (4.0 * knee);
      float excess = max(rq, br - luminosityThreshold);
      float weight = excess / max(br, 1e-4);
      gl_FragColor = vec4(c * weight, 1.0);
    }
  `,
};

/* ---------------- Final sRGB Color Grade pass (GTA-6 look) ---------------- */

const ColorGradeShader = {
  uniforms: {
    tDiffuse: { value: null as THREE.Texture | null },
    uContrast: { value: 1.08 },
    uSaturation: { value: 1.14 },
    uLift: { value: new THREE.Vector3(0, 0, 0) },
    uGain: { value: new THREE.Vector3(1, 1, 1) },
    uVignette: { value: 0.16 },
  },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    uniform sampler2D tDiffuse;
    uniform float uContrast;
    uniform float uSaturation;
    uniform vec3 uLift;
    uniform vec3 uGain;
    uniform float uVignette;
    varying vec2 vUv;

    void main() {
      vec4 tex = texture2D(tDiffuse, vUv);
      vec3 c = tex.rgb;

      // Filmic contrast around mid-grey pivot (0.44), faded in deep shadows so
      // night streets and terrain relief never crush to pure 0.0 black.
      float luma0 = dot(c, vec3(0.2126, 0.7152, 0.0722));
      float contrastMask = smoothstep(0.02, 0.22, luma0);
      vec3 contrasted = max((c - 0.44) * uContrast + 0.44, vec3(0.0));
      c = mix(c, contrasted, contrastMask);

      // Shadow-weighted lift + highlight gain (applied AFTER contrast so lift is preserved)
      float luma = dot(c, vec3(0.2126, 0.7152, 0.0722));
      float shadowMask = clamp(1.0 - smoothstep(0.0, 0.55, luma), 0.0, 1.0);
      c = c * uGain + uLift * shadowMask;

      // Luma-preserving saturation
      float luma2 = dot(c, vec3(0.2126, 0.7152, 0.0722));
      c = mix(vec3(luma2), c, uSaturation);

      // Subtle optical vignette
      vec2 d = vUv - 0.5;
      float vig = 1.0 - dot(d, d) * uVignette * 1.8;
      c *= clamp(vig, 0.72, 1.0);

      gl_FragColor = vec4(clamp(c, 0.0, 1.0), tex.a);
    }
  `,
};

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
    gtao.blendIntensity = 0.55;
    // W34: Hide additive volumetric light cones/halos during GTAOPass depth/normal pass
    // so transparent billboards never cast dark AO quad boxes onto streets or lamps.
    const origGtaoRender = gtao.render.bind(gtao);
    let cachedAtmoFx: THREE.Object3D | null = null;
    gtao.render = (r, writeBuf, readBuf, deltaTime, maskActive) => {
      if (!cachedAtmoFx) {
        cachedAtmoFx = scene.getObjectByName("w34NightAtmosphereFX") ?? null;
      }
      const prevVis = cachedAtmoFx ? cachedAtmoFx.visible : false;
      if (cachedAtmoFx) cachedAtmoFx.visible = false;
      try {
        origGtaoRender(r, writeBuf, readBuf, deltaTime, maskActive);
      } finally {
        if (cachedAtmoFx) cachedAtmoFx.visible = prevVis;
      }
    };
    composer.addPass(gtao);
  } catch (err) {
    console.warn("[postfx] GTAOPass unavailable, AO skipped:", (err as Error).message);
    gtao = null;
  }

  const bloom = new UnrealBloomPass(
    new THREE.Vector2(width, height),
    0.28,
    0.45,
    2.1,
  );
  // Swap Three.js's hard-step LuminosityHighPassShader for our soft-knee
  // excess-only + firefly-clamped high-pass extractor (fixes BUG-0021).
  const softKneeUniforms = THREE.UniformsUtils.clone(SoftKneeHighPassShader.uniforms);
  const oldHighPass = bloom.materialHighPassFilter;
  bloom.highPassUniforms = softKneeUniforms;
  bloom.materialHighPassFilter = new THREE.ShaderMaterial({
    uniforms: softKneeUniforms,
    vertexShader: SoftKneeHighPassShader.vertexShader,
    fragmentShader: SoftKneeHighPassShader.fragmentShader,
  });
  oldHighPass.dispose();
  composer.addPass(bloom);

  // SMAAPass operates in linear-srgb before OutputPass (Three.js contract)
  const smaaPass = new SMAAPass();
  composer.addPass(smaaPass);

  // Single ACESFilmic tone mapping + sRGB conversion
  const output = new OutputPass();
  composer.addPass(output);

  // Final lightweight per-hour cinematic color grade in sRGB space
  const gradePass = new ShaderPass(ColorGradeShader);
  gradePass.enabled = true;
  composer.addPass(gradePass);

  return {
    composer,
    get aoActive(): boolean {
      return gtao !== null && gtao.enabled;
    },
    get gradeEnabled(): boolean {
      return gradePass.enabled;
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
    setAOIntensity(intensity: number) {
      if (gtao) gtao.blendIntensity = intensity;
    },
    setBloom(on: boolean) {
      bloom.enabled = on;
    },
    setBloomStrength(strength: number) {
      bloom.strength = strength;
    },
    setBloomParams(params: BloomParams) {
      bloom.strength = params.strength;
      bloom.threshold = params.threshold;
      bloom.radius = params.radius;
      softKneeUniforms.luminosityThreshold.value = params.threshold;
      softKneeUniforms.softKnee.value = params.knee;
      softKneeUniforms.maxInput.value = params.maxInput;
    },
    setColorGrade(params: ColorGradeParams) {
      const u = gradePass.uniforms;
      u.uContrast.value = params.contrast;
      u.uSaturation.value = params.saturation;
      (u.uLift.value as THREE.Vector3).set(params.lift[0], params.lift[1], params.lift[2]);
      (u.uGain.value as THREE.Vector3).set(params.gain[0], params.gain[1], params.gain[2]);
      u.uVignette.value = params.vignette;
    },
    setSMAA(on: boolean) {
      smaaPass.enabled = on;
    },
    setGradeEnabled(on: boolean) {
      gradePass.enabled = on;
    },
    dispose() {
      gradePass.dispose();
      composer.dispose();
      target.dispose();
    },
  };
}
