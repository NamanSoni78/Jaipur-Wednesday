import { casterChanged } from "./shadowWork";
/**
 * chunkStreamer.ts — 3-ring chunk streaming + worker pool (SPEC-ENGINE §3).
 *
 * Rings: R1 0-700 m (full detail + props + shadow casters), R2 700-1400 m
 * (worker keeps streetlights per SPEC §2 ring-LOD, everything else drops
 * props), R3 1400-renderDistance (ground+buildings+water, simplified).
 * Chunks past renderDistance + 150 m are disposed (geometry disposed, shared
 * textures/materials NEVER disposed per chunk).
 *
 * Worker protocol is exactly public/workers/chunkWorker.js:
 *   init  { type:'init', heightBuffer, res, worldSizeM, manifest, atlas }
 *   build { type:'build', i, j, ring }  ring 1|2|3
 *   done  { type:'done', i, j, ring, ground, buildings, roofs, roads,
 *           water|null, props:{trees,lights,tanks,chhatris} } (transferred)
 *
 * Budgets: worker pool min(4, cores-1) (W16), <= max(6, workers*2) requests
 * in flight, geometry upload per frame bounded by a hard ~5 ms wall-clock
 * budget + 3-chunk cap (W13 adaptive policy, W16/PERF-A hardening; done
 * messages queue up and are drained by the engine loop).
 * Priority: distance to camera, look-direction cone (dot > 0.5 -> /1.5);
 * movement prefetch entries sort behind every near-field request (W16).
 */

import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import type {
  AtlasManifest,
  ChunkRing,
  DrawCallsByLayer,
  GeoArrays,
  LayerToggles,
  WorkerDone,
  WorldManifest,
} from "./types";
import type { MaterialLibrary } from "./materials";
import type { WaterSystem } from "./water";
import type { PackedCity } from "../game/objects/packedCity";
import type { TerrainSystem } from "./terrain";
import type { Heightfield } from "./heightfield";
import { resolveUrl } from "./manifest";
import {
  Part2Loader,
  type Part2QualityConfig,
  type Part2Suppression,
} from "../game/objects/part2Loader";

/* ------------------------------ constants ------------------------------ */

const R1_MAX_M = 580;
const R2_MAX_M = 1250;
const R1_MIN_M = 290; // guarantees camera's own chunk (center <= 283 m) is always R1
/** Adaptive upload thresholds: fast-frame backlog drains are additionally bounded by
 * the hard wall-clock budget below, not by a fixed chunk count */
const UPLOAD_BACKLOG_THRESHOLD = 6;
const FAST_FRAME_MS = 12;
const BUILD_SAMPLE_WINDOW = 64;
/** chunk-center distance past R3 before we tear a chunk down */
const DISPOSE_MARGIN_M = 150;
/** recompute the desired set when the camera moves this far or this long */
const RECOMPUTE_MOVE_M = 50;
const RECOMPUTE_INTERVAL_S = 0.4;

/* W16 (PERF-A) — forward-movement hitch fixes:
 * - uploads are bounded by a hard wall-clock budget, not a chunk count, so
 *   a burst of worker completions can never stack into a 1-fps frame;
 * - sustained movement prefetches chunks ahead at their ARRIVAL ring, so
 *   ring-border rebuilds happen before the player gets there instead of
 *   arriving late and flooding the upload queue. */
/** main-thread geometry upload budget per frame (ms) */
const UPLOAD_TIME_BUDGET_MS = 5;
/** absolute stagger cap — never activate more than a few chunks per frame */
const MAX_UPLOADS_PER_FRAME = 3;
/** below this camera speed (m/s) there is nothing worth prefetching */
const PREFETCH_MIN_SPEED_MPS = 6;
/** how far ahead of the ring flip to prefetch */
const PREFETCH_LOOKAHEAD_S = 3;
/** clamp the look-ahead distance so sprints/teleports cannot overshoot */
const PREFETCH_LOOKAHEAD_MAX_M = 450;
/** prefetch entries sort behind every near-field request by this margin */
const PREFETCH_PRIORITY_PENALTY_M = 900;
/** keep a queued prefetch pinned this long before allowing a downgrade */
const PREFETCH_HOLD_S = 2;
/** world span shown by the minimap is owned by minimap.ts, not here */

type ChunkStatus = "wanted" | "queued" | "loading" | "building" | "ready" | "disposed";

interface ChunkRec {
  i: number;
  j: number;
  key: number;
  cx: number;
  cz: number;
  status: ChunkStatus;
  /** ring we want to end up with (more detailed wins) */
  wantedRing: ChunkRing;
  /** ring currently dispatched to a worker (0 = none) */
  pendingRing: 0 | ChunkRing;
  /** ring whose group is live in the scene (0 = nothing live) */
  builtRing: 0 | ChunkRing;
  group: THREE.Group | null;
  dist: number;
  /** W16 (PERF-A): streamer seconds until which a prefetch wantedRing stays
   *  pinned (stops the next recompute from downgrading queued prefetch work
   *  back to the current-position ring before a busy pool dispatches it) */
  prefetchUntilS: number;
}

export interface StreamerStats {
  r1: number;
  r2: number;
  r3: number;
  inFlight: number;
  queued: number;
  uploadQueueDepth: number;
  maxUploadQueueDepth: number;
  streamHitches: number;
  workerBuildAvgMs: number;
  workerBuildP95Ms: number;
  workerCount: number;
}

export interface StreamerCallbacks {
  onProgress: (loaded: number, total: number) => void;
  /** fired once when the initial R1 set around spawn is fully ready */
  onInitialComplete: () => void;
}

/* --------------------------- prop prototypes --------------------------- */

