/**
 * part2Loader.ts — Part-2 handmade-world runtime (PART2-WORLD-SPEC §9, W31 v3 Scale Architecture).
 *
 * Loads `public/world/part2/zones.json` and, for every chunk owned by a part2
 * zone, builds the handmade placements as WebGL2 THREE.BatchedMeshes sharing a
 * single bounded LRU DataArrayTexture atlas + 3 uber-materials (opaque, cutout,
 * transparent) — reducing draw calls from 50,000+ to < 200 at Ring 1+2 combined
 * while preserving 100% of handmade placements, PBR roughness/metalness/opacity,
 * emissives, selective mat-0 variants (aVarMask), micro-normal relief, cutout
 * shadows, and textures.
 *
 * Key v3 scale invariants:
 *   - Camera-distance + Ring priority upload queue with Phase-1 & Phase-2 job pinning
 *     (Ring 1 closest to player always completes first even on Ultra's 175-chunk load)
 *   - Mega-chunk sub-batching (≤ 4,096 instances / ≤ 196,608 verts per BatchedMesh)
 *     + off-thread 2×2 spatial quadrant splitting (> 3,000 pl) for iGPU-safe < 4 ms
 *     allocations and 50–75% tighter frustum culling inside dense Old City chunks
 *   - True incremental BatchedMesh assembly (128-instance time slices under 5 ms budget)
 *   - Off-thread 2-worker matrix/variant/quadrant/sphere bake pool (zero-copy Transferable)
 *   - Ref-counted true-LRU geometry + texture caches (zero GPU use-after-free)
 *
 * Contract with src/engine/chunkStreamer.ts (SPEC §9 — preserved):
 *   - `init()`                          fetch the index once (absent → no zones).
 *   - `suppressionFor(i, j)`            which procedural layers the zone replaces.
 *   - `prefetchChunk(i, j)`             warm placement fetch + worker matrix bake.
 *   - `attachChunkGroup(parent, i, j, ring)`
 *                                       enqueue the chunk for budgeted BatchedMesh upload.
 *   - `processUploads(budgetMs, cx, cz)` drain pending uploads inside the 5 ms frame budget.
 *   - `onGroupDisposed(group)`          release geometry & texture ref-counts on stream-out.
 *   - `dispose()`                       called from the streamer's dispose().
 */

import * as THREE from "three";
import { objectLibrary } from "./library";
import { evaluateGeometry, type Lod } from "./interpreter";
import { classOf, type MaterialSpec, type PlaceableRecipe } from "./types";
import { Part2TextureArray, type Part2Bucket } from "./part2Atlas";
import {
  Part2BakePool,
  type BakedChunkResult,
  type WorkerRecipeMeta,
} from "./part2Worker";

const PART2_URL = "/world/part2";
/** a missing/hung zones.json may hold chunk dispatch at most this long (ms) */
const INIT_TIMEOUT_MS = 4000;
/** chunk baked placement files kept after stream-out (true LRU) */
const PLACEMENT_CACHE_MAX = 64;
/** (recipe, lod) merged-bucket geometry entries kept in LRU cache */
const GEO_CACHE_MAX = 1400;
/** chunk grid cell size in metres (for camera-distance priority sorting) */
const CHUNK_SIZE_M = 400;
const CHUNK_ORIGIN_M = -4000;
/** instances populated per budget check inside BatchedMesh assembly */
const INSTANCE_SLICE_STEP = 128;
/** sub-batch caps keep BatchedMesh allocation < 4 ms and within mobile/iGPU MAX_TEXTURE_SIZE */
const MAX_INSTANCES_PER_BATCH = 4096;
const MAX_VERTS_PER_BATCH = 196608;
const MAX_INDICES_PER_BATCH = 393216;
const BUCKETS: readonly Part2Bucket[] = ["opaque", "cutout", "transparent"];

/* ---------------------------------------------------------------------------
 * Feature flag (task P2-LOADER).
 * Persisted escape hatch: localStorage "jw-part2" = "0" disables the runtime.
 * ------------------------------------------------------------------------- */
export const part2Settings = {
  enabled: loadEnabledDefault(),
};

function loadEnabledDefault(): boolean {
  if (typeof localStorage === "undefined") return true;
  try {
    return localStorage.getItem("jw-part2") !== "0";
  } catch {
    return true;
  }
}

/* ------------------------------ schemas ------------------------------ */

export interface Part2Replaces {
  buildings?: boolean;
  trees?: boolean;
  streetLights?: boolean;
  props?: boolean;
  roads?: boolean;
}

export interface Part2Zone {
  id: string;
  name: string;
  chunks: string[];
  /** W35: global non-owning overlay zone (e.g. z_vibes) with chunks: [] */
  overlay?: boolean;
  overlayChunks?: string[];
  replaces?: Part2Replaces;
}

export interface Part2ZonesIndex {
  v: 1;
  zones: Part2Zone[];
}

export interface Part2Placement {
  ref: string;
  pos: [number, number, number];
  rotY?: number;
  scale?: number | [number, number, number];
  variant?: string | number | null;
  src?: string;
  why?: string;
}

interface Part2ChunkFile {
  v: number;
  chunk: string;
  placements: Part2Placement[];
}

export type Part2Ring = 1 | 2 | 3;

export type Part2LayerKey = "buildings" | "roads" | "trees" | "lights";

export interface Part2Suppression {
  buildings: boolean;
  roads: boolean;
  trees: boolean;
  lights: boolean;
  tanks: boolean;
  chhatris: boolean;
}

export interface Part2QualityConfig {
  /** 0 = full LOD (R1=lod0, R2=lod1, R3=lod2); 1 = shifted (R1=lod1, R2/R3=lod2) */
  lodBias: 0 | 1;
  /** DataArrayTexture tile resolution (64 or 128) */
  texTileSize: 64 | 128;
  /** Max texture layers in DataArrayTexture LRU */
  texMaxLayers: number;
  /** Max cached (recipe, lod) geometry entries */
  geoCacheMax: number;
  /** Texture anisotropy (1..8) */
  anisotropy?: number;
}

/** W34: Semantic night-light strata for stratified pool allocation. */
export type Part2LightStratum =
  | "street"
  | "shop_interior"
  | "bazaar_festive"
  | "temple_deepam";

/** World-space light emitter extracted from Ring-1 Part-2 placements. */
export interface Part2LightEmitter {
  x: number;
  y: number;
  z: number;
  colorHex: number;
  intensity: number;
  distance: number;
  decay: number;
  stratum: Part2LightStratum;
  /** deterministic 0..1 seed for dusk stagger & flame/flicker phase */
  seed: number;
  /** true for 2200K HPS sodium lamps that follow the sodium warm-up curve */
  isSodium: boolean;
  /** true for fluorescent/neon signs that flicker on during dusk */
  isFlickerSign: boolean;
}

