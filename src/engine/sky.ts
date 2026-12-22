/**
 * sky.ts — Celestial & Atmospheric System (Part 2 W33: Sky, Sun, Moon & Stars).
 *
 * Implements:
 *  1. Real Jaipur-latitude (26.9408°N, 75.8193°E) solar path with Spencer/NOAA
 *     declination & Equation of Time (analemma) via celestial.ts.
 *  2. Elevation-driven Rajasthan sky scattering (dawn / day / golden hour /
 *     dusk / blue hour / night) + analytical horizon fog coupling + golden-hour
 *     rim-lit Aravalli dust glow.
 *  3. Real 29.53-day synodic lunar cycle with procedural maria + Lommel-Seeliger
 *     phase-terminator Moon mesh, dim blue-grey moonlight (never a second sun),
 *     and subtle moon shadows.
 *  4. Real J2000 instanced-point starfield (~6,340 points, zero textures, 1 draw
 *     call) rotated by Jaipur Local Sidereal Time (Orion, Ursa Major, Cassiopeia,
 *     Polaris at 26.94°N, Sirius, etc.) + Galactic-plane Milky Way band +
 *     Walled-City -> Aravalli wilderness light-pollution gradient.
 *  5. Animated clouds (Three.js Sky FBM cloud deck) obeying sun, moon, and city
 *     light-pollution underglow.
 *  6. Atmosphere modes: "clear" (default Jaipur winter-spring), "kite_festival"
 *     (crisp clear-blue January Makar Sankranti sky), and "monsoon" (brooding
 *     monsoon-grey overcast).
 */

import * as THREE from "three";
import { Sky } from "three/addons/objects/Sky.js";
import { cloudNoise } from "./cloudNoise";
import type { QualityTier } from "./types";
import {
  buildStarfieldBuffers,
  computeCelestialMatrix,
  computeJaipurMoon,
  computeJaipurSun,
  computeLightPollution,
  DEFAULT_DAY_OF_YEAR,
  DEFAULT_LUNAR_PHASE,
  getGalacticBasis,
  type AtmosphereMode,
  type LightPollutionSample,
  type LunarPosition,
  type SolarPosition,
} from "./celestial";

export type { AtmosphereMode, LightPollutionSample, LunarPosition, SolarPosition };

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

/** Tuned look-dev anchors (SPEC-ENGINE §4 + W12/W33 Rajasthan atmosphere). */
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
      sunColor: 0xffb47d,
      sunI: 1.65,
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
      mieCoefficient: 0.0036,
      mieDirectionalG: 0.82,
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
      cloudCoverage: 0.2,
      cloudDensity: 0.24,
    },
    {
      t: 17.5,
      sunColor: 0xffc07a,
      sunI: 3.05,
      hemiSky: 0xffd4a3,
      hemiGround: 0x3b2a1e,
      hemiI: 0.62,
      fogColor: 0xdba076,
      exposure: 1.05,
      bloom: 0.22,
      windowsI: 0.45,
      lightsI: 0.4,
      turbidity: 4.3,
      rayleigh: 2.35,
      mieCoefficient: 0.0034,
      mieDirectionalG: 0.84,
      skyExposure: 0.23,
      cloudCoverage: 0.26,
      cloudDensity: 0.28,
    },
    {
      t: 19.8,
      sunColor: 0xff8d4d,
      sunI: 1.7,
      hemiSky: 0xd4967c,
      hemiGround: 0x2c1f1a,
      hemiI: 0.44,
      fogColor: 0x8f5f4e,
      exposure: 0.95,
      bloom: 0.38,
      windowsI: 1.4,
      lightsI: 2.6,
      turbidity: 5.0,
      rayleigh: 2.5,
      mieCoefficient: 0.0038,
      mieDirectionalG: 0.83,
      skyExposure: 0.46,
      cloudCoverage: 0.22,
      cloudDensity: 0.24,
    },
    {
      t: 22.0,
      sunColor: 0x88a0c2,
      sunI: 0.32,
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
      cloudCoverage: 0.12,
      cloudDensity: 0.16,
    },
  ],
  sun: { maxElevDeg: 58, moonElevDeg: 35, sunriseH: 6, sunsetH: 18.75 },
  shadow: { boxHalfM: 140, farM: 1180, bias: -0.00022, normalBias: 0.036 },
  bloom: { radius: 0.52, threshold: 1.45 },
  gtao: { radius: 1.12, distanceExponent: 1.85, thickness: 1.15, blendIntensity: 0.78 },
  envIntensity: 0.85,
  fogDensity: 0.000175,
};

export interface SkyState {
  /** Active directional light vector (sun by day, moon by night) */
  sunDir: THREE.Vector3;
  /** True solar vector (goes below horizon at night) */
  realSunDir: THREE.Vector3;
  /** True lunar vector */
  moonDir: THREE.Vector3;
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
  /** Real solar elevation in degrees at Jaipur (26.94°N) */
  sunElevationDeg: number;
  sunAzimuthDeg: number;
  /** Lunar phase [0, 1) and illumination [0, 1] */
  lunarPhase: number;
  moonIllumination: number;
  moonElevationDeg: number;
  moonAzimuthDeg: number;
  /** 0..1 effective moonlight strength (phase * altitude * clear sky) */
  moonLightFactor: number;
  /** Current day of year (1..365) */
  dayOfYear: number;
  /** Active atmosphere mode */
  atmosphereMode: AtmosphereMode;
  /** 0..1 overcast attenuation for monsoon */
  overcast: number;
  /** Current observer light-pollution level (0 = Aravalli dark sky, 1 = Walled City) */
  lightPollution: number;
  limitingMag: number;
}

export interface SkySystem {
  group: THREE.Group;
  sun: THREE.DirectionalLight;
  /** Near contact-shadow cascade (cm-scale texels at player range on low/high/ultra) */
  sunNear: THREE.DirectionalLight;
  hemi: THREE.HemisphereLight;
  state: SkyState;
  /** true when PMREM needs a refresh; engine calls maybeUpdateEnvironment() */
  environmentDirty: boolean;
  setTimeOfDay: (hours: number) => void;
  setDayOfYear: (doy: number) => void;
  setLunarPhase: (phase: number) => void;
  setAtmosphereMode: (mode: AtmosphereMode) => void;
  /** Per-frame update: animates clouds, twinkling stars, observer light-pollution, & moon/star centering */
  update: (dt: number, camera: THREE.Camera) => void;
  updateShadow: (camera: THREE.Camera) => void;
  updateEnvironment: (renderer: THREE.WebGLRenderer, scene: THREE.Scene) => void;
  setShadowMapSize: (size: number, halfM?: number) => void;
  setShadowsEnabled: (on: boolean) => void;
  setNearCascadeEnabled: (on: boolean) => void;
  setKeyRadiance: (totalIntensity: number) => void;
  setCloudQuality: (tier: QualityTier) => void;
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
 * Rajasthan has real morning/evening low-angle dust haze (~1.05x near 0-12 deg),
 * clearing smoothly through mid-morning (~0.56x at 30 deg) to crisp midday air
 * (~0.45x at 58-85 deg) so midday never reads as white milk soup.
 */
export function fogDensityMultiplier(elevationDeg: number): number {
  if (elevationDeg <= 0) {
    return lerp(0.76, 0.91, smoothstep(-10, 0, elevationDeg));
  }
  if (elevationDeg <= 14) {
    return 0.91;
  }
  if (elevationDeg <= 34) {
    return lerp(0.91, 0.68, smoothstep(14, 34, elevationDeg));
  }
  return lerp(0.68, 0.60, smoothstep(34, 60, elevationDeg));
}

/**
 * Analytical Preetham sky evaluator matching three/addons/objects/Sky.js
 * (with uSkyExposure applied and sunPosition scaled to 450,000 m).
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
  const inv =
    1 / (Math.cos(zenithAngle) + 0.15 * Math.pow(93.885 - (zenithAngle * 180) / Math.PI, -1.253));
  const sR = 8.4e3 * inv;
  const sM = 1.25e3 * inv;

  const cosTheta = viewDir.dot(sunDir);
  const rPhase = (3 / (16 * Math.PI)) * (1 + Math.pow(cosTheta * 0.5 + 0.5, 2));
  const g = params.mieDirectionalG;
  const g2 = g * g;
  const mPhase =
    (1 / (4 * Math.PI)) * ((1 - g2) / Math.pow(Math.max(1e-4, 1 - 2 * g * cosTheta + g2), 1.5));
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
 */
function sampleHorizonFogColor(
  _sunDir: THREE.Vector3,
  elevationDeg: number,
  _params: SkySampleParams,
  nightFogHex: number,
  lightPollution: number,
  atmosphereMode: AtmosphereMode,
  out: THREE.Color,
): THREE.Color {
  // Match the Ozone-aware sky dome horizon band smoothly across every hour & weather mode
  const kDay = smoothstep(6.0, 26.0, elevationDeg);
  const kSunsetToGolden = smoothstep(-1.5, 7.5, elevationDeg);
  const kBlueToSunset = smoothstep(-9.5, -1.5, elevationDeg);

  const cBlue = new THREE.Color().setRGB(0.065, 0.055, 0.092, THREE.LinearSRGBColorSpace);
  const cSunset = new THREE.Color().setRGB(0.46, 0.21, 0.19, THREE.LinearSRGBColorSpace);
  const cGolden = new THREE.Color().setRGB(0.76, 0.48, 0.34, THREE.LinearSRGBColorSpace);
  const cDay =
    atmosphereMode === "kite_festival"
      ? new THREE.Color().setRGB(0.36, 0.56, 0.80, THREE.LinearSRGBColorSpace)
      : new THREE.Color().setRGB(0.46, 0.62, 0.80, THREE.LinearSRGBColorSpace);

  out.copy(cBlue).lerp(cSunset, kBlueToSunset).lerp(cGolden, kSunsetToGolden).lerp(cDay, kDay);

  if (atmosphereMode === "monsoon") {
    const dayWeight = smoothstep(-6, 10, elevationDeg);
    const monsoonDay = new THREE.Color().setRGB(0.31, 0.37, 0.42, THREE.LinearSRGBColorSpace);
    const monsoonNight = new THREE.Color().setRGB(0.008, 0.011, 0.019, THREE.LinearSRGBColorSpace);
    out.lerp(monsoonNight.lerp(monsoonDay, dayWeight), 0.84);
  }

  // Soft-compress horizon HDR into a fog-friendly albedo range so distant
  // terrain fades into the sky horizon without washing out into pure white.
  const compress = (v: number) => v / (1 + v * 0.55);
  out.setRGB(compress(out.r), compress(out.g), compress(out.b), THREE.LinearSRGBColorSpace);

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
    const warmHorizon = new THREE.Color(0xe9beaa);
    out.lerp(warmHorizon, lowSunWeight * 0.40);
  }

  // Smooth blend into deep midnight-indigo + whisper of warm Jaipur city haze
  const nightBlend = 1 - smoothstep(-6, 3, elevationDeg);
  if (nightBlend > 0.001) {
    const nightCol = new THREE.Color(0x253555);
    out.lerp(nightCol, nightBlend);
    const cityGlow = new THREE.Color().setRGB(0.058, 0.042, 0.066, THREE.LinearSRGBColorSpace);
    out.lerp(cityGlow, nightBlend * (0.08 + 0.42 * lightPollution));
  }
  return out;
}

/**
 * Evaluate physical atmosphere parameters as a smooth function of REAL solar
 * elevation (deg) + active atmosphere mode. Works consistently across all
 * seasons (winter solstice, kite festival, spring, summer monsoon).
 */
interface ElevationAtmosphere {
  sunColor: THREE.Color;
  hemiSky: THREE.Color;
  hemiGround: THREE.Color;
  turbidity: number;
  rayleigh: number;
  mieCoefficient: number;
  mieDirectionalG: number;
  skyExposure: number;
  cloudCoverage: number;
  cloudDensity: number;
  cloudElevation: number;
  goldenDust: number;
  overcast: number;
  fogScale: number;
  sunScale: number;
}

// P6W1 Theme-Bible Rajasthan Palette: warm directional key + cool sky fill + grounded terracotta bounce
const _cNight = new THREE.Color(0x7e98bf);
const _cDusk = new THREE.Color(0xff7e3f);
const _cGolden = new THREE.Color(0xffa652);
const _cMorning = new THREE.Color(0xfff0d6);
const _cNoon = new THREE.Color(0xfff8ec);

const _hNightSky = new THREE.Color(0x1b2848);
const _hBlueHrSky = new THREE.Color(0x455c92);
const _hGoldenSky = new THREE.Color(0x749ad6);
const _hDaySky = new THREE.Color(0x86b2e8);

const _hNightGnd = new THREE.Color(0x0f1018);
const _hGoldenGnd = new THREE.Color(0x764f36);
const _hDayGnd = new THREE.Color(0x7c6652);

