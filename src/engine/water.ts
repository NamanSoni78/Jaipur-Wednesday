/**
 * water.ts — animated lake shader (SPEC-ENGINE §6):
 * two scrolling normal samples (water_normal.png, scales 1.0 / 3.7, speeds
 * 0.014 / 0.026), fresnel mix of deep 0x1a4560 and the sky color, sun
 * specular (Blinn, power 220), alpha 0.93, and a gentle vertex ripple
 * (sin waves, amp 0.05 m, wavelength 9 m) on the worker's subdivided cap.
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
  // small tiling ripple normal so the lake still shimmers if the atlas
  // file is missing
  const size = 8;
  const data = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const i = (y * size + x) * 4;
      data[i] = Math.round(128 + 24 * Math.sin((x / size) * Math.PI * 2));
      data[i + 1] = Math.round(128 + 24 * Math.cos((y / size) * Math.PI * 2));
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
      uDeepColor: { value: new THREE.Color(0x1a4560) },
      uCamPos: { value: new THREE.Vector3() },
      fogColor: { value: new THREE.Color(0xdca078) },
      fogDensity: { value: 0.00016 },
    },
    vertexShader: /* glsl */ `
      uniform float uTime;
      varying vec3 vWorldPos;
      varying vec2 vUv;
      void main() {
        vUv = uv;
        vec3 p = position;
        // gentle ripple: two sin waves, amp 0.05 m, wavelength 9 m
        float w = 6.2831853 / 9.0;
        p.y += 0.05 * sin(p.x * w + uTime * 0.9) + 0.05 * sin(p.z * w * 1.13 + uTime * 1.2);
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
      uniform vec3 uDeepColor;
      uniform vec3 uCamPos;
      uniform vec3 fogColor;
      uniform float fogDensity;
      varying vec3 vWorldPos;
      varying vec2 vUv;

      void main() {
        // two scrolling ripple samples at different scales/speeds
        vec2 uv1 = vUv * 1.0 + uTime * 0.014;
        vec2 uv2 = vUv * 3.7 + uTime * 0.026;
        vec3 n1 = texture2D(uNormalMap, uv1).rgb * 2.0 - 1.0;
        vec3 n2 = texture2D(uNormalMap, uv2).rgb * 2.0 - 1.0;
        vec3 n = normalize(vec3(n1.x + n2.x, 2.6, n1.y + n2.y));

        vec3 viewDir = normalize(uCamPos - vWorldPos);
        // BUG-0010: pow-3 fresnel went ~0 looking straight down from altitude
        // -> flat dark-teal "olive" lake. Exponent 5 + a 22% sky-reflection
        // floor gives a believable bright aerial lake color.
        float fres = pow(1.0 - max(dot(viewDir, n), 0.0), 5.0);
        vec3 col = mix(uDeepColor, uSkyColor, clamp(0.22 + 0.78 * fres, 0.0, 1.0));

        vec3 h = normalize(viewDir + uSunDir);
        // tight glitter + broad soft lobe (aerial sparkle survives high angles)
        float spec = pow(max(dot(n, h), 0.0), 220.0);
        float spec2 = pow(max(dot(n, h), 0.0), 40.0);
        col += uSunColor * (spec * 1.6 + spec2 * 0.14);

        // FogExp2 match (ShaderMaterial ignores scene.fog)
        float dist = length(uCamPos - vWorldPos);
        float fog = 1.0 - exp(-fogDensity * fogDensity * dist * dist);
        col = mix(col, fogColor, clamp(fog, 0.0, 1.0));

        gl_FragColor = vec4(col, 0.93);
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
      // night-adaptive deep color: scale with sky luminance so the lake does
      // not stay bright teal after sunset
      const l = skyColor.getHSL({ h: 0, s: 0, l: 0 }).l;
      const k = THREE.MathUtils.clamp(l / 0.45, 0.3, 1.0);
      (material.uniforms.uDeepColor.value as THREE.Color)
        .setHex(0x1a4560).multiplyScalar(k);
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
