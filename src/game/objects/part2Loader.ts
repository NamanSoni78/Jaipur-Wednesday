/**
 * part2Loader.ts — Part-2 handmade-world runtime (PART2-WORLD-SPEC §9, W31 Scale Architecture).
 *
 * Loads `public/world/part2/zones.json` and, for every chunk owned by a part2
 * zone, builds the handmade placements as WebGL2 THREE.BatchedMeshes sharing a
 * single bounded LRU DataArrayTexture atlas + 3 uber-materials (opaque, cutout,
 * transparent) — reducing draw calls from 50,000+ to < 200 at Ring 1+2 combined
 * while preserving 100% of handmade placements, PBR roughness/metalness,
 * emissives, variants, and textures.
 *
 * Contract with src/engine/chunkStreamer.ts (SPEC §9 — preserved):
 *   - `init()`                    fetch the index once (absent → no zones).
 *   - `suppressionFor(i, j)`      which procedural layers the zone replaces.
 *   - `prefetchChunk(i, j)`       warm placement fetch + worker matrix bake.
 *   - `attachChunkGroup(parent, i, j, ring)`
 *                                 enqueue the chunk for budgeted BatchedMesh upload.
 *   - `processUploads(budgetMs)`  drain pending uploads inside the 5 ms frame budget.
 *   - `onGroupDisposed(group)`    release geometry & texture ref-counts on stream-out.
 *   - `dispose()`                 called from the streamer's dispose().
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
}

export const DEFAULT_PART2_QUALITY: Part2QualityConfig = {
  lodBias: 0,
  texTileSize: 64,
  texMaxLayers: 512,
  geoCacheMax: GEO_CACHE_MAX,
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

interface PendingUpload {
  parent: THREE.Object3D;
  key: string;
  i: number;
  j: number;
  ring: Part2Ring;
  lod: Lod;
  baked: BakedChunkResult;
  /** incremental recipe prep cursor so dense chunks time-slice within 5 ms */
  prepLayerIdx: number;
  prepGroupIdx: number;
  /** incremental layer BatchedMesh build cursor (Phase 2) */
  buildLayerIdx: number;
  /** recipes needed for this chunk (already loaded into memory) */
  recipes: Map<string, PlaceableRecipe>;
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
  maxUploadMs: number;
  workerBakeAvgMs: number;
  lodBias: number;
}

const _tmpColor = new THREE.Color();
const _tmpMat4 = new THREE.Matrix4();

export class Part2Loader {
  private zones: Part2Zone[] = [];
  private readonly ownerByChunk = new Map<string, Part2Zone>();
  /** true-LRU cache of worker-baked chunk placements */
  private readonly bakedCache = new Map<string, { baked: BakedChunkResult; recipes: Map<string, PlaceableRecipe> }>();
  private readonly pendingChunks = new Map<string, Promise<{ baked: BakedChunkResult; recipes: Map<string, PlaceableRecipe> } | null>>();
  /** true-LRU ref-counted (recipeId|lod) geometry cache */
  private readonly geoCache = new Map<string, CachedRecipeGeo>();
  /** 5 ms frame-budgeted BatchedMesh upload queue */
  private readonly uploadQueue: PendingUpload[] = [];

