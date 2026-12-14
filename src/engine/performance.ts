import type { Part2Debug } from "../game/objects/part2Loader";

// Allocation sizes requested by WebGL, including mip levels. They exclude
// driver padding, CPU copies and browser backing stores. Development only.
const stride: Record<number, number> = {
  33321: 1,
  33323: 2,
  32849: 3,
  32856: 4,
  35907: 4,
  35905: 3,
  33325: 2,
  33326: 4,
  33327: 4,
  33328: 8,
  33334: 4,
  34842: 8,
  34836: 16,
  34843: 6,
  34837: 12,
  33189: 2,
  33190: 4,
  36012: 4,
  35056: 4,
  36168: 1,
  6402: 4,
  6408: 4,
  6407: 3,
  36492: 1,
  36493: 1,
};
const MiB = 1048576;
const round = (n: number) => Math.round(n * 10) / 10;

function trackStorage(gl: WebGL2RenderingContext) {
  const ledger = new WeakMap<object, number>();
  const bytes = { geometry: 0, texture: 0, target: 0 };
  const undo: (() => void)[] = [];
  function replace(kind: keyof typeof bytes, handle: object | null, n: number) {
    if (!handle) return;
    bytes[kind] += n - (ledger.get(handle) ?? 0);
    if (n) ledger.set(handle, n);
    else ledger.delete(handle);
  }
  // Inspect only storage changes. No wrapper on bind, draw, subdata or uniform calls.
  function on(name: keyof WebGL2RenderingContext, record: (args: number[]) => void) {
    const fn = gl[name] as (...args: number[]) => unknown;
    const local = Object.getOwnPropertyDescriptor(gl, name);
    Object.defineProperty(gl, name, {
      configurable: true,
      writable: true,
      value: function (...args: number[]) {
        const result = fn.apply(gl, args);
        record(args);
        return result;
      },
    });
    undo.push(() => {
      if (local) Object.defineProperty(gl, name, local);
      else Reflect.deleteProperty(gl, name);
    });
  }
  on("bufferData", ([target, raw, , offset, count]) => {
    if (target !== gl.ARRAY_BUFFER && target !== gl.ELEMENT_ARRAY_BUFFER) return;
    const binding = target === gl.ARRAY_BUFFER ? gl.ARRAY_BUFFER_BINDING : gl.ELEMENT_ARRAY_BUFFER_BINDING;
    const data = raw as unknown as { byteLength: number; BYTES_PER_ELEMENT: number } | number;
    const length =
      typeof data === "number"
        ? data
        : count
          ? count * data.BYTES_PER_ELEMENT
          : data.byteLength - (offset || 0) * (data.BYTES_PER_ELEMENT || 1);
    replace("geometry", gl.getParameter(binding), length);
  });
  function storage([target, levels, format, w, h, d = 1]: number[]) {
    const binding =
      target === gl.TEXTURE_2D_ARRAY
        ? gl.TEXTURE_BINDING_2D_ARRAY
        : target === gl.TEXTURE_CUBE_MAP
          ? gl.TEXTURE_BINDING_CUBE_MAP
          : target === gl.TEXTURE_3D
            ? gl.TEXTURE_BINDING_3D
            : gl.TEXTURE_BINDING_2D;
    let size = 0;
    for (let level = 0; level < levels; level++) {
      size +=
        (format === 36492 || format === 36493
          ? Math.ceil(w / 4) * Math.ceil(h / 4) * 16
          : w * h * (stride[format] ?? 4)) * d;
      w = Math.max(1, w >> 1);
      h = Math.max(1, h >> 1);
      if (target === gl.TEXTURE_3D) d = Math.max(1, d >> 1);
    }
    replace("texture", gl.getParameter(binding), size * (target === gl.TEXTURE_CUBE_MAP ? 6 : 1));
  }
  on("texStorage2D", storage);
  on("texStorage3D", storage);
  on("renderbufferStorage", ([, f, w, h]) =>
    replace("target", gl.getParameter(gl.RENDERBUFFER_BINDING), w * h * (stride[f] ?? 4)),
  );
  on("renderbufferStorageMultisample", ([, n, f, w, h]) =>
    replace("target", gl.getParameter(gl.RENDERBUFFER_BINDING), Math.max(1, n) * w * h * (stride[f] ?? 4)),
  );
  on("deleteBuffer", ([v]) => replace("geometry", v as unknown as object, 0));
  on("deleteTexture", ([v]) => replace("texture", v as unknown as object, 0));
  on("deleteRenderbuffer", ([v]) => replace("target", v as unknown as object, 0));
  return {
    bytes,
    dispose() {
      for (const restore of undo) restore();
    },
  };
}

export function createFrameMeter(gl: WebGL2RenderingContext) {
  const memory = trackStorage(gl);
  const frames = new Float32Array(240);
  const ordered = new Float32Array(frames.length);
  let cursor = 0,
    count = 0,
    gcEvents = 0,
    heapDrops = 0,
    lastHeap = 0;
  const observer =
    typeof PerformanceObserver !== "undefined" && PerformanceObserver.supportedEntryTypes.includes("gc")
      ? new PerformanceObserver((list) => {
          gcEvents += list.getEntries().length;
        })
      : null;
  observer?.observe({ type: "gc" });
  return {
    frame(ms: number) {
      frames[cursor] = ms;
      cursor = (cursor + 1) % frames.length;
      if (count < frames.length) count++;
    },
    sample(p: Part2Debug, heap: number | null | undefined) {
      ordered.set(frames);
      ordered.subarray(0, count).sort();
      const percentile = (q: number) => round(ordered[Math.max(0, Math.ceil(q * count) - 1)]);
      if (heap != null) {
        if (lastHeap - heap > 4) heapDrops++;
        lastHeap = heap;
      }
      return {
        p50: percentile(0.5),
        p99: percentile(0.99),
        geometry: round(memory.bytes.geometry / MiB),
        texture: round(memory.bytes.texture / MiB),
        targets: round(memory.bytes.target / MiB),
        atlas: p.texAtlasVramMb,
        wasm: round(p.wasmMs),
        cull: round(p.cullMs),
        pages: round(p.workerPagesMb),
        queue: p.workerQueue,
        uploads: p.pendingBuilds + p.uploadQueueDepth,
        backend: p.backend,
        gc: observer ? gcEvents : null,
        heapDrops,
      };
    },
    dispose() {
      observer?.disconnect();
      memory.dispose();
    },
  };
}

export type FrameMetrics = ReturnType<ReturnType<typeof createFrameMeter>["sample"]>;
