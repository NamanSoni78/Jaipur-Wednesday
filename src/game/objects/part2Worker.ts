/**
 * part2Worker.ts — Off-main-thread placement matrix & color baking worker (W31).
 *
 * Uses an inline Blob Web Worker so zero extra files are needed outside
 * src/game/objects/**. Receives raw chunk placements + compact recipe metadata,
 * resolves variants deterministically, bakes packed Float32Array 4×4 TRS
 * matrices (16 floats/instance) and RGB colors (3 floats/instance) grouped by
 * (layer × recipe), and transfers the ArrayBuffers back with zero-copy.
 */

import type { Part2LayerKey, Part2Placement } from "./part2Loader";

export interface WorkerRecipeMeta {
  layer: Part2LayerKey;
  /** ordered variant names (empty if none) */
  variantNames: string[];
  /** linear RGB [r,g,b] for each variant's tint color (or null = baseColor) */
  variantColors: Array<[number, number, number] | null>;
  /** linear RGB [r,g,b] of base material 0 when recipe has variants (prevents double-darkening) */
  baseColor: [number, number, number] | null;
}

export interface BakedRecipeGroup {
  recipeId: string;
  count: number;
  /** 16 floats per instance (column-major Three.js Matrix4) */
  matrices: Float32Array;
  /** 3 floats per instance (linear RGB) */
  colors: Float32Array;
}

export interface BakedLayerChunk {
  layer: Part2LayerKey;
  totalInstances: number;
  groups: BakedRecipeGroup[];
  /** chunk bounding sphere [cx, cy, cz, radius] */
  sphere: [number, number, number, number];
}

export interface BakedChunkResult {
  key: string;
  totalPlacements: number;
  bakeMs: number;
  layers: BakedLayerChunk[];
}

const WORKER_SOURCE = /* js */ `
const DEG = Math.PI / 180;

function variantIdxFor(meta, v, pos) {
  const n = meta.variantNames.length;
  if (n === 0 || v === null || v === undefined) return -1;
  if (typeof v === "number") return v >= 0 && v < n ? (v | 0) : -1;
  if (v === "auto") {
    const h = Math.abs(Math.sin(pos[0] * 12.9898 + pos[2] * 78.233) * 43758.5453) % 1;
    return Math.floor(h * n);
  }
  return meta.variantNames.indexOf(v);
}

self.onmessage = function(ev) {
  const { id, key, placements, recipeMeta } = ev.data;
  const t0 = performance.now();

  // Group indices by layer -> recipeId
  const byLayer = Object.create(null);
  let totalPlacements = 0;

  for (let i = 0; i < placements.length; i++) {
    const p = placements[i];
    if (!p || !p.ref || !p.pos) continue;
    const meta = recipeMeta[p.ref];
    if (!meta) continue;
    let lMap = byLayer[meta.layer];
    if (!lMap) {
      lMap = Object.create(null);
      byLayer[meta.layer] = lMap;
    }
    let arr = lMap[p.ref];
    if (!arr) {
      arr = [];
      lMap[p.ref] = arr;
    }
    arr.push(p);
    totalPlacements++;
  }

  const layers = [];
  const transfer = [];

  const layerKeys = Object.keys(byLayer);
  for (let li = 0; li < layerKeys.length; li++) {
    const layer = layerKeys[li];
    const lMap = byLayer[layer];
    const rIds = Object.keys(lMap);
    const groups = [];
    let totalInstances = 0;

    let minX = Infinity, minY = Infinity, minZ = Infinity;
    let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;

    for (let ri = 0; ri < rIds.length; ri++) {
      const recipeId = rIds[ri];
      const list = lMap[recipeId];
      const count = list.length;
      const meta = recipeMeta[recipeId];
      const matrices = new Float32Array(count * 16);
      const colors = new Float32Array(count * 3);

      for (let k = 0; k < count; k++) {
        const pl = list[k];
        const px = pl.pos[0];
        const py = pl.pos[1];
        const pz = pl.pos[2];
        if (px < minX) minX = px;
        if (py < minY) minY = py;
        if (pz < minZ) minZ = pz;
        if (px > maxX) maxX = px;
        if (py > maxY) maxY = py;
        if (pz > maxZ) maxZ = pz;

        const ry = (pl.rotY || 0) * DEG;
        const c = Math.cos(ry);
        const s = Math.sin(ry);
        const sc = pl.scale !== undefined ? pl.scale : 1;
        let sx = 1, sy = 1, sz = 1;
        if (typeof sc === "number") {
          sx = sy = sz = sc;
        } else if (Array.isArray(sc)) {
          sx = sc[0] || 1;
          sy = sc[1] || 1;
          sz = sc[2] || 1;
        }

        // Column-major 4x4 matrix for T(px,py,pz) * Ry(ry) * S(sx,sy,sz)
        const m = k * 16;
        matrices[m + 0] = c * sx;
        matrices[m + 1] = 0;
        matrices[m + 2] = -s * sx;
        matrices[m + 3] = 0;

        matrices[m + 4] = 0;
        matrices[m + 5] = sy;
        matrices[m + 6] = 0;
        matrices[m + 7] = 0;

        matrices[m + 8] = s * sz;
        matrices[m + 9] = 0;
        matrices[m + 10] = c * sz;
        matrices[m + 11] = 0;

        matrices[m + 12] = px;
        matrices[m + 13] = py;
        matrices[m + 14] = pz;
        matrices[m + 15] = 1;

        const vi = variantIdxFor(meta, pl.variant, pl.pos);
        const vc = (vi >= 0 ? meta.variantColors[vi] : null) || meta.baseColor;
        const ci = k * 3;
        if (vc) {
          colors[ci] = vc[0];
          colors[ci + 1] = vc[1];
          colors[ci + 2] = vc[2];
        } else {
          colors[ci] = 1;
          colors[ci + 1] = 1;
          colors[ci + 2] = 1;
        }
      }

      transfer.push(matrices.buffer, colors.buffer);
      groups.push({ recipeId, count, matrices, colors });
      totalInstances += count;
    }

    const cx = Number.isFinite(minX) ? (minX + maxX) * 0.5 : 0;
    const cy = Number.isFinite(minY) ? (minY + maxY) * 0.5 : 0;
    const cz = Number.isFinite(minZ) ? (minZ + maxZ) * 0.5 : 0;
    // Generous +35 m pad for tallest buildings/trees in chunk
    const radius = Number.isFinite(minX)
      ? Math.hypot(maxX - minX, maxY - minY, maxZ - minZ) * 0.5 + 35
      : 250;

    layers.push({
      layer,
      totalInstances,
      groups,
      sphere: [cx, cy, cz, radius],
    });
  }

  const bakeMs = performance.now() - t0;
  self.postMessage({ id, result: { key, totalPlacements, bakeMs, layers } }, transfer);
};
`;

