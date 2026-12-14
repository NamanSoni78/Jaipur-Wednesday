// Shared by the standalone parity gate and the cold/resident CPU benchmark.
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { join } from "node:path";
import {
  initSync,
  MeshPage,
  Residency,
  decode_chunk,
  decode_catalog,
} from "../../../src/wasm/pkg/jw_chunk.js";

initSync({ module: readFileSync(new URL("../../../src/wasm/pkg/jw_chunk_bg.wasm", import.meta.url)) });

export function openPack(dir = "rust/baked") {
  const manifest = JSON.parse(readFileSync(join(dir, "manifest.json"), "utf8"));
  const { generation, pageSize } = manifest;
  const pack = (name) =>
    gunzipSync(readFileSync(join(dir, name + ".jw.gz")), { maxOutputLength: 129 * 1024 * 1024 });
  const catalog = JSON.parse(new TextDecoder().decode(decode_catalog(pack("catalog"), generation)));
  const bounds = new Residency(Float32Array.from(catalog.flatMap((r) => r.bbox)));
  const chunks = new Map(manifest.chunks.map((s, i) => [s, i]));
  return {
    manifest,
    catalog,
    pack,
    page: (lod, id) => new MeshPage(pack("m" + lod + "_" + id), generation, lod * 65536 + id),
    records: (lod, index) => Math.floor(index / pageSize) + 65536 * lod,
    decode: (key, bytes) => decode_chunk(bytes, generation, chunks.get(key)),
    resident: (key, bytes) => {
      const [i, j] = key.slice(1).split("_").map(Number);
      return bounds.chunk(bytes, generation, chunks.get(key), i * 400 - 3800, j * 400 - 3800);
    },
  };
}

// Independent byte layout for post-merge BatchedMesh vertex/index data.
export function mergedBytes(index, recipe, geometry, styleBase) {
  const buckets = [[], [], []];
  for (const part of geometry.parts) {
    const m = recipe.materials[part.mat];
    const bucket = (m?.alphaTest ?? 0) > 0 ? 1 : m?.transparent && (m.opacity ?? 1) < 0.99 ? 2 : 0;
    buckets[bucket].push(part);
  }
  function words(...values) {
    return Buffer.from(Uint32Array.from(values).buffer);
  }
  const chunks = [words(index, buckets.filter((b) => b.length).length)];
  for (const [slot, parts] of buckets.entries()) {
    if (!parts.length) continue;
    const vertices = parts.reduce((a, b) => a + b.positions.length / 3, 0);
    const indices = parts.reduce((a, b) => a + b.indices.length, 0);
    chunks.push(words(slot, vertices, indices));
    for (const key of ["positions", "normals", "uvs"]) {
      for (const part of parts)
        chunks.push(Buffer.from(part[key].buffer, part[key].byteOffset, part[key].byteLength));
    }
    const styles = new Uint16Array(vertices + (vertices % 2));
    const reindexed = new Uint32Array(indices);
    let v = 0,
      i = 0;
    for (const part of parts) {
      styles.fill(styleBase + part.mat, v, v + part.positions.length / 3);
      for (let k = 0; k < part.indices.length; k++) reindexed[i++] = part.indices[k] + v;
      v += part.positions.length / 3;
    }
    chunks.push(Buffer.from(styles.buffer), Buffer.from(reindexed.buffer));
  }
  return Buffer.concat(chunks);
}
