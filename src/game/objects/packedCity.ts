import * as THREE from "three";
import { BatchVisibility } from "./batchVisibility";
import {
  loadKernel,
  requestAsset,
  type ArraySchedule,
  type Delivery,
  type PackManifest,
} from "@/wasm/runtime";
import type { Reply, Work } from "@/wasm/messages";
import type { PlaceableRecipe, Vec3 } from "./types";
import type { BakedChunkResult, BakedLayerChunk, BakedRecipeGroup } from "./part2Worker";
import type { Part2Bucket } from "./part2Atlas";
import type { Lod } from "./interpreter";

export interface PackedRecipe extends Pick<
  PlaceableRecipe,
  "id" | "category" | "bbox" | "tags" | "materials" | "anchors"
> {
  styleBase: number;
  hasVariants: boolean;
  slab: Vec3 | null;
}
export type RenderRecipe = PackedRecipe | PlaceableRecipe;
export type Buckets = Partial<Record<Part2Bucket, THREE.BufferGeometry>>;
const buckets = ["opaque", "cutout", "transparent"] as const;
const layers = ["buildings", "roads", "trees", "lights"] as const;

export interface TextureArrays {
  regular: THREE.CompressedArrayTexture;
  large: THREE.CompressedArrayTexture;
  slots: Map<string, number>;
  bytes: number;
}

function compressedArray(schedule: ArraySchedule, ktx: Uint8Array, skip: number) {
  const view = new DataView(ktx.buffer, ktx.byteOffset, ktx.byteLength);
  const depth = view.getUint32(32, true);
  if (
    depth !== schedule.names.length ||
    view.getUint32(40, true) !== schedule.mips.length ||
    view.getUint32(44, true) !== 0 ||
    view.getUint32(36, true) !== 1
  ) {
    throw Error("Invalid KTX2 array descriptor");
  }
  const levels = [];
  let size = 0;
  for (let i = skip; i < schedule.mips.length; i++) {
    const offset = Number(view.getBigUint64(80 + 24 * i, true));
    const length = Number(view.getBigUint64(88 + 24 * i, true));
    const width = schedule.edge >> i;
    if (
      !width ||
      offset % 16 ||
      length !== schedule.mips[i] ||
      length !== Math.ceil(width / 4) ** 2 * 16 * depth ||
      offset + length > ktx.byteLength
    )
      throw Error("Invalid BC7 mip span");
    const pixels = ktx.subarray(offset, offset + length);
    levels.push({ data: skip ? pixels.slice() : pixels, width, height: width });
    size += length;
  }
  const edge = schedule.edge >> skip;
  const texture = new THREE.CompressedArrayTexture(levels, edge, edge, depth, THREE.RGBA_BPTC_Format);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  texture.minFilter = THREE.LinearMipmapLinearFilter;
  texture.magFilter = THREE.LinearFilter;
  texture.generateMipmaps = false;
  texture.needsUpdate = true;
  return { texture, size };
}

async function loadArrays(
  renderer: THREE.WebGLRenderer,
  packs: PackManifest,
  potato: boolean,
): Promise<TextureArrays | undefined> {
  if (!renderer.extensions.has("EXT_texture_compression_bptc")) return;
  const gl = renderer.getContext() as WebGL2RenderingContext;
  const max = gl.getParameter(gl.MAX_ARRAY_TEXTURE_LAYERS);
  if (packs.textures.some((t) => t.names.length > max)) return;
  const kernel = await loadKernel();
  const slots = new Map<string, number>();
  const [regular, large] = await Promise.all(
    ([64, 128] as const).map(async (edge) => {
      const schedule = packs.textures.find((t) => t.edge === edge);
      if (!schedule) throw Error("Missing texture array");
      const data = await requestAsset("a" + edge, packs.generation);
      const ktx = kernel.decode_atlas(data, packs.generation, edge);
      for (let i = 1; i < schedule.names.length; i++) slots.set(schedule.names[i], edge === 64 ? i : -i);
      return compressedArray(schedule, ktx, potato ? 1 : 0);
    }),
  );
  return { regular: regular.texture, large: large.texture, slots, bytes: regular.size + large.size };
}