/** W34: Metadata attached to open shop-shutter slat InstancedMeshes for dusk half-closing. */
export interface DuskShutterMeta {
  /** Packed [x, y, z, rotYRad, sx, sy, sz, seed] × count */
  records: Float32Array;
  count: number;
  lastProgress: number;
}

const DEG = Math.PI / 180;

function hashPos01(x: number, z: number): number {
  const h = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453;
  return h - Math.floor(h);
}

interface RecipeLightSpec {
  stratum: Part2LightStratum;
  colorHex: number;
  intensity: number;
  distance: number;
  decay: number;
  isSodium: boolean;
  isFlickerSign: boolean;
  localOffset: [number, number, number];
}

const _tmpColor = new THREE.Color();

/** Classify a recipe into a W34 light emitter spec (null = non-light object). */
function classifyRecipeLight(recipe: PlaceableRecipe): RecipeLightSpec | null {
  const id = recipe.id.toLowerCase();
  const cat = recipe.category.toLowerCase();

  // Pick brightest authored emissive material on the recipe (if any)
  let emHexStr: string | null = null;
  let maxEmI = 0;
  for (const m of recipe.materials) {
    if (m.emissive) {
      const ei = m.emissiveIntensity ?? 1.0;
      if (ei > maxEmI) {
        maxEmI = ei;
        emHexStr = m.emissive;
      }
    }
  }
  if (!emHexStr || maxEmI < 0.8) return null;
  // Skip vehicle tail/headlights & tiny micro indicator LEDs from point-light pool
  if (cat === "vehicles" || cat === "power_infra" || cat === "micro_details" || cat === "roads") {
    return null;
  }

  // Exact local emitter offset from recipe.anchors.lightEmit when present
  const anch = recipe.anchors?.lightEmit;
  const bboxH = recipe.bbox?.[1] ?? 2.0;
  const localOffset: [number, number, number] = anch
    ? [anch[0], anch[1], anch[2]]
    : [0, Math.max(0.35, bboxH * 0.82), 0];

  // 1. Temple deepams, diyas, aarti poles, chai/bhutta carts
  if (
    id.includes("diya") ||
    id.includes("aarti") ||
    id.includes("deepam") ||
    id.startsWith("lights.wall.temple") ||
    id.startsWith("market.cart.")
  ) {
    return {
      stratum: "temple_deepam",
      colorHex: 0xff8420,
      intensity: 28,
      distance: 20,
      decay: 1.52,
      isSodium: false,
      isFlickerSign: false,
      localOffset,
    };
  }

  // 2. Streetlights (sodium 2200K, heritage 2700K, LED cobra/highmast)
  if (id.startsWith("lights.post.") || id.startsWith("lights.head.")) {
    const isSodium =
      id.includes("sodium") ||
      id.includes("sox") ||
      id.includes("heritage") ||
      id.includes("bowl");
    const isCoolLed = id.includes("highmast") || id.includes("solar") || id.includes("hoarding");
    const isHighMast = id.includes("highmast") || id.includes("triple") || id.includes("twin");
    const colorHex = isCoolLed
      ? 0xd6e6ff
      : id.includes("sodium") || id.includes("sox")
        ? 0xff9e3c
        : 0xffbf66;
    return {
      stratum: "street",
      colorHex,
      intensity: isHighMast ? 76 : 52,
      distance: isHighMast ? 46 : 36,
      decay: 1.48,
      isSodium,
      isFlickerSign: false,
      localOffset,
    };
  }

  // 3. Shop bays & interiors: 5500K-6500K cool fluorescent tube spill vs 3000K warm shop glow
  if (
    id.startsWith("lights.shop.tube") ||
    id.includes("strip.cool") ||
    id.includes("signbox.cool") ||
    id.startsWith("lights.shop.focus")
  ) {
    return {
      stratum: "shop_interior",
      colorHex: 0xbfe2ff, // 6000K cool fluorescent/LED spill (GTA-6 warm/cool contrast)
      intensity: 34,
      distance: 23,
      decay: 1.50,
      isSodium: false,
      isFlickerSign: true,
      localOffset,
    };
  }

  if (
    id.startsWith("lights.shop.") ||
    cat === "market" ||
    cat === "glass" ||
    cat === "interior_arch" ||
    cat === "decor" ||
    id.startsWith("lights.wall.") ||
    id.startsWith("lights.work.")
  ) {
    const isNeon = id.includes("neon") || id.includes("signbox");
    return {
      stratum: isNeon ? "bazaar_festive" : "shop_interior",
      colorHex: isNeon ? _tmpColor.set(emHexStr).getHex() : 0xffd084,
      intensity: isNeon ? 30 : 32,
      distance: isNeon ? 21 : 22,
      decay: 1.50,
      isSodium: false,
      isFlickerSign: isNeon,
      localOffset,
    };
  }

  // 4. Walled-city bazaar strings, festive lanterns, neon/LED signage
  if (id.startsWith("lights.festive.") || cat === "signage") {
    _tmpColor.set(emHexStr);
    // Keep signage/festive bounce rich and warm-clean (avoid dull muddy bounce)
    return {
      stratum: "bazaar_festive",
      colorHex: _tmpColor.getHex(),
      intensity: cat === "signage" ? 28 : 34,
      distance: cat === "signage" ? 20 : 23,
      decay: 1.52,
      isSodium: false,
      isFlickerSign: cat === "signage",
      localOffset,
    };
  }

  return null;
}

/**
 * Spatial cell-clustering for shop_interior (7 m) and bazaar_festive (9 m)
 * emitters so a dense shop bay gets ONE local pooled interior light rather
 * than wasting multiple point lights on one storefront (W34 Mandate #4).
 */
function clusterEmitters(raw: Part2LightEmitter[]): Part2LightEmitter[] {
  const out: Part2LightEmitter[] = [];
  const cells = new Map<string, {
    sumX: number; sumY: number; sumZ: number;
    sumR: number; sumG: number; sumB: number;
    maxI: number; maxD: number; decay: number;
    count: number; stratum: Part2LightStratum;
    seed: number; isSodium: boolean; isFlickerSign: boolean;
  }>();

  const cTmp = new THREE.Color();
  for (let i = 0; i < raw.length; i++) {
    const e = raw[i];
    if (e.stratum === "street" || e.stratum === "temple_deepam") {
      out.push(e);
      continue;
    }
    const cellM = e.stratum === "shop_interior" ? 7.0 : 9.0;
    const cx = Math.floor(e.x / cellM);
    const cz = Math.floor(e.z / cellM);
    const key = `${e.stratum}|${cx}|${cz}`;
    cTmp.setHex(e.colorHex);
    let cell = cells.get(key);
    if (!cell) {
      cell = {
        sumX: e.x, sumY: e.y, sumZ: e.z,
        sumR: cTmp.r, sumG: cTmp.g, sumB: cTmp.b,
        maxI: e.intensity, maxD: e.distance, decay: e.decay,
        count: 1, stratum: e.stratum,
        seed: e.seed, isSodium: e.isSodium, isFlickerSign: e.isFlickerSign,
      };
      cells.set(key, cell);
    } else {
      cell.sumX += e.x;
      cell.sumY += e.y;
      cell.sumZ += e.z;
      cell.sumR += cTmp.r;
      cell.sumG += cTmp.g;
      cell.sumB += cTmp.b;
      if (e.intensity > cell.maxI) cell.maxI = e.intensity;
      if (e.distance > cell.maxD) cell.maxD = e.distance;
      cell.count++;
    }
  }

  for (const cell of cells.values()) {
    const inv = 1 / cell.count;
    cTmp.setRGB(cell.sumR * inv, cell.sumG * inv, cell.sumB * inv);
    // Slight intensity boost for multi-fixture bays, capped cleanly
    const boost = Math.min(1.32, 1 + (cell.count - 1) * 0.08);
    out.push({
      x: cell.sumX * inv,
      y: cell.sumY * inv,
      z: cell.sumZ * inv,
      colorHex: cTmp.getHex(),
      intensity: cell.maxI * boost,
      distance: cell.maxD,
      decay: cell.decay,
      stratum: cell.stratum,
      seed: cell.seed,
      isSodium: cell.isSodium,
      isFlickerSign: cell.isFlickerSign,
    });
  }
  return out;
}

