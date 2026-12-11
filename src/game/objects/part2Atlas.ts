/**
 * part2Atlas.ts — WebGL2 DataArrayTexture Atlas & Uber-Materials for Part-2 (W31).
 *
 * Collapses hundreds of small object textures (16–128 px PNGs) into a single
 * bounded LRU THREE.DataArrayTexture (sampler2DArray) with native hardware
 * REPEAT wrapping, hardware mipmapping, and sRGB decoding.
 *
 * Provides 3 shared MeshStandardMaterial variants (opaque, cutout, transparent)
 * patched via onBeforeCompile to read per-vertex:
 *   - color     (vec3): material albedo * variant tint (linear)
 *   - aPbr      (vec4): (roughness, metalness, texLayerIndex, unused)
 *   - aEmissive (vec3): emissiveColor * emissiveIntensity (linear)
 *
 * Compatible with THREE.BatchedMesh (and InstancedMesh / Mesh), shadows,
 * PMREM IBL, FogExp2, ACESFilmic, GTAO, and Bloom.
 */

import * as THREE from "three";

const TEX_BASE = "/assets/objects/tex";

export type Part2Bucket = "opaque" | "cutout" | "transparent";

interface SlotEntry {
  texId: string;
  layer: number;
  refCount: number;
  loaded: boolean;
}

export interface Part2AtlasStats {
  tileSize: number;
  maxLayers: number;
  usedLayers: number;
  loadedLayers: number;
  evictions: number;
  vramMb: number;
}

/**
 * Bounded LRU DataArrayTexture atlas for Part-2 placeable object textures.
 * Layer 0 is permanently solid white (255,255,255,255) for untextured meshes
 * and textures still streaming in.
 */
export class Part2TextureArray {
  readonly tileSize: number;
  readonly maxLayers: number;
  readonly texture: THREE.DataArrayTexture;
  private readonly data: Uint8Array;
  private readonly layerStride: number;

  /** insertion-ordered Map for O(1) true-LRU recency */
  private readonly slots = new Map<string, SlotEntry>();
  private readonly freeLayers: number[] = [];
  private loadedCount = 0;
  private evictions = 0;
  private dirty = false;
  private flushTimer: ReturnType<typeof setTimeout> | null = null;
  private disposed = false;

  private canvas: HTMLCanvasElement | null = null;
  private ctx2d: CanvasRenderingContext2D | null = null;

  readonly materials: Record<Part2Bucket, THREE.MeshStandardMaterial>;

  constructor(tileSize = 64, maxLayers = 512) {
    this.tileSize = tileSize;
    // Layer 0 is reserved white; clamp to WebGL2 safe range
    this.maxLayers = Math.max(16, Math.min(1024, maxLayers));
    this.layerStride = tileSize * tileSize * 4;
    this.data = new Uint8Array(this.layerStride * this.maxLayers);

    // Fill layer 0 with solid white (255, 255, 255, 255)
    this.data.fill(255, 0, this.layerStride);

    // Pre-fill remaining layers with neutral white so loading textures never flash black
    this.data.fill(255, this.layerStride);

    // Populate free stack (1 .. maxLayers-1) in reverse so pop() yields 1, 2, 3...
    for (let l = this.maxLayers - 1; l >= 1; l--) {
      this.freeLayers.push(l);
    }

    const tex = new THREE.DataArrayTexture(this.data, tileSize, tileSize, this.maxLayers);
    tex.format = THREE.RGBAFormat;
    tex.type = THREE.UnsignedByteType;
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.minFilter = THREE.LinearMipmapLinearFilter;
    tex.magFilter = THREE.LinearFilter;
    tex.generateMipmaps = true;
    tex.anisotropy = 4;
    tex.needsUpdate = true;
    this.texture = tex;

    this.materials = {
      opaque: this.createUberMaterial("opaque"),
      cutout: this.createUberMaterial("cutout"),
      transparent: this.createUberMaterial("transparent"),
    };
  }

