/**
 * water.ts — Water Pass 2 animated lake shader (W11 + W32 Anti-Plastic Overhaul):
 * - Uses Three.js built-in `cameraPosition` so Fresnel, specular, and distance
 *   fog work at all camera positions (BUG-0028).
 * - W32: Rotates 3 normal-map octaves by non-collinear angles (0, 37, 73 deg)
 *   + adds world-space capillary micro-ripples to eliminate parallel
 *   corrugated-plastic specular banding across Man Sagar Lake.
 * - Authentic Man Sagar turbid olive-teal depth gradient (Theme Bible c36
 *   #5e7562 shallow -> #1e2e28 deep) with subtle organic turbidity variation.
 * - Balanced Schlick Fresnel + dual-lobe organic sun/moon glitter.
 */

import * as THREE from "three";

export interface WaterSystem {
  material: THREE.ShaderMaterial;
  update: (timeSec: number) => void;
  setSky: (sunDir: THREE.Vector3, sunColor: THREE.Color, skyColor: THREE.Color) => void;
  setFog: (color: THREE.Color, density: number) => void;
  dispose: () => void;
}

function fallbackNormalTexture(): THREE.Texture {
  const size = 16;
  const data = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const i = (y * size + x) * 4;
      const a = (x / size) * Math.PI * 2;
      const b = (y / size) * Math.PI * 2;
      data[i] = Math.round(128 + 20 * Math.sin(a) * Math.cos(b));
      data[i + 1] = Math.round(128 + 20 * Math.cos(a + b));
      data[i + 2] = 255;
      data[i + 3] = 255;
    }
  }
  const tex = new THREE.DataTexture(data, size, size);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.needsUpdate = true;
  return tex;
}