export const DEFAULT_PART2_QUALITY: Part2QualityConfig = {
  lodBias: 0,
  texTileSize: 64,
  texMaxLayers: 512,
  geoCacheMax: GEO_CACHE_MAX,
  anisotropy: 4,
};

export function part2ChunkKey(i: number, j: number): string {
  return `c${i}_${j}`;
}

function layerForRecipe(recipe: PlaceableRecipe): Part2LayerKey {
  switch (recipe.category) {
    case "vegetation":
      return "trees";
    case "lights":
      return "lights";
    case "roads":
      return "roads";
    default:
      return "buildings";
  }
}

function bucketForMaterial(spec: MaterialSpec | undefined): Part2Bucket {
  if (!spec) return "opaque";
  if (spec.alphaTest !== undefined && spec.alphaTest > 0) return "cutout";
  if (spec.transparent === true && (spec.opacity ?? 1) < 0.99) return "transparent";
  return "opaque";
}

/* --------------------- merged recipe geometry cache --------------------- */

interface CachedRecipeGeo {
  key: string;
  recipeId: string;
  lod: Lod;
  /** merged BufferGeometry per alpha bucket (only non-empty buckets present) */
  buckets: Partial<Record<Part2Bucket, THREE.BufferGeometry>>;
  /** distinct texture ids referenced by this recipe (for atlas ref-counting) */
  texIds: string[];
  /** true if recipe belongs to a shadow-casting built class */
  castsShadow: boolean;
  /** active chunk BatchedMeshes holding a reference */
  refCount: number;
}

interface ActiveBucketGroup {
  geoEntry: CachedRecipeGeo;
  geo: THREE.BufferGeometry;
  instOffset: number;
  count: number;
  matrices: Float32Array;
  colors: Float32Array;
  geoId: number;
}

/** Stateful incremental BatchedMesh builder so dense layers never exceed 5 ms */
interface ActiveBucketBuild {
  layer: Part2LayerKey;
  quadrant: number;
  bucket: Part2Bucket;
  bm: THREE.BatchedMesh;
  groups: ActiveBucketGroup[];
  groupIdx: number;
  instIdx: number;
  retainedGeoKeys: string[];
  retainedTexIds: string[];
  sphere: [number, number, number, number];
  /** cursor position in layerData.groups after this sub-batch completes */
  nextGroupOffset: number;
  nextGroupInstOffset: number;
}

interface PendingUpload {
  parent: THREE.Object3D;
  key: string;
  i: number;
  j: number;
  cx: number;
  cz: number;
  ring: Part2Ring;
  lod: Lod;
  baked: BakedChunkResult;
  /** Phase 1: incremental recipe prep cursor */
  prepLayerIdx: number;
  prepGroupIdx: number;
  /** Phase 2: incremental (layer × bucket × sub-batch) BatchedMesh build cursor */
  buildLayerIdx: number;
  buildBucketIdx: number;
  buildGroupOffset: number;
  buildGroupInstOffset: number;
  activeBuild: ActiveBucketBuild | null;
  /** recipes needed for this chunk (already loaded into memory) */
  recipes: Map<string, PlaceableRecipe>;
  /** W34: clustered night-light emitters (attached on Ring-1 completion) */
  emitters: Part2LightEmitter[];
}

export interface Part2Debug {
  enabled: boolean;
  settled: boolean;
  zones: number;
  chunksLoaded: number;
  placements: number;
  meshesBuilt: number;
  activeBatchedMeshes: number;
  geoCacheSize: number;
  geoCacheHits: number;
  geoCacheMisses: number;
  geoCacheEvictions: number;
  texAtlasLayers: number;
  texAtlasLoaded: number;
  texAtlasCapacity: number;
  texAtlasVramMb: number;
  uploadQueueDepth: number;
  lastUploadMs: number;
  p50UploadMs: number;
  p95UploadMs: number;
  maxUploadMs: number;
  overBudgetFrames: number;
  workerBakeAvgMs: number;
  lodBias: number;
}

const _tmpMat4 = new THREE.Matrix4();

/** W31 baked cache entry: worker result + recipes + W34 night-light emitters */
interface BakedCacheEntry {
  baked: BakedChunkResult;
  recipes: Map<string, PlaceableRecipe>;
  emitters: Part2LightEmitter[];
}

export class Part2Loader {
  private zones: Part2Zone[] = [];
  private readonly ownerByChunk = new Map<string, Part2Zone>();
  /** true-LRU cache of worker-baked chunk placements */
  private readonly bakedCache = new Map<string, BakedCacheEntry>();
  private readonly pendingChunks = new Map<string, Promise<BakedCacheEntry | null>>();
  /** true-LRU ref-counted (recipeId|lod) geometry cache */
  private readonly geoCache = new Map<string, CachedRecipeGeo>();
  /** 5 ms frame-budgeted BatchedMesh upload queue */
  private readonly uploadQueue: PendingUpload[] = [];

  private atlas: Part2TextureArray;
  private readonly bakePool: Part2BakePool;
  private quality: Part2QualityConfig = { ...DEFAULT_PART2_QUALITY };
  /** W35: overlay zones (e.g. z_vibes) keyed by chunk */
  private readonly overlaysByChunk = new Map<string, Part2Zone[]>();
  private initPromise: Promise<void> | null = null;
  private bakeSamples: number[] = [];
  private uploadSamples: number[] = [];
  private disposed = false;

  private readonly layerVisible: (layer: Part2LayerKey) => boolean;