interface PendingJob {
  resolve: (r: BakedChunkResult) => void;
  reject: (err: unknown) => void;
}

/**
 * Lightweight 1-2 worker pool for off-thread Part-2 matrix/color baking.
 * Falls back cleanly to synchronous baking if Web Workers or Blob URLs are
 * unavailable (e.g., SSR or restricted environments).
 */
export class Part2BakePool {
  private readonly workers: Worker[] = [];
  private readonly blobUrl: string | null = null;
  private readonly pending = new Map<number, PendingJob>();
  private nextId = 1;
  private rr = 0;

  constructor(poolSize = 2) {
    if (typeof Worker !== "undefined" && typeof Blob !== "undefined" && typeof URL !== "undefined") {
      try {
        this.blobUrl = URL.createObjectURL(
          new Blob([WORKER_SOURCE], { type: "application/javascript" }),
        );
        const count = Math.max(1, Math.min(2, poolSize));
        for (let i = 0; i < count; i++) {
          const w = new Worker(this.blobUrl);
          w.onmessage = (ev: MessageEvent) => {
            const { id, result } = ev.data as { id: number; result: BakedChunkResult };
            const job = this.pending.get(id);
            if (job) {
              this.pending.delete(id);
              job.resolve(result);
            }
          };
          w.onerror = (err) => {
            console.warn("[part2Worker] worker error", err);
          };
          this.workers.push(w);
        }
      } catch {
        this.blobUrl = null;
      }
    }
  }

  bake(
    key: string,
    placements: Part2Placement[],
    recipeMeta: Record<string, WorkerRecipeMeta>,
  ): Promise<BakedChunkResult> {
    if (this.workers.length === 0) {
      return Promise.resolve(this.bakeSync(key, placements, recipeMeta));
    }
    const id = this.nextId++;
    const worker = this.workers[this.rr];
    this.rr = (this.rr + 1) % this.workers.length;
    return new Promise<BakedChunkResult>((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      worker.postMessage({ id, key, placements, recipeMeta });
    });
  }