function buildPropPrototypes(): {
  treeTrunk: THREE.BufferGeometry;
  treeCanopy: THREE.BufferGeometry;
  pole: THREE.BufferGeometry;
  bulb: THREE.BufferGeometry;
  tank: THREE.BufferGeometry;
  chhatri: THREE.BufferGeometry;
} {
  // proven recipe: trunk + 3 canopy puffs (SPEC-ENGINE §2)
  const treeTrunk = new THREE.CylinderGeometry(0.14, 0.2, 2.6, 5);
  treeTrunk.translate(0, 1.3, 0);
  const puffA = new THREE.SphereGeometry(1.5, 7, 5);
  puffA.translate(0, 3.5, 0);
  const puffB = new THREE.SphereGeometry(1.15, 7, 5);
  puffB.translate(0.9, 2.8, 0.45);
  const puffC = new THREE.SphereGeometry(1.05, 7, 5);
  puffC.translate(-0.85, 2.9, -0.35);
  const treeCanopy = mergeGeometries([puffA, puffB, puffC], false) ?? puffA;
  puffA.dispose();
  puffB.dispose();
  puffC.dispose();
  // streetlight: pole + emissive bulb at +6.25 m
  const pole = new THREE.CylinderGeometry(0.08, 0.12, 6.2, 6);
  pole.translate(0, 3.1, 0);
  const bulb = new THREE.SphereGeometry(0.28, 8, 8);
  bulb.translate(0, 6.25, 0);
  // Sintex rooftop tank (black)
  const tank = new THREE.CylinderGeometry(0.55, 0.55, 1.25, 10);
  tank.translate(0, 0.625, 0);
  // chhatri dome cap
  const chhatri = new THREE.SphereGeometry(2.1, 14, 10, 0, Math.PI * 2, 0, 0.58 * Math.PI);
  return { treeTrunk, treeCanopy, pole, bulb, tank, chhatri };
}

/** per-kind (xz, y, xz) scale multipliers for the shared tree geometry */
const TREE_KIND_SCALE: ReadonlyArray<readonly [number, number, number]> = [
  [1, 1, 1], // 0 broadleaf
  [0.55, 1.35, 0.55], // 1 palm
  [0.55, 0.6, 0.55], // 2 scrub
  [0.7, 1.25, 0.7], // 3 pine
];

/* ------------------------------ streamer ------------------------------ */

export class ChunkStreamer {
  private readonly scene: THREE.Scene;
  private readonly manifest: WorldManifest;
  private readonly materials: MaterialLibrary;
  private readonly water: WaterSystem;
  private readonly cb: StreamerCallbacks;

  private readonly gridN: number;
  private readonly chunkSizeM: number;
  private readonly halfSizeM: number;

  private r1MaxM = R1_MAX_M;
  private r2MaxM = R2_MAX_M;
  private r1M!: number;
  private r2M!: number;
  private r3M!: number;
  private disposeM!: number;

  private readonly chunks = new Map<number, ChunkRec>();
  private readonly workers: Worker[] = [];
  private readonly inFlight = new Map<number, ChunkRec>(); // key -> rec
  private readonly uploadQueue: WorkerDone[] = [];
  private pendingList: ChunkRec[] = [];
  // Old chunks stay resident until their replacements are ready to draw.
  private readonly predecessors = new Map<THREE.Group, THREE.Group>();
  private idleHandle: ReturnType<typeof setTimeout> | undefined;
  private slowFrame = false;
  private readonly proto = buildPropPrototypes();

  /** P2 (PART2-WORLD-SPEC §9): handmade-world runtime. No zones → no-ops. */
  private readonly part2: Part2Loader;
  /** true once part2 zones.json settled (or timed out) — dispatch() waits for
   *  it so a zone-owned chunk never builds procedural layers it must hide */
  private part2Settled = false;

  private layers: LayerToggles;
  private nextWorker = 0;
  private readonly maxInFlight: number;

  // W13 telemetry & shadow dirty tracking
  private readonly buildMsSamples: number[] = [];
  private maxUploadQueueDepth = 0;
  private streamHitches = 0;
  private ring1Dirty = true;

  /** initial R1 set around spawn -> progress -> ready */
  private initialPending: Set<number> | null = null;
  private initialTotal = 0;
  private initialFired = false;

  private lastRecomputePos = new THREE.Vector3(1e9, 0, 1e9);
  private lastRecomputeT = -1e9;
  private disposed = false;

  // W16 (PERF-A): smoothed camera velocity (m/s) for movement-aware prefetch
  private readonly prevCamPos = new THREE.Vector3(NaN, NaN, NaN);
  private lastUpdateS = NaN;
  private velX = 0;
  private velZ = 0;
  private speedMps = 0;

  // scratch (no per-frame allocations)
  private readonly _m = new THREE.Matrix4();
  private readonly _p = new THREE.Vector3();
  private readonly _q = new THREE.Quaternion();
  private readonly _s = new THREE.Vector3();