  private createUberMaterial(bucket: Part2Bucket): THREE.MeshStandardMaterial {
    const mat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 1.0,
      metalness: 1.0,
      vertexColors: true,
    });

    if (bucket === "cutout") {
      mat.alphaTest = 0.45;
      mat.side = THREE.DoubleSide;
    } else if (bucket === "transparent") {
      mat.transparent = true;
      mat.opacity = 0.48;
      mat.depthWrite = false;
      mat.side = THREE.DoubleSide;
    }

    const texArray = this.texture;
    mat.customProgramCacheKey = () => `part2-uber-${bucket}-v1`;
    mat.onBeforeCompile = (shader) => {
      shader.uniforms.uTexArray = { value: texArray };

      shader.vertexShader = shader.vertexShader
        .replace(
          "#include <common>",
          `#include <common>
attribute vec4 aPbr;
attribute vec3 aEmissive;
varying vec4 vPbr;
varying vec3 vEmissive;
varying vec2 vAtlasUv;`,
        )
        .replace(
          "#include <begin_vertex>",
          `#include <begin_vertex>
vPbr = aPbr;
vEmissive = aEmissive;
vAtlasUv = uv;`,
        );

      shader.fragmentShader = shader.fragmentShader
        .replace(
          "#include <common>",
          `#include <common>
uniform highp sampler2DArray uTexArray;
varying vec4 vPbr;
varying vec3 vEmissive;
varying vec2 vAtlasUv;`,
        )
        .replace(
          "#include <map_fragment>",
          `#include <map_fragment>
if (vPbr.z > 0.5) {
  vec4 p2Sample = texture(uTexArray, vec3(vAtlasUv, floor(vPbr.z + 0.5)));
  diffuseColor *= p2Sample;
}`,
        )
        .replace(
          "#include <roughnessmap_fragment>",
          `#include <roughnessmap_fragment>
roughnessFactor = clamp(vPbr.x, 0.04, 1.0);`,
        )
        .replace(
          "#include <metalnessmap_fragment>",
          `#include <metalnessmap_fragment>
metalnessFactor = clamp(vPbr.y, 0.0, 1.0);`,
        )
        .replace(
          "#include <emissivemap_fragment>",
          `#include <emissivemap_fragment>
totalEmissiveRadiance += vEmissive;`,
        );
    };

    return mat;
  }

  /**
   * Acquire (or touch) a layer slot for `texId`. Increments refCount when
   * `retain` is true; caller must pair with `releaseLayer(texId)` on chunk dispose.
   * Returns 0 if the atlas is completely full of pinned active textures.
   */
  acquireLayer(texId: string, retain = false): number {
    const existing = this.slots.get(texId);
    if (existing) {
      // Refresh true-LRU order
      this.slots.delete(texId);
      this.slots.set(texId, existing);
      if (retain) existing.refCount++;
      return existing.layer;
    }

    let layer = this.freeLayers.pop();
    if (layer === undefined) {
      // Evict the least-recently-used unreferenced slot
      for (const [k, entry] of this.slots) {
        if (entry.refCount <= 0) {
          layer = entry.layer;
          if (entry.loaded) this.loadedCount = Math.max(0, this.loadedCount - 1);
          this.slots.delete(k);
          this.evictions++;
          break;
        }
      }
    }

    if (layer === undefined) {
      // All slots pinned by currently visible chunks — degrade gracefully to white layer 0
      return 0;
    }

    // Reset layer to white while the new PNG streams in
    const offset = layer * this.layerStride;
    this.data.fill(255, offset, offset + this.layerStride);

    const entry: SlotEntry = {
      texId,
      layer,
      refCount: retain ? 1 : 0,
      loaded: false,
    };
    this.slots.set(texId, entry);
    this.loadTextureIntoLayer(texId, entry);
    return layer;
  }

  /** Decrement refCount for a texture layer when a chunk is disposed. */
  releaseLayer(texId: string): void {
    const entry = this.slots.get(texId);
    if (entry && entry.refCount > 0) entry.refCount--;
  }

  private getCanvasCtx(): CanvasRenderingContext2D | null {
    if (this.ctx2d) return this.ctx2d;
    if (typeof document === "undefined") return null;
    const c = document.createElement("canvas");
    c.width = this.tileSize;
    c.height = this.tileSize;
    this.canvas = c;
    this.ctx2d = c.getContext("2d", { willReadFrequently: true });
    return this.ctx2d;
  }

  private loadTextureIntoLayer(texId: string, entry: SlotEntry): void {
    if (this.disposed || typeof Image === "undefined") return;
    const img = new Image();
    img.crossOrigin = "anonymous";
    img.onload = () => {
      if (this.disposed) return;
      // Verify slot wasn't evicted while loading
      if (this.slots.get(texId) !== entry) return;
      const ctx = this.getCanvasCtx();
      if (!ctx) return;
      ctx.clearRect(0, 0, this.tileSize, this.tileSize);
      // Flip Y so canvas top-left matches Three.js UV origin (bottom-left)
      ctx.save();
      ctx.translate(0, this.tileSize);
      ctx.scale(1, -1);
      ctx.drawImage(img, 0, 0, this.tileSize, this.tileSize);
      ctx.restore();
      const pixels = ctx.getImageData(0, 0, this.tileSize, this.tileSize).data;
      const offset = entry.layer * this.layerStride;
      this.data.set(pixels, offset);
      if (!entry.loaded) {
        entry.loaded = true;
        this.loadedCount++;
      }
      this.scheduleFlush();
    };
    img.onerror = () => {
      // Leave white fallback in place; avoid console.error spam
    };
    img.src = `${TEX_BASE}/${texId}.png`;
  }

  /** Coalesce GPU array texture uploads so bulk chunk loads don't upload 300x/sec. */
  private scheduleFlush(): void {
    this.dirty = true;
    if (this.flushTimer !== null) return;
    this.flushTimer = setTimeout(() => {
      this.flushTimer = null;
      if (!this.disposed && this.dirty) {
        this.dirty = false;
        this.texture.needsUpdate = true;
      }
    }, 140);
  }

  /** Force an immediate flush if dirty (e.g. during settled QA capture). */
  flushNow(): void {
    if (this.dirty && !this.disposed) {
      this.dirty = false;
      this.texture.needsUpdate = true;
    }
  }

  stats(): Part2AtlasStats {
    // RGBA8 + 33% mipmaps
    const vramBytes = this.data.byteLength * 1.333;
    return {
      tileSize: this.tileSize,
      maxLayers: this.maxLayers,
      usedLayers: this.slots.size,
      loadedLayers: this.loadedCount,
      evictions: this.evictions,
      vramMb: Math.round((vramBytes / (1024 * 1024)) * 10) / 10,
    };
  }

  dispose(): void {
    this.disposed = true;
    if (this.flushTimer !== null) {
      clearTimeout(this.flushTimer);
      this.flushTimer = null;
    }
    this.texture.dispose();
    this.materials.opaque.dispose();
    this.materials.cutout.dispose();
    this.materials.transparent.dispose();
    this.slots.clear();
    this.freeLayers.length = 0;
    this.canvas = null;
    this.ctx2d = null;
  }
}
