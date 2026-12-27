/**
 * postfx.ts — EffectComposer stack (SPEC-ENGINE §5, W14 + W32 V2 GTA-6 Grade):
 * RenderPass -> GTAOPass (try/catch, silently skippable)
 *   -> UnrealBloomPass (Jimenez soft-knee excess-only + HDR firefly clamp)
 *   -> SMAAPass (linear-srgb, pre-OutputPass per Three.js contract)
 *   -> OutputPass only when grading is disabled (otherwise fused below)
 *   -> ColorGradePass (W32 V2 GTA-6 Filmic LUT: smart vibrance, shadow detail
 *      recovery, Kodak-style S-curve & highlight shoulder, split-tone 3-way
 *      lift/mid/gain, surgical Bible pink & green harmonizers, 35mm micro-grain)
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
import type { QualityTier } from "./types";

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
  vibrance?: number;
  grain?: number;
}

export interface PostFXSystem {
  readonly composer: EffectComposer;
  readonly aoActive: boolean;
  readonly gradeEnabled: boolean;
  render(): void;
  setSize(width: number, height: number): void;
  setPixelRatio(ratio: number): void;
  setTier(tier: QualityTier): void;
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

/* ---------------- Final sRGB Color Grade pass (W32 V2 GTA-6 Filmic LUT) ---------------- */