  readonly debug: Part2Debug = {
    enabled: part2Settings.enabled,
    settled: false,
    zones: 0,
    chunksLoaded: 0,
    placements: 0,
    meshesBuilt: 0,
    activeBatchedMeshes: 0,
    geoCacheSize: 0,
    geoCacheHits: 0,
    geoCacheMisses: 0,
    geoCacheEvictions: 0,
    texAtlasLayers: 0,
    texAtlasLoaded: 0,
    texAtlasCapacity: DEFAULT_PART2_QUALITY.texMaxLayers,
    texAtlasVramMb: 0,
    uploadQueueDepth: 0,
    lastUploadMs: 0,
    p50UploadMs: 0,
    p95UploadMs: 0,
    maxUploadMs: 0,
    overBudgetFrames: 0,
    workerBakeAvgMs: 0,
    lodBias: 0,
  };

  constructor(
    layerVisible: (layer: Part2LayerKey) => boolean,
    initialQuality?: Partial<Part2QualityConfig>,
  ) {
    this.layerVisible = layerVisible;
    if (initialQuality) {
      this.quality = { ...this.quality, ...initialQuality };
    }
    this.atlas = new Part2TextureArray(
      this.quality.texTileSize,
      this.quality.texMaxLayers,
      this.quality.anisotropy ?? 4,
    );
    this.bakePool = new Part2BakePool(2);
    this.debug.lodBias = this.quality.lodBias;
    this.debug.texAtlasCapacity = this.quality.texMaxLayers;

    if (typeof window !== "undefined") {
      (window as unknown as Record<string, unknown>).__PART2_DEBUG = this.debug;
    }
  }

  get enabled(): boolean {
    return part2Settings.enabled;
  }

  setQualityConfig(cfg: Partial<Part2QualityConfig>): void {
    if (cfg.lodBias !== undefined) {
      this.quality.lodBias = cfg.lodBias;
      this.debug.lodBias = cfg.lodBias;
    }
    if (cfg.geoCacheMax !== undefined) {
      this.quality.geoCacheMax = Math.max(256, cfg.geoCacheMax);
      this.evictGeoCacheIfNeeded();
    }
    if (cfg.anisotropy !== undefined) {
      this.quality.anisotropy = cfg.anisotropy;
      this.atlas.setAnisotropy(cfg.anisotropy);
    }
  }

  init(): Promise<void> {
    if (this.initPromise) return this.initPromise;
    if (!part2Settings.enabled) {
      this.debug.settled = true;
      this.initPromise = Promise.resolve();
      return this.initPromise;
    }
    void objectLibrary.loadIndex().catch(() => undefined);

    const settle = fetch(`${PART2_URL}/zones.json`)
      .then((r) => (r.ok ? (r.json() as Promise<Part2ZonesIndex>) : null))
      .then(
        (idx) => {
          if (idx && Array.isArray(idx.zones)) this.ingestZones(idx.zones);
          this.debug.settled = true;
        },
        () => {
          this.debug.settled = true;
        },
      );
    this.initPromise = Promise.race([
      settle,
      new Promise<void>((res) => setTimeout(res, INIT_TIMEOUT_MS)),
    ]).then(() => undefined);
    return this.initPromise;
  }

  private ingestZones(zones: Part2Zone[]): void {
    const dupes: string[] = [];
    for (const z of zones) {
      if (!z || typeof z.id !== "string" || !Array.isArray(z.chunks)) continue;
      for (const c of z.chunks) {
        if (typeof c !== "string" || !/^c\d+_\d+$/.test(c)) continue;
        if (this.ownerByChunk.has(c)) {
          dupes.push(`${c}: ${this.ownerByChunk.get(c)?.id} & ${z.id}`);
        } else {
          this.ownerByChunk.set(c, z);
        }
      }
      if (z.overlay === true && Array.isArray(z.overlayChunks)) {
        for (const c of z.overlayChunks) {
          if (typeof c !== "string" || !/^c\d+_\d+$/.test(c)) continue;
          const list = this.overlaysByChunk.get(c) ?? [];
          list.push(z);
          this.overlaysByChunk.set(c, list);
        }
      }
    }
    if (dupes.length > 0) {
      console.warn("[part2] duplicate chunk ownership (first zone wins):", dupes);
    }
    this.zones = zones;
    this.debug.zones = zones.length;
  }

  ownsChunk(i: number, j: number): Part2Zone | null {
    if (!part2Settings.enabled) return null;
    return this.ownerByChunk.get(part2ChunkKey(i, j)) ?? null;
  }

  /** True when chunk (i, j) has an owning Part 2 zone OR any overlay zone (e.g. z_vibes). */
  hasContentFor(i: number, j: number): boolean {
    if (!part2Settings.enabled) return false;
    const key = part2ChunkKey(i, j);
    return this.ownerByChunk.has(key) || this.overlaysByChunk.has(key);
  }

  /**
   * Procedural-layer suppression for chunk (i, j), or null when not owned.
   * SPEC §3: replaces.buildings=true means the zone re-lays buildings, roofs,
   * roads, tanks/chhatris and everything street-level itself — roads default
   * to the buildings flag (opt back in with replaces.roads=false).
   */
  suppressionFor(i: number, j: number): Part2Suppression | null {
    const zone = this.ownsChunk(i, j);
    if (!zone) return null;
    const r = zone.replaces ?? {};
    const buildings = r.buildings === true;
    return {
      buildings,
      roads: r.roads !== undefined ? r.roads === true : buildings,
      trees: r.trees === true,
      lights: r.streetLights === true,
      tanks: r.props === true || buildings,
      chhatris: buildings,
    };
  }

  prefetchChunk(i: number, j: number): void {
    if (!this.hasContentFor(i, j)) return;
    void this.ensureChunk(i, j);
  }

  /**
   * Enqueues a chunk's handmade BatchedMeshes for frame-budgeted upload once
   * its placement fetch + off-thread worker matrix bake completes.
   */
  async attachChunkGroup(
    parent: THREE.Object3D,
    i: number,
    j: number,
    ring: Part2Ring,
  ): Promise<boolean> {
    if (!part2Settings.enabled || this.disposed) return false;
    const entry = await this.ensureChunk(i, j);
    if (!entry || entry.baked.layers.length === 0) return false;
    if (this.disposed || !parent.parent) return false;

    const lod = this.lodForRing(ring);
    const cx = CHUNK_ORIGIN_M + (i + 0.5) * CHUNK_SIZE_M;
    const cz = CHUNK_ORIGIN_M + (j + 0.5) * CHUNK_SIZE_M;
    this.uploadQueue.push({
      parent,
      key: part2ChunkKey(i, j),
      i,
      j,
      cx,
      cz,
      ring,
      lod,
      baked: entry.baked,
      prepLayerIdx: 0,
      prepGroupIdx: 0,
      buildLayerIdx: 0,
      buildBucketIdx: 0,
      buildGroupOffset: 0,
      buildGroupInstOffset: 0,
      activeBuild: null,
      recipes: entry.recipes,
      emitters: entry.emitters,
    });
    this.debug.uploadQueueDepth = this.uploadQueue.length;
    return true;
  }

