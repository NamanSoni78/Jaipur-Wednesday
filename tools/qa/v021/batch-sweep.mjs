#!/usr/bin/env node
// Node 22.15+ CPU fixture for the real loader, WASM worker, culling + disposal.
// No WebGL rendering. Exercise the exact page layout without browser scheduling.
import { readFile } from "node:fs/promises";
import { readFileSync } from "node:fs";
import { registerHooks } from "node:module";
import { pathToFileURL, fileURLToPath } from "node:url";
import { resolve } from "node:path";
import { strict as assert } from "node:assert";
import ts from "typescript";
import * as THREE from "three";
import { all } from "./poses.mjs";

const source = pathToFileURL(resolve("src") + "/").href;
registerHooks({
  resolve(specifier, ctx, next) {
    if (specifier.startsWith("@/")) specifier = source + specifier.slice(2);
    if (ctx.parentURL?.startsWith(source) && specifier.startsWith("."))
      specifier = new URL(specifier, ctx.parentURL).href;
    if (specifier.startsWith(source) && !/\.[tj]s$/.test(specifier)) specifier += ".ts";
    return next(specifier, ctx);
  },
  load(url, ctx, next) {
    if (!url.startsWith(source) || !url.endsWith(".ts")) return next(url, ctx);
    const fileName = fileURLToPath(url);
    const output = ts.transpileModule(readFileSync(fileName, "utf8"), {
      fileName,
      compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
    });
    return { format: "module", shortCircuit: true, source: output.outputText };
  },
});