export function createWaterSystem(normalTexture: THREE.Texture | null): WaterSystem {
  const tex = normalTexture ?? fallbackNormalTexture();
  const ownsTexture = !normalTexture;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;

  const material = new THREE.ShaderMaterial({
    name: "water",
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    uniforms: {
      uTime: { value: 0 },
      uNormalMap: { value: tex },
      uSunDir: { value: new THREE.Vector3(0.5, 0.6, 0.5).normalize() },
      uSunColor: { value: new THREE.Color(0xffcb96) },
      uSkyColor: { value: new THREE.Color(0xdca078) },
      uShallowColor: { value: new THREE.Color(0x5e7562) },
      uDeepColor: { value: new THREE.Color(0x1e2e28) },
      uShoreColor: { value: new THREE.Color(0x8d8064) },
      uNightFactor: { value: 0 },
      fogColor: { value: new THREE.Color(0xdca078) },
      fogDensity: { value: 0.000175 },
    },
    vertexShader: /* glsl */ `
      uniform float uTime;
      attribute vec3 color;
      varying vec3 vWorldPos;
      varying vec2 vUv;
      varying float vDepth;
      void main() {
        vUv = uv;
        vDepth = color.r;
        vec3 p = position;
        // Damp gentle multi-directional surface swells near shore
        float swellMask = smoothstep(0.0, 1.0, vDepth);
        float w1 = sin(p.x * 0.43 + p.z * 0.29 + uTime * 0.80);
        float w2 = sin(-p.x * 0.27 + p.z * 0.61 + uTime * 1.08);
        p.y += swellMask * (0.028 * w1 + 0.022 * w2);
        vWorldPos = p;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      uniform sampler2D uNormalMap;
      uniform float uTime;
      uniform vec3 uSunDir;
      uniform vec3 uSunColor;
      uniform vec3 uSkyColor;
      uniform vec3 uShallowColor;
      uniform vec3 uDeepColor;
      uniform vec3 uShoreColor;
      uniform float uNightFactor;
      uniform vec3 fogColor;
      uniform float fogDensity;
      varying vec3 vWorldPos;
      varying vec2 vUv;
      varying float vDepth;

      // Non-collinear 2D rotation matrices (37 deg & 73 deg) break up
      // parallel tiling stripes in the normal map
      const mat2 ROT37 = mat2(0.7986, -0.6018, 0.6018, 0.7986);
      const mat2 ROT73 = mat2(0.2924, -0.9563, 0.9563, 0.2924);

      void main() {
        // World-space UV prevents mesh-seam stretching and keeps wave scale uniform
        vec2 wUv = vWorldPos.xz * 0.055;
        vec2 uv1 = wUv * 0.72 + vec2(uTime * 0.015, uTime * 0.010);
        vec2 uv2 = (ROT37 * wUv) * 1.65 + vec2(-uTime * 0.018, uTime * 0.014);
        vec2 uv3 = (ROT73 * wUv) * 3.45 + vec2(uTime * 0.011, -uTime * 0.021);

        vec3 n1 = texture2D(uNormalMap, uv1).rgb * 2.0 - 1.0;
        vec3 n2 = texture2D(uNormalMap, uv2).rgb * 2.0 - 1.0;
        vec3 n3 = texture2D(uNormalMap, uv3).rgb * 2.0 - 1.0;

        // Rotate sampled tangent normals back into world XZ frame
        vec2 xy1 = n1.xy;
        vec2 xy2 = transpose(ROT37) * n2.xy;
        vec2 xy3 = transpose(ROT73) * n3.xy;

        // High-frequency isotropic capillary micro-ripples (eliminates smooth plastic look)
        float capA = sin(vWorldPos.x * 2.3 + vWorldPos.z * 1.7 + uTime * 1.9);
        float capB = cos(vWorldPos.x * 1.4 - vWorldPos.z * 2.8 - uTime * 1.5);
        vec2 capXY = vec2(capA + capB * 0.6, capB - capA * 0.6) * 0.09;

        // Procedural shore-normal ripple bands in shallow water (depth < 1.8 m)
        float shoreZone = 1.0 - smoothstep(0.05, 1.8, vDepth);
        float shoreWave = sin(vDepth * 12.0 - uTime * 2.0 + n1.x * 1.8);
        float shoreRipple = shoreZone * shoreWave * 0.18;

        // Distance-damped micro-detail so distant lake doesn't alias
        vec3 viewVec = cameraPosition - vWorldPos;
        float dist = length(viewVec);
        vec3 viewDir = viewVec / max(dist, 0.001);
        float detailFade = 1.0 - smoothstep(120.0, 900.0, dist);

        vec2 nXY = xy1 * 0.42 + xy2 * 0.34 + xy3 * (0.24 * (0.35 + 0.65 * detailFade))
                 + capXY * detailFade
                 + vec2(shoreRipple, shoreRipple * 0.65);
        vec3 n = normalize(vec3(nXY.x, 2.35, nXY.y));

        // Depth-based water body color: Man Sagar turbid olive -> deep green-slate
        float depthT = clamp(vDepth / 4.2, 0.0, 1.0);
        // Subtle organic turbidity mottling across the lake surface
        float turb = 0.92 + 0.14 * sin(vWorldPos.x * 0.025 + n1.x) * cos(vWorldPos.z * 0.022 + n2.y);
        vec3 bodyCol = mix(uShallowColor, uDeepColor, smoothstep(0.0, 1.0, depthT)) * turb;

        // Wet-sand shore rim (< 0.32 m) + soft lapping foam whisper
        float shoreRim = 1.0 - smoothstep(0.0, 0.32, vDepth);
        float foamBand = smoothstep(0.58, 0.94, shoreWave) * (1.0 - smoothstep(0.02, 0.52, vDepth)) * 0.20;
        bodyCol = mix(bodyCol, uShoreColor, shoreRim * 0.68);
        bodyCol += vec3(0.84, 0.85, 0.82) * foamBand * (1.0 - 0.72 * uNightFactor);

        // Realistic Schlick Fresnel: keeps deep olive-teal legible from mid-angles,
        // reflects warm sky/horizon cleanly at grazing angles without turning flat beige
        float NdotV = max(dot(viewDir, n), 0.0);
        float fres = pow(1.0 - NdotV, 4.5);
        float refl = clamp(0.08 + 0.44 * fres, 0.0, 0.54);
        refl *= (1.0 - shoreRim * 0.65) * mix(1.0, 0.48, uNightFactor);
        vec3 nightSkyTint = mix(uSkyColor, vec3(0.05, 0.09, 0.17), uNightFactor * 0.78);
        vec3 skyRefl = mix(nightSkyTint * 0.64, nightSkyTint * 0.95, fres);
        vec3 col = mix(bodyCol, skyRefl, refl);

        // Organic broken sun/moon glitter: tight sparkle peaks + subtle sheen
        vec3 sunDir = normalize(uSunDir);
        vec3 h = normalize(viewDir + sunDir);
        float NdotH = max(dot(n, h), 0.0);
        float grazingBoost = 1.0 + 1.15 * pow(1.0 - NdotV, 2.2);
        float specSharp = pow(NdotH, 260.0);
        float specBroad = pow(NdotH, 48.0);
        vec3 glintCol = mix(uSunColor, vec3(0.72, 0.83, 0.98), uNightFactor * 0.72);
        float nightGlint = mix(1.0, 2.4, uNightFactor);
        col += glintCol * (specSharp * 1.85 * grazingBoost + specBroad * 0.15) * nightGlint;

        // FogExp2 match (ShaderMaterial ignores scene.fog)
        float fog = 1.0 - exp(-fogDensity * fogDensity * dist * dist);
        vec3 wFog = mix(fogColor, vec3(0.05, 0.08, 0.15), uNightFactor * 0.72);
        col = mix(col, wFog, clamp(fog, 0.0, 1.0));

        // Soft shoreline alpha fade (0.62 at edge -> 0.95 in deep water)
        float alpha = mix(0.62, 0.95, smoothstep(0.0, 0.45, vDepth));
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
      // Night-adaptive water body & shore colors: scale with sky luminance
      const l = skyColor.getHSL({ h: 0, s: 0, l: 0 }).l;
      const k = THREE.MathUtils.clamp(l / 0.48, 0.14, 1.0);
      const nightFactor = THREE.MathUtils.clamp(1.0 - (l - 0.12) / 0.30, 0.0, 1.0);
      material.uniforms.uNightFactor.value = nightFactor;
      (material.uniforms.uShallowColor.value as THREE.Color)
        .setHex(0x5e7562).multiplyScalar(k); // Bible c36 Man Sagar turbid olive
      (material.uniforms.uDeepColor.value as THREE.Color)
        .setHex(0x1e2e28).multiplyScalar(Math.max(0.18, k));
      (material.uniforms.uShoreColor.value as THREE.Color)
        .setHex(0x8d8064).multiplyScalar(k);
    },
    setFog(color: THREE.Color, density: number) {
      (material.uniforms.fogColor.value as THREE.Color).copy(color);
      material.uniforms.fogDensity.value = density;
    },
    dispose() {
      material.dispose();
      if (ownsTexture) tex.dispose();
    },
  };
}