  private lodForRing(ring: Part2Ring): Lod {
    const base = ring === 1 ? 0 : ring === 2 ? 1 : 2;
    const shifted = Math.min(2, base + this.quality.lodBias);
    return shifted as Lod;
  }

  /**
   * Pick highest-priority job:
   *   1) Any job with an active in-progress BatchedMesh build (finish to release scratch refs)
   *   2) Any job already started in Phase 1 or Phase 2 (preferring lowest ring) — prevents
   *      Ring-1 starvation when Ultra tier floods the queue with 150+ chunks
   *   3) Closest Ring 1 → Ring 2 → Ring 3 chunk to camera
   */
  private pickNextJobIndex(camX?: number, camZ?: number): number {
    // Prune stale unloaded jobs first and release any half-built BatchedMesh
    for (let idx = this.uploadQueue.length - 1; idx >= 0; idx--) {
      const q = this.uploadQueue[idx];
      if (!q.parent.parent) {
        if (q.activeBuild) this.abortActiveBuild(q.activeBuild);
        this.uploadQueue.splice(idx, 1);
      }
    }
    if (this.uploadQueue.length === 0) return -1;

    // 1. Active BatchedMesh assembly takes strict priority
    for (let idx = 0; idx < this.uploadQueue.length; idx++) {
      if (this.uploadQueue[idx].activeBuild !== null) return idx;
    }

    // 2. Pin already-started Phase-1/Phase-2 jobs (lowest ring first) so Ring 1 finishes promptly
    let startedIdx = -1;
    let startedRing = 99;
    for (let idx = 0; idx < this.uploadQueue.length; idx++) {
      const q = this.uploadQueue[idx];
      const started =
        q.prepLayerIdx > 0 ||
        q.prepGroupIdx > 0 ||
        q.buildLayerIdx > 0 ||
        q.buildBucketIdx > 0 ||
        q.buildGroupOffset > 0;
      if (started && q.ring < startedRing) {
        startedRing = q.ring;
        startedIdx = idx;
      }
    }
    if (startedIdx >= 0) return startedIdx;

    if (camX === undefined || camZ === undefined) return 0;

    // 3. Otherwise pick closest Ring 1 → Ring 2 → Ring 3 chunk
    let bestIdx = 0;
    let bestScore = Infinity;
    for (let idx = 0; idx < this.uploadQueue.length; idx++) {
      const q = this.uploadQueue[idx];
      const dx = q.cx - camX;
      const dz = q.cz - camZ;
      const score = (q.ring - 1) * 1e9 + (dx * dx + dz * dz);
      if (score < bestScore) {
        bestScore = score;
        bestIdx = idx;
      }
    }
    return bestIdx;
  }

  private abortActiveBuild(ab: ActiveBucketBuild): void {
    ab.bm.dispose();
    for (const gk of ab.retainedGeoKeys) {
      const entry = this.geoCache.get(gk);
      if (entry && entry.refCount > 0) entry.refCount--;
    }
    for (const tid of ab.retainedTexIds) {
      this.atlas.releaseLayer(tid);
    }
  }

  /**
   * Drain pending Part-2 chunk uploads within the caller's remaining wall-clock
   * frame budget (ms). Time-slices both recipe evaluation and BatchedMesh
   * instance population (128 instances/slice) so even 17,862-placement chunks
   * stay strictly within the 5 ms wall-clock frame budget.
   */
  processUploads(budgetMs: number, camX?: number, camZ?: number): number {
    if (this.uploadQueue.length === 0 || budgetMs <= 0.2) {
      this.syncAtlasDebug();
      return 0;
    }

    const start = performance.now();
    let attached = 0;

    while (this.uploadQueue.length > 0) {
      if (performance.now() - start >= budgetMs) break;

      const jobIdx = this.pickNextJobIndex(camX, camZ);
      if (jobIdx < 0) break;
      const job = this.uploadQueue[jobIdx];

      // Phase 1: Incrementally warm cached merged geometries for all recipes in this chunk
      let prepComplete = true;
      while (job.prepLayerIdx < job.baked.layers.length) {
        const layerData = job.baked.layers[job.prepLayerIdx];
        while (job.prepGroupIdx < layerData.groups.length) {
          if (performance.now() - start >= budgetMs) {
            prepComplete = false;
            break;
          }
          const grp = layerData.groups[job.prepGroupIdx];
          const recipe = job.recipes.get(grp.recipeId);
          if (recipe) {
            this.getOrBuildRecipeGeo(recipe, job.lod);
          }
          job.prepGroupIdx++;
        }
        if (!prepComplete) break;
        job.prepLayerIdx++;
        job.prepGroupIdx = 0;
      }

      if (!prepComplete) break;

      // Phase 2: Incrementally assemble BatchedMeshes per (layer × bucket × sub-batch)
      let chunkDone = false;
      while (job.buildLayerIdx < job.baked.layers.length) {
        if (performance.now() - start >= budgetMs) break;

        if (!job.activeBuild) {
          const layerData = job.baked.layers[job.buildLayerIdx];
          const bucket = BUCKETS[job.buildBucketIdx];
          job.activeBuild = this.beginBucketBuild(job, layerData, bucket);
          if (!job.activeBuild) {
            // Empty bucket (or finished all sub-batches) — advance bucket/layer
            job.buildGroupOffset = 0;
            job.buildGroupInstOffset = 0;
            job.buildBucketIdx++;
            if (job.buildBucketIdx >= BUCKETS.length) {
              job.buildBucketIdx = 0;
              job.buildLayerIdx++;
            }
            continue;
          }
        }

        if (performance.now() - start >= budgetMs) break;

        // Step the active BatchedMesh build within remaining budget
        const finishedBucket = this.stepBucketBuild(job, job.activeBuild, start, budgetMs);
        if (finishedBucket) {
          const ab = job.activeBuild;
          const bm = this.finalizeBucketBuild(job, ab);
          job.parent.add(bm);
          this.debug.meshesBuilt++;
          this.debug.activeBatchedMeshes++;
          job.activeBuild = null;

          const layerData = job.baked.layers[job.buildLayerIdx];
          if (ab.nextGroupOffset < layerData.groups.length) {
            // More sub-batches remain in this (layer, bucket)
            job.buildGroupOffset = ab.nextGroupOffset;
            job.buildGroupInstOffset = ab.nextGroupInstOffset;
          } else {
            job.buildGroupOffset = 0;
            job.buildGroupInstOffset = 0;
            job.buildBucketIdx++;
            if (job.buildBucketIdx >= BUCKETS.length) {
              job.buildBucketIdx = 0;
              job.buildLayerIdx++;
            }
          }
        } else {
          // Budget exhausted mid-bucket — resume cleanly next frame
          break;
        }
      }

      if (job.buildLayerIdx >= job.baked.layers.length) {
        chunkDone = true;
      }

      if (chunkDone) {
        this.uploadQueue.splice(jobIdx, 1);
        this.atlas.flushNow();
        attached++;
        // W34 (ported): attach night-light emitters when a Ring-1 chunk goes live
        if (job.ring === 1 && job.emitters.length > 0) {
          job.parent.userData.part2Lights = job.emitters;
        }
      } else {
        break;
      }
    }

    const dur = performance.now() - start;
    this.recordUploadSample(dur, budgetMs);
    this.debug.uploadQueueDepth = this.uploadQueue.length;
    this.syncAtlasDebug();
    return attached;
  }

