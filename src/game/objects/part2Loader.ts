import { seatArchFaces } from "./archFaces";
import { faceGantry, fascia, gantry } from "./citySigns";
import avenuePlan from "../../engine/avenuePlan.json";
import { setbackFixtures, type AvenuePlan } from "../../engine/markedRoads";
import { streetLod } from "./streetLod";
import { addStreetPorch, markStreetPanel } from "./streetPorch";
import { streetDoors, type StreetProfiles, type StreetTurn } from "./streetDoors";
import profiles from "./streetProfiles.json";
import turns from "./streetTurns.json";
import { fitThresholds } from "./thresholds";
/**
 * part2Loader.ts — Part-2 handmade-world runtime (PART2-WORLD-SPEC §9, W31 v3 Scale Architecture).
 *
 * Demand-paged WASM buffers and a bounded JSON fallback feed the same
 * BatchedMeshes. Each geometry stores a uint16 surface index. Matrices,
 * variant tint, light anchors and shadow ownership follow W31/W34.
 *
 * Contract with src/engine/chunkStreamer.ts (SPEC §9 — preserved):
 *   - `init()`                          fetch the index once (absent → no zones).
 *   - `suppressionFor(i, j)`            which procedural layers the zone replaces.
 *   - `prefetchChunk(i, j)`             warm placement fetch + worker matrix bake.
 *   - `attachChunkGroup(parent, i, j, ring)`
 *                                       enqueue the chunk for budgeted BatchedMesh upload.
 *   - `processUploads(budgetMs, cx, cz)` drain pending uploads inside the 5 ms frame budget.
 *   - `onGroupDisposed(group)`          release texture references and cull slots on stream-out.
 *   - `dispose()`                       called from the streamer's dispose().
 */

