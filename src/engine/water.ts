/**
 * water.ts — Work Order 35: Alive Man Sagar Lake & Dravyavati River Shader
 * - Preserves v0.15 sediment-olive optical base (#5e7562 shallow / #27342c deep / #8f8264 shore).
 * - Wind-driven ripples + drifting cat's-paw gusts (prevailing WSW->ENE Jaipur breeze).
 * - Analytical planar mirror reflection of Jal Mahal (1974.9, 26.44, -2305.1; 39x50.4 m block,
 *   4 corner chhatris, 5-bay Rajput arch rhythm) — warm sunlit sandstone by day, floodlit amber at night —
 *   plus distant Aravalli ridge silhouette reflection.
 * - Night promenade light reflection columns (Amer Road West Promenade, South Promenade, Jal Mahal floodlights).
 * - Soft shore interaction: feathered edge alpha (0.10..0.95), wet-silt rim, wind-lapping foam.
 * - Dravyavati River (vWaterKind < 0.5): dry-season sandstone/cobble channel + central southward trickle
 *   (uMonsoon = 0) and monsoon bank-to-bank turbid ochre-olive flow (uMonsoon = 1).
 */

import * as THREE from "three";

export interface WaterSystem {
  material: THREE.ShaderMaterial;
  update: (timeSec: number) => void;
  setSky: (sunDir: THREE.Vector3, sunColor: THREE.Color, skyColor: THREE.Color) => void;
  setFog: (color: THREE.Color, density: number) => void;
  setMonsoon: (amount: number) => void;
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
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;

  const uniforms = {
    uTime: { value: 0 },
    uNormalMap: { value: tex },
    uSunDir: { value: new THREE.Vector3(0.5, 0.7, 0.3).normalize() },
    uSunColor: { value: new THREE.Color(0xfff1d0) },
    uSkyColor: { value: new THREE.Color(0x7fb4dc) },
    uFogColor: { value: new THREE.Color(0xdccbb2) },
    uFogDensity: { value: 0.00055 },
    uMonsoon: { value: 0.0 },
  };

