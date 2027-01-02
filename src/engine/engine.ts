import { trackShadowWork } from "./shadowWork";
import { houseVisit } from "./houseVisit";
/**
 * engine.ts — orchestrator (SPEC-ENGINE §1/§3/§4).
 *
 * Owns renderer / scene / camera / loop / resize / dispose, a tiny typed
 * event bus (progress / stats / ready / error / lock / timeOfDay /
 * teleportEnd / introDone), live-apply settings (no canvas remount), the
 * day-night relight pipeline, and the Jal Mahal intro dolly.
 *
 * No React here — HUD components subscribe to the bus (stats throttled to
 * 4 Hz, never per-frame setState).
 */

import * as THREE from "three";
import {
  DEFAULT_SETTINGS,
  QUALITY_TIERS,
  SETTINGS_KEY,
  type BenchReport,
  type QualityTier,
  type BenchSample,
  type EngineEvent,
  type EngineEventMap,
  type EngineSettings,
  type HudStats,
  type LabParams,
  type Landmark,
} from "./types";
import { loadWorldFiles, resolveUrl, worldToLatLon } from "./manifest";
import { createFrameMeter } from "./performance";
import { ResolutionGovernor } from "./resolution";
import { getDelivery, loadKernel } from "@/wasm/runtime";
import { BatchVisibility } from "../game/objects/batchVisibility";
import { PackedCity } from "../game/objects/packedCity";
import { part2Settings } from "../game/objects/part2Loader";
import { TerrainSystem } from "./terrain";
import { AmbientLife } from "../game/life/ambient";
import { Heightfield } from "./heightfield";
import { createMaterialLibrary } from "./materials";
import { createSkySystem, LOOK_PRESETS, type AtmosphereMode, type SkySystem } from "./sky";
import { computeJaipurAnalemma, inspectKeyStars, lunarPhaseName } from "./celestial";
import { createWaterSystem, type WaterSystem } from "./water";
import { ChunkStreamer } from "./chunkStreamer";
import {
  createPostFX,
  type BloomParams,
  type ColorGradeParams,
  type PostFXSystem,
} from "./postfx";
import { createFreeCam, type FreeCamSystem } from "./freeCam";
import { createTeleport, type TeleportSystem } from "./teleport";
import { loadHeroGLBs, type HeroGLBSystem } from "./heroGLB";
import { createMinimap, type MinimapSystem } from "./minimap";
import { createNightLightRig, type NightLightRig } from "./nightLights";
import { updateObjectEmissives } from "../game/objects/interpreter";

/* ---------------- W14 look-dev tables (lighting, bloom, grade) ---------------- */

interface LookAnchor {
  t: number;
  exposure: number;
  sunI: number;
  hemiI: number;
  envI: number;
  aoI: number;
  windowsI: number;
  lightsI: number;
  bloom: BloomParams;
  grade: ColorGradeParams;
}

// P6W1 Fidelity Pass: Directional key commitment, Theme-Bible golden-hour color script
// (warm key / cool fill split, protected pink plaster highlights), clean ACES filmic toe,
// and preserved V0.21 night light-pool readability.
const dayGrade: ColorGradeParams = {
  contrast: 1.09, saturation: 1.06, vibrance: 0.08, grain: 0.0035,
  lift: [0.0, 0.002, 0.008], midTint: [1.01, 1.0, 0.985], gain: [1.04, 1.01, 0.97],
  vignette: 0.085, shadowRecover: 0.07, shoulder: 0.24,
  pinkGuard: 0.18, greenTame: 0.14, warmth: 0.03,
};
const goldGrade: ColorGradeParams = {
  ...dayGrade, contrast: 1.09, saturation: 1.07, vibrance: 0.085, grain: 0.004,
  lift: [-0.002, 0.003, 0.018], midTint: [1.04, 0.995, 0.93], gain: [1.12, 1.00, 0.85],
  vignette: 0.09, shadowRecover: 0.09, shoulder: 0.30,
  pinkGuard: 0.20, greenTame: 0.15, warmth: 0.16,
};
const nightGrade: ColorGradeParams = {
  ...dayGrade, contrast: 1.08, saturation: 1.05, vibrance: 0.06, grain: 0.004,
  lift: [0.010, 0.014, 0.028], midTint: [0.995, 1.0, 1.022], gain: [1.04, 1.01, 0.98],
  vignette: 0.09, shadowRecover: 0.12, shoulder: 0.24,
  pinkGuard: 0.16, greenTame: 0.10, warmth: 0.01,
};
const clearBloom = { strength: 0.14, threshold: 2.15, radius: 0.38, knee: 0.34, maxInput: 4.5 };
const duskBloom = { strength: 0.22, threshold: 1.55, radius: 0.44, knee: 0.36, maxInput: 4.0 };
const nightBloom = { strength: 0.42, threshold: 0.95, radius: 0.40, knee: 0.32, maxInput: 3.5 };
const nightLook: LookAnchor = {
  t: 0, exposure: 1.38, sunI: 0.42, hemiI: 1.15, envI: 0.56, aoI: 0.48,
  windowsI: 1.25, lightsI: 2.05, bloom: nightBloom, grade: nightGrade,
};

// These are solar-elevation keys. The Jaipur ephemeris maps local clock
// time onto them so the onset of dusk follows the season.
export const W14_LOOK_ANCHORS: readonly LookAnchor[] = [
  nightLook,
  { ...nightLook, t: 5.3, exposure: 1.32, hemiI: 1.08, windowsI: 0.92, lightsI: 1.48 },
  { t: 6.3, exposure: 1.02, sunI: 3.15, hemiI: 0.52, envI: 0.36, aoI: 0.72,
    windowsI: 0.30, lightsI: 0.45, bloom: duskBloom, grade: goldGrade },
  { t: 8.5, exposure: 0.98, sunI: 3.95, hemiI: 0.72, envI: 0.46, aoI: 0.74,
    windowsI: 0, lightsI: 0, bloom: clearBloom, grade: dayGrade },
  { t: 12, exposure: 0.96, sunI: 4.20, hemiI: 0.74, envI: 0.48, aoI: 0.75,
    windowsI: 0, lightsI: 0, bloom: clearBloom, grade: dayGrade },
  { t: 16.5, exposure: 0.98, sunI: 3.95, hemiI: 0.68, envI: 0.46, aoI: 0.74,
    windowsI: 0, lightsI: 0, bloom: duskBloom, grade: goldGrade },
  { t: 17.4, exposure: 0.98, sunI: 4.10, hemiI: 0.66, envI: 0.46, aoI: 0.75,
    windowsI: 0.08, lightsI: 0.12, bloom: duskBloom, grade: goldGrade },
  { t: 19.3, exposure: 1.18, sunI: 1.45, hemiI: 0.82, envI: 0.46, aoI: 0.62,
    windowsI: 0.88, lightsI: 1.35, bloom: duskBloom, grade: goldGrade },
  { ...nightLook, t: 21 },
];

function lerpNum(a: number, b: number, t: number): number {
  return a + (b - a) * t;
}

