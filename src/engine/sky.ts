/**
 * sky.ts — day-night system (SPEC-ENGINE §4, W12 atmosphere overhaul).
 *
 * Fixes BUG-0021 (sky/atmosphere half):
 *  1. Calibrates Three.js Sky.js HDR radiance via uSkyExposure so the sky dome
 *     stays saturated blue at exposure ~1.05..1.15 instead of clipping to white
 *     and blowing out UnrealBloomPass.
 *  2. Passes sunPosition at 450,000 m so Sky.js vSunfade transitions physically
 *     near the horizon (previously 1,000 m pinned vSunfade = 1.0).
 *  3. Samples scene.fog.color directly from the analytical Sky dome horizon band
 *     per time-of-day (deep navy -> dawn peach -> morning pale-blue -> noon
 *     azure-blue -> golden amber -> dusk), never a fixed beige at midday.
 *  4. Applies a sun-elevation-aware fogDensity curve (honest Rajasthan low-sun
 *     haze at dawn/golden hour; thinner mid-morning/midday so 11:00 is crisp).
 */

import * as THREE from "three";
import { Sky } from "three/addons/objects/Sky.js";

export interface SkyAnchor {
  t: number;
  sunColor: number;
  sunI: number;
  hemiSky: number;
  hemiGround: number;
  hemiI: number;
  fogColor: number;
  exposure: number;
  bloom: number;
  windowsI: number;
  lightsI: number;
  turbidity: number;
  rayleigh: number;
  mieCoefficient?: number;
  mieDirectionalG?: number;
  skyExposure?: number;
  cloudCoverage?: number;
  cloudDensity?: number;
}

/** Tuned look-dev anchors (SPEC-ENGINE §4 + W12 Rajasthan atmosphere pass). */
export const LOOK_PRESETS: {
  anchors: SkyAnchor[];
  sun: { maxElevDeg: number; moonElevDeg: number; sunriseH: number; sunsetH: number };
  shadow: { boxHalfM: number; farM: number; bias: number; normalBias: number };
  bloom: { radius: number; threshold: number };
  gtao: { radius: number; distanceExponent: number; thickness: number; blendIntensity: number };
  envIntensity: number;
  fogDensity: number;
} = {
  anchors: [
    {
      t: 6.2,
      sunColor: 0xffb98a,
      sunI: 1.6,
      hemiSky: 0xe8c4a8,
      hemiGround: 0x3a2c24,
      hemiI: 0.5,
      fogColor: 0xd9a88a,
      exposure: 0.95,
      bloom: 0.3,
      windowsI: 0.9,
      lightsI: 1.6,
      turbidity: 4.5,
      rayleigh: 2.35,
      mieCoefficient: 0.0034,
      mieDirectionalG: 0.80,
      skyExposure: 0.32,
      cloudCoverage: 0.24,
      cloudDensity: 0.26,
    },
    {
      t: 9.0,
      sunColor: 0xfff0dc,
      sunI: 2.75,
      hemiSky: 0x9ec8e8,
      hemiGround: 0x523c30,
      hemiI: 0.78,
      fogColor: 0xa9cce2,
      exposure: 1.06,
      bloom: 0.16,
      windowsI: 0,
      lightsI: 0,
      turbidity: 2.3,
      rayleigh: 2.0,
      mieCoefficient: 0.0018,
      mieDirectionalG: 0.78,
      skyExposure: 0.16,
      cloudCoverage: 0.22,
      cloudDensity: 0.26,
    },
    {
      t: 12.0,
      sunColor: 0xfff9ee,
      sunI: 3.3,
      hemiSky: 0x8ec2ea,
      hemiGround: 0x5c4033,
      hemiI: 0.9,
      fogColor: 0x9ec6e4,
      exposure: 1.12,
      bloom: 0.12,
      windowsI: 0,
      lightsI: 0,
      turbidity: 1.6,
      rayleigh: 1.9,
      mieCoefficient: 0.0013,
      mieDirectionalG: 0.76,
      skyExposure: 0.13,
      cloudCoverage: 0.20,
      cloudDensity: 0.24,
    },
    {
      t: 17.5,
      sunColor: 0xffcb96,
      sunI: 3.0,
      hemiSky: 0xffd8b0,
      hemiGround: 0x3b2c22,
      hemiI: 0.62,
      fogColor: 0xdba076,
      exposure: 1.05,
      bloom: 0.22,
      windowsI: 0.45,
      lightsI: 0.4,
      turbidity: 4.2,
      rayleigh: 2.3,
      mieCoefficient: 0.0030,
      mieDirectionalG: 0.80,
      skyExposure: 0.22,
      cloudCoverage: 0.26,
      cloudDensity: 0.28,
    },
    {
      t: 19.8,
      sunColor: 0xff9a5c,
      sunI: 1.8,
      hemiSky: 0xf0b48c,
      hemiGround: 0x33241c,
      hemiI: 0.45,
      fogColor: 0x9e6a54,
      exposure: 0.95,
      bloom: 0.38,
      windowsI: 1.4,
      lightsI: 2.6,
      turbidity: 5.0,
      rayleigh: 2.5,
      mieCoefficient: 0.0038,
      mieDirectionalG: 0.82,
      skyExposure: 0.45,
      cloudCoverage: 0.22,
      cloudDensity: 0.24,
    },
    {
      t: 22.0,
      sunColor: 0x5d79c4,
      sunI: 0.55,
      hemiSky: 0x1a2340,
      hemiGround: 0x0d0f18,
      hemiI: 0.22,
      fogColor: 0x0f162c,
      exposure: 0.7,
      bloom: 0.65,
      windowsI: 2.0,
      lightsI: 4.8,
      turbidity: 1.5,
      rayleigh: 0.12,
      mieCoefficient: 0.001,
      mieDirectionalG: 0.78,
      skyExposure: 0.9,
      cloudCoverage: 0.10,
      cloudDensity: 0.15,
    },
  ],
  sun: { maxElevDeg: 58, moonElevDeg: 35, sunriseH: 6, sunsetH: 18.5 },
  shadow: { boxHalfM: 130, farM: 1200, bias: -0.00035, normalBias: 0.02 },
  bloom: { radius: 0.5, threshold: 0.9 },
  gtao: { radius: 1.8, distanceExponent: 1.6, thickness: 1.1, blendIntensity: 0.65 },
  envIntensity: 0.85,
  fogDensity: 0.000175,
};

