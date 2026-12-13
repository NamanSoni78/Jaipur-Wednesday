/* tslint:disable */
/* eslint-disable */
export function cloud_field(seed: number): Uint8Array;
export function decode_chunk(bytes: Uint8Array, generation: number, item: number): Uint8Array;
export function decode_catalog(bytes: Uint8Array, generation: number): Uint8Array;
export function decode_atlas(bytes: Uint8Array, generation: number, item: number): Uint8Array;
export function evaluate_recipe(json: Uint8Array, lod: number): Uint8Array;
export class MeshPage {
  free(): void;
  constructor(bytes: Uint8Array, generation: number, item: number);
  build(ids: Uint32Array): Uint8Array;
  geometry(id: number): Uint8Array;
}
export class Residency {
  free(): void;
  constructor(sizes: Float32Array);
  chunk(bytes: Uint8Array, generation: number, item: number, x: number, z: number): Uint8Array;
}
export class Terrain {
  free(): void;
  constructor(raw: Uint8Array, res: number, side: number);
  ray(origin: Float64Array, direction: Float64Array, limit: number): number | undefined;
  /**
   * Inputs: xyz, rotation degrees, slab width/top/depth. Outputs: DEM,
   * triangle, pivot minus DEM, centre/min/max clearance in metres.
   */
  grade(queries: Float64Array): Float64Array;
  height(x: number, z: number): number;
  normal(x: number, z: number, r: number): Float64Array;
  average(x: number, z: number, width: number, n: number): number;
  lattice(intervals: number): Float32Array;
  surface(x: number, z: number, chunk: number, n: number): number;
  static from_pack(bytes: Uint8Array, generation: number): Terrain;
  road_mask(x0: number, z0: number, edge: number, boxes: Float64Array): Uint8Array;
}
export class Visibility {
  free(): void;
  add(id: number, data: Float32Array): void;
  constructor();
  remove(id: number): void;
  update(view: Float32Array): number;
  changes(): Uint32Array;
}

export type InitInput = RequestInfo | URL | Response | BufferSource | WebAssembly.Module;

export interface InitOutput {
  readonly memory: WebAssembly.Memory;
  readonly __wbg_meshpage_free: (a: number, b: number) => void;
  readonly __wbg_residency_free: (a: number, b: number) => void;
  readonly __wbg_terrain_free: (a: number, b: number) => void;
  readonly __wbg_visibility_free: (a: number, b: number) => void;
  readonly cloud_field: (a: number, b: number) => void;
  readonly decode_atlas: (a: number, b: number, c: number, d: number, e: number) => void;
  readonly decode_catalog: (a: number, b: number, c: number, d: number) => void;
  readonly decode_chunk: (a: number, b: number, c: number, d: number, e: number) => void;
  readonly evaluate_recipe: (a: number, b: number, c: number, d: number) => void;
  readonly meshpage_build: (a: number, b: number, c: number, d: number) => void;
  readonly meshpage_geometry: (a: number, b: number, c: number) => void;
  readonly meshpage_new: (a: number, b: number, c: number, d: number, e: number) => void;
  readonly residency_chunk: (a: number, b: number, c: number, d: number, e: number, f: number, g: number, h: number) => void;
  readonly residency_new: (a: number, b: number, c: number) => void;
  readonly terrain_average: (a: number, b: number, c: number, d: number, e: number) => number;
  readonly terrain_from_pack: (a: number, b: number, c: number, d: number) => void;
  readonly terrain_grade: (a: number, b: number, c: number, d: number) => void;
  readonly terrain_height: (a: number, b: number, c: number) => number;
  readonly terrain_lattice: (a: number, b: number, c: number) => void;
  readonly terrain_new: (a: number, b: number, c: number, d: number, e: number) => void;
  readonly terrain_normal: (a: number, b: number, c: number, d: number, e: number) => void;
  readonly terrain_ray: (a: number, b: number, c: number, d: number, e: number, f: number, g: number) => void;
  readonly terrain_road_mask: (a: number, b: number, c: number, d: number, e: number, f: number, g: number) => void;
  readonly terrain_surface: (a: number, b: number, c: number, d: number, e: number) => number;
  readonly visibility_add: (a: number, b: number, c: number, d: number, e: number) => void;
  readonly visibility_changes: (a: number, b: number) => void;
  readonly visibility_new: () => number;
  readonly visibility_remove: (a: number, b: number) => void;
  readonly visibility_update: (a: number, b: number, c: number, d: number) => void;
  readonly __wbindgen_add_to_stack_pointer: (a: number) => number;
  readonly __wbindgen_export_0: (a: number, b: number, c: number) => void;
  readonly __wbindgen_export_1: (a: number, b: number) => number;
}

export type SyncInitInput = BufferSource | WebAssembly.Module;
/**
* Instantiates the given `module`, which can either be bytes or
* a precompiled `WebAssembly.Module`.
*
* @param {{ module: SyncInitInput }} module - Passing `SyncInitInput` directly is deprecated.
*
* @returns {InitOutput}
*/
export function initSync(module: { module: SyncInitInput } | SyncInitInput): InitOutput;

/**
* If `module_or_path` is {RequestInfo} or {URL}, makes a request and
* for everything else, calls `WebAssembly.instantiate` directly.
*
* @param {{ module_or_path: InitInput | Promise<InitInput> }} module_or_path - Passing `InitInput` directly is deprecated.
*
* @returns {Promise<InitOutput>}
*/
export default function __wbg_init (module_or_path?: { module_or_path: InitInput | Promise<InitInput> } | InitInput | Promise<InitInput>): Promise<InitOutput>;
