/**
 * sky.ts — day-night system (SPEC-ENGINE §4).
 *
 * PROVEN anchor values below are copied verbatim from the spec — they were
 * tuned and approved in the prototype session; do not guess replacements.
 * Everything interpolates between anchors (colors lerped in linear space).
 *
 * All look-dev tunables live in LOOK_PRESETS so the orchestrator can
 * re-grade from one place.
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
}

/** PROVEN VALUES (SPEC-ENGINE §4) + per-anchor sky params (tunable). */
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
    { t: 6.2, sunColor: 0xffb98a, sunI: 1.6, hemiSky: 0xe8c4a8, hemiGround: 0x3a2c24, hemiI: 0.5, fogColor: 0xd0a890, exposure: 0.95, bloom: 0.3, windowsI: 0.9, lightsI: 1.6, turbidity: 6.5, rayleigh: 2.0 },
    { t: 12.0, sunColor: 0xfff9ee, sunI: 3.3, hemiSky: 0xbad8f0, hemiGround: 0x5c4033, hemiI: 0.9, fogColor: 0xbad8f0, exposure: 1.15, bloom: 0.12, windowsI: 0, lightsI: 0, turbidity: 3.5, rayleigh: 1.1 },
    { t: 17.5, sunColor: 0xffcb96, sunI: 3.0, hemiSky: 0xffe2be, hemiGround: 0x3b2c22, hemiI: 0.62, fogColor: 0xdca078, exposure: 1.05, bloom: 0.22, windowsI: 0.45, lightsI: 0.4, turbidity: 6, rayleigh: 1.8 },
    { t: 19.8, sunColor: 0xff9a5c, sunI: 1.8, hemiSky: 0xf0b48c, hemiGround: 0x33241c, hemiI: 0.45, fogColor: 0xc98a6a, exposure: 0.95, bloom: 0.38, windowsI: 1.4, lightsI: 2.6, turbidity: 7.5, rayleigh: 2.2 },
    { t: 22.0, sunColor: 0x5d79c4, sunI: 0.55, hemiSky: 0x1a2340, hemiGround: 0x0d0f18, hemiI: 0.22, fogColor: 0x0b1022, exposure: 0.7, bloom: 0.65, windowsI: 2.0, lightsI: 4.8, turbidity: 2, rayleigh: 0.08 },
  ],
  sun: { maxElevDeg: 58, moonElevDeg: 35, sunriseH: 6, sunsetH: 18.5 },
  shadow: { boxHalfM: 130, farM: 1200, bias: -0.00035, normalBias: 0.02 },
  bloom: { radius: 0.5, threshold: 0.9 },
  gtao: { radius: 1.8, distanceExponent: 1.6, thickness: 1.1, blendIntensity: 0.65 },
  envIntensity: 0.85,
  fogDensity: 0.00016,
};

export interface SkyState {
  sunDir: THREE.Vector3;
  sunColor: THREE.Color;
  sunI: number;
  hemiSky: THREE.Color;
  hemiGround: THREE.Color;
  hemiI: number;
  fogColor: THREE.Color;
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

function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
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
    const frac = hours >= sunsetH ? (hours - sunsetH) / (24 - sunsetH + sunriseH) : (hours + (24 - sunsetH)) / (24 - sunsetH + sunriseH);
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
  // night: mirror the before-sunrise / after-sunset split, dip the sun
  // under the horizon and keep sweeping the azimuth (90 -> 270 day sweep
  // continues W -> N -> E, same convention as the moon branch above)
  const nightSpan = 24 - sunsetH + sunriseH;
  const frac = hours >= sunsetH
    ? (hours - sunsetH) / nightSpan
    : (hours + (24 - sunsetH)) / nightSpan;
  const azimuthDeg = 270 + frac * 180;
  const elevationDeg = -Math.sin(Math.PI * frac) * maxElevDeg * 0.55;
  const az = (azimuthDeg * Math.PI) / 180;
  const el = (elevationDeg * Math.PI) / 180;
  out.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el));
  return { elevationDeg };
}