function evaluateAtmosphere(
  elevationDeg: number,
  mode: AtmosphereMode,
  out: ElevationAtmosphere,
): ElevationAtmosphere {
  // Smooth solar elevation bands:
  //   <= -12°: deep astronomical night
  //   -12°..-2°: nautical/civil twilight (blue hour)
  //   -2°..14°: dawn / golden hour
  //   14°..35°: morning / late afternoon
  //   35°..87°: high midday sun
  const kTwilight = smoothstep(-11, -1.5, elevationDeg);
  const kHorizon = smoothstep(-2.5, 4.0, elevationDeg);
  const kGoldenToDay = smoothstep(7.0, 26.0, elevationDeg);
  const kHighDay = smoothstep(26.0, 58.0, elevationDeg);

  // Sun color progression
  out.sunColor.copy(_cNight);
  out.sunColor.lerp(_cDusk, kTwilight);
  out.sunColor.lerp(_cGolden, kHorizon);
  out.sunColor.lerp(_cMorning, kGoldenToDay);
  out.sunColor.lerp(_cNoon, kHighDay);

  // Hemi sky & ground
  out.hemiSky.copy(_hNightSky);
  out.hemiSky.lerp(_hBlueHrSky, kTwilight * (1 - kHorizon * 0.6));
  out.hemiSky.lerp(_hGoldenSky, kHorizon * (1 - kGoldenToDay));
  out.hemiSky.lerp(_hDaySky, kGoldenToDay);

  out.hemiGround.copy(_hNightGnd);
  out.hemiGround.lerp(_hGoldenGnd, kHorizon);
  out.hemiGround.lerp(_hDayGnd, kGoldenToDay);

  // Scattering parameters (Preetham Sky.js calibrated)
  let turbidity = lerp(1.5, 4.9, kTwilight);
  turbidity = lerp(turbidity, 4.3, kHorizon);
  turbidity = lerp(turbidity, 2.2, kGoldenToDay);
  turbidity = lerp(turbidity, 1.55, kHighDay);

  let rayleigh = lerp(0.14, 2.55, kTwilight);
  rayleigh = lerp(rayleigh, 2.38, kHorizon);
  rayleigh = lerp(rayleigh, 2.0, kGoldenToDay);
  rayleigh = lerp(rayleigh, 1.88, kHighDay);

  let mieCoefficient = lerp(0.001, 0.0038, kTwilight);
  mieCoefficient = lerp(mieCoefficient, 0.0035, kHorizon);
  mieCoefficient = lerp(mieCoefficient, 0.0018, kGoldenToDay);
  mieCoefficient = lerp(mieCoefficient, 0.00125, kHighDay);

  let mieDirectionalG = lerp(0.78, 0.85, kHorizon * (1 - kGoldenToDay));
  mieDirectionalG = lerp(mieDirectionalG, 0.77, kGoldenToDay);

  let skyExposure = lerp(0.88, 0.44, kTwilight);
  skyExposure = lerp(skyExposure, 0.25, kHorizon);
  skyExposure = lerp(skyExposure, 0.16, kGoldenToDay);
  skyExposure = lerp(skyExposure, 0.128, kHighDay);

  let cloudCoverage = lerp(0.28, 0.44, kTwilight);
  cloudCoverage = lerp(cloudCoverage, 0.35, kHorizon);
  cloudCoverage = lerp(cloudCoverage, 0.31, kHighDay);

  let cloudDensity = lerp(0.45, 0.72, kHorizon);
  cloudDensity = lerp(cloudDensity, 0.65, kHighDay);
  let cloudElevation = 0.50;

  // Golden-hour Aravalli rim-lit dust band peaks between 1° and 13°
  let goldenDust = 0.74 * smoothstep(-2.5, 4.5, elevationDeg) * (1 - smoothstep(11.0, 24.0, elevationDeg));
  let overcast = 0.0;
  let fogScale = fogDensityMultiplier(elevationDeg);
  let sunScale = 1.0;

  // Atmosphere mode overrides
  if (mode === "kite_festival") {
    // Makar Sankranti (Jan 14): ultra-crisp deep cerulean-blue Rajasthan winter sky
    turbidity *= 0.52;
    rayleigh *= 1.32;
    mieCoefficient *= 0.48;
    skyExposure *= 0.90;
    cloudCoverage = lerp(0.08, 0.16, kHorizon);
    cloudDensity = 0.34;
    cloudElevation = 0.32; // sparse crisp high cirrus wisps
    goldenDust *= 0.60;
    fogScale *= 0.56;
    sunScale = 1.08;
    out.hemiSky.lerp(new THREE.Color(0x529ce6), 0.28 * kGoldenToDay);
  } else if (mode === "monsoon") {
    // Jaipur July/August Monsoon: towering brooding cumulonimbus storm deck & humid mist
    turbidity = Math.max(turbidity, 6.5);
    rayleigh = lerp(0.16, 1.0, kHorizon);
    mieCoefficient = 0.0055;
    mieDirectionalG = 0.60;
    skyExposure = lerp(0.70, 0.20, kHorizon);
    cloudCoverage = 0.74;
    cloudDensity = 1.48;
    cloudElevation = 0.76; // low heavy rain-laden cumulonimbus
    goldenDust = 0.06 * goldenDust;
    overcast = 0.86;
    fogScale *= 1.75;
    sunScale = 0.44;
    out.sunColor.lerp(new THREE.Color(0xb8c6d2), 0.58 * kHorizon);
    out.hemiSky.lerp(new THREE.Color(0x607080), 0.68 * kHorizon);
    out.hemiGround.lerp(new THREE.Color(0x262c33), 0.48 * kHorizon);
  }

  out.turbidity = turbidity;
  out.rayleigh = rayleigh;
  out.mieCoefficient = mieCoefficient;
  out.mieDirectionalG = mieDirectionalG;
  out.skyExposure = skyExposure;
  out.cloudCoverage = cloudCoverage;
  out.cloudDensity = cloudDensity;
  out.cloudElevation = cloudElevation;
  out.goldenDust = goldenDust;
  out.overcast = overcast;
  out.fogScale = fogScale;
  out.sunScale = sunScale;
  return out;
}

/**
 * Instrumentation helper: evaluates sky-dome colors (zenith, 25 deg, horizon)
 * and coupled fog color + density at specified sun elevations.
 */