export interface SkyState {
  sunDir: THREE.Vector3;
  sunColor: THREE.Color;
  sunI: number;
  hemiSky: THREE.Color;
  hemiGround: THREE.Color;
  hemiI: number;
  fogColor: THREE.Color;
  fogDensity: number;
  exposure: number;
  bloom: number;
  windowsI: number;
  lightsI: number;
  isNight: boolean;
  nightFactor: number;
}

export interface SkySystem {
  group: THREE.Group;
  sun: THREE.DirectionalLight;
  hemi: THREE.HemisphereLight;
  state: SkyState;
  /** true when PMREM needs a refresh; engine calls maybeUpdateEnvironment() */
  environmentDirty: boolean;
  setTimeOfDay: (hours: number) => void;
  updateShadow: (camera: THREE.Camera) => void;
  updateEnvironment: (renderer: THREE.WebGLRenderer, scene: THREE.Scene) => void;
  setShadowMapSize: (size: number) => void;
  setShadowsEnabled: (on: boolean) => void;
  dispose: () => void;
}

export interface SkySampleParams {
  turbidity: number;
  rayleigh: number;
  mieCoefficient: number;
  mieDirectionalG: number;
  skyExposure: number;
}

export interface SkyAtmosphereRow {
  elevationDeg: number;
  turbidity: number;
  rayleigh: number;
  mieCoefficient: number;
  skyExposure: number;
  fogDensityScale: number;
  fogDensityEffective: number;
  zenithHex: string;
  sky25DegHex: string;
  horizonHex: string;
  fogHex: string;
}

function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
}

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = THREE.MathUtils.clamp((x - edge0) / (edge1 - edge0), 0, 1);
  return t * t * (3 - 2 * t);
}

/**
 * Sun-elevation-aware aerosol/fog density multiplier.
 * Rajasthan has real morning/evening low-angle dust haze (~1.0x near 0-12 deg),
 * clearing smoothly through mid-morning (~0.58x at 30 deg) to crisp midday air
 * (~0.45x at 58-80 deg) so 11:00 never reads as white milk soup.
 */
export function fogDensityMultiplier(elevationDeg: number): number {
  if (elevationDeg <= 0) {
    return lerp(0.86, 1.02, smoothstep(-10, 0, elevationDeg));
  }
  if (elevationDeg <= 14) {
    return 1.05;
  }
  if (elevationDeg <= 34) {
    return lerp(1.05, 0.76, smoothstep(14, 34, elevationDeg));
  }
  return lerp(0.76, 0.68, smoothstep(34, 60, elevationDeg));
}

/**
 * Analytical Preetham sky evaluator matching three/addons/objects/Sky.js
 * (with uSkyExposure applied and sunPosition scaled to 450,000 m).
 * Returns linear RGB in Three.js working color space.
 */
export function sampleSkyDomeLinear(
  sunDir: THREE.Vector3,
  viewDir: THREE.Vector3,
  params: SkySampleParams,
  out: THREE.Color,
): THREE.Color {
  const sunY = THREE.MathUtils.clamp(sunDir.y, -1, 1);
  const cutoffAngle = 1.6110731556870734;
  const steepness = 1.5;
  const EE = 1000.0;
  const vSunE = EE * Math.max(0, 1 - Math.exp(-((cutoffAngle - Math.acos(sunY)) / steepness)));
  // Sky.js uses sunPosition.y / 450000.0; with |sunPosition| = 450000 that equals sunY.
  const vSunfade = 1 - THREE.MathUtils.clamp(1 - Math.exp(sunY), 0, 1);
  const rayleighCoeff = params.rayleigh - (1 - vSunfade);

  const totalR = [5.804542996261093e-6, 1.3562911419845635e-5, 3.0265902468824876e-5];
  const mieConst = [1.8399918514433978e14, 2.7798023919660528e14, 4.0790479543861094e14];
  const cMie = 0.2 * params.turbidity * 10e-18;

  const betaR = [totalR[0] * rayleighCoeff, totalR[1] * rayleighCoeff, totalR[2] * rayleighCoeff];
  const betaM = [
    0.434 * cMie * mieConst[0] * params.mieCoefficient,
    0.434 * cMie * mieConst[1] * params.mieCoefficient,
    0.434 * cMie * mieConst[2] * params.mieCoefficient,
  ];

  const zenithAngle = Math.acos(Math.max(0, viewDir.y));
  const inv = 1 / (Math.cos(zenithAngle) + 0.15 * Math.pow(93.885 - (zenithAngle * 180) / Math.PI, -1.253));
  const sR = 8.4e3 * inv;
  const sM = 1.25e3 * inv;

  const cosTheta = viewDir.dot(sunDir);
  const rPhase = (3 / (16 * Math.PI)) * (1 + Math.pow(cosTheta * 0.5 + 0.5, 2));
  const g = params.mieDirectionalG;
  const g2 = g * g;
  const mPhase = (1 / (4 * Math.PI)) * ((1 - g2) / Math.pow(Math.max(1e-4, 1 - 2 * g * cosTheta + g2), 1.5));
  const fadeMix = THREE.MathUtils.clamp(Math.pow(1 - sunY, 5), 0, 1);

  const ambientFloor = [0.0, 0.0003, 0.00075];
  const rgb = [0, 0, 0];
  for (let i = 0; i < 3; i++) {
    const Fex = Math.exp(-(betaR[i] * sR + betaM[i] * sM));
    const denom = Math.max(1e-12, betaR[i] + betaM[i]);
    const scatter = vSunE * ((betaR[i] * rPhase + betaM[i] * mPhase) / denom);
    const v1 = Math.pow(Math.max(0, scatter * (1 - Fex)), 1.5);
    const v2 = Math.pow(Math.max(0, scatter * Fex), 0.5);
    const Lin = v1 * (1 - fadeMix + fadeMix * v2);
    const L0 = 0.1 * Fex;
    rgb[i] = ((Lin + L0) * 0.04 + ambientFloor[i]) * params.skyExposure;
  }
  return out.setRGB(rgb[0], rgb[1], rgb[2], THREE.LinearSRGBColorSpace);
}

