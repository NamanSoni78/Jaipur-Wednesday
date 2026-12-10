/**
 * presets.ts — /objectlab lighting presets.
 *
 * Values are COPIED from src/engine/sky.ts (LOOK_PRESETS anchors) and its
 * sunDirection() math — NOT imported, because objectlab must stay
 * self-contained with zero engine dependencies (Task-B contract).
 * Keep in sync when the engine look-dev changes:
 *
 *   DAY    anchor t=12.0 — LOOK_PRESETS.anchors[2]
 *   GOLDEN anchor t=17.5 — LOOK_PRESETS.anchors[3]
 *   NIGHT  anchor t=22.0 — LOOK_PRESETS.anchors[5] (moon light)
 *
 * Sun/moon azimuth+elevation recomputed with the sky.ts sunDirection()
 * formula (sunriseH=6, sunsetH=18.5, maxElevDeg=58, moonElevDeg=35;
 * compass north = −Z, east = +X). Renderer settings mirror engine.ts:
 * ACESFilmicToneMapping, PCFShadowMap (objectlab uses PCFSoftShadowMap for
 * close-up object QA — deviation noted in the Part-1 report).
 */

export type LightPresetId = "day" | "golden" | "night";

export interface LabLightPreset {
  id: LightPresetId;
  label: string;
  /** directional light color (NIGHT = moonlight 0x5d79c4) */
  sun: string;
  sunI: number;
  hemiSky: string;
  hemiGround: string;
  hemiI: number;
  fog: string;
  /** scene.background == fog color (engine couples fog to the sky horizon) */
  bg: string;
  exposure: number;
  /** sun/moon elevation & azimuth in degrees (sky.ts sunDirection math) */
  elevDeg: number;
  azDeg: number;
  /** sodium streetlight color near the stage (NIGHT only, engine pool values) */
  streetlight?: string;
  streetlightI?: number;
}

export const LIGHT_PRESETS: Record<LightPresetId, LabLightPreset> = {
  day: {
    id: "day",
    label: "DAY",
    sun: "#fff9ee",
    sunI: 3.3,
    hemiSky: "#8ec2ea",
    hemiGround: "#5c4033",
    hemiI: 0.9,
    fog: "#9ec6e4",
    bg: "#9ec6e4",
    exposure: 1.12,
    elevDeg: 57.89, // sin(pi*0.48)*58 at t=12.0
    azDeg: 176.4, // 90 + 0.48*180
  },
  golden: {
    id: "golden",
    label: "GOLDEN",
    sun: "#ffcb96",
    sunI: 3.0,
    hemiSky: "#ffd8b0",
    hemiGround: "#3b2c22",
    hemiI: 0.62,
    fog: "#dba076",
    bg: "#dba076",
    exposure: 1.05,
    elevDeg: 14.42, // sin(pi*0.92)*58 at t=17.5
    azDeg: 255.6, // 90 + 0.92*180
  },
  night: {
    id: "night",
    label: "NIGHT",
    // moon color + hemi floor from engine.ts:239-241 (NIGHT_MOON_COLOR 0x7392d6,
    // NIGHT_HEMI_SKY 0x34446a, NIGHT_HEMI_GROUND 0x241b14 — V0.15 "no pure
    // black" night review); anchor intensities from sky.ts t=22.0.
    sun: "#7392d6",
    sunI: 0.55,
    hemiSky: "#34446a",
    hemiGround: "#241b14",
    hemiI: 0.22,
    fog: "#0b1022",
    bg: "#0b1022",
    exposure: 0.7,
    elevDeg: 35.0, // moonElevDeg at t=22.0
    azDeg: 324.78, // 270 + (3.5/11.5)*180
    // one sodium streetlight near the stage (engine.ts:244-249 pool constants:
    // STREETLIGHT_COLOR 0xffb85c, peak 30, decay 1.6, distance 28) so objects
    // stay readable at night while emissive materials still pop.
    streetlight: "#ffb85c",
    streetlightI: 30,
  },
};

/** sky.ts sunDirection(): dir = (sin az · cos el, sin el, −cos az · cos el). */
export function sunDirection(preset: LabLightPreset): [number, number, number] {
  const az = (preset.azDeg * Math.PI) / 180;
  const el = (preset.elevDeg * Math.PI) / 180;
  return [Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)];
}