  constructor(
    scene: THREE.Scene,
    heightfield: Heightfield,
    manifest: WorldManifest,
    atlas: AtlasManifest,
    materials: MaterialLibrary,
    water: WaterSystem,
    layers: LayerToggles,
    renderDistanceM: number,
    cb: StreamerCallbacks,
    private readonly terrain: TerrainSystem,
    part2Quality?: Partial<Part2QualityConfig>,
    packed?: PackedCity,
    visibility = packed?.visibility,
  ) {
    this.scene = scene;
    this.manifest = manifest;
    this.materials = materials;
    this.water = water;
    this.cb = cb;
    this.layers = { ...layers };
    this.terrain.roads.value = Number(layers.roads);
    this.gridN = manifest.gridN;
    this.chunkSizeM = manifest.chunkSizeM;
    this.halfSizeM = manifest.sizeM / 2;
    this.setRingRadii(renderDistanceM);

    // W13: scale worker pool with CPU threads: min(4, max(2, cores - 2)).
    // W16 (PERF-A): floor raised to cores-1 (cap 4 unchanged). Two workers
    // could not drain the R1/R2/R3 rebuild burst of a chunk-border crossing
    // fast enough, so completions arrived late and bunched, then flooded the
    // upload queue in single frames (user-reported 60 -> 1 fps forward hitch).
    const hw =
      typeof navigator !== "undefined" && navigator.hardwareConcurrency
        ? navigator.hardwareConcurrency
        : 4;
    const workerCount = Math.min(4, Math.max(2, hw - 1));
    this.maxInFlight = Math.max(6, workerCount * 2);

    const url = resolveUrl("workers/chunkWorker.js");
    for (let w = 0; w < workerCount; w++) {
      const worker = new Worker(url);
      // each worker owns a copy of the height buffer (transferable)
      const buffer = heightfield.bufferSlice();
      worker.postMessage(
        {
          type: "init",
          heightBuffer: buffer,
          res: heightfield.res,
          worldSizeM: manifest.sizeM,
          manifest,
          atlas,
        },
        [buffer],
      );
      worker.onmessage = (ev: MessageEvent) => this.onWorkerMessage(ev);
      worker.onerror = () => {
        // treat a crashed worker job as an empty chunk; keep streaming
        console.warn("[chunkStreamer] worker error");
      };
      this.workers.push(worker);
    }

    // P2 (SPEC §9): init() fetches /world/part2/zones.json once — an absent
    // index resolves immediately (zero behavior change when no zones exist).
    this.part2 = new Part2Loader((layer) => this.layerVisible(layer), part2Quality, packed, terrain, visibility);
    void this.part2
      .init()
      .catch(() => undefined)
      .then(() => {
        this.part2Settled = true;
      });
  }

  /* ---------------------------- public API ---------------------------- */

  update(camPos: THREE.Vector3, camDir: THREE.Vector3, nowS: number): void {
    if (this.disposed) return;
    // W16 (PERF-A): track a smoothed camera velocity so recompute() can
    // prefetch chunks in the movement direction BEFORE the ring flip.
    if (Number.isFinite(this.lastUpdateS) && nowS > this.lastUpdateS) {
      const dt = Math.min(0.25, Math.max(0.001, nowS - this.lastUpdateS));
      const k = Math.min(1, dt * 2.5); // ~0.4 s smoothing time constant
      let ivx = (camPos.x - this.prevCamPos.x) / dt;
      let ivz = (camPos.z - this.prevCamPos.z) / dt;
      const isp = Math.hypot(ivx, ivz);
      if (isp > 500) {
        // one-frame jump (teleport snap): don't let it inflate direction
        const s = 500 / isp;
        ivx *= s;
        ivz *= s;
      }
      this.velX += (ivx - this.velX) * k;
      this.velZ += (ivz - this.velZ) * k;
      this.speedMps = Math.hypot(this.velX, this.velZ);
    }
    this.prevCamPos.copy(camPos);
    this.lastUpdateS = nowS;
    const moved =
      camPos.distanceToSquared(this.lastRecomputePos) > RECOMPUTE_MOVE_M * RECOMPUTE_MOVE_M;
    if (moved || nowS - this.lastRecomputeT > RECOMPUTE_INTERVAL_S) {
      this.lastRecomputePos.copy(camPos);
      this.lastRecomputeT = nowS;
      this.recompute(camPos, camDir, nowS);
    }
    this.dispatch();
  }

  /**
   * Adaptive frame-time-aware geometry upload drain (W13, hardened W16/PERF-A):
   * - keep draining even when every frame exceeds 24 ms (iGPU, software GL)
   * - W16: beyond the first upload, the drain is bounded by a hard wall-clock
   *   budget (UPLOAD_TIME_BUDGET_MS) plus a per-frame cap instead of a fixed
   *   chunk count, so a burst of worker completions can never stack enough
   *   main-thread geometry work (buildGroup + GPU upload + scene add) to
   *   drop a frame to 1 fps. Activation is staggered by the same loop.
   * Stale/disposed queue entries are skipped without consuming upload budget.
   */
  processUploads(lastFrameMs = 16.6): number {
    this.slowFrame = lastFrameMs > 40;
    const uploaded = this.drain(lastFrameMs, UPLOAD_TIME_BUDGET_MS);
    this.schedulePreparation();
    return uploaded;
  }

  // BatchedMesh assembly is CPU work. While the GPU is busy with a long
  // frame, keep preparing nearby chunks in short, cancellable tasks. The
  // renderer remains the sole owner of actual WebGL uploads at draw time.
  private schedulePreparation() {
    if (this.disposed || this.idleHandle !== undefined || !this.slowFrame || this.speedMps >= 5) return;
    if (!this.uploadQueue.length && !this.part2.debug.uploadQueueDepth && !this.terrain.pending) return;
    this.idleHandle = setTimeout(this.prepareBetweenFrames, 12);
  }

  private readonly prepareBetweenFrames = () => {
    this.idleHandle = undefined;
    if (this.disposed || !this.slowFrame || this.speedMps >= 5) return;
    this.drain(0, 3);
    this.schedulePreparation();
  };