function sampleLook(hours: number): LookAnchor {
  const h = ((hours % 24) + 24) % 24;
  const list = W14_LOOK_ANCHORS;
  let a = list[list.length - 1];
  let b = list[0];
  let t = 0;
  for (let i = 0; i < list.length - 1; i++) {
    if (h >= list[i].t && h <= list[i + 1].t) {
      a = list[i];
      b = list[i + 1];
      t = (h - a.t) / Math.max(1e-4, b.t - a.t);
      break;
    }
  }
  if (h > list[list.length - 1].t) {
    a = list[list.length - 1];
    b = list[0];
    const span = 24 - a.t + b.t;
    t = (h - a.t) / Math.max(1e-4, span);
  }
  // Smoothstep for organic transitions across hour boundaries
  const s = t * t * (3 - 2 * t);
  return {
    t: h,
    exposure: lerpNum(a.exposure, b.exposure, s),
    sunI: lerpNum(a.sunI, b.sunI, s),
    hemiI: lerpNum(a.hemiI, b.hemiI, s),
    envI: lerpNum(a.envI, b.envI, s),
    aoI: lerpNum(a.aoI, b.aoI, s),
    windowsI: lerpNum(a.windowsI, b.windowsI, s),
    lightsI: lerpNum(a.lightsI, b.lightsI, s),
    bloom: {
      strength: lerpNum(a.bloom.strength, b.bloom.strength, s),
      threshold: lerpNum(a.bloom.threshold, b.bloom.threshold, s),
      radius: lerpNum(a.bloom.radius, b.bloom.radius, s),
      knee: lerpNum(a.bloom.knee, b.bloom.knee, s),
      maxInput: lerpNum(a.bloom.maxInput, b.bloom.maxInput, s),
    },
    grade: {
      contrast: lerpNum(a.grade.contrast, b.grade.contrast, s),
      saturation: lerpNum(a.grade.saturation, b.grade.saturation, s),
      lift: [
        lerpNum(a.grade.lift[0], b.grade.lift[0], s),
        lerpNum(a.grade.lift[1], b.grade.lift[1], s),
        lerpNum(a.grade.lift[2], b.grade.lift[2], s),
      ],
      gain: [
        lerpNum(a.grade.gain[0], b.grade.gain[0], s),
        lerpNum(a.grade.gain[1], b.grade.gain[1], s),
        lerpNum(a.grade.gain[2], b.grade.gain[2], s),
      ],
      vignette: lerpNum(a.grade.vignette, b.grade.vignette, s),
      midTint: [
        lerpNum(a.grade.midTint?.[0] ?? 1, b.grade.midTint?.[0] ?? 1, s),
        lerpNum(a.grade.midTint?.[1] ?? 1, b.grade.midTint?.[1] ?? 1, s),
        lerpNum(a.grade.midTint?.[2] ?? 1, b.grade.midTint?.[2] ?? 1, s),
      ],
      shadowRecover: lerpNum(a.grade.shadowRecover ?? 0.14, b.grade.shadowRecover ?? 0.14, s),
      shoulder: lerpNum(a.grade.shoulder ?? 0.18, b.grade.shoulder ?? 0.18, s),
      pinkGuard: lerpNum(a.grade.pinkGuard ?? 0.22, b.grade.pinkGuard ?? 0.22, s),
      greenTame: lerpNum(a.grade.greenTame ?? 0.22, b.grade.greenTame ?? 0.22, s),
      warmth: lerpNum(a.grade.warmth ?? 0.0, b.grade.warmth ?? 0.0, s),
      vibrance: lerpNum(a.grade.vibrance ?? 0.22, b.grade.vibrance ?? 0.22, s),
      grain: lerpNum(a.grade.grain ?? 0.012, b.grade.grain ?? 0.012, s),
    },
  };
}

// Cool upper hemisphere, softer neutral reflected light under awnings.
const NIGHT_HEMI_SKY = new THREE.Color(0x829cd2);
const NIGHT_HEMI_GROUND = new THREE.Color(0x867d82);
const NIGHT_MOON_COLOR = new THREE.Color(0xbdd2ff);

/* ------------------------------ event bus ------------------------------ */

type Handler = (payload: unknown) => void;

class EngineBus {
  private readonly map = new Map<EngineEvent, Set<Handler>>();

  on<K extends EngineEvent>(event: K, fn: (payload: EngineEventMap[K]) => void): () => void {
    let set = this.map.get(event);
    if (!set) {
      set = new Set();
      this.map.set(event, set);
    }
    const handler = fn as unknown as Handler;
    set.add(handler);
    return () => {
      set?.delete(handler);
    };
  }

  emit<K extends EngineEvent>(event: K, payload: EngineEventMap[K]): void {
    const set = this.map.get(event);
    if (!set) return;
    for (const fn of set) {
      try {
        fn(payload);
      } catch (err) {
        console.warn("[engine] listener error", err);
      }
    }
  }

  clear(): void {
    this.map.clear();
  }
}

/* ------------------------------ engine ------------------------------ */

export interface EngineSnapshot {
  heading: number;
  speedKmh: number;
  timeOfDay: number;
  elevation: number;
}

export interface Engine {
  on<K extends EngineEvent>(event: K, fn: (payload: EngineEventMap[K]) => void): () => void;
  start(): void;
  /** CLICK TO ENTER — grabs pointer lock and starts the intro dolly */
  enter(): void;
  skipIntro(): void;
  requestLock(): void;
  exitLock(): void;
  teleportTo(x: number, z: number, hoverM?: number, label?: string): void;
  teleportToLandmark(l: Landmark): void;
  toggleBigMap(): boolean;
  getLandmarks(): Landmark[];
  getSettings(): EngineSettings;
  applySettings(next: EngineSettings): void;
  /** W31: switch quality tier preset (potato | low | high | ultra) */
  applyQualityTier(tier: QualityTier): void;
  /** W14: toggle cinematic color grade pass live */
  setColorGradeEnabled(on: boolean): void;
  getColorGradeEnabled(): boolean;
  /** rAF-smooth reads for HUD widgets (no React state) */
  getSnapshot(): EngineSnapshot;
  dispose(): void;
}

const INTRO_SECONDS = 10;