const ColorGradeShader = {
  uniforms: {
    tDiffuse: { value: null as THREE.Texture | null },
    uContrast: { value: 1.18 },
    uSaturation: { value: 1.14 },
    uVibrance: { value: 0.24 },
    uGrain: { value: 0.014 },
    uLift: { value: new THREE.Vector3(-0.006, -0.006, 0.008) },
    uMidTint: { value: new THREE.Vector3(1.02, 1.0, 0.97) },
    uGain: { value: new THREE.Vector3(1.10, 1.01, 0.87) },
    uVignette: { value: 0.16 },
    uShadowRecover: { value: 0.08 },
    uShoulder: { value: 0.14 },
    uPinkGuard: { value: 0.18 },
    uGreenTame: { value: 0.24 },
    uWarmth: { value: 0.06 },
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
    uniform float uVibrance;
    uniform float uGrain;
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

    float hash12(vec2 p) {
      vec3 p3 = fract(vec3(p.xyx) * 0.1031);
      p3 += dot(p3, p3.yzx + 33.33);
      return fract((p3.x + p3.y) * p3.z);
    }

    void main() {
      // This is the final screen pass. Use the active renderer exposure and
      // transfer function before the display-referred grade, exactly once.
      gl_FragColor = texture2D(tDiffuse, vUv);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      vec4 tex = gl_FragColor;
      vec3 c = max(tex.rgb, vec3(0.0));

      // 1. Multiplicative shadow detail recovery (0.04..0.34 luma):
      //    opens architectural detail in shaded alleys while keeping deep night
      //    skies and true darks rich instead of lifting them to grey milk.
      float luma0 = dot(c, LUMA_W);
      float darkBand = smoothstep(0.035, 0.12, luma0) * (1.0 - smoothstep(0.18, 0.42, luma0));
      c *= (1.0 + uShadowRecover * darkBand * 0.85);

      // 2. Kodak-style Filmic S-curve contrast around mid-grey pivot (0.43),
      //    protected near 0 so night silhouettes retain subtle relief.
      float luma1 = dot(c, LUMA_W);
      float contrastMask = smoothstep(0.015, 0.14, luma1);
      vec3 contrasted = max((c - 0.43) * uContrast + 0.43, vec3(0.0));
      c = mix(c, contrasted, contrastMask);

      // 3. Soft filmic highlight shoulder rolloff above 0.82 so sunlit chuna
      //    plaster and golden sun glow compress smoothly without clipping.
      vec3 over = max(c - vec3(0.82), vec3(0.0));
      // Affect only the excess. Mixing .82 back into *all* pixels was
      // lifting near-black to a flat, brown pedestal at golden hour.
      c = min(c,vec3(0.82)) + over / (vec3(1.) + over * uShoulder * 3.15);

      // 4. Split-tone 3-way grade: cool shadow lift + warm midtone tint + sunlit gain
      float luma2 = dot(c, LUMA_W);
      float shadowMask = clamp(1.0 - smoothstep(0.0, 0.46, luma2), 0.0, 1.0);
      float midMask = 4.0 * luma2 * (1.0 - luma2);
      float hiMask = smoothstep(0.30, 0.88, luma2);
      c = c * mix(vec3(1.0), uMidTint, midMask * 0.72);
      c = c * mix(vec3(1.0), uGain, 0.42 + 0.58 * hiMask) + uLift * shadowMask;
      c = max(c, vec3(0.0));

      // Atmospheric golden warmth weighted toward sunlit midtones/highlights so
      // shadowed facades keep cool opposite-sky fill instead of turning muddy red.
      float warmWeight = mix(0.28, 1.0, smoothstep(0.14, 0.68, luma2));
      c.r *= (1.0 + uWarmth * 0.34 * warmWeight);
      c.g *= (1.0 + uWarmth * 0.08 * warmWeight);
      c.b *= (1.0 - uWarmth * 0.24 * warmWeight);

      // 5. Smart Vibrance: lifts muted sandstone, sky, and shadow tones without
      //    over-driving already saturated reds or sunset highlights.
      float maxV = max(c.r, max(c.g, c.b));
      float minV = min(c.r, min(c.g, c.b));
      float satV = (maxV - minV) / max(maxV, 1e-4);
      float vibBoost = 1.0 + uVibrance * (1.0 - satV) * (1.0 - satV * 0.45);
      float lumaV = dot(c, LUMA_W);
      c = mix(vec3(lumaV), c, vibBoost);

      // 6. Surgical Selective Hue Harmonizer (Theme Bible Law — anti-San-Andreas):
      //    a) Only tames neon/cherry-red clipping (>0.34 chroma) into velvety Jaipur rose
      float maxC = max(c.r, max(c.g, c.b));
      float minC = min(c.r, min(c.g, c.b));
      float chroma = maxC - minC;
      float redDom = clamp((c.r - max(c.g, c.b)) / max(maxC, 1e-4), 0.0, 1.0);
      float pinkHot = smoothstep(0.34, 0.70, redDom) * smoothstep(0.24, 0.48, chroma);
      if (pinkHot > 0.001 && uPinkGuard > 0.001) {
        float lP = dot(c, LUMA_W);
        vec3 mineralRose = mix(vec3(lP), c, 1.0 - uPinkGuard * 0.65);
        mineralRose += vec3(0.003, 0.006, 0.004) * uPinkGuard * pinkHot;
        c = mix(c, mineralRose, pinkHot);
      }

      //    b) Aravalli Botanical Green Harmonizer: pulls oversaturated neon/emerald
      //       greens toward dusty Rajasthan Neem Canopy Olive (#4b6339).
      float greenDom = clamp((c.g - max(c.r, c.b)) / max(maxC, 1e-4), 0.0, 1.0);
      float greenHot = smoothstep(0.10, 0.42, greenDom) * smoothstep(0.10, 0.30, chroma);
      if (greenHot > 0.001 && uGreenTame > 0.001) {
        float lG = dot(c, LUMA_W);
        vec3 oliveShift = mix(vec3(lG), c, 1.0 - uGreenTame * 0.85);
        oliveShift.r += 0.024 * uGreenTame * greenHot;
        oliveShift.b -= 0.015 * uGreenTame * greenHot;
        c = mix(c, oliveShift, greenHot);
      }

      // 7. Luma-preserving global saturation
      float luma3 = dot(c, LUMA_W);
      c = mix(vec3(luma3), c, uSaturation);

      // 8. Subtle 35mm cinema micro-grain (midtone-weighted, zero in deep black/white)
      if (uGrain > 0.0005) {
        float gMask = 4.0 * clamp(luma3, 0.0, 1.0) * (1.0 - clamp(luma3, 0.0, 1.0));
        float noise = (hash12(gl_FragCoord.xy) - 0.5) * 2.0;
        c += vec3(noise) * uGrain * gMask;
      }

      // 9. Subtle optical cinema vignette
      vec2 d = vUv - 0.5;
      float vig = 1.0 - dot(d, d) * uVignette * 1.55;
      c *= clamp(vig, 0.74, 1.0);

      // A smooth toe after hue operations keeps saturated lamps from
      // crushing their weak channels without flooring every dark colour.
      c = sqrt(max(c,vec3(0.))*max(c,vec3(0.)) + vec3(.00018));
      gl_FragColor = vec4(min(c,vec3(1.0)), tex.a);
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
      samples: 0,
      depthBuffer: true,
      depthTexture: new THREE.DepthTexture(width, height, THREE.UnsignedIntType),
    },
  );
  const composer = new EffectComposer(renderer, target);
  // Only RenderPass needs a depth attachment. Keep the scene in the
  // depth-backed buffer at frame start, regardless of last frame's swaps.
  // The other target only receives opaque fullscreen shader output.
  const sceneBuffer = composer.readBuffer;
  const colorBuffer = composer.writeBuffer;
  colorBuffer.depthTexture?.dispose();
  colorBuffer.depthTexture = null;
  colorBuffer.depthBuffer = false;
  const renderFrame = () => {
    composer.readBuffer = sceneBuffer;
    composer.writeBuffer = colorBuffer;
    composer.render();
  };
  composer.setPixelRatio(pixelRatio);
  composer.setSize(width, height);

  composer.addPass(new RenderPass(scene, camera));

  // Reconstruct normals from the opaque depth already written by RenderPass.
  // This avoids a second city submission (including skinning and batching).
  // AO reads the scene color and depth while writing only to the color target.
  let aoScale = 0.5;
  let bloomScale = 0.65;
  let gtao: GTAOPass | null = null;
  try {
    const ao = new GTAOPass(scene, camera, width, height, {
      depthTexture: composer.readBuffer.depthTexture!,
    });
    ao.updateGtaoMaterial({
      radius: LOOK_PRESETS.gtao.radius,
      distanceExponent: LOOK_PRESETS.gtao.distanceExponent,
      thickness: LOOK_PRESETS.gtao.thickness,
      samples: 8,
    });
    ao.updatePdMaterial({ samples: 6, radius: 4, rings: 2 });
    ao.blendIntensity = 0.72;
    // Denoise outputs the filtered occlusion into the other composer target.
    // Multiply by the scene here, saving the default full-resolution copy
    // followed by a destination blend. Preserve the original alpha product.
    ao.output = GTAOPass.OUTPUT.Denoise;
    const composite = ao.copyMaterial;
    composite.uniforms.sceneColor = { value: null };
    composite.uniforms.strength = { value: ao.blendIntensity };
    composite.fragmentShader = /* glsl */ `
      uniform sampler2D tDiffuse;
      uniform sampler2D sceneColor;
      uniform float strength;
      varying vec2 vUv;
      void main() {
        vec4 ao = texture2D(tDiffuse, vUv);
        gl_FragColor = texture2D(sceneColor, vUv) * vec4(mix(vec3(1.), ao.rgb, strength), ao.a);
      }
    `;
    const resize = ao.setSize.bind(ao);
    ao.setSize = (w, h) => resize(Math.max(2, Math.ceil(w * aoScale)), Math.max(2, Math.ceil(h * aoScale)));
    const render = ao.render.bind(ao);
    ao.render = (r, write, read, dt, mask) => {
      composite.uniforms.sceneColor.value = read.texture;
      composite.uniforms.strength.value = ao.blendIntensity;
      const depth = read.depthTexture!;
      if (depth !== ao.depthTexture) {
        ao.depthTexture = depth;
        ao.gtaoMaterial.uniforms.tDepth.value = depth;
        ao.pdMaterial.uniforms.tDepth.value = depth;
        ao.depthRenderMaterial.uniforms.tDepth.value = depth;
      }
      render(r, write, read, dt, mask);
    };
    composer.addPass(ao);
    gtao = ao;
  } catch (err) {
    console.warn("[postfx] GTAOPass unavailable, AO skipped:", (err as Error).message);
  }

  const bloom = new UnrealBloomPass(
    new THREE.Vector2(width, height),
    0.28,
    0.45,
    2.1,
  );
  const softKneeUniforms = THREE.UniformsUtils.clone(SoftKneeHighPassShader.uniforms);
  const oldHighPass = bloom.materialHighPassFilter;
  bloom.highPassUniforms = softKneeUniforms;
  bloom.materialHighPassFilter = new THREE.ShaderMaterial({
    uniforms: softKneeUniforms,
    vertexShader: SoftKneeHighPassShader.vertexShader,
    fragmentShader: SoftKneeHighPassShader.fragmentShader,
  });
  oldHighPass.dispose();
  const resizeBloom = bloom.setSize.bind(bloom);
  bloom.setSize = (w, h) => resizeBloom(Math.max(32, Math.ceil(w * bloomScale)), Math.max(32, Math.ceil(h * bloomScale)));
  composer.addPass(bloom);

  // SMAAPass operates in linear-srgb before OutputPass (Three.js contract)
  const smaaPass = new SMAAPass();
  composer.addPass(smaaPass);

  const output = new OutputPass();
  output.enabled = false;
  composer.addPass(output);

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
        renderFrame();
      } catch (err) {
        if (gtao && gtao.enabled) {
          console.warn("[postfx] GTAO render failed, disabling AO:", (err as Error).message);
          gtao.enabled = false;
          renderFrame();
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
    setTier(tier) {
      const ultra = tier === "ultra";
      aoScale = ultra ? 2 / 3 : 0.5;
      bloomScale = ultra ? 0.85 : tier === "high" ? 0.65 : 0.5;
      gtao?.updateGtaoMaterial({ samples: ultra ? 12 : 8 });
      const { width: w, height: h } = composer.readBuffer;
      gtao?.setSize(w, h);
      bloom.setSize(w, h);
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
      u.uVibrance.value = params.vibrance ?? 0.22;
      u.uGrain.value = params.grain ?? 0.012;
      (u.uLift.value as THREE.Vector3).set(params.lift[0], params.lift[1], params.lift[2]);
      (u.uGain.value as THREE.Vector3).set(params.gain[0], params.gain[1], params.gain[2]);
      u.uVignette.value = params.vignette;
      const mid = params.midTint ?? [1, 1, 1];
      (u.uMidTint.value as THREE.Vector3).set(mid[0], mid[1], mid[2]);
      u.uShadowRecover.value = params.shadowRecover ?? 0.08;
      u.uShoulder.value = params.shoulder ?? 0.14;
      u.uPinkGuard.value = params.pinkGuard ?? 0.18;
      u.uGreenTame.value = params.greenTame ?? 0.24;
      u.uWarmth.value = params.warmth ?? 0.0;
    },
    setSMAA(on: boolean) {
      smaaPass.enabled = on;
    },
    setGradeEnabled(on: boolean) {
      output.enabled = !on;
      gradePass.enabled = on;
    },
    dispose() {
      gtao?.dispose();
      gtao?.gtaoMaterial.dispose();
      gtao?.blendMaterial.dispose();
      bloom.dispose();
      smaaPass.dispose();
      output.dispose();
      gradePass.dispose();
      composer.dispose();
    },
  };
}
