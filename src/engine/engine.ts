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
  SETTINGS_KEY,
  type EngineEvent,
  type EngineEventMap,
  type EngineSettings,
  type HudStats,
  type LabParams,
  type Landmark,
} from "./types";
import { loadWorldFiles, resolveUrl, worldToLatLon } from "./manifest";
import { Heightfield } from "./heightfield";
import { createMaterialLibrary } from "./materials";
import { createSkySystem, LOOK_PRESETS, type SkySystem } from "./sky";
import { createWaterSystem, type WaterSystem } from "./water";
import { ChunkStreamer } from "./chunkStreamer";
import { createPostFX, type PostFXSystem } from "./postfx";
import { createFreeCam, type FreeCamSystem } from "./freeCam";
import { createTeleport, type TeleportSystem } from "./teleport";
import { loadHeroGLBs, type HeroGLBSystem } from "./heroGLB";
import { createMinimap, type MinimapSystem } from "./minimap";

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
  const probe = canvas.getContext("webgl2", { alpha: false });
  if (!probe) {
    throw new Error("WebGL2 not available on this device or browser.");
  }

  const bus = new EngineBus();
  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: false,
    powerPreference: "high-performance",
    stencil: false,
  });
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap; // BUG-0002: soft filter on hard edges
  renderer.info.autoReset = false;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(55, 1, 0.4, 5200);

  /* ---------------- load world data ---------------- */
  const files = await loadWorldFiles();
  const { manifest, atlas, landmarks } = files;
  const heightfield = await Heightfield.load(
    resolveUrl("world/heightmap.bin"),
    manifest.heightmap.res,
    manifest.sizeM,
  );
  const materials = await createMaterialLibrary(atlas, renderer.capabilities.getMaxAnisotropy());

  const sky: SkySystem = createSkySystem(scene, new THREE.Vector3());
  const water: WaterSystem = createWaterSystem(materials.waterNormal);

  // V0.11: hand-authored hero meshes (Mech3D/Blender GLBs). Silent no-op
  // when public/world/heroes/ has no manifest — chunk-data heroes are the
  // baseline system (scripts/pipeline/06_heroes.py).
  const heroesGLB: HeroGLBSystem = loadHeroGLBs(scene, heightfield);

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

  /* ---------------- streamer ---------------- */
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
        bus.emit("ready", undefined);
      },
    },
  );

  /* ---------------- post fx ---------------- */
  const size = () => ({
    w: Math.max(2, canvas.clientWidth || window.innerWidth),
    h: Math.max(2, canvas.clientHeight || window.innerHeight),
  });
  const { w: sw, h: sh } = size();
  const pixelRatio = labPixelRatio ?? settings.pixelRatio;
  renderer.setPixelRatio(pixelRatio);
  renderer.setSize(sw, sh, false);
  camera.aspect = sw / sh;
  camera.updateProjectionMatrix();
  const postfx: PostFXSystem = createPostFX(renderer, scene, camera, sw, sh, pixelRatio);
  // QA Lab: postfx starts with AO + bloom enabled regardless of settings,
  // so force the requested state explicitly (shadows: sun starts casting)
  if (lab) {
    if (lab.ao !== undefined) postfx.setAO(lab.ao);
    if (lab.bloom !== undefined) postfx.setBloom(lab.bloom);
    if (lab.shadows !== undefined) sky.setShadowsEnabled(lab.shadows);
  }

  /* ---------------- camera systems ---------------- */
  const freeCam: FreeCamSystem = createFreeCam(canvas, camera, {
    onLockChange: (locked) => bus.emit("lock", locked),
  });
  const teleport: TeleportSystem = createTeleport(camera, heightAt, () => {
    freeCam.syncFromCamera(camera);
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
      // heading is a compass yaw; freeCam's yaw = -heading
      camera.rotation.set(0, THREE.MathUtils.degToRad(-headingDeg), 0);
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
  let lastTimeEmitted = -1;
  const tmpDir = new THREE.Vector3();

  /* ---------------- relight ---------------- */
  function applyTime(): void {
    sky.setTimeOfDay(timeOfDay);
    const st = sky.state;
    materials.setWindowGlow(st.windowsI);
    materials.setBulbGlow(st.lightsI);
    water.setSky(st.sunDir, st.sunColor, st.hemiSky);
    water.setFog(st.fogColor, settings.fogDensity);
    renderer.toneMappingExposure = st.exposure;
    if (scene.fog instanceof THREE.FogExp2) {
      scene.fog.color.copy(st.fogColor);
      scene.fog.density = settings.fogDensity; // sky resets it to preset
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
    };
    bus.emit("stats", stats);
  }

  /* ---------------- frame loop ---------------- */
  const frame = (now: number) => {
    if (disposed) return;
    raf = requestAnimationFrame(frame);
    const dt = Math.min(0.05, Math.max(0.0001, (now - lastT) / 1000));
    lastT = now;
    elapsed += dt;
    fps = fps * 0.92 + (1 / dt) * 0.08;

    // camera control: teleport > intro > freecam
    if (teleport.active) {
      teleport.update(dt);
    } else if (intro.active) {
      updateIntro(dt);
    } else {
      freeCam.update(dt, heightAt);
    }

    // day cycle: 1 game hour per real minute
    if (settings.dayCycle) {
      timeOfDay = (timeOfDay + dt / 60) % 24;
      applyTime();
    }

    // streaming
    camera.getWorldDirection(tmpDir);
    streamer.update(camera.position, tmpDir, elapsed);
    streamer.processUploads();

    // sky + environment (PMREM refresh spread out, at most every 2 s)
    sky.updateShadow(camera);
    if (sky.environmentDirty && now - lastEnvT > 2000) {
      lastEnvT = now;
      sky.updateEnvironment(renderer, scene);
    }

    // water animation + fog
    water.update(elapsed);

    // post + render
    postfx.setBloomStrength(sky.state.bloom);
    renderer.info.reset();
    postfx.render();

    // HUD throttles
    minimap.update(camera.position.x, camera.position.z, freeCam.headingDeg());
    frameCount++;
    if (now - lastStatsT >= 250) {
      fps = (frameCount * 1000) / Math.max(1, now - lastStatsT);
      frameCount = 0;
      lastStatsT = now;
      emitStats();
    }

    // watchdog: never trap the player on the title screen if a chunk stalls
    if (!readyFired && elapsed > 30) {
      readyFired = true;
      streamer.forceInitialComplete();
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
      }
      if (next.renderDistance !== prev.renderDistance) {
        streamer.setRenderDistance(next.renderDistance);
      }
      if (next.fogDensity !== prev.fogDensity) {
        if (scene.fog instanceof THREE.FogExp2) scene.fog.density = next.fogDensity;
        water.setFog(sky.state.fogColor, next.fogDensity);
      }
      if (next.pixelRatio !== prev.pixelRatio) {
        renderer.setPixelRatio(next.pixelRatio);
        const { w, h } = size();
        renderer.setSize(w, h, false);
        postfx.setPixelRatio(next.pixelRatio);
        postfx.setSize(w, h);
      }
      if (next.shadows !== prev.shadows) {
        sky.setShadowsEnabled(next.shadows);
      }
      if (next.shadowMapSize !== prev.shadowMapSize) {
        sky.setShadowMapSize(next.shadowMapSize);
      }
      if (next.ao !== prev.ao) postfx.setAO(next.ao);
      if (next.bloom !== prev.bloom) postfx.setBloom(next.bloom);
      if (layersChanged(next.layers, prev.layers)) {
        streamer.setLayers(next.layers);
      }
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
      streamer.dispose();
      minimap.dispose();
      teleport.dispose();
      freeCam.dispose();
      postfx.dispose();
      sky.dispose();
      water.dispose();
      heroesGLB.dispose();
      materials.dispose();
      renderer.dispose();
      scene.clear();
      bus.clear();
    },
  };

  // initial relight + first env bake
  applyTime();
  sky.updateEnvironment(renderer, scene);

  return engine;
}