import * as THREE from "three";
import { objectLibrary } from "./library";
import { lodParts, type Lod } from "./interpreter";
import { compactShell, stripBuriedFaces, stripMixedShell } from "./shellFaces";
import type { PlaceableRecipe } from "./types";
import type { Buckets, PackedCity, PackedRecipe, RenderRecipe } from "./packedCity";
import { carriagewayLinks } from "../../engine/roadJoints";
import { finishElevations } from "./elevations";
import { roadMargin } from "./roadBounds";
import { refineCityBatch } from "./cityBatch";
import { seatEntrances } from "./entrances";
import { applyLayout } from "./lotLayout";
import lotFit from "./lotFit.json";
import { fitTerraces } from "./terraces";
import { alignFrontages } from "./frontage";
import { parallelLanes } from "./parallelLanes";
import { fitRoadWidths, type RoadWidthPlan } from "./roadWidths";
import roadWidthPlan from "./streetWidths.json";
import vergePlan from "./streetVerge.json";
import { fitVerges, type VergeFit } from "./vergeFit";
import deckPlans from "../../engine/deckPlans.json";
import { sharedDeck, type DeckPlan } from "./sharedDeck";
import { clearRoadSurface } from "./streetSurface";
import walkways from "../../engine/walkways.json";
import overlays from "./streetOverlays.json";
import { fitServiceEnds } from "./serviceEnds";
import { joinRoadSpans } from "./roadSpans";
import type { TerrainSystem } from "@/engine/terrain";
import { retireTarDecals, roadGrid } from "./roadGrid";
import { sourceGeometry, SourceCatalog } from "./sourceCity";
import { Part2TextureArray, type Part2Bucket } from "./part2Atlas";
import {
  Part2BakePool,
  type BakedChunkResult,
  type BakedLayerChunk,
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
export type Part2LightStratum = "street" | "shop_interior" | "bazaar_festive" | "temple_deepam";

/** World-space light emitter extracted from Ring-1 Part-2 placements. */
export interface Part2LightEmitter {
  armX?: number;
  armZ?: number;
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
function classifyRecipeLight(recipe: RenderRecipe): RecipeLightSpec | null {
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
  if (!recipe.anchors?.lightEmit && (!emHexStr || maxEmI < 0.8)) {
    // The market catalog includes open sales counters and shop signs with
    // no lamp geometry. A low-watt downlight gives the bay warm spill.
    // Posters, closed shutters, billboards and plain walls remain dark.
    if (!/^(signage\.(biz|shop)\.|market\.shop\.counter\.|handmade_z23\.sign\.)/.test(id)) return null;
    const counter = id.startsWith("market.");
    return {
      stratum: "shop_interior", colorHex: counter ? 0xffb46b : 0xffd498,
      intensity: counter ? 19 : 16, distance: 14, decay: 2,
      isSodium: false, isFlickerSign: false,
      localOffset: [0, counter ? (recipe.bbox?.[1] ?? 1) + 1.1 : (recipe.bbox?.[1] ?? 1) * .84, .32],
    };
  }
  emHexStr ??= "#ffe2aa";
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
      id.includes("sodium") || id.includes("sox") || id.includes("heritage") || id.includes("bowl");
    const isCoolLed = id.includes("highmast") || id.includes("solar") || id.includes("hoarding");
    const isHighMast = id.includes("highmast") || id.includes("triple") || id.includes("twin");
    const colorHex = isCoolLed ? 0xd6e6ff : id.includes("sodium") || id.includes("sox") ? 0xff9e3c : 0xffbf66;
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
      decay: 1.5,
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
    id.startsWith("lights.work.") || (!!anch && !id.startsWith("lights.festive.") && cat !== "signage")
  ) {
    const isNeon = id.includes("neon") || id.includes("signbox");
    return {
      stratum: isNeon ? "bazaar_festive" : "shop_interior",
      colorHex: isNeon ? _tmpColor.set(emHexStr).getHex() : 0xffd084,
      intensity: isNeon ? 30 : 32,
      distance: isNeon ? 21 : 22,
      decay: 1.5,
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
  const cells = new Map<
    string,
    {
      sumX: number;
      sumY: number;
      sumZ: number;
      sumR: number;
      sumG: number;
      sumB: number;
      maxI: number;
      maxD: number;
      decay: number;
      count: number;
      stratum: Part2LightStratum;
      seed: number;
      isSodium: boolean;
      isFlickerSign: boolean;
    }
  >();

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
        sumX: e.x,
        sumY: e.y,
        sumZ: e.z,
        sumR: cTmp.r,
        sumG: cTmp.g,
        sumB: cTmp.b,
        maxI: e.intensity,
        maxD: e.distance,
        decay: e.decay,
        count: 1,
        stratum: e.stratum,
        seed: e.seed,
        isSodium: e.isSodium,
        isFlickerSign: e.isFlickerSign,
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

/* --------------------- merged recipe geometry cache --------------------- */

// The transport contract partitions dense layers into quadrants. With
// instance-level visibility we can share each recipe's geometry across those
// quadrants. Keep matrix spans as views into the original worker buffer.
function coalesceLayers(chunk: BakedChunkResult): BakedChunkResult {
  const layers: BakedLayerChunk[] = [];
  const order = ["roads", "buildings", "trees", "lights"] as const;
  for (const key of order) {
    const parts = chunk.layers.filter((l) => l.layer === key);
    if (!parts.length) continue;
    if (parts.length === 1) {
      layers.push(parts[0]);
      continue;
    }
    const sphere = new THREE.Sphere();
    const other = new THREE.Sphere();
    const byRecipe = new Map<string, BakedLayerChunk["groups"]>();
    let totalInstances = 0;
    for (const part of parts) {
      other.center.fromArray(part.sphere);
      other.radius = part.sphere[3];
      sphere.union(other);
      totalInstances += part.totalInstances;
      for (const group of part.groups) {
        const same = byRecipe.get(group.recipeId);
        if (same) same.push(group);
        else byRecipe.set(group.recipeId, [group]);
      }
    }
    const groups: BakedLayerChunk["groups"] = [];
    for (const spans of byRecipe.values()) groups.push(...spans);
    const { x, y, z } = sphere.center;
    layers.push({ layer: key, quadrant: -1, totalInstances, groups, sphere: [x, y, z, sphere.radius] });
  }
  return { ...chunk, layers };
}

// Reject only groups that cannot enter the view until this tile has
// already crossed into a nearer ring. Keep the cache and the diagnostic,
// light and terrain inputs complete for subsequent promotions.
function residentGroups(chunk: BakedChunkResult, minimum: number) {
  if (minimum <= 0) return chunk;
  const layers: BakedLayerChunk[] = [];
  for (const layer of chunk.layers) {
    const groups = layer.groups.filter((g) => g.reach === undefined || !(g.reach < minimum));
    if (!groups.length) continue;
    const totalInstances = groups.reduce((sum, g) => sum + g.count, 0);
    layers.push({ ...layer, groups, totalInstances });
  }
  return { ...chunk, layers };
}

// The reduced palace bays lose every opening and the corners lose their
// supports. Keep the full, shared geometry for these few silhouette pieces.
// Rail combines multiple materials into a single blurred slab in LOD1.
const palaceBay = /^handmade_z08\.jalmahal\.(facade|corner|bangaldar)\./;
// Reduced chhatri recipes omit the columns between the plinth and dome.
const pavilion = /^heritage\.chhatri\.rooftop\./;
// The four freestanding dome recipes restore simple square posts in LOD2.
// Their LOD1 floating canopy is unusable even as a transition mesh.
const columnDome = /^heritage\.chhatri\.dome[48]\.[ab]$/;
function catalogLod(recipe: RenderRecipe, requested: Lod, ring: Part2Ring): Lod {
  const id = recipe.id;
  if (ring === 1 && pavilion.test(id)) return 0;
  if (requested === 1 && columnDome.test(id)) return 2;
  // Some reduced shells drop every pane. Supply the original only to
  // close instances and let the visibility kernel switch back at distance.
  if (ring === 1 && requested === 1 && recipe.tags?.includes("building") &&
      recipe.materials.some(m => m.emissive || /glass/.test(m.tex ?? ""))) return 0;
  if (requested === 1 && (palaceBay.test(id) || /^handmade_z18\.rail\.(diesel_loco|boxcar|track_ballast)/.test(id))) return 0;
  return requested;
}

// Preserve the full precision delivery format. Quantize only the GPU copy
// after the interpreter/parity boundary. SNORM8 maps directly to [-1,1]
// and only the normal direction is needed after the normal-matrix transform.
function gpuGeometry(g: THREE.BufferGeometry) {
  const attr = g.getAttribute("normal");
  if (attr && !attr.normalized) {
    const src = attr.array;
    const dst = new Int8Array(src.length);
    for (let i = 0; i < src.length; i++) {
      dst[i] = Math.round(127 * Math.max(-1, Math.min(1, src[i])));
    }
    g.setAttribute("normal", new THREE.BufferAttribute(dst, 3, true));
  }
  return g;
}

interface CachedRecipeGeo {
  key: string;
  recipeId: string;
  lod: Lod;
  /** merged BufferGeometry per alpha bucket (only non-empty buckets present) */
  buckets: Partial<Record<Part2Bucket, THREE.BufferGeometry>>;
  /** distinct texture ids referenced by this recipe (for atlas ref-counting) */
  texIds: string[];
  bbox: readonly number[];
  lower?: [Buckets | undefined, Buckets | undefined];
}

interface ActiveBucketGroup {
  geoEntry: CachedRecipeGeo;
  geo: THREE.BufferGeometry;
  instOffset: number;
  count: number;
  matrices: Float32Array;
  colors: Float32Array;
  geoId: number;
  mid?: THREE.BufferGeometry;
  far?: THREE.BufferGeometry;
  midId: number;
  farId: number;
}

/** Stateful incremental BatchedMesh builder so dense layers never exceed 5 ms */
interface ActiveBucketBuild {
  roadMargins?: number[];
  roadRadius?: number;
  layer: Part2LayerKey;
  quadrant: number;
  bucket: Part2Bucket;
  bm: THREE.BatchedMesh;
  groups: ActiveBucketGroup[];
  groupIdx: number;
  instIdx: number;
  spheres?: Float32Array;
  lodIds?: Uint16Array;
  retainedTexIds: string[];
  sphere: [number, number, number, number];
  /** cursor position in layerData.groups after this sub-batch completes */
  nextGroupOffset: number;
  nextGroupInstOffset: number;
}

interface PendingUpload {
  done?: () => void;
  parent: THREE.Object3D;
  key: string;
  i: number;
  j: number;
  cx: number;
  cz: number;
  ring: Part2Ring;
  lod: Lod;
  baked: BakedChunkResult;
  prepared: Map<string, CachedRecipeGeo>;
  delivered: Map<string, Buckets>;
  mid?: Map<string, Buckets>;
  far?: Map<string, Buckets>;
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
  recipes: ReadonlyMap<string, RenderRecipe>;
  /** W34: clustered night-light emitters (attached on Ring-1 completion) */
  emitters: Part2LightEmitter[];
}

export interface Part2Debug {
  backend: "wasm-bc7" | "wasm-png" | "js-png";
  pendingBuilds: number;
  fallbacks: number;
  wasmMs: number;
  wasmTotalMs: number;
  workerPagesMb: number;
  workerQueue: number;
  cullMs: number;
  visibleInstances: number;
  totalInstances: number;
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
  recipes: ReadonlyMap<string, RenderRecipe>;
  emitters: Part2LightEmitter[];
}

export class Part2Loader {
  private zones: Part2Zone[] = [];
  private readonly ownerByChunk = new Map<string, Part2Zone>();
  /** true-LRU cache of worker-baked chunk placements */
  private readonly bakedCache = new Map<string, BakedCacheEntry>();
  private readonly pendingChunks = new Map<string, Promise<BakedCacheEntry | null>>();
  /** LRU CPU sources. BatchedMesh copies all attribute and index data. */
  private readonly geoCache = new Map<string, CachedRecipeGeo>();
  /** 5 ms frame-budgeted BatchedMesh upload queue */
  private readonly uploadQueue: PendingUpload[] = [];

  private atlas: Part2TextureArray;
  private bakePool?: Part2BakePool;
  private readonly source = new SourceCatalog();
  private quality: Part2QualityConfig = { ...DEFAULT_PART2_QUALITY };
  /** W35: overlay zones (e.g. z_vibes) keyed by chunk */
  private readonly overlaysByChunk = new Map<string, Part2Zone[]>();
  private initPromise: Promise<void> | null = null;
  private bakeSamples: number[] = [];
  private uploadSamples: number[] = [];
  private disposed = false;

  private readonly layerVisible: (layer: Part2LayerKey) => boolean;

  readonly debug: Part2Debug = {
    backend: "js-png",
    pendingBuilds: 0,
    fallbacks: 0,
    wasmMs: 0,
    wasmTotalMs: 0,
    workerPagesMb: 0,
    workerQueue: 0,
    cullMs: 0,
    visibleInstances: 0,
    totalInstances: 0,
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
    private readonly packed?: PackedCity,
    private readonly terrain?: TerrainSystem,
    private readonly visibility = packed?.visibility,
  ) {
    this.layerVisible = layerVisible;
    if (initialQuality) {
      this.quality = { ...this.quality, ...initialQuality };
    }
    this.atlas = new Part2TextureArray(
      this.quality.texTileSize,
      this.quality.texMaxLayers,
      this.quality.anisotropy ?? 4,
      packed,
      terrain,
    );
    this.debug.backend = packed ? (packed.arrays ? "wasm-bc7" : "wasm-png") : "js-png";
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
    if (!this.packed) void objectLibrary.loadIndex().catch(() => undefined);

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
    void this.ensureChunk(i, j).catch(() => undefined);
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
    done?: () => void,
    minimum = 0,
  ): Promise<boolean> {
    if (!part2Settings.enabled || this.disposed) return false;
    this.debug.pendingBuilds++;
    try {
      const entry = await this.ensureChunk(i, j);
      if (!entry || entry.baked.layers.length === 0) return false;
      if (this.disposed || !parent.parent) return false;

      const city = this.terrain?.populate(parent, entry.baked, entry.recipes, this.layerVisible("buildings")) ?? entry.baked;
      const terrain = this.terrain;
      const visual = terrain && ring === 1
        ? joinRoadSpans(city, entry.recipes, (x,z) => terrain.field.heightAt(x,z))
        : city;
      const baked = this.visibility ? residentGroups(visual, minimum) : visual;
      const lod = this.lodForRing(ring);
      let recipes = entry.recipes;
      let delivered = new Map<string, Buckets>();
      let mid: Map<string, Buckets> | undefined, far: Map<string, Buckets> | undefined;
      const prepared = new Map<string, CachedRecipeGeo>();
      if (this.packed && recipes === this.packed.recipes) {
        const missing = new Map<string, PackedRecipe>();
        for (const layer of baked.layers)
          for (const g of layer.groups) {
            if (prepared.has(g.recipeId) || missing.has(g.recipeId)) continue;
            const hit = this.cachedGeo(g.recipeId, catalogLod(this.packed.recipes.get(g.recipeId)!, lod, ring));
            if (hit) prepared.set(g.recipeId, hit);
            else missing.set(g.recipeId, this.packed.recipes.get(g.recipeId)!);
          }
        if (missing.size) {
          try {
            // Keep the cache key and the fetched mesh at the same level,
            // including substitutions in either direction.
            const levels: PackedRecipe[][] = [[], [], []];
            for (const r of missing.values()) levels[catalogLod(r, lod, ring)].push(r);
            const city = this.packed;
            const pages = await Promise.all(levels.map((list, level) =>
              list.length ? city.meshes(list, level as Lod) : undefined,
            ));
            for (const page of pages) if (page) {
              for (const [key, mesh] of page) delivered.set(key, mesh);
            }
            if (lod < 2 && !this.disposed && parent.parent) {
              // Skip additional buffers for already tiny meshes. Store just
              // one instance transform and swap geometry IDs on LOD changes.
              const complex: PackedRecipe[] = [];
              for (const [id, buckets] of delivered) {
                const r = missing.get(id)!;
                const selected = catalogLod(r, lod, ring);
                if (selected === 2 || (ring === 1 && pavilion.test(id)) || palaceBay.test(id) ||
                    (selected !== lod && !r.tags?.includes("building"))) continue;
                if (r.category !== "roads" && BUCKETS.some((b) => (buckets[b]?.index?.count ?? 0) > 126)) {
                  complex.push(r);
                }
              }
              if (complex.length) {
                [mid, far] = await Promise.all([
                  this.packed.meshes(complex.filter(r => !columnDome.test(r.id) && catalogLod(r, lod, ring) === 0), 1),
                  this.packed.meshes(complex, 2),
                ]);
              }
            }
          } catch (e) {
            if (this.disposed || !parent.parent) return false;
            console.warn("[JW] source geometry fallback", e);
            this.debug.fallbacks++;
            delivered.clear();
            await objectLibrary.loadIndex();
            const sources = new Map<string, RenderRecipe>();
            await Promise.all(
              [...missing.keys()].map(async (id) => sources.set(id, await this.source.load(id))),
            );
            recipes = sources;
          }
        }
      }
      if (this.disposed || !parent.parent) return false;
      const cx = CHUNK_ORIGIN_M + (i + 0.5) * CHUNK_SIZE_M;
      const cz = CHUNK_ORIGIN_M + (j + 0.5) * CHUNK_SIZE_M;
      this.uploadQueue.push({
        done,
        parent,
        key: part2ChunkKey(i, j),
        i,
        j,
        cx,
        cz,
        ring,
        lod,
        baked,
        prepLayerIdx: 0,
        prepGroupIdx: 0,
        buildLayerIdx: 0,
        buildBucketIdx: 0,
        buildGroupOffset: 0,
        buildGroupInstOffset: 0,
        activeBuild: null,
        recipes,
        prepared,
        delivered,
        mid,
        far,
        emitters: entry.emitters,
      });
      this.debug.uploadQueueDepth = this.uploadQueue.length;
      return true;
    } catch (e) {
      if (!this.disposed) console.error("[JW] chunk build failed", i, j, e);
      return false;
    } finally {
      this.debug.pendingBuilds--;
    }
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
        q.done?.();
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
          if (!job.prepared.has(grp.recipeId)) {
            const recipe = job.recipes.get(grp.recipeId);
            if (recipe) {
              const geo = this.prepareGeo(recipe, catalogLod(recipe, job.lod, job.ring), job.delivered.get(recipe.id));
              if (job.mid?.has(recipe.id) || job.far?.has(recipe.id)) {
                const distant = job.far?.get(recipe.id);
                geo.lower = columnDome.test(recipe.id)
                  ? [distant, undefined]
                  : [job.mid?.get(recipe.id), distant];
                // Every LOD shares the BatchedMesh vertex layout.
                for (const level of geo.lower) if (level) {
                  for (const g of Object.values(level)) if (g && !g.hasAttribute("aPane")) {
                    const profile = (profiles as StreetProfiles)[recipe.id];
                    if (g === level.opaque) {
                      seatArchFaces(g, recipe.id);
                      const address = this.atlas.styles.register(recipe);
                      finishElevations(g, recipe, address);
                      addStreetPorch(g, address, profile, recipe.id);
                    }
                    this.atlas.styles.preparePanes(g);
                    if (g === level.opaque) markStreetPanel(g, profile);
                  }
                }
              }
              job.prepared.set(recipe.id, geo);
            }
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
          if (this.terrain) this.terrain.night.version++;
        }
        job.done?.();
      } else {
        break;
      }
    }

    this.atlas.styles.flush();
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
      const geoEntry = job.prepared.get(grp.recipeId);
      if (!geoEntry) {
        gIdx++;
        gInstOff = 0;
        continue;
      }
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

      const lower = geoEntry.lower;
      let mid = lower?.[0]?.[bucket];
      let far = lower?.[1]?.[bucket];
      // Some recipes repeat the exact near op list in one of their LODs.
      if ((mid?.index?.count ?? Infinity) >= idxAttr.count) mid = undefined;
      if ((far?.index?.count ?? Infinity) >= (mid?.index?.count ?? idxAttr.count)) far = undefined;
      const reuse = groups.length && groups[groups.length - 1].geo === geo;
      const vCount = reuse
        ? 0
        : posAttr.count + (mid?.attributes.position.count ?? 0) + (far?.attributes.position.count ?? 0);
      const iCount = reuse ? 0 : idxAttr.count + (mid?.index?.count ?? 0) + (far?.index?.count ?? 0);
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
        mid,
        far,
        midId: -1,
        farId: -1,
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

    const mat =
      layerData.layer === "roads" && bucket === "opaque"
        ? this.atlas.roadMaterial(job.ring === 1 ? 1 : 2)
        : this.atlas.materials[bucket];
    const bm = new THREE.BatchedMesh(maxInstances, maxVerts, maxIndices, mat);
    const qTag = layerData.quadrant >= 0 ? `:q${layerData.quadrant}` : "";
    bm.name = `p2:${job.key}:${layerData.layer}${qTag}:${bucket}:r${job.ring}`;
    const refine = !!this.visibility;
    const roadMargins: number[] | undefined =
      refine && this.terrain && layerData.layer === "roads" && bucket === "opaque" ? [] : undefined;
    bm.perObjectFrustumCulled = !this.packed?.visibility;
    // Grade displacement is baked into a separate radius per recipe.
    // Only the opaque street material bends onto the terrain.
    if (refine) refineCityBatch(bm, roadMargins ?? .39, this.terrain?.hidden);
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
      roadMargins,
      spheres:
        (refine && layerData.layer !== "roads") || this.packed?.visibility
          ? new Float32Array(maxInstances * 5)
          : undefined,
      lodIds: groups.some((g) => g.mid || g.far) ? new Uint16Array(maxInstances * 3) : undefined,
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
      if (ag.geoId === -1 && ab.groupIdx > 0 && ag.geo === ab.groups[ab.groupIdx - 1].geo) {
        const previous = ab.groups[ab.groupIdx - 1];
        ag.geoId = previous.geoId;
        ag.midId = previous.midId;
        ag.farId = previous.farId;
      }
      if (ag.geoId === -1) {
        ag.geoId = bm.addGeometry(gpuGeometry(ag.geo));
        ag.midId = ag.mid ? bm.addGeometry(gpuGeometry(ag.mid)) : ag.geoId;
        ag.farId = ag.far ? bm.addGeometry(gpuGeometry(ag.far)) : ag.midId;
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
        if (ab.lodIds) {
          const k = instId * 3;
          ab.lodIds[k] = ag.geoId;
          ab.lodIds[k + 1] = ag.midId;
          ab.lodIds[k + 2] = ag.farId;
        }
        let displacement = 0;
        if (ab.roadMargins && this.terrain && ag.geoEntry.recipeId.startsWith("roads.seg.")) {
          const pad = roadMargin(
            this.terrain.heights.image.data, _job.ring === 1 ? 1 : 2, _tmpMat4.elements, ag.geoEntry.bbox,
          );
          const m = _tmpMat4.elements;
          if (Number.isFinite(pad)) displacement = pad * Math.max(Math.hypot(m[0], m[2]), Math.abs(m[5]), Math.hypot(m[8], m[10]));
          if (!ab.spheres) {
            // Keep the outer layer test conservative too. Source layer
            // spheres already enclose each ungraded slab.
            ab.roadRadius = Math.max(ab.roadRadius ?? 0, displacement);
          }
          const margins = ab.roadMargins;
          margins[ag.geoId] = Math.max(pad, margins[ag.geoId] ?? 0);
          if (ag.mid) margins[ag.midId] = Math.max(pad, margins[ag.midId] ?? 0);
          if (ag.far) margins[ag.farId] = Math.max(pad, margins[ag.farId] ?? 0);
        }
        if (ab.spheres) {
          const m = _tmpMat4.elements;
          const box = ag.geoEntry.bbox;
          const h = box[1] * Math.abs(m[5]);
          const w = box[0] * Math.sqrt(m[0] * m[0] + m[2] * m[2]);
          const d = box[2] * Math.sqrt(m[8] * m[8] + m[10] * m[10]);
          const r = 0.5 * Math.sqrt(h * h + w * w + d * d);
          const k = instId * 5;
          ab.spheres[k] = m[12];
          ab.spheres[k + 1] = m[13] + h * 0.5;
          ab.spheres[k + 2] = m[14];
          ab.spheres[k + 3] = r + Math.max(1, displacement);
          ab.spheres[k + 4] = Math.max(95, r * 190);
        }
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
    const sphere = new THREE.Sphere(new THREE.Vector3(sx, sy, sz), sr + (ab.roadRadius ?? 0));
    if (ab.spheres) {
      const v = ab.spheres;
      let x0 = Infinity,
        y0 = Infinity,
        z0 = Infinity,
        x1 = -Infinity,
        y1 = -Infinity,
        z1 = -Infinity;
      for (let j = 0; j < v.length; j += 5) {
        const r = v[j + 3];
        x0 = Math.min(x0, v[j] - r);
        y0 = Math.min(y0, v[j + 1] - r);
        z0 = Math.min(z0, v[j + 2] - r);
        x1 = Math.max(x1, v[j] + r);
        y1 = Math.max(y1, v[j + 1] + r);
        z1 = Math.max(z1, v[j + 2] + r);
      }
      sphere.center.set((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5);
      sphere.radius = 0.5 * Math.hypot(x1 - x0, y1 - y0, z1 - z0);
    }
    bm.boundingSphere = sphere;
    bm.geometry.boundingSphere = sphere.clone();

    bm.userData.layer = ab.layer;
    bm.userData.part2 = true;
    if (ab.spheres) this.visibility?.add(bm, ab.spheres, ab.lodIds);
    bm.userData.part2TexIds = ab.retainedTexIds;

    if (ab.bucket === "cutout") {
      bm.customDepthMaterial = this.atlas.cutoutDepthMaterial;
    }
    // Ring 1 buildings, lights, and alpha-tested cutout foliage/jalis cast crisp shadows
    bm.castShadow = job.ring === 1 && ab.bucket !== "transparent" && ab.layer !== "roads";
    bm.receiveShadow = true;
    bm.visible = this.layerVisible(ab.layer);
    bm.userData.layerOn = bm.visible;
    return bm;
  }

  /**
   * Release pinned PNG slots and the WASM visibility batch on stream-out.
   */
  onGroupDisposed(group: THREE.Group): void {
    for (const child of group.children) {
      if (!child.userData?.part2) continue;
      this.debug.activeBatchedMeshes = Math.max(0, this.debug.activeBatchedMeshes - 1);
      this.visibility?.remove(child as THREE.BatchedMesh);
      const texIds = child.userData.part2TexIds as string[] | undefined;
      if (texIds) {
        for (const tid of texIds) this.atlas.releaseLayer(tid);
      }
    }
    this.evictGeoCacheIfNeeded();
  }

  private async ensureChunk(i: number, j: number): Promise<BakedCacheEntry | null> {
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
      p = this.fetchChunk(key, sources).finally(() => this.pendingChunks.delete(key));
      this.pendingChunks.set(key, p);
    }
    return p;
  }

  private async fetchChunk(key: string, sources: Part2Zone[]): Promise<BakedCacheEntry | null> {
    if (this.packed) {
      try {
        const baked = await this.packed.chunk(key);
        if (this.disposed) return null;
        return this.cacheChunk(baked, this.packed.recipes);
      } catch (e) {
        if (this.disposed) return null;
        this.debug.fallbacks++;
        console.warn("[JW] source chunk fallback", key, e);
      }
    }
    const files = await Promise.all(
      sources.map((src) =>
        fetch(`${PART2_URL}/${src.id}/chunks/${key}.json`)
          .then((r) => (r.ok ? (r.json() as Promise<Part2ChunkFile>) : null))
          .catch((err) => {
            console.warn(`[part2] chunk ${key} (${src.id}) failed to load`, err);
            return null;
          }),
      ),
    );
    if (this.disposed) return null;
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
        pl &&
        typeof pl.ref === "string" &&
        pl.ref !== "" &&
        Array.isArray(pl.pos) &&
        pl.pos.length === 3 &&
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
          recipes.set(id, await this.source.load(id));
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
            if (c) {
              hex = c;
              break;
            }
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

    if (this.disposed) return null;
    this.bakePool ??= new Part2BakePool(2);
    const baked = await this.bakePool.bake(key, valid, recipeMeta);
    if (this.disposed) return null;
    return this.cacheChunk(baked, recipes);
  }

  private cacheChunk(baked: BakedChunkResult, recipes: ReadonlyMap<string, RenderRecipe>): BakedCacheEntry {
    this.bakeSamples.push(baked.bakeMs);
    if (this.bakeSamples.length > 32) this.bakeSamples.shift();
    let sum = 0;
    for (let k = 0; k < this.bakeSamples.length; k++) sum += this.bakeSamples[k];
    this.debug.workerBakeAvgMs = Math.round((sum / this.bakeSamples.length) * 100) / 100;
    const field = this.terrain?.field;
    if (field) parallelLanes(baked, recipes, (x,z)=>field.groundMeshHeightAt(x,z));
    if (field) alignFrontages(baked, recipes, (x, z) => field.groundMeshHeightAt(x, z), carriagewayLinks);
    if (field) fitTerraces(baked, recipes, (x, z) => field.groundMeshHeightAt(x, z));
    if (field) applyLayout(baked, recipes, (x,z)=>field.groundMeshHeightAt(x,z), lotFit);
    if (field) fitServiceEnds(baked, recipes, (x,z)=>field.groundMeshHeightAt(x,z));
    if (field) seatEntrances(baked, recipes, (x,z)=>field.groundMeshHeightAt(x,z));
    if (field) {
      const grade = (x: number, z: number) => field.groundMeshHeightAt(x, z);
      const avenue = (avenuePlan as unknown as Record<string,AvenuePlan>)[baked.key];
      if (avenue) setbackFixtures(baked,avenue,grade);
      baked.entries = fitThresholds(baked, recipes, grade);
      streetDoors(baked, profiles as StreetProfiles, (turns as unknown as Record<string, StreetTurn[]>)[baked.key], grade, baked.entries);
    }
    // Survey after the lot and doorway solvers. This pass only narrows
    // an existing footprint and never moves a neighbouring building.
    if (field) {
      const grade = (x: number, z: number) => field.groundMeshHeightAt(x,z);
      fitRoadWidths(baked, recipes, (roadWidthPlan as RoadWidthPlan)[baked.key], grade);
      const deck=(deckPlans as Record<string,DeckPlan>)[baked.key];
      if(deck)baked.divided=sharedDeck(baked,deck,grade);
      const cuts=(overlays as Record<string, number[]>)[baked.key];
      const walks=(walkways as Record<string,{pads:number[]}>)[baked.key];
      clearRoadSurface(baked, walks ? [...(cuts??[]),...walks.pads] : cuts, grade);
      fitVerges(baked,(vergePlan as Record<string,VergeFit>)[baked.key],grade);
    }
    const emitters = this.extractChunkLights(baked, recipes);
    const entry = { baked: this.visibility ? coalesceLayers(baked) : baked, recipes, emitters };
    this.bakedCache.set(baked.key, entry);
    if (this.bakedCache.size > PLACEMENT_CACHE_MAX) {
      const oldest = this.bakedCache.keys().next().value;
      if (oldest !== undefined) this.bakedCache.delete(oldest);
    }
    this.debug.chunksLoaded++;
    this.debug.placements += baked.totalPlacements;
    return entry;
  }

  private cachedGeo(id: string, lod: Lod) {
    const key = id + "|" + lod;
    const hit = this.geoCache.get(key);
    if (hit) {
      this.geoCache.delete(key);
      this.geoCache.set(key, hit);
      this.debug.geoCacheHits++;
    }
    return hit;
  }

  private prepareGeo(recipe: RenderRecipe, lod: Lod, packed?: Buckets): CachedRecipeGeo {
    const hit = this.cachedGeo(recipe.id, lod);
    if (hit) return hit;
    this.debug.geoCacheMisses++;
    const base = this.atlas.styles.register(recipe);
    if (!packed && !("parts" in recipe)) throw Error("Missing geometry " + recipe.id);
    const buckets = packed ?? sourceGeometry(recipe as PlaceableRecipe, lod, base);
    if (buckets.opaque) seatArchFaces(buckets.opaque, recipe.id);
    if(recipe.id===gantry || fascia.test(recipe.id)) this.atlas.ensureStreetSigns();
    const sign=recipe.id===gantry && buckets.opaque && faceGantry(buckets.opaque,base);
    if (this.terrain && recipe.id.startsWith("roads.seg.") && buckets.opaque) {
      retireTarDecals(recipe, base, buckets);
      roadGrid(buckets.opaque, lod, recipe.id === "roads.seg.2l_7m_10m_dashed");
    }
    // Some catalog LODs replace a complete shophouse with a single blank
    // box. Keep the ring-selected shell and every opening. Reduce only
    // sealed faces, before the elevation pass adds free-standing shades.
    const shell = recipe.tags?.includes("building") ||
      /\.(building|bldg|house|shophouse|apartment|bazaar|residential)\./.test(recipe.id);
    const profile = (profiles as StreetProfiles)[recipe.id];
    const movable = profile?.pier || profile?.rails;
    const stripped = shell && buckets.opaque && (
      (!packed && !movable && "parts" in recipe && stripBuriedFaces(buckets.opaque, lodParts(recipe, lod))) ||
      (profile?.base && stripMixedShell(buckets.opaque, [
        ...(profile.rails ?? []), ...(profile.pier ? [profile.pier] : []),
      ]))
    );
    let rails: Set<number> | undefined;
    if (buckets.opaque) {
      finishElevations(buckets.opaque, recipe, base);
      rails = addStreetPorch(buckets.opaque, base, profile, recipe.id);
    }
    for (const geo of Object.values(buckets)) if (geo) this.atlas.styles.preparePanes(geo);
    if (buckets.opaque) markStreetPanel(buckets.opaque, profile);
    if ((sign || stripped) && buckets.opaque) compactShell(buckets.opaque);
    const key = recipe.id + "|" + lod;
    const texIds = this.packed?.arrays
      ? []
      : [...new Set(recipe.materials.flatMap((m) => (m.tex ? [m.tex] : [])))];
    const entry: CachedRecipeGeo = { key, recipeId: recipe.id, lod, buckets, texIds, bbox: recipe.bbox ?? [1, 1, 1] };
    if (!packed && this.visibility && lod === 0 && profile?.base && "parts" in recipe && buckets.opaque) {
      const mid = streetLod(buckets.opaque, recipe, base, rails);
      if (mid) {
        compactShell(mid);
        entry.lower = [{ opaque: mid }, undefined];
      }
    }
    // Source delivery used to pin every object in a 400 m tile to the
    // nearest ring's detail. Reuse authored steps in the same batch.
    if (!packed && !entry.lower && !shell && this.visibility && "parts" in recipe && lod < 2 &&
        recipe.category !== "roads" && !pavilion.test(recipe.id) && !palaceBay.test(recipe.id) &&
        !recipe.tags?.includes("landmark") && !/^handmade_z18\.rail\./.test(recipe.id) &&
        BUCKETS.some(b => (buckets[b]?.index?.count ?? 0) > 126)) {
      const lower = (level: Lod) => {
        const result = sourceGeometry(recipe, level, base);
        if (result.opaque) {
          seatArchFaces(result.opaque, recipe.id);
          if(recipe.id===gantry && faceGantry(result.opaque,base))compactShell(result.opaque);
          finishElevations(result.opaque, recipe, base);
        }
        for (const geo of Object.values(result)) if (geo) this.atlas.styles.preparePanes(geo);
        return result;
      };
      const mid = lod === 0 && recipe.lod1?.length && !columnDome.test(recipe.id) ? lower(1) : undefined;
      const far = recipe.lod2?.length ? lower(2) : undefined;
      entry.lower = columnDome.test(recipe.id) ? [far, undefined] : [mid, far];
    }
    this.geoCache.set(key, entry);
    this.evictGeoCacheIfNeeded();
    return entry;
  }

  private evictGeoCacheIfNeeded(): void {
    if (this.geoCache.size <= this.quality.geoCacheMax) {
      this.debug.geoCacheSize = this.geoCache.size;
      return;
    }
    for (const [k, entry] of this.geoCache) {
      if (this.geoCache.size <= this.quality.geoCacheMax) break;
      for (const g of Object.values(entry.buckets)) g?.dispose();
      if (entry.lower)
        for (const level of entry.lower) if (level) for (const g of Object.values(level)) g?.dispose();
      this.geoCache.delete(k);
      this.debug.geoCacheEvictions++;
    }
    this.debug.geoCacheSize = this.geoCache.size;
  }

  private syncAtlasDebug(): void {
    const packed = this.packed;
    if (packed) {
      this.debug.wasmMs = packed.lastWasmMs;
      this.debug.wasmTotalMs = packed.totalWasmMs;
      this.debug.workerPagesMb = packed.pageBytes / 1048576;
      this.debug.workerQueue = packed.queueDepth;
    }
    this.debug.cullMs = this.visibility?.lastMs ?? 0;
    this.debug.visibleInstances = this.visibility?.visible ?? 0;
    this.debug.totalInstances = this.visibility?.count ?? 0;
    const st = this.atlas.stats();
    this.debug.texAtlasLayers = st.usedLayers;
    this.debug.texAtlasLoaded = st.loadedLayers;
    this.debug.texAtlasCapacity = st.maxLayers;
    this.debug.texAtlasVramMb = st.vramMb;
    this.debug.geoCacheSize = this.geoCache.size;
  }

  /** Both workers supply the exact same affine lanes. Apply the actual
   * lightEmit anchor, including non-uniform scale and rotations, only once. */
  private extractChunkLights(baked: BakedChunkResult, recipes: ReadonlyMap<string, RenderRecipe>) {
    const raw: Part2LightEmitter[] = [];
    for (const layer of baked.layers)
      for (const group of layer.groups) {
        const recipe = recipes.get(group.recipeId);
        const spec = recipe && classifyRecipeLight(recipe);
        if (!spec) continue;
        const [ox, oy, oz] = spec.localOffset;
        const m = group.matrices;
        for (let j = 0; j < m.length; j += 16) {
          const wx = m[j + 12] + ox * m[j] + oz * m[j + 8];
          const wy = m[j + 13] + oy * m[j + 5];
          const wz = m[j + 14] + ox * m[j + 2] + oz * m[j + 10];
          raw.push({
            armX: wx - m[j + 12],
            armZ: wz - m[j + 14],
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
      if (entry.lower)
        for (const level of entry.lower) if (level) for (const g of Object.values(level)) g?.dispose();
    }
    this.geoCache.clear();
    this.bakedCache.clear();
    this.pendingChunks.clear();
    this.ownerByChunk.clear();
    this.zones = [];
    this.atlas.dispose();
    this.bakePool?.dispose();
    this.source.dispose();
    if (this.visibility !== this.packed?.visibility) this.visibility?.dispose();
    this.packed?.dispose();
  }
}