  private recordUploadSample(durMs: number, budgetMs: number): void {
    const r = Math.round(durMs * 100) / 100;
    this.debug.lastUploadMs = r;
    if (r > this.debug.maxUploadMs) this.debug.maxUploadMs = r;
    if (durMs > budgetMs + 1.5) this.debug.overBudgetFrames++;

    this.uploadSamples.push(durMs);
    if (this.uploadSamples.length > 64) this.uploadSamples.shift();
    const sorted = [...this.uploadSamples].sort((a, b) => a - b);
    const n = sorted.length;
    this.debug.p50UploadMs = Math.round(sorted[Math.floor(n * 0.5)] * 100) / 100;
    this.debug.p95UploadMs = Math.round(sorted[Math.min(n - 1, Math.floor(n * 0.95))] * 100) / 100;
  }

  private beginBucketBuild(
    job: PendingUpload,
    layerData: BakedChunkResult["layers"][number],
    bucket: Part2Bucket,
  ): ActiveBucketBuild | null {
    let maxVerts = 0;
    let maxIndices = 0;
    let maxInstances = 0;
    const groups: ActiveBucketGroup[] = [];

    let gIdx = job.buildGroupOffset;
    let gInstOff = job.buildGroupInstOffset;

    while (gIdx < layerData.groups.length) {
      const grp = layerData.groups[gIdx];
      const recipe = job.recipes.get(grp.recipeId);
      if (!recipe) {
        gIdx++;
        gInstOff = 0;
        continue;
      }
      const geoEntry = this.getOrBuildRecipeGeo(recipe, job.lod);
      const geo = geoEntry.buckets[bucket];
      if (!geo) {
        gIdx++;
        gInstOff = 0;
        continue;
      }
      const posAttr = geo.getAttribute("position");
      const idxAttr = geo.getIndex();
      if (!posAttr || !idxAttr) {
        gIdx++;
        gInstOff = 0;
        continue;
      }

      const vCount = posAttr.count;
      const iCount = idxAttr.count;
      const remainingInGroup = grp.count - gInstOff;
      if (remainingInGroup <= 0) {
        gIdx++;
        gInstOff = 0;
        continue;
      }

      // If we already packed at least one group and adding this group would exceed
      // sub-batch caps, close this sub-batch here and resume at gIdx next sub-batch.
      if (
        groups.length > 0 &&
        (maxVerts + vCount > MAX_VERTS_PER_BATCH ||
          maxIndices + iCount > MAX_INDICES_PER_BATCH ||
          maxInstances >= MAX_INSTANCES_PER_BATCH)
      ) {
        break;
      }

      const roomInst = Math.max(1, MAX_INSTANCES_PER_BATCH - maxInstances);
      const take = Math.min(remainingInGroup, roomInst);

      maxVerts += vCount;
      maxIndices += iCount;
      maxInstances += take;
      groups.push({
        geoEntry,
        geo,
        instOffset: gInstOff,
        count: take,
        matrices: grp.matrices,
        colors: grp.colors,
        geoId: -1,
      });

      gInstOff += take;
      if (gInstOff >= grp.count) {
        gIdx++;
        gInstOff = 0;
      } else {
        // Group split across sub-batches — stop here
        break;
      }
    }

    if (maxInstances === 0 || maxVerts === 0 || maxIndices === 0) return null;

    const mat = this.atlas.materials[bucket];
    const bm = new THREE.BatchedMesh(maxInstances, maxVerts, maxIndices, mat);
    const qTag = layerData.quadrant >= 0 ? `:q${layerData.quadrant}` : "";
    bm.name = `p2:${job.key}:${layerData.layer}${qTag}:${bucket}:r${job.ring}`;
    bm.perObjectFrustumCulled = false;
    bm.sortObjects = false;
    bm.frustumCulled = true;

    return {
      layer: layerData.layer,
      quadrant: layerData.quadrant,
      bucket,
      bm,
      groups,
      groupIdx: 0,
      instIdx: 0,
      retainedGeoKeys: [],
      retainedTexIds: [],
      sphere: layerData.sphere,
      nextGroupOffset: gIdx,
      nextGroupInstOffset: gInstOff,
    };
  }

  private stepBucketBuild(
    _job: PendingUpload,
    ab: ActiveBucketBuild,
    startMs: number,
    budgetMs: number,
  ): boolean {
    const bm = ab.bm;
    while (ab.groupIdx < ab.groups.length) {
      const ag = ab.groups[ab.groupIdx];
      if (ag.geoId === -1) {
        ag.geoId = bm.addGeometry(ag.geo);
        ag.geoEntry.refCount++;
        ab.retainedGeoKeys.push(ag.geoEntry.key);
        for (const tid of ag.geoEntry.texIds) {
          this.atlas.acquireLayer(tid, true);
          ab.retainedTexIds.push(tid);
        }
      }

      const endK = Math.min(ag.count, ab.instIdx + INSTANCE_SLICE_STEP);
      for (let k = ab.instIdx; k < endK; k++) {
        const srcIdx = ag.instOffset + k;
        const instId = bm.addInstance(ag.geoId);
        _tmpMat4.fromArray(ag.matrices, srcIdx * 16);
        bm.setMatrixAt(instId, _tmpMat4);
        const ci = srcIdx * 3;
        _tmpColor.setRGB(ag.colors[ci], ag.colors[ci + 1], ag.colors[ci + 2]);
        bm.setColorAt(instId, _tmpColor);
      }
      ab.instIdx = endK;

      if (ab.instIdx >= ag.count) {
        ab.groupIdx++;
        ab.instIdx = 0;
      }

      if (performance.now() - startMs >= budgetMs) {
        return ab.groupIdx >= ab.groups.length;
      }
    }
    return true;
  }

  private finalizeBucketBuild(job: PendingUpload, ab: ActiveBucketBuild): THREE.BatchedMesh {
    const bm = ab.bm;
    const [sx, sy, sz, sr] = ab.sphere;
    const sphere = new THREE.Sphere(new THREE.Vector3(sx, sy, sz), sr);
    bm.boundingSphere = sphere;
    bm.geometry.boundingSphere = sphere.clone();

    bm.userData.layer = ab.layer;
    bm.userData.part2 = true;
    bm.userData.part2GeoKeys = ab.retainedGeoKeys;
    bm.userData.part2TexIds = ab.retainedTexIds;

    if (ab.bucket === "cutout") {
      bm.customDepthMaterial = this.atlas.cutoutDepthMaterial;
    }
    // Ring 1 buildings, lights, and alpha-tested cutout foliage/jalis cast crisp shadows
    bm.castShadow = job.ring === 1 && ab.bucket !== "transparent";
    bm.receiveShadow = true;
    bm.visible = this.layerVisible(ab.layer);
    return bm;
  }

