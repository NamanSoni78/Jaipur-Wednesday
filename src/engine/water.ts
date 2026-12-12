/**
 * water.ts — Work Order 35 (Pass 2: Art-Director / GTA-6 Overhaul)
 * Alive Man Sagar Lake & Dravyavati River Optical Water Shader
 *
 * Optical & Art Direction Features:
 * - Preserves v0.15 sediment-olive optical base (#5e7562 shallow / #27342c deep / #8f8264 shore).
 * - Night-adaptive sky luminance (`uNightFactor` derived from skyColor HSL lightness, since sky.ts
 *   reuses sunDir for moon direction at night) so night water becomes a deep obsidian-indigo mirror.
 * - Multi-octave anisotropic wind ripples (WSW->ENE Jaipur breeze) + drifting cat's-paw wind streaks.
 * - Beer-Lambert depth absorption + backlit olive-jade subsurface scattering (SSS) at golden hour.
 * - Unmistakable analytical planar mirror reflection of Jal Mahal (1974.9, 26.44, -2305.1):
 *   red-buff Rajput sandstone facade, 5-bay dark arched loggias, cornice shadow, 4 corner chhatris +
 *   central Bengal-roof baradari — sunlit sandstone by day, burnished apricot at golden hour,
 *   floodlit 2200K amber with glowing arch windows at night — stretched naturally by wind ripples.
 * - Directional Aravalli / Nahargarh ridge reflection silhouette on north/west horizon.
 * - Shimmering night promenade light columns (Amer Road West Promenade, South Promenade, Jal Mahal).
 * - Soft shore interaction: dark wet-silt meniscus, animated shallow caustics, pulsing lapping foam,
 *   feathered edge alpha (0.08..0.96).
 * - Dravyavati River (vWaterKind < 0.5): dry-season pitched sandstone ghat margins + multi-scale cobble
 *   bars + glossy wet-silt rim + reflective central southward trickle (uMonsoon = 0), transitioning to
 *   swollen bank-to-bank turbid ochre-olive monsoon surge with directional whitewater streaks (uMonsoon = 1).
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
  const size = 32;
  const data = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const i = (y * size + x) * 4;
      const a = (x / size) * Math.PI * 2;
      const b = (y / size) * Math.PI * 2;
      const nx = Math.sin(a) * Math.cos(b) * 0.45 + Math.sin(a * 2 + b) * 0.25;
      const ny = Math.cos(a + b) * 0.45 + Math.cos(b * 2 - a) * 0.25;
      data[i] = Math.round(128 + 38 * nx);
      data[i + 1] = Math.round(128 + 38 * ny);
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
    uNightFactor: { value: 0.0 },
  };

  const material = new THREE.ShaderMaterial({
    name: "water",
    side: THREE.DoubleSide,
    transparent: true,
    depthWrite: false,
    vertexColors: true,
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

        // Subtle wind-driven open-lake swell (damped cleanly to 0 at shoreline)
        float openFactor = smoothstep(0.30, 2.2, d) * smoothstep(0.4, 0.8, kind);
        float swell =
          sin(wp.x * 0.082 + wp.z * 0.044 - uTime * 1.25) * 0.030 +
          sin(wp.x * 0.165 - wp.z * 0.105 - uTime * 1.85) * 0.015 +
          cos(wp.x * 0.048 - wp.z * 0.071 + uTime * 0.90) * 0.012;
        wp.y += swell * openFactor;

        // Monsoon river slight stage rise (+0.18 m in central channel)
        float riverRise = (1.0 - smoothstep(0.4, 0.8, kind)) * clamp(uMonsoon, 0.0, 1.0) * smoothstep(0.1, 1.2, d) * 0.18;
        wp.y += riverRise;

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
      uniform float uNightFactor;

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

      float fbm3(vec2 p) {
        float v = 0.0;
        float a = 0.5;
        mat2 rot = mat2(0.80, -0.60, 0.60, 0.80);
        for (int i = 0; i < 3; i++) {
          v += a * vnoise(p);
          p = rot * p * 2.05 + vec2(17.1, 31.7);
          a *= 0.5;
        }
        return v;
      }

      // Unmistakable planar mirror reflection of Jal Mahal (1974.9, 26.44, -2305.1)
      // Uses planar mirror ray Rflat + controlled horizontal ripple warp so the 5-bay
      // Rajput sandstone facade, arched loggias, cornice, and corner chhatris read crisply.
      vec4 evalJalMahalReflection(vec3 P, vec3 V, vec3 N, float sunElev, float goldenFactor, float nightFactor) {
        vec3 jmCenter = vec3(1974.9, 26.44, -2305.1);
        float dist2D = length(P.xz - jmCenter.xz);
        if (dist2D > 720.0) return vec4(0.0);

        // True planar mirror ray from flat water plane, gently perturbed by wave normals
        vec3 Rflat = vec3(-V.x, max(V.y, 0.002), -V.z);
        vec3 Rwarp = normalize(vec3(
          Rflat.x + N.x * 0.062,
          max(Rflat.y * 0.88 + abs(N.x + N.z) * 0.013, 0.002),
          Rflat.z + N.z * 0.062
        ));

        vec3 bMin = jmCenter + vec3(-22.0, -0.5, -27.5);
        vec3 bMax = jmCenter + vec3( 22.0, 19.0,  27.5);
        vec3 invR = 1.0 / (Rwarp + vec3(1e-5));
        vec3 t0 = (bMin - P) * invR;
        vec3 t1 = (bMax - P) * invR;
        vec3 tsm = min(t0, t1);
        vec3 tbg = max(t0, t1);
        float tNear = max(max(tsm.x, tsm.y), tsm.z);
        float tFar  = min(min(tbg.x, tbg.y), tbg.z);
        if (tFar < max(tNear, 0.4)) return vec4(0.0);

        vec3 hit = P + Rwarp * max(tNear, 0.4);
        vec3 local = hit - jmCenter;
        float hFrac = clamp(local.y / 19.0, 0.0, 1.0);

        // Determine facade axis (E/W faces vs N/S faces) for crisp 5-bay Rajput arch rhythm
        bool ewFace = abs(local.x) > 19.8;
        float uCoord = ewFace ? (local.z / 27.5) : (local.x / 22.0);
        float bayPhase = abs(sin(uCoord * 3.14159265 * 2.5)); // 5 distinct bays
        float lowerArch = smoothstep(0.32, 0.72, bayPhase) * smoothstep(0.08, 0.20, hFrac) * smoothstep(0.54, 0.42, hFrac);
        float upperArch = smoothstep(0.38, 0.76, bayPhase) * smoothstep(0.56, 0.66, hFrac) * smoothstep(0.79, 0.70, hFrac);
        float isArchVoid = clamp(lowerArch + upperArch * 0.85, 0.0, 1.0);

        // Deep overhanging chhajja cornice shadow band at hFrac ~ 0.53
        float corniceShadow = exp(-pow((hFrac - 0.53) * 22.0, 2.0));

        // Roofline silhouette: 4 octagonal corner chhatris + central Bengal-roof baradari
        float roofline = smoothstep(0.75, 0.82, hFrac);
        float cornerX = smoothstep(10.5, 14.5, abs(local.x));
        float cornerZ = smoothstep(13.5, 18.0, abs(local.z));
        float chhatriMask = cornerX * cornerZ;
        float centerBaradari = (1.0 - smoothstep(4.5, 9.5, abs(local.x))) * (1.0 - smoothstep(6.0, 11.5, abs(local.z)));
        float domeTaper = 1.0 - smoothstep(0.86, 0.99, hFrac);
        float roofSilhouette = clamp((chhatriMask + centerBaradari * 0.92) * (0.35 + 0.65 * domeTaper), 0.0, 1.0);
        float silhouetteMask = mix(1.0, roofSilhouette, roofline);

        // Day & golden-hour Rajput red-buff sandstone palette (saturated terracotta-apricot)
        vec3 baseSandstone = mix(vec3(0.78, 0.43, 0.27), vec3(0.94, 0.65, 0.42), hFrac);
        vec3 goldenSandstone = mix(vec3(0.98, 0.46, 0.20), vec3(1.10, 0.70, 0.34), hFrac);
        vec3 dayStone = mix(baseSandstone, goldenSandstone, goldenFactor * 0.88);
        dayStone *= mix(1.0, 0.30, isArchVoid);
        dayStone *= mix(1.0, 0.54, corniceShadow);
        dayStone *= (0.56 + 0.52 * clamp(sunElev * 2.1, 0.0, 1.0));

        // Night floodlit 2200K amber palace + warm lit arch interiors (LDR-safe below bloom threshold)
        vec3 nightStone = mix(vec3(0.68, 0.36, 0.12), vec3(0.42, 0.21, 0.07), hFrac);
        vec3 nightWindowGlow = vec3(0.92, 0.58, 0.20);
        vec3 nightFlood = mix(nightStone * mix(1.0, 0.44, corniceShadow), nightWindowGlow, isArchVoid * 0.85);

        vec3 reflCol = mix(dayStone, nightFlood, nightFactor);
        // Ripple horizontal shimmer breakup
        float rippleBreak = 0.80 + 0.20 * sin(P.x * 0.55 + P.z * 0.65 + N.x * 16.0 - uTime * 2.6);
        reflCol *= rippleBreak;

        float fadeDist = 1.0 - smoothstep(320.0, 700.0, dist2D);
        return vec4(reflCol, silhouetteMask * fadeDist * 0.95);
      }

      // Shimmering promenade & Jal Mahal night light reflection columns
      vec3 evalNightLightColumns(vec3 P, vec3 N, vec3 V, float nightFactor) {
        if (nightFactor < 0.02) return vec3(0.0);
        vec3 acc = vec3(0.0);
        vec2 viewDir = normalize(-V.xz + vec2(1e-5));

        // 1. Jal Mahal floodlit reflection ribbon (core gold + copper ripple tail)
        vec2 jm = vec2(1974.9, -2305.1);
        vec2 toJM = jm - P.xz;
        float dJM = length(toJM);
        if (dJM < 740.0) {
          vec2 dirJM = toJM / max(dJM, 1.0);
          float align = max(dot(viewDir, dirJM), 0.0);
          float crossSlope = abs(N.x * dirJM.y - N.z * dirJM.x);
          float core = pow(align, 26.0) * exp(-crossSlope * 3.8);
          float halo = pow(align, 9.0) * exp(-crossSlope * 2.4) * 0.48;
          float distAtten = 1.0 - smoothstep(340.0, 720.0, dJM);
          float shimmer = 0.54 + 0.46 * sin(P.x * 0.85 + P.z * 0.95 - uTime * 3.4 + N.x * 18.0);
          vec3 glowCol = mix(vec3(0.62, 0.30, 0.08), vec3(0.92, 0.56, 0.20), clamp(core * 2.0, 0.0, 1.0));
          acc += glowCol * (core * 0.46 + halo * 0.22) * distAtten * shimmer;
        }

        // 2. Amer Road West Promenade sodium lamps (x ~ 1658, z in -2600..-2110)
        if (P.x > 1600.0 && P.x < 2400.0 && P.z > -2760.0 && P.z < -2020.0) {
          float lampZ = clamp(floor((P.z + 20.0) / 42.0) * 42.0, -2590.0, -2110.0);
          vec2 lampPos = vec2(1658.0, lampZ);
          vec2 toL = lampPos - P.xz;
          float dL = length(toL);
          vec2 dirL = toL / max(dL, 1.0);
          float align = max(dot(viewDir, dirL), 0.0);
          float colGlow = pow(align, 22.0) * (1.0 - smoothstep(140.0, 500.0, dL));
          float shimmer = 0.50 + 0.50 * sin(P.z * 1.25 + N.z * 20.0 - uTime * 2.8);
          acc += vec3(0.86, 0.50, 0.18) * colGlow * shimmer * 0.58;
        }

        // 3. South Promenade lamps (z ~ -2095, x in 1690..2180)
        if (P.x > 1640.0 && P.x < 2320.0 && P.z > -2580.0 && P.z < -2040.0) {
          float lampX = clamp(floor((P.x + 22.0) / 48.0) * 48.0, 1700.0, 2170.0);
          vec2 lampPos = vec2(lampX, -2095.0);
          vec2 toS = lampPos - P.xz;
          float dS = length(toS);
          vec2 dirS = toS / max(dS, 1.0);
          float align = max(dot(viewDir, dirS), 0.0);
          float colGlow = pow(align, 24.0) * (1.0 - smoothstep(140.0, 480.0, dS));
          float shimmer = 0.50 + 0.50 * sin(P.x * 1.15 + N.x * 18.0 - uTime * 3.1);
          acc += vec3(0.82, 0.46, 0.16) * colGlow * shimmer * 0.54;
        }

        return min(acc, vec3(0.88, 0.56, 0.24)) * nightFactor;
      }

      void main() {
        vec3 toCam = cameraPosition - vWorldPos;
        float dist = length(toCam);
        vec3 V = toCam / max(dist, 0.001);
        vec3 sunDirN = normalize(uSunDir);
        float sunElev = clamp(uSunDir.y, -0.35, 1.0);
        // Use sky-luminance uNightFactor because sky.ts switches uSunDir to moon vector at night
        float nightFactor = clamp(uNightFactor, 0.0, 1.0);
        float dayLight = (1.0 - nightFactor) * smoothstep(-0.10, 0.24, sunElev);
        float goldenFactor = (1.0 - nightFactor) * smoothstep(-0.04, 0.12, sunElev) * (1.0 - smoothstep(0.18, 0.44, sunElev));

        // ================= DRAVYAVATI RIVER BRANCH (vWaterKind < 0.5) =================
        if (vWaterKind < 0.5) {
          float m = clamp(uMonsoon, 0.0, 1.0);

          // Multi-scale Jaipur sandstone pitching + cobble/sandbar bed
          float macroSand = fbm3(vWorldPos.xz * 0.055);
          float cobbleN = vnoise(vWorldPos.xz * 0.55) * 0.55 + vnoise(vWorldPos.xz * 1.85) * 0.45;
          float ghatEdge = 1.0 - smoothstep(0.0, 0.42, vDepth);
          vec3 pitchedStone = mix(vec3(0.56, 0.49, 0.40), vec3(0.67, 0.59, 0.48), vnoise(vWorldPos.xz * 0.9));
          vec3 cobbleBed = mix(vec3(0.45, 0.39, 0.31), vec3(0.62, 0.54, 0.42), cobbleN * 0.75 + macroSand * 0.25);
          vec3 dryBed = mix(cobbleBed, pitchedStone, ghatEdge * 0.75);
          vec3 wetBed = dryBed * 0.54;

          // Centerline trickle (dry) expands bank-to-bank (monsoon)
          float trickleThresh = mix(0.88, 0.04, m);
          float waterMask = smoothstep(trickleThresh - 0.24, trickleThresh + 0.32, vDepth);
          float wetRim = smoothstep(trickleThresh - 0.58, trickleThresh - 0.02, vDepth) * (1.0 - waterMask);

          // Southward river flow ripples (faster & choppier in monsoon)
          float flowSpd = mix(0.07, 0.28, m);
          vec2 flowUV1 = vUv * 2.0 + vec2(0.0, -uTime * flowSpd);
          vec2 flowUV2 = vUv * 3.9 + vec2(0.04 * sin(uTime * 0.55), -uTime * flowSpd * 1.65);
          vec3 rn1 = texture2D(uNormalMap, flowUV1).rgb * 2.0 - 1.0;
          vec3 rn2 = texture2D(uNormalMap, flowUV2).rgb * 2.0 - 1.0;
          float rAmp = mix(0.18, 0.32, m);
          vec3 N = normalize(vec3((rn1.x * 0.65 + rn2.x * 0.55) * rAmp, 1.0, (rn1.y * 0.65 + rn2.y * 0.55) * rAmp));

          vec3 dryTrickleCol = mix(vec3(0.28, 0.35, 0.28), vec3(0.16, 0.22, 0.18), clamp(vDepth * 0.5, 0.0, 1.0));
          vec3 monsoonTurbidCol = mix(vec3(0.48, 0.41, 0.28), vec3(0.32, 0.29, 0.20), clamp(vDepth * 0.55, 0.0, 1.0));
          vec3 riverCol = mix(dryTrickleCol, monsoonTurbidCol, m);

          float NdotV = max(dot(N, V), 0.0);
          float fres = (0.04 + 0.50 * pow(1.0 - NdotV, 4.0)) * waterMask * mix(1.0, 0.55, nightFactor);
          vec3 skyRefl = mix(uSkyColor * 0.72, vec3(0.88, 0.60, 0.34), goldenFactor * 0.65);
          skyRefl = mix(skyRefl, vec3(0.03, 0.05, 0.10), nightFactor * 0.90);

          vec3 H = normalize(sunDirN + V);
          float spec = pow(max(dot(N, H), 0.0), 110.0) * 0.85 * dayLight * waterMask;
          float wetSpec = pow(max(dot(vec3(0.0, 1.0, 0.0), H), 0.0), 28.0) * 0.22 * dayLight * wetRim;

          vec3 baseSurface = mix(dryBed, wetBed, wetRim);
          vec3 litStone = baseSurface * (0.24 + 0.76 * dayLight) * mix(vec3(1.0), uSunColor, 0.38) + uSunColor * wetSpec;
          vec3 litWater = mix(riverCol * (0.18 + 0.82 * dayLight), skyRefl, fres) + uSunColor * spec;
          vec3 col = mix(litStone, litWater, waterMask);

          // Monsoon whitewater streak foam & bank eddy froth
          if (m > 0.12) {
            float streak = smoothstep(0.62, 0.90, fbm3(vec2(vWorldPos.x * 0.28, vWorldPos.z * 0.08 - uTime * 0.75)));
            float bankFroth = (1.0 - smoothstep(0.05, 0.55, vDepth)) * vnoise(vWorldPos.xz * 1.3 - vec2(0.0, uTime * 0.9));
            float foamMask = clamp(streak * 0.30 + bankFroth * 0.40, 0.0, 0.58) * m * waterMask;
            col = mix(col, mix(vec3(0.84, 0.80, 0.70), vec3(0.14, 0.17, 0.22), nightFactor), foamMask);
          }

          float fogF = 1.0 - exp(-uFogDensity * uFogDensity * dist * dist);
          vec3 wFog = mix(uFogColor, vec3(0.015, 0.028, 0.062), nightFactor * 0.92);
          col = mix(col, wFog, clamp(fogF, 0.0, 0.88));
          float alpha = mix(0.88, 0.97, max(waterMask, m * 0.80)) * smoothstep(0.0, 0.06, vDepth + 0.04);
          gl_FragColor = vec4(col, alpha);
          return;
        }

        // ================= MAN SAGAR LAKE BRANCH (vWaterKind >= 0.5) =================
        // Prevailing WSW -> ENE Jaipur wind + drifting cat's-paw wind gusts
        vec2 windDir = normalize(vec2(0.88, -0.47));
        vec2 windOrtho = vec2(-windDir.y, windDir.x);
        vec2 gustCoord = vec2(dot(vWorldPos.xz, windDir) * 0.0065, dot(vWorldPos.xz, windOrtho) * 0.018);
        float gust = smoothstep(0.22, 0.82, fbm3(gustCoord - vec2(uTime * 0.14, 0.0)));
        float windAmp = mix(0.14, 0.38, gust) * smoothstep(0.04, 1.15, vDepth);

        // 3-layer multi-scale anisotropic normal blend (swell + mid-chop + fine capillary)
        vec2 uv1 = vUv * 1.15 - windDir * (uTime * 0.048);
        vec2 uv2 = vUv * 2.55 - (windDir * 0.72 + windOrtho * 0.38) * (uTime * 0.082);
        vec2 uv3 = vUv * 5.60 - (windDir * 0.55 - windOrtho * 0.55) * (uTime * 0.125);
        vec3 n1 = texture2D(uNormalMap, uv1).rgb * 2.0 - 1.0;
        vec3 n2 = texture2D(uNormalMap, uv2).rgb * 2.0 - 1.0;
        vec3 n3 = texture2D(uNormalMap, uv3).rgb * 2.0 - 1.0;

        // Shore-parallel lapping ripple bands (< 1.5 m depth)
        float shoreBand = 1.0 - smoothstep(0.0, 1.55, vDepth);
        float lapPhase = vDepth * 15.0 - uTime * 2.4 + vnoise(vWorldPos.xz * 0.32) * 3.8;
        float lapWave = sin(lapPhase) * shoreBand * 0.22;

        // Distance normal attenuation prevents sparkling aliasing far away
        float distDamp = 1.0 - smoothstep(320.0, 1100.0, dist) * 0.52;
        vec2 slope = (n1.xy * 0.55 + n2.xy * 0.45 + n3.xy * 0.28 * distDamp) * windAmp;
        vec3 N = normalize(vec3(slope.x + lapWave * 0.35, 1.0, slope.y + lapWave * 0.35));

        // v0.15 Sediment-olive base palette + Beer-Lambert optical absorption
        vec3 shallowOlive = vec3(0.369, 0.459, 0.384); // #5e7562
        vec3 deepOlive    = vec3(0.153, 0.204, 0.173); // #27342c
        vec3 shoreSilt    = vec3(0.561, 0.510, 0.392); // #8f8264

        vec3 absorb = exp(-vDepth * vec3(0.55, 0.36, 0.44));
        float depthT = clamp(vDepth / 3.4, 0.0, 1.0);
        vec3 waterBody = mix(deepOlive, shallowOlive, clamp(absorb.g * 0.85 + (1.0 - depthT) * 0.25, 0.0, 1.0));

        // Shallow wet-silt bed & subtle animated caustics (< 1.1 m)
        float siltRim = 1.0 - smoothstep(0.0, 0.55, vDepth);
        float bedGrain = 0.85 + 0.30 * vnoise(vWorldPos.xz * 1.4);
        waterBody = mix(waterBody, shoreSilt * 0.74 * bedGrain, siltRim * 0.68);
        float caustic = pow(vnoise(vWorldPos.xz * 1.9 + N.xz * 2.5 + uTime * 0.35), 2.5) * (1.0 - smoothstep(0.05, 1.15, vDepth));
        waterBody += vec3(0.14, 0.16, 0.10) * caustic * dayLight;

        // Cat's-paw wind gust darkening (real-lake optical contrast)
        waterBody *= mix(1.06, 0.84, gust * 0.72);

        // Day / golden / night ambient tinting + backlit olive-jade subsurface scattering (SSS)
        vec3 nightBody = vec3(0.018, 0.030, 0.052);
        vec3 bodyLit = mix(nightBody, waterBody * vec3(0.95, 0.94, 0.88), dayLight);
        float backLight = pow(max(dot(V, -sunDirN), 0.0), 3.5);
        float sssMask = smoothstep(0.12, 1.8, vDepth) * (0.45 + 0.55 * clamp(N.x + N.z + 0.5, 0.0, 1.0));
        vec3 sssTint = mix(vec3(0.16, 0.27, 0.18), vec3(0.32, 0.25, 0.10), goldenFactor);
        bodyLit += sssTint * backLight * sssMask * dayLight * 0.46;
        bodyLit += vec3(0.05, 0.032, 0.012) * goldenFactor;

        // Physically tuned Schlick Fresnel (grazing cap 0.54 keeps sediment-olive lush at golden hour;
        // dampened at night so obsidian-indigo water contrasts vividly with 2200K lamp/palace glints)
        float NdotV = max(dot(N, V), 0.0);
        float fresnel = clamp(0.05 + 0.49 * pow(1.0 - NdotV, 4.0), 0.05, 0.54);
        fresnel *= mix(1.0, 0.52, nightFactor);
        vec3 R = reflect(-V, N);
        R.y = max(R.y, 0.002);

        vec3 skyHorizon = mix(uSkyColor * 0.82, vec3(0.92, 0.58, 0.30), goldenFactor * 0.72);
        vec3 skyZenith  = mix(uSkyColor * 0.48, vec3(0.025, 0.045, 0.095), nightFactor);
        vec3 reflCol = mix(skyHorizon, skyZenith, smoothstep(0.02, 0.44, R.y));
        reflCol = mix(reflCol, vec3(0.025, 0.042, 0.082), nightFactor * 0.90);

        // Directional Aravalli / Nahargarh hills reflection (strongest toward N/W/E behind lake)
        float ridgeAngle = atan(R.z, R.x);
        float nwWeight = smoothstep(-0.4, 0.65, -R.z * 0.75 - R.x * 0.35);
        float ridgeH = (0.04 + 0.055 * nwWeight) + 0.038 * sin(ridgeAngle * 3.0 + 1.2) + 0.022 * sin(ridgeAngle * 7.0 - 0.6);
        float ridgeMask = (1.0 - smoothstep(ridgeH - 0.014, ridgeH + 0.022, R.y)) * smoothstep(0.0, 0.008, R.y);
        vec3 ridgeCol = mix(vec3(0.24, 0.23, 0.19), vec3(0.36, 0.25, 0.18), goldenFactor * 0.6);
        ridgeCol = mix(ridgeCol, vec3(0.02, 0.03, 0.055), nightFactor);
        reflCol = mix(reflCol, ridgeCol, ridgeMask * 0.58);

        // Jal Mahal planar mirror reflection (uses planar mirror ray + controlled ripple warp)
        vec4 jmRefl = evalJalMahalReflection(vWorldPos, V, N, sunElev, goldenFactor, nightFactor);
        reflCol = mix(reflCol, jmRefl.rgb, jmRefl.a);

        // Combine water body + reflections (boost reflection presence where Jal Mahal mirrors)
        float reflWeight = mix(fresnel, max(fresnel, mix(0.76, 0.92, nightFactor)), jmRefl.a);
        vec3 col = mix(bodyLit, reflCol, reflWeight);

        // Dual-lobe sun glitter path (warm broad sheen + diamond sparkle) by day/golden hour
        vec3 H = normalize(sunDirN + V);
        float ndh = max(dot(N, H), 0.0);
        float sunBroad = pow(ndh, 32.0) * 0.26 * dayLight;
        float sunCrisp = pow(ndh, 280.0) * 1.45 * dayLight;
        float glitterNoise = 0.72 + 0.56 * vnoise(vWorldPos.xz * 2.4 + N.xz * 8.0);
        col += uSunColor * (sunBroad + sunCrisp * glitterNoise) * mix(0.62, 1.18, gust);

        if (nightFactor > 0.05) {
          // Moon glitter using actual sky moon direction (uSunDir) + soft silver tint
          float moonSpec = pow(ndh, 140.0) * 0.42 * nightFactor;
          float moonBroad = pow(ndh, 28.0) * 0.08 * nightFactor;
          col += vec3(0.58, 0.70, 0.92) * (moonSpec + moonBroad);
          col += evalNightLightColumns(vWorldPos, N, V, nightFactor);
        }

        // Soft pulsing shoreline foam ribs + wet-silt darkening right at the meniscus
        float foamNoise = fbm3(vWorldPos.xz * 0.85 + vec2(uTime * 0.22, -uTime * 0.16));
        float lapRibbon = smoothstep(0.35, 0.92, sin(vDepth * 18.0 - uTime * 2.6 + foamNoise * 5.0));
        float shoreFoam = smoothstep(0.38, 0.03, vDepth) * clamp(foamNoise * 0.85 + lapRibbon * 0.55 - 0.35, 0.0, 1.0);
        vec3 foamCol = mix(vec3(0.87, 0.83, 0.73), vec3(0.12, 0.15, 0.20), nightFactor);
        col = mix(col, foamCol, shoreFoam * 0.42);

        // Distance atmospheric fog (dampen dusk bleed into deep indigo at night)
        float fogF = 1.0 - exp(-uFogDensity * uFogDensity * dist * dist);
        vec3 wFog = mix(uFogColor, vec3(0.015, 0.028, 0.062), nightFactor * 0.92);
        col = mix(col, wFog, clamp(fogF, 0.0, 0.88));

        // Feathered shoreline alpha (0.08 -> 0.96)
        float edgeAlpha = mix(0.08, 0.96, smoothstep(0.015, 0.40, vDepth));
        gl_FragColor = vec4(col, edgeAlpha);
      }
    `,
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
      const l = skyColor.getHSL({ h: 0, s: 0, l: 0 }).l;
      uniforms.uNightFactor.value = THREE.MathUtils.clamp(1.0 - (l - 0.12) / 0.30, 0.0, 1.0);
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