/**
 * Sample the sky dome's HORIZON band (elevation ~4.5 deg averaged across
 * cross-sun and sunward azimuths) and couple fog color directly to it.
 * Adds subtle warm desert-aerosol scattering near dawn/golden hour and blends
 * cleanly into deep night navy when the sun is below the horizon.
 */
function sampleHorizonFogColor(
  sunDir: THREE.Vector3,
  elevationDeg: number,
  params: SkySampleParams,
  nightFogHex: number,
  out: THREE.Color,
): THREE.Color {
  const horizElev = (4.5 * Math.PI) / 180;
  const cosE = Math.cos(horizElev);
  const sinE = Math.sin(horizElev);
  const sunAz = Math.atan2(sunDir.x, -sunDir.z);

  // Weighted average around the horizon: cross-sun dominates so fog never
  // turns into a blinding sun-disc glare when looking away from the sun.
  const offsetsDeg = [0, 75, -75, 150];
  const weights = [0.18, 0.31, 0.31, 0.20];
  const view = new THREE.Vector3();
  const sample = new THREE.Color();
  let r = 0;
  let g = 0;
  let b = 0;
  for (let i = 0; i < offsetsDeg.length; i++) {
    const az = sunAz + (offsetsDeg[i] * Math.PI) / 180;
    view.set(Math.sin(az) * cosE, sinE, -Math.cos(az) * cosE);
    sampleSkyDomeLinear(sunDir, view, params, sample);
    r += sample.r * weights[i];
    g += sample.g * weights[i];
    b += sample.b * weights[i];
  }

  // Soft-compress horizon HDR into a fog-friendly albedo range so distant
  // terrain fades into the sky horizon without washing out into pure white.
  const compress = (v: number) => v / (1 + v * 0.55);
  out.setRGB(compress(r), compress(g), compress(b), THREE.LinearSRGBColorSpace);

  // W32 V2: Daytime Aravalli atmospheric perspective — luminous cerulean-azure
  // aerial scatter so 4-8 km Nahargarh/Aravalli ridges layer cleanly without murk
  const dayWeight = smoothstep(16, 36, elevationDeg);
  if (dayWeight > 0.001) {
    const aravalliDay = new THREE.Color(0x8bb9de);
    out.lerp(aravalliDay, dayWeight * 0.56);
  }

  // W32 V2: GTA-6 Golden-hour / dawn coral-apricot & dusty-rose haze (0..22 deg)
  const lowSunWeight = (1 - smoothstep(6, 24, elevationDeg)) * smoothstep(-3, 4, elevationDeg);
  if (lowSunWeight > 0.001) {
    const warmHorizon = new THREE.Color(0xe8976a);
    out.lerp(warmHorizon, lowSunWeight * 0.62);
  }

  // Smooth blend into deep midnight-indigo + whisper of warm Jaipur city haze
  const nightBlend = 1 - smoothstep(-6, 3, elevationDeg);
  if (nightBlend > 0.001) {
    const nightCol = new THREE.Color(0x070d1c);
    out.lerp(nightCol, nightBlend);
    const cityGlow = new THREE.Color(0x1f1718);
    out.lerp(cityGlow, nightBlend * 0.16);
  }
  return out;
}

/**
 * Instrumentation helper (W12 Mission 1): evaluates sky-dome colors (zenith,
 * 25 deg elevation, horizon) and coupled fog color + density at specified
 * sun elevations (-10, 0, 5, 15, 30, 60, 80 deg).
 */