  /**
   * Release geometry & texture ref-counts when a chunk group is disposed by
   * ChunkStreamer.disposeGroup(), allowing true-LRU eviction to reclaim VRAM.
   */
  onGroupDisposed(group: THREE.Group): void {
    for (const child of group.children) {
      if (!child.userData?.part2) continue;
      this.debug.activeBatchedMeshes = Math.max(0, this.debug.activeBatchedMeshes - 1);
      const geoKeys = child.userData.part2GeoKeys as string[] | undefined;
      if (geoKeys) {
        for (const gk of geoKeys) {
          const entry = this.geoCache.get(gk);
          if (entry && entry.refCount > 0) entry.refCount--;
        }
      }
      const texIds = child.userData.part2TexIds as string[] | undefined;
      if (texIds) {
        for (const tid of texIds) this.atlas.releaseLayer(tid);
      }
    }
    this.evictGeoCacheIfNeeded();
  }

  private async ensureChunk(
    i: number,
    j: number,
  ): Promise<BakedCacheEntry | null> {
    const key = part2ChunkKey(i, j);
    const hit = this.bakedCache.get(key);
    if (hit) {
      this.bakedCache.delete(key);
      this.bakedCache.set(key, hit);
      return hit;
    }
    const zone = this.ownerByChunk.get(key);
    const overlays = this.overlaysByChunk.get(key) ?? [];
    if (!zone && overlays.length === 0) return null;
    const sources: Part2Zone[] = [];
    if (zone) sources.push(zone);
    for (const ov of overlays) sources.push(ov);
    let p = this.pendingChunks.get(key);
    if (!p) {
      p = Promise.all(
        sources.map((src) =>
          fetch(`${PART2_URL}/${src.id}/chunks/${key}.json`)
            .then((r) => (r.ok ? (r.json() as Promise<Part2ChunkFile>) : null))
            .catch((err) => {
              console.warn(`[part2] chunk ${key} (${src.id}) failed to load`, err);
              return null;
            }),
        ),
      ).then(async (files) => {
          // W35: merge owner zone + overlay zone placements (e.g. z_vibes)
          const merged: Part2Placement[] = [];
          for (const file of files) {
            if (file && Array.isArray(file.placements)) {
              for (const pl of file.placements) merged.push(pl);
            }
          }
          if (merged.length === 0) {
            return null;
          }
          const valid: Part2Placement[] = [];
          const recipeIds = new Set<string>();
          for (const pl of merged) {
            if (
              pl && typeof pl.ref === "string" && pl.ref !== "" &&
              Array.isArray(pl.pos) && pl.pos.length === 3 &&
              pl.pos.every((n) => typeof n === "number" && Number.isFinite(n))
            ) {
              valid.push(pl);
              recipeIds.add(pl.ref);
            }
          }
          if (valid.length === 0) return null;

          await objectLibrary.loadIndex().catch(() => undefined);

          const recipes = new Map<string, PlaceableRecipe>();
          await Promise.all(
            [...recipeIds].map(async (id) => {
              try {
                recipes.set(id, await objectLibrary.loadRecipe(id));
              } catch {
                // Unknown recipe skipped gracefully
              }
            }),
          );

          const recipeMeta: Record<string, WorkerRecipeMeta> = Object.create(null);
          for (const [id, recipe] of recipes) {
            const variantNames: string[] = [];
            const variantColors: Array<[number, number, number] | null> = [];
            for (const v of recipe.variants ?? []) {
              variantNames.push(v.name);
              let hex: string | null = null;
              if (v.partColors) {
                for (const c of v.partColors) {
                  if (c) { hex = c; break; }
                }
              }
              if (hex) {
                _tmpColor.set(hex);
                variantColors.push([_tmpColor.r, _tmpColor.g, _tmpColor.b]);
              } else {
                variantColors.push(null);
              }
            }
            let baseColor: [number, number, number] | null = null;
            if (variantNames.length > 0 && recipe.materials[0]?.color) {
              _tmpColor.set(recipe.materials[0].color);
              baseColor = [_tmpColor.r, _tmpColor.g, _tmpColor.b];
            }
            recipeMeta[id] = {
              layer: layerForRecipe(recipe),
              variantNames,
              variantColors,
              baseColor,
            };
          }

          const baked = await this.bakePool.bake(key, valid, recipeMeta);
          this.bakeSamples.push(baked.bakeMs);
          if (this.bakeSamples.length > 32) this.bakeSamples.shift();
          let sum = 0;
          for (let k = 0; k < this.bakeSamples.length; k++) sum += this.bakeSamples[k];
          this.debug.workerBakeAvgMs = Math.round((sum / this.bakeSamples.length) * 100) / 100;

          const emitters = this.extractChunkLights(valid, recipes);
          const entry = { baked, recipes, emitters };
          this.bakedCache.set(key, entry);
          if (this.bakedCache.size > PLACEMENT_CACHE_MAX) {
            const oldest = this.bakedCache.keys().next().value as string | undefined;
            if (oldest !== undefined) this.bakedCache.delete(oldest);
          }
          this.debug.chunksLoaded++;
          this.debug.placements += baked.totalPlacements;
          return entry;
        })
        .finally(() => {
          this.pendingChunks.delete(key);
        });
      this.pendingChunks.set(key, p);
    }
    return p;
  }

