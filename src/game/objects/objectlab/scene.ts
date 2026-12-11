/**
 * scene.ts — the imperative three.js core of /objectlab.
 *
 * Self-contained QA viewport (no engine dependencies): neutral ground grid,
 * soft ground plane, OrbitControls, three lighting presets (engine sky values,
 * see presets.ts), LOD selection incl. AUTO-by-camera-distance, bbox wireframe
 * from the recipe bbox, 1 m reference cube, turntable, reset camera, and the
 * batch demo (1–64 instances placed on a grid spaced by bbox → proves
 * InstancedMesh batching: draw calls stay at material count).
 *
 * React never touches three objects directly — it calls methods on this class
 * and receives a throttled LabStats callback for the stats bar.
 */

import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import type { PlaceableRecipe } from "../types";
import { objectLibrary } from "../library";
import type { Lod } from "../interpreter";
import { LIGHT_PRESETS, sunDirection, type LightPresetId } from "./presets";

export type LodMode = 0 | 1 | 2 | "auto";

export interface LabStats {
  fps: number;
  tris: number;
  drawCalls: number;
  geometries: number;
  textures: number;
  gpu: string;
  instances: number;
  effectiveLod: Lod;
  stageScale: number;
}

interface SceneCallbacks {
  onStats: (stats: LabStats) => void;
  onLodResolved?: (lod: Lod) => void;
}

const STAGE_TARGET_M = 1.8; // objects are scaled so their largest dim ≈ this
const AUTO_LOD_NEAR = 5.0; // camera distance thresholds for lod auto
const AUTO_LOD_MID = 14.0;

declare global {
  interface Window {
    __OBJECTLAB__?: { ready: boolean; stats: LabStats | null };
  }
}

export class ObjectLabScene {
  readonly renderer: THREE.WebGLRenderer;
  readonly scene = new THREE.Scene();
  readonly camera: THREE.PerspectiveCamera;
  readonly controls: OrbitControls;

  private canvas: HTMLCanvasElement;
  private cb: SceneCallbacks;
  private sun = new THREE.DirectionalLight(0xffffff, 3.3);
  private hemi = new THREE.HemisphereLight(0xffffff, 0x444444, 0.9);
  /** sodium streetlight near the stage (NIGHT only — engine pool values) */
  private streetLamp = new THREE.PointLight(0xffb85c, 0, 28, 1.6);
  private ground: THREE.Mesh;
  private grid: THREE.GridHelper;

  /** scaled stage that holds the current object */
  private stage = new THREE.Group();
  private objectRoot = new THREE.Group();
  private bboxHelper: THREE.Box3Helper | null = null;
  private refCube: THREE.LineSegments;
  private refCubeBasePos = new THREE.Vector3(1.8, 0.5, 0.6);

  private recipe: PlaceableRecipe | null = null;
  private stageScale = 1;
  private lodMode: LodMode = 0;
  private effectiveLod: Lod = 0;
  private variant = -1;
  private batch = 1;
  private turntable = false;
  private gpuString = "";

  private raf = 0;
  private frames = 0;
  private lastStatsAt = 0;
  private fpsEma = 60;
  private lastFrameAt = 0;
  private disposed = false;
  private resizeObserver: ResizeObserver | null = null;
  private rebuildScheduled = false;