export function dumpSkyAtmosphereTable(
  elevationsDeg: number[] = [-10, 0, 5, 15, 30, 60, 80],
): SkyAtmosphereRow[] {
  const aces = (x: number) => {
    const a = 2.51, b = 0.03, c = 2.43, d = 0.59, e = 0.14;
    return THREE.MathUtils.clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1);
  };
  const lin2srgb = (c: number) =>
    c <= 0.0031308 ? c * 12.92 : 1.055 * Math.pow(Math.max(0, c), 1 / 2.4) - 0.055;
  const toDisplayHex = (col: THREE.Color, exposure: number) => {
    const r = Math.round(lin2srgb(aces(col.r * exposure)) * 255);
    const g = Math.round(lin2srgb(aces(col.g * exposure)) * 255);
    const b = Math.round(lin2srgb(aces(col.b * exposure)) * 255);
    return `#${((1 << 24) | (r << 16) | (g << 8) | b).toString(16).slice(1)}`;
  };

  // Map elevation -> representative atmosphere params along the day curve
  const paramsForElev = (el: number): { params: SkySampleParams; exposure: number } => {
    if (el <= -4) {
      return {
        params: { turbidity: 1.5, rayleigh: 0.12, mieCoefficient: 0.001, mieDirectionalG: 0.78, skyExposure: 0.9 },
        exposure: 0.7,
      };
    }
    if (el <= 8) {
      const k = smoothstep(-4, 8, el);
      return {
        params: {
          turbidity: lerp(5.0, 4.4, k),
          rayleigh: lerp(2.5, 2.3, k),
          mieCoefficient: lerp(0.0038, 0.0032, k),
          mieDirectionalG: 0.80,
          skyExposure: lerp(0.45, 0.28, k),
        },
        exposure: lerp(0.95, 1.02, k),
      };
    }
    if (el <= 30) {
      const k = smoothstep(8, 30, el);
      return {
        params: {
          turbidity: lerp(4.4, 2.3, k),
          rayleigh: lerp(2.3, 2.0, k),
          mieCoefficient: lerp(0.0032, 0.0018, k),
          mieDirectionalG: lerp(0.80, 0.78, k),
          skyExposure: lerp(0.28, 0.16, k),
        },
        exposure: lerp(1.02, 1.08, k),
      };
    }
    const k = smoothstep(30, 70, el);
    return {
      params: {
        turbidity: lerp(2.3, 1.55, k),
        rayleigh: lerp(2.0, 1.85, k),
        mieCoefficient: lerp(0.0018, 0.00125, k),
        mieDirectionalG: lerp(0.78, 0.76, k),
        skyExposure: lerp(0.16, 0.125, k),
      },
      exposure: lerp(1.08, 1.12, k),
    };
  };

  const rows: SkyAtmosphereRow[] = [];
  const sun = new THREE.Vector3();
  const view = new THREE.Vector3();
  const col = new THREE.Color();
  const fog = new THREE.Color();

  for (const el of elevationsDeg) {
    const rad = (el * Math.PI) / 180;
    sun.set(Math.cos(rad), Math.sin(rad), 0).normalize();
    const { params, exposure } = paramsForElev(el);

    // Cross-sun views (90 deg from sun azimuth)
    view.set(0, 1, 0);
    const zenithHex = toDisplayHex(sampleSkyDomeLinear(sun, view, params, col), exposure);

    const r25 = (25 * Math.PI) / 180;
    view.set(0, Math.sin(r25), Math.cos(r25));
    const sky25DegHex = toDisplayHex(sampleSkyDomeLinear(sun, view, params, col), exposure);

    const r4 = (4.5 * Math.PI) / 180;
    view.set(0, Math.sin(r4), Math.cos(r4));
    const horizonHex = toDisplayHex(sampleSkyDomeLinear(sun, view, params, col), exposure);

    sampleHorizonFogColor(sun, el, params, 0x0f162c, fog);
    const fogHex = toDisplayHex(fog, exposure);
    const fogDensityScale = fogDensityMultiplier(el);

    rows.push({
      elevationDeg: el,
      turbidity: Number(params.turbidity.toFixed(2)),
      rayleigh: Number(params.rayleigh.toFixed(2)),
      mieCoefficient: Number(params.mieCoefficient.toFixed(5)),
      skyExposure: Number(params.skyExposure.toFixed(3)),
      fogDensityScale: Number(fogDensityScale.toFixed(3)),
      fogDensityEffective: Number((LOOK_PRESETS.fogDensity * fogDensityScale).toFixed(6)),
      zenithHex,
      sky25DegHex,
      horizonHex,
      fogHex,
    });
  }
  return rows;
}

function anchorAt(hours: number): { a: SkyAnchor; b: SkyAnchor; t: number } {
  const anchors = LOOK_PRESETS.anchors;
  const h = ((hours % 24) + 24) % 24;
  for (let i = 0; i < anchors.length - 1; i++) {
    const a = anchors[i];
    const b = anchors[i + 1];
    if (h >= a.t && h <= b.t) {
      return { a, b, t: (h - a.t) / (b.t - a.t) };
    }
  }
  // wrap: 22.0 -> 6.2 (+8.2 h across midnight)
  const night = anchors[anchors.length - 1];
  const dawn = anchors[0];
  const span = 24 - night.t + dawn.t;
  const off = h >= night.t ? h - night.t : h + (24 - night.t);
  return { a: night, b: dawn, t: off / span };
}

function sunDirection(hours: number, out: THREE.Vector3): { elevationDeg: number } {
  const { sunriseH, sunsetH, maxElevDeg, moonElevDeg } = LOOK_PRESETS.sun;
  let azimuthDeg: number;
  let elevationDeg: number;
  let isMoon = false;
  if (hours >= sunriseH && hours <= sunsetH) {
    const frac = (hours - sunriseH) / (sunsetH - sunriseH);
    elevationDeg = Math.sin(Math.PI * frac) * maxElevDeg;
    azimuthDeg = 90 + frac * 180; // E -> W sweep
    if (elevationDeg <= 0.5) {
      // sliver of dusk/dawn: keep the sun at the horizon
      elevationDeg = Math.max(elevationDeg, 0.5);
    }
  } else {
    // moon: opposite azimuth, fixed elevation
    isMoon = true;
    const frac =
      hours >= sunsetH
        ? (hours - sunsetH) / (24 - sunsetH + sunriseH)
        : (hours + (24 - sunsetH)) / (24 - sunsetH + sunriseH);
    azimuthDeg = 270 + frac * 180; // W -> E through north
    elevationDeg = moonElevDeg;
    if (azimuthDeg >= 360) azimuthDeg -= 360;
  }
  const az = (azimuthDeg * Math.PI) / 180;
  const el = (elevationDeg * Math.PI) / 180;
  // compass: north = -Z, east = +X
  out.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el));
  return { elevationDeg: isMoon ? -moonElevDeg : elevationDeg };
}