  private atlas: Part2TextureArray;
  private readonly bakePool: Part2BakePool;
  private quality: Part2QualityConfig = { ...DEFAULT_PART2_QUALITY };
  private initPromise: Promise<void> | null = null;
  private bakeSamples: number[] = [];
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
    maxUploadMs: 0,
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
    this.atlas = new Part2TextureArray(this.quality.texTileSize, this.quality.texMaxLayers);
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
  }

  init(): Promise<void> {
    if (this.initPromise) return this.initPromise;
    if (!part2Settings.enabled) {
      this.debug.settled = true;
      this.initPromise = Promise.resolve();
      return this.initPromise;
    }
    // Warm index.json in parallel with zones.json so recipe category lookups are instant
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
    if (!this.ownsChunk(i, j)) return;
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
    this.uploadQueue.push({
      parent,
      key: part2ChunkKey(i, j),
      i,
      j,
      ring,
      lod,
      baked: entry.baked,
      prepLayerIdx: 0,
      prepGroupIdx: 0,
      buildLayerIdx: 0,
      recipes: entry.recipes,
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
   * Drain pending Part-2 chunk uploads within the caller's remaining wall-clock
   * frame budget (ms). Time-slices recipe geometry evaluation across frames so
   * dense chunks (up to 17,862 placements) never stall the main thread.
   */
  processUploads(budgetMs: number): number {
    if (this.uploadQueue.length === 0 || budgetMs <= 0.2) {
      this.syncAtlasDebug();
      return 0;
    }

    const start = performance.now();
    let attached = 0;

    while (this.uploadQueue.length > 0) {
      const elapsed = performance.now() - start;
      if (elapsed >= budgetMs) break;

      const job = this.uploadQueue[0];
      // Drop stale job if chunk streamed out while queued
      if (!job.parent.parent) {
        this.uploadQueue.shift();
        continue;
      }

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

      // Phase 2: Assemble BatchedMeshes incrementally (1 layer per slice) so
      // even 17,862-placement chunks stay within the 5 ms wall-clock budget.
      while (job.buildLayerIdx < job.baked.layers.length) {
        const meshes = this.buildBatchedMeshesForLayer(job, job.baked.layers[job.buildLayerIdx]);
        for (const m of meshes) job.parent.add(m);
        this.debug.meshesBuilt += meshes.length;
        this.debug.activeBatchedMeshes += meshes.length;
        job.buildLayerIdx++;
        if (performance.now() - start >= budgetMs) break;
      }

      if (job.buildLayerIdx >= job.baked.layers.length) {
        this.uploadQueue.shift();
        this.atlas.flushNow();
        attached++;
      } else {
        break;
      }
    }

    const dur = performance.now() - start;
    this.debug.lastUploadMs = Math.round(dur * 100) / 100;
    if (dur > this.debug.maxUploadMs) this.debug.maxUploadMs = this.debug.lastUploadMs;
    this.debug.uploadQueueDepth = this.uploadQueue.length;
    this.syncAtlasDebug();
    return attached;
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
  ): Promise<{ baked: BakedChunkResult; recipes: Map<string, PlaceableRecipe> } | null> {
    const key = part2ChunkKey(i, j);
    const hit = this.bakedCache.get(key);
    if (hit) {
      // Refresh true-LRU order
      this.bakedCache.delete(key);
      this.bakedCache.set(key, hit);
      return hit;
    }
    const zone = this.ownerByChunk.get(key);
    if (!zone) return null;
    let p = this.pendingChunks.get(key);
    if (!p) {
      p = fetch(`${PART2_URL}/${zone.id}/chunks/${key}.json`)
        .then((r) => (r.ok ? (r.json() as Promise<Part2ChunkFile>) : null))
        .then(async (file) => {
          if (!file || !Array.isArray(file.placements) || file.placements.length === 0) {
            return null;
          }
          const valid: Part2Placement[] = [];
          const recipeIds = new Set<string>();
          for (const pl of file.placements) {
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

          // Ensure object index is ready before fetching individual recipes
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

          // Build compact variant metadata for the off-thread bake worker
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

          const entry = { baked, recipes };
          this.bakedCache.set(key, entry);
          if (this.bakedCache.size > PLACEMENT_CACHE_MAX) {
            const oldest = this.bakedCache.keys().next().value as string | undefined;
            if (oldest !== undefined) this.bakedCache.delete(oldest);
          }
          this.debug.chunksLoaded++;
          this.debug.placements += baked.totalPlacements;
          return entry;
        })
        .catch((err) => {
          console.warn(`[part2] chunk ${key} (${zone.id}) failed to load`, err);
          return null;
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
   * aPbr (roughness, metalness, texLayer, 0), and aEmissive (r, g, b).
   */
  private getOrBuildRecipeGeo(recipe: PlaceableRecipe, lod: Lod): CachedRecipeGeo {
    const key = `${recipe.id}|lod${lod}`;
    const hit = this.geoCache.get(key);
    if (hit) {
      // Refresh true-LRU order
      this.geoCache.delete(key);
      this.geoCache.set(key, hit);
      this.debug.geoCacheHits++;
      return hit;
    }
    this.debug.geoCacheMisses++;

    const ev = evaluateGeometry(recipe, lod);
    const byBucket: Record<
      Part2Bucket,
      { pos: number[]; nor: number[]; uv: number[]; col: number[]; pbr: number[]; em: number[]; idx: number[] }
    > = {
      opaque: { pos: [], nor: [], uv: [], col: [], pbr: [], em: [], idx: [] },
      cutout: { pos: [], nor: [], uv: [], col: [], pbr: [], em: [], idx: [] },
      transparent: { pos: [], nor: [], uv: [], col: [], pbr: [], em: [], idx: [] },
    };

    const texIds = new Set<string>();

    const hasVariants = (recipe.variants?.length ?? 0) > 0;
    for (const part of ev.parts) {
      const spec = recipe.materials[part.mat] ?? {};
      const bucket = bucketForMaterial(spec);
      const dst = byBucket[bucket];

      // For variant-enabled recipes, material 0 keeps white vertex color so
      // BatchedMesh instanceColor supplies the exact base or variant color
      // without double-darkening.
      if (hasVariants && part.mat === 0) {
        _tmpColor.setRGB(1, 1, 1);
      } else {
        _tmpColor.set(spec.color ?? "#ffffff");
      }
      const cr = _tmpColor.r;
      const cg = _tmpColor.g;
      const cb = _tmpColor.b;

      const rough = spec.roughness ?? 0.85;
      const metal = spec.metalness ?? 0.0;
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
        dst.pbr.push(rough, metal, texLayer, 0);
        dst.em.push(er, eg, eb);
      }
      for (let ii = 0; ii < part.indices.length; ii++) {
        dst.idx.push(vBase + part.indices[ii]);
      }
    }

    const buckets: Partial<Record<Part2Bucket, THREE.BufferGeometry>> = {};
    for (const b of ["opaque", "cutout", "transparent"] as Part2Bucket[]) {
      const d = byBucket[b];
      if (d.idx.length === 0) continue;
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(d.pos), 3));
      g.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(d.nor), 3));
      g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(d.uv), 2));
      g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(d.col), 3));
      g.setAttribute("aPbr", new THREE.BufferAttribute(new Float32Array(d.pbr), 4));
      g.setAttribute("aEmissive", new THREE.BufferAttribute(new Float32Array(d.em), 3));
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
      if (entry.refCount > 0) continue; // NEVER dispose geometry referenced by a live chunk
      for (const g of Object.values(entry.buckets)) g?.dispose();
      this.geoCache.delete(k);
      this.debug.geoCacheEvictions++;
    }
    this.debug.geoCacheSize = this.geoCache.size;
  }

  /**
   * Build 1 THREE.BatchedMesh per (layer × alphaBucket) for a chunk.
   * Each unique recipe geometry is stored ONCE in the BatchedMesh; all
   * instances reference it via addInstance(geoId) with pre-baked worker
   * matrices and variant tint colors.
   */
  private buildBatchedMeshesForLayer(
    job: PendingUpload,
    layerData: BakedChunkResult["layers"][number],
  ): THREE.BatchedMesh[] {
    const out: THREE.BatchedMesh[] = [];
    const castShadowBase = job.ring === 1;
    {
      const layer = layerData.layer;
      const visible = this.layerVisible(layer);
      const [sx, sy, sz, sr] = layerData.sphere;

      for (const bucket of ["opaque", "cutout", "transparent"] as Part2Bucket[]) {
        // Pass 1: count total unique vertices, indices, and instances for this (layer, bucket)
        let maxVerts = 0;
        let maxIndices = 0;
        let maxInstances = 0;
        const activeGroups: Array<{
          geoEntry: CachedRecipeGeo;
          geo: THREE.BufferGeometry;
          count: number;
          matrices: Float32Array;
          colors: Float32Array;
        }> = [];

        for (const grp of layerData.groups) {
          const recipe = job.recipes.get(grp.recipeId);
          if (!recipe) continue;
          const geoEntry = this.getOrBuildRecipeGeo(recipe, job.lod);
          const geo = geoEntry.buckets[bucket];
          if (!geo) continue;
          const posAttr = geo.getAttribute("position");
          const idxAttr = geo.getIndex();
          if (!posAttr || !idxAttr) continue;

          maxVerts += posAttr.count;
          maxIndices += idxAttr.count;
          maxInstances += grp.count;
          activeGroups.push({
            geoEntry,
            geo,
            count: grp.count,
            matrices: grp.matrices,
            colors: grp.colors,
          });
        }

        if (maxInstances === 0 || maxVerts === 0 || maxIndices === 0) continue;

        const mat = this.atlas.materials[bucket];
        const bm = new THREE.BatchedMesh(maxInstances, maxVerts, maxIndices, mat);
        bm.name = `p2:${job.key}:${layer}:${bucket}:r${job.ring}`;
        // Chunk-level frustum culling only — avoids per-frame CPU loop over thousands of instances
        bm.perObjectFrustumCulled = false;
        bm.sortObjects = false;
        bm.frustumCulled = true;

        const retainedGeoKeys: string[] = [];
        const retainedTexIds: string[] = [];

        for (const ag of activeGroups) {
          const geoId = bm.addGeometry(ag.geo);
          ag.geoEntry.refCount++;
          retainedGeoKeys.push(ag.geoEntry.key);
          for (const tid of ag.geoEntry.texIds) {
            this.atlas.acquireLayer(tid, true);
            retainedTexIds.push(tid);
          }

          for (let k = 0; k < ag.count; k++) {
            const instId = bm.addInstance(geoId);
            _tmpMat4.fromArray(ag.matrices, k * 16);
            bm.setMatrixAt(instId, _tmpMat4);
            const ci = k * 3;
            _tmpColor.setRGB(ag.colors[ci], ag.colors[ci + 1], ag.colors[ci + 2]);
            bm.setColorAt(instId, _tmpColor);
          }
        }

        const sphere = new THREE.Sphere(new THREE.Vector3(sx, sy, sz), sr);
        bm.boundingSphere = sphere;
        bm.geometry.boundingSphere = sphere.clone();

        bm.userData.layer = layer;
        bm.userData.part2 = true;
        bm.userData.part2GeoKeys = retainedGeoKeys;
        bm.userData.part2TexIds = retainedTexIds;
        bm.castShadow = castShadowBase && layer !== "trees" && bucket !== "transparent";
        bm.receiveShadow = true;
        bm.visible = visible;

        out.push(bm);
      }
    }

    return out;
  }

  private syncAtlasDebug(): void {
    const st = this.atlas.stats();
    this.debug.texAtlasLayers = st.usedLayers;
    this.debug.texAtlasLoaded = st.loadedLayers;
    this.debug.texAtlasCapacity = st.maxLayers;
    this.debug.texAtlasVramMb = st.vramMb;
    this.debug.geoCacheSize = this.geoCache.size;
  }

  dispose(): void {
    this.disposed = true;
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
