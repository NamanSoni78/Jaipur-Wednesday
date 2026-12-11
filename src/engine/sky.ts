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
      fogColor: 0x090e1c,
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
  sun: { maxElevDeg: 58, moonElevDeg: 35, sunriseH: 6, sunsetH: 18.5 },
  shadow: { boxHalfM: 130, farM: 1200, bias: -0.00035, normalBias: 0.02 },
  bloom: { radius: 0.5, threshold: 0.9 },
  gtao: { radius: 1.8, distanceExponent: 1.6, thickness: 1.1, blendIntensity: 0.65 },
  envIntensity: 0.85,
  fogDensity: 0.00012,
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
 * Rajasthan has real morning/evening low-angle dust haze (~1.05x near 0-12 deg),
 * clearing smoothly through mid-morning (~0.56x at 30 deg) to crisp midday air
 * (~0.45x at 58-85 deg) so midday never reads as white milk soup.
 */
export function fogDensityMultiplier(elevationDeg: number): number {
  if (elevationDeg <= 0) {
    return lerp(0.80, 1.05, smoothstep(-10, 0, elevationDeg));
  }
  if (elevationDeg <= 12) {
    return lerp(1.05, 0.96, smoothstep(0, 12, elevationDeg));
  }
  if (elevationDeg <= 32) {
    return lerp(0.96, 0.55, smoothstep(12, 32, elevationDeg));
  }
  return lerp(0.55, 0.44, smoothstep(32, 65, elevationDeg));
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
  sunDir: THREE.Vector3,
  elevationDeg: number,
  params: SkySampleParams,
  nightFogHex: number,
  lightPollution: number,
  atmosphereMode: AtmosphereMode,
  out: THREE.Color,
): THREE.Color {
  const horizElev = (4.5 * Math.PI) / 180;
  const cosE = Math.cos(horizElev);
  const sinE = Math.sin(horizElev);
  const sunAz = Math.atan2(sunDir.x, -sunDir.z);

  const offsetsDeg = [0, 75, -75, 150];
  const weights = [0.2, 0.3, 0.3, 0.2];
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

  const compress = (v: number) => v / (1 + v * 0.55);
  out.setRGB(compress(r), compress(g), compress(b), THREE.LinearSRGBColorSpace);

  // Low-sun Rajasthan golden-amber dust haze near dawn & golden hour (0..18 deg)
  const lowSunWeight = (1 - smoothstep(4, 20, elevationDeg)) * smoothstep(-3.5, 3.5, elevationDeg);
  if (lowSunWeight > 0.001 && atmosphereMode !== "monsoon") {
    const warmHorizon = new THREE.Color(atmosphereMode === "kite_festival" ? 0xe0b48a : 0xde9e6e);
    out.lerp(warmHorizon, lowSunWeight * (atmosphereMode === "kite_festival" ? 0.32 : 0.48));
  }

  // Monsoon overcast fog tint (cool slate-silver mist)
  if (atmosphereMode === "monsoon") {
    const dayWeight = smoothstep(-5, 10, elevationDeg);
    const monsoonDay = new THREE.Color(0x6e7b84);
    const monsoonNight = new THREE.Color(0x131922);
    const monsoonCol = monsoonNight.lerp(monsoonDay, dayWeight);
    out.lerp(monsoonCol, 0.68);
  } else if (atmosphereMode === "kite_festival" && elevationDeg > 14) {
    // Crisp clear January blue-horizon clarity
    out.lerp(new THREE.Color(0x88bae6), 0.14 * smoothstep(14, 35, elevationDeg));
  }

  // Smooth blend into deep night indigo below the horizon
  const nightBlend = 1 - smoothstep(-7, 2.5, elevationDeg);
  if (nightBlend > 0.001) {
    const nightCol = new THREE.Color(nightFogHex);
    out.lerp(nightCol, nightBlend);
    // Warm Jaipur sodium-vapor horizon haze scaled by local light pollution
    const cityGlow = new THREE.Color(0x7a4e26);
    const glowAmt = 0.04 + 0.16 * lightPollution;
    out.lerp(cityGlow, nightBlend * glowAmt);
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

const _cNight = new THREE.Color(0x88a0c2);
const _cDusk = new THREE.Color(0xff8444);
const _cGolden = new THREE.Color(0xffbe76);
const _cMorning = new THREE.Color(0xffeeda);
const _cNoon = new THREE.Color(0xfff9ee);

const _hNightSky = new THREE.Color(0x18233e);
const _hBlueHrSky = new THREE.Color(0x52648f);
const _hGoldenSky = new THREE.Color(0xf6c397);
const _hDaySky = new THREE.Color(0x8ec2ea);

const _hNightGnd = new THREE.Color(0x0c0e16);
const _hGoldenGnd = new THREE.Color(0x463022);
const _hDayGnd = new THREE.Color(0x5c4234);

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

  let cloudCoverage = lerp(0.12, 0.24, kTwilight);
  cloudCoverage = lerp(cloudCoverage, 0.26, kHorizon);
  cloudCoverage = lerp(cloudCoverage, 0.20, kHighDay);

  let cloudDensity = lerp(0.16, 0.26, kHorizon);
  cloudDensity = lerp(cloudDensity, 0.23, kHighDay);
  let cloudElevation = 0.52;

  // Golden-hour Aravalli rim-lit dust band peaks between 1° and 13°
  let goldenDust = smoothstep(-2.5, 4.5, elevationDeg) * (1 - smoothstep(10.0, 22.0, elevationDeg));
  let overcast = 0.0;
  let fogScale = fogDensityMultiplier(elevationDeg);
  let sunScale = 1.0;

  // Atmosphere mode overrides
  if (mode === "kite_festival") {
    // Makar Sankranti (Jan 14): ultra-crisp deep cerulean-blue Rajasthan winter sky
    turbidity *= 0.58;
    rayleigh *= 1.28;
    mieCoefficient *= 0.52;
    skyExposure *= 0.88;
    cloudCoverage = lerp(0.04, 0.10, kHorizon);
    cloudDensity = 0.14;
    cloudElevation = 0.35; // high crisp cirrus wisps
    goldenDust *= 0.65;
    fogScale *= 0.62;
    sunScale = 1.06;
    out.hemiSky.lerp(new THREE.Color(0x5fa8e8), 0.24 * kGoldenToDay);
  } else if (mode === "monsoon") {
    // Jaipur July/August Monsoon: heavy brooding grey-slate cloud deck & humid mist
    turbidity = Math.max(turbidity, 6.2);
    rayleigh = lerp(0.16, 1.05, kHorizon);
    mieCoefficient = 0.0055;
    mieDirectionalG = 0.62;
    skyExposure = lerp(0.65, 0.16, kHorizon);
    cloudCoverage = 0.84;
    cloudDensity = 0.80;
    cloudElevation = 0.72; // lower heavy rain clouds
    goldenDust = 0.08 * goldenDust;
    overcast = 0.82;
    fogScale *= 1.85;
    sunScale = 0.42;
    out.sunColor.lerp(new THREE.Color(0xc2ccd4), 0.55 * kHorizon);
    out.hemiSky.lerp(new THREE.Color(0x6c7a86), 0.65 * kHorizon);
    out.hemiGround.lerp(new THREE.Color(0x2d3236), 0.45 * kHorizon);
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

    sampleHorizonFogColor(sun, el, params, 0x090e1c, 0.5, mode, fog);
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
 *  ENHANCED SKY DOME SHADER (Preetham + Clouds + Night/Moon/MilkyWay/Glow)   *
 * ========================================================================== */

interface SkyUniformBag {
  uSkyExposure: { value: number };
  uNightFactor: { value: number };
  uMoonDirection: { value: THREE.Vector3 };
  uMoonIllum: { value: number };
  uLightPollution: { value: number };
  uCityGlowDir: { value: THREE.Vector2 };
  uHorizonGlowStrength: { value: number };
  uGoldenDust: { value: number };
  uOvercast: { value: number };
  uCelestialInv: { value: THREE.Matrix3 };
  uGalCenter: { value: THREE.Vector3 };
  uGalEast: { value: THREE.Vector3 };
  uGalNorth: { value: THREE.Vector3 };
}

function patchSkyDomeShader(skyMesh: Sky, isVisualDome: boolean): SkyUniformBag {
  const { galCenter, galEast, galNorth } = getGalacticBasis();
  const bag: SkyUniformBag = {
    uSkyExposure: { value: 0.22 },
    uNightFactor: { value: 0.0 },
    uMoonDirection: { value: new THREE.Vector3(0, 0.5, 0.866) },
    uMoonIllum: { value: 0.8 },
    uLightPollution: { value: 0.5 },
    uCityGlowDir: { value: new THREE.Vector2(0, 1) },
    uHorizonGlowStrength: { value: 0.6 },
    uGoldenDust: { value: 0.0 },
    uOvercast: { value: 0.0 },
    uCelestialInv: { value: new THREE.Matrix3() },
    uGalCenter: { value: galCenter },
    uGalEast: { value: galEast },
    uGalNorth: { value: galNorth },
  };

  const mat = skyMesh.material as THREE.ShaderMaterial;
  Object.assign(mat.uniforms, bag);

  const extraUniformsGLSL = /* glsl */ `
    uniform float uSkyExposure;
    uniform float uNightFactor;
    uniform vec3 uMoonDirection;
    uniform float uMoonIllum;
    uniform float uLightPollution;
    uniform vec2 uCityGlowDir;
    uniform float uHorizonGlowStrength;
    uniform float uGoldenDust;
    uniform float uOvercast;
    uniform mat3 uCelestialInv;
    uniform vec3 uGalCenter;
    uniform vec3 uGalEast;
    uniform vec3 uGalNorth;
  `;

  // Inject night skyglow, moon atmospheric scatter, golden dust rim, analytical
  // Milky Way band (on visual dome only), and moon/city-lit clouds.
  const preCloudHook = /* glsl */ `
    vec3 texColor = ( Lin + L0 ) * 0.04 + sundiscColor * ( 1.0 - uOvercast * 0.92 ) + vec3( 0.0, 0.0003, 0.00075 );

    // Golden-hour rim-lit Aravalli dust band near the horizon around the sun
    if ( uGoldenDust > 0.001 && direction.y > -0.08 ) {
      float hBand = exp( -max( 0.0, direction.y ) * 11.5 );
      float sunFwd = pow( clamp( cosTheta * 0.5 + 0.5, 0.0, 1.0 ), 4.2 );
      vec3 dustGold = vec3( 1.32, 0.56, 0.19 ) * uGoldenDust * hBand * ( 0.22 + 0.88 * sunFwd );
      texColor += dustGold / max( uSkyExposure, 0.10 ) * 0.065;
    }

    // Monsoon overcast sky desaturation & authentic cool slate-grey lift
    if ( uOvercast > 0.001 ) {
      float dayLuma = dot( texColor, vec3( 0.2126, 0.7152, 0.0722 ) );
      vec3 monsoonTint = mix( vec3( 0.004, 0.006, 0.010 ), vec3( 0.44, 0.49, 0.52 ), 1.0 - uNightFactor );
      texColor = mix( texColor, vec3( dayLuma ) * 0.58 + monsoonTint * 0.52, uOvercast * 0.66 );
    }

    // Smooth below-horizon ground-haze fade so low-sun horizons never show a harsh red/dark seam
    if ( direction.y < 0.0 ) {
      float below = clamp( -direction.y * 8.0, 0.0, 1.0 );
      vec3 belowTint = mix( vec3( 0.28, 0.22, 0.19 ), vec3( 0.006, 0.009, 0.018 ), uNightFactor );
      texColor = mix( texColor, belowTint / max( uSkyExposure, 0.12 ) * 0.35, below * 0.72 );
    }

    // Night atmosphere: deep velvet zenith, moonlit scatter, Jaipur sodium city-glow dome,
    // and analytical Milky Way river (zero textures) in clear Aravalli dark skies.
    if ( uNightFactor > 0.001 ) {
      float upY = max( 0.0, direction.y );
      // Base dark-sky zenith-to-horizon deep indigo gradient
      vec3 nightZenith = vec3( 0.0022, 0.0044, 0.0130 );
      vec3 nightHoriz = vec3( 0.0095, 0.0155, 0.0320 );
      vec3 nightBase = mix( nightHoriz, nightZenith, pow( upY, 0.48 ) );

      // Subtle cool silver-blue moonlight Rayleigh scatter around the Moon
      float moonUp = smoothstep( -0.05, 0.22, uMoonDirection.y );
      float moonCos = max( 0.0, dot( direction, uMoonDirection ) );
      float moonHalo = pow( moonCos, 18.0 ) * 0.055 + pow( moonCos, 3.0 ) * 0.010;
      vec3 moonScatter = vec3( 0.36, 0.48, 0.72 ) * moonHalo * uMoonIllum * moonUp * ( 1.0 - uOvercast * 0.5 );

      // Directional Jaipur sodium-vapor light-pollution dome (warm amber horizon, dark smoky zenith)
      vec2 dirXZ = normalize( direction.xz + vec2( 1e-5 ) );
      float towardCity = clamp( dot( dirXZ, uCityGlowDir ) * 0.5 + 0.5, 0.0, 1.0 );
      float domeReach = mix( 10.5, 4.4, uLightPollution );
      float horizCurve = exp( -upY * domeReach );
      float dirMask = mix( 0.18 + 0.82 * pow( towardCity, 2.4 ), 1.0, uLightPollution * 0.82 );
      vec3 cityDome = vec3( 0.095, 0.044, 0.015 ) * horizCurve * dirMask * uHorizonGlowStrength * ( 0.30 + 0.85 * uLightPollution );
      // Subtle smoky-navy zenith wash inside the city (reduces contrast without turning sky brown)
      vec3 cityZenithWash = vec3( 0.012, 0.011, 0.016 ) * uLightPollution * ( 1.0 - horizCurve );

      // Analytical Milky Way band (visible only on clear dark nights over Aravalli wilderness)
      vec3 mwGlow = vec3( 0.0 );
      ${
        isVisualDome
          ? /* glsl */ `
      float darkSkyVis = uNightFactor * ( 1.0 - smoothstep( 0.15, 0.68, uLightPollution ) ) * ( 1.0 - uOvercast * 0.9 ) * ( 1.0 - uMoonIllum * moonUp * 0.36 );
      if ( darkSkyVis > 0.01 && upY > 0.03 ) {
        vec3 eqDir = uCelestialInv * direction;
        float galB = asin( clamp( dot( eqDir, uGalNorth ), -1.0, 1.0 ) );
        float galL = atan( dot( eqDir, uGalEast ), dot( eqDir, uGalCenter ) );
        float band = exp( -( galB * galB ) / 0.042 );
        float coreBulge = 0.62 + 0.38 * cos( galL );
        // Organic cloudiness & dark Great Rift dust lane via Sky.js noise()
        vec2 mwUV = vec2( galL * 2.4, galB * 6.8 );
        float mwCloud = 0.62 + 0.38 * fbm( mwUV, 0.0 );
        float rift = exp( -pow( ( galB - 0.012 ) / 0.052, 2.0 ) ) * smoothstep( -0.18, 0.42, noise( mwUV * 1.5 + vec2( 3.1, 1.7 ) ) );
        float mwIntensity = band * coreBulge * clamp( mwCloud, 0.25, 1.35 ) * ( 1.0 - 0.66 * rift );
        float airmassFade = smoothstep( 0.03, 0.20, upY );
        vec3 mwTint = mix( vec3( 0.46, 0.57, 0.84 ), vec3( 0.72, 0.66, 0.56 ), clamp( coreBulge - 0.42, 0.0, 0.5 ) );
        mwGlow = mwTint * mwIntensity * 0.125 * darkSkyVis * airmassFade;
      }`
          : ""
      }

      texColor = mix( texColor, nightBase + moonScatter + cityDome + cityZenithWash + mwGlow, uNightFactor );
    }
  `;

  // Enhance cloud lighting so clouds obey golden hour warmth, monsoon slate grey,
  // night moonlight silver rims, AND warm city light-pollution underglow.
  const enhancedCloudBlock = /* glsl */ `
        vec3 cloudColor = skyAmbient + sunColor * shade;
        cloudColor += sunColor * silver * edge * 0.65;
        // Golden-hour warm apricot/rose tint on cloud rims & undersides
        cloudColor += vec3( 0.42, 0.18, 0.06 ) * uGoldenDust * ( 0.35 + 0.85 * silver * edge );
        cloudColor *= max( dayFactor, 0.02 );

        // Night cloud lighting: moonlight silver rim + warm city light-pollution underglow
        if ( uNightFactor > 0.01 ) {
          float moonUpC = smoothstep( -0.05, 0.22, uMoonDirection.y );
          float moonCosC = clamp( dot( direction, uMoonDirection ), -1.0, 1.0 );
          float moonSilver = clamp( 0.51 / pow( 1.49 - moonCosC * 1.4, 1.5 ), 0.0, 2.5 );
          vec3 moonCloud = vec3( 0.022, 0.030, 0.048 ) * shade + vec3( 0.045, 0.060, 0.095 ) * moonSilver * edge;
          moonCloud *= uMoonIllum * moonUpC;
          vec3 cityUnderglow = vec3( 0.055, 0.028, 0.011 ) * uLightPollution * ( 0.45 + 0.55 * ( 1.0 - shade ) );
          cloudColor = mix( cloudColor, vec3( 0.005, 0.007, 0.013 ) + moonCloud + cityUnderglow, uNightFactor );
        }

        // Monsoon overcast clouds: brooding slate-grey underbellies
        if ( uOvercast > 0.01 ) {
          vec3 rainCloudDay = mix( vec3( 0.18, 0.21, 0.23 ), vec3( 0.46, 0.50, 0.53 ), shade );
          vec3 rainCloudNight = vec3( 0.008, 0.010, 0.016 ) + vec3( 0.025, 0.014, 0.006 ) * uLightPollution;
          vec3 rainCloud = mix( rainCloudDay, rainCloudNight, uNightFactor );
          cloudColor = mix( cloudColor, rainCloud, uOvercast * 0.78 );
        }
  `;

  let frag = extraUniformsGLSL + "\n" + mat.fragmentShader;
  frag = frag.replace(
    "vec3 texColor = ( Lin + L0 ) * 0.04 + sundiscColor + vec3( 0.0, 0.0003, 0.00075 );",
    preCloudHook,
  );
  frag = frag.replace(
    /vec3 cloudColor = skyAmbient \+ sunColor \* shade;[\s\S]*?cloudColor \*= max\( dayFactor, 0\.03 \);/,
    enhancedCloudBlock,
  );
  frag = frag.replace(
    "gl_FragColor = vec4( texColor, 1.0 );",
    "gl_FragColor = vec4( texColor * uSkyExposure, 1.0 );",
  );

  mat.fragmentShader = frag;
  mat.needsUpdate = true;
  return bag;
}

/* ========================================================================== *
 *  PROCEDURAL PHASE-ACCURATE MOON MESH + HALO (zero external textures)       *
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

  // Radius 86 m at 4200 m distance (~2.35° visual diameter — cinematic & readable maria)
  const geo = new THREE.SphereGeometry(86, 36, 28);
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
        for ( int i = 0; i < 4; i++ ) {
          v += a * noise3( p );
          p = p * 2.05 + vec3( 1.7, 3.2, 2.1 );
          a *= 0.5;
        }
        return v;
      }

      void main() {
        vec3 N = normalize( vNormalWorld );
        vec3 V = normalize( vViewDir );
        vec3 L = normalize( uSunDir );

        // Procedural lunar maria (dark basaltic plains) + bright highland regolith
        float mare = fbm3( vObjPos * 2.6 + vec3( 0.8, -0.4, 1.2 ) );
        float crater = fbm3( vObjPos * 9.5 + vec3( 4.1, 1.3, -2.5 ) );
        float mareMask = smoothstep( 0.44, 0.64, mare );
        vec3 highland = vec3( 0.88, 0.87, 0.84 );
        vec3 maria = vec3( 0.46, 0.48, 0.51 );
        vec3 albedo = mix( highland, maria, mareMask ) * ( 0.88 + 0.24 * crater );

        // Lommel-Seeliger lunar regolith reflectance (flat full-moon brightness + crisp terminator)
        float NdotL = dot( N, L );
        float NdotV = max( 0.05, dot( N, V ) );
        float litMask = smoothstep( -0.04, 0.06, NdotL );
        float ls = max( 0.0, NdotL ) / ( max( 0.0, NdotL ) + NdotV * 0.65 );
        float lit = litMask * pow( ls, 0.55 ) * 1.42;

        // Subtle cool earthshine on the unlit limb
        vec3 earthshineCol = vec3( 0.24, 0.32, 0.48 ) * uEarthshine * ( 1.0 - litMask );

        // Soft edge anti-aliasing
        float limb = smoothstep( 0.0, 0.14, NdotV );
        vec3 col = ( albedo * lit * uHorizonTint + albedo * earthshineCol );
        float alpha = limb * uOpacity * clamp( litMask + uEarthshine * 3.5, 0.0, 1.0 );
        gl_FragColor = vec4( col, alpha );
      }
    `,
  });

  const mesh = new THREE.Mesh(geo, mat);
  mesh.frustumCulled = false;
  mesh.renderOrder = 2;
  group.add(mesh);

  // Soft atmospheric lunar corona / halo (billboarded toward camera)
  const haloGeo = new THREE.PlaneGeometry(520, 520);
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
        float glow = exp( -d * d * 5.5 ) * 0.65 + exp( -d * 3.2 ) * 0.35;
        glow *= smoothstep( 1.0, 0.2, d );
        gl_FragColor = vec4( uColor * glow * uOpacity, glow * uOpacity );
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
 *  REAL J2000 INSTANCED-POINT STARFIELD (zero textures, 1 draw call)         *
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

      void main() {
        // Rotate J2000 equatorial unit vector into Jaipur horizontal frame
        vec3 hDir = normalize( uCelestialMatrix * position );

        // Cull stars below horizon cleanly
        if ( hDir.y < 0.015 || uNightFactor < 0.01 ) {
          vAlpha = 0.0;
          vColor = vec3( 0.0 );
          gl_Position = vec4( 2.0, 2.0, 2.0, 1.0 );
          gl_PointSize = 0.0;
          return;
        }

        // Magnitude visibility cutoff against Jaipur light-pollution limiting magnitude
        float magMargin = uLimitingMag - aMag;
        float magVis = smoothstep( -0.45, 0.95, magMargin );
        if ( aLayer > 0.5 ) {
          magVis *= uMilkyWayVis;
        }

        // Atmospheric extinction near horizon (high airmass)
        float airmass = smoothstep( 0.015, 0.16, hDir.y );

        // Subtle atmospheric scintillation (twinkling): stronger near horizon, calm at zenith
        float scintAmp = mix( 0.24, 0.06, smoothstep( 0.05, 0.45, hDir.y ) ) * ( 1.0 - aLayer * 0.8 );
        float twinkle = 1.0 + scintAmp * sin( uTime * ( 2.2 + fract( aPhase * 3.7 ) * 2.6 ) + aPhase );

        // Pogson magnitude-to-flux curve tuned for crisp dark-sky readability
        float flux = clamp( pow( 10.0, -0.20 * ( aMag - 1.6 ) ), 0.18, 2.4 );
        if ( aLayer > 0.5 ) {
          flux = clamp( pow( 10.0, -0.18 * ( aMag - 4.4 ) ) * 0.58, 0.16, 0.65 );
        }

        // Overcast attenuation (monsoon clouds hide almost all stars)
        float weatherVis = 1.0 - uOvercast * 0.94;

        vAlpha = clamp( magVis * airmass * uNightFactor * weatherVis * flux * twinkle, 0.0, 1.75 );
        vColor = aColor;

        vec3 worldOffset = hDir * uRadius;
        vec4 mvPosition = modelViewMatrix * vec4( worldOffset, 1.0 );
        gl_Position = projectionMatrix * mvPosition;

        // Point size: bright constellation stars jewel-like, faint stars crisp pinpoints
        float baseSize = aLayer > 0.5
          ? mix( 1.7, 2.6, clamp( ( 6.2 - aMag ) / 1.5, 0.0, 1.0 ) )
          : mix( 2.0, 6.2, clamp( ( 4.8 - aMag ) / 6.0, 0.0, 1.0 ) );
        gl_PointSize = clamp( baseSize * uPixelRatio, 1.5, 9.5 );
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec3 vColor;
      varying float vAlpha;

      void main() {
        if ( vAlpha <= 0.004 ) discard;
        vec2 c = gl_PointCoord - 0.5;
        float r2 = dot( c, c );
        if ( r2 > 0.25 ) discard;
        // Crisp Airy-disc core + delicate diffraction halo (zero textures)
        float core = exp( -r2 * 18.0 );
        float halo = exp( -r2 * 6.5 ) * 0.42;
        float energy = ( core + halo ) * vAlpha;
        // Slightly whiten the very center of bright stars for realistic photographic read
        vec3 col = mix( vColor, vec3( 1.0 ), core * 0.45 );
        gl_FragColor = vec4( col * energy, clamp( energy, 0.0, 1.0 ) );
      }
    `,
  });

  const points = new THREE.Points(geo, mat);
  points.name = "jaipurStarfield";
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

export function createSkySystem(scene: THREE.Scene, sunAltitude: THREE.Vector3): SkySystem {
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

  const hemi = new THREE.HemisphereLight(0xffd4a3, 0x3b2a1e, 0.62);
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
  let shadowsRequested = true;
  let cloudClock = 0;

  const DEFAULT_FOG_DENSITY = LOOK_PRESETS.fogDensity;
  let currentFogScale = 1.0;
  let userFogBase = DEFAULT_FOG_DENSITY;
  let lastWrittenFog = -1;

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
      0x090e1c,
      lpSample.level,
      atmosphereMode,
      state.fogColor,
    );

    currentFogScale = atm.fogScale;
    state.fogDensity = DEFAULT_FOG_DENSITY * currentFogScale;

    // 8. Apply to Three.js lights & fog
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
      bag.uMoonDirection.value.copy(state.moonDir);
      bag.uMoonIllum.value = state.moonIllumination;
      bag.uLightPollution.value = lpSample.level;
      bag.uCityGlowDir.value.set(lpSample.cityGlowDirX, lpSample.cityGlowDirZ);
      bag.uHorizonGlowStrength.value = lpSample.horizonGlowStrength;
      bag.uGoldenDust.value = atm.goldenDust;
      bag.uOvercast.value = atm.overcast;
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
    if (typeof window !== "undefined") {
      starfield.uniforms.uPixelRatio.value = Math.min(window.devicePixelRatio || 1, 2);
    }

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

  function updateShadow(camera: THREE.Camera) {
    // Re-apply elevation-aware fog scaling if engine.ts reset fog.density
    if (scene.fog instanceof THREE.FogExp2) {
      if (Math.abs(scene.fog.density - lastWrittenFog) > 1e-9) {
        userFogBase = scene.fog.density;
        lastWrittenFog = userFogBase * currentFogScale;
        scene.fog.density = lastWrittenFog;
      }
    }

    // Target ahead of the camera
    camera.getWorldDirection(sunAltitude);
    const targetX = camera.position.x + sunAltitude.x * 120;
    const targetZ = camera.position.z + sunAltitude.z * 120;
    // Texel snapping in light space to stop shadow shimmer
    const mapSize = sun.shadow.mapSize.x;
    const worldUnitsPerTexel = (LOOK_PRESETS.shadow.boxHalfM * 2) / mapSize;
    const dir = state.sunDir;
    const up = Math.abs(dir.y) > 0.99 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0);
    const right = new THREE.Vector3().crossVectors(up, dir).normalize();
    const trueUp = new THREE.Vector3().crossVectors(dir, right).normalize();
    const rx =
      Math.round((right.x * targetX + right.y * camera.position.y + right.z * targetZ) / worldUnitsPerTexel) *
      worldUnitsPerTexel;
    const ry =
      Math.round((trueUp.x * targetX + trueUp.y * camera.position.y + trueUp.z * targetZ) / worldUnitsPerTexel) *
      worldUnitsPerTexel;
    const snappedX = right.x * rx + trueUp.x * ry;
    const snappedY = right.y * rx + trueUp.y * ry;
    const snappedZ = right.z * rx + trueUp.z * ry;
    sunTarget.position.set(snappedX, snappedY, snappedZ);
    sun.position.set(snappedX + dir.x * 600, snappedY + dir.y * 600, snappedZ + dir.z * 600);
    sun.shadow.camera.updateProjectionMatrix();
  }

  function updateEnvironment(renderer: THREE.WebGLRenderer, targetScene: THREE.Scene) {
    if (!environmentDirty) return;
    environmentDirty = false;
    lastEnvHours = lastTimeHours;
    lastEnvMode = atmosphereMode;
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
    shadowsRequested = on;
    const nightMoonCanShadow = state.nightFactor < 0.65 || state.moonLightFactor >= 0.16;
    sun.castShadow = on && nightMoonCanShadow;
  }

  function dispose() {
    starfield.dispose();
    moonObj.dispose();
    sky.geometry.dispose();
    sky.material.dispose();
    envSky.geometry.dispose();
    envSky.material.dispose();
    if (envRT) envRT.dispose();
    scene.remove(group);
    scene.remove(sunTarget);
    envRT = null;
  }

  // Initial fog
  scene.fog = new THREE.FogExp2(0xdba076, LOOK_PRESETS.fogDensity);

  const system: SkySystem = {
    group,
    sun,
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
    dispose,
  };

  setTimeOfDay(17.5); // Golden hour default
  return system;
}
