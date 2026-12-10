/**
 * water.ts — Water Pass 2 animated lake shader (W11, BUG-0026):
 * - Fixes dead uCamPos uniform (BUG-0028 proposed): uses Three.js built-in
 *   `cameraPosition` so Fresnel, specular, and distance fog work at all
 *   camera positions (previously stuck at world origin 0,0,0 -> 75% fog wash).
 * - Per-vertex depth (packed in `color.r` by chunkWorker.js buildWater):
 *   smoothly mixes shallow turquoise-teal (#3f7f86) to deep slate (#16333a)
 *   over 0-4 m, with a wet-sand shore rim (< 0.3 m) and soft edge alpha.
 * - Cross-flowing normal samples + procedural shore-normal ripple bands.
 * - Balanced Fresnel + broad & crisp sun-glitter / night moon-glitter lobes.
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
      uDeepColor: { value: new THREE.Color(0x27342c) },
      uShoreColor: { value: new THREE.Color(0x8f8264) },
      uNightFactor: { value: 0 },
      fogColor: { value: new THREE.Color(0xdca078) },
      fogDensity: { value: 0.00016 },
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
        // Damp gentle multi-directional surface swells near shore so shoreline
        // edges stay clean without clipping above/below the beach
        float swellMask = smoothstep(0.0, 1.0, vDepth);
        float w1 = sin(p.x * 0.52 + p.z * 0.27 + uTime * 0.85);
        float w2 = sin(-p.x * 0.31 + p.z * 0.68 + uTime * 1.15);
        p.y += swellMask * (0.032 * w1 + 0.024 * w2);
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

      void main() {
        // Cross-flowing ripple normals (opposing directions avoid diagonal striping)
        vec2 uv1 = vUv * 0.85 + vec2(uTime * 0.014, uTime * 0.009);
        vec2 uv2 = vUv * 2.65 + vec2(-uTime * 0.019, uTime * 0.015);
        vec2 uv3 = vUv * 5.80 + vec2(uTime * 0.008, -uTime * 0.022);
        vec3 n1 = texture2D(uNormalMap, uv1).rgb * 2.0 - 1.0;
        vec3 n2 = texture2D(uNormalMap, uv2).rgb * 2.0 - 1.0;
        vec3 n3 = texture2D(uNormalMap, uv3).rgb * 2.0 - 1.0;

        // Procedural shore-normal ripple bands in shallow water (depth < 1.8 m)
        float shoreZone = 1.0 - smoothstep(0.05, 1.8, vDepth);
        float shoreWave = sin(vDepth * 13.0 - uTime * 2.1 + n1.x * 1.6);
        float shoreRipple = shoreZone * shoreWave * 0.22;

        vec2 nXY = (n1.xy * 0.55 + n2.xy * 0.35 + n3.xy * 0.20) + vec2(shoreRipple, shoreRipple * 0.7);
        vec3 n = normalize(vec3(nXY.x, 3.2, nXY.y));

        // Built-in cameraPosition (fixes BUG-0028 dead uCamPos)
        vec3 viewVec = cameraPosition - vWorldPos;
        float dist = length(viewVec);
        vec3 viewDir = viewVec / max(dist, 0.001);

        // Depth-based water body color: shallow turquoise-teal -> deep dark slate over 0..4 m
        float depthT = clamp(vDepth / 4.0, 0.0, 1.0);
        vec3 bodyCol = mix(uShallowColor, uDeepColor, smoothstep(0.0, 1.0, depthT));

        // Wet-sand shore rim for depth < 0.3 m + subtle lapping foam whisper
        float shoreRim = 1.0 - smoothstep(0.0, 0.32, vDepth);
        float foamBand = smoothstep(0.55, 0.92, shoreWave) * (1.0 - smoothstep(0.02, 0.55, vDepth)) * 0.22;
        bodyCol = mix(bodyCol, uShoreColor, shoreRim * 0.72);
        bodyCol += vec3(0.85, 0.88, 0.90) * foamBand * (1.0 - 0.7 * uNightFactor);

        // Balanced Fresnel: aerial floor ~0.16 (avoids flat olive), grazing cap ~0.62
        // (preserves depth gradient from causeway/ground level instead of white-out)
        float NdotV = max(dot(viewDir, n), 0.0);
        float fres = pow(1.0 - NdotV, 4.0);
        float refl = clamp(0.14 + 0.36 * fres, 0.0, 0.52);
        // Dampen reflection right at the wet-sand rim and at night so depth &
        // dark midnight water stay legible against moon-glitter
        refl *= (1.0 - shoreRim * 0.65) * mix(1.0, 0.55, uNightFactor);
        vec3 nightSkyTint = mix(uSkyColor, vec3(0.06, 0.10, 0.18), uNightFactor * 0.75);
        vec3 skyRefl = mix(nightSkyTint * 0.72, nightSkyTint, fres);
        vec3 col = mix(bodyCol, skyRefl, refl);

        // Sun / moon glitter: crisp sparkle core + V0.11 broad sheen lobe
        vec3 sunDir = normalize(uSunDir);
        vec3 h = normalize(viewDir + sunDir);
        float NdotH = max(dot(n, h), 0.0);
        float grazingBoost = 1.0 + 1.5 * pow(1.0 - NdotV, 2.0);
        float specSharp = pow(NdotH, 220.0);
        float specBroad = pow(NdotH, 36.0);
        // Moon-glitter boost at night so 21:00 lake shows silver-blue shimmer
        vec3 glintCol = mix(uSunColor, vec3(0.75, 0.85, 1.0), uNightFactor * 0.7);
        float nightGlint = mix(1.0, 3.2, uNightFactor);
        col += glintCol * (specSharp * 2.1 * grazingBoost + specBroad * 0.22) * nightGlint;

        // FogExp2 match (ShaderMaterial ignores scene.fog); dampen warm dusk-fog
        // bleed on water when nightFactor is active (sky.ts dusk->night interp)
        float fog = 1.0 - exp(-fogDensity * fogDensity * dist * dist);
        vec3 wFog = mix(fogColor, vec3(0.04, 0.06, 0.12), uNightFactor * 0.75);
        col = mix(col, wFog, clamp(fog, 0.0, 1.0));

        // Soft shoreline alpha fade (0.60 at edge -> 0.94 in deep water)
        float alpha = mix(0.60, 0.94, smoothstep(0.0, 0.45, vDepth));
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
        .setHex(0x5e7562).multiplyScalar(k);   // V0.15: turbid olive-green (real Man Sagar is a sediment-rich urban lake)
      (material.uniforms.uDeepColor.value as THREE.Color)
        .setHex(0x27342c).multiplyScalar(Math.max(0.18, k));
      (material.uniforms.uShoreColor.value as THREE.Color)
        .setHex(0x8f8264).multiplyScalar(k);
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