export function createSkySystem(scene: THREE.Scene, sunAltitude: THREE.Vector3): SkySystem {
  const group = new THREE.Group();
  group.name = "skySystem";
  scene.add(group);

  // --- Sky dome (three/addons Sky) ---
  const sky = new Sky();
  sky.scale.setScalar(450000);
  (sky.material.uniforms.showSunDisc.value as number) = 1;
  group.add(sky);

  // dedicated env scene: same sky parameters, rendered into PMREM
  const envScene = new THREE.Scene();
  const envSky = new Sky();
  envSky.scale.setScalar(450000);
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

  // --- stars (2000 pts, radius 3500 dome, opacity = night factor) ---
  const starGeo = new THREE.BufferGeometry();
  const starPos = new Float32Array(2000 * 3);
  for (let i = 0; i < 2000; i++) {
    const u = Math.random();
    const v = Math.random() * 0.9 + 0.05; // keep above horizon-ish
    const theta = u * Math.PI * 2;
    const phi = Math.acos(2 * v - 1);
    const r = 3500;
    starPos[i * 3] = r * Math.sin(phi) * Math.cos(theta);
    starPos[i * 3 + 1] = Math.abs(r * Math.cos(phi)) + 60;
    starPos[i * 3 + 2] = r * Math.sin(phi) * Math.sin(theta);
  }
  starGeo.setAttribute("position", new THREE.BufferAttribute(starPos, 3));
  const starMat = new THREE.PointsMaterial({
    color: 0xdfe8ff,
    size: 2.2,
    sizeAttenuation: false,
    transparent: true,
    opacity: 0,
    depthWrite: false,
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

  const tmpColor = new THREE.Color();
  const tmpSkySun = new THREE.Vector3(); // real sun (skySunDirection) scratch

  function setTimeOfDay(hours: number) {
    const { a, b, t } = anchorAt(hours);
    state.sunColor.setHex(a.sunColor).lerp(tmpColor.setHex(b.sunColor), t);
    state.sunI = lerp(a.sunI, b.sunI, t);
    state.hemiSky.setHex(a.hemiSky).lerp(tmpColor.setHex(b.hemiSky), t);
    state.hemiGround.setHex(a.hemiGround).lerp(tmpColor.setHex(b.hemiGround), t);
    state.hemiI = lerp(a.hemiI, b.hemiI, t);
    state.fogColor.setHex(a.fogColor).lerp(tmpColor.setHex(b.fogColor), t);
    state.exposure = lerp(a.exposure, b.exposure, t);
    state.bloom = lerp(a.bloom, b.bloom, t);
    state.windowsI = lerp(a.windowsI, b.windowsI, t);
    state.lightsI = lerp(a.lightsI, b.lightsI, t);
    const turbidity = lerp(a.turbidity, b.turbidity, t);
    const rayleigh = lerp(a.rayleigh, b.rayleigh, t);

    // light vector keeps the moon-at-night behavior (sun + shadows);
    // the dome + env bake get the REAL sun (BUG-0004)
    sunDirection(hours, state.sunDir);
    const realSun = skySunDirection(hours, tmpSkySun);
    state.isNight = realSun.elevationDeg <= 0;
    // night factor: 0 by day, 1 deep night, smooth across dusk/dawn
    state.nightFactor = THREE.MathUtils.clamp((-realSun.elevationDeg + 4) / 10, 0, 1);

    // apply to scene objects
    sun.color.copy(state.sunColor);
    sun.intensity = state.sunI;
    hemi.color.copy(state.hemiSky);
    hemi.groundColor.copy(state.hemiGround);
    hemi.intensity = state.hemiI;
    if (scene.fog instanceof THREE.FogExp2) {
      scene.fog.color.copy(state.fogColor);
      scene.fog.density = DEFAULT_FOG_DENSITY;
    }
    starMat.opacity = state.nightFactor * 0.9;

    for (const s of [sky, envSky]) {
      const u = s.material.uniforms;
      u.turbidity.value = turbidity;
      u.rayleigh.value = rayleigh;
      u.mieCoefficient.value = 0.005;
      u.mieDirectionalG.value = 0.8;
      (u.sunPosition.value as THREE.Vector3).copy(tmpSkySun).multiplyScalar(1000);
    }

    if (Math.abs(hours - lastEnvHours) > 0.25) {
      environmentDirty = true;
    }
    lastTimeHours = hours;
  }

  function updateShadow(camera: THREE.Camera) {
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
    const rx = Math.round((right.x * targetX + right.y * camera.position.y + right.z * targetZ) / worldUnitsPerTexel) * worldUnitsPerTexel;
    const ry = Math.round((trueUp.x * targetX + trueUp.y * camera.position.y + trueUp.z * targetZ) / worldUnitsPerTexel) * worldUnitsPerTexel;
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