  constructor(canvas: HTMLCanvasElement, cb: SceneCallbacks) {
    this.canvas = canvas;
    this.cb = cb;

    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping; // engine.ts:360
    this.renderer.toneMappingExposure = 1.12;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFShadowMap; // close-up QA variant (PCFSoft removed in three 0.187)
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;

    this.camera = new THREE.PerspectiveCamera(45, 1, 0.05, 300);
    this.camera.position.set(2.8, 1.9, 3.6);

    this.controls = new OrbitControls(this.camera, canvas);
    this.controls.target.set(0, 0.85, 0);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.08;
    this.controls.minDistance = 0.4;
    this.controls.maxDistance = 80;
    this.controls.maxPolarAngle = Math.PI * 0.52;

    // ground: soft plane + grid (neutral QA stage)
    const groundMat = new THREE.MeshStandardMaterial({ color: 0x8f8a82, roughness: 0.96, metalness: 0 });
    this.ground = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), groundMat);
    this.ground.rotation.x = -Math.PI / 2;
    this.ground.position.y = -0.002;
    this.ground.receiveShadow = true;
    this.scene.add(this.ground);
    this.grid = new THREE.GridHelper(10, 20, 0x6d6a64, 0x5a5751);
    (this.grid.material as THREE.Material).transparent = true;
    (this.grid.material as THREE.Material).opacity = 0.55;
    this.grid.position.y = -0.001;
    this.scene.add(this.grid);

    // lights
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(2048, 2048);
    this.sun.shadow.camera.near = 0.5;
    this.sun.shadow.camera.far = 80;
    this.sun.shadow.camera.left = -8;
    this.sun.shadow.camera.right = 8;
    this.sun.shadow.camera.top = 8;
    this.sun.shadow.camera.bottom = -8;
    this.sun.shadow.bias = -0.00035; // engine.ts W14 shadow calibration
    this.sun.shadow.normalBias = 0.02;
    this.streetLamp.position.set(3.2, 4.6, 2.6); // like a nearby lamp pole
    this.scene.add(this.sun, this.sun.target, this.hemi, this.streetLamp);

    // 1 m reference cube (world units, never scaled)
    const cube = new THREE.BoxGeometry(1, 1, 1);
    this.refCube = new THREE.LineSegments(
      new THREE.EdgesGeometry(cube),
      new THREE.LineBasicMaterial({ color: 0xd9a441 }),
    );
    this.refCube.position.copy(this.refCubeBasePos);
    this.refCube.visible = false;
    cube.dispose();
    this.scene.add(this.refCube);

    this.stage.name = "stage";
    this.objectRoot.name = "objectRoot";
    this.stage.add(this.objectRoot);
    this.scene.add(this.stage);

    this.setLight("day");

    if (typeof window !== "undefined") {
      window.__OBJECTLAB__ = { ready: false, stats: null };
    }

    this.resizeObserver = new ResizeObserver(() => this.resize());
    this.resizeObserver.observe(canvas.parentElement ?? canvas);
    this.resize();
    this.lastFrameAt = performance.now();
    this.loop();
  }

  /* ------------------------------ public API ---------------------------- */

  setLight(id: LightPresetId): void {
    const p = LIGHT_PRESETS[id];
    this.renderer.toneMappingExposure = p.exposure;
    this.sun.color.set(p.sun);
    this.sun.intensity = p.sunI;
    this.hemi.color.set(p.hemiSky);
    this.hemi.groundColor.set(p.hemiGround);
    this.hemi.intensity = p.hemiI;
    this.streetLamp.color.set(p.streetlight ?? "#ffb85c");
    this.streetLamp.intensity = id === "night" ? (p.streetlightI ?? 0) : 0;
    const dir = sunDirection(p);
    this.sun.position.set(dir[0] * 30, dir[1] * 30, dir[2] * 30);
    this.sun.target.position.set(0, 0, 0);
    this.scene.background = new THREE.Color(p.bg);
    this.scene.fog = new THREE.Fog(new THREE.Color(p.fog), 25, 90);
  }

  setRecipe(recipe: PlaceableRecipe | null): void {
    this.recipe = recipe;
    this.rebuild();
  }

  setLod(mode: LodMode): void {
    this.lodMode = mode;
    this.rebuild();
  }

  setVariant(variant: number): void {
    this.variant = variant;
    this.rebuild();
  }

  setBBoxVisible(visible: boolean): void {
    if (this.bboxHelper) this.bboxHelper.visible = visible;
  }

  setTurntable(on: boolean): void {
    this.turntable = on;
  }

  setRefCube(visible: boolean): void {
    this.refCube.visible = visible;
  }

  setBatch(n: number): void {
    this.batch = Math.max(1, Math.min(64, Math.round(n)));
    this.rebuild();
  }

  resetCamera(): void {
    this.camera.position.set(2.8, 1.9, 3.6);
    this.controls.target.set(0, 0.85, 0);
    this.controls.update();
  }

  dispose(): void {
    this.disposed = true;
    cancelAnimationFrame(this.raf);
    this.resizeObserver?.disconnect();
    this.controls.dispose();
    this.clearObjectRoot();
    if (this.bboxHelper) {
      (this.bboxHelper.material as THREE.Material).dispose();
      this.bboxHelper.geometry.dispose();
    }
    this.refCube.geometry.dispose();
    (this.refCube.material as THREE.Material).dispose();
    this.grid.geometry.dispose();
    (this.ground.geometry as THREE.BufferGeometry).dispose();
    this.renderer.dispose();
  }

  /* ------------------------------ internals ----------------------------- */

  private clearObjectRoot(): void {
    // geometry + materials are library-cached/shared — never dispose them
    while (this.objectRoot.children.length) {
      this.objectRoot.remove(this.objectRoot.children[0]);
    }
  }

  private rebuild(): void {
    if (this.rebuildScheduled) return;
    this.rebuildScheduled = true;
    // defer to microtask so multiple setters in one React commit collapse
    queueMicrotask(() => {
      this.rebuildScheduled = false;
      this.rebuildNow();
    });
  }

  private rebuildNow(): void {
    this.clearObjectRoot();
    if (!this.recipe) {
      if (this.bboxHelper) this.bboxHelper.visible = false;
      return;
    }
    const recipe = this.recipe;
    const lod = this.resolveLod();
    this.effectiveLod = lod;

    // stage scale: largest dimension normalized to ~STAGE_TARGET_M
    const [w, h, d] = recipe.bbox;
    const maxDim = Math.max(w, h, d);
    this.stageScale = THREE.MathUtils.clamp(STAGE_TARGET_M / maxDim, 0.02, 50);
    this.stage.scale.setScalar(this.stageScale);

    if (this.batch > 1) {
      const transforms = [];
      const cols = Math.ceil(Math.sqrt(this.batch));
      const sx = w + 0.15;
      const sz = d + 0.15;
      const nVariants = recipe.variants?.length ?? 0;
      for (let i = 0; i < this.batch; i++) {
        const col = i % cols;
        const row = Math.floor(i / cols);
        const x = (col - (cols - 1) / 2) * sx;
        const z = (row - (Math.ceil(this.batch / cols) - 1) / 2) * sz;
        const variant = nVariants > 0 ? (i % (nVariants + 1)) - 1 : -1;
        transforms.push({
          pos: [x, 0, z] as [number, number, number],
          rotY: (i * 137.5) % 360, // golden angle variety
          variant,
        });
      }
      const meshes = objectLibrary.placeBatchRecipe(recipe, transforms, lod);
      for (const m of meshes) this.objectRoot.add(m);
    } else {
      const built = objectLibrary.build(recipe, { lod, variant: this.variant });
      for (const m of built.meshes) this.objectRoot.add(m);
    }

    // bbox wireframe sized from the RECIPE bbox (object units, stage-scaled)
    if (!this.bboxHelper) {
      const box = new THREE.Box3();
      this.bboxHelper = new THREE.Box3Helper(box, 0xd94f4f);
      this.stage.add(this.bboxHelper);
    }
    const b = this.bboxHelper;
    b.box.min.set(-w / 2, 0, -d / 2);
    b.box.max.set(w / 2, h, d / 2);
    b.visible = this.bboxVisible;
    this.refCube.position.copy(this.refCubeBasePos).setX(w * this.stageScale * 0.5 + 1.1);
  }

  private bboxVisible = false;
  setBBox(on: boolean): void {
    this.bboxVisible = on;
    this.setBBoxVisible(on);
  }

  private resolveLod(): Lod {
    if (this.lodMode !== "auto") return this.lodMode;
    const d = this.camera.position.distanceTo(this.controls.target);
    if (d < AUTO_LOD_NEAR) return 0;
    if (d < AUTO_LOD_MID) return 1;
    return 2;
  }

  private autoLodTick(): void {
    if (this.lodMode !== "auto" || !this.recipe) return;
    const lod = this.resolveLod();
    if (lod !== this.effectiveLod) {
      this.effectiveLod = lod;
      this.rebuild();
      this.cb.onLodResolved?.(lod);
    }
  }

  private resize(): void {
    const parent = this.canvas.parentElement;
    const w = parent?.clientWidth || this.canvas.clientWidth || 640;
    const h = parent?.clientHeight || this.canvas.clientHeight || 480;
    if (w === 0 || h === 0) return;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }

  private detectGpu(): string {
    const gl = this.renderer.getContext();
    try {
      const ext = gl.getExtension("WEBGL_debug_renderer_info");
      if (ext) {
        const s = gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) as string;
        if (s) return s;
      }
    } catch {
      /* fall through */
    }
    try {
      const s = gl.getParameter(gl.RENDERER) as string;
      return s || "unknown GPU";
    } catch {
      return "unknown GPU";
    }
  }

  private loop = (): void => {
    if (this.disposed) return;
    this.raf = requestAnimationFrame(this.loop);
    const now = performance.now();
    const dt = Math.max(1e-3, (now - this.lastFrameAt) / 1000);
    this.lastFrameAt = now;
    this.fpsEma = this.fpsEma * 0.92 + (1 / dt) * 0.08;

    if (this.turntable) this.stage.rotation.y += dt * 0.6;
    this.autoLodTick();
    this.controls.update();
    this.renderer.render(this.scene, this.camera);
    this.frames++;

    // stats at ~5 Hz
    if (now - this.lastStatsAt > 200) {
      this.lastStatsAt = now;
      if (!this.gpuString) this.gpuString = this.detectGpu();
      const info = this.renderer.info;
      const stats: LabStats = {
        fps: Math.round(this.fpsEma),
        tris: info.render.triangles,
        drawCalls: info.render.calls,
        geometries: info.memory.geometries,
        textures: info.memory.textures,
        gpu: this.gpuString,
        instances: this.recipe ? this.batch : 0,
        effectiveLod: this.effectiveLod,
        stageScale: this.stageScale,
      };
      if (typeof window !== "undefined" && window.__OBJECTLAB__) {
        window.__OBJECTLAB__.stats = stats;
        // ready once stats have been captured on a few frames
        window.__OBJECTLAB__.ready = this.frames > 6;
      }
      this.cb.onStats(stats);
    }
  };
}