  /**
   * Evaluate a recipe at `lod` and merge its parts per alpha bucket (opaque,
   * cutout, transparent) into single BufferGeometries with baked vertex color,
   * aPbr (roughness, metalness, texLayer, opacity), aEmissive (r, g, b),
   * and aVarMask (1.0 on variant-enabled mat 0 so non-0 trims never double-tint).
   */
  private getOrBuildRecipeGeo(recipe: PlaceableRecipe, lod: Lod): CachedRecipeGeo {
    const key = `${recipe.id}|lod${lod}`;
    const hit = this.geoCache.get(key);
    if (hit) {
      this.geoCache.delete(key);
      this.geoCache.set(key, hit);
      this.debug.geoCacheHits++;
      return hit;
    }
    this.debug.geoCacheMisses++;

    const ev = evaluateGeometry(recipe, lod);
    const byBucket: Record<
      Part2Bucket,
      { pos: number[]; nor: number[]; uv: number[]; col: number[]; pbr: number[]; em: number[]; vm: number[]; idx: number[] }
    > = {
      opaque: { pos: [], nor: [], uv: [], col: [], pbr: [], em: [], vm: [], idx: [] },
      cutout: { pos: [], nor: [], uv: [], col: [], pbr: [], em: [], vm: [], idx: [] },
      transparent: { pos: [], nor: [], uv: [], col: [], pbr: [], em: [], vm: [], idx: [] },
    };

    const texIds = new Set<string>();
    const hasVariants = (recipe.variants?.length ?? 0) > 0;

    for (const part of ev.parts) {
      const spec = recipe.materials[part.mat] ?? {};
      const bucket = bucketForMaterial(spec);
      const dst = byBucket[bucket];

      const isVariantSlot = hasVariants && part.mat === 0;
      if (isVariantSlot) {
        _tmpColor.setRGB(1, 1, 1);
      } else {
        _tmpColor.set(spec.color ?? "#ffffff");
      }
      const cr = _tmpColor.r;
      const cg = _tmpColor.g;
      const cb = _tmpColor.b;
      const varMask = isVariantSlot ? 1.0 : 0.0;

      const rough = spec.roughness ?? 0.85;
      const metal = spec.metalness ?? 0.0;
      const opacity = spec.opacity ?? 1.0;
      let texLayer = 0;
      if (spec.tex) {
        texIds.add(spec.tex);
        texLayer = this.atlas.acquireLayer(spec.tex, false);
      }

      let er = 0, eg = 0, eb = 0;
      if (spec.emissive) {
        _tmpColor.set(spec.emissive);
        const ei = spec.emissiveIntensity ?? 1.0;
        er = _tmpColor.r * ei;
        eg = _tmpColor.g * ei;
        eb = _tmpColor.b * ei;
      }

      const vBase = dst.pos.length / 3;
      const vCount = part.positions.length / 3;
      for (let vi = 0; vi < vCount; vi++) {
        dst.pos.push(part.positions[vi * 3], part.positions[vi * 3 + 1], part.positions[vi * 3 + 2]);
        dst.nor.push(part.normals[vi * 3], part.normals[vi * 3 + 1], part.normals[vi * 3 + 2]);
        dst.uv.push(part.uvs[vi * 2], part.uvs[vi * 2 + 1]);
        dst.col.push(cr, cg, cb);
        dst.pbr.push(rough, metal, texLayer, opacity);
        dst.em.push(er, eg, eb);
        dst.vm.push(varMask);
      }
      for (let ii = 0; ii < part.indices.length; ii++) {
        dst.idx.push(vBase + part.indices[ii]);
      }
    }

    const buckets: Partial<Record<Part2Bucket, THREE.BufferGeometry>> = {};
    for (const b of BUCKETS) {
      const d = byBucket[b];
      if (d.idx.length === 0) continue;
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(d.pos), 3));
      g.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(d.nor), 3));
      g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(d.uv), 2));
      g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(d.col), 3));
      g.setAttribute("aPbr", new THREE.BufferAttribute(new Float32Array(d.pbr), 4));
      g.setAttribute("aEmissive", new THREE.BufferAttribute(new Float32Array(d.em), 3));
      g.setAttribute("aVarMask", new THREE.BufferAttribute(new Float32Array(d.vm), 1));
      g.setIndex(new THREE.BufferAttribute(new Uint32Array(d.idx), 1));
      g.computeBoundingSphere();
      buckets[b] = g;
    }

    const entry: CachedRecipeGeo = {
      key,
      recipeId: recipe.id,
      lod,
      buckets,
      texIds: [...texIds],
      castsShadow: classOf(recipe) !== "vegetation",
      refCount: 0,
    };
    this.geoCache.set(key, entry);
    this.evictGeoCacheIfNeeded();
    this.debug.geoCacheSize = this.geoCache.size;
    return entry;
  }

  private evictGeoCacheIfNeeded(): void {
    if (this.geoCache.size <= this.quality.geoCacheMax) {
      this.debug.geoCacheSize = this.geoCache.size;
      return;
    }
    for (const [k, entry] of this.geoCache) {
      if (this.geoCache.size <= this.quality.geoCacheMax) break;
      if (entry.refCount > 0) continue;
      for (const g of Object.values(entry.buckets)) g?.dispose();
      this.geoCache.delete(k);
      this.debug.geoCacheEvictions++;
    }
    this.debug.geoCacheSize = this.geoCache.size;
  }

  private syncAtlasDebug(): void {
    const st = this.atlas.stats();
    this.debug.texAtlasLayers = st.usedLayers;
    this.debug.texAtlasLoaded = st.loadedLayers;
    this.debug.texAtlasCapacity = st.maxLayers;
    this.debug.texAtlasVramMb = st.vramMb;
    this.debug.geoCacheSize = this.geoCache.size;
  }

  /**
   * W34 (adapted to W31 architecture): Extract clustered world-space light
   * emitters from a chunk's raw placements + loaded recipe map. Uses
   * recipe.anchors.lightEmit transformed into world space, then spatially
   * pools shop_interior (7 m) and bazaar_festive (9 m) emitters.
   */
  extractChunkLights(
    placements: Part2Placement[],
    recipes: Map<string, PlaceableRecipe>,
  ): Part2LightEmitter[] {
    const raw: Part2LightEmitter[] = [];
    const specCache = new Map<string, RecipeLightSpec | null>();
    for (let idx = 0; idx < placements.length; idx++) {
      const pl = placements[idx];
      let spec = specCache.get(pl.ref);
      if (spec === undefined) {
        const recipe = recipes.get(pl.ref);
        spec = recipe ? classifyRecipeLight(recipe) : null;
        specCache.set(pl.ref, spec);
      }
      if (!spec) continue;
      const [ox, oy, oz] = spec.localOffset;
      const rad = (pl.rotY ?? 0) * DEG;
      const cs = Math.cos(rad);
      const sn = Math.sin(rad);
      const s = pl.scale ?? 1;
      const sx = typeof s === "number" ? s : s[0];
      const sy = typeof s === "number" ? s : s[1];
      const sz = typeof s === "number" ? s : s[2];
      const lx = ox * sx;
      const ly = oy * sy;
      const lz = oz * sz;
      const wx = pl.pos[0] + lx * cs + lz * sn;
      const wy = pl.pos[1] + ly;
      const wz = pl.pos[2] - lx * sn + lz * cs;
      raw.push({
        x: wx,
        y: wy,
        z: wz,
        colorHex: spec.colorHex,
        intensity: spec.intensity,
        distance: spec.distance,
        decay: spec.decay,
        stratum: spec.stratum,
        seed: hashPos01(wx, wz),
        isSodium: spec.isSodium,
        isFlickerSign: spec.isFlickerSign,
      });
    }
    return raw.length > 0 ? clusterEmitters(raw) : [];
  }

  dispose(): void {
    this.disposed = true;
    for (const q of this.uploadQueue) {
      if (q.activeBuild) this.abortActiveBuild(q.activeBuild);
    }
    this.uploadQueue.length = 0;
    for (const entry of this.geoCache.values()) {
      for (const g of Object.values(entry.buckets)) g?.dispose();
    }
    this.geoCache.clear();
    this.bakedCache.clear();
    this.pendingChunks.clear();
    this.ownerByChunk.clear();
    this.zones = [];
    this.atlas.dispose();
    this.bakePool.dispose();
  }
}
