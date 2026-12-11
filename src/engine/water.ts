/**
 * water.ts — GTA-6 Procedural Anti-Aliased Lake Shader (W32 V2 Overhaul):
 * - Pure analytical 5-octave domain-warped wave field in world XZ space
 *   (ZERO tiled normal map sampling -> completely eliminates repeating
 *   waffle/moiré grid patterns across Man Sagar Lake at any altitude).
 * - Distance-aware frequency anti-aliasing so distant water transitions
 *   smoothly into a silky glass mirror without pixel shimmer.
 * - Physical vertical + sun-directional sky-gradient Fresnel reflections
 *   (cerulean day, coral-apricot/rose/cobalt golden hour, deep midnight
 *   indigo + warm Jaipur city glow at night).
 * - Dual-lobe GGX-style sun/moon glitter path + authentic Man Sagar
 *   turbid olive-teal depth gradient (Theme Bible c36) & lapping shore rim.
 */

import * as THREE from "three";

export interface WaterSystem {
  material: THREE.ShaderMaterial;
  update: (timeSec: number) => void;
  setSky: (sunDir: THREE.Vector3, sunColor: THREE.Color, skyColor: THREE.Color) => void;
  setFog: (color: THREE.Color, density: number) => void;
  dispose: () => void;
}

export function createWaterSystem(_normalTexture: THREE.Texture | null): WaterSystem {
  const material = new THREE.ShaderMaterial({
    name: "water",
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    uniforms: {
      uTime: { value: 0 },
      uSunDir: { value: new THREE.Vector3(0.5, 0.6, 0.5).normalize() },
      uSunColor: { value: new THREE.Color(0xffcb96) },
      uSkyColor: { value: new THREE.Color(0xdca078) },
      uShallowColor: { value: new THREE.Color(0x5a7460) },
      uDeepColor: { value: new THREE.Color(0x162624) },
      uShoreColor: { value: new THREE.Color(0x8d8064) },
      uNightFactor: { value: 0 },
      uGoldenFactor: { value: 0 },
      fogColor: { value: new THREE.Color(0xdca078) },
      fogDensity: { value: 0.000175 },
    },
    vertexShader: /* glsl */ `
      uniform float uTime;
      attribute vec3 color;
      varying vec3 vWorldPos;
      varying float vDepth;
      void main() {
        vDepth = color.r;
        vec3 p = position;
        // Gentle non-harmonic surface swells damped smoothly at the shoreline
        float swellMask = smoothstep(0.0, 1.2, vDepth);
        float w1 = sin(p.x * 0.19 + p.z * 0.13 + uTime * 0.72);
        float w2 = sin(-p.x * 0.11 + p.z * 0.23 + uTime * 0.94);
        p.y += swellMask * (0.024 * w1 + 0.018 * w2);
        vWorldPos = p;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      uniform float uTime;
      uniform vec3 uSunDir;
      uniform vec3 uSunColor;
      uniform vec3 uSkyColor;
      uniform vec3 uShallowColor;
      uniform vec3 uDeepColor;
      uniform vec3 uShoreColor;
      uniform float uNightFactor;
      uniform float uGoldenFactor;
      uniform vec3 fogColor;
      uniform float fogDensity;
      varying vec3 vWorldPos;
      varying float vDepth;

      // Smooth 2D value noise + analytic gradient for organic domain-warped ripples
      vec2 hash22(vec2 p) {
        p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
        return -1.0 + 2.0 * fract(sin(p) * 43758.5453123);
      }

      // Returns vec3(value, dVal/dx, dVal/dy) — C2 quintic gradient noise
      vec3 noised(vec2 p) {
        vec2 i = floor(p);
        vec2 f = fract(p);
        vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
        vec2 du = 30.0 * f * f * (f * (f - 2.0) + 1.0);

        vec2 ga = hash22(i + vec2(0.0, 0.0));
        vec2 gb = hash22(i + vec2(1.0, 0.0));
        vec2 gc = hash22(i + vec2(0.0, 1.0));
        vec2 gd = hash22(i + vec2(1.0, 1.0));

        float va = dot(ga, f - vec2(0.0, 0.0));
        float vb = dot(gb, f - vec2(1.0, 0.0));
        float vc = dot(gc, f - vec2(0.0, 1.0));
        float vd = dot(gd, f - vec2(1.0, 1.0));

        float val = va + u.x * (vb - va) + u.y * (vc - va) + u.x * u.y * (va - vb - vc + vd);
        vec2 grad = ga + u.x * (gb - ga) + u.y * (gc - ga) + u.x * u.y * (ga - gb - gc + gd)
                  + du * (u.yx * (va - vb - vc + vd) + vec2(vb - va, vc - va));
        return vec3(val, grad);
      }

      const mat2 OCT_ROT = mat2(0.80, -0.60, 0.60, 0.80);

      // Analytical sky gradient reflection matching GTA-6 Day / Golden / Night sky dome
      vec3 evalSkyReflection(vec3 reflDir, vec3 sunDir) {
        float elev = clamp(reflDir.y, 0.0, 1.0);
        float sunDot = max(dot(reflDir, sunDir), 0.0);

        // Day sky: cerulean zenith -> warm azure-cream horizon
        vec3 dayZenith = vec3(0.06, 0.19, 0.44);
        vec3 dayMid    = vec3(0.20, 0.42, 0.72);
        vec3 dayHoriz  = vec3(0.56, 0.70, 0.84);
        vec3 daySky = mix(dayHoriz, dayMid, smoothstep(0.0, 0.28, elev));
        daySky = mix(daySky, dayZenith, smoothstep(0.22, 0.82, elev));

        // Golden hour sky: glowing apricot-coral horizon -> dusty rose -> twilight cobalt
        vec3 goldZenith = vec3(0.05, 0.10, 0.28);
        vec3 goldMid    = vec3(0.46, 0.24, 0.30);
        vec3 goldHoriz  = vec3(0.95, 0.44, 0.22);
        vec3 goldSky = mix(goldHoriz, goldMid, smoothstep(0.0, 0.22, elev));
        goldSky = mix(goldSky, goldZenith, smoothstep(0.18, 0.68, elev));
        goldSky += vec3(1.0, 0.56, 0.24) * pow(sunDot, 5.0) * (1.0 - smoothstep(0.0, 0.45, elev)) * 0.65;

        // Night sky: deep midnight-indigo zenith -> royal navy -> warm Jaipur sodium horizon
        vec3 nightZenith = vec3(0.010, 0.018, 0.052);
        vec3 nightMid    = vec3(0.024, 0.044, 0.110);
        vec3 nightHoriz  = vec3(0.125, 0.078, 0.056);
        vec3 nightSky = mix(nightHoriz, nightMid, smoothstep(0.0, 0.20, elev));
        nightSky = mix(nightSky, nightZenith, smoothstep(0.16, 0.65, elev));

        vec3 sky = mix(daySky, goldSky, uGoldenFactor);
        sky = mix(sky, nightSky, uNightFactor);
        // Gently blend with engine sky tint so dawn/dusk transitions remain coherent
        sky = mix(sky, uSkyColor * mix(0.85, 0.45, uNightFactor), 0.20);
        return sky;
      }

      void main() {
        vec3 viewVec = cameraPosition - vWorldPos;
        float dist = length(viewVec);
        vec3 viewDir = viewVec / max(dist, 0.001);

        // Smooth distance-based anti-aliasing (eliminates far-field pixel shimmer)
        float midFade  = 1.0 - smoothstep(140.0, 950.0, dist);
        float fineFade = 1.0 - smoothstep(35.0, 320.0, dist);
        float swellFade = 1.0 - smoothstep(450.0, 2600.0, dist);

        // 5-octave domain-warped procedural ripple gradients (ZERO tiling)
        vec2 p0 = vWorldPos.xz * 0.042 + vec2(uTime * 0.045, uTime * 0.028);
        vec3 n0 = noised(p0);

        // Domain warp using low-frequency swell
        vec2 warp = n0.yz * 0.35;
        vec2 p1 = (OCT_ROT * (vWorldPos.xz * 0.115 + warp)) + vec2(-uTime * 0.072, uTime * 0.054);
        vec3 n1 = noised(p1);

        vec2 p2 = (OCT_ROT * (OCT_ROT * vWorldPos.xz * 0.29 + n1.yz * 0.18)) + vec2(uTime * 0.11, -uTime * 0.085);
        vec3 n2 = noised(p2);

        vec2 p3 = (OCT_ROT * vWorldPos.xz * 0.78) + vec2(-uTime * 0.16, -uTime * 0.12);
        vec3 n3 = noised(p3);

        vec2 p4 = vWorldPos.xz * 1.85 + vec2(uTime * 0.24, -uTime * 0.19);
        vec3 n4 = noised(p4);

        // Combine rotated gradients back into world XZ slope
        vec2 grad = n0.yz * (0.22 * swellFade)
                  + (transpose(OCT_ROT) * n1.yz) * (0.28 * (0.25 + 0.75 * midFade))
                  + n2.yz * (0.22 * midFade)
                  + (transpose(OCT_ROT) * n3.yz) * (0.14 * fineFade)
                  + n4.yz * (0.07 * fineFade);

        // Gentle shore-normal lapping waves in shallow water (< 2.0 m)
        float shoreZone = 1.0 - smoothstep(0.04, 2.0, vDepth);
        float shoreWave = sin(vDepth * 11.0 - uTime * 2.1 + n1.x * 2.2);
        grad += vec2(shoreWave, shoreWave * 0.7) * shoreZone * 0.14 * midFade;

        // Construct smooth physical surface normal (silky, never corrugated plastic)
        vec3 n = normalize(vec3(-grad.x, 3.6, -grad.y));

        // Authentic Man Sagar Lake turbid olive-teal water body
        float depthT = smoothstep(0.0, 1.0, clamp(vDepth / 4.5, 0.0, 1.0));
        float turb = 0.90 + 0.16 * n0.x + 0.06 * n1.x;
        vec3 bodyCol = mix(uShallowColor, uDeepColor, depthT) * turb;

        // Wet-sand shoreline rim + soft organic foam whisper
        float shoreRim = 1.0 - smoothstep(0.0, 0.36, vDepth);
        float foamMask = smoothstep(0.62, 0.95, shoreWave + n2.x * 0.22)
                       * (1.0 - smoothstep(0.02, 0.58, vDepth))
                       * 0.22 * (1.0 - 0.75 * uNightFactor);
        bodyCol = mix(bodyCol, uShoreColor, shoreRim * 0.65);
        bodyCol += vec3(0.86, 0.85, 0.80) * foamMask;

        // Physical Schlick Fresnel (F0 = 0.02 for water) + grazing mirror sky reflection
        float NdotV = max(dot(viewDir, n), 0.0);
        float fresnel = 0.02 + 0.98 * pow(1.0 - NdotV, 4.2);
        float reflWeight = clamp(0.10 + 0.82 * fresnel, 0.0, 0.90);
        reflWeight *= (1.0 - shoreRim * 0.72);

        vec3 sunDir = normalize(uSunDir);
        vec3 reflDir = reflect(-viewDir, n);
        reflDir.y = max(reflDir.y, 0.015);
        vec3 skyRefl = evalSkyReflection(normalize(reflDir), sunDir);

        vec3 col = mix(bodyCol, skyRefl, reflWeight);

        // Dual-lobe sun/moon shimmer highway across Man Sagar Lake
        vec3 halfVec = normalize(viewDir + sunDir);
        float NdotH = max(dot(n, halfVec), 0.0);
        float grazingBoost = 1.0 + 1.6 * pow(1.0 - NdotV, 2.4);
        float specTight = pow(NdotH, 340.0);
        float specSheen = pow(NdotH, 38.0);

        vec3 glintCol = mix(uSunColor, vec3(1.0, 0.64, 0.30), uGoldenFactor * 0.75);
        glintCol = mix(glintCol, vec3(0.70, 0.82, 1.0), uNightFactor * 0.82);
        float glintScale = mix(0.95, 1.38, uGoldenFactor);
        glintScale = mix(glintScale, 1.05, uNightFactor);
        col += glintCol * (specTight * 1.85 * grazingBoost + specSheen * 0.18) * glintScale;

        // Aerial perspective / FogExp2 match + smooth distant horizon blend (no hard horizon seam)
        float fog = 1.0 - exp(-fogDensity * fogDensity * dist * dist);
        float horizFade = smoothstep(320.0, 1600.0, dist) * 0.68;
        vec3 wFog = fogColor;
        float sunAlign = pow(max(dot(-viewDir, sunDir), 0.0), 3.0);
        wFog += vec3(0.28, 0.12, 0.04) * sunAlign * uGoldenFactor * 0.42;
        col = mix(col, wFog, clamp(max(fog, horizFade), 0.0, 1.0));

        // Soft shoreline alpha transition
        float alpha = mix(0.60, 0.97, smoothstep(0.0, 0.50, vDepth));
        gl_FragColor = vec4(col, alpha);
      }
    `,
  });

  return {
    material,
    update(timeSec: number) {
      material.uniforms.uTime.value = timeSec;
    },
    setSky(sunDir: THREE.Vector3, sunColor: THREE.Color, skyColor: THREE.Color) {
      (material.uniforms.uSunDir.value as THREE.Vector3).copy(sunDir);
      (material.uniforms.uSunColor.value as THREE.Color).copy(sunColor);
      (material.uniforms.uSkyColor.value as THREE.Color).copy(skyColor);

      const hsl = skyColor.getHSL({ h: 0, s: 0, l: 0 });
      const l = hsl.l;
      const k = THREE.MathUtils.clamp(l / 0.48, 0.14, 1.0);
      const nightFactor = THREE.MathUtils.clamp(1.0 - (l - 0.14) / 0.28, 0.0, 1.0);
      // Detect golden hour from warm sun color (R >> B) & low-to-mid sky
      const warmth = THREE.MathUtils.clamp((sunColor.r - sunColor.b) * 2.4, 0.0, 1.0);
      const goldenFactor = warmth * (1.0 - nightFactor);

      material.uniforms.uNightFactor.value = nightFactor;
      material.uniforms.uGoldenFactor.value = goldenFactor;

      (material.uniforms.uShallowColor.value as THREE.Color)
        .setHex(0x5a7460).multiplyScalar(k); // Bible c36 Man Sagar turbid olive
      (material.uniforms.uDeepColor.value as THREE.Color)
        .setHex(0x162624).multiplyScalar(Math.max(0.18, k));
      (material.uniforms.uShoreColor.value as THREE.Color)
        .setHex(0x8d8064).multiplyScalar(k);
    },
    setFog(color: THREE.Color, density: number) {
      (material.uniforms.fogColor.value as THREE.Color).copy(color);
      material.uniforms.fogDensity.value = density;
    },
    dispose() {
      material.dispose();
    },
  };
}
