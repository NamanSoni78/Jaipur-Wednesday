import * as THREE from "three";
import { objectLibrary } from "./library";
import { evaluateGeometry, type Lod } from "./interpreter";
import type { PlaceableRecipe } from "./types";
import type { Buckets } from "./packedCity";
import type { Part2Bucket } from "./part2Atlas";

/** Share one bounded request queue across all old-city chunks. The browser
 * used to reject thousands of parallel requests before reaching the server. */
export class SourceCatalog {
  private readonly inflight = new Map<string, Promise<PlaceableRecipe>>();
  private readonly queue: (() => void)[] = [];
  private active = 0;
  private closed = false;

  load(id: string): Promise<PlaceableRecipe> {
    const existing = this.inflight.get(id);
    if (existing) return existing;
    const request = new Promise<PlaceableRecipe>((resolve, reject) => {
      const start = () => {
        if (this.closed) {
          reject(Error("Catalog closed"));
          return;
        }
        this.active++;
        objectLibrary
          .loadRecipe(id)
          .then(resolve, reject)
          .finally(() => {
            this.active--;
            this.queue.shift()?.();
          });
      };
      if (this.active < 12) start();
      else this.queue.push(start);
    }).finally(() => this.inflight.delete(id));
    this.inflight.set(id, request);
    return request;
  }

  dispose() {
    this.closed = true;
    for (const start of this.queue) start();
    this.queue.length = 0;
  }
}

/** Match the WASM layout. Count first and copy directly into final arrays,
 * avoiding temporary JS number[] copies of every vertex and material. */
export function sourceGeometry(recipe: PlaceableRecipe, lod: Lod, base: number): Buckets {
  const { parts } = evaluateGeometry(recipe, lod);
  const groups: Record<Part2Bucket, typeof parts> = { opaque: [], cutout: [], transparent: [] };
  for (const part of parts) {
    const m = recipe.materials[part.mat];
    const bucket =
      (m?.alphaTest ?? 0) > 0
        ? "cutout"
        : m?.transparent && (m.opacity ?? 1) < 0.99
          ? "transparent"
          : "opaque";
    groups[bucket].push(part);
  }
  const result: Buckets = {};
  for (const key of ["opaque", "cutout", "transparent"] as const) {
    let vertices = 0,
      indices = 0;
    for (const part of groups[key]) {
      vertices += part.positions.length / 3;
      indices += part.indices.length;
    }
    if (!indices) continue;
    const position = new Float32Array(vertices * 3),
      normal = new Float32Array(vertices * 3);
    const uv = new Float32Array(vertices * 2),
      style = new Uint16Array(vertices);
    const index = new Uint32Array(indices);
    let v = 0,
      k = 0;
    for (const part of groups[key]) {
      position.set(part.positions, v * 3);
      normal.set(part.normals, v * 3);
      uv.set(part.uvs, v * 2);
      const end = v + part.positions.length / 3;
      style.fill(base + part.mat, v, end);
      for (let i = 0; i < part.indices.length; i++) index[k++] = v + part.indices[i];
      v = end;
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.BufferAttribute(position, 3));
    geometry.setAttribute("normal", new THREE.BufferAttribute(normal, 3));
    geometry.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
    geometry.setAttribute("aStyle", new THREE.BufferAttribute(style, 1));
    geometry.setIndex(new THREE.BufferAttribute(index, 1));
    result[key] = geometry;
  }
  return result;
}