const kernel = await import("../../../src/wasm/pkg/jw_chunk.js");
kernel.initSync({ module: await readFile("src/wasm/pkg/jw_chunk_bg.wasm") });
let current;
globalThis.self = {
  postMessage(data) {
    current.onmessage({ data });
  },
};
globalThis.Worker = class {
  constructor(url) {
    assert.ok(url.href.endsWith("packed.worker.ts"));
    current = this;
  }
  postMessage(data) {
    self.onmessage({ data });
  }
  terminate() {}
};
await import("../../../src/wasm/packed.worker.ts");
const { PackedCity } = await import("../../../src/game/objects/packedCity.ts");
const { Part2Loader } = await import("../../../src/game/objects/part2Loader.ts");
const { QUALITY_TIERS } = await import("../../../src/engine/types.ts");
const packs = JSON.parse(await readFile("rust/baked/manifest.json", "utf8"));
const renderer = {
  extensions: { has: () => true },
  getContext() {
    return { getParameter: () => 2048 };
  },
};
globalThis.fetch = async (raw) => {
  const url = new URL(raw, "http://localhost");
  if (url.pathname.startsWith("/jw/")) {
    assert.equal(Number(url.searchParams.get("g")), packs.generation);
    const bytes = await readFile("rust/baked/" + url.pathname.slice(4) + ".gz");
    return new Response(bytes, { headers: { "content-type": "application/gzip" } });
  }
  assert.ok(url.pathname.startsWith("/world/") || url.pathname.startsWith("/assets/"));
  return new Response(await readFile("public" + url.pathname));
};
const presets = (process.env.TIERS || "high").split(",");
const shots = all.filter(
  (s) =>
    s.period === "day" && s.tier === "high" && !s.close && new RegExp(process.env.PICK || ".").test(s.name),
);
for (const tier of presets)
  for (const s of shots) {
    const {
      pos: [x, z],
      alt: y,
      heading,
      pitch,
    } = s.params;
    const quality = QUALITY_TIERS[tier];
    const distance = Number(process.env.RD || 800) || quality.renderDistance;
    const camera = new THREE.PerspectiveCamera(55, 16 / 9, 0.4, 9500);
    camera.position.set(x, y, z);
    camera.rotation.set((pitch * Math.PI) / 180, (-heading * Math.PI) / 180, 0, "YXZ");
    const scene = new THREE.Scene();
    const city = await PackedCity.open(renderer, { packs, wasm: true, compressed: true }, tier === "potato");
    assert.ok(city?.arrays);
    const loader = new Part2Loader(() => true, quality, city);
    await loader.init();
    const started = performance.now();
    const inner = [
      0,
      0,
      Math.min(quality.r1MaxM, Math.max(290, distance * 0.6)),
      Math.min(quality.r2MaxM, Math.max(290, distance * 0.85)),
    ];
    const entries = [];
    for (let i = 0; i < 20; i++)
      for (let j = 0; j < 20; j++) {
        const d = Math.hypot(-3800 + i * 400 - x, -3800 + j * 400 - z);
        if (d > distance) continue;
        const ring =
          d <= Math.min(quality.r1MaxM, distance * 0.6)
            ? 1
            : d <= Math.min(quality.r2MaxM, distance * 0.85)
              ? 2
              : 3;
        const root = new THREE.Group();
        entries.push({ i, j, d, ring, root });
        scene.add(root);
      }
    entries.sort((a, b) => a.d - b.d);
    let passes = 0,
      assemblyMs = 0;
    function drain() {
      const start = performance.now();
      loader.processUploads(5, x, z);
      assemblyMs += performance.now() - start;
      passes++;
      if (passes > 2000) throw Error("Upload queue stuck");
    }
    for (let k = 0; k < entries.length; k += 6) {
      const run = entries.slice(k, k + 6);
      await Promise.all(
        run.map(({ root, i, j, ring }) =>
          loader.attachChunkGroup(
            root,
            i,
            j,
            ring,
            undefined,
            process.env.FULL ? 0 : Math.max(0, inner[ring] - 80),
          ),
        ),
      );
      while (loader.debug.uploadQueueDepth) drain();
    }
    city.visibility.update(camera, quality.lodBias);
    const elapsed = performance.now() - started;
    function measure() {
      let tris = 0,
        draws = 0,
        vertices = 0,
        bytes = 0,
        instances = 0;
      for (const { root } of entries)
        for (const bm of root.children) {
          if (!bm.isBatchedMesh) continue;
          const g = bm.geometry;
          bytes += g.index.array.byteLength;
          vertices += g.attributes.position.count;
          for (const attr of Object.values(g.attributes)) bytes += attr.array.byteLength;
          let active = 0;
          for (let i = 0; i < bm.instanceCount; i++) {
            if (!bm.getVisibleAt(i)) continue;
            const range = bm.getGeometryRangeAt(bm.getGeometryIdAt(i));
            tris += range.indexCount / 3;
            active++;
          }
          assert.equal(bm.visible, active > 0);
          if (active) draws++;
          instances += active;
        }
      assert.equal(instances, city.visibility.visible);
      return { tris, draws, instances, vertices, MiB: +(bytes / 1048576).toFixed(2) };
    }
    const initial = measure();
    const motion = [];
    for (let i = 0; i < 24; i++) {
      camera.rotation.y += 0.01;
      camera.position.x += 1;
      city.visibility.update(camera, quality.lodBias);
      motion.push(city.visibility.lastMs);
    }
    const moved = measure();
    const stats = loader.debug;
    assert.equal(stats.fallbacks, 0);
    assert.ok(initial.tris > 0 && moved.tris > 0);
    assert.equal(stats.chunksLoaded, entries.length);
    console.log(
      JSON.stringify({
        area: s.area,
        tier,
        distance,
        initial,
        moved,
        placements: stats.placements,
        residentInstances: city.visibility.count,
        batches: stats.activeBatchedMeshes,
        passes,
        assemblyMs: Math.round(assemblyMs),
        elapsed: Math.round(elapsed),
        wasm: Math.round(city.totalWasmMs),
        cullMedian: +motion.sort((a, b) => a - b)[12].toFixed(3),
        heap: Math.round(process.memoryUsage().heapUsed / 1048576),
      }),
    );
    for (const { root } of entries) {
      loader.onGroupDisposed(root);
      for (const batch of root.children) batch.dispose();
      root.removeFromParent();
    }
    assert.equal(stats.activeBatchedMeshes, 0);
    assert.equal(city.visibility.count, 0);
    assert.equal(city.visibility.visible, 0);
    loader.dispose();
  }
