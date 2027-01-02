/** Shared water shading for lake and river meshes. Reflections come from
 * the live city at the closest visible water level and fade to sky at the
 * probe edges. No monument silhouettes or light locations are baked in. */
import { PlanarWater } from "./planarWater";
import * as THREE from "three";

export interface WaterSystem {
  material: THREE.ShaderMaterial;
  probe: PlanarWater;
  update: (timeSec: number) => void;
  setSky: (sunDir: THREE.Vector3, sunColor: THREE.Color, skyColor: THREE.Color, night: number) => void;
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

  const probe = new PlanarWater();
  const uniforms = {
    uProbe: {value:probe.target.texture},
    uProjection: {value:probe.matrix},
    uPlane: probe.level,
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
    forceSinglePass: true, // a surface with no volume, one depth-tested draw per tile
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

      uniform sampler2D uProbe;
      uniform mat4 uProjection;
      uniform float uPlane;
      vec3 mirrorSurface(vec3 sky,vec3 n) {
        if(abs(vWorldPos.y-uPlane)>.38)return sky;
        vec4 p=uProjection*vec4(vWorldPos.x,uPlane,vWorldPos.z,1.);
        if(p.w<=.001)return sky;
        vec2 uv=.5+.5*p.xy/p.w+n.xz*vec2(.026,.062);
        float edge=max(abs(uv.x-.5),abs(uv.y-.5));
        vec3 sampleRGB=texture2D(uProbe,uv).rgb;
        return mix(sky,min(sampleRGB,vec3(2.)),1.-smoothstep(.445,.5,edge));
      }

      void main() {
        vec3 toCam = cameraPosition - vWorldPos;
        float dist = length(toCam);
        vec3 V = toCam / max(dist, 0.001);
        vec3 sunDirN = normalize(uSunDir);
        float sunElev = clamp(uSunDir.y, -0.35, 1.0);
        // Use the astronomical night factor because sky.ts switches uSunDir to moon vector at night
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
          vec3 litWater = mix(riverCol * (0.18 + 0.82 * dayLight), mirrorSurface(skyRefl,N), fres) + uSunColor * spec;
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

        float NdotV = max(dot(N, V), 0.0);
        vec3 R = reflect(-V, N);
        R.y = max(R.y, 0.002);

        vec3 skyHorizon = mix(uSkyColor * 0.82, vec3(0.92, 0.58, 0.30), goldenFactor * 0.72);
        vec3 skyZenith  = mix(uSkyColor * 0.48, vec3(0.025, 0.045, 0.095), nightFactor);
        vec3 reflCol = mix(skyHorizon, skyZenith, smoothstep(0.02, 0.44, R.y));
        reflCol = mix(reflCol, vec3(0.025, 0.042, 0.082), nightFactor * 0.90);

        reflCol=mirrorSurface(reflCol,N);
        float reflWeight = .028 + .945*pow(1.-clamp(NdotV,0.,1.),4.2);
        vec3 col = mix(bodyLit, reflCol, reflWeight);

        // Dual-lobe sun glitter path (warm broad sheen + diamond sparkle) by day/golden hour
        vec3 H = normalize(sunDirN + V);
        float ndh = max(dot(N, H), 0.0);
        float sunBroad = pow(ndh, 32.0) * 0.14 * dayLight;
        float sunCrisp = pow(ndh, 280.0) * 0.75 * dayLight;
        float glitterNoise = 0.72 + 0.56 * vnoise(vWorldPos.xz * 2.4 + N.xz * 8.0);
        // Resolve glints on individual wave slopes, broadening at long range.
        float footprint = clamp(fwidth(ndh)*160.,0.,1.);
        float glint = pow(ndh,mix(1150.,220.,footprint)) * (1.-.78*footprint);
        col += vec3(1.,.59,.22)*goldenFactor*(glint*4.2 + .25*pow(ndh,14.))*glitterNoise;
        col += uSunColor * (sunBroad + sunCrisp * glitterNoise) * mix(0.62, 1.18, gust);

        if (nightFactor > 0.05) {
          // Moon glitter using actual sky moon direction (uSunDir) + soft silver tint
          float moonSpec = pow(ndh, 140.0) * 0.42 * nightFactor;
          float moonBroad = pow(ndh, 28.0) * 0.08 * nightFactor;
          col += vec3(0.58, 0.70, 0.92) * (moonSpec + moonBroad);

        }

        // Soft pulsing shoreline foam ribs + wet-silt darkening right at the meniscus
        float foamNoise = fbm3(vWorldPos.xz * 0.85 + vec2(uTime * 0.22, -uTime * 0.16));
        float lapRibbon = smoothstep(0.35, 0.92, sin(vDepth * 18.0 - uTime * 2.6 + foamNoise * 5.0));
        float shoreFoam = (1. - smoothstep(0.03, 0.38, vDepth)) * clamp(foamNoise * 0.85 + lapRibbon * 0.55 - 0.35, 0.0, 1.0);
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
    probe,
    update(timeSec: number) {
      uniforms.uTime.value = timeSec;
    },
    setSky(sunDir: THREE.Vector3, sunColor: THREE.Color, skyColor: THREE.Color, night: number) {
      uniforms.uSunDir.value.copy(sunDir).normalize();
      uniforms.uSunColor.value.copy(sunColor);
      uniforms.uSkyColor.value.copy(skyColor);
      uniforms.uNightFactor.value = night;
    },
    setFog(color: THREE.Color, density: number) {
      uniforms.uFogColor.value.copy(color);
      uniforms.uFogDensity.value = density;
    },
    setMonsoon(amount: number) {
      uniforms.uMonsoon.value = Math.max(0, Math.min(1, amount));
    },
    dispose() {
      probe.dispose();
      material.dispose();
      if (!normalTexture) tex.dispose();
    },
  };
}