  private bakeSync(
    key: string,
    placements: Part2Placement[],
    recipeMeta: Record<string, WorkerRecipeMeta>,
  ): BakedChunkResult {
    const t0 = performance.now();
    const DEG = Math.PI / 180;
    const byLayer = new Map<Part2LayerKey, Map<string, Part2Placement[]>>();
    let totalPlacements = 0;

    for (const p of placements) {
      if (!p || !p.ref || !p.pos) continue;
      const meta = recipeMeta[p.ref];
      if (!meta) continue;
      let lMap = byLayer.get(meta.layer);
      if (!lMap) {
        lMap = new Map();
        byLayer.set(meta.layer, lMap);
      }
      let arr = lMap.get(p.ref);
      if (!arr) {
        arr = [];
        lMap.set(p.ref, arr);
      }
      arr.push(p);
      totalPlacements++;
    }

    const layers: BakedLayerChunk[] = [];
    for (const [layer, lMap] of byLayer) {
      const groups: BakedRecipeGroup[] = [];
      let totalInstances = 0;
      let minX = Infinity, minY = Infinity, minZ = Infinity;
      let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;

      for (const [recipeId, list] of lMap) {
        const count = list.length;
        const meta = recipeMeta[recipeId];
        const matrices = new Float32Array(count * 16);
        const colors = new Float32Array(count * 3);

        for (let k = 0; k < count; k++) {
          const pl = list[k];
          const [px, py, pz] = pl.pos;
          if (px < minX) minX = px;
          if (py < minY) minY = py;
          if (pz < minZ) minZ = pz;
          if (px > maxX) maxX = px;
          if (py > maxY) maxY = py;
          if (pz > maxZ) maxZ = pz;

          const ry = (pl.rotY ?? 0) * DEG;
          const c = Math.cos(ry);
          const s = Math.sin(ry);
          const sc = pl.scale ?? 1;
          let sx = 1, sy = 1, sz = 1;
          if (typeof sc === "number") sx = sy = sz = sc;
          else { sx = sc[0] || 1; sy = sc[1] || 1; sz = sc[2] || 1; }

          const m = k * 16;
          matrices[m] = c * sx;
          matrices[m + 2] = -s * sx;
          matrices[m + 5] = sy;
          matrices[m + 8] = s * sz;
          matrices[m + 10] = c * sz;
          matrices[m + 12] = px;
          matrices[m + 13] = py;
          matrices[m + 14] = pz;
          matrices[m + 15] = 1;

          const n = meta.variantNames.length;
          let vi = -1;
          if (n > 0 && pl.variant !== null && pl.variant !== undefined) {
            if (typeof pl.variant === "number") vi = pl.variant >= 0 && pl.variant < n ? (pl.variant | 0) : -1;
            else if (pl.variant === "auto") {
              const h = Math.abs(Math.sin(px * 12.9898 + pz * 78.233) * 43758.5453) % 1;
              vi = Math.floor(h * n);
            } else {
              vi = meta.variantNames.indexOf(pl.variant);
            }
          }
          const vc = (vi >= 0 ? meta.variantColors[vi] : null) || meta.baseColor;
          const ci = k * 3;
          if (vc) {
            colors[ci] = vc[0];
            colors[ci + 1] = vc[1];
            colors[ci + 2] = vc[2];
          } else {
            colors[ci] = 1;
            colors[ci + 1] = 1;
            colors[ci + 2] = 1;
          }
        }
        groups.push({ recipeId, count, matrices, colors });
        totalInstances += count;
      }

      const cx = Number.isFinite(minX) ? (minX + maxX) * 0.5 : 0;
      const cy = Number.isFinite(minY) ? (minY + maxY) * 0.5 : 0;
      const cz = Number.isFinite(minZ) ? (minZ + maxZ) * 0.5 : 0;
      const radius = Number.isFinite(minX)
        ? Math.hypot(maxX - minX, maxY - minY, maxZ - minZ) * 0.5 + 35
        : 250;

      layers.push({ layer, totalInstances, groups, sphere: [cx, cy, cz, radius] });
    }

    return { key, totalPlacements, bakeMs: performance.now() - t0, layers };
  }

  dispose(): void {
    for (const w of this.workers) w.terminate();
    this.workers.length = 0;
    this.pending.clear();
    if (this.blobUrl) URL.revokeObjectURL(this.blobUrl);
  }
}