export function dumpSkyAtmosphereTable(
  elevationsDeg: number[] = [-10, 0, 5, 15, 30, 60, 80],
  mode: AtmosphereMode = "clear",
): SkyAtmosphereRow[] {
  const aces = (x: number) => {
    const a = 2.51,
      b = 0.03,
      c = 2.43,
      d = 0.59,
      e = 0.14;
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

  const rows: SkyAtmosphereRow[] = [];
  const sun = new THREE.Vector3();
  const view = new THREE.Vector3();
  const col = new THREE.Color();
  const fog = new THREE.Color();
  const atm: ElevationAtmosphere = {
    sunColor: new THREE.Color(),
    hemiSky: new THREE.Color(),
    hemiGround: new THREE.Color(),
    turbidity: 2,
    rayleigh: 2,
    mieCoefficient: 0.002,
    mieDirectionalG: 0.8,
    skyExposure: 0.2,
    cloudCoverage: 0.2,
    cloudDensity: 0.2,
    cloudElevation: 0.5,
    goldenDust: 0,
    overcast: 0,
    fogScale: 1,
    sunScale: 1,
  };

  for (const el of elevationsDeg) {
    const rad = (el * Math.PI) / 180;
    sun.set(Math.cos(rad), Math.sin(rad), 0).normalize();
    evaluateAtmosphere(el, mode, atm);
    const exposure = el <= -4 ? 0.7 : el <= 12 ? 1.02 : 1.1;
    const params: SkySampleParams = {
      turbidity: atm.turbidity,
      rayleigh: atm.rayleigh,
      mieCoefficient: atm.mieCoefficient,
      mieDirectionalG: atm.mieDirectionalG,
      skyExposure: atm.skyExposure,
    };

    view.set(0, 1, 0);
    const zenithHex = toDisplayHex(sampleSkyDomeLinear(sun, view, params, col), exposure);

    const r25 = (25 * Math.PI) / 180;
    view.set(0, Math.sin(r25), Math.cos(r25));
    const sky25DegHex = toDisplayHex(sampleSkyDomeLinear(sun, view, params, col), exposure);

    const r4 = (4.5 * Math.PI) / 180;
    view.set(0, Math.sin(r4), Math.cos(r4));
    const horizonHex = toDisplayHex(sampleSkyDomeLinear(sun, view, params, col), exposure);

    sampleHorizonFogColor(sun, el, params, 0x0f162c, 0.5, mode, fog);
    const fogHex = toDisplayHex(fog, exposure);

    rows.push({
      elevationDeg: el,
      turbidity: Number(params.turbidity.toFixed(2)),
      rayleigh: Number(params.rayleigh.toFixed(2)),
      mieCoefficient: Number(params.mieCoefficient.toFixed(5)),
      skyExposure: Number(params.skyExposure.toFixed(3)),
      fogDensityScale: Number(atm.fogScale.toFixed(3)),
      fogDensityEffective: Number((LOOK_PRESETS.fogDensity * atm.fogScale).toFixed(6)),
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
  const night = anchors[anchors.length - 1];
  const dawn = anchors[0];
  const span = 24 - night.t + dawn.t;
  const off = h >= night.t ? h - night.t : h + (24 - night.t);
  return { a: night, b: dawn, t: off / span };
}

/**
 * REAL Jaipur sun direction (26.9408°N, 75.8193°E, analemma) for sky dome & PMREM.
 */
export function skySunDirection(
  hours: number,
  out: THREE.Vector3,
  dayOfYear: number = DEFAULT_DAY_OF_YEAR,
): { elevationDeg: number; azimuthDeg: number } {
  const s = computeJaipurSun(hours, dayOfYear, out);
  return { elevationDeg: s.elevationDeg, azimuthDeg: s.azimuthDeg };
}

/* ========================================================================== *
 *  GTA-6 TIER SKY DOME SHADER:                                               *
 *   - Ozone-aware multi-scattering atmosphere (zero Preetham green-shift)    *
 *   - Crisp limb-darkened solar disc + dual-lobe Mie aureole + Belt of Venus *
 *   - 3D Volumetric Ray-Marched Cumulus (Perlin-Worley + Beer-Lambert +      *
 *     Powder-Sugar + HG silver-gold lining) + High-Altitude Cirrus Wisps     *
 *   - Domain-warped organic Milky Way + Great Rift + Airglow + Meteors       *
 *   - Seamless horizon-to-fog coupling (uHorizonFogColor)                    *
 * ========================================================================== */

interface SkyUniformBag {
  uSkyExposure: { value: number };
  uNightFactor: { value: number };
  uSunElevDeg: { value: number };
  uMoonDirection: { value: THREE.Vector3 };
  uMoonIllum: { value: number };
  uLightPollution: { value: number };
  uCityGlowDir: { value: THREE.Vector2 };
  uHorizonGlowStrength: { value: number };
  uGoldenDust: { value: number };
  uOvercast: { value: number };
  uKiteMode: { value: number };
  uHorizonFogColor: { value: THREE.Color };
  uCelestialInv: { value: THREE.Matrix3 };
  uGalCenter: { value: THREE.Vector3 };
  uGalEast: { value: THREE.Vector3 };
  uGalNorth: { value: THREE.Vector3 };
}

function patchSkyDomeShader(skyMesh: Sky, isVisualDome: boolean): SkyUniformBag {
  const { galCenter, galEast, galNorth } = getGalacticBasis();
  const bag: SkyUniformBag = {
    uSkyExposure: { value: 1.0 },
    uNightFactor: { value: 0.0 },
    uSunElevDeg: { value: 10.0 },
    uMoonDirection: { value: new THREE.Vector3(0, 0.5, 0.866) },
    uMoonIllum: { value: 0.8 },
    uLightPollution: { value: 0.5 },
    uCityGlowDir: { value: new THREE.Vector2(0, 1) },
    uHorizonGlowStrength: { value: 0.6 },
    uGoldenDust: { value: 0.0 },
    uOvercast: { value: 0.0 },
    uKiteMode: { value: 0.0 },
    uHorizonFogColor: { value: new THREE.Color(0xdba076) },
    uCelestialInv: { value: new THREE.Matrix3() },
    uGalCenter: { value: galCenter },
    uGalEast: { value: galEast },
    uGalNorth: { value: galNorth },
  };

  const mat = skyMesh.material as THREE.ShaderMaterial;
  Object.assign(mat.uniforms, bag);

  mat.fragmentShader = /* glsl */ `
    varying vec3 vWorldPosition;
    varying vec3 vSunDirection;

    uniform float showSunDisc;
    uniform float cloudCoverage;
    uniform float cloudDensity;
    uniform float cloudElevation;
    uniform highp sampler2D uWeather;
    uniform int uCloudSteps;
    uniform float time;

    uniform float uSkyExposure;
    uniform float uNightFactor;
    uniform float uSunElevDeg;
    uniform vec3 uMoonDirection;
    uniform float uMoonIllum;
    uniform float uLightPollution;
    uniform vec2 uCityGlowDir;
    uniform float uHorizonGlowStrength;
    uniform float uGoldenDust;
    uniform float uOvercast;
    uniform float uKiteMode;
    uniform vec3 uHorizonFogColor;
    uniform mat3 uCelestialInv;
    uniform vec3 uGalCenter;
    uniform vec3 uGalEast;
    uniform vec3 uGalNorth;

    const float PI = 3.14159265359;

    /* ---------------- Fast Procedural Noise & Worley-FBM ---------------- */

    float hash12( vec2 p ) {
      vec3 p3 = fract( vec3( p.xyx ) * 0.1031 );
      p3 += dot( p3, p3.yzx + 33.33 );
      return fract( ( p3.x + p3.y ) * p3.z );
    }

    vec2 hash22( vec2 p ) {
      vec3 p3 = fract( vec3( p.xyx ) * vec3( 0.1031, 0.1030, 0.0973 ) );
      p3 += dot( p3, p3.yzx + 33.33 );
      return fract( ( p3.xx + p3.yz ) * p3.zy );
    }

    float vnoise( vec2 p ) {
      vec2 i = floor( p );
      vec2 f = fract( p );
      vec2 u = f * f * ( 3.0 - 2.0 * f );
      float a = hash12( i );
      float b = hash12( i + vec2( 1.0, 0.0 ) );
      float c = hash12( i + vec2( 0.0, 1.0 ) );
      float d = hash12( i + vec2( 1.0, 1.0 ) );
      return mix( mix( a, b, u.x ), mix( c, d, u.x ), u.y );
    }

    const mat2 ROT = mat2( 0.80, 0.60, -0.60, 0.80 );

    float fbm4( vec2 p ) {
      float v = 0.0;
      float a = 0.5;
      for ( int i = 0; i < 4; i++ ) {
        v += a * vnoise( p );
        p = ROT * p * 2.04 + vec2( 17.3, 9.2 );
        a *= 0.5;
      }
      return v;
    }

    float fbm5( vec2 p ) {
      float v = 0.0;
      float a = 0.5;
      for ( int i = 0; i < 5; i++ ) {
        v += a * vnoise( p );
        p = ROT * p * 2.02 + vec2( 13.7, 29.1 );
        a *= 0.5;
      }
      return v;
    }

    float hgPhase( float cosTheta, float g ) {
      float g2 = g * g;
      return ( 1.0 - g2 ) / ( 4.0 * PI * pow( max( 0.001, 1.0 + g2 - 2.0 * g * cosTheta ), 1.5 ) );
    }

    /* ---------------- 3D Volumetric Cumulus Density Field ---------------- */

    // Height fraction h in [0, 1] inside the cloud slab (1.7 km -> 3.4 km)
    // One 30.72 km weather tile. Vary the erosion domain with height so
    // the cap and base are related, but are not parallel copies. Select
    // the footprint from the spacing along the ray, even inside a branch.
    float sampleCumulusDensity(vec2 xz, float h, float lod, float cover) {
      vec2 p = xz / 30720. + vec2(.14,.66) + time*vec2(.00057,.00019);
      vec4 body=textureLod(uWeather,p+vec2(.013,-.003)*h,lod);
      vec2 shear=vec2(.08,-.04)*h+vec2(.046,-.029)*body.a;
      vec4 edge=textureLod(uWeather,p*3.4+shear,lod+1.16);
      float shape=.76*body.x+.24*body.y+.14*(edge.z-.5)+.09*(edge.y-.5);
      float depth=shape-(.68-.42*cover);
      float base=smoothstep(.015,.16,h+.09*(body.z-.5));
      float top=clamp(.22+2.85*depth,.14,1.);
      float profile=1.-smoothstep(.58*top,top,h);
      return base*profile*smoothstep(-.024,.19,depth);
    }

    /* ---------------- Ozone-Aware Physical Sky Gradient ---------------- */

    vec3 computeAtmosphereSky( vec3 dir, vec3 sunDir, float sunElDeg ) {
      float upY = max( 0.0, dir.y );
      float cosTheta = dot( dir, sunDir );
      float sunForward = clamp( cosTheta * 0.5 + 0.5, 0.0, 1.0 );

      // Smooth solar-elevation phase weights (physically anchored to Jaeger/Jaipur sun angles)
      float kDay = smoothstep( 6.0, 26.0, sunElDeg );
      float kGolden = smoothstep( -3.0, 4.5, sunElDeg ) * ( 1.0 - smoothstep( 10.0, 24.0, sunElDeg ) );
      float kSunset = smoothstep( -6.5, -0.5, sunElDeg ) * ( 1.0 - smoothstep( 2.0, 10.5, sunElDeg ) );
      float kBlueHr = smoothstep( -13.0, -5.5, sunElDeg ) * ( 1.0 - smoothstep( -3.5, 2.0, sunElDeg ) );
      float kHighDay = smoothstep( 24.0, 56.0, sunElDeg );

      // 1. ZENITH COLOR (Ozone Chappuis absorption keeps zenith deep cobalt/indigo — never olive!)
      vec3 zenithDay = mix( vec3( 0.085, 0.255, 0.66 ), vec3( 0.055, 0.195, 0.62 ), kHighDay );
      // Kite festival: deeper jewel-like Makar Sankranti sapphire zenith
      zenithDay = mix( zenithDay, vec3( 0.038, 0.165, 0.64 ), uKiteMode * 0.65 );
      vec3 zenithGolden = vec3( 0.055, 0.135, 0.36 );
      vec3 zenithSunset = vec3( 0.024, 0.046, 0.145 );
      vec3 zenithBlueHr = vec3( 0.008, 0.018, 0.062 );

      vec3 zenithCol = mix( zenithBlueHr, zenithSunset, smoothstep( -9.5, -1.5, sunElDeg ) );
      zenithCol = mix( zenithCol, zenithGolden, smoothstep( -1.5, 7.5, sunElDeg ) );
      zenithCol = mix( zenithCol, zenithDay, kDay );

      // 2. MID-SKY OZONE TRANSITION BAND (12°..38° — lavender/rose at sunset, silky sky-blue by day)
      vec3 midDay = mix( vec3( 0.22, 0.45, 0.80 ), vec3( 0.18, 0.41, 0.78 ), uKiteMode );
      vec3 midGolden = mix( vec3( 0.30, 0.28, 0.42 ), vec3( 0.64, 0.38, 0.28 ), pow( sunForward, 2.0 ) );
      vec3 midSunset = mix( vec3( 0.14, 0.09, 0.24 ), vec3( 0.48, 0.18, 0.22 ), pow( sunForward, 1.8 ) );
      vec3 midBlueHr = mix( vec3( 0.025, 0.038, 0.095 ), vec3( 0.14, 0.068, 0.115 ), pow( sunForward, 2.2 ) );

      vec3 midCol = mix( midBlueHr, midSunset, smoothstep( -9.5, -1.5, sunElDeg ) );
      midCol = mix( midCol, midGolden, smoothstep( -1.5, 7.5, sunElDeg ) );
      midCol = mix( midCol, midDay, kDay );

      // 3. HORIZON SCATTER COLOR (Sunward molten gold/coral vs antisolar Belt of Venus)
      vec3 horizDay = mix( vec3( 0.46, 0.63, 0.82 ), vec3( 0.36, 0.57, 0.82 ), uKiteMode );
      // Subtle warm desert dust tint near sunward horizon even during morning/afternoon
      horizDay += vec3( 0.10, 0.06, 0.01 ) * pow( sunForward, 3.0 ) * ( 1.0 - uKiteMode * 0.65 );

      vec3 horizGoldenAnti = vec3( 0.56, 0.42, 0.44 ); // warm rose-sand antisolar haze
      vec3 horizGoldenSun  = vec3( 1.11, 0.635, 0.33 ); // glowing Rajasthan golden-apricot
      vec3 horizGolden = mix( horizGoldenAnti, horizGoldenSun, pow( sunForward, 1.65 ) );

      vec3 horizSunsetAnti = vec3( 0.22, 0.14, 0.24 ); // Belt of Venus rose-violet
      vec3 horizSunsetSun  = vec3( 1.38, 0.36, 0.11 ); // blazing vermilion-amber sunset
      vec3 horizSunset = mix( horizSunsetAnti, horizSunsetSun, pow( sunForward, 2.0 ) );

      vec3 horizBlueHrAnti = vec3( 0.022, 0.032, 0.070 );
      vec3 horizBlueHrSun  = vec3( 0.32, 0.115, 0.115 ); // glowing rose-copper twilight afterglow
      vec3 horizBlueHr = mix( horizBlueHrAnti, horizBlueHrSun, pow( sunForward, 2.6 ) );

      vec3 horizCol = mix( horizBlueHr, horizSunset, smoothstep( -9.5, -1.5, sunElDeg ) );
      horizCol = mix( horizCol, horizGolden, smoothstep( -1.5, 7.5, sunElDeg ) );
      horizCol = mix( horizCol, horizDay, kDay );

      // Smooth 3-band elevation curve (avoids any banding or muddy RGB midpoint)
      float hToMid = smoothstep( 0.0, 0.34, pow( upY, 0.62 ) );
      float midToZen = smoothstep( 0.18, 0.92, pow( upY, 0.58 ) );
      vec3 skyCol = mix( horizCol, midCol, hToMid );
      skyCol = mix( skyCol, zenithCol, midToZen );

      // Belt of Venus (delicate pink-rose antisolar twilight arch at 4°..18° opposite low sun)
      float antiSun = clamp( -cosTheta * 0.5 + 0.5, 0.0, 1.0 );
      float venusBand = exp( -pow( ( upY - 0.14 ) / 0.11, 2.0 ) ) * pow( antiSun, 2.5 );
      skyCol += vec3( 0.22, 0.095, 0.14 ) * venusBand * ( kSunset + kBlueHr * 0.65 ) * ( 1.0 - uOvercast * 0.85 );

      // Rim-lit Aravalli golden dust glow hugging the horizon around low sun
      if ( uGoldenDust > 0.001 ) {
        float dustBand = exp( -upY * 12.5 );
        float dustCone = pow( sunForward, 3.2 );
        skyCol += vec3( 0.72, 0.31, 0.09 ) * uGoldenDust * dustBand * ( 0.25 + 0.85 * dustCone ) * ( 1.0 - uOvercast * 0.85 );
      }

      // 4. TIGHT PHOTOGRAPHIC SOLAR DISC + DUAL-LOBE MIE CORONA (zero 40%-screen blowout!)
      float sunAbove = smoothstep( -1.6, 0.8, sunElDeg );
      if ( sunAbove > 0.001 ) {
        float clearVis = 1.0 - uOvercast * 0.88;
        // Tight Mie aureole + silky atmospheric corona
        float mieWide = hgPhase( cosTheta, 0.68 ) * 0.11;
        float mieTight = hgPhase( cosTheta, 0.92 ) * 0.055;
        vec3 coronaCol = mix( vec3( 1.35, 0.42, 0.12 ), vec3( 1.25, 0.86, 0.52 ), smoothstep( 0.0, 12.0, sunElDeg ) );
        coronaCol = mix( coronaCol, vec3( 1.05, 0.98, 0.90 ), kDay );
        // Softly cap corona energy so ACES never turns golden hour into a giant white blob
        vec3 corona = coronaCol * ( mieWide * ( 0.42 + 0.55 * kGolden + 0.45 * kSunset ) + mieTight * ( 0.55 + 0.45 * kGolden ) );
        corona = corona / ( 1.0 + corona * 0.62 );
        skyCol += corona * sunAbove * clearVis;

        // Crisp limb-darkened solar disc (~0.56° visual radius)
        if ( showSunDisc > 0.5 ) {
          float sunAng = acos( clamp( cosTheta, -1.0, 1.0 ) );
          float discRadius = mix( 0.0115, 0.0092, kDay );
          float discEdge = 1. - smoothstep( discRadius * 0.72, discRadius * 1.18, sunAng );
          float limbDark = pow( clamp( 1.0 - ( sunAng / max( discRadius, 1e-4 ) ) * 0.65, 0.0, 1.0 ), 0.38 );
          vec3 discCol = mix( vec3( 3.2, 0.95, 0.26 ), vec3( 3.8, 2.55, 1.35 ), smoothstep( 0.0, 10.0, sunElDeg ) );
          discCol = mix( discCol, vec3( 4.2, 4.0, 3.6 ), kDay );
          skyCol += discCol * discEdge * ( 0.55 + 0.45 * limbDark ) * sunAbove * ( 1.0 - uOvercast * 0.96 );
        }
      }

      // 5. MONSOON OVERCAST SKY MOOD (brooding cool slate-silver ambient dome)
      if ( uOvercast > 0.001 ) {
        float dayLuma = dot( skyCol, vec3( 0.2126, 0.7152, 0.0722 ) );
        vec3 monsoonHoriz = mix( vec3( 0.006, 0.009, 0.016 ), vec3( 0.34, 0.40, 0.45 ), 1.0 - uNightFactor );
        vec3 monsoonZen   = mix( vec3( 0.003, 0.005, 0.011 ), vec3( 0.14, 0.18, 0.24 ), 1.0 - uNightFactor );
        vec3 monsoonSky   = mix( monsoonHoriz, monsoonZen, pow( upY, 0.55 ) );
        skyCol = mix( skyCol, mix( vec3( dayLuma ) * 0.45, monsoonSky, 0.82 ), uOvercast * 0.84 );
      }

      return skyCol;
    }

    /* ---------------- Volumetric Cumulus & Cirrus Renderer ---------------- */

    vec4 renderVolumetricClouds( vec3 dir, vec3 sunDir, float sunElDeg, vec3 baseSky ) {
      if ( dir.y < 0.015 ) return vec4( 0.0 );

      float cosSun = dot( dir, sunDir );
      float kDay = smoothstep( 6.0, 24.0, sunElDeg );
      float kGolden = smoothstep( -3.5, 4.0, sunElDeg ) * ( 1.0 - smoothstep( 10.0, 24.0, sunElDeg ) );
      float kSunset = smoothstep( -7.5, -0.5, sunElDeg ) * ( 1.0 - smoothstep( 2.0, 10.0, sunElDeg ) );
      float dayVis = smoothstep( -8.5, 2.5, sunElDeg );

      // Cloud light palette (physically matched to time of day & weather)
      vec3 sunLightCol = mix( vec3( 1.95, 0.52, 0.20 ), vec3( 1.85, 1.05, 0.52 ), smoothstep( -1.0, 9.0, sunElDeg ) );
      sunLightCol = mix( sunLightCol, vec3( 1.38, 1.34, 1.26 ), kDay );
      sunLightCol = mix( sunLightCol, vec3( 0.72, 0.78, 0.84 ), uOvercast * 0.72 );

      vec3 cloudAmbTop = mix( vec3( 0.05, 0.05, 0.11 ), vec3( 0.34, 0.44, 0.62 ), kDay );
      cloudAmbTop = mix( cloudAmbTop, vec3( 0.48, 0.30, 0.36 ), kGolden * 0.55 + kSunset * 0.65 );
      cloudAmbTop = mix( cloudAmbTop, vec3( 0.24, 0.28, 0.34 ), uOvercast * 0.80 );

      vec3 cloudAmbBot = mix( vec3( 0.025, 0.022, 0.048 ), vec3( 0.16, 0.22, 0.32 ), kDay );
      // Dramatic warm plum-violet / rose underbellies at golden hour & sunset
      cloudAmbBot = mix( cloudAmbBot, vec3( 0.20, 0.11, 0.16 ), kGolden * 0.65 + kSunset * 0.75 );
      // Heavy brooding gunmetal-indigo storm bases in monsoon!
      cloudAmbBot = mix( cloudAmbBot, vec3( 0.065, 0.080, 0.108 ), uOvercast * 0.88 );

      // Dual-lobe Henyey-Greenstein phase (bright silver/gold rim + soft back-scatter)
      float phaseFwd = hgPhase( cosSun, 0.76 );
      float phaseBack = hgPhase( cosSun, -0.25 );
      float phase = mix( phaseBack, phaseFwd, 0.78 ) * 2.2 + 0.38;

      // Curved Earth shell ray intersection for Cumulus slab (1.7 km -> 3.4 km)
      float R = 6371000.0;
      float rBot = R + mix( 1750.0, 1250.0, uOvercast );
      float rTop = R + mix( 3450.0, 3900.0, uOvercast );
      float b = R * dir.y;
      float t0 = -b + sqrt( max( 0.0, b * b + rBot * rBot - R * R ) );
      float t1 = -b + sqrt( max( 0.0, b * b + rTop * rTop - R * R ) );

      // Limit distant march to avoid shimmering artifacts near y -> 0
      float maxDist = 42000.0;
      t0 = min( t0, maxDist );
      t1 = min( t1, maxDist );
      float marchLen = max( 0.0, t1 - t0 );

      vec3 accumLight = vec3( 0.0 );
      float transmittance = 1.0;

      // 12-step silky-smooth volumetric ray-march with 4-step sun-shadow optical depth (zero SMAA grain!)
      int steps = uCloudSteps;
      if ( marchLen > 20.0 && cloudCoverage > 0.02 ) {
        float dt = marchLen / float( steps );
        float alongRay = dt * length(dir.xz);
        float mip = clamp(log2(max(1.,alongRay/265.)),0.,3.8);
        // Broad direction-space variation de-correlates low-elevation
        // sample bands. Use the same ray positions in reflections.
        float jitter = .24+.52*textureLod(uWeather,dir.xz*.74,1.).a;
        float effDensity = cloudDensity * mix( 0.95, 1.55, uOvercast );

        for ( int i = 0; i < 16; i++ ) {
          if(i>=steps) break;
          float fi = ( float( i ) + jitter ) / float( steps );
          float t = t0 + fi * marchLen;
          vec3 pos = dir * t;
          float d = sampleCumulusDensity( pos.xz, fi, mip, cloudCoverage );

          if ( d > 0.002 ) {
            // Two sun-direction samples at increasing distances.
            float sunOD = 0.0;
            float sh = max( sunDir.y, 0.02 );
            if( dayVis>.001 ){
              sunOD = sampleCumulusDensity(pos.xz+sunDir.xz*260.,min(fi+sh*.16,1.),mip+.35,cloudCoverage);
              if(steps>7) sunOD+=1.65*sampleCumulusDensity(pos.xz+sunDir.xz*790.,min(fi+sh*.47,1.),mip+.67,cloudCoverage);
              else sunOD*=1.82;
            }

            // Beer-Lambert attenuation + Powder-Sugar multi-scattering
            float beer = exp( -sunOD * 1.45 * effDensity );
            float powder = 1.0 - exp( -d * 3.8 );
            float multiScatter = mix( beer, max( beer, 0.32 * exp( -sunOD * 0.38 ) ), 0.55 );
            float direct = multiScatter * ( 0.45 + 0.55 * powder ) * phase;

            // Sun-lit direct radiance + height-graded sky/ground ambient bounce
            vec3 amb = mix( cloudAmbBot, cloudAmbTop, pow( fi, 0.72 ) );
            vec3 stepLight = ( amb + sunLightCol * direct * ( 0.95 + 0.55 * kGolden + 0.65 * kSunset ) ) * dayVis;

            // Sunset/dawn blazing coral-gold underlighting on thin/lower cloud rims
            if ( kGolden + kSunset > 0.01 && uOvercast < 0.75 ) {
              float underRim = ( 1.0 - fi ) * pow( clamp( cosSun * 0.5 + 0.5, 0.0, 1.0 ), 2.2 ) * exp( -sunOD * 0.65 );
              stepLight += vec3( 1.45, 0.42, 0.18 ) * underRim * ( kGolden * 0.48 + kSunset * 0.92 ) * ( 1.0 - uOvercast );
            }

            // Night cloud lighting: cool silver-blue moonlight rims + warm Jaipur city underglow
            if ( uNightFactor > 0.01 ) {
              float moonUp = smoothstep( -0.05, 0.22, uMoonDirection.y );
              float moonCos = dot( dir, uMoonDirection );
              float moonPhase = hgPhase( moonCos, 0.68 ) * 1.8 + 0.25;
              vec3 moonLit = vec3( 0.032, 0.046, 0.078 ) * moonPhase * exp( -sunOD * 0.4 ) * uMoonIllum * moonUp;
              vec3 cityUnder = vec3( 0.052, 0.034, 0.039 ) * uLightPollution * ( 1.0 - fi * 0.7 ) * uHorizonGlowStrength;
              vec3 nightCloud = vec3( 0.012, 0.019, 0.036 ) + moonLit + cityUnder;
              stepLight = mix( stepLight, nightCloud, uNightFactor );
            }

            float stepExt = d * effDensity * ( dt / 680.0 );
            float stepTrans = exp( -stepExt );
            accumLight += transmittance * stepLight * ( 1.0 - stepTrans );
            transmittance *= stepTrans;
            if ( transmittance < 0.025 ) break;
          }
        }
      }

      // Layer 2: High-Altitude Wind-Sheared Cirrus Wisps (8.5 km — catch blazing sunset rose-gold!)
      if ( dir.y > 0.04 && uOvercast < 0.75 ) {
        float tCirrus = 8500.0 / max( dir.y, 0.04 );
        vec2 cUV = dir.xz * tCirrus * 0.000055 + vec2( time * 0.008, -time * 0.003 );
        // Domain-warped stretched ice-crystal filaments
        vec2 warp=textureLod(uWeather,cUV*.086,1.5).ra-.5;
        vec4 ice=textureLod(uWeather,cUV*vec2(.28,.071)+warp*.082,0.);
        float cNoise = mix(ice.x,ice.z,.38);
        float cirrusMask = smoothstep( mix( 0.58, 0.64, uKiteMode ), 0.86, cNoise ) * smoothstep( 0.04, 0.22, dir.y );
        float cirrusAlpha = cirrusMask * mix( 0.42, 0.30, uKiteMode ) * ( 1.0 - uOvercast );

        vec3 cirrusCol = mix( vec3( 1.25, 0.34, 0.36 ), vec3( 1.55, 0.82, 0.46 ), smoothstep( -4.5, 6.0, sunElDeg ) );
        cirrusCol = mix( cirrusCol, vec3( 1.18, 1.22, 1.28 ), kDay );
        // Cirrus stays illuminated longer into twilight than lower clouds!
        float cirrusDay = smoothstep( -9.0, -1.5, sunElDeg );
        vec3 cirrusNight = vec3( 0.016, 0.024, 0.044 ) * uMoonIllum * smoothstep( -0.05, 0.2, uMoonDirection.y )
                         + vec3( 0.032, 0.015, 0.006 ) * uLightPollution;
        cirrusCol = mix( cirrusNight, cirrusCol, cirrusDay );

        accumLight += transmittance * cirrusCol * cirrusAlpha;
        transmittance *= ( 1.0 - cirrusAlpha * 0.65 );
      }

      // Aerial perspective: distant clouds near horizon dissolve smoothly into the sky/haze
      float horizFade = smoothstep( 0.035, 0.22, dir.y );
      float alpha = ( 1.0 - transmittance ) * horizFade;
      vec3 finalCloud = mix( baseSky, accumLight / max( 1.0 - transmittance, 1e-4 ), horizFade );
      return vec4( finalCloud, alpha );
    }

    /* ---------------- Main Fragment ---------------- */

    void main() {
      vec3 dir = normalize( vWorldPosition - cameraPosition );
      vec3 sunDir = normalize( vSunDirection );
      float upY = max( 0.0, dir.y );

      // 1. Base Ozone-aware physical sky
      vec3 skyCol = computeAtmosphereSky( dir, sunDir, uSunElevDeg );

      // 2. Night sky: deep velvet zenith, Aravalli oxygen airglow, moonlight Rayleigh scatter,
      //    Jaipur sodium city-glow dome, organic domain-warped Milky Way + Great Rift, & meteors
      if ( uNightFactor > 0.001 ) {
        vec3 nightZenith = vec3( 0.008, 0.018, 0.045 );
        vec3 nightHoriz  = vec3( 0.024, 0.040, 0.075 );
        vec3 nightBase   = mix( nightHoriz, nightZenith, pow( upY, 0.50 ) );

        // Subtle natural dark-sky oxygen airglow band (8°..20° elevation in Aravalli wilderness only)
        float darkClean = ( 1.0 - smoothstep( 0.12, 0.55, uLightPollution ) ) * ( 1.0 - uOvercast * 0.9 );
        float airglowBand = exp( -pow( ( upY - 0.16 ) / 0.14, 2.0 ) );
        vec3 airglow = vec3( 0.0022, 0.0072, 0.0068 ) * airglowBand * darkClean;

        // Cool silver-blue moonlight Rayleigh scatter around the Moon
        float moonUp = smoothstep( -0.05, 0.22, uMoonDirection.y );
        float moonCos = max( 0.0, dot( dir, uMoonDirection ) );
        float moonHalo = pow( moonCos, 24.0 ) * 0.048 + pow( moonCos, 4.0 ) * 0.012;
        vec3 moonScatter = vec3( 0.34, 0.46, 0.70 ) * moonHalo * uMoonIllum * moonUp * ( 1.0 - uOvercast * 0.5 );

        // Directional Jaipur sodium-vapor light-pollution dome (warm terracotta-amber horizon, smoky midnight zenith)
        vec2 dirXZ = normalize( dir.xz + vec2( 1e-5 ) );
        float towardCity = clamp( dot( dirXZ, uCityGlowDir ) * 0.5 + 0.5, 0.0, 1.0 );
        float domeReach = mix( 10.5, 4.2, uLightPollution );
        float horizCurve = exp( -upY * domeReach );
        float dirMask = mix( 0.12 + 0.88 * pow( towardCity, 2.6 ), 1.0, uLightPollution * 0.85 );
        vec3 cityDome = vec3( 0.050, 0.032, 0.025 ) * horizCurve * dirMask * uHorizonGlowStrength * ( 0.26 + 0.86 * uLightPollution );
        vec3 cityZenithWash = vec3( 0.010, 0.010, 0.018 ) * uLightPollution * ( 1.0 - horizCurve );

        // Organic 5-octave domain-warped Milky Way star-clouds + Great Rift dark dust lanes
        vec3 mwGlow = vec3( 0.0 );
        ${
          isVisualDome
            ? /* glsl */ `
        float darkSkyVis = uNightFactor * ( 1.0 - smoothstep( 0.14, 0.62, uLightPollution ) ) * ( 1.0 - uOvercast * 0.92 ) * ( 1.0 - uMoonIllum * moonUp * 0.40 );
        if ( darkSkyVis > 0.01 && upY > 0.02 ) {
          vec3 eqDir = uCelestialInv * dir;
          float galB = asin( clamp( dot( eqDir, uGalNorth ), -1.0, 1.0 ) );
          float galL = atan( dot( eqDir, uGalEast ), dot( eqDir, uGalCenter ) );

          // Domain-warped galactic coordinates for organic billowing star-clouds (NEVER straight stripes!)
          vec2 gUV = vec2( galL * 1.9, galB * 5.2 );
          vec2 warp1 = vec2( fbm4( gUV + vec2( 1.7, 9.2 ) ), fbm4( gUV + vec2( 8.3, 2.8 ) ) );
          vec2 warp2 = vec2( fbm4( gUV * 2.1 + warp1 * 1.3 ), fbm4( gUV * 2.1 + warp1 * 1.3 + vec2( 4.1, 6.7 ) ) );

          // Slightly undulating Galactic plane + wide outer glow + tight luminous spine
          float warpedB = galB + ( warp1.x - 0.5 ) * 0.085 + ( warp2.y - 0.5 ) * 0.035;
          float coreBulge = 0.55 + 0.45 * cos( galL );
          float outerHalo = exp( -( warpedB * warpedB ) / ( 0.068 + 0.045 * coreBulge ) );
          float innerSpine = exp( -( warpedB * warpedB ) / 0.019 );

          // Star-cloud clumping (Sagittarius, Scutum, Cygnus, Orion/Perseus knots)
          float starClouds = fbm5( gUV * 1.75 + warp1 * 1.45 );
          float fineFilaments = fbm4( gUV * 4.6 + warp2 * 1.2 );
          float clouds = clamp( starClouds * 1.25 + fineFilaments * 0.45 - 0.32, 0.0, 1.35 );

          // Dark filamentary Great Rift & Coalsack dust lanes carving through the bright spine
          float riftCenter = 0.018 * sin( galL * 2.6 + 0.5 ) + ( warp1.y - 0.5 ) * 0.045;
          float riftBand = exp( -pow( ( galB - riftCenter ) / 0.048, 2.0 ) );
          float dustNoise = smoothstep( 0.36, 0.72, fbm5( gUV * 2.8 + warp2 * 1.6 + vec2( 11.3, 5.1 ) ) );
          float dustAtten = 1.0 - 0.84 * riftBand * dustNoise;

          // Subtle rose-magenta H-II emission nebulae knots along the Galactic equator
          float hii = smoothstep( 0.72, 0.90, fineFilaments ) * innerSpine * dustAtten;

          float airmassFade = smoothstep( 0.02, 0.18, upY );
          // Warm amber-gold core (Sagittarius) -> cool sapphire-silver outer arm (Orion/Perseus)
          vec3 outerArmCol = vec3( 0.34, 0.46, 0.76 );
          vec3 coreGoldCol = vec3( 0.76, 0.62, 0.46 );
          vec3 mwBaseCol = mix( outerArmCol, coreGoldCol, clamp( ( coreBulge - 0.35 ) * 1.25, 0.0, 0.85 ) );

          vec3 neb = mwBaseCol * ( outerHalo * 0.38 + innerSpine * 0.92 * clouds ) * dustAtten;
          neb += vec3( 0.55, 0.22, 0.34 ) * hii * 0.26;
          mwGlow = neb * 0.115 * darkSkyVis * airmassFade;
        }

        // Occasional Aravalli dark-sky shooting star / meteor streak (zero extra draw calls)
        if ( darkSkyVis > 0.35 && upY > 0.18 ) {
          float mPeriod = 11.0;
          float mSlot = floor( time / mPeriod );
          float mT = fract( time / mPeriod );
          if ( mT < 0.075 ) {
            float mProg = mT / 0.075;
            vec2 mSeed = hash22( vec2( mSlot, 42.7 ) );
            float mAz = mSeed.x * 6.28318;
            float mEl = 0.35 + mSeed.y * 0.65;
            vec3 mOrigin = normalize( vec3( cos( mAz ) * cos( mEl ), sin( mEl ), sin( mAz ) * cos( mEl ) ) );
            vec3 mTan = normalize( cross( mOrigin, vec3( 0.2, 1.0, 0.1 ) ) );
            vec3 mDir = normalize( mTan * 0.75 - vec3( 0.0, 0.65, 0.0 ) );
            vec3 mHead = normalize( mOrigin + mDir * ( mProg * 0.22 ) );
            vec3 rel = dir - mHead;
            float along = dot( rel, -mDir );
            float perp = length( rel - ( -mDir ) * along );
            float trailLen = 0.075;
            if ( along > 0.0 && along < trailLen ) {
              float tail = ( 1.0 - along / trailLen );
              float core = exp( -perp * perp * 260000.0 ) * tail * tail * sin( mProg * PI );
              mwGlow += vec3( 0.85, 0.95, 1.25 ) * core * 1.8 * darkSkyVis;
            }
          }
        }`
            : ""
        }

        skyCol = mix( skyCol, nightBase + airglow + moonScatter + cityDome + cityZenithWash + mwGlow, uNightFactor );
      }

      // 3. 3D Volumetric Ray-Marched Cumulus & High Cirrus Clouds (visual dome only for crisp perf)
      ${
        isVisualDome
          ? /* glsl */ `
      vec4 clouds = renderVolumetricClouds( dir, sunDir, uSunElevDeg, skyCol );
      skyCol = mix( skyCol, clouds.rgb, clouds.a );`
          : ""
      }

      // 4. Seamless horizon-to-fog blending below dir.y = 0.03 (ZERO flat grey void or red seam!)
      // uSkyExposure also drives the analytical horizon sample on the CPU.
      // Both domes retain the same middle grey through the weather transition.
      skyCol *= mix(0.87 + 0.45 * uSkyExposure, 1., uNightFactor);
      float belowBlend = 1. - smoothstep( -0.045, 0.035, dir.y );
      skyCol = mix( skyCol, uHorizonFogColor, belowBlend );

      gl_FragColor = vec4( max( skyCol, vec3( 0.0 ) ), 1.0 );
    }
  `;
  mat.needsUpdate = true;
  return bag;
}

/* ========================================================================== *
 *  TELESCOPE-GRADE PROCEDURAL MOON MESH + ICE-CRYSTAL HALO (zero textures)   *
 * ========================================================================== */

interface MoonObject {
  group: THREE.Group;
  mesh: THREE.Mesh;
  halo: THREE.Mesh;
  uniforms: {
    uSunDir: { value: THREE.Vector3 };
    uOpacity: { value: number };
    uHorizonTint: { value: THREE.Color };
    uEarthshine: { value: number };
  };
  haloUniforms: {
    uColor: { value: THREE.Color };
    uOpacity: { value: number };
  };
  dispose: () => void;
}

function createMoonObject(): MoonObject {
  const group = new THREE.Group();
  group.name = "jaipurMoon";

  // Radius 92 m at 4200 m distance (~2.5° cinematic diameter — telescope-readable craters & maria)
  const geo = new THREE.SphereGeometry(92, 48, 36);
  const uniforms = {
    uSunDir: { value: new THREE.Vector3(1, 0, 0) },
    uOpacity: { value: 1.0 },
    uHorizonTint: { value: new THREE.Color(0xeef2fa) },
    uEarthshine: { value: 0.03 },
  };

  const mat = new THREE.ShaderMaterial({
    uniforms,
    transparent: true,
    depthWrite: false,
    depthTest: true,
    fog: false,
    vertexShader: /* glsl */ `
      varying vec3 vNormalWorld;
      varying vec3 vObjPos;
      varying vec3 vViewDir;
      void main() {
        vObjPos = normalize( position );
        vNormalWorld = normalize( mat3( modelMatrix ) * normal );
        vec4 worldPos = modelMatrix * vec4( position, 1.0 );
        vViewDir = normalize( cameraPosition - worldPos.xyz );
        gl_Position = projectionMatrix * viewMatrix * worldPos;
      }
    `,
    fragmentShader: /* glsl */ `
      uniform vec3 uSunDir;
      uniform float uOpacity;
      uniform vec3 uHorizonTint;
      uniform float uEarthshine;
      varying vec3 vNormalWorld;
      varying vec3 vObjPos;
      varying vec3 vViewDir;

      float hash3( vec3 p ) {
        p = fract( p * vec3( 0.1031, 0.1030, 0.0973 ) );
        p += dot( p, p.yxz + 33.33 );
        return fract( ( p.x + p.y ) * p.z );
      }

      vec3 hash33( vec3 p ) {
        p = fract( p * vec3( 0.1031, 0.1030, 0.0973 ) );
        p += dot( p, p.yxz + 33.33 );
        return fract( ( p.xxy + p.yxx ) * p.zyx );
      }

      float noise3( vec3 p ) {
        vec3 i = floor( p );
        vec3 f = fract( p );
        f = f * f * ( 3.0 - 2.0 * f );
        return mix(
          mix( mix( hash3( i ), hash3( i + vec3( 1,0,0 ) ), f.x ),
               mix( hash3( i + vec3( 0,1,0 ) ), hash3( i + vec3( 1,1,0 ) ), f.x ), f.y ),
          mix( mix( hash3( i + vec3( 0,0,1 ) ), hash3( i + vec3( 1,0,1 ) ), f.x ),
               mix( hash3( i + vec3( 0,1,1 ) ), hash3( i + vec3( 1,1,1 ) ), f.x ), f.y ),
          f.z
        );
      }

      float fbm3( vec3 p ) {
        float v = 0.0;
        float a = 0.5;
        for ( int i = 0; i < 5; i++ ) {
          v += a * noise3( p );
          p = p * 2.06 + vec3( 1.7, 3.2, 2.1 );
          a *= 0.5;
        }
        return v;
      }

      // Procedural 3D Voronoi impact crater rims + bowls
      float craterField( vec3 p ) {
        vec3 n = floor( p );
        vec3 f = fract( p );
        float md = 1.0;
        for ( int k = -1; k <= 1; k++ ) {
          for ( int j = -1; j <= 1; j++ ) {
            for ( int i = -1; i <= 1; i++ ) {
              vec3 g = vec3( float( i ), float( j ), float( k ) );
              vec3 o = hash33( n + g );
              vec3 r = g + o - f;
              md = min( md, dot( r, r ) );
            }
          }
        }
        float d = sqrt( md );
        // Crater bowl depression + raised rim ring
        float bowl = smoothstep( 0.0, 0.32, d ) - 1.0;
        float rim  = exp( -pow( ( d - 0.34 ) / 0.075, 2.0 ) ) * 0.42;
        return bowl * 0.55 + rim;
      }

      float moonHeight( vec3 p ) {
        float h = fbm3( p * 3.8 + vec3( 1.2, -0.7, 0.9 ) ) * 0.45;
        h += craterField( p * 5.2 ) * 0.35;
        h += craterField( p * 12.5 + vec3( 3.7 ) ) * 0.18;
        return h;
      }

      void main() {
        vec3 N = normalize( vNormalWorld );
        vec3 V = normalize( vViewDir );
        vec3 L = normalize( uSunDir );

        // 1. High-contrast basaltic Lunar Maria basins + bright highlands + Tycho ejecta rays
        float mareA = fbm3( vObjPos * 2.2 + vec3( 0.9, -0.5, 1.4 ) );
        float mareB = fbm3( vObjPos * 4.4 + vec3( -1.8, 0.6, 2.1 ) );
        float mareMask = smoothstep( 0.44, 0.62, mareA * 0.72 + mareB * 0.28 );

        // Bright Tycho-style crater ejecta rays in southern highlands
        vec3 tychoPos = normalize( vec3( 0.22, -0.68, 0.70 ) );
        float tychoDist = acos( clamp( dot( vObjPos, tychoPos ), -1.0, 1.0 ) );
        float tychoAng = atan( vObjPos.x - tychoPos.x, vObjPos.z - tychoPos.z );
        float rays = pow( 0.5 + 0.5 * sin( tychoAng * 11.0 + fbm3( vObjPos * 8.0 ) * 2.5 ), 4.0 );
        float ejecta = exp( -tychoDist * 3.6 ) * ( 0.35 + 0.65 * rays );

        float fineRegolith = fbm3( vObjPos * 14.0 + vec3( 4.1, 1.3, -2.5 ) );
        vec3 highland = vec3( 0.88, 0.86, 0.82 );
        vec3 maria    = vec3( 0.23, 0.26, 0.31 );
        vec3 albedo = mix( highland, maria, mareMask ) * ( 0.80 + 0.34 * fineRegolith );
        albedo = mix( albedo, vec3( 0.98, 0.97, 0.94 ), ejecta * 0.38 );

        // 2. Analytic finite-difference crater normal perturbation (crisp terminator relief!)
        float eps = 0.015;
        float h0 = moonHeight( vObjPos );
        vec3 grad = vec3(
          moonHeight( vObjPos + vec3( eps, 0.0, 0.0 ) ) - h0,
          moonHeight( vObjPos + vec3( 0.0, eps, 0.0 ) ) - h0,
          moonHeight( vObjPos + vec3( 0.0, 0.0, eps ) ) - h0
        ) / eps;
        // Project gradient onto tangent plane and perturb normal (stronger in highlands)
        vec3 surfGrad = grad - N * dot( grad, N );
        float reliefAmp = mix( 0.14, 0.045, mareMask );
        vec3 Np = normalize( N - surfGrad * reliefAmp );

        // 3. Lommel-Seeliger regolith BRDF with cratered terminator shadowing
        float NdotL_macro = dot( N, L );
        float NdotL = dot( Np, L );
        float NdotV = max( 0.05, dot( N, V ) );
        float litMacro = smoothstep( -0.05, 0.05, NdotL_macro );
        float ls = max( 0.0, NdotL ) / ( max( 0.0, NdotL ) + NdotV * 0.58 );
        float lit = litMacro * pow( ls, 0.58 ) * 0.96;

        // Subtle cool earthshine on the unlit limb
        vec3 earthshineCol = vec3( 0.22, 0.30, 0.46 ) * uEarthshine * ( 1.0 - litMacro );

        // Crisp limb anti-aliasing
        float limb = smoothstep( 0.0, 0.12, NdotV );
        vec3 col = albedo * lit * uHorizonTint + albedo * earthshineCol;
        float alpha = limb * uOpacity * clamp( litMacro + uEarthshine * 3.8, 0.0, 1.0 );
        gl_FragColor = vec4( col, alpha );
      }
    `,
  });

  const mesh = new THREE.Mesh(geo, mat);
  mesh.frustumCulled = false;
  mesh.renderOrder = 2;
  group.add(mesh);

  // Soft atmospheric lunar aureole + subtle ice-crystal ring (billboarded toward camera)
  const haloGeo = new THREE.PlaneGeometry(620, 620);
  const haloUniforms = {
    uColor: { value: new THREE.Color(0x88a4cc) },
    uOpacity: { value: 0.28 },
  };
  const haloMat = new THREE.ShaderMaterial({
    uniforms: haloUniforms,
    transparent: true,
    depthWrite: false,
    depthTest: true,
    fog: false,
    blending: THREE.AdditiveBlending,
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
      }
    `,
    fragmentShader: /* glsl */ `
      uniform vec3 uColor;
      uniform float uOpacity;
      varying vec2 vUv;
      void main() {
        float d = length( vUv - 0.5 ) * 2.0;
        // Inner warm-ivory aureole + outer cool-silver Rayleigh scatter
        float inner = exp( -d * d * 12.0 ) * 0.72;
        float outer = exp( -d * 3.1 ) * 0.34;
        float ring  = exp( -pow( ( d - 0.52 ) / 0.10, 2.0 ) ) * 0.065;
        float fade  = smoothstep( 1.0, 0.18, d );
        vec3 col = mix( vec3( 1.05, 0.98, 0.88 ), uColor, smoothstep( 0.12, 0.42, d ) );
        float energy = ( inner + outer + ring ) * fade * uOpacity;
        gl_FragColor = vec4( col * energy, energy );
      }
    `,
  });
  const halo = new THREE.Mesh(haloGeo, haloMat);
  halo.frustumCulled = false;
  halo.renderOrder = 1;
  group.add(halo);

  return {
    group,
    mesh,
    halo,
    uniforms,
    haloUniforms,
    dispose() {
      geo.dispose();
      mat.dispose();
      haloGeo.dispose();
      haloMat.dispose();
    },
  };
}

/* ========================================================================== *
 *  REAL J2000 DIAMOND-PINPOINT STARFIELD (~11,440 stars, 1 draw call, 0 tex) *
 * ========================================================================== */

interface StarfieldObject {
  points: THREE.Points;
  uniforms: {
    uCelestialMatrix: { value: THREE.Matrix3 };
    uRadius: { value: number };
    uTime: { value: number };
    uPixelRatio: { value: number };
    uNightFactor: { value: number };
    uLimitingMag: { value: number };
    uMilkyWayVis: { value: number };
    uOvercast: { value: number };
  };
  dispose: () => void;
}

function createStarfieldObject(): StarfieldObject {
  const buf = buildStarfieldBuffers();
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(buf.positions, 3));
  geo.setAttribute("aColor", new THREE.BufferAttribute(buf.colors, 3));
  geo.setAttribute("aMag", new THREE.BufferAttribute(buf.magnitudes, 1));
  geo.setAttribute("aPhase", new THREE.BufferAttribute(buf.phases, 1));
  geo.setAttribute("aLayer", new THREE.BufferAttribute(buf.layers, 1));

  const uniforms = {
    uCelestialMatrix: { value: new THREE.Matrix3() },
    uRadius: { value: 4400.0 },
    uTime: { value: 0.0 },
    uPixelRatio: { value: 1.5 },
    uNightFactor: { value: 0.0 },
    uLimitingMag: { value: 6.2 },
    uMilkyWayVis: { value: 1.0 },
    uOvercast: { value: 0.0 },
  };

  const mat = new THREE.ShaderMaterial({
    uniforms,
    transparent: true,
    depthWrite: false,
    depthTest: true,
    fog: false,
    blending: THREE.AdditiveBlending,
    vertexShader: /* glsl */ `
      attribute vec3 aColor;
      attribute float aMag;
      attribute float aPhase;
      attribute float aLayer;

      uniform mat3 uCelestialMatrix;
      uniform float uRadius;
      uniform float uTime;
      uniform float uPixelRatio;
      uniform float uNightFactor;
      uniform float uLimitingMag;
      uniform float uMilkyWayVis;
      uniform float uOvercast;

      varying vec3 vColor;
      varying float vAlpha;
      varying float vJewel;

      void main() {
        // Rotate J2000 equatorial unit vector into Jaipur horizontal frame
        vec3 hDir = normalize( uCelestialMatrix * position );

        // Cull stars below horizon cleanly
        if ( hDir.y < 0.015 || uNightFactor < 0.01 ) {
          vAlpha = 0.0;
          vColor = vec3( 0.0 );
          vJewel = 0.0;
          gl_Position = vec4( 2.0, 2.0, 2.0, 1.0 );
          gl_PointSize = 0.0;
          return;
        }

        // Magnitude visibility cutoff against Jaipur light-pollution limiting magnitude
        float magMargin = uLimitingMag - aMag;
        float magVis = smoothstep( -0.35, 0.90, magMargin );
        if ( aLayer > 0.5 ) {
          magVis *= uMilkyWayVis;
        }

        // Atmospheric extinction near horizon (high airmass)
        float airmass = smoothstep( 0.015, 0.15, hDir.y );

        // Subtle atmospheric scintillation (twinkling): stronger near horizon, calm at zenith
        float scintAmp = mix( 0.28, 0.07, smoothstep( 0.05, 0.45, hDir.y ) ) * ( 1.0 - aLayer * 0.82 );
        float twinkle = 1.0 + scintAmp * sin( uTime * ( 2.4 + fract( aPhase * 3.7 ) * 2.8 ) + aPhase );

        // Pogson magnitude-to-flux curve: brilliant jewels + vivid constellations + sparkling diamond-dust
        float flux = clamp( pow( 10.0, -0.20 * ( aMag - 2.1 ) ), 0.34, 3.0 );
        if ( aLayer > 0.5 ) {
          flux = clamp( pow( 10.0, -0.18 * ( aMag - 4.6 ) ) * 0.88, 0.28, 0.92 );
        }

        // Overcast attenuation (monsoon clouds hide almost all stars)
        float weatherVis = 1.0 - uOvercast * 0.95;

        vAlpha = clamp( magVis * airmass * uNightFactor * weatherVis * flux * twinkle, 0.0, 2.2 );
        // Vivid blackbody star color saturation
        float luma = dot( aColor, vec3( 0.2126, 0.7152, 0.0722 ) );
        vColor = mix( vec3( luma ), aColor, 1.45 );
        // Only 1st-magnitude jewels (Sirius, Rigel, Betelgeuse, Vega, Capella, etc.) get delicate diffraction spikes
        vJewel = aLayer < 0.5 ? 1.0 - smoothstep( -0.35, 1.35, aMag ) : 0.0;

        vec3 worldOffset = hDir * uRadius;
        vec4 mvPosition = modelViewMatrix * vec4( worldOffset, 1.0 );
        gl_Position = projectionMatrix * mvPosition;

        // Crisp pinpoint sizes (jewel-like constellations, NO blurry cotton balls!)
        float baseSize = aLayer > 0.5
          ? mix( 1.55, 2.35, clamp( ( 6.2 - aMag ) / 1.5, 0.0, 1.0 ) )
          : mix( 1.85, 4.9, clamp( ( 4.8 - aMag ) / 5.6, 0.0, 1.0 ) ) + vJewel * 3.2;
        float pixels = baseSize * uPixelRatio;
        gl_PointSize = clamp( pixels, 1.5, 9.0 );
        // Preserve coverage when a star falls below the rasterizer footprint.
        vAlpha *= min( 1., pixels*pixels / 2.25 );
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec3 vColor;
      varying float vAlpha;
      varying float vJewel;

      void main() {
        if ( vAlpha <= 0.004 ) discard;
        vec2 c = gl_PointCoord - 0.5;
        float r2 = dot( c, c );
        if ( r2 > 0.25 ) discard;

        // Razor-sharp diamond Airy-disc core (34.0 falloff -> crisp sparkle with full constellation readability)
        float core = exp( -r2 * 34.0 );
        float halo = exp( -r2 * 12.0 ) * ( 0.28 + 0.24 * vJewel );

        // Delicate photographic 4-point optical diffraction spikes ONLY on 1st-mag jewels
        float spikes = 0.0;
        if ( vJewel > 0.01 ) {
          float sx = exp( -abs( c.y ) * 36.0 ) * exp( -abs( c.x ) * 7.5 );
          float sy = exp( -abs( c.x ) * 36.0 ) * exp( -abs( c.y ) * 7.5 );
          spikes = ( sx + sy ) * 0.42 * vJewel;
        }

        float energy = ( core * 1.35 + halo + spikes ) * vAlpha;
        // Pure white incandescent pinpoint center with vivid blackbody colored halo/spikes
        vec3 col = mix( vColor, vec3( 1.0 ), clamp( core * 0.68, 0.0, 1.0 ) );
        gl_FragColor = vec4( col * energy, clamp( energy, 0.0, 1.0 ) );
      }
    `,
  });

  const points = new THREE.Points(geo, mat);
  points.name = "jaipurStarfield";
  const viewport = new THREE.Vector4();
  points.onBeforeRender = (renderer, _scene, camera) => {
    // The mirror is downsampled to 108–576 rows. Screen-sized point sprites
    // would turn into large white flakes when projected back on the lake.
    uniforms.uPixelRatio.value = camera.userData.planarWater
      ? Math.min(0.7, renderer.getCurrentViewport(viewport).w / 900)
      : Math.min(renderer.getPixelRatio(), 2);
  };
  points.frustumCulled = false;
  points.renderOrder = 1;

  return {
    points,
    uniforms,
    dispose() {
      geo.dispose();
      mat.dispose();
    },
  };
}

/* ========================================================================== *
 *  CREATE SKY SYSTEM                                                         *
 * ========================================================================== */

export function createSkySystem(scene: THREE.Scene, sunAltitude: THREE.Vector3, cloudPixels?: Uint8Array): SkySystem {
  const group = new THREE.Group();
  group.name = "skySystem";
  scene.add(group);

  // --- Sky dome (three/addons Sky + W33 celestial/cloud/glow shader patch) ---
  const sky = new Sky();
  sky.scale.setScalar(450000);
  (sky.material.uniforms.showSunDisc.value as number) = 1;
  (sky.material.uniforms.cloudScale.value as number) = 0.00018;
  (sky.material.uniforms.cloudSpeed.value as number) = 0.000014;
  const skyBag = patchSkyDomeShader(sky, true);
  const weather = cloudNoise(cloudPixels);
  sky.material.uniforms.uWeather = { value: weather };
  sky.material.uniforms.uCloudSteps = { value: 12 };
  // Render opaque geometry first. The dome writes no depth and its
  // projected Z is the far plane. Covered sky fragments can exit in early Z.
  sky.renderOrder = 100;
  function setCloudQuality(tier: QualityTier) {
    sky.material.uniforms.uCloudSteps.value = tier === "potato" ? 6 : tier === "low" ? 8 : tier === "ultra" ? 16 : 12;
  }
  group.add(sky);

  // Dedicated env scene for PMREM IBL
  const envScene = new THREE.Scene();
  const envSky = new Sky();
  envSky.scale.setScalar(450000);
  (envSky.material.uniforms.showSunDisc.value as number) = 0;
  const envSkyBag = patchSkyDomeShader(envSky, false);
  envScene.add(envSky);

  // --- Instanced-point starfield & procedural Moon ---
  const starfield = createStarfieldObject();
  group.add(starfield.points);

  const moonObj = createMoonObject();
  group.add(moonObj.group);

  // --- Lights ---
  const sun = new THREE.DirectionalLight(0xffc07a, 3.0);
  sun.name = "sun";
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  let currentBoxHalfM = LOOK_PRESETS.shadow.boxHalfM;
  sun.shadow.camera.left = -currentBoxHalfM;
  sun.shadow.camera.right = currentBoxHalfM;
  sun.shadow.camera.top = currentBoxHalfM;
  sun.shadow.camera.bottom = -currentBoxHalfM;
  sun.shadow.camera.near = 60;
  sun.shadow.camera.far = 780;
  sun.shadow.bias = LOOK_PRESETS.shadow.bias;
  sun.shadow.normalBias = LOOK_PRESETS.shadow.normalBias;
  sun.shadow.radius = 2.0;
  const sunTarget = new THREE.Object3D();
  scene.add(sunTarget);
  sun.target = sunTarget;
  group.add(sun);

  // P6W1 Near Contact-Shadow Cascade (cm-scale texels around camera on low/high/ultra)
  const sunNear = new THREE.DirectionalLight(0xffa652, 0.0);
  sunNear.name = "sunNear";
  sunNear.castShadow = true;
  sunNear.shadow.mapSize.set(1024, 1024);
  let nearBoxHalfM = 30;
  let nearCascadeRequested = true;
  let activeShadowSize = 2048;
  sunNear.shadow.camera.left = -nearBoxHalfM;
  sunNear.shadow.camera.right = nearBoxHalfM;
  sunNear.shadow.camera.top = nearBoxHalfM;
  sunNear.shadow.camera.bottom = -nearBoxHalfM;
  sunNear.shadow.camera.near = 15;
  sunNear.shadow.camera.far = 420;
  sunNear.shadow.bias = -0.000055;
  sunNear.shadow.normalBias = 0.008;
  sunNear.shadow.radius = 1.0;
  const sunNearTarget = new THREE.Object3D();
  scene.add(sunNearTarget);
  sunNear.target = sunNearTarget;
  group.add(sunNear);

  const hemi = new THREE.HemisphereLight(0x86b2e8, 0x7c6652, 0.58);
  group.add(hemi);

  // --- State ---
  const state: SkyState = {
    sunDir: new THREE.Vector3(0, 1, 0),
    realSunDir: new THREE.Vector3(0, 1, 0),
    moonDir: new THREE.Vector3(0, 0.5, 0.866),
    sunColor: new THREE.Color(0xffc07a),
    sunI: 3.0,
    hemiSky: new THREE.Color(0xffd4a3),
    hemiGround: new THREE.Color(0x3b2a1e),
    hemiI: 0.62,
    fogColor: new THREE.Color(0xdba076),
    fogDensity: LOOK_PRESETS.fogDensity,
    exposure: 1.05,
    bloom: 0.22,
    windowsI: 0.45,
    lightsI: 0.4,
    isNight: false,
    nightFactor: 0,
    sunElevationDeg: 10,
    sunAzimuthDeg: 252,
    lunarPhase: DEFAULT_LUNAR_PHASE,
    moonIllumination: 0.85,
    moonElevationDeg: 40,
    moonAzimuthDeg: 120,
    moonLightFactor: 0,
    dayOfYear: DEFAULT_DAY_OF_YEAR,
    atmosphereMode: "clear",
    overcast: 0,
    lightPollution: 0.5,
    limitingMag: 4.0,
  };

  let lastEnvHours = -99;
  let lastEnvMode: AtmosphereMode = "clear";
  let lastTimeHours = 17.5;
  let dayOfYear = DEFAULT_DAY_OF_YEAR;
  let lunarPhase = DEFAULT_LUNAR_PHASE;
  let atmosphereMode: AtmosphereMode = "clear";
  let environmentDirty = true;
  let envRT: THREE.WebGLRenderTarget | null = null;
  let pmrem: THREE.PMREMGenerator | undefined;
  let shadowsRequested = true;
  let cloudClock = 0;

  const DEFAULT_FOG_DENSITY = LOOK_PRESETS.fogDensity;

  // Observer light-pollution cache (updated smoothly per camera move)
  let lpSample: LightPollutionSample = computeLightPollution(1000, 1500);
  let lastLpX = 1e9;
  let lastLpZ = 1e9;

  const celestialMat = new THREE.Matrix3();
  const celestialInv = new THREE.Matrix3();
  const atmScratch: ElevationAtmosphere = {
    sunColor: new THREE.Color(),
    hemiSky: new THREE.Color(),
    hemiGround: new THREE.Color(),
    turbidity: 2,
    rayleigh: 2,
    mieCoefficient: 0.002,
    mieDirectionalG: 0.8,
    skyExposure: 0.2,
    cloudCoverage: 0.2,
    cloudDensity: 0.2,
    cloudElevation: 0.5,
    goldenDust: 0,
    overcast: 0,
    fogScale: 1,
    sunScale: 1,
  };

  function applyCelestialState() {
    const hours = lastTimeHours;
    const { a, b, t } = anchorAt(hours);

    // 1. Real Jaipur Sun (26.9408°N, 75.8193°E, analemma)
    const solar = computeJaipurSun(hours, dayOfYear, state.realSunDir);
    state.sunElevationDeg = solar.elevationDeg;
    state.sunAzimuthDeg = solar.azimuthDeg;
    state.isNight = solar.elevationDeg <= 0;
    // Smooth night factor: 0 above +3°, 1 below -9° (astronomical twilight transition)
    state.nightFactor = 1 - smoothstep(-9.0, 2.5, solar.elevationDeg);

    // 2. Real Jaipur Moon (29.53-day phase cycle)
    const lunar = computeJaipurMoon(hours, dayOfYear, lunarPhase, state.moonDir);
    state.lunarPhase = lunar.phase;
    state.moonIllumination = lunar.illumination;
    state.moonElevationDeg = lunar.elevationDeg;
    state.moonAzimuthDeg = lunar.azimuthDeg;

    // 3. Elevation-driven Rajasthan atmosphere + weather mode
    const atm = evaluateAtmosphere(solar.elevationDeg, atmosphereMode, atmScratch);
    state.overcast = atm.overcast;
    state.dayOfYear = dayOfYear;
    state.atmosphereMode = atmosphereMode;

    // 4. Effective moonlight factor (never a second sun; drops to 0 when new moon or below horizon)
    const moonAltVis = smoothstep(-2.0, 16.0, lunar.elevationDeg);
    state.moonLightFactor = lunar.illumination * moonAltVis * (1 - atm.overcast * 0.72);

    // 5. Active directional light vector: Sun by day (clamped >= 4.5° for long clean shadows),
    //    real Moon by night (clamped >= 12° when up for subtle shadows, or zenith fallback at intensity ~0)
    if (!state.isNight) {
      state.sunDir.copy(state.realSunDir);
      if (state.sunDir.y < 0.08) {
        // Keep long golden-hour shadows stable near horizon without shadow-map grazing artifacts
        const horiz = Math.hypot(state.sunDir.x, state.sunDir.z) || 1;
        const clampedY = 0.08;
        const scaleXZ = Math.sqrt(1 - clampedY * clampedY) / horiz;
        state.sunDir.set(state.sunDir.x * scaleXZ, clampedY, state.sunDir.z * scaleXZ);
      }
    } else if (lunar.elevationDeg > 2) {
      state.sunDir.copy(state.moonDir);
      if (state.sunDir.y < 0.21) {
        const horiz = Math.hypot(state.sunDir.x, state.sunDir.z) || 1;
        const clampedY = 0.21;
        const scaleXZ = Math.sqrt(1 - clampedY * clampedY) / horiz;
        state.sunDir.set(state.sunDir.x * scaleXZ, clampedY, state.sunDir.z * scaleXZ);
      }
    } else {
      // Moon below horizon: weak overhead ambient-only direction
      state.sunDir.set(0.1, 0.98, 0.17).normalize();
    }

    // 6. Light colors & intensities
    state.sunColor.copy(atm.sunColor);
    const daySunI = lerp(a.sunI, b.sunI, t) * atm.sunScale;
    const moonSunI = 0.04 + 0.34 * state.moonLightFactor; // dim blue-grey moonlight
    state.sunI = lerp(daySunI, moonSunI, state.nightFactor);

    state.hemiSky.copy(atm.hemiSky);
    state.hemiGround.copy(atm.hemiGround);
    state.hemiI = lerp(a.hemiI, b.hemiI, t);
    state.exposure = lerp(a.exposure, b.exposure, t);
    state.bloom = lerp(a.bloom, b.bloom, t);
    state.windowsI = lerp(a.windowsI, b.windowsI, t);
    state.lightsI = lerp(a.lightsI, b.lightsI, t);

    // Subtle moon shadows: disable directional shadows at night if moon is too dim/down
    const nightMoonCanShadow = state.nightFactor < 0.65 || state.moonLightFactor >= 0.16;
    sun.castShadow = shadowsRequested && nightMoonCanShadow;
    sunNear.castShadow = shadowsRequested && nearCascadeRequested && activeShadowSize >= 4096 && state.nightFactor < 0.65;

    // 7. Horizon-coupled fog color & density
    const sampleParams: SkySampleParams = {
      turbidity: atm.turbidity,
      rayleigh: atm.rayleigh,
      mieCoefficient: atm.mieCoefficient,
      mieDirectionalG: atm.mieDirectionalG,
      skyExposure: atm.skyExposure,
    };
    sampleHorizonFogColor(
      state.realSunDir,
      solar.elevationDeg,
      sampleParams,
      0x0f162c,
      lpSample.level,
      atmosphereMode,
      state.fogColor,
    );

    // engine.applyTime applies the user's multiplier exactly once. Reading
    // fog.density back on shadow updates used to compound the atmosphere.
    state.fogDensity = DEFAULT_FOG_DENSITY * atm.fogScale;

    // 8. Apply to Three.js lights & fog
    sun.color.copy(state.sunColor);
    sunNear.color.copy(state.sunColor);
    setKeyRadiance(state.sunI);
    hemi.color.copy(state.hemiSky);
    hemi.groundColor.copy(state.hemiGround);
    hemi.intensity = state.hemiI;

    if (scene.fog instanceof THREE.FogExp2) {
      scene.fog.color.copy(state.fogColor);
      scene.fog.density = state.fogDensity;
    }

    // 9. Update celestial rotation matrix (LST + Jaipur latitude)
    computeCelestialMatrix(hours, dayOfYear, celestialMat);
    celestialInv.copy(celestialMat).transpose();

    // 10. Update both visual sky dome & PMREM env sky dome
    const bags: [Sky, SkyUniformBag, number][] = [
      [sky, skyBag, atm.skyExposure],
      [envSky, envSkyBag, Math.min(1.0, atm.skyExposure * 1.65)],
    ];
    for (const [s, bag, expVal] of bags) {
      const u = s.material.uniforms;
      u.turbidity.value = atm.turbidity;
      u.rayleigh.value = atm.rayleigh;
      u.mieCoefficient.value = atm.mieCoefficient;
      u.mieDirectionalG.value = atm.mieDirectionalG;
      if (u.cloudCoverage) u.cloudCoverage.value = atm.cloudCoverage;
      if (u.cloudDensity) u.cloudDensity.value = atm.cloudDensity;
      if (u.cloudElevation) u.cloudElevation.value = atm.cloudElevation;
      (u.sunPosition.value as THREE.Vector3).copy(state.realSunDir).multiplyScalar(450000);

      bag.uSkyExposure.value = expVal;
      bag.uNightFactor.value = state.nightFactor;
      bag.uSunElevDeg.value = solar.elevationDeg;
      bag.uMoonDirection.value.copy(state.moonDir);
      bag.uMoonIllum.value = state.moonIllumination;
      bag.uLightPollution.value = lpSample.level;
      bag.uCityGlowDir.value.set(lpSample.cityGlowDirX, lpSample.cityGlowDirZ);
      bag.uHorizonGlowStrength.value = lpSample.horizonGlowStrength;
      bag.uGoldenDust.value = atm.goldenDust;
      bag.uOvercast.value = atm.overcast;
      bag.uKiteMode.value = atmosphereMode === "kite_festival" ? 1.0 : 0.0;
      bag.uHorizonFogColor.value.copy(state.fogColor);
      bag.uCelestialInv.value.copy(celestialInv);
    }

    // 11. Update Moon mesh & halo
    const moonVisible = lunar.elevationDeg > -3.5 && atm.overcast < 0.92;
    moonObj.group.visible = moonVisible;
    if (moonVisible) {
      // Moon phase sun direction relative to moon on celestial sphere
      moonObj.uniforms.uSunDir.value.copy(state.realSunDir).normalize();
      const horizonFade = smoothstep(-2.0, 5.0, lunar.elevationDeg);
      // Visible clearly at night/twilight; faint pale daytime moon only when high & gibbous
      const dayFade = lerp(0.18 * lunar.illumination, 1.0, smoothstep(-2, 10, -solar.elevationDeg));
      const weatherFade = 1 - atm.overcast * 0.88;
      moonObj.uniforms.uOpacity.value = horizonFade * dayFade * weatherFade;
      // Warm amber moonrise near horizon -> cool silver-white overhead
      const lowMoon = 1 - smoothstep(2.0, 22.0, lunar.elevationDeg);
      moonObj.uniforms.uHorizonTint.value
        .setHex(0xeef2fa)
        .lerp(new THREE.Color(0xffbd82), lowMoon * 0.65);
      // Earthshine strongest during crescent phases at night
      moonObj.uniforms.uEarthshine.value =
        (0.015 + 0.045 * (1 - lunar.illumination)) * state.nightFactor;

      moonObj.haloUniforms.uColor.value
        .setHex(0x88a4cc)
        .lerp(new THREE.Color(0xd89660), lowMoon * 0.5);
      moonObj.haloUniforms.uOpacity.value =
        0.34 * lunar.illumination * horizonFade * state.nightFactor * weatherFade;
    }

    // 12. Update instanced-point starfield (with Jaipur light pollution + moon glare)
    const moonGlarePenalty =
      state.moonLightFactor * 0.75 * (1 - lpSample.level * 0.5); // full moon washes out faintest mag ~0.75
    const effLimitingMag = lpSample.limitingMag - moonGlarePenalty;
    state.lightPollution = lpSample.level;
    state.limitingMag = Math.round(effLimitingMag * 100) / 100;

    starfield.uniforms.uCelestialMatrix.value.copy(celestialMat);
    starfield.uniforms.uNightFactor.value = state.nightFactor;
    starfield.uniforms.uLimitingMag.value = effLimitingMag;
    starfield.uniforms.uMilkyWayVis.value =
      (1 - smoothstep(0.18, 0.70, lpSample.level)) * (1 - state.moonLightFactor * 0.45);
    starfield.uniforms.uOvercast.value = atm.overcast;
    starfield.points.visible = state.nightFactor > 0.01 && atm.overcast < 0.96;

    if (Math.abs(hours - lastEnvHours) > 0.25 || atmosphereMode !== lastEnvMode) {
      environmentDirty = true;
    }
  }

  function setTimeOfDay(hours: number) {
    lastTimeHours = ((hours % 24) + 24) % 24;
    applyCelestialState();
  }

  function setDayOfYear(doy: number) {
    dayOfYear = THREE.MathUtils.clamp(Math.round(doy), 1, 365);
    environmentDirty = true;
    applyCelestialState();
  }

  function setLunarPhase(phase: number) {
    lunarPhase = ((phase % 1) + 1) % 1;
    applyCelestialState();
  }

  function setAtmosphereMode(mode: AtmosphereMode) {
    atmosphereMode = mode;
    if (mode === "kite_festival") {
      dayOfYear = 14; // Jan 14 Makar Sankranti
    } else if (mode === "monsoon") {
      dayOfYear = 210; // Late July Jaipur Monsoon
    } else {
      dayOfYear = DEFAULT_DAY_OF_YEAR; // Feb 15 Clear Jaipur Winter-Spring
    }
    environmentDirty = true;
    applyCelestialState();
  }

  function update(dt: number, camera: THREE.Camera) {
    // 1. Animate clouds & star scintillation
    cloudClock += dt;
    const u = sky.material.uniforms;
    if (u.time) {
      u.time.value = cloudClock * (atmosphereMode === "monsoon" ? 2.6 : 1.0);
    }
    starfield.uniforms.uTime.value = cloudClock;

    // 2. Keep star dome and Moon centered on camera (zero parallax)
    starfield.points.position.copy(camera.position);
    if (moonObj.group.visible) {
      moonObj.group.position.set(
        camera.position.x + state.moonDir.x * 4200,
        camera.position.y + state.moonDir.y * 4200,
        camera.position.z + state.moonDir.z * 4200,
      );
      moonObj.halo.lookAt(camera.position);
    }

    // 3. Recompute Jaipur Walled-City -> Aravalli light pollution when camera moves > 40 m
    const dx = camera.position.x - lastLpX;
    const dz = camera.position.z - lastLpZ;
    if (dx * dx + dz * dz > 1600) {
      lastLpX = camera.position.x;
      lastLpZ = camera.position.z;
      lpSample = computeLightPollution(lastLpX, lastLpZ);

      const moonGlarePenalty = state.moonLightFactor * 0.75 * (1 - lpSample.level * 0.5);
      const effLimitingMag = lpSample.limitingMag - moonGlarePenalty;
      state.lightPollution = lpSample.level;
      state.limitingMag = Math.round(effLimitingMag * 100) / 100;

      skyBag.uLightPollution.value = lpSample.level;
      skyBag.uCityGlowDir.value.set(lpSample.cityGlowDirX, lpSample.cityGlowDirZ);
      skyBag.uHorizonGlowStrength.value = lpSample.horizonGlowStrength;
      envSkyBag.uLightPollution.value = lpSample.level;
      envSkyBag.uCityGlowDir.value.set(lpSample.cityGlowDirX, lpSample.cityGlowDirZ);
      envSkyBag.uHorizonGlowStrength.value = lpSample.horizonGlowStrength;

      starfield.uniforms.uLimitingMag.value = effLimitingMag;
      starfield.uniforms.uMilkyWayVis.value =
        (1 - smoothstep(0.18, 0.70, lpSample.level)) * (1 - state.moonLightFactor * 0.45);
    }
  }

  const up = new THREE.Vector3();
  const right = new THREE.Vector3();
  const trueUp = new THREE.Vector3();
  function updateShadow(camera: THREE.Camera) {
    // Target ahead of the camera
    camera.getWorldDirection(sunAltitude);
    // W34 (ported): adaptive look-ahead + golden-hour low-sun stretch so long
    // building shadows stay inside the frustum without grazing-angle acne
    const dir0 = state.sunDir;
    const lookAhead = Math.min(currentBoxHalfM * 0.72, 92);
    const lowSunStretch = !state.isNight ? smoothstep(0.42, 0.14, dir0.y) : 0;
    const targetX = camera.position.x + sunAltitude.x * lookAhead + dir0.x * lowSunStretch * 28;
    const targetZ = camera.position.z + sunAltitude.z * lookAhead + dir0.z * lowSunStretch * 28;
    // Texel snapping in light space (active tier's boxHalfM) to stop shimmer
    const mapSize = sun.shadow.mapSize.x;
    const worldUnitsPerTexel = (currentBoxHalfM * 2) / mapSize;
    const dir = state.sunDir;
    if (Math.abs(dir.y) > 0.99) up.set(1, 0, 0);
    else up.set(0, 1, 0);
    right.crossVectors(up, dir).normalize();
    trueUp.crossVectors(dir, right).normalize();
    const rx =
      Math.round((right.x * targetX + right.y * camera.position.y + right.z * targetZ) / worldUnitsPerTexel) *
      worldUnitsPerTexel;
    const ry =
      Math.round((trueUp.x * targetX + trueUp.y * camera.position.y + trueUp.z * targetZ) / worldUnitsPerTexel) *
      worldUnitsPerTexel;
    // Quantize the depth component as well so tiny sub-texel camera shifts do
    // not perturb the light-space Z plane and cause depth bias crawl.
    const depthStep = worldUnitsPerTexel * 2;
    const rz =
      Math.round((dir.x * targetX + dir.y * camera.position.y + dir.z * targetZ) / depthStep) * depthStep;
    const snappedX = right.x * rx + trueUp.x * ry + dir.x * rz;
    const snappedY = right.y * rx + trueUp.y * ry + dir.y * rz;
    const snappedZ = right.z * rx + trueUp.z * ry + dir.z * rz;
    sunTarget.position.set(snappedX, snappedY, snappedZ);
    const pullBack = 300 + lowSunStretch * 100;
    sun.position.set(
      snappedX + dir.x * pullBack,
      snappedY + dir.y * pullBack,
      snappedZ + dir.z * pullBack,
    );
    sun.shadow.camera.near = 60;
    sun.shadow.camera.far = 610 + lowSunStretch * 190;
    sun.shadow.camera.updateProjectionMatrix();

    // Update Near Contact-Shadow Cascade (tight player-range frustum, texel-snapped)
    if (sunNear.castShadow) {
      const nearLook = Math.min(nearBoxHalfM * 0.36, 12);
      const ntX = camera.position.x + sunAltitude.x * nearLook + dir0.x * lowSunStretch * 2;
      const ntZ = camera.position.z + sunAltitude.z * nearLook + dir0.z * lowSunStretch * 2;
      const nearTexel = (nearBoxHalfM * 2) / sunNear.shadow.mapSize.x;
      const nrx = Math.round((right.x * ntX + right.y * camera.position.y + right.z * ntZ) / nearTexel) * nearTexel;
      const nry = Math.round((trueUp.x * ntX + trueUp.y * camera.position.y + trueUp.z * ntZ) / nearTexel) * nearTexel;
      const nearDepthStep = nearTexel * 2;
      const nrz =
        Math.round((dir.x * ntX + dir.y * camera.position.y + dir.z * ntZ) / nearDepthStep) * nearDepthStep;
      const nsX = right.x * nrx + trueUp.x * nry + dir.x * nrz;
      const nsY = right.y * nrx + trueUp.y * nry + dir.y * nrz;
      const nsZ = right.z * nrx + trueUp.z * nry + dir.z * nrz;
      sunNearTarget.position.set(nsX, nsY, nsZ);
      const nearPull = 140 + lowSunStretch * 55;
      sunNear.position.set(nsX + dir.x * nearPull, nsY + dir.y * nearPull, nsZ + dir.z * nearPull);
      sunNear.shadow.camera.near = 25;
      sunNear.shadow.camera.far = 310 + lowSunStretch * 100;
      sunNear.shadow.camera.updateProjectionMatrix();
    }
  }

  function updateEnvironment(renderer: THREE.WebGLRenderer, targetScene: THREE.Scene) {
    if (!environmentDirty) return;
    environmentDirty = false;
    lastEnvHours = lastTimeHours;
    lastEnvMode = atmosphereMode;
    // r187 clamps scene probes to 256px. Keep its convolution targets
    // warm across the time cycle. The procedural dome has no solar disc
    // in the probe, since the directional BRDF already handles the sun.
    pmrem ??= new THREE.PMREMGenerator(renderer);
    const rt = pmrem.fromScene(envScene, 0, 0.1, 1000000);
    if (envRT) envRT.dispose();
    envRT = rt;
    targetScene.environment = rt.texture;

  }

  function setKeyRadiance(totalIntensity: number) {
    sunNear.color.copy(sun.color);
    if (sunNear.castShadow && sun.castShadow) {
      sun.intensity = totalIntensity * 0.90;
      sunNear.intensity = totalIntensity * 0.10;
    } else {
      sun.intensity = totalIntensity;
      sunNear.intensity = 0;
    }
  }

  function setShadowMapSize(size: number, halfM?: number) {
    // Unified single high-precision shadow cascade on low/high eliminates far-range
    // unshadowed sunNear light leak and avoids a second shadow geometry pass while
    // keeping total shadow resolution strictly within each tier's configured mapSize.
    activeShadowSize = size;
    const useNear = nearCascadeRequested && size >= 4096;
    const farSize = size;
    currentBoxHalfM = halfM ?? (size <= 1024 ? 96 : size >= 4096 ? 168 : 118);
    sun.shadow.camera.left = -currentBoxHalfM;
    sun.shadow.camera.right = currentBoxHalfM;
    sun.shadow.camera.top = currentBoxHalfM;
    sun.shadow.camera.bottom = -currentBoxHalfM;
    sun.shadow.bias = size <= 1024 ? -0.00024 : size >= 4096 ? -0.00010 : -0.00014;
    sun.shadow.normalBias = size <= 1024 ? 0.036 : size >= 4096 ? 0.014 : 0.020;
    sun.shadow.radius = size <= 1024 ? 1.15 : size >= 4096 ? 1.5 : 1.15;
    sunNear.castShadow = shadowsRequested && useNear && state.nightFactor < 0.65;
    setKeyRadiance(state.sunI);
    sun.shadow.camera.updateProjectionMatrix();
    if (sun.shadow.mapSize.x !== farSize || sun.shadow.mapSize.y !== farSize) {
      sun.shadow.mapSize.set(farSize, farSize);
      if (sun.shadow.map) {
        sun.shadow.map.dispose();
        sun.shadow.map = null;
      }
    }

    // Near contact-shadow cascade: cm-scale player-range contact grounding
    const nearSize = size <= 1024 ? 512 : size >= 4096 ? 1536 : 768;
    nearBoxHalfM = size <= 1024 ? 16 : size >= 4096 ? 32 : 22;
    sunNear.shadow.camera.left = -nearBoxHalfM;
    sunNear.shadow.camera.right = nearBoxHalfM;
    sunNear.shadow.camera.top = nearBoxHalfM;
    sunNear.shadow.camera.bottom = -nearBoxHalfM;
    sunNear.shadow.bias = -0.000055;
    sunNear.shadow.normalBias = 0.008;
    sunNear.shadow.radius = 1.0;
    sunNear.shadow.camera.updateProjectionMatrix();
    if (sunNear.shadow.mapSize.x !== nearSize || sunNear.shadow.mapSize.y !== nearSize) {
      sunNear.shadow.mapSize.set(nearSize, nearSize);
      if (sunNear.shadow.map) {
        sunNear.shadow.map.dispose();
        sunNear.shadow.map = null;
      }
    }
  }

  function setShadowsEnabled(on: boolean) {
    shadowsRequested = on;
    const nightMoonCanShadow = state.nightFactor < 0.65 || state.moonLightFactor >= 0.16;
    sun.castShadow = on && nightMoonCanShadow;
    sunNear.castShadow = on && nearCascadeRequested && activeShadowSize >= 4096 && state.nightFactor < 0.65;
    setKeyRadiance(state.sunI);
  }

  function setNearCascadeEnabled(on: boolean) {
    nearCascadeRequested = on;
    sunNear.castShadow = shadowsRequested && on && activeShadowSize >= 4096 && state.nightFactor < 0.65;
    setKeyRadiance(state.sunI);
  }

  function dispose() {
    starfield.dispose();
    moonObj.dispose();
    sky.geometry.dispose();
    sky.material.dispose();
    weather.dispose();
    envSky.geometry.dispose();
    envSky.material.dispose();
    if (scene.environment === envRT?.texture) scene.environment = null;
    pmrem?.dispose();
    sun.shadow.dispose();
    sunNear.shadow.dispose();
    if (envRT) envRT.dispose();
    scene.remove(group);
    scene.remove(sunTarget);
    scene.remove(sunNearTarget);
    envRT = null;
  }

  // Initial fog
  scene.fog = new THREE.FogExp2(0xdba076, LOOK_PRESETS.fogDensity);

  const system: SkySystem = {
    group,
    sun,
    sunNear,
    hemi,
    state,
    get environmentDirty() {
      return environmentDirty;
    },
    setTimeOfDay,
    setDayOfYear,
    setLunarPhase,
    setAtmosphereMode,
    update,
    updateShadow,
    updateEnvironment,
    setShadowMapSize,
    setShadowsEnabled,
    setNearCascadeEnabled,
    setKeyRadiance,
    setCloudQuality,
    dispose,
  };

  setTimeOfDay(17.5); // Golden hour default
  return system;
}