/**
 * REAL sun direction for the sky dome + PMREM env (BUG-0004 fix).
 *
 * `sunDirection()` returns the MOON at night — intended, it drives the
 * DirectionalLight and shadows. The Sky dome must never see that vector:
 * fed a moon above the horizon it renders a bright "day" sky and whitens
 * the night (dome + environment bake). At night this continues the sun
 * BELOW the horizon so the dome and the PMREM env go dark.
 */
export function skySunDirection(hours: number, out: THREE.Vector3): { elevationDeg: number } {
  const { sunriseH, sunsetH, maxElevDeg } = LOOK_PRESETS.sun;
  if (hours >= sunriseH && hours <= sunsetH) {
    return sunDirection(hours, out); // day: identical to the light vector
  }
  const nightSpan = 24 - sunsetH + sunriseH;
  const frac =
    hours >= sunsetH
      ? (hours - sunsetH) / nightSpan
      : (hours + (24 - sunsetH)) / nightSpan;
  const azimuthDeg = 270 + frac * 180;
  const elevationDeg = -Math.sin(Math.PI * frac) * maxElevDeg * 0.55;
  const az = (azimuthDeg * Math.PI) / 180;
  const el = (elevationDeg * Math.PI) / 180;
  out.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el));
  return { elevationDeg };
}

/**
 * Injects a radiance scale uniform (`uSkyExposure`) into Three.js's Sky shader
 * so the dome's physical output stays in a clean ACES/bloom range at game
 * exposures (~1.05..1.12) without clipping the sky into white soup.
 */
interface SkySculptUniforms {
  exposure: { value: number };
  dayFactor: { value: number };
  goldenFactor: { value: number };
  nightFactor: { value: number };
}

function attachSkyExposureUniform(skyMesh: Sky, initialExposure: number): SkySculptUniforms {
  const exposure = { value: initialExposure };
  const dayFactor = { value: 0.0 };
  const goldenFactor = { value: 1.0 };
  const nightFactor = { value: 0.0 };
  const mat = skyMesh.material as THREE.ShaderMaterial;
  mat.uniforms.uSkyExposure = exposure;
  mat.uniforms.uDayFactor = dayFactor;
  mat.uniforms.uGoldenFactor = goldenFactor;
  mat.uniforms.uNightFactor = nightFactor;

  const skySculptSnippet = `
    vec3 w32Sky = texColor * uSkyExposure;
    // Softly compress blown-out solar disc / Mie halo so golden hour never clips to a yellow blob
    w32Sky = w32Sky / (vec3(1.0) + max(w32Sky - vec3(1.6), vec3(0.0)) * 0.42);

    float w32Elev = clamp(direction.y, 0.0, 1.0);
    float w32SunDot = max(dot(direction, vSunDirection), 0.0);

    // 1. Crisp Rajasthan Day Sky: deep cerulean-cobalt zenith -> luminous azure horizon (no milky white seam)
    if (uDayFactor > 0.001) {
      vec3 dayHoriz  = vec3(0.32, 0.54, 0.80);
      vec3 dayMid    = vec3(0.13, 0.36, 0.72);
      vec3 dayZenith = vec3(0.035, 0.14, 0.40);
      vec3 dayGrad = mix(dayHoriz, dayMid, smoothstep(0.0, 0.26, w32Elev));
      dayGrad = mix(dayGrad, dayZenith, smoothstep(0.20, 0.85, w32Elev));
      w32Sky = mix(w32Sky, dayGrad, uDayFactor * 0.72);
    }

    // 2. GTA-6 Signature Golden Hour Sky: coral-apricot horizon -> dusty rose -> twilight cobalt
    if (uGoldenFactor > 0.001) {
      vec3 goldHoriz  = vec3(1.10, 0.45, 0.21);
      vec3 goldRose   = vec3(0.54, 0.24, 0.34);
      vec3 goldMid    = vec3(0.16, 0.21, 0.44);
      vec3 goldZenith = vec3(0.04, 0.09, 0.25);
      vec3 goldGrad = mix(goldHoriz, goldRose, smoothstep(0.0, 0.17, w32Elev));
      goldGrad = mix(goldGrad, goldMid, smoothstep(0.13, 0.40, w32Elev));
      goldGrad = mix(goldGrad, goldZenith, smoothstep(0.32, 0.82, w32Elev));
      // Warm directional sunset Mie glow near the solar azimuth without blinding blow-out
      float sunBand = pow(w32SunDot, 4.0) * (1.0 - smoothstep(0.0, 0.42, w32Elev));
      float sunCore = pow(w32SunDot, 42.0) * (1.0 - smoothstep(0.0, 0.28, w32Elev));
      goldGrad += vec3(1.12, 0.50, 0.18) * sunBand * 0.45 + vec3(1.35, 0.80, 0.42) * sunCore * 0.50;
      w32Sky = mix(w32Sky, goldGrad, uGoldenFactor * 0.76);
    }

    // 3. Deep Midnight-Indigo Night Sky + tight low-altitude 2200K Jaipur city-dome ribbon
    if (uNightFactor > 0.001) {
      vec3 nightBelow  = vec3(0.004, 0.008, 0.018); // deep velvet midnight below horizon
      vec3 nightHoriz  = vec3(0.015, 0.020, 0.042); // dark slate-indigo horizon base
      vec3 nightMid    = vec3(0.008, 0.018, 0.056); // royal twilight navy
      vec3 nightZenith = vec3(0.002, 0.005, 0.018); // deep midnight indigo
      vec3 nightGrad = mix(nightHoriz, nightMid, smoothstep(0.0, 0.18, w32Elev));
      nightGrad = mix(nightGrad, nightZenith, smoothstep(0.14, 0.58, w32Elev));
      // Subtle, low-altitude warm Jaipur sodium light dome tightly hugging the horizon (0..5 deg)
      float cityRibbon = exp(-abs(direction.y - 0.012) * 32.0) * smoothstep(-0.03, 0.005, direction.y);
      nightGrad += vec3(0.062, 0.030, 0.012) * cityRibbon;
      // Keep below-horizon dark so distant silhouettes never float over a bright floor
      nightGrad = mix(nightBelow, nightGrad, smoothstep(-0.04, 0.01, direction.y));
      w32Sky = mix(w32Sky, nightGrad, uNightFactor * 0.96);
    }

    gl_FragColor = vec4( w32Sky, 1.0 );
  `;

  mat.fragmentShader =
    `uniform float uSkyExposure;
uniform float uDayFactor;
uniform float uGoldenFactor;
uniform float uNightFactor;
` +
    mat.fragmentShader.replace(
      "gl_FragColor = vec4( texColor, 1.0 );",
      skySculptSnippet,
    );
  mat.needsUpdate = true;
  return { exposure, dayFactor, goldenFactor, nightFactor };
}

