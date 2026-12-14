import { loadKernel, requestAsset } from "./runtime";
import type { MeshPage, Residency } from "./pkg/jw_chunk";
import type { Reply, RequestMessage } from "./messages";

const worker = self as unknown as {
  onmessage: (event: MessageEvent<RequestMessage>) => void;
  postMessage: (message: Reply, transfer: Transferable[]) => void;
};
const queue: RequestMessage[] = [];
const pages = new Map<number, { page: MeshPage; bytes: number }>();
const downloading = new Map<number, Promise<Uint8Array>>();
let active = 0;
let generation = 0;
let budget = 0;
let pageBytes = 0;
let pageSize = 0;
let residency: Residency | undefined;

function openPage(key: number, data: Uint8Array, module: Awaited<ReturnType<typeof loadKernel>>) {
  const hit = pages.get(key);
  if (hit) {
    pages.delete(key);
    pages.set(key, hit);
    return hit.page;
  }
  while (pageBytes + data.length > budget && pages.size > 0) {
    const oldest = pages.keys().next().value!;
    const old = pages.get(oldest)!;
    old.page.free();
    pages.delete(oldest);
    pageBytes -= old.bytes;
  }
  const page = new module.MeshPage(data, generation, key);
  pages.set(key, { page, bytes: data.length });
  pageBytes += data.length;
  return page;
}

async function processJob({ id, job }: RequestMessage) {
  const begin = performance.now();
  const reply: Reply = { id, wasmMs: 0, workerMs: 0, pageBytes };
  const transfer: Transferable[] = [];
  try {
    const kernel = await loadKernel();
    let data: Uint8Array;
    let start: number;
    if (job.kind === "init") {
      generation = job.generation;
      budget = job.budget;
      pageSize = job.pageSize;
      start = begin;
      data = new Uint8Array(0);
    } else if (job.kind === "bounds") {
      start = performance.now();
      residency?.free();
      residency = new kernel.Residency(job.boxes);
      data = new Uint8Array(0);
    } else if (job.kind === "chunk") {
      const pack = await requestAsset(job.key, generation);
      start = performance.now();
      const [i, j] = job.key.slice(1).split("_").map(Number);
      if (residency && Number.isFinite(i + j)) {
        data = residency.chunk(pack, generation, job.index, i * 400 - 3800, j * 400 - 3800);
        reply.hasReach = true;
      } else data = kernel.decode_chunk(pack, generation, job.index);
    } else {
      const key = job.lod * 65536 + job.page;
      if (!job.indices.every((id) => Math.floor(id / pageSize) === job.page)) {
        throw Error("Wrong mesh page");
      }
      let bytes = new Uint8Array(0) as Uint8Array;
      if (!pages.has(key)) {
        let promise = downloading.get(key);
        if (!promise) {
          promise = requestAsset("m" + job.lod + "_" + job.page, generation).finally(() =>
            downloading.delete(key),
          );
          downloading.set(key, promise);
        }
        bytes = await promise;
      }
      start = performance.now();
      // No awaits between lookup, synchronous WASM assembly and copying the
      // output. A parallel request cannot evict a page under an active call.
      data = openPage(key, bytes, kernel).build(job.indices);
    }
    reply.wasmMs = performance.now() - start;
    reply.bytes = data;
    transfer.push(data.buffer);
  } catch (error) {
    reply.error = String(error);
  }
  reply.workerMs = performance.now() - begin;
  reply.pageBytes = pageBytes;
  worker.postMessage(reply, transfer);
}

function pump() {
  while (active < 6 && queue.length) {
    active++;
    const message = queue.shift()!;
    void processJob(message).finally(() => {
      active--;
      pump();
    });
  }
}
worker.onmessage = ({ data }) => {
  queue.push(data);
  pump();
};
