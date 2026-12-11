/**
 * postfx.ts — EffectComposer stack (SPEC-ENGINE §5, W14 + W32 GTA-6 Grade):
 * RenderPass -> GTAOPass (try/catch, silently skippable)
 *   -> UnrealBloomPass (Jimenez soft-knee excess-only + HDR firefly clamp)
 *   -> SMAAPass (linear-srgb, pre-OutputPass per Three.js contract)
 *   -> OutputPass (ACESFilmic tone mapping + sRGB transfer, single pass)
 *   -> ColorGradePass (W32 LUT-like filmic grade: shadow recovery, shoulder
 *      rolloff, split-tone lift/mid/gain, Bible pink & green harmonizers)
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
  /** W32 GTA-6 LUT-like filmic controls (optional for backwards compat) */
  midTint?: readonly [number, number, number];
  shadowRecover?: number;
  shoulder?: number;
  pinkGuard?: number;
  greenTame?: number;
  warmth?: number;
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

/* ---------------- Final sRGB Color Grade pass (W32 GTA-6 Filmic LUT) ---------------- */

const ColorGradeShader = {
  uniforms: {
    tDiffuse: { value: null as THREE.Texture | null },
    uContrast: { value: 1.05 },
    uSaturation: { value: 0.98 },
    uLift: { value: new THREE.Vector3(0.01, 0.008, 0.016) },
    uMidTint: { value: new THREE.Vector3(1.0, 1.0, 1.0) },
    uGain: { value: new THREE.Vector3(1.05, 1.01, 0.92) },
    uVignette: { value: 0.14 },
    uShadowRecover: { value: 0.14 },
    uShoulder: { value: 0.18 },
    uPinkGuard: { value: 0.22 },
    uGreenTame: { value: 0.22 },
    uWarmth: { value: 0.04 },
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
    uniform vec3 uMidTint;
    uniform vec3 uGain;
    uniform float uVignette;
    uniform float uShadowRecover;
    uniform float uShoulder;
    uniform float uPinkGuard;
    uniform float uGreenTame;
    uniform float uWarmth;
    varying vec2 vUv;

    const vec3 LUMA_W = vec3(0.2126, 0.7152, 0.0722);

    void main() {
      vec4 tex = texture2D(tDiffuse, vUv);
      vec3 c = max(tex.rgb, vec3(0.0));

      // 1. Multiplicative-only shadow detail recovery (0.04..0.34 luma):
      //    opens architectural detail in shaded alleys while keeping deep night
      //    skies and true darks rich instead of lifting them to grey milk.
      float luma0 = dot(c, LUMA_W);
      float darkBand = smoothstep(0.035, 0.12, luma0) * (1.0 - smoothstep(0.18, 0.42, luma0));
      c *= (1.0 + uShadowRecover * darkBand * 0.95);

      // 2. Filmic S-curve contrast around mid-grey pivot (0.44),
      //    protected near 0 so night silhouettes retain subtle relief.
      float luma1 = dot(c, LUMA_W);
      float contrastMask = smoothstep(0.02, 0.18, luma1);
      vec3 contrasted = max((c - 0.44) * uContrast + 0.44, vec3(0.0));
      c = mix(c, contrasted, contrastMask);

      // 3. Soft filmic highlight shoulder rolloff above 0.80 so sunlit chuna
      //    plaster and golden sun glow compress smoothly without flattening midtones.
      vec3 over = max(c - vec3(0.80), vec3(0.0));
      vec3 rolled = vec3(0.80) + over / (vec3(1.0) + over * (1.4 + uShoulder * 2.8));
      c = mix(c, rolled, clamp(uShoulder * 1.8, 0.0, 1.0));

      // 4. Split-tone 3-way grade: shadow lift + midtone tint + highlight gain
      float luma2 = dot(c, LUMA_W);
      float shadowMask = clamp(1.0 - smoothstep(0.0, 0.48, luma2), 0.0, 1.0);
      float midMask = 4.0 * luma2 * (1.0 - luma2);
      float hiMask = smoothstep(0.32, 0.88, luma2);
      c = c * mix(vec3(1.0), uMidTint, midMask * 0.65);
      c = c * mix(vec3(1.0), uGain, 0.45 + 0.55 * hiMask) + uLift * shadowMask;

      // Subtle atmospheric golden warmth shift (positive = warm golden-hour sun)
      c.r *= (1.0 + uWarmth * 0.35);
      c.g *= (1.0 + uWarmth * 0.08);
      c.b *= (1.0 - uWarmth * 0.28);

      // 5. Selective Hue Harmonizer (Theme Bible Law — anti-San-Andreas):
      //    a) Rich-but-not-saturated Pink/Red Guard: tames hot cherry/candy-red
      //       walls toward velvety Jaipur terracotta-pink (#df8b9b / #ce7c76).
      float maxC = max(c.r, max(c.g, c.b));
      float minC = min(c.r, min(c.g, c.b));
      float chroma = maxC - minC;
      float redDom = clamp((c.r - max(c.g, c.b)) / max(maxC, 1e-4), 0.0, 1.0);
      float pinkHot = smoothstep(0.24, 0.62, redDom) * smoothstep(0.14, 0.38, chroma);
      if (pinkHot > 0.001 && uPinkGuard > 0.001) {
        float lP = dot(c, LUMA_W);
        // Desaturate excess crimson slightly & add warm ochre-rose mineral softness
        vec3 mineralRose = mix(vec3(lP), c, 1.0 - uPinkGuard * 0.85);
        mineralRose += vec3(0.004, 0.008, 0.005) * uPinkGuard * pinkHot;
        c = mix(c, mineralRose, pinkHot);
      }

      //    b) Aravalli Botanical Green Harmonizer: pulls oversaturated neon/emerald
      //       greens toward dusty Rajasthan Neem Canopy Olive (#4b6339).
      float greenDom = clamp((c.g - max(c.r, c.b)) / max(maxC, 1e-4), 0.0, 1.0);
      float greenHot = smoothstep(0.10, 0.42, greenDom) * smoothstep(0.10, 0.30, chroma);
      if (greenHot > 0.001 && uGreenTame > 0.001) {
        float lG = dot(c, LUMA_W);
        vec3 oliveShift = mix(vec3(lG), c, 1.0 - uGreenTame * 0.90);
        // Warm neon green slightly toward arid olive (tiny +R, -B)
        oliveShift.r += 0.022 * uGreenTame * greenHot;
        oliveShift.b -= 0.014 * uGreenTame * greenHot;
        c = mix(c, oliveShift, greenHot);
      }

      // 6. Luma-preserving global saturation
      float luma3 = dot(c, LUMA_W);
      c = mix(vec3(luma3), c, uSaturation);

      // 7. Subtle optical vignette (wider, gentler cinema falloff)
      vec2 d = vUv - 0.5;
      float vig = 1.0 - dot(d, d) * uVignette * 1.55;
      c *= clamp(vig, 0.76, 1.0);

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
  composer.addPass(new SMAAPass());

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
      const mid = params.midTint ?? [1, 1, 1];
      (u.uMidTint.value as THREE.Vector3).set(mid[0], mid[1], mid[2]);
      u.uShadowRecover.value = params.shadowRecover ?? 0.14;
      u.uShoulder.value = params.shoulder ?? 0.18;
      u.uPinkGuard.value = params.pinkGuard ?? 0.22;
      u.uGreenTame.value = params.greenTame ?? 0.22;
      u.uWarmth.value = params.warmth ?? 0.0;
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