export function createSkySystem(scene: THREE.Scene, sunAltitude: THREE.Vector3): SkySystem {
  const group = new THREE.Group();
  group.name = "skySystem";
  scene.add(group);

  // --- Sky dome (three/addons Sky) ---
  const sky = new Sky();
  sky.scale.setScalar(450000);
  (sky.material.uniforms.showSunDisc.value as number) = 1;
  const skyExpUniform = attachSkyExposureUniform(sky, 0.22);
  group.add(sky);

  // dedicated env scene: same sky parameters, slightly brighter exposure for PMREM IBL
  const envScene = new THREE.Scene();
  const envSky = new Sky();
  envSky.scale.setScalar(450000);
  (envSky.material.uniforms.showSunDisc.value as number) = 0;
  const envSkyExpUniform = attachSkyExposureUniform(envSky, 0.34);
  envScene.add(envSky);

  // --- lights ---
  const sun = new THREE.DirectionalLight(0xffcb96, 3.0);
  sun.name = "sun";
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  const box = LOOK_PRESETS.shadow.boxHalfM;
  sun.shadow.camera.left = -box;
  sun.shadow.camera.right = box;
  sun.shadow.camera.top = box;
  sun.shadow.camera.bottom = -box;
  sun.shadow.camera.near = 1;
  sun.shadow.camera.far = LOOK_PRESETS.shadow.farM;
  sun.shadow.bias = LOOK_PRESETS.shadow.bias;
  sun.shadow.normalBias = LOOK_PRESETS.shadow.normalBias;
  const sunTarget = new THREE.Object3D();
  scene.add(sunTarget);
  sun.target = sunTarget;
  group.add(sun);

  const hemi = new THREE.HemisphereLight(0xffe2be, 0x3b2c22, 0.62);
  group.add(hemi);

  // --- W32 V2 Pinpoint Blackbody Starfield (1350 stars, circular Gaussian, horizon extinction) ---
  const STAR_COUNT = 1350;
  const starGeo = new THREE.BufferGeometry();
  const starPos = new Float32Array(STAR_COUNT * 3);
  const starSize = new Float32Array(STAR_COUNT);
  const starCol = new Float32Array(STAR_COUNT * 3);
  // Deterministic PRNG so night captures are 100% consistent
  let seed = 133742;
  const rand = () => {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return seed / 4294967296;
  };
  for (let i = 0; i < STAR_COUNT; i++) {
    const u = rand();
    // Uniform over upper hemisphere above ~8 deg elevation
    const sinElev = 0.14 + rand() * 0.86;
    const cosElev = Math.sqrt(Math.max(0, 1 - sinElev * sinElev));
    const az = u * Math.PI * 2;
    const r = 4200;
    starPos[i * 3] = r * cosElev * Math.cos(az);
    starPos[i * 3 + 1] = r * sinElev;
    starPos[i * 3 + 2] = r * cosElev * Math.sin(az);

    // Power-law magnitude distribution: mostly delicate pinpoints, few bright stars
    const mag = Math.pow(rand(), 3.2);
    starSize[i] = 1.25 + mag * 2.55;
    const bright = 0.34 + mag * 0.66;

    // Realistic stellar blackbody tints (O/B blue-white, A/F white, G/K warm amber)
    const temp = rand();
    let cr = 1.0, cg = 0.98, cb = 0.95;
    if (temp < 0.28) {
      cr = 0.78; cg = 0.88; cb = 1.0;
    } else if (temp > 0.76) {
      cr = 1.0; cg = 0.86; cb = 0.68;
    }
    starCol[i * 3] = cr * bright;
    starCol[i * 3 + 1] = cg * bright;
    starCol[i * 3 + 2] = cb * bright;
  }
  starGeo.setAttribute("position", new THREE.BufferAttribute(starPos, 3));
  starGeo.setAttribute("aSize", new THREE.BufferAttribute(starSize, 1));
  starGeo.setAttribute("aColor", new THREE.BufferAttribute(starCol, 3));
  const starMat = new THREE.ShaderMaterial({
    uniforms: {
      uOpacity: { value: 0 },
    },
    vertexShader: /* glsl */ `
      attribute float aSize;
      attribute vec3 aColor;
      varying vec3 vColor;
      varying float vHorizFade;
      void main() {
        vec3 dir = normalize(position);
        // Smooth atmospheric extinction into Jaipur's warm night horizon glow
        vHorizFade = smoothstep(0.10, 0.36, dir.y);
        vColor = aColor;
        // Anchor star dome to camera position so stars sit at optical infinity
        vec4 mvPos = modelViewMatrix * vec4(position + cameraPosition, 1.0);
        gl_Position = projectionMatrix * mvPos;
        gl_PointSize = aSize;
      }
    `,
    fragmentShader: /* glsl */ `
      uniform float uOpacity;
      varying vec3 vColor;
      varying float vHorizFade;
      void main() {
        vec2 c = gl_PointCoord - 0.5;
        float r2 = dot(c, c) * 4.0;
        if (r2 > 1.0) discard;
        // Crisp circular Gaussian pinpoint core (ZERO square confetti)
        float alpha = exp(-r2 * 4.8) * (1.0 - r2) * uOpacity * vHorizFade;
        if (alpha < 0.01) discard;
        gl_FragColor = vec4(vColor, alpha);
      }
    `,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    fog: false,
  });
  const stars = new THREE.Points(starGeo, starMat);
  stars.frustumCulled = false;
  group.add(stars);

  // --- state ---
  const state: SkyState = {
    sunDir: new THREE.Vector3(0, 1, 0),
    sunColor: new THREE.Color(0xffcb96),
    sunI: 3.0,
    hemiSky: new THREE.Color(0xffe2be),
    hemiGround: new THREE.Color(0x3b2c22),
    hemiI: 0.62,
    fogColor: new THREE.Color(0xdca078),
    fogDensity: LOOK_PRESETS.fogDensity,
    exposure: 1.05,
    bloom: 0.22,
    windowsI: 0.45,
    lightsI: 0.4,
    isNight: false,
    nightFactor: 0,
  };

  let lastEnvHours = -99; // time-of-day at the last PMREM bake
  let lastTimeHours = 17.5;
  let environmentDirty = true;
  let envRT: THREE.WebGLRenderTarget | null = null;
  const DEFAULT_FOG_DENSITY = LOOK_PRESETS.fogDensity;

  // Tracks elevation-aware fog density scaling while still honoring engine.ts
  // / Settings fog slider overrides without modifying engine.ts.
  let currentFogScale = 1.0;
  let userFogBase = DEFAULT_FOG_DENSITY;
  let lastWrittenFog = -1;

  const tmpColor = new THREE.Color();
  const tmpSkySun = new THREE.Vector3(); // real sun (skySunDirection) scratch

  function setTimeOfDay(hours: number) {
    const { a, b, t } = anchorAt(hours);
    state.sunColor.setHex(a.sunColor).lerp(tmpColor.setHex(b.sunColor), t);
    state.sunI = lerp(a.sunI, b.sunI, t);
    state.hemiSky.setHex(a.hemiSky).lerp(tmpColor.setHex(b.hemiSky), t);
    state.hemiGround.setHex(a.hemiGround).lerp(tmpColor.setHex(b.hemiGround), t);
    state.hemiI = lerp(a.hemiI, b.hemiI, t);
    state.exposure = lerp(a.exposure, b.exposure, t);
    state.bloom = lerp(a.bloom, b.bloom, t);
    state.windowsI = lerp(a.windowsI, b.windowsI, t);
    state.lightsI = lerp(a.lightsI, b.lightsI, t);

    const turbidity = lerp(a.turbidity, b.turbidity, t);
    const rayleigh = lerp(a.rayleigh, b.rayleigh, t);
    const mieCoefficient = lerp(a.mieCoefficient ?? 0.0022, b.mieCoefficient ?? 0.0022, t);
    const mieDirectionalG = lerp(a.mieDirectionalG ?? 0.78, b.mieDirectionalG ?? 0.78, t);
    const skyExposure = lerp(a.skyExposure ?? 0.18, b.skyExposure ?? 0.18, t);
    const cloudCoverage = lerp(a.cloudCoverage ?? 0.22, b.cloudCoverage ?? 0.22, t);
    const cloudDensity = lerp(a.cloudDensity ?? 0.25, b.cloudDensity ?? 0.25, t);

    // light vector keeps the moon-at-night behavior (sun + shadows);
    // the dome + env bake get the REAL sun (BUG-0004)
    sunDirection(hours, state.sunDir);
    const realSun = skySunDirection(hours, tmpSkySun);
    state.isNight = realSun.elevationDeg <= 0;
    // night factor: 0 by day, 1 deep night, smooth across dusk/dawn
    state.nightFactor = THREE.MathUtils.clamp((-realSun.elevationDeg + 4) / 10, 0, 1);

    // Sample fog color directly from the sky dome's HORIZON band so fog
    // transitions cleanly through dawn peach -> morning pale-blue -> noon
    // azure-blue -> dusk amber -> night navy.
    const sampleParams: SkySampleParams = {
      turbidity,
      rayleigh,
      mieCoefficient,
      mieDirectionalG,
      skyExposure,
    };
    sampleHorizonFogColor(tmpSkySun, realSun.elevationDeg, sampleParams, 0x0f162c, state.fogColor);

    // Sun-elevation-aware fog density
    currentFogScale = fogDensityMultiplier(realSun.elevationDeg);
    state.fogDensity = DEFAULT_FOG_DENSITY * currentFogScale;

    // apply to scene objects
    sun.color.copy(state.sunColor);
    sun.intensity = state.sunI;
    hemi.color.copy(state.hemiSky);
    hemi.groundColor.copy(state.hemiGround);
    hemi.intensity = state.hemiI;
    if (scene.fog instanceof THREE.FogExp2) {
      scene.fog.color.copy(state.fogColor);
      lastWrittenFog = userFogBase * currentFogScale;
      scene.fog.density = lastWrittenFog;
    }
    starMat.uniforms.uOpacity.value = state.nightFactor * 0.88;

    const dayFactor = smoothstep(16, 36, realSun.elevationDeg);
    const goldenFactor =
      (1 - smoothstep(8, 26, realSun.elevationDeg)) * smoothstep(-4, 4, realSun.elevationDeg);

    skyExpUniform.exposure.value = skyExposure;
    skyExpUniform.dayFactor.value = dayFactor;
    skyExpUniform.goldenFactor.value = goldenFactor;
    skyExpUniform.nightFactor.value = state.nightFactor;

    envSkyExpUniform.exposure.value = Math.min(1.0, skyExposure * 1.65);
    envSkyExpUniform.dayFactor.value = dayFactor;
    envSkyExpUniform.goldenFactor.value = goldenFactor;
    envSkyExpUniform.nightFactor.value = state.nightFactor;

    for (const s of [sky, envSky]) {
      const u = s.material.uniforms;
      u.turbidity.value = turbidity;
      u.rayleigh.value = rayleigh;
      u.mieCoefficient.value = mieCoefficient;
      u.mieDirectionalG.value = mieDirectionalG;
      if (u.cloudCoverage) u.cloudCoverage.value = cloudCoverage;
      if (u.cloudDensity) u.cloudDensity.value = cloudDensity;
      // 450,000 matches Sky.js's internal vSunfade denominator
      (u.sunPosition.value as THREE.Vector3).copy(tmpSkySun).multiplyScalar(450000);
    }

    if (Math.abs(hours - lastEnvHours) > 0.25) {
      environmentDirty = true;
    }
    lastTimeHours = hours;
  }

  function updateShadow(camera: THREE.Camera) {
    // Re-apply elevation-aware fog scaling if engine.ts reset fog.density to
    // raw settings.fogDensity (e.g. after applyTime() or fog slider change).
    if (scene.fog instanceof THREE.FogExp2) {
      if (Math.abs(scene.fog.density - lastWrittenFog) > 1e-9) {
        userFogBase = scene.fog.density;
        lastWrittenFog = userFogBase * currentFogScale;
        scene.fog.density = lastWrittenFog;
      }
    }

    // target ahead of the camera
    camera.getWorldDirection(sunAltitude);
    const targetX = camera.position.x + sunAltitude.x * 120;
    const targetZ = camera.position.z + sunAltitude.z * 120;
    // texel snapping in light space to stop shimmer
    const mapSize = sun.shadow.mapSize.x;
    const worldUnitsPerTexel = (LOOK_PRESETS.shadow.boxHalfM * 2) / mapSize;
    const dir = state.sunDir;
    // light-space axes
    const up = Math.abs(dir.y) > 0.99 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0);
    const right = new THREE.Vector3().crossVectors(up, dir).normalize();
    const trueUp = new THREE.Vector3().crossVectors(dir, right).normalize();
    const rx =
      Math.round((right.x * targetX + right.y * camera.position.y + right.z * targetZ) / worldUnitsPerTexel) *
      worldUnitsPerTexel;
    const ry =
      Math.round((trueUp.x * targetX + trueUp.y * camera.position.y + trueUp.z * targetZ) / worldUnitsPerTexel) *
      worldUnitsPerTexel;
    // snap in light plane
    const snappedX = right.x * rx + trueUp.x * ry;
    const snappedY = right.y * rx + trueUp.y * ry;
    const snappedZ = right.z * rx + trueUp.z * ry;
    sunTarget.position.set(snappedX, snappedY, snappedZ);
    sun.position.set(
      snappedX + dir.x * 600,
      snappedY + dir.y * 600,
      snappedZ + dir.z * 600,
    );
    sun.shadow.camera.updateProjectionMatrix();
    // keep the star dome centered on the camera
    stars.position.set(camera.position.x, 0, camera.position.z);
  }

  function updateEnvironment(renderer: THREE.WebGLRenderer, targetScene: THREE.Scene) {
    if (!environmentDirty) return;
    environmentDirty = false;
    lastEnvHours = lastTimeHours;
    const pmrem = new THREE.PMREMGenerator(renderer);
    const rt = pmrem.fromScene(envScene, 0.04);
    if (envRT) envRT.dispose();
    envRT = rt;
    targetScene.environment = rt.texture;
    targetScene.environmentIntensity = LOOK_PRESETS.envIntensity;
    pmrem.dispose();
  }

  function setShadowMapSize(size: number) {
    sun.shadow.mapSize.set(size, size);
    if (sun.shadow.map) {
      sun.shadow.map.dispose();
      sun.shadow.map = null;
    }
  }

  function setShadowsEnabled(on: boolean) {
    sun.castShadow = on;
  }

  function dispose() {
    starGeo.dispose();
    starMat.dispose();
    sky.geometry.dispose();
    sky.material.dispose();
    envSky.geometry.dispose();
    envSky.material.dispose();
    if (envRT) envRT.dispose();
    scene.remove(group);
    scene.remove(sunTarget);
    envRT = null;
  }

  // set initial fog
  scene.fog = new THREE.FogExp2(0xdca078, LOOK_PRESETS.fogDensity);

  const system: SkySystem = {
    group,
    sun,
    hemi,
    state,
    get environmentDirty() {
      return environmentDirty;
    },
    setTimeOfDay,
    updateShadow,
    updateEnvironment,
    setShadowMapSize,
    setShadowsEnabled,
    dispose,
  };

  setTimeOfDay(17.5); // golden hour default
  return system;
}