export async function createEngine(
  canvas: HTMLCanvasElement,
  hudRoot: HTMLElement,
  /** QA Lab URL-param overrides (parsed once in GameShell); absent = defaults */
  lab?: LabParams,
): Promise<Engine> {
  /* ---------------- WebGL2 guard (SPEC-ENGINE §9) ---------------- */
  // W16 (PERF-A): the probe creates the canvas's REAL WebGL2 context
  // (getContext returns the same object for the canvas's lifetime), so the
  // powerPreference hint MUST be set here — the WebGLRenderer constructor
  // below would silently get this same context and its own
  // powerPreference:"high-performance" attribute would be ignored.
  const probe = canvas.getContext("webgl2", {
    alpha: false,
    powerPreference: "high-performance",
  });
  if (!probe) {
    throw new Error("WebGL2 not available on this device or browser.");
  }

  const meter = process.env.NODE_ENV === "development" ? createFrameMeter(probe) : undefined;
  const bus = new EngineBus();
  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: false,
    powerPreference: "high-performance",
    stencil: false,
  });
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.78;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap; // BUG-0002: soft filter on hard edges
  renderer.shadowMap.autoUpdate = false; // W13: throttle shadow redraws to camera/sun/R1 changes
  renderer.shadowMap.needsUpdate = true;
  renderer.info.autoReset = false;
  const shadowWork = trackShadowWork(renderer);

  /* ---------------- GPU adapter string (W16/PERF-A, T2) ----------------
     Surface which adapter the browser actually picked for this context.
     powerPreference:"high-performance" is only a HINT — on dual-GPU laptops
     the OS/browser policy (or Chrome reusing the first context's process)
     can still hand us the integrated adapter. Showing the unmasked renderer
     in the HUD lets the owner verify and fix it in OS settings. */
  const gpuAdapter: string = (() => {
    try {
      const gl = renderer.getContext();
      const dbg = gl.getExtension("WEBGL_debug_renderer_info");
      if (dbg) {
        const r = gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL);
        if (typeof r === "string" && r.trim() !== "") return r.trim();
        const v = gl.getParameter(dbg.UNMASKED_VENDOR_WEBGL);
        if (typeof v === "string" && v.trim() !== "") return v.trim();
      }
      const plain = gl.getParameter(gl.RENDERER);
      return typeof plain === "string" && plain.trim() !== "" ? plain.trim() : "unknown";
    } catch {
      return "unknown";
    }
  })();

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(55, 1, 0.4, 9500);

  /* ---------------- load world data ---------------- */
  const [files, delivery] = await Promise.all([loadWorldFiles(), getDelivery()]);
  const { manifest, atlas, landmarks } = files;
  const [heightfield, materials, cloudPixels] = await Promise.all([Heightfield.load(
    resolveUrl("world/heightmap.bin"),
    manifest.heightmap.res,
    manifest.sizeM,
    delivery,
  ), createMaterialLibrary(atlas, renderer.capabilities.getMaxAnisotropy(), renderer, delivery),
    delivery.wasm ? loadKernel().then((k) => k.cloud_field(0x4a57)).catch(() => undefined) : undefined,
  ]);

  const sky: SkySystem = createSkySystem(scene, new THREE.Vector3(), cloudPixels);
  const water: WaterSystem = createWaterSystem(materials.waterNormal);
  let monsoonOverride: number | undefined;
  // W35: Dravyavati River dry-season (0) vs monsoon (1) toggle via URL param or QA hook
  if (typeof window !== "undefined") {
    const mParam = new URLSearchParams(window.location.search).get("monsoon");
    if (mParam !== null) {
      const mv = Number(mParam);
      if (Number.isFinite(mv)) monsoonOverride = THREE.MathUtils.clamp(mv, 0, 1);
    }
    (window as unknown as Record<string, unknown>).__SET_MONSOON = (v: number) => {
      monsoonOverride = THREE.MathUtils.clamp(Number(v) || 0,0,1);
      terrain.rain.value = monsoonOverride;
      water.setMonsoon(monsoonOverride);
    };
  }

  const heightAt = (x: number, z: number) => heightfield.heightAt(x, z);

  /* ---------------- settings (localStorage) ---------------- */
  let settings: EngineSettings = { ...DEFAULT_SETTINGS, layers: { ...DEFAULT_SETTINGS.layers } };
  try {
    const raw = localStorage.getItem(SETTINGS_KEY);
    if (raw) {
      const saved = JSON.parse(raw) as Partial<EngineSettings>;
      settings = {
        ...settings,
        ...saved,
        layers: { ...settings.layers, ...(saved.layers ?? {}) },
      };
    }
  } catch {
    // corrupt settings: fall back to defaults
  }
  let timeOfDay = settings.timeOfDay;

  /* ---------------- QA Lab overrides (URL params) ----------------
     Pure one-shot overrides applied before any subsystem is created;
     absent params leave the V0.1.0 behavior untouched. pixelRatio is kept
     separate because EngineSettings.pixelRatio is a 1 | 1.5 | 2 union. */
  // W31: parse ?tier=potato|low|high|ultra (from lab or directly from URL)
  const urlTierRaw =
    lab?.tier ??
    (typeof window !== "undefined"
      ? (new URLSearchParams(window.location.search).get("tier")?.toLowerCase() ?? undefined)
      : undefined);
  const initialTier: QualityTier | undefined =
    urlTierRaw === "potato" || urlTierRaw === "low" || urlTierRaw === "high" || urlTierRaw === "ultra"
      ? urlTierRaw
      : settings.qualityTier;
  const activeTierCfg = initialTier ? QUALITY_TIERS[initialTier] : undefined;
  // Reapplying a persisted tier would silently discard the user's sliders.
  if (activeTierCfg && initialTier === urlTierRaw) {
    settings.qualityTier = activeTierCfg.id;
    settings.renderDistance = activeTierCfg.renderDistance;
    settings.pixelRatio = activeTierCfg.pixelRatio;
    settings.shadows = activeTierCfg.shadows;
    settings.shadowMapSize = activeTierCfg.shadowMapSize;
    settings.ao = activeTierCfg.ao;
    settings.bloom = activeTierCfg.bloom;
    settings.smaa = activeTierCfg.smaa;
    settings.lodBias = activeTierCfg.lodBias;
  }

  let labPixelRatio: number | undefined;
  if (lab) {
    if (lab.t !== undefined) {
      settings.timeOfDay = ((lab.t % 24) + 24) % 24;
      timeOfDay = settings.timeOfDay;
    }
    if (lab.rd !== undefined) settings.renderDistance = lab.rd;
    if (lab.fog !== undefined) settings.fogDensity = LOOK_PRESETS.fogDensity * lab.fog;
    if (lab.ao !== undefined) settings.ao = lab.ao;
    if (lab.bloom !== undefined) settings.bloom = lab.bloom;
    if (lab.shadows !== undefined) settings.shadows = lab.shadows;
    if (lab.pr !== undefined) labPixelRatio = lab.pr;
  }


  // W33 celestial/atmosphere URL overrides (read directly so GameShell stays untouched)
  let labPitchDeg: number | undefined;
  let wallCulling = true;
  if (typeof window !== "undefined" && window.location.search) {
    const wq = new URLSearchParams(window.location.search);
    wallCulling = wq.get("occlusion") !== "0";
    if (wq.has("drs") || labPixelRatio !== undefined) settings.dynamicResolution = wq.get("drs") === "1";
    const wMode = wq.get("weather");
    if (wMode === "clear" || wMode === "monsoon" || wMode === "kite_festival") {
      sky.setAtmosphereMode(wMode);
    }
    const doyRaw = wq.get("doy");
    if (doyRaw !== null && doyRaw.trim() !== "" && Number.isFinite(Number(doyRaw))) {
      sky.setDayOfYear(Number(doyRaw));
    }
    const lunarRaw = wq.get("lunar");
    if (lunarRaw !== null && lunarRaw.trim() !== "" && Number.isFinite(Number(lunarRaw))) {
      sky.setLunarPhase(Number(lunarRaw));
    }
    const pitchRaw = wq.get("pitch");
    if (pitchRaw !== null && pitchRaw.trim() !== "" && Number.isFinite(Number(pitchRaw))) {
      labPitchDeg = THREE.MathUtils.clamp(Number(pitchRaw), -80, 85);
    }
  }

  /* ---------------- W34 tiered shadow calibration ---------------- */
  sky.setShadowMapSize(settings.shadowMapSize, activeTierCfg?.shadowBoxHalfM);
  /* ---------------- W34 stratified night-city light rig ---------------- */
  const nightLights: NightLightRig = createNightLightRig(
    scene,
    materials.bulb,
    settings.shadowMapSize,
    heightAt,
  );
  let lastEmissiveUpdateT = -1;

  /* ---------------- streamer ---------------- */
  const packed = part2Settings.enabled
    ? await PackedCity.open(renderer, delivery, settings.qualityTier === "potato")
    : undefined;
  // The visibility kernel works on world-space bounds, independently of
  // whether the recipe catalog came from a delivery pack or JSON.
  const visibility = packed?.visibility ?? (part2Settings.enabled && delivery.wasm
    ? await loadKernel().then(k => new BatchVisibility(new k.Visibility())).catch(() => undefined)
    : undefined);
  // V0.11: hand-authored hero meshes (Mech3D/Blender GLBs). Silent no-op
  // when public/world/heroes/ has no manifest — chunk-data heroes are the
  // baseline system (scripts/pipeline/06_heroes.py).
  const heroesGLB: HeroGLBSystem = loadHeroGLBs(scene, heightfield, delivery.heroes, nightLights.field.phase);

  const terrain = new TerrainSystem(heightfield, scene, materials.ground, canvas.parentElement ?? document.body, nightLights.field, materials.groundLayers, renderer.extensions.has("WEBGL_multi_draw"));
  const life = new AmbientLife(scene, terrain);
  const streamer = new ChunkStreamer(
    scene,
    heightfield,
    manifest,
    atlas,
    materials,
    water,
    settings.layers,
    settings.renderDistance,
    {
      onProgress: (loaded, total) => bus.emit("progress", { loaded, total }),
      onInitialComplete: () => {
        readyFired = true;
        nightLights.markDirty();
        bus.emit("ready", undefined);
      },
    },
    terrain,
    activeTierCfg
      ? {
          lodBias: activeTierCfg.lodBias,
          texTileSize: activeTierCfg.texTileSize,
          texMaxLayers: activeTierCfg.texMaxLayers,
          geoCacheMax: activeTierCfg.geoCacheMax,
          anisotropy: activeTierCfg.anisotropy,
        }
      : undefined,
    packed,
    visibility,
  );
  if (activeTierCfg) {
    streamer.setRingConfig(
      settings.renderDistance,
      activeTierCfg.r1MaxM,
      activeTierCfg.r2MaxM,
    );
  }

  /* ---------------- post fx ---------------- */
  const size = () => ({
    w: Math.max(2, canvas.clientWidth || window.innerWidth),
    h: Math.max(2, canvas.clientHeight || window.innerHeight),
  });
  const { w: sw, h: sh } = size();
  const resolution = new ResolutionGovernor();
  let pixelRatio = labPixelRatio ?? settings.pixelRatio;
  renderer.setPixelRatio(pixelRatio);
  renderer.setSize(sw, sh, false);
  camera.aspect = sw / sh;
  camera.updateProjectionMatrix();
  const postfx: PostFXSystem = createPostFX(renderer, scene, camera, sw, sh, pixelRatio);
  // QA Lab: postfx starts with AO + bloom enabled regardless of settings,
  // so force the requested state explicitly (shadows: sun starts casting)
  // Apply persisted/lab postfx and shadow settings cleanly on boot (W13 lab
  // params + W14 shadow-map-size pass-through)
  postfx.setTier(activeTierCfg?.id ?? 'high');
  postfx.setAO(settings.ao);
  postfx.setBloom(settings.bloom);
  if (settings.smaa !== undefined) postfx.setSMAA(settings.smaa);
  if (activeTierCfg) postfx.setGradeEnabled(activeTierCfg.grade);
  sky.setCloudQuality(settings.qualityTier ?? "high");
  sky.setNearCascadeEnabled((settings.qualityTier ?? "high") !== "potato");
  sky.setShadowsEnabled(settings.shadows);
  if (lab) {
    if (lab.ao !== undefined) postfx.setAO(lab.ao);
    if (lab.bloom !== undefined) postfx.setBloom(lab.bloom);
    if (lab.shadows !== undefined) sky.setShadowsEnabled(lab.shadows);
  }

  /* ---------------- camera systems ---------------- */
  const visit = houseVisit(canvas, renderer);
  const cameraFloor = (x: number, z: number) => terrain.cameraFloor(x,z);
  const freeCam: FreeCamSystem = createFreeCam(canvas, camera, {
    suspended: () => visit.inside,
    onLockChange: (locked) => bus.emit("lock", locked),
  });
  const teleport: TeleportSystem = createTeleport(camera, heightAt, () => {
    freeCam.syncFromCamera(camera);
    nightLights.markDirty();
    bus.emit("teleportEnd", undefined);
  });
  const minimap: MinimapSystem = createMinimap(
    hudRoot,
    resolveUrl(`world/${manifest.minimap}`),
    landmarks.items,
    manifest.sizeM,
    (x, z) => engineTeleport(x, z, 60),
  );

  /* ---------------- spawn + intro (SPEC-ENGINE §3) ---------------- */
  const findLandmark = (pred: (l: Landmark) => boolean): Landmark | null => {
    const item =
      landmarks.items.find((l) => pred(l)) ??
      landmarks.items.find((l) => l.tag === "monument") ??
      landmarks.items[0];
    return item ?? null;
  };
  const jalMahal =
    findLandmark((l) => l.n.toLowerCase().includes("jal")) ??
    ({ x: 0, z: 0, hoverM: 80 } as Landmark);
  const nahargarh =
    findLandmark((l) => l.n.toLowerCase().includes("nahargarh")) ??
    ({ x: 0, z: 0 } as Landmark);

  const intro = {
    active: false,
    done: false,
    t: 0,
    from: new THREE.Vector3(),
    to: new THREE.Vector3(),
    look: new THREE.Vector3(),
  };
  {
    const groundY = heightAt(jalMahal.x, jalMahal.z);
    const hover = jalMahal.hoverM || 60;
    // start high and pulled back, dolly down toward the palace
    const dx = nahargarh.x - jalMahal.x;
    const dz = nahargarh.z - jalMahal.z;
    const len = Math.hypot(dx, dz) || 1;
    const backX = jalMahal.x - (dx / len) * 260;
    const backZ = jalMahal.z - (dz / len) * 260;
    intro.from.set(backX, groundY + hover + 110, backZ);
    intro.to.set(
      jalMahal.x - (dx / len) * 60,
      groundY + hover + 30,
      jalMahal.z - (dz / len) * 60,
    );
    intro.look.set(jalMahal.x, groundY + 18, jalMahal.z);
    camera.position.copy(intro.from);
    camera.lookAt(intro.look);
  }

  /* QA Lab spawn override: ?pos beats ?spawn beats the Jal Mahal intro.
     Places the camera directly and skips the intro dolly (intro.done). */
  if (lab && (lab.pos || lab.spawn)) {
    let sx = 0;
    let sz = 0;
    let sy = 0;
    let headingDeg = 0; // compass: 0 = north (-Z), 90 = east (+X)
    let placed = false;
    if (lab.pos) {
      sx = THREE.MathUtils.clamp(lab.pos.x, -3960, 3960);
      sz = THREE.MathUtils.clamp(lab.pos.z, -3960, 3960);
      sy = lab.pos.y ?? heightAt(sx, sz) + 60;
      headingDeg = ((lab.pos.headingDeg ?? 0) % 360 + 360) % 360;
      placed = true;
    } else if (lab.spawn) {
      const needle = lab.spawn.toLowerCase();
      const m = landmarks.items.find((l) => l.n.toLowerCase().includes(needle));
      if (m) {
        sx = m.x;
        sz = m.z;
        sy = heightAt(m.x, m.z) + (m.hoverM || 60);
        placed = true;
      }
    }
    if (placed) {
      camera.position.set(sx, sy, sz);
      camera.rotation.order = "YXZ";
      // heading is a compass yaw; freeCam's yaw = -heading; optional pitch for sky QA
      camera.rotation.set(
        THREE.MathUtils.degToRad(labPitchDeg ?? 0),
        THREE.MathUtils.degToRad(-headingDeg),
        0,
      );
      intro.active = false;
      intro.done = true;
    }
  }
  freeCam.syncFromCamera(camera);

  /* ---------------- state ---------------- */
  let started = false;
  let disposed = false;
  let raf = 0;
  let elapsed = 0;
  let lastT = 0;
  let fps = 60;
  let frameCount = 0;
  let lastStatsT = 0;
  let lastEnvT = 0;
  let readyFired = false;
  let loadingDeadline = Infinity;
  let lastTimeEmitted = -1;
  let currentLook: LookAnchor = sampleLook(timeOfDay);
  const tmpDir = new THREE.Vector3();

  // W13: shadow-map update throttling state
  let shadowDirty = true;
  let shadowSkipCounter = 0;
  // W16 (PERF-A): R1 arrivals no longer force an immediate shadow redraw;
  // the pending flag keeps them queued until the N-frame throttle flushes
  let shadowR1Pending = false;
  const SHADOW_MOVE_SQ_M = 4; // Keep the walking camera inside the tighter near cascade.
  const SHADOW_SUN_EPS_RAD = 0.002; // ~0.11 deg sun movement threshold
  const SHADOW_THROTTLE_FRAMES = 4;
  const lastShadowPos = new THREE.Vector3(1e9, 1e9, 1e9);
  const lastShadowSunDir = new THREE.Vector3(0, 1, 0);

  // W16 (PERF-A): day-cycle relight quantum — applyTime() is a full relight
  // (look-table sampling with fresh allocations, material + postfx writes,
  // forced streetlight rescan) and used to run on EVERY frame of the cycle
  let lastAppliedCycleT = timeOfDay;

  // W13: frustum scratch for per-layer draw-call breakdown (zero GC)
  const _projScreenMat = new THREE.Matrix4();
  const _frustum = new THREE.Frustum();

  // W13: ?bench=1 auto-orbit benchmark harness (60 s fixed-radius orbit)
  const BENCH_DURATION_S = 60;
  const BENCH_RADIUS_M = 260;
  const benchCenterX = lab?.pos ? camera.position.x : lab?.spawn ? camera.position.x : jalMahal.x;
  const benchCenterZ = lab?.pos ? camera.position.z : lab?.spawn ? camera.position.z : jalMahal.z;
  const benchCenterY = heightAt(benchCenterX, benchCenterZ);
  const bench = {
    active: Boolean(lab?.bench),
    done: false,
    elapsedS: 0,
    nextSampleS: 1,
    samples: [] as BenchSample[],
    frameMsHistory: [] as number[],
  };
  if (bench.active) {
    intro.active = false;
    intro.done = true;
    const bx = benchCenterX + BENCH_RADIUS_M;
    const bz = benchCenterZ;
    camera.position.set(bx, heightAt(bx, bz) + 80, bz);
    camera.lookAt(benchCenterX, benchCenterY + 15, benchCenterZ);
    freeCam.syncFromCamera(camera);
  }

  function readJsHeapMb(): number | null {
    const perf = performance as Performance & { memory?: { usedJSHeapSize?: number } };
    if (perf.memory && typeof perf.memory.usedJSHeapSize === "number") {
      return Math.round((perf.memory.usedJSHeapSize / (1024 * 1024)) * 10) / 10;
    }
    return null;
  }

  /* ---------------- relight ---------------- */
  /** Map real Jaipur solar elevation (deg) + AM/PM onto W14 look-dev curve so
   *  exposure, bloom, and grade stay synchronized across all seasons/DOYs. */
  function lookHourForElevation(hours: number, elevDeg: number): number {
    const isAfternoon = hours >= 12.5;
    if (elevDeg <= -9) return 22.0;
    if (elevDeg < 0) {
      const k = (elevDeg + 9) / 9; // 0 at -9° -> 1 at 0°
      return isAfternoon ? lerpNum(21.0, 19.0, k) : lerpNum(5.3, 6.2, k);
    }
    if (elevDeg < 14) {
      const k = elevDeg / 14; // 0 at horizon -> 1 at 14°
      return isAfternoon ? lerpNum(19.0, 17.1, k) : lerpNum(6.2, 7.9, k);
    }
    const k = THREE.MathUtils.clamp((elevDeg - 14) / 36, 0, 1);
    return isAfternoon ? lerpNum(17.1, 12.0, k) : lerpNum(7.9, 12.0, k);
  }

  // Match water and city extinction, including interactive slider edits.
  // At 800 m, haze should separate silhouettes without washing out shopfronts.
  const localHaze = (density:number) => sky.state.fogDensity * (density / LOOK_PRESETS.fogDensity) * 6.5;
  function applyTime(): void {
    sky.setTimeOfDay(timeOfDay);
    const st = sky.state;
    currentLook = sampleLook(lookHourForElevation(timeOfDay, st.sunElevationDeg));
    const nf = st.nightFactor;
    terrain.rain.value = monsoonOverride ?? THREE.MathUtils.smoothstep(st.overcast, .36, .88);
    water.setMonsoon(terrain.rain.value);

    // W14/W33 calibrated light intensities:
    //  - Daytime sun attenuated softly during monsoon overcast
    //  - Night moonlight is dim blue-grey scaled by real lunar phase & altitude (never a second sun)
    const daySunI = currentLook.sunI * (1 - st.overcast * 0.56);
    const moonSunI = 0.095 + 0.56 * st.moonLightFactor;
    if (nf > 0) {
      sky.sun.color.lerp(NIGHT_MOON_COLOR, nf);
      sky.hemi.color.lerp(NIGHT_HEMI_SKY, nf);
      sky.hemi.groundColor.lerp(NIGHT_HEMI_GROUND, nf);
    }
    sky.setKeyRadiance(lerpNum(daySunI, moonSunI, nf));
    // Slight ambient lift in monsoon overcast so shaded facades stay readable
    sky.hemi.intensity = currentLook.hemiI * (1 + st.overcast * 0.25 * (1 - nf));
    scene.environmentIntensity = currentLook.envI * (1 - st.overcast * 0.25);

    // Emissives balanced against W14 auto-exposure curve
    materials.setWindowGlow(currentLook.windowsI);
    materials.setBulbGlow(currentLook.lightsI);

    // W34: Subtle night evening-dew specular response on asphalt so sodium pools & moonlight streak cleanly
    materials.roads.roughness = 0.78 - nf * 0.34;
    materials.roads.envMapIntensity = 0.55 + nf * 0.85;

    // W32: elevation-scaled 8 km Aravalli haze (user fog slider ratio preserved)
    const effectiveFogDensity = localHaze(settings.fogDensity);
    water.setSky(st.sunDir, sky.sun.color, sky.hemi.color, nf);
    water.setFog(st.fogColor, effectiveFogDensity);

    // Solar exposure curve and display-referred grade
    renderer.toneMappingExposure = currentLook.exposure;
    postfx.setAOIntensity(currentLook.aoI);
    postfx.setBloomParams(currentLook.bloom);
    postfx.setColorGrade(currentLook.grade);
    updateObjectEmissives(timeOfDay, elapsed);
    nightLights.update(camera, timeOfDay, sky.state.sunElevationDeg, elapsed, settings.layers.lights, streamer.countRing1(), true);

    if (scene.fog instanceof THREE.FogExp2) {
      scene.fog.color.copy(st.fogColor);
      scene.fog.density = effectiveFogDensity; // W32: elevation-scaled 8 km Aravalli haze
    }
    if (Math.abs(timeOfDay - lastTimeEmitted) > 0.049) {
      lastTimeEmitted = timeOfDay;
      bus.emit("timeOfDay", timeOfDay);
    }
  }

  /* ---------------- teleport ---------------- */
  function engineTeleport(x: number, z: number, hoverM = 60, label?: string): void {
    if (disposed) return;
    intro.active = false;
    intro.done = true;
    freeCam.exitLock();
    visit.exit();
    const ok = teleport.start(x, z, hoverM);
    if (!ok) return;
    if (label) console.info(`[engine] fast travel: ${label}`);
  }

  /* ---------------- intro ---------------- */
  function endIntro(): void {
    if (!intro.active) return;
    intro.active = false;
    intro.done = true;
    freeCam.syncFromCamera(camera);
    bus.emit("introDone", undefined);
  }

  function updateIntro(dt: number): void {
    intro.t += dt / INTRO_SECONDS;
    const t = Math.min(1, intro.t);
    const e = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
    camera.position.lerpVectors(intro.from, intro.to, e);
    camera.lookAt(intro.look);
    if (t >= 1) endIntro();
  }

  const onCanvasPointerDown = () => {
    if (intro.active) endIntro();
  };
  canvas.addEventListener("pointerdown", onCanvasPointerDown);

  const onIntroKey = (ev: KeyboardEvent) => {
    if (!intro.active) return;
    if (ev.code === "Space" || ev.code === "Enter") {
      ev.preventDefault();
      endIntro();
    }
  };
  document.addEventListener("keydown", onIntroKey);

  /* ---------------- resize ---------------- */
  const onResize = () => {
    const { w, h } = size();
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    postfx.setSize(w, h);
  };
  window.addEventListener("resize", onResize);

  /* ---------------- stats ---------------- */
  function computeLayerCalls() {
    camera.updateMatrixWorld();
    _projScreenMat.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    _frustum.setFromProjectionMatrix(_projScreenMat);
    return streamer.getLayerDrawCalls(_frustum);
  }

  function emitStats(): void {
    const info = renderer.info;
    const st = streamer.getStats();
    const { lat, lon } = worldToLatLon(
      manifest,
      camera.position.x,
      camera.position.z,
    );
    const stats: HudStats = {
      fps: Math.round(fps),
      renderScale: resolution.scale,
      drawCalls: info.render.calls,
      triangles: info.render.triangles,
      chunksR1: st.r1,
      chunksR2: st.r2,
      chunksR3: st.r3,
      inFlight: st.inFlight,
      queued: st.queued,
      x: Math.round(camera.position.x),
      y: Math.round(camera.position.y),
      z: Math.round(camera.position.z),
      lat,
      lon,
      elevation: heightAt(camera.position.x, camera.position.z),
      speedKmh: freeCam.speedKmh(),
      timeOfDay,
      heading: freeCam.headingDeg(),
      drawCallsByLayer: computeLayerCalls(),
      geoMemory: info.memory.geometries,
      texMemory: info.memory.textures,
      workerBuildAvgMs: Math.round(st.workerBuildAvgMs * 10) / 10,
      workerBuildP95Ms: Math.round(st.workerBuildP95Ms * 10) / 10,
      uploadQueueDepth: st.uploadQueueDepth,
      maxUploadQueueDepth: st.maxUploadQueueDepth,
      streamHitches: st.streamHitches,
      jsHeapMb: readJsHeapMb(),
      gpu: gpuAdapter,
    };
    if (meter) stats.perf = meter.sample(streamer.deliveryStats, stats.jsHeapMb);
    if (typeof window !== "undefined") {
      (window as unknown as Record<string, unknown>).__ENGINE_STATS = stats;
    }
    bus.emit("stats", stats);
  }

  function finalizeBench(): void {
    bench.active = false;
    bench.done = true;
    const samples = bench.samples;
    const st = streamer.getStats();
    const fpsArr = samples.map((s) => s.fps).sort((a, b) => a - b);
    const frameArr = bench.frameMsHistory.slice().sort((a, b) => a - b);
    const avg = (arr: number[]) => (arr.length ? arr.reduce((a, b) => a + b, 0) / arr.length : 0);
    const heaps = samples.map((s) => s.jsHeapMb).filter((v): v is number => v !== null);
    const geos = samples.map((s) => s.geoMemory);
    const report: BenchReport = {
      version: manifest.version || "V0.11.1-w13",
      timestamp: new Date().toISOString(),
      durationS: BENCH_DURATION_S,
      settings: {
        renderDistance: settings.renderDistance,
        pixelRatio,
        shadows: settings.shadows,
        shadowMapSize: settings.shadowMapSize,
        ao: settings.ao,
        bloom: settings.bloom,
      },
      summary: {
        avgFps: Math.round(avg(fpsArr) * 10) / 10,
        p05Fps: fpsArr[Math.floor(fpsArr.length * 0.05)] ?? 0,
        avgFrameMs: Math.round(avg(frameArr) * 10) / 10,
        p95FrameMs: Math.round((frameArr[Math.min(frameArr.length - 1, Math.floor(frameArr.length * 0.95))] ?? 0) * 10) / 10,
        avgTriangles: Math.round(avg(samples.map((s) => s.triangles))),
        maxTriangles: samples.length ? Math.max(...samples.map((s) => s.triangles)) : 0,
        avgDrawCalls: Math.round(avg(samples.map((s) => s.drawCalls)) * 10) / 10,
        maxDrawCalls: samples.length ? Math.max(...samples.map((s) => s.drawCalls)) : 0,
        drawCallsByLayer: computeLayerCalls(),
        workerBuildAvgMs: Math.round(st.workerBuildAvgMs * 10) / 10,
        workerBuildP95Ms: Math.round(st.workerBuildP95Ms * 10) / 10,
        maxUploadQueueDepth: st.maxUploadQueueDepth,
        streamHitches: st.streamHitches,
        geoMemoryStart: geos[0] ?? renderer.info.memory.geometries,
        geoMemoryPeak: geos.length ? Math.max(...geos) : renderer.info.memory.geometries,
        geoMemoryEnd: geos[geos.length - 1] ?? renderer.info.memory.geometries,
        jsHeapStartMb: heaps.length ? heaps[0] : null,
        jsHeapPeakMb: heaps.length ? Math.max(...heaps) : null,
        jsHeapEndMb: heaps.length ? heaps[heaps.length - 1] : null,
      },
      samples,
    };
    console.info("[JW_BENCH_JSON]", JSON.stringify(report));
    (window as unknown as Record<string, unknown>).__jwBenchResult = report;
    bus.emit("benchDone", report);
  }

  /* ---------------- frame loop ---------------- */
  const frame = (now: number) => {
    if (disposed) return;
    raf = requestAnimationFrame(frame);
    const rawFrameMs = Math.max(0.1, now - lastT);
    meter?.frame(rawFrameMs);
    const dt = Math.min(0.05, Math.max(0.0001, rawFrameMs / 1000));
    lastT = now;
    elapsed += dt;
    fps = fps * 0.92 + (1000 / rawFrameMs) * 0.08;

    if (visit.inside && !settings.layers.buildings) visit.exit();
    if (visit.inside) {
      freeCam.syncFromCamera(camera);
      shadowWork.draws = shadowWork.triangles = 0;
      visit.render(dt, camera.aspect, sky.state.nightFactor);
      frameCount++;
      if (now - lastStatsT >= 250) {
        fps = frameCount * 1000 / Math.max(1,now-lastStatsT);
        frameCount=0;
        lastStatsT=now;
        emitStats();
      }
      return;
    }
    // camera control: bench > teleport > intro > freecam
    if (bench.active && readyFired) {
      bench.elapsedS += rawFrameMs / 1000;
      bench.frameMsHistory.push(rawFrameMs);
      const theta = (bench.elapsedS / BENCH_DURATION_S) * Math.PI * 2;
      const bx = benchCenterX + Math.cos(theta) * BENCH_RADIUS_M;
      const bz = benchCenterZ + Math.sin(theta) * BENCH_RADIUS_M;
      camera.position.set(bx, heightAt(bx, bz) + 80, bz);
      camera.lookAt(benchCenterX, benchCenterY + 15, benchCenterZ);
      freeCam.syncFromCamera(camera);
    } else if (teleport.active) {
      teleport.update(dt);
    } else if (intro.active) {
      updateIntro(dt);
    } else {
      freeCam.update(dt, cameraFloor);
    }

    // day cycle: 1 game hour per real minute. W16 (PERF-A): applyTime() is a
    // full relight pass and used to run EVERY cycle frame — far more work than
    // the sub-0.001 h of clock a frame advances. 0.02 h (~1.2 s of game time,
    // imperceptible sun motion) is now the relight quantum.
    if (settings.dayCycle) {
      timeOfDay = (timeOfDay + dt / 60) % 24;
      if (Math.abs(timeOfDay - lastAppliedCycleT) >= 0.02) {
        lastAppliedCycleT = timeOfDay;
        applyTime();
      }
    }

    // streaming + adaptive frame-time-aware geometry upload
    camera.getWorldDirection(tmpDir);
    visit.approach(freeCam.locked && readyFired && settings.layers.buildings && !intro.active && !bench.active && !teleport.active
      ? terrain.doorway(camera.position,tmpDir,visit.warm?4:10) : undefined, camera.position);
    streamer.update(camera.position, tmpDir, elapsed);
    streamer.processUploads(rawFrameMs);
    // The DOM loading art covers the entire canvas. Spend the initial
    // frames assembling the near field instead of drawing an empty city.
    // Always use wall time for the safety valve, even at very low FPS.
    if (!readyFired && now >= loadingDeadline) streamer.forceInitialComplete();
    if (!readyFired) {
      lastStatsT = now;
      return;
    }
    if (settings.dynamicResolution &&
        (settings.qualityTier === "high" || settings.qualityTier === "ultra") &&
        !document.hidden && resolution.sample(rawFrameMs)) {
      postfx.setPixelRatio(pixelRatio * resolution.scale);
    }
    visibility?.update(camera, settings.lodBias ?? 0);
    const heroChanged = heroesGLB.update(camera, settings.renderDistance, settings.layers.buildings);
    if (heroChanged) shadowR1Pending = true;

    // W34: stratified night-city light rig + dusk emissive modulation (~12 Hz)
    if (elapsed - lastEmissiveUpdateT >= 0.08) {
      lastEmissiveUpdateT = elapsed;
      updateObjectEmissives(timeOfDay, elapsed);
    }
    nightLights.update(
      camera,
      timeOfDay,
      sky.state.sunElevationDeg,
      elapsed,
      settings.layers.lights,
      streamer.countRing1(),
    );

    // sky + throttled shadow map redraw (W13):
    // Ring-1 chunks are the only shadow casters. Skip redundant shadow-pass
    // redraws when camera & sun are stationary; update immediately on settings
    // changes, or every N frames during motion.
    // W16 (PERF-A): R1 chunk arrivals used to force an IMMEDIATE full shadow
    // redraw — during a staggered upload burst that re-rendered every shadow
    // caster on every single frame. They now flow through the same N-frame
    // throttle; the pending flag guarantees the last arrival still flushes.
    const r1Changed = streamer.consumeRing1Dirty();
    if (r1Changed) shadowR1Pending = true;
    if (settings.shadows) {
      const camMoved = camera.position.distanceToSquared(lastShadowPos) > SHADOW_MOVE_SQ_M;
      const sunMoved = sky.state.sunDir.angleTo(lastShadowSunDir) > SHADOW_SUN_EPS_RAD;
      if (shadowDirty) {
        sky.updateShadow(camera);
        renderer.shadowMap.needsUpdate = true;
        lastShadowPos.copy(camera.position);
        lastShadowSunDir.copy(sky.state.sunDir);
        shadowDirty = false;
        shadowR1Pending = false;
        shadowSkipCounter = 0;
      } else if (camMoved || sunMoved || shadowR1Pending) {
        shadowSkipCounter++;
        if (shadowSkipCounter >= SHADOW_THROTTLE_FRAMES) {
          sky.updateShadow(camera);
          renderer.shadowMap.needsUpdate = true;
          lastShadowPos.copy(camera.position);
          lastShadowSunDir.copy(sky.state.sunDir);
          shadowR1Pending = false;
          shadowSkipCounter = 0;
        }
      }
    }
    if (sky.environmentDirty && now - lastEnvT > 2000) {
      lastEnvT = now;
      sky.updateEnvironment(renderer, scene);
      scene.environmentIntensity = currentLook.envI * (1 - sky.state.overcast * .25);
    }

    // celestial animation (clouds, star scintillation, light-pollution gradient, moon/star centering)
    sky.update(dt, camera);

    // water animation + fog
    water.update(elapsed);

    // post + render
    terrain.prepareWalls(camera,wallCulling && settings.layers.buildings);
    terrain.updateContact(camera.position.x,camera.position.z);
    terrain.contact.setLight(sky.state.sunDir,sky.state.nightFactor,sky.state.overcast);
    life.update(camera, dt, sky.state.nightFactor, settings.qualityTier ?? "high", settings.layers.roads);
    renderer.info.reset();
    shadowWork.draws = shadowWork.triangles = 0;
    if (settings.layers.water) {
      const tier = settings.qualityTier;
      water.probe.render(renderer, scene, camera, water.material, elapsed,
        tier === "potato" ? 192 : tier === "low" ? 256 : tier === "ultra" ? 768 : 512,
        heroChanged || r1Changed || renderer.shadowMap.needsUpdate);
    }
    postfx.render();
    terrain.overlay.draw(camera);

    // W13: ?bench=1 1 Hz sampling & 60 s finalize
    if (bench.active) {
      if (bench.elapsedS >= bench.nextSampleS) {
        bench.nextSampleS = Math.floor(bench.elapsedS) + 1;
        const stB = streamer.getStats();
        bench.samples.push({
          tS: Math.round(bench.elapsedS * 10) / 10,
          fps: Math.round(fps * 10) / 10,
          frameMs: Math.round(rawFrameMs * 10) / 10,
          triangles: renderer.info.render.triangles,
          drawCalls: renderer.info.render.calls,
          chunksR1: stB.r1,
          chunksR2: stB.r2,
          chunksR3: stB.r3,
          geoMemory: renderer.info.memory.geometries,
          texMemory: renderer.info.memory.textures,
          workerBuildAvgMs: Math.round(stB.workerBuildAvgMs * 10) / 10,
          workerBuildP95Ms: Math.round(stB.workerBuildP95Ms * 10) / 10,
          uploadQueueDepth: stB.uploadQueueDepth,
          streamHitches: stB.streamHitches,
          jsHeapMb: readJsHeapMb(),
        });
      }
      if (bench.elapsedS >= BENCH_DURATION_S) {
        finalizeBench();
      }
    }

    // HUD throttles
    minimap.update(camera.position.x, camera.position.z, freeCam.headingDeg());
    frameCount++;
    if (now - lastStatsT >= 250) {
      fps = (frameCount * 1000) / Math.max(1, now - lastStatsT);
      frameCount = 0;
      lastStatsT = now;
      emitStats();
    }

  };

  /* ---------------- public surface ---------------- */
  function layersChanged(a: EngineSettings["layers"], b: EngineSettings["layers"]): boolean {
    return (
      a.buildings !== b.buildings ||
      a.roads !== b.roads ||
      a.water !== b.water ||
      a.trees !== b.trees ||
      a.lights !== b.lights ||
      a.tanks !== b.tanks
    );
  }

  const engine: Engine = {
    on(event, fn) {
      return bus.on(event, fn);
    },
    start() {
      if (started || disposed) return;
      started = true;
      lastT = performance.now();
      lastStatsT = lastT;
      loadingDeadline = lastT + 30000;
      raf = requestAnimationFrame(frame);
    },
    enter() {
      freeCam.requestLock();
      if (!intro.done) intro.active = true;
      if (intro.done) bus.emit("introDone", undefined);
    },
    skipIntro: endIntro,
    requestLock: () => freeCam.requestLock(),
    exitLock: () => freeCam.exitLock(),
    teleportTo: (x, z, hoverM, label) => engineTeleport(x, z, hoverM ?? 60, label),
    teleportToLandmark(l) {
      engineTeleport(l.x, l.z, l.hoverM || 60, l.n);
    },
    toggleBigMap() {
      const open = minimap.toggleBigMap();
      if (open) freeCam.exitLock();
      return open;
    },
    getLandmarks: () => landmarks.items,
    getSettings: () => settings,
    applySettings(next: EngineSettings) {
      const prev = settings;
      settings = { ...next, layers: { ...next.layers } };
      if (next.timeOfDay !== prev.timeOfDay || next.dayCycle !== prev.dayCycle) {
        // a moved slider overrides the engine clock; a bare dayCycle toggle
        // keeps the clock where it is
        if (next.timeOfDay !== prev.timeOfDay || !next.dayCycle) {
          timeOfDay = next.timeOfDay;
        }
        applyTime();
        shadowDirty = true;
      }
      if (next.renderDistance !== prev.renderDistance) {
        streamer.setRenderDistance(next.renderDistance);
      }
      if (next.fogDensity !== prev.fogDensity) {
        const effective = localHaze(next.fogDensity);
        if (scene.fog instanceof THREE.FogExp2) scene.fog.density = effective;
        water.setFog(sky.state.fogColor, effective);
      }
      if (next.pixelRatio !== prev.pixelRatio || next.qualityTier !== prev.qualityTier ||
          next.dynamicResolution !== prev.dynamicResolution) {
        resolution.reset();
        if (next.pixelRatio !== prev.pixelRatio || next.qualityTier !== prev.qualityTier) {
          pixelRatio = next.pixelRatio;
          renderer.setPixelRatio(pixelRatio);
        }
        postfx.setPixelRatio(pixelRatio);
      }
      if (next.shadows !== prev.shadows) {
        sky.setShadowsEnabled(next.shadows);
        shadowDirty = true;
      }
      if (next.shadowMapSize !== prev.shadowMapSize) {
        sky.setShadowMapSize(next.shadowMapSize, next.qualityTier && QUALITY_TIERS[next.qualityTier].shadowBoxHalfM);
        nightLights.setQualityTier(next.shadowMapSize);
        shadowDirty = true;
      }
      if (next.ao !== prev.ao) postfx.setAO(next.ao);
      if (next.bloom !== prev.bloom) postfx.setBloom(next.bloom);
      if (layersChanged(next.layers, prev.layers)) {
        streamer.setLayers(next.layers);
        shadowDirty = true;
        if (next.layers.lights !== prev.layers.lights) {
          nightLights.markDirty();
          updateObjectEmissives(timeOfDay, elapsed);
    nightLights.update(camera, timeOfDay, sky.state.sunElevationDeg, elapsed, settings.layers.lights, streamer.countRing1(), true);
        }
      }
    },
    applyQualityTier(tier: QualityTier) {
      const cfg = QUALITY_TIERS[tier];
      if (!cfg) return;
      streamer.setRingConfig(cfg.renderDistance, cfg.r1MaxM, cfg.r2MaxM);
      streamer.setPart2Quality({
        lodBias: cfg.lodBias,
        geoCacheMax: cfg.geoCacheMax,
        anisotropy: cfg.anisotropy,
      });
      if (settings.shadowMapSize === cfg.shadowMapSize) sky.setShadowMapSize(cfg.shadowMapSize, cfg.shadowBoxHalfM);
      sky.setNearCascadeEnabled(cfg.id !== "potato" && cfg.shadows);
      shadowDirty = true;
      sky.setCloudQuality(tier);
      postfx.setTier(tier);
      postfx.setSMAA(cfg.smaa);
      postfx.setGradeEnabled(cfg.grade);
      engine.applySettings({
        ...settings,
        qualityTier: cfg.id,
        renderDistance: cfg.renderDistance,
        pixelRatio: cfg.pixelRatio,
        shadows: cfg.shadows,
        shadowMapSize: cfg.shadowMapSize,
        ao: cfg.ao,
        bloom: cfg.bloom,
        smaa: cfg.smaa,
        lodBias: cfg.lodBias,
      });
    },
    setColorGradeEnabled(on: boolean) {
      postfx.setGradeEnabled(on);
    },
    getColorGradeEnabled(): boolean {
      return postfx.gradeEnabled;
    },
    getSnapshot(): EngineSnapshot {
      return {
        heading: freeCam.headingDeg(),
        speedKmh: freeCam.speedKmh(),
        timeOfDay,
        elevation: heightAt(camera.position.x, camera.position.z),
      };
    },
    dispose() {
      if (disposed) return;
      disposed = true;
      cancelAnimationFrame(raf);
      window.removeEventListener("resize", onResize);
      canvas.removeEventListener("pointerdown", onCanvasPointerDown);
      document.removeEventListener("keydown", onIntroKey);
      nightLights.dispose();
      streamer.dispose();
      life.dispose();
      terrain.dispose();
      minimap.dispose();
      teleport.dispose();
      visit.dispose();
      freeCam.dispose();
      postfx.dispose();
      sky.dispose();
      water.dispose();
      heroesGLB.dispose();
      heightfield.dispose();
      materials.dispose();
      renderer.dispose();
      meter?.dispose();
      scene.clear();
      bus.clear();
    },
  };

  // initial relight + celestial alignment + first env bake
  applyTime();
  sky.update(0, camera);
  sky.updateEnvironment(renderer, scene);
  scene.environmentIntensity = currentLook.envI * (1 - sky.state.overcast * .25);

  if (typeof window !== "undefined") {
    (window as unknown as Record<string, unknown>).__jwSky = {
      houseProbes: () => terrain.houseProbes(camera.position),
      setLifeTime: (seconds?: number) => { life.fixedTime = seconds; },
      getState: () => ({
        house: visit.stats(),
        life: life.stats,
        // QA can pause between the throttled HUD and atlas statistics updates.
        // Read the completed submission and visibility kernel together.
        submission: {
          draws: renderer.info.render.calls,
          triangles: renderer.info.render.triangles,
          shadowDraws: shadowWork.draws,
          shadowTriangles: shadowWork.triangles,
          retained: visibility?.visible,
          candidates: visibility?.count,
          cullMs: visibility?.lastMs,
        },
        timeOfDay,
        dayOfYear: sky.state.dayOfYear,
        atmosphereMode: sky.state.atmosphereMode,
        sunElevationDeg: Math.round(sky.state.sunElevationDeg * 100) / 100,
        sunAzimuthDeg: Math.round(sky.state.sunAzimuthDeg * 100) / 100,
        lunarPhase: Math.round(sky.state.lunarPhase * 1000) / 1000,
        lunarPhaseName: lunarPhaseName(sky.state.lunarPhase),
        moonIllumination: Math.round(sky.state.moonIllumination * 1000) / 1000,
        moonElevationDeg: Math.round(sky.state.moonElevationDeg * 100) / 100,
        moonAzimuthDeg: Math.round(sky.state.moonAzimuthDeg * 100) / 100,
        moonLightFactor: Math.round(sky.state.moonLightFactor * 1000) / 1000,
        sunIntensity: Math.round(sky.sun.intensity * 1000) / 1000,
        castShadow: sky.sun.castShadow,
        planar: { ...water.probe.stats, level: water.probe.level.value },
        calibration: {
          exposure: renderer.toneMappingExposure,
          sun: sky.sun.color.getHexString(),
          key: sky.sun.intensity + sky.sunNear.intensity,
          keyFar: sky.sun.intensity,
          keyNear: sky.sunNear.intensity,
          nearCascade: sky.sunNear.castShadow,
          sky: sky.hemi.color.getHexString(),
          ground: sky.hemi.groundColor.getHexString(),
          ambient: sky.hemi.intensity,
          probe: scene.environmentIntensity,
          fog: scene.fog instanceof THREE.FogExp2 ? scene.fog.density : 0,
          grade: postfx.gradeEnabled ? currentLook.grade : null,
          bloom: settings.bloom ? currentLook.bloom : null,
          shadowHalfM: sky.sun.castShadow ? sky.sun.shadow.camera.right : 0,
          shadowMap: sky.sun.castShadow ? sky.sun.shadow.mapSize.x : 0,
        },
        nightFactor: Math.round(sky.state.nightFactor * 1000) / 1000,
        lightPollution: Math.round(sky.state.lightPollution * 1000) / 1000,
        limitingMag: sky.state.limitingMag,
        overcast: sky.state.overcast,
        keyStars: inspectKeyStars(timeOfDay, sky.state.dayOfYear),
      }),
      getAnalemma: (h = 12.5) => computeJaipurAnalemma(h),
      setTime: (h: number) => {
        timeOfDay = ((h % 24) + 24) % 24;
        applyTime();
        sky.update(0, camera);
        shadowDirty = true;
      },
      refreshEnv: () => {
        sky.updateEnvironment(renderer, scene);
        shadowDirty = true;
      },
      setWeather: (mode: AtmosphereMode) => {
        sky.setAtmosphereMode(mode);
        applyTime();
        sky.update(0, camera);
        shadowDirty = true;
      },
      setDayOfYear: (doy: number) => {
        sky.setDayOfYear(doy);
        applyTime();
        sky.update(0, camera);
        shadowDirty = true;
      },
      setLunarPhase: (phase: number) => {
        sky.setLunarPhase(phase);
        applyTime();
        sky.update(0, camera);
        shadowDirty = true;
      },
      setCameraLook: (headingDeg: number, pitchDeg: number) => {
        camera.rotation.order = "YXZ";
        camera.rotation.set(
          THREE.MathUtils.degToRad(THREE.MathUtils.clamp(pitchDeg, -80, 85)),
          THREE.MathUtils.degToRad(-headingDeg),
          0,
        );
        freeCam.syncFromCamera(camera);
      },
      setCameraPos: (x: number, y: number, z: number, headingDeg: number, pitchDeg = 0) => {
        camera.position.set(x, y, z);
        camera.rotation.order = "YXZ";
        camera.rotation.set(
          THREE.MathUtils.degToRad(THREE.MathUtils.clamp(pitchDeg, -80, 85)),
          THREE.MathUtils.degToRad(-headingDeg),
          0,
        );
        freeCam.syncFromCamera(camera);
        sky.update(0, camera);
        shadowDirty = true;
      },
    };
  }

  return engine;
}