/** Views retain the single buffer transferred by the worker. */
class Cursor {
  private at = 0;
  private readonly view: DataView;
  constructor(private readonly data: Uint8Array) {
    this.view = new DataView(data.buffer, data.byteOffset, data.byteLength);
  }
  word(): number {
    const value = this.view.getUint32(this.at, true);
    this.at += 4;
    return value;
  }
  floats(count: number): Float32Array {
    const values = new Float32Array(this.data.buffer, this.data.byteOffset + this.at, count);
    this.at += count * 4;
    return values;
  }
  shorts(count: number): Uint16Array {
    const values = new Uint16Array(this.data.buffer, this.data.byteOffset + this.at, count);
    this.at += (count + (count % 2)) * 2;
    return values;
  }
  indices(count: number): Uint32Array {
    const values = new Uint32Array(this.data.buffer, this.data.byteOffset + this.at, count);
    this.at += count * 4;
    return values;
  }
  finish() {
    if (this.at !== this.data.byteLength) throw Error("Mismatched delivery buffer");
  }
}

export function unpackMeshes(data: Uint8Array): Map<number, Buckets> {
  const c = new Cursor(data);
  const output = new Map<number, Buckets>();
  const count = c.word();
  for (let i = 0; i < count; i++) {
    const id = c.word(),
      n = c.word();
    const result: Buckets = {};
    for (let j = 0; j < n; j++) {
      const policy = buckets[c.word()],
        v = c.word(),
        k = c.word();
      const geometry = new THREE.BufferGeometry();
      geometry.setAttribute("position", new THREE.BufferAttribute(c.floats(v * 3), 3));
      geometry.setAttribute("normal", new THREE.BufferAttribute(c.floats(v * 3), 3));
      geometry.setAttribute("uv", new THREE.BufferAttribute(c.floats(v * 2), 2));
      geometry.setAttribute("aStyle", new THREE.BufferAttribute(c.shorts(v), 1));
      geometry.setIndex(new THREE.BufferAttribute(c.indices(k), 1));
      result[policy] = geometry;
    }
    output.set(id, result);
  }
  c.finish();
  return output;
}

export function unpackChunk(key: string, reply: Reply, catalog: PackedRecipe[]): BakedChunkResult {
  const c = new Cursor(reply.bytes!);
  const totalPlacements = c.word();
  const result: BakedLayerChunk[] = [];
  const count = c.word();
  for (let i = 0; i < count; i++) {
    const layer = layers[c.word()],
      quadrant = c.word() | 0,
      n = c.word();
    const center = c.floats(4);
    const groups: BakedRecipeGroup[] = [];
    let totalInstances = 0;
    for (let j = 0; j < n; j++) {
      const index = c.word(),
        instances = c.word();
      const recipeId = catalog[index].id;
      const matrices = c.floats(instances * 16),
        colors = c.floats(instances * 3);
      groups.push({ recipeId, count: instances, matrices, colors });
      totalInstances += instances;
    }
    result.push({
      layer,
      quadrant,
      totalInstances,
      groups,
      sphere: [center[0], center[1], center[2], center[3]],
    });
  }
  c.finish();
  return { key, totalPlacements, bakeMs: reply.wasmMs, layers: result };
}

interface Pending {
  resolve: (reply: Reply) => void;
  reject: (err: Error) => void;
  timer: ReturnType<typeof setTimeout>;
}

export class PackedCity {
  readonly recipes = new Map<string, PackedRecipe>();
  readonly indices = new Map<string, number>();
  private readonly chunkIds = new Map<string, number>();
  private readonly pending = new Map<number, Pending>();
  private readonly geometryRequests = new Map<number, Promise<Buckets>>();
  private serial = 0;
  private closed = false;
  private readonly worker: Worker;
  private catalog: PackedRecipe[] = [];
  arrays?: TextureArrays;
  visibility?: BatchVisibility;
  pageBytes = 0;
  lastWasmMs = 0;
  totalWasmMs = 0;
  lastWorkerMs = 0;
  get queueDepth() {
    return this.pending.size;
  }

  private constructor(private readonly manifest: PackManifest) {
    this.worker = new Worker(new URL("../../wasm/packed.worker.ts", import.meta.url), {
      type: "module",
      name: "jw-pack",
    });
    this.worker.onmessage = ({ data }: MessageEvent<Reply>) => {
      const pending = this.pending.get(data.id);
      if (!pending) return;
      this.pending.delete(data.id);
      clearTimeout(pending.timer);
      this.pageBytes = data.pageBytes;
      this.lastWasmMs = data.wasmMs;
      this.totalWasmMs += data.wasmMs;
      this.lastWorkerMs = data.workerMs;
      if (data.error) pending.reject(new Error(data.error));
      else pending.resolve(data);
    };
    this.worker.onerror = () => this.stop();
    this.worker.onmessageerror = () => this.stop();
  }