  const material = new THREE.ShaderMaterial({
    uniforms,
    vertexShader: /* glsl */ `
      varying vec3 vWorldPos;
      varying vec2 vUv;
      varying float vDepth;
      varying float vWaterKind;
      uniform float uTime;
      uniform float uMonsoon;

      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        float d = color.r;
        float kind = color.b; // 1.0 = lake (Man Sagar), 0.25 = Dravyavati River

        // Subtle wind-driven vertex swell on open lake water (damped at shore)
        float openFactor = smoothstep(0.35, 2.4, d) * smoothstep(0.4, 0.8, kind);
        float swell =
          sin(wp.x * 0.095 + wp.z * 0.045 - uTime * 1.35) * 0.028 +
          sin(wp.x * 0.17 - wp.z * 0.11 - uTime * 1.9) * 0.015;
        wp.y += swell * openFactor;

        vWorldPos = wp.xyz;
        vUv = uv;
        vDepth = d;
        vWaterKind = kind;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */ `
      uniform float uTime;
      uniform sampler2D uNormalMap;
      uniform vec3 uSunDir;
      uniform vec3 uSunColor;
      uniform vec3 uSkyColor;
      uniform vec3 uFogColor;
      uniform float uFogDensity;
      uniform float uMonsoon;

      varying vec3 vWorldPos;
      varying vec2 vUv;
      varying float vDepth;
      varying float vWaterKind;

      float hash21(vec2 p) {
        p = fract(p * vec2(123.34, 456.21));
        p += dot(p, p + 45.32);
        return fract(p.x * p.y);
      }

      float vnoise(vec2 p) {
        vec2 i = floor(p);
        vec2 f = fract(p);
        vec2 u = f * f * (3.0 - 2.0 * f);
        return mix(
          mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
          mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
          u.y
        );
      }

      // Analytical planar reflection of Jal Mahal (1974.9, 26.44, -2305.1)
      vec4 evalJalMahalReflection(vec3 P, vec3 R, float sunElev, float nightFactor) {
        if (R.y <= 0.001) return vec4(0.0);
        vec3 jmCenter = vec3(1974.9, 26.44, -2305.1);
        float dist2D = length(P.xz - jmCenter.xz);
        if (dist2D > 620.0) return vec4(0.0);

        // Ray-box intersection against mirrored Jal Mahal volume (39 m x 15.5 m x 50.4 m)
        vec3 bMin = jmCenter + vec3(-20.0, 0.0, -25.8);
        vec3 bMax = jmCenter + vec3( 20.0, 15.8,  25.8);
        vec3 invR = 1.0 / (R + vec3(1e-5));
        vec3 t0 = (bMin - P) * invR;
        vec3 t1 = (bMax - P) * invR;
        vec3 tsm = min(t0, t1);
        vec3 tbg = max(t0, t1);
        float tNear = max(max(tsm.x, tsm.y), tsm.z);
        float tFar  = min(min(tbg.x, tbg.y), tbg.z);
        if (tFar < max(tNear, 0.5)) return vec4(0.0);

        vec3 hit = P + R * max(tNear, 0.5);
        vec3 local = hit - jmCenter;
        float hFrac = clamp(local.y / 15.8, 0.0, 1.0);

        // 5-bay Rajput arch rhythm along facade + corner chhatri silhouette near top
        float archFreq = (abs(local.x) > 18.5) ? local.z * 0.62 : local.x * 0.78;
        float archBand = 0.5 + 0.5 * cos(archFreq);
        float isArchVoid = smoothstep(0.65, 0.85, archBand) * smoothstep(0.18, 0.35, hFrac) * smoothstep(0.75, 0.55, hFrac);
        float chhatriZone = smoothstep(0.74, 0.84, hFrac);
        float cornerMask = smoothstep(11.0, 15.0, abs(local.x)) * smoothstep(14.0, 18.5, abs(local.z));
        float silhouetteMask = mix(1.0, clamp(cornerMask + 0.32, 0.0, 1.0), chhatriZone);

        vec3 dayStone = mix(vec3(0.74, 0.54, 0.38), vec3(0.86, 0.69, 0.49), hFrac);
        dayStone *= mix(1.0, 0.48, isArchVoid);
        dayStone *= (0.45 + 0.65 * clamp(sunElev * 2.2, 0.0, 1.0));

        vec3 nightFlood = mix(vec3(1.15, 0.74, 0.32), vec3(0.85, 0.50, 0.22), hFrac);
        nightFlood *= mix(1.0, 1.35, isArchVoid * 0.65);

        vec3 reflCol = mix(dayStone, nightFlood, nightFactor);
        float fadeDist = 1.0 - smoothstep(260.0, 600.0, dist2D);
        return vec4(reflCol, silhouetteMask * fadeDist * 0.86);
      }

      // Shimmering promenade & Jal Mahal night reflection columns
      vec3 evalNightLightColumns(vec3 P, vec3 N, vec3 V, float nightFactor) {
        if (nightFactor < 0.02) return vec3(0.0);
        vec3 acc = vec3(0.0);

        // 1. Jal Mahal 4 corner floodlights + central pavilion glow
        vec2 jm = vec2(1974.9, -2305.1);
        vec2 toJM = jm - P.xz;
        float dJM = length(toJM);
        if (dJM < 650.0) {
          vec2 dirJM = toJM / max(dJM, 1.0);
          vec2 viewDir = normalize(-V.xz + vec2(1e-5));
          float align = max(dot(viewDir, dirJM), 0.0);
          float rippleSpread = abs(N.x * dirJM.y - N.z * dirJM.x) * 6.5;
          float colGlow = pow(align, 26.0) * exp(-rippleSpread * 0.75) * (1.0 - smoothstep(320.0, 650.0, dJM));
          float shimmer = 0.62 + 0.38 * sin(P.x * 0.7 + P.z * 0.9 - uTime * 3.2 + N.x * 14.0);
          acc += vec3(1.35, 0.86, 0.40) * colGlow * shimmer * 1.15;
        }

        // 2. Amer Road West Promenade sodium lamps (x ~ 1658, z in -2600..-2120)
        if (P.x > 1600.0 && P.x < 2350.0 && P.z > -2750.0 && P.z < -2020.0) {
          float lampZ = clamp(floor((P.z + 20.0) / 48.0) * 48.0, -2580.0, -2120.0);
          vec2 lampPos = vec2(1658.0, lampZ);
          vec2 toL = lampPos - P.xz;
          float dL = length(toL);
          vec2 dirL = toL / max(dL, 1.0);
          vec2 viewDir = normalize(-V.xz + vec2(1e-5));
          float align = max(dot(viewDir, dirL), 0.0);
          float colGlow = pow(align, 38.0) * (1.0 - smoothstep(140.0, 420.0, dL));
          float shimmer = 0.55 + 0.45 * sin(P.z * 1.1 + N.z * 18.0 - uTime * 2.6);
          acc += vec3(1.18, 0.76, 0.34) * colGlow * shimmer * 0.85;
        }

        // 3. South Promenade lamps (z ~ -2095, x in 1700..2150)
        if (P.x > 1640.0 && P.x < 2280.0 && P.z > -2560.0 && P.z < -2050.0) {
          float lampX = clamp(floor((P.x + 25.0) / 55.0) * 55.0, 1710.0, 2140.0);
          vec2 lampPos = vec2(lampX, -2095.0);
          vec2 toS = lampPos - P.xz;
          float dS = length(toS);
          vec2 dirS = toS / max(dS, 1.0);
          vec2 viewDir = normalize(-V.xz + vec2(1e-5));
          float align = max(dot(viewDir, dirS), 0.0);
          float colGlow = pow(align, 42.0) * (1.0 - smoothstep(140.0, 400.0, dS));
          float shimmer = 0.55 + 0.45 * sin(P.x * 1.05 + N.x * 16.0 - uTime * 2.9);
          acc += vec3(1.15, 0.74, 0.32) * colGlow * shimmer * 0.78;
        }

        return acc * nightFactor;
      }

      void main() {
        vec3 toCam = cameraPosition - vWorldPos;
        float dist = length(toCam);
        vec3 V = toCam / max(dist, 0.001);
        float sunElev = clamp(uSunDir.y, -0.35, 1.0);
        float nightFactor = smoothstep(0.10, -0.08, sunElev);
        float goldenFactor = smoothstep(-0.02, 0.14, sunElev) * (1.0 - smoothstep(0.18, 0.42, sunElev));
        float dayLight = smoothstep(-0.12, 0.28, sunElev);

        // ================= DRAVYAVATI RIVER BRANCH (vWaterKind < 0.5) =================
        if (vWaterKind < 0.5) {
          float m = clamp(uMonsoon, 0.0, 1.0);
          // Dry-season stone/cobble channel margins vs central southward trickle
          float cobbleN = vnoise(vWorldPos.xz * 0.42) * 0.6 + vnoise(vWorldPos.xz * 1.45) * 0.4;
          vec3 dryStone = mix(vec3(0.48, 0.42, 0.34), vec3(0.62, 0.55, 0.45), cobbleN);
          vec3 wetStone = dryStone * 0.64;

          // Centerline trickle expands bank-to-bank as uMonsoon -> 1.0
          float trickleThresh = mix(0.95, 0.05, m);
          float waterMask = smoothstep(trickleThresh - 0.25, trickleThresh + 0.35, vDepth);
          float wetRim = smoothstep(trickleThresh - 0.55, trickleThresh - 0.05, vDepth) * (1.0 - waterMask);

          // Southward river flow ripples
          vec2 flowUV1 = vUv * 2.1 + vec2(0.0, -uTime * mix(0.06, 0.22, m));
          vec2 flowUV2 = vUv * 3.8 + vec2(0.03 * sin(uTime * 0.4), -uTime * mix(0.10, 0.34, m));
          vec3 rn1 = texture2D(uNormalMap, flowUV1).rgb * 2.0 - 1.0;
          vec3 rn2 = texture2D(uNormalMap, flowUV2).rgb * 2.0 - 1.0;
          vec3 N = normalize(vec3((rn1.x + rn2.x) * 0.22, 1.0, (rn1.y + rn2.y) * 0.22));

          vec3 dryTrickleCol = vec3(0.26, 0.31, 0.25);
          vec3 monsoonTurbidCol = mix(vec3(0.44, 0.39, 0.28), vec3(0.31, 0.30, 0.21), clamp(vDepth * 0.55, 0.0, 1.0));
          vec3 riverCol = mix(dryTrickleCol, monsoonTurbidCol, m);

          float NdotV = max(dot(N, V), 0.0);
          float fres = (0.03 + 0.45 * pow(1.0 - NdotV, 4.0)) * waterMask;
          vec3 skyRefl = mix(uSkyColor * 0.72, vec3(0.76, 0.56, 0.36), goldenFactor * 0.55);
          vec3 H = normalize(normalize(uSunDir) + V);
          float spec = pow(max(dot(N, H), 0.0), 80.0) * 0.65 * dayLight * waterMask;

          vec3 baseSurface = mix(dryStone, wetStone, wetRim);
          vec3 litStone = baseSurface * (0.32 + 0.68 * dayLight) * mix(vec3(1.0), uSunColor, 0.35);
          vec3 litWater = mix(riverCol * (0.28 + 0.72 * dayLight), skyRefl, fres) + uSunColor * spec;
          vec3 col = mix(litStone, litWater, waterMask);

          // Monsoon whitewater streak foam
          if (m > 0.15) {
            float streak = smoothstep(0.68, 0.92, vnoise(vec2(vWorldPos.x * 0.35, vWorldPos.z * 0.12 - uTime * 0.65)));
            col = mix(col, vec3(0.76, 0.73, 0.64), streak * m * 0.22 * waterMask);
          }

          float fogF = 1.0 - exp(-uFogDensity * uFogDensity * dist * dist);
          col = mix(col, uFogColor, clamp(fogF, 0.0, 0.88));
          float alpha = mix(0.82, 0.96, max(waterMask, m * 0.75)) * smoothstep(0.0, 0.08, vDepth + 0.05);
          gl_FragColor = vec4(col, alpha);
          return;
        }

        // ================= MAN SAGAR LAKE BRANCH (vWaterKind >= 0.5) =================
        // Prevailing WSW -> ENE wind vector + drifting cat's-paw gusts
        vec2 windDir = normalize(vec2(0.88, -0.47));
        float gust = 0.55 + 0.45 * vnoise(vWorldPos.xz * 0.012 - windDir * uTime * 0.24);
        float windAmp = mix(0.16, 0.36, gust) * smoothstep(0.05, 1.2, vDepth);

        vec2 uv1 = vUv * 1.45 - windDir * (uTime * 0.055);
        vec2 uv2 = vUv * 2.90 - vec2(windDir.x * 0.65 - windDir.y * 0.45, windDir.y * 0.65 + windDir.x * 0.45) * (uTime * 0.085);
        vec3 n1 = texture2D(uNormalMap, uv1).rgb * 2.0 - 1.0;
        vec3 n2 = texture2D(uNormalMap, uv2).rgb * 2.0 - 1.0;

        // Shore-parallel lapping ripple bands (< 1.2 m depth)
        float shoreBand = 1.0 - smoothstep(0.0, 1.35, vDepth);
        float lapWave = sin(vDepth * 14.0 - uTime * 2.4 + vnoise(vWorldPos.xz * 0.35) * 4.0) * shoreBand * 0.18;

        vec3 N = normalize(vec3(
          (n1.x * 0.65 + n2.x * 0.55) * windAmp + lapWave * 0.4,
          1.0,
          (n1.y * 0.65 + n2.y * 0.55) * windAmp + lapWave * 0.4
        ));

        // v0.15 Sediment-olive base palette
        vec3 shallowOlive = vec3(0.369, 0.459, 0.384); // #5e7562
        vec3 deepOlive    = vec3(0.153, 0.204, 0.173); // #27342c
        vec3 shoreSilt    = vec3(0.561, 0.510, 0.392); // #8f8264

        float depthT = clamp(vDepth / 3.6, 0.0, 1.0);
        vec3 waterBody = mix(shallowOlive, deepOlive, smoothstep(0.0, 1.0, depthT));
        float siltRim = 1.0 - smoothstep(0.0, 0.48, vDepth);
        waterBody = mix(waterBody, shoreSilt * 0.78, siltRim * 0.65);

        // Day / golden / night ambient tinting on the water body
        vec3 bodyLit = waterBody * mix(vec3(0.14, 0.18, 0.22), vec3(0.95, 0.94, 0.90), dayLight);
        bodyLit += vec3(0.09, 0.06, 0.03) * goldenFactor;

        // Fresnel + sky + Aravalli ridge + Jal Mahal reflection
        float NdotV = max(dot(N, V), 0.0);
        float fresnel = clamp(0.04 + 0.78 * pow(1.0 - NdotV, 4.2), 0.04, 0.84);
        vec3 R = reflect(-V, N);
        R.y = max(R.y, 0.002);

        vec3 skyHorizon = mix(uSkyColor * 0.88, vec3(0.92, 0.66, 0.42), goldenFactor * 0.72);
        vec3 skyZenith  = mix(uSkyColor * 0.55, vec3(0.05, 0.08, 0.14), nightFactor);
        vec3 reflCol = mix(skyHorizon, skyZenith, smoothstep(0.02, 0.45, R.y));
        reflCol = mix(reflCol, vec3(0.06, 0.09, 0.15), nightFactor * 0.82);

        // Subtle Aravalli ridge silhouette in low-angle reflections
        float ridgeAngle = atan(R.z, R.x);
        float ridgeH = 0.05 + 0.045 * sin(ridgeAngle * 3.0 + 1.2) + 0.025 * sin(ridgeAngle * 7.0);
        float ridgeMask = (1.0 - smoothstep(ridgeH - 0.015, ridgeH + 0.02, R.y)) * smoothstep(0.0, 0.01, R.y);
        vec3 ridgeCol = mix(vec3(0.24, 0.25, 0.22), vec3(0.04, 0.05, 0.08), nightFactor);
        reflCol = mix(reflCol, ridgeCol, ridgeMask * 0.45);

        // Jal Mahal planar mirror reflection (warped by wind ripples N.xz)
        vec4 jmRefl = evalJalMahalReflection(vWorldPos, normalize(R + vec3(N.x * 0.14, 0.0, N.z * 0.14)), sunElev, nightFactor);
        reflCol = mix(reflCol, jmRefl.rgb, jmRefl.a);

        // Combine water body + reflections
        float reflWeight = mix(fresnel, max(fresnel, 0.58), jmRefl.a);
        vec3 col = mix(bodyLit, reflCol, reflWeight);

        // Sun glitter (broad warm + crisp sparkle) by day, cool moon sheen by night
        vec3 sunDirN = normalize(uSunDir);
        vec3 H = normalize(sunDirN + V);
        float ndh = max(dot(N, H), 0.0);
        float sunBroad = pow(ndh, 36.0) * 0.26 * dayLight;
        float sunCrisp = pow(ndh, 240.0) * 1.15 * dayLight;
        col += uSunColor * (sunBroad + sunCrisp) * mix(0.65, 1.15, gust);

        if (nightFactor > 0.05) {
          vec3 moonDir = normalize(vec3(-0.35, 0.55, -0.75));
          vec3 Hm = normalize(moonDir + V);
          float moonSpec = pow(max(dot(N, Hm), 0.0), 90.0) * 0.22 * nightFactor;
          col += vec3(0.62, 0.72, 0.88) * moonSpec;
          col += evalNightLightColumns(vWorldPos, N, V, nightFactor);
        }

        // Soft shore lapping foam
        float foamNoise = vnoise(vWorldPos.xz * 1.1 + vec2(uTime * 0.25, -uTime * 0.18));
        float shoreFoam = smoothstep(0.32, 0.03, vDepth) * smoothstep(0.42, 0.78, foamNoise + lapWave);
        vec3 foamCol = mix(vec3(0.84, 0.81, 0.72), vec3(0.24, 0.26, 0.29), nightFactor);
        col = mix(col, foamCol, shoreFoam * 0.34);

        // Distance atmospheric fog
        float fogF = 1.0 - exp(-uFogDensity * uFogDensity * dist * dist);
        col = mix(col, uFogColor, clamp(fogF, 0.0, 0.88));

        // Feathered shore alpha (0.10 -> 0.95) for soft shoreline transition
        float edgeAlpha = mix(0.10, 0.95, smoothstep(0.02, 0.42, vDepth));
        gl_FragColor = vec4(col, edgeAlpha);
      }
    `,
    transparent: true,
    depthWrite: false,
    vertexColors: true,
  });

  return {
    material,
    update(timeSec: number) {
      uniforms.uTime.value = timeSec;
    },
    setSky(sunDir: THREE.Vector3, sunColor: THREE.Color, skyColor: THREE.Color) {
      uniforms.uSunDir.value.copy(sunDir).normalize();
      uniforms.uSunColor.value.copy(sunColor);
      uniforms.uSkyColor.value.copy(skyColor);
    },
    setFog(color: THREE.Color, density: number) {
      uniforms.uFogColor.value.copy(color);
      uniforms.uFogDensity.value = density;
    },
    setMonsoon(amount: number) {
      uniforms.uMonsoon.value = Math.max(0, Math.min(1, amount));
    },
    dispose() {
      material.dispose();
      if (!normalTexture) tex.dispose();
    },
  };
}
