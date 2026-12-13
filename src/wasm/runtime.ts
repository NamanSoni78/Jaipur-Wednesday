/** Optional generated delivery data. The raw catalog is always usable. */
export interface ArraySchedule {
  edge: 64 | 128;
  names: string[];
  mips: number[];
  bytes: number;
}
export interface TileSchedule {
  item: 512 | 513;
  edge: 512;
  layers: number;
  bytes: number;
  mips: number[];
}
export interface PackManifest {
  version: 1;
  generation: number;
  pageSize: number;
  recipes: number;
  chunks: string[];
  textures: ArraySchedule[];
  terrain?: { color: TileSchedule; normals: TileSchedule } | null;
}
export interface Delivery {
  packs: PackManifest | null;
  heroes: string[] | null;
  wasm: boolean;
  compressed: boolean;
}

export async function getDelivery(): Promise<Delivery> {
  const params = new URLSearchParams(location.search);
  const wasm = params.get("wasm") !== "0" && typeof WebAssembly !== "undefined";
  const compressed = params.get("png") !== "1";
  try {
    const response = await fetch("/jw/manifest", { cache: "no-store", signal: AbortSignal.timeout(8000) });
    if (!response.ok) throw new Error("Delivery index unavailable");
    const result = (await response.json()) as Pick<Delivery, "packs" | "heroes">;
    return {
      packs: wasm && result.packs?.version === 1 ? result.packs : null,
      heroes: result.heroes,
      wasm,
      compressed,
    };
  } catch {
    return { packs: null, heroes: null, wasm, compressed };
  }
}

export async function requestAsset(name: string, generation: number): Promise<Uint8Array> {
  const response = await fetch("/jw/" + name + ".jw?g=" + generation, { signal: AbortSignal.timeout(20000) });
  if (response.status !== 200) throw Error("Unavailable delivery pack " + name);
  // App Route responses may drop Content-Encoding in production. Transport
  // .jw.gz as a gzip file explicitly and stream its inflated JWPK payload.
  if (!response.body) throw Error("Empty delivery pack " + name);
  const body = response.headers.get("content-type")?.startsWith("application/gzip")
    ? response.body.pipeThrough(new DecompressionStream("gzip"))
    : response.body;
  return new Uint8Array(await new Response(body).arrayBuffer());
}

async function initKernel() {
  const module = await import("./pkg/jw_chunk.js");
  await module.default();
  return module;
}
let kernel: ReturnType<typeof initKernel> | undefined;
export function loadKernel() {
  return (kernel ??= initKernel());
}