  static async open(
    renderer: THREE.WebGLRenderer,
    delivery: Delivery,
    potato: boolean,
  ): Promise<PackedCity | undefined> {
    const { packs } = delivery;
    if (!packs || typeof Worker === "undefined") return;
    let city: PackedCity | undefined;
    try {
      city = new PackedCity(packs);
      const [data, kernel, arrays] = await Promise.all([
        requestAsset("catalog", packs.generation),
        loadKernel(),
        delivery.compressed
          ? loadArrays(renderer, packs, potato).catch((e) => {
              console.warn("[JW] PNG fallback", e);
              return undefined;
            })
          : undefined,
        city.submit({
          kind: "init",
          generation: packs.generation,
          pageSize: packs.pageSize,
          budget: (potato ? 24 : 56) * 1048576,
        }),
      ]);
      city.arrays = arrays;
      city.visibility = new BatchVisibility(new kernel.Visibility());
      city.catalog = JSON.parse(new TextDecoder().decode(kernel.decode_catalog(data, packs.generation)));
      if (city.catalog.length !== packs.recipes) throw Error("Catalog count mismatch");
      for (const [i, r] of city.catalog.entries()) {
        city.recipes.set(r.id, r);
        city.indices.set(r.id, i);
      }
      for (const [i, key] of packs.chunks.entries()) city.chunkIds.set(key, i);
      return city;
    } catch (e) {
      city?.dispose();
      console.warn("[JW] JSON fallback", e);
    }
  }

  private submit(job: Work): Promise<Reply> {
    if (this.closed) return Promise.reject(new Error("Pack worker unavailable"));
    const id = ++this.serial;
    return new Promise<Reply>((resolve, reject) => {
      const timer = setTimeout(
        () => {
          this.pending.delete(id);
          reject(new Error("Pack worker timeout"));
        },
        job.kind === "init" ? 15000 : 60000,
      );
      this.pending.set(id, { resolve, reject, timer });
      this.worker.postMessage({ id, job });
    });
  }

  async chunk(key: string): Promise<BakedChunkResult> {
    const index = this.chunkIds.get(key);
    if (index === undefined) throw Error("Unknown chunk " + key);
    return unpackChunk(key, await this.submit({ kind: "chunk", index, key }), this.catalog);
  }

  /** Consolidate same-page requests and share in-flight work across adjacent chunks. */
  async meshes(recipes: PackedRecipe[], lod: Lod): Promise<Map<string, Buckets>> {
    const byPage = new Map<number, number[]>();
    for (const recipe of recipes) {
      const index = this.indices.get(recipe.id)!;
      const key = lod * this.catalog.length + index;
      if (this.geometryRequests.has(key)) continue;
      const page = Math.floor(index / this.manifest.pageSize);
      const group = byPage.get(page);
      if (group) group.push(index);
      else byPage.set(page, [index]);
    }
    for (const [page, ids] of byPage) {
      const result = this.submit({ kind: "geometry", page, lod, indices: Uint32Array.from(ids) }).then(
        (reply) => unpackMeshes(reply.bytes!),
      );
      for (const index of ids) {
        const key = lod * this.catalog.length + index;
        const request = result
          .then((batch) => batch.get(index)!)
          .finally(() => this.geometryRequests.delete(key));
        this.geometryRequests.set(key, request);
      }
    }
    const out = new Map<string, Buckets>();
    await Promise.all(
      recipes.map(async (recipe) => {
        const key = lod * this.catalog.length + this.indices.get(recipe.id)!;
        out.set(recipe.id, (await this.geometryRequests.get(key))!);
      }),
    );
    return out;
  }

  private stop() {
    if (this.closed) return;
    this.closed = true;
    this.worker.terminate();
    for (const pending of this.pending.values()) {
      clearTimeout(pending.timer);
      pending.reject(new Error("Pack worker stopped"));
    }
    this.pending.clear();
    this.geometryRequests.clear();
  }

  dispose() {
    this.stop();
    this.visibility?.dispose();
    this.arrays?.regular.dispose();
    this.arrays?.large.dispose();
    this.recipes.clear();
    this.indices.clear();
    this.catalog = [];
  }
}
