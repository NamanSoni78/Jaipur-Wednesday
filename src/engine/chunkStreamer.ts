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
 * Budgets: 2 workers, <= 6 requests in flight, <= 1 chunk mesh-upload per
 * frame (done messages queue up and are drained by the engine loop).
 * Priority: distance to camera, look-direction cone (dot > 0.5 -> /1.5).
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
import type { Heightfield } from "./heightfield";
import { resolveUrl } from "./manifest";

/* ------------------------------ constants ------------------------------ */

const R1_MAX_M = 580;
const R2_MAX_M = 1250;
const R1_MIN_M = 290; // guarantees camera's own chunk (center <= 283 m) is always R1
/** adaptive upload thresholds (W13): 2 on fast frames w/ backlog, 0 on heavy frames */
const UPLOAD_BACKLOG_THRESHOLD = 6;
const FAST_FRAME_MS = 12;
const SLOW_FRAME_MS = 24;
const BUILD_SAMPLE_WINDOW = 64;
/** chunk-center distance past R3 before we tear a chunk down */
const DISPOSE_MARGIN_M = 150;
/** recompute the desired set when the camera moves this far or this long */
const RECOMPUTE_MOVE_M = 50;
const RECOMPUTE_INTERVAL_S = 0.4;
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

  private r1M!: number;
  private r2M!: number;
  private r3M!: number;
  private disposeM!: number;

  private readonly chunks = new Map<number, ChunkRec>();
  private readonly workers: Worker[] = [];
  private readonly inFlight = new Map<number, ChunkRec>(); // key -> rec
  private readonly uploadQueue: WorkerDone[] = [];
  private pendingList: ChunkRec[] = [];
  private readonly proto = buildPropPrototypes();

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
  ) {
    this.scene = scene;
    this.manifest = manifest;
    this.materials = materials;
    this.water = water;
    this.cb = cb;
    this.layers = { ...layers };
    this.gridN = manifest.gridN;
    this.chunkSizeM = manifest.chunkSizeM;
    this.halfSizeM = manifest.sizeM / 2;
    this.setRingRadii(renderDistanceM);

    // W13: scale worker pool with CPU threads: min(4, max(2, cores - 2))
    const hw =
      typeof navigator !== "undefined" && navigator.hardwareConcurrency
        ? navigator.hardwareConcurrency
        : 4;
    const workerCount = Math.min(4, Math.max(2, hw - 2));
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
  }

  /* ---------------------------- public API ---------------------------- */

  update(camPos: THREE.Vector3, camDir: THREE.Vector3, nowS: number): void {
    if (this.disposed) return;
    const moved =
      camPos.distanceToSquared(this.lastRecomputePos) > RECOMPUTE_MOVE_M * RECOMPUTE_MOVE_M;
    if (moved || nowS - this.lastRecomputeT > RECOMPUTE_INTERVAL_S) {
      this.lastRecomputePos.copy(camPos);
      this.lastRecomputeT = nowS;
      this.recompute(camPos, camDir);
    }
    this.dispatch();
  }

  /**
   * Adaptive frame-time-aware geometry upload drain (W13):
   * - lastFrameMs > 24 ms and queue <= 6 -> 0 uploads (avoid stacking a hitch)
   * - lastFrameMs < 12 ms and queue > 6  -> 2 uploads (drain backlog quickly)
   * - otherwise                          -> 1 upload (safety valve prevents starvation)
   * Stale/disposed queue entries are skipped without consuming upload budget.
   */
  processUploads(lastFrameMs = 16.6): number {
    const depth = this.uploadQueue.length;
    if (depth === 0) return 0;
    let budget = 1;
    if (lastFrameMs > SLOW_FRAME_MS && depth <= UPLOAD_BACKLOG_THRESHOLD) {
      budget = 0;
    } else if (lastFrameMs < FAST_FRAME_MS && depth > UPLOAD_BACKLOG_THRESHOLD) {
      budget = 2;
    }
    let uploaded = 0;
    while (uploaded < budget && this.uploadQueue.length > 0) {
      const data = this.uploadQueue.shift();
      if (!data) break;
      const rec = this.chunks.get(this.key(data.i, data.j));
      if (!rec || rec.status === "disposed") continue;
      const group = this.buildGroup(data);
      if (rec.group) this.disposeGroup(rec.group);
      rec.group = group;
      rec.builtRing = data.ring;
      if (group) this.scene.add(group);
      rec.status = "ready";
      if (data.ring === 1) this.ring1Dirty = true;
      uploaded++;
    }
    if (uploaded > 1) this.streamHitches++;
    return uploaded;
  }

  /** returns true once if any Ring-1 shadow-casting chunk changed since last check */
  consumeRing1Dirty(): boolean {
    if (!this.ring1Dirty) return false;
    this.ring1Dirty = false;
    return true;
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
    const r1 = Math.min(R1_MAX_M, Math.max(R1_MIN_M, Math.min(r3, rd * 0.6)));
    const r2 = Math.min(R2_MAX_M, Math.max(r1, Math.min(r3, rd * 0.85)));
    this.r1M = r1;
    this.r2M = r2;
    this.r3M = r3;
    this.disposeM = this.r3M + DISPOSE_MARGIN_M;
  }

  setRenderDistance(d: number): void {
    this.setRingRadii(d);
    this.lastRecomputeT = -1e9; // force recompute next update
  }

  setLayers(layers: LayerToggles): void {
    this.layers = { ...layers };
    for (const rec of this.chunks.values()) {
      if (rec.group) this.applyLayerVisibility(rec.group);
    }
  }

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
      uploadQueueDepth: this.uploadQueue.length,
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
    if (this.initialPending && this.initialPending.size > 0) {
      this.initialPending = null;
      this.fireInitialComplete();
    }
  }

  dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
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

  private recompute(camPos: THREE.Vector3, camDir: THREE.Vector3): void {
    const pending: ChunkRec[] = [];
    const chunk = this.chunkSizeM;
    const half = this.halfSizeM;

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
        if (desired === 0) {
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
            wantedRing: desired,
            pendingRing: 0,
            builtRing: 0,
            group: null,
            dist,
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
            rec.wantedRing = desired;
            rec.builtRing = 0;
            rec.group = null;
            pending.push(rec);
          } else if (desired < rec.builtRing) {
            // camera came closer: rebuild at higher detail, keep old group
            // visible until the new one lands (no holes)
            rec.status = "wanted";
            rec.wantedRing = desired;
            pending.push(rec);
          }
          // desired >= builtRing: current detail is good enough, never
          // downgrade a live chunk (avoids rebuild thrash at ring borders)
        } else if (rec.status === "wanted" || rec.status === "queued") {
          if (desired < rec.wantedRing) rec.wantedRing = desired;
          else if (desired > rec.wantedRing && rec.builtRing === 0) rec.wantedRing = desired;
          pending.push(rec);
        }
        // loading/building chunks keep their in-flight ring
      }
    }

    // priority: distance, with look-direction cone boost (dot > 0.5 -> /1.5)
    const lookBoost = (rec: ChunkRec): number => {
      const len = Math.max(1, rec.dist);
      const dot = ((rec.cx - camPos.x) / len) * camDir.x + ((rec.cz - camPos.z) / len) * camDir.z;
      return dot > 0.5 ? rec.dist / 1.5 : rec.dist;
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
    while (this.inFlight.size < this.maxInFlight && this.pendingList.length > 0) {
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
    this.noteInitialProgress(key);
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
    const group = new THREE.Group();
    group.name = `c${d.i}_${d.j}_r${d.ring}`;
    group.userData.chunk = true;

    const ground = this.makeMesh(d.ground, this.materials.ground, "ground", false, true);
    if (ground) group.add(ground);

    // buildings + roofs share the "buildings" layer toggle
    const buildings = this.makeMesh(
      d.buildings,
      this.materials.buildings,
      "buildings",
      castShadows,
      true,
    );
    if (buildings) group.add(buildings);
    const roofs = this.makeMesh(d.roofs, this.materials.roofs, "buildings", castShadows, true);
    if (roofs) {
      roofs.userData.layerKey = "roofs";
      group.add(roofs);
    }

    const roads = this.makeMesh(d.roads, this.materials.roads, "roads", false, true);
    if (roads) group.add(roads);

    if (d.water) {
      const waterGeo = this.toGeometry(d.water);
      if (waterGeo) {
        const waterMesh = new THREE.Mesh(waterGeo, this.water.material);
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

    const trunk = this.makeInstanced(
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
    const canopy = this.makeInstanced(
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

    const pole = this.makeInstanced(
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
    const bulb = this.makeInstanced(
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

    const tank = this.makeInstanced(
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

    const chhatri = this.makeInstanced(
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

    if (group.children.length === 0) return null;
    return group;
  }

  private applyLayerVisibility(group: THREE.Group): void {
    for (const child of group.children) {
      const layer = child.userData.layer as string | undefined;
      if (layer) child.visible = this.layerVisible(layer);
    }
  }

  /** geometry disposal — shared prototype geometries are never disposed here
   *  (only InstancedMesh instance buffers via mesh.dispose()) */
  private disposeGroup(group: THREE.Group): void {
    this.scene.remove(group);
    for (const child of group.children) {
      const mesh = child as THREE.Mesh;
      if ((mesh as THREE.InstancedMesh).isInstancedMesh) {
        (mesh as THREE.InstancedMesh).dispose();
      } else if (mesh.geometry) {
        mesh.geometry.dispose();
      }
    }
    group.clear();
  }
}