  private drain(lastFrameMs: number, budget: number) {
    const start = performance.now();
    const depth = this.uploadQueue.length;
    // A long frame coincident with streaming, independently of the cause.
    if (lastFrameMs > 100 && (depth || this.part2.debug.uploadQueueDepth || this.part2.debug.pendingBuilds)) {
      this.streamHitches++;
    }
    let uploaded = 0;
    if (depth > 0) {
      let allowed = 1; // W13 safety valve: exactly one upload
      if (lastFrameMs < FAST_FRAME_MS && depth > UPLOAD_BACKLOG_THRESHOLD) {
        allowed = MAX_UPLOADS_PER_FRAME; // fast frame + backlog: drain within budget
      }
      while (uploaded < allowed && this.uploadQueue.length > 0) {
        if (uploaded > 0 && performance.now() - start > budget) break;
        const data = this.uploadQueue.shift();
        if (!data) break;
        const rec = this.chunks.get(this.key(data.i, data.j));
        if (!rec || rec.status === "disposed") continue;
        const group = this.buildGroup(data);
        if (rec.group) {
          if (group && group.userData.handmade) {
            group.visible = false;
            this.predecessors.set(group, rec.group);
          } else {
            this.disposeGroup(rec.group);
          }
        }
        rec.group = group;
        rec.builtRing = data.ring;
        if (group) this.scene.add(group);
        rec.status = "ready";
        if (!group?.userData.handmade) this.noteInitialProgress(rec.key);
        if (group && casterChanged(data.ring, !!group.parent, group.visible)) this.ring1Dirty = true;
        uploaded++;
      }
    }
    // W31: drain Part-2 BatchedMesh uploads inside the SAME 5 ms wall-clock budget
    if (this.terrain.pending && performance.now() - start < budget * .8) this.terrain.prepare();
    const spent = performance.now() - start;
    const p2Budget = Math.max(0, budget - spent);
    if (p2Budget > 0.3) {
      this.part2.processUploads(p2Budget, this.prevCamPos.x, this.prevCamPos.z);
      // Only the completion callback knows which ring just became visible.
    }
    this.dispatch();
    return uploaded;
  }

  /** returns true once if any Ring-1 shadow-casting chunk changed since last check */
  consumeRing1Dirty(): boolean {
    if (!this.ring1Dirty) return false;
    this.ring1Dirty = false;
    return true;
  }

  /** cheap Ring-1 live count — no buildMs sort, no allocation. W16 (PERF-A):
   *  the streetlight pool probes this EVERY frame; getStats() slices + sorts
   *  the buildMs sample window and must stay at the 4 Hz stats cadence. */
  countRing1(): number {
    let n = 0;
    for (const rec of this.chunks.values()) {
      if (rec.status === "ready" && rec.builtRing === 1) n++;
    }
    return n;
  }

  /**
   * Proportional ring radii scaling (W13, refines BUG-0019):
   * - r3 = max(290, rd)
   * - r1 = min(580, max(290, min(r3, rd * 0.6)))
   * - r2 = min(1250, max(r1, min(r3, rd * 0.85)))
   * Floor 290 m guarantees the camera's own chunk (center <= 283 m) is always
   * Ring 1 even at rd=80, while rd=600/1000/2000 keep R1 focused on the near
   * field (<= ~350-580 m chunk centers) and push distance chunks to R2/R3 LOD.
   */
  private setRingRadii(rd: number): void {
    const r3 = Math.max(R1_MIN_M, rd);
    const r1 = Math.min(this.r1MaxM, Math.max(R1_MIN_M, Math.min(r3, rd * 0.6)));
    const r2 = Math.min(this.r2MaxM, Math.max(r1, Math.min(r3, rd * 0.85)));
    this.r1M = r1;
    this.r2M = r2;
    this.r3M = r3;
    this.terrain.setDistance(r3);
    this.disposeM = this.r3M + DISPOSE_MARGIN_M;
  }

  // Start promotions 80 metres before a pruned group could become visible.
  // Re-evaluate the bound if the user shrinks the preset or view distance.
  private innerLimit(ring: ChunkRing) {
    return ring === 1 ? 0 : Math.max(0, (ring === 2 ? this.r1M : this.r2M) - 80);
  }

  setRenderDistance(d: number): void {
    this.setRingRadii(d);
    this.lastRecomputeT = -1e9; // force recompute next update
  }

  /** W31: configure custom ring caps + render distance for quality tiers */
  setRingConfig(rd: number, r1MaxM = R1_MAX_M, r2MaxM = R2_MAX_M): void {
    this.r1MaxM = Math.max(R1_MIN_M, r1MaxM);
    this.r2MaxM = Math.max(this.r1MaxM, r2MaxM);
    this.setRingRadii(rd);
    this.lastRecomputeT = -1e9;
  }

  /** W31: forward quality tier config (lodBias, cache caps) to Part2Loader */
  setPart2Quality(cfg: Partial<Part2QualityConfig>): void {
    this.part2.setQualityConfig(cfg);
  }

  setLayers(layers: LayerToggles): void {
    this.layers = { ...layers };
    this.terrain.roads.value = Number(layers.roads);
    this.terrain.setBuildings(layers.buildings);
    for (const rec of this.chunks.values()) {
      if (rec.group) this.applyLayerVisibility(rec.group);
    }
  }

  get deliveryStats() { return this.part2.debug; }

  getStats(): StreamerStats {
    let r1 = 0;
    let r2 = 0;
    let r3 = 0;
    let inFlight = 0;
    let queued = 0;
    for (const rec of this.chunks.values()) {
      if (rec.status === "ready") {
        if (rec.builtRing === 1) r1++;
        else if (rec.builtRing === 2) r2++;
        else r3++;
      } else if (rec.status === "loading" || rec.status === "building") {
        inFlight++;
      } else if (rec.status === "wanted" || rec.status === "queued") {
        queued++;
      }
    }
    let workerBuildAvgMs = 0;
    let workerBuildP95Ms = 0;
    if (this.buildMsSamples.length > 0) {
      let sum = 0;
      for (let k = 0; k < this.buildMsSamples.length; k++) sum += this.buildMsSamples[k];
      workerBuildAvgMs = sum / this.buildMsSamples.length;
      const sorted = this.buildMsSamples.slice().sort((a, b) => a - b);
      workerBuildP95Ms = sorted[Math.min(sorted.length - 1, Math.floor(sorted.length * 0.95))];
    }
    return {
      r1,
      r2,
      r3,
      inFlight,
      queued,
      uploadQueueDepth: this.uploadQueue.length + this.terrain.pending,
      maxUploadQueueDepth: this.maxUploadQueueDepth,
      streamHitches: this.streamHitches,
      workerBuildAvgMs,
      workerBuildP95Ms,
      workerCount: this.workers.length,
    };
  }

  /** count visible chunk meshes by layer (optionally frustum-culled) */
  getLayerDrawCalls(frustum?: THREE.Frustum): DrawCallsByLayer {
    const out: DrawCallsByLayer = {
      ground: 0,
      buildings: 0,
      roofs: 0,
      roads: 0,
      water: 0,
      trees: 0,
      lights: 0,
      tanks: 0,
      other: 0,
    };
    for (const rec of this.chunks.values()) {
      if (!rec.group || !rec.group.visible) continue;
      for (const child of rec.group.children) {
        if (!child.visible) continue;
        if (frustum) {
          const mesh = child as THREE.Mesh;
          if (mesh.geometry && mesh.geometry.boundingSphere) {
            if (!frustum.intersectsSphere(mesh.geometry.boundingSphere)) continue;
          }
        }
        const key = (child.userData.layerKey || child.userData.layer || "other") as keyof DrawCallsByLayer;
        if (key in out) out[key]++;
        else out.other++;
      }
    }
    return out;
  }

  /** safety valve: engine may force the initial set complete (watchdog) */
  forceInitialComplete(): void {
    if (!this.initialFired) {
      this.initialPending = null;
      this.fireInitialComplete();
    }
  }

  dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
    if (this.idleHandle !== undefined) clearTimeout(this.idleHandle);
    for (const rec of this.chunks.values()) {
      if (rec.group) this.disposeGroup(rec.group);
      rec.status = "disposed";
    }
    this.chunks.clear();
    this.inFlight.clear();
    this.uploadQueue.length = 0;
    this.pendingList = [];
    for (const w of this.workers) w.terminate();
    this.workers.length = 0;
    this.part2.dispose();
    this.proto.treeTrunk.dispose();
    this.proto.treeCanopy.dispose();
    this.proto.pole.dispose();
    this.proto.bulb.dispose();
    this.proto.tank.dispose();
    this.proto.chhatri.dispose();
  }

  /* ---------------------------- scheduling ---------------------------- */

  private key(i: number, j: number): number {
    return i * this.gridN + j;
  }

  private recompute(camPos: THREE.Vector3, camDir: THREE.Vector3, nowS: number): void {
    const pending: ChunkRec[] = [];
    const chunk = this.chunkSizeM;
    const half = this.halfSizeM;

    // W16 (PERF-A): predicted position PREFETCH_LOOKAHEAD_S ahead (clamped
    // into the world). Chunks near it get requested at their ARRIVAL ring so
    // the ring-border rebuild happens before the player gets there, instead
    // of a late burst flooding the upload queue when the border is crossed.
    const sustain = this.speedMps >= PREFETCH_MIN_SPEED_MPS;
    let predX = 0;
    let predZ = 0;
    if (sustain) {
      const lead = Math.min(PREFETCH_LOOKAHEAD_MAX_M, this.speedMps * PREFETCH_LOOKAHEAD_S);
      predX = THREE.MathUtils.clamp(
        camPos.x + (this.velX / this.speedMps) * lead,
        -half + chunk * 0.5,
        half - chunk * 0.5,
      );
      predZ = THREE.MathUtils.clamp(
        camPos.z + (this.velZ / this.speedMps) * lead,
        -half + chunk * 0.5,
        half - chunk * 0.5,
      );
    }

    for (let i = 0; i < this.gridN; i++) {
      for (let j = 0; j < this.gridN; j++) {
        const cx = -half + chunk * (i + 0.5);
        const cz = -half + chunk * (j + 0.5);
        const dx = cx - camPos.x;
        const dz = cz - camPos.z;
        const dist = Math.sqrt(dx * dx + dz * dz);
        const key = this.key(i, j);
        let rec = this.chunks.get(key);

        if (dist > this.disposeM) {
          if (rec) {
            if (rec.builtRing === 1) this.ring1Dirty = true;
            if (this.inFlight.has(key)) {
              // flight still in the air: tear down visuals now, the result
              // will be dropped when it lands (onWorkerMessage deletes rec)
              if (rec.group) {
                this.disposeGroup(rec.group);
                rec.group = null;
                rec.builtRing = 0;
              }
              rec.status = "disposed";
            } else {
              if (rec.group) this.disposeGroup(rec.group);
              rec.status = "disposed";
              this.chunks.delete(key);
            }
            this.noteInitialProgress(key);
          }
          continue;
        }

        const desired: 0 | ChunkRing =
          dist <= this.r1M ? 1 : dist <= this.r2M ? 2 : dist <= this.r3M ? 3 : 0;
        // W16 (PERF-A): ring this chunk will be wanted at when the camera
        // reaches the predicted position (0 = never). wantFinal is the more
        // detailed of "now" vs. "arrival", so border crossings pre-build.
        let wantFinal: 0 | ChunkRing = desired;
        if (sustain && desired !== 1) {
          const pdx = cx - predX;
          const pdz = cz - predZ;
          const pdist = Math.sqrt(pdx * pdx + pdz * pdz);
          const pdesired: 0 | ChunkRing =
            pdist <= this.r1M ? 1 : pdist <= this.r2M ? 2 : pdist <= this.r3M ? 3 : 0;
          if (pdesired !== 0 && (wantFinal === 0 || pdesired < wantFinal)) wantFinal = pdesired;
        }
        // true when wantFinal is more detailed than the current position
        // justifies -> this entry is speculative prefetch work
        const prefetched = wantFinal < desired || (desired === 0 && wantFinal > 0);
        if (wantFinal === 0) {
          // between R3 and dispose radius: keep what we have, request nothing
          if (rec && rec.status !== "ready" && rec.status !== "disposed") {
            // leave loading chunks alone; they will finish and land
          }
          continue;
        }

        if (!rec) {
          rec = {
            i,
            j,
            key,
            cx,
            cz,
            status: "wanted",
            wantedRing: wantFinal,
            pendingRing: 0,
            builtRing: 0,
            group: null,
            dist,
            prefetchUntilS: prefetched ? nowS + PREFETCH_HOLD_S : 0,
          };
          this.chunks.set(key, rec);
          pending.push(rec);
          continue;
        }

        rec.dist = dist;
        if (rec.status === "ready" || rec.status === "disposed") {
          if (rec.status === "disposed") {
            // respawn a previously disposed chunk
            rec.status = "wanted";
            rec.wantedRing = wantFinal;
            rec.builtRing = 0;
            rec.group = null;
            rec.prefetchUntilS = prefetched ? nowS + PREFETCH_HOLD_S : 0;
            pending.push(rec);
          } else if (wantFinal < rec.builtRing || (
            rec.builtRing && rec.group?.userData.innerLimit > this.innerLimit(rec.builtRing)
          )) {
            // camera (or its predicted position) came closer: rebuild at
            // higher detail, keep old group visible until the new one lands
            // (no holes)
            rec.status = "wanted";
            rec.wantedRing = Math.min(wantFinal, rec.builtRing) as ChunkRing;
            rec.prefetchUntilS = prefetched ? nowS + PREFETCH_HOLD_S : 0;
            pending.push(rec);
          }
          // wantFinal >= builtRing: current detail is good enough, never
          // downgrade a live chunk (avoids rebuild thrash at ring borders)
        } else if (rec.status === "wanted" || rec.status === "queued") {
          if (prefetched && wantFinal < rec.wantedRing) {
            // stronger prefetch: pin the arrival ring immediately
            rec.wantedRing = wantFinal;
            rec.prefetchUntilS = nowS + PREFETCH_HOLD_S;
          } else if (wantFinal < rec.wantedRing) {
            // W16: hold expires before a queued prefetch is downgraded back
            // to the current-position ring (a busy pool may not have
            // dispatched it yet)
            if (nowS >= rec.prefetchUntilS) rec.wantedRing = wantFinal;
          } else if (wantFinal > rec.wantedRing && rec.builtRing === 0) {
            rec.wantedRing = wantFinal;
          }
          pending.push(rec);
        }
        // loading/building chunks keep their in-flight ring
      }
    }

    // priority: distance, with look-direction cone boost (dot > 0.5 -> /1.5).
    // W16 (PERF-A): prefetch entries (wanted ring more detailed than the
    // current position justifies) sort behind every near-field request, so
    // speculative geometry only ever consumes spare worker capacity.
    const ringForDist = (d: number): number => (d <= this.r1M ? 1 : d <= this.r2M ? 2 : 3);
    const lookBoost = (rec: ChunkRec): number => {
      const len = Math.max(1, rec.dist);
      const dot = ((rec.cx - camPos.x) / len) * camDir.x + ((rec.cz - camPos.z) / len) * camDir.z;
      const base = dot > 0.5 ? rec.dist / 1.5 : rec.dist;
      return rec.wantedRing < ringForDist(rec.dist) ? base + PREFETCH_PRIORITY_PENALTY_M : base;
    };
    pending.sort((a, b) => lookBoost(a) - lookBoost(b));
    for (const rec of pending) rec.status = "queued";
    this.pendingList = pending;

    // prune disposed chunks from uploadQueue so stale entries do not inflate depth
    if (this.uploadQueue.length > 0) {
      let write = 0;
      for (let r = 0; r < this.uploadQueue.length; r++) {
        const item = this.uploadQueue[r];
        const rec = this.chunks.get(this.key(item.i, item.j));
        if (rec && rec.status !== "disposed") {
          this.uploadQueue[write++] = item;
        }
      }
      this.uploadQueue.length = write;
    }

    // snapshot the initial R1 set once for the loading screen
    if (!this.initialPending && !this.initialFired) {
      const set = new Set<number>();
      for (const rec of pending) if (rec.wantedRing === 1) set.add(rec.key);
      for (const rec of this.chunks.values()) {
        if (rec.status === "ready" && rec.builtRing === 1) set.add(rec.key);
      }
      this.initialPending = set;
      this.initialTotal = Math.max(1, set.size);
      if (set.size === 0) {
        this.initialPending = null;
        this.fireInitialComplete();
      } else {
        this.cb.onProgress(this.initialTotal - set.size, this.initialTotal);
      }
    }
  }

  private dispatch(): void {
    // P2: hold dispatch only until the part2 zone index settles (≤ 4 s
    // timeout inside Part2Loader.init) — after that, streaming always runs
    if (this.disposed || !this.part2Settled) return;
    // Backpressure across both workers, including any ongoing page decodes.
    // An ultra spawn should never enqueue the entire disk at once.
    const available = 16 - this.uploadQueue.length - this.part2.debug.pendingBuilds - this.part2.debug.uploadQueueDepth;
    while (this.inFlight.size < Math.min(this.maxInFlight, available) && this.pendingList.length > 0) {
      const rec = this.pendingList.shift();
      if (!rec) return;
      if (rec.status !== "queued") continue; // stale entry
      if (rec.pendingRing !== 0) continue; // already in flight
      rec.status = "loading";
      rec.pendingRing = rec.wantedRing;
      this.inFlight.set(rec.key, rec);
      const worker = this.workers[this.nextWorker];
      this.nextWorker = (this.nextWorker + 1) % this.workers.length;
      worker.postMessage({ type: "build", i: rec.i, j: rec.j, ring: rec.wantedRing });
      // P2: overlap the handmade placement fetch with the worker build
      this.part2.prefetchChunk(rec.i, rec.j);
    }
  }

  private onWorkerMessage(ev: MessageEvent): void {
    const msg = ev.data as WorkerDone;
    if (!msg || msg.type !== "done") return;
    const key = this.key(msg.i, msg.j);
    const rec = this.chunks.get(key);
    this.inFlight.delete(key);
    if (this.disposed) return;
    if (rec) rec.pendingRing = 0; // always clear, even for dropped results
    if (typeof msg.buildMs === "number" && Number.isFinite(msg.buildMs)) {
      this.buildMsSamples.push(msg.buildMs);
      if (this.buildMsSamples.length > BUILD_SAMPLE_WINDOW) this.buildMsSamples.shift();
    }
    if (!rec || rec.status === "disposed") {
      // chunk was disposed while in flight — drop and delete record (prevents Map leak)
      if (rec) this.chunks.delete(key);
      this.noteInitialProgress(key);
      return;
    }
    rec.status = "building";
    this.uploadQueue.push(msg);
    if (this.uploadQueue.length > this.maxUploadQueueDepth) {
      this.maxUploadQueueDepth = this.uploadQueue.length;
    }
    this.dispatch();
    this.schedulePreparation();
  }

  private noteInitialProgress(key: number): void {
    if (!this.initialPending) return;
    if (this.initialPending.delete(key)) {
      this.cb.onProgress(this.initialTotal - this.initialPending.size, this.initialTotal);
      if (this.initialPending.size === 0) {
        this.initialPending = null;
        this.fireInitialComplete();
      }
    }
  }

  private fireInitialComplete(): void {
    if (this.initialFired) return;
    this.initialFired = true;
    this.cb.onInitialComplete();
  }

  /* ------------------------- mesh construction ------------------------- */

  private toGeometry(a: GeoArrays): THREE.BufferGeometry | null {
    if (!a || a.idx.length === 0 || a.pos.length === 0) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(a.pos, 3));
    if (a.nor && a.nor.length > 0) g.setAttribute("normal", new THREE.BufferAttribute(a.nor, 3));
    if (a.uv && a.uv.length > 0) g.setAttribute("uv", new THREE.BufferAttribute(a.uv, 2));
    if (a.col && a.col.length > 0) g.setAttribute("color", new THREE.BufferAttribute(a.col, 3));
    g.setIndex(new THREE.BufferAttribute(a.idx, 1));
    g.computeBoundingSphere();
    return g;
  }

  private makeMesh(
    a: GeoArrays,
    mat: THREE.Material,
    layer: string,
    castShadow: boolean,
    receiveShadow: boolean,
  ): THREE.Mesh | null {
    const geo = this.toGeometry(a);
    if (!geo) return null;
    const mesh = new THREE.Mesh(geo, mat);
    mesh.userData.layer = layer;
    mesh.castShadow = castShadow;
    mesh.receiveShadow = receiveShadow;
    mesh.visible = this.layerVisible(layer);
    return mesh;
  }

  private layerVisible(layer: string): boolean {
    const on = this.layers[layer as keyof LayerToggles];
    return on === undefined ? true : on;
  }

  private makeInstanced(
    geo: THREE.BufferGeometry,
    mat: THREE.Material,
    data: Float32Array,
    stride: number,
    layer: string,
    castShadow: boolean,
    compose: (rec: Float32Array, base: number) => void,
  ): THREE.InstancedMesh | null {
    const count = data.length / stride;
    if (count < 1) return null;
    const mesh = new THREE.InstancedMesh(geo, mat, count);
    for (let k = 0; k < count; k++) {
      compose(data, k * stride);
      mesh.setMatrixAt(k, this._m);
    }
    mesh.instanceMatrix.needsUpdate = true;
    mesh.userData.layer = layer;
    mesh.castShadow = castShadow;
    mesh.receiveShadow = false;
    mesh.visible = this.layerVisible(layer);
    return mesh;
  }

  /** builds the full chunk group from a worker result */
  private buildGroup(d: WorkerDone): THREE.Group | null {
    const castShadows = d.ring === 1;
    // P2 (SPEC §9): when a part2 zone owns this chunk, suppress the
    // procedural layers it replaces — the handmade placements take over
    const sup: Part2Suppression | null = this.part2.suppressionFor(d.i, d.j);
    const group = new THREE.Group();
    group.name = `c${d.i}_${d.j}_r${d.ring}`;
    group.userData.chunk = true;
    group.userData.casterRing = d.ring;

    const ground = this.makeMesh(d.ground, this.materials.ground, "ground", false, true);
    if (ground) {
      this.terrain.register(group, ground, d.i, d.j, d.ring);
      group.add(ground);
    }

    // buildings + roofs share the "buildings" layer toggle
    const buildings = sup?.buildings
      ? null
      : this.makeMesh(
          d.buildings,
          this.materials.buildings,
          "buildings",
          castShadows,
          true,
        );
    if (buildings) group.add(buildings);
    const roofs = sup?.buildings
      ? null
      : this.makeMesh(d.roofs, this.materials.roofs, "buildings", castShadows, true);
    if (buildings || roofs) this.materials.useLegacy("buildings");
    if (roofs) {
      roofs.userData.layerKey = "roofs";
      group.add(roofs);
    }

    const roads = sup?.roads
      ? null
      : this.makeMesh(d.roads, this.materials.roads, "roads", false, true);
    if (roads) {
      this.materials.useLegacy("roads");
      group.add(roads);
    }

    if (d.water) {
      const waterGeo = this.toGeometry(d.water);
      if (waterGeo) {
        const waterMesh = new THREE.Mesh(waterGeo, this.water.material);
        this.water.probe.observe(waterMesh);
        waterMesh.userData.layer = "water";
        waterMesh.receiveShadow = false;
        waterMesh.visible = this.layers.water;
        group.add(waterMesh);
      }
    }

    // props (worker already applies ring LOD rules)
    const p = d.props;
    const q = this._q; // identity rotation
    q.identity();
    const sOne = this._s;
    const pos = this._p;

    const trunk =
      sup?.trees
        ? null
        : this.makeInstanced(
            this.proto.treeTrunk,
            this.materials.treeTrunk,
            p.trees,
            5,
            "trees",
            castShadows,
            (rec, base) => {
              const kindScale = TREE_KIND_SCALE[Math.min(3, Math.max(0, rec[base + 4] | 0))];
              const sc = rec[base + 3] || 1;
              pos.set(rec[base], rec[base + 1], rec[base + 2]);
              sOne.set(sc * kindScale[0], sc * kindScale[1], sc * kindScale[2]);
              this._m.compose(pos, q, sOne);
            },
          );
    if (trunk) group.add(trunk);
    const canopy =
      sup?.trees
        ? null
        : this.makeInstanced(
            this.proto.treeCanopy,
            this.materials.treeCanopy,
            p.trees,
            5,
            "trees",
            castShadows,
            (rec, base) => {
              const kindScale = TREE_KIND_SCALE[Math.min(3, Math.max(0, rec[base + 4] | 0))];
              const sc = rec[base + 3] || 1;
              pos.set(rec[base], rec[base + 1], rec[base + 2]);
              sOne.set(sc * kindScale[0], sc * kindScale[1], sc * kindScale[2]);
              this._m.compose(pos, q, sOne);
            },
          );
    if (canopy) group.add(canopy);

    const pole =
      sup?.lights
        ? null
        : this.makeInstanced(
            this.proto.pole,
            this.materials.pole,
            p.lights,
            3,
            "lights",
            false,
            (rec, base) => {
              pos.set(rec[base], rec[base + 1], rec[base + 2]);
              sOne.set(1, 1, 1);
              this._m.compose(pos, q, sOne);
            },
          );
    if (pole) group.add(pole);
    const bulb =
      sup?.lights
        ? null
        : this.makeInstanced(
            this.proto.bulb,
            this.materials.bulb,
            p.lights,
            3,
            "lights",
            false,
            (rec, base) => {
              pos.set(rec[base], rec[base + 1], rec[base + 2]);
              sOne.set(1, 1, 1);
              this._m.compose(pos, q, sOne);
            },
          );
    if (bulb) group.add(bulb);

    const tank =
      sup?.tanks
        ? null
        : this.makeInstanced(
            this.proto.tank,
            this.materials.tank,
            p.tanks,
            3,
            "tanks",
            false,
            (rec, base) => {
              pos.set(rec[base], rec[base + 1], rec[base + 2]);
              sOne.set(1, 1, 1);
              this._m.compose(pos, q, sOne);
            },
          );
    if (tank) group.add(tank);

    const chhatri =
      sup?.chhatris
        ? null
        : this.makeInstanced(
            this.proto.chhatri,
            this.materials.chhatri,
            p.chhatris,
            3,
            "buildings",
            castShadows,
            (rec, base) => {
              pos.set(rec[base], rec[base + 1], rec[base + 2]);
              sOne.set(1, 1, 1);
              this._m.compose(pos, q, sOne);
            },
          );
    if (chhatri) group.add(chhatri);

    // Signal readiness only after the last handmade bucket has landed,
    // including during a ring upgrade. Do not punch a hole at the border.
    if (sup || this.part2.hasContentFor(d.i, d.j)) {
      group.userData.handmade = true;
      const key = this.key(d.i, d.j);
      const done = () => {
        if (this.disposed || !group.parent) return;
        const previous = this.predecessors.get(group);
        if (previous) {
          this.predecessors.delete(group);
          this.disposeGroup(previous);
          group.visible = true;
        }
        if (casterChanged(d.ring, !!group.parent, group.visible)) this.ring1Dirty = true;
        this.noteInitialProgress(key);
      };
      const minimum = this.innerLimit(d.ring);
      group.userData.innerLimit = minimum;
      void this.part2.attachChunkGroup(group, d.i, d.j, d.ring, done, minimum).then(queued => {
        if (!queued) done();
        else this.schedulePreparation();
      });
    } else if (group.children.length === 0) return null;
    return group;
  }

  private applyLayerVisibility(group: THREE.Group): void {
    for (const child of group.children) {
      const layer = child.userData.layer as string | undefined;
      if (layer) {
        const on = this.layerVisible(layer);
        if (child.userData.part2) child.userData.layerOn = on;
        child.visible = on && child.userData.visibleCount !== 0;
      }
    }
  }

  /** geometry disposal — shared prototype geometries are never disposed here
   *  (only InstancedMesh instance buffers via mesh.dispose()) */
  private disposeGroup(group: THREE.Group): void {
    const previous = this.predecessors.get(group);
    if (previous) {
      this.predecessors.delete(group);
      this.disposeGroup(previous);
    }
    if (casterChanged(group.userData.casterRing, !!group.parent, group.visible)) this.ring1Dirty = true;
    this.scene.remove(group);
    this.terrain.unregister(group);
    this.part2.onGroupDisposed(group);
    for (const child of group.children) {
      const mesh = child as THREE.Mesh;
      if ((mesh as THREE.BatchedMesh).isBatchedMesh) {
        (mesh as THREE.BatchedMesh).dispose();
      } else if ((mesh as THREE.InstancedMesh).isInstancedMesh) {
        (mesh as THREE.InstancedMesh).dispose();
      } else if (mesh.geometry) {
        mesh.geometry.dispose();
      }
    }
    group.clear();
  }
}
