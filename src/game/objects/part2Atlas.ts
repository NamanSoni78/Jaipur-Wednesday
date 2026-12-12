/**
 * part2Atlas.ts — WebGL2 DataArrayTexture Atlas & Uber-Materials for Part-2 (W31 v3).
 *
 * Collapses hundreds of small object textures (16–128 px PNGs) into a single
 * bounded LRU THREE.DataArrayTexture (sampler2DArray) with:
 *   - Native hardware REPEAT wrapping & mipmapping (zero UV atlas bleeding)
 *   - Incremental WebGL2 texSubImage3D layer updates via `addLayerUpdate(layer)`
 *     (uploads only dirty 16–64 KB slices instead of re-uploading the whole 64 MB array)
 *   - Ref-counted true-LRU eviction (never evicts textures pinned by live chunks)
 *   - Per-vertex authored PBR: roughness, metalness, texLayer, per-material opacity (`aPbr.w`)
 *   - Selective per-part variant tinting (`aVarMask`): tints only mat 0 on variant-enabled
 *     recipes so white Makrana marble trims, gold finials, and dark teak doors never
 *     double-darken under BatchedMesh.setColorAt()
 *   - Zero-VRAM screen-space micro-normal relief (`dFdx`/`dFdy` height-from-luma)
 *     so sandstone, brick, and plaster catch grazing golden-hour sunlight without
 *     extra normal-map VRAM, smoothly distance-faded to prevent distant shimmer
 *   - Custom alpha-tested depth material (`cutoutDepthMaterial`) so jalis, arches,
 *     and foliage cast crisp cutout shadows instead of solid boxes.
 *
 * Compatible with THREE.BatchedMesh (Three 0.187), shadows, PMREM IBL, FogExp2,
 * ACESFilmic, GTAO, SMAA, and Bloom.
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
  anisotropy: number;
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
  private readonly dirtyLayers = new Set<number>();
  private loadedCount = 0;
  private evictions = 0;
  private flushTimer: ReturnType<typeof setTimeout> | null = null;
  private disposed = false;

  private canvas: HTMLCanvasElement | null = null;
  private ctx2d: CanvasRenderingContext2D | null = null;

  readonly materials: Record<Part2Bucket, THREE.MeshStandardMaterial>;
  /** Alpha-tested depth material so cutout jalis/foliage cast accurate shadows */
  readonly cutoutDepthMaterial: THREE.MeshDepthMaterial;

  constructor(tileSize = 64, maxLayers = 512, anisotropy = 4) {
    this.tileSize = tileSize;
    // Layer 0 is reserved white; clamp to WebGL2 safe range
    this.maxLayers = Math.max(16, Math.min(1024, maxLayers));
    this.layerStride = tileSize * tileSize * 4;
    this.data = new Uint8Array(this.layerStride * this.maxLayers);

    // Fill layer 0 and initial layers with solid white so loading textures never flash black
    this.data.fill(255);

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
    tex.anisotropy = anisotropy;
    tex.needsUpdate = true;
    this.texture = tex;

    this.materials = {
      opaque: this.createUberMaterial("opaque"),
      cutout: this.createUberMaterial("cutout"),
      transparent: this.createUberMaterial("transparent"),
    };
    this.cutoutDepthMaterial = this.createCutoutDepthMaterial();
  }

  setAnisotropy(aniso: number): void {
    const clamped = Math.max(1, Math.min(16, aniso));
    if (this.texture.anisotropy !== clamped) {
      this.texture.anisotropy = clamped;
    }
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
      mat.opacity = 1.0; // per-material opacity supplied via aPbr.w
      mat.depthWrite = false;
      mat.side = THREE.DoubleSide;
    }

    const texArray = this.texture;
    const isTransparent = bucket === "transparent";
    const enableMicroNormal = bucket !== "transparent";
    mat.customProgramCacheKey = () => `part2-uber-${bucket}-v3`;
    mat.onBeforeCompile = (shader) => {
      shader.uniforms.uTexArray = { value: texArray };

      shader.vertexShader = shader.vertexShader
        .replace(
          "#include <common>",
          `#include <common>
attribute vec4 aPbr;
attribute vec3 aEmissive;
attribute float aVarMask;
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
        )
        .replace(
          "#include <color_vertex>",
          `#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
  vColor = vec4( 1.0 );
#endif
#ifdef USE_COLOR_ALPHA
  vColor *= color;
#elif defined( USE_COLOR )
  vColor.rgb *= color;
#endif
#ifdef USE_INSTANCING_COLOR
  vColor.rgb *= instanceColor.rgb;
#endif
#ifdef USE_BATCHING_COLOR
  if ( aVarMask > 0.5 ) {
    vColor *= getBatchingColor( getIndirectIndex( gl_DrawID ) );
  }
#endif`,
        );

      const opacityChunk = isTransparent
        ? `diffuseColor.a *= clamp(vPbr.w, 0.05, 1.0);`
        : "";

      const microNormalChunk = enableMicroNormal
        ? `if (vPbr.z > 0.5 && p2TexLuma >= 0.0) {
  float p2ViewDist = length(vViewPosition);
  float p2BumpFade = smoothstep(160.0, 18.0, p2ViewDist) * (1.0 - metalnessFactor * 0.8);
  if (p2BumpFade > 0.01) {
    vec3 p2dPosX = dFdx(vViewPosition);
    vec3 p2dPosY = dFdy(vViewPosition);
    float p2dHdx = dFdx(p2TexLuma);
    float p2dHdy = dFdy(p2TexLuma);
    vec3 p2R1 = cross(p2dPosY, normal);
    vec3 p2R2 = cross(normal, p2dPosX);
    float p2Det = dot(p2dPosX, p2R1);
    if (abs(p2Det) > 1e-5) {
      vec3 p2SurfGrad = sign(p2Det) * (p2dHdx * p2R1 + p2dHdy * p2R2) / max(abs(p2Det), 1e-4);
      float p2BumpScale = 0.045 * p2BumpFade * clamp(roughnessFactor, 0.25, 1.0);
      normal = normalize(normal - p2BumpScale * clamp(p2SurfGrad, vec3(-1.5), vec3(1.5)));
    }
  }
}`
        : "";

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
float p2TexLuma = -1.0;
if (vPbr.z > 0.5) {
  vec4 p2Sample = texture(uTexArray, vec3(vAtlasUv, floor(vPbr.z + 0.5)));
  diffuseColor *= p2Sample;
  p2TexLuma = dot(p2Sample.rgb, vec3(0.299, 0.587, 0.114));
}
${opacityChunk}`,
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
          "#include <normal_fragment_maps>",
          `#include <normal_fragment_maps>
${microNormalChunk}`,
        )
        .replace(
          "#include <emissivemap_fragment>",
          `#include <emissivemap_fragment>
totalEmissiveRadiance += vEmissive;`,
        );
    };

    return mat;
  }

  private createCutoutDepthMaterial(): THREE.MeshDepthMaterial {
    const mat = new THREE.MeshDepthMaterial({
      depthPacking: THREE.RGBADepthPacking,
      side: THREE.DoubleSide,
    });
    const texArray = this.texture;
    mat.customProgramCacheKey = () => "part2-cutout-depth-v3";
    mat.onBeforeCompile = (shader) => {
      shader.uniforms.uTexArray = { value: texArray };
      shader.vertexShader = shader.vertexShader
        .replace(
          "#include <common>",
          `#include <common>
attribute vec4 aPbr;
varying float vTexLayer;
varying vec2 vAtlasUv;`,
        )
        .replace(
          "#include <begin_vertex>",
          `#include <begin_vertex>
vTexLayer = aPbr.z;
vAtlasUv = uv;`,
        );
      shader.fragmentShader = shader.fragmentShader
        .replace(
          "#include <common>",
          `#include <common>
uniform highp sampler2DArray uTexArray;
varying float vTexLayer;
varying vec2 vAtlasUv;`,
        )
        .replace(
          "#include <alphatest_fragment>",
          `if (vTexLayer > 0.5) {
  float p2Alpha = texture(uTexArray, vec3(vAtlasUv, floor(vTexLayer + 0.5))).a;
  if (p2Alpha < 0.45) discard;
}
#include <alphatest_fragment>`,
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
      this.slots.delete(texId);
      this.slots.set(texId, existing);
      if (retain) existing.refCount++;
      return existing.layer;
    }

    let layer = this.freeLayers.pop();
    if (layer === undefined) {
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
      return 0;
    }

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
      this.data.set(pixels, entry.layer * this.layerStride);
      if (!entry.loaded) {
        entry.loaded = true;
        this.loadedCount++;
      }
      this.markLayerDirty(entry.layer);
    };
    img.onerror = () => {
      // Missing texture silently retains white fallback in its layer
    };
    img.src = `${TEX_BASE}/${texId}.png`;
  }

  private markLayerDirty(layer: number): void {
    this.dirtyLayers.add(layer);
    if (this.flushTimer !== null) return;
    this.flushTimer = setTimeout(() => {
      this.flushTimer = null;
      this.flushNow();
    }, 120);
  }

  /**
   * Flush only the newly decoded layers to GPU via WebGL2 texSubImage3D
   * (`DataArrayTexture.addLayerUpdate`), avoiding full-array re-uploads.
   */
  flushNow(): void {
    if (this.disposed || this.dirtyLayers.size === 0) return;
    const tex = this.texture as THREE.DataArrayTexture & {
      addLayerUpdate?: (layerIndex: number) => void;
    };
    if (typeof tex.addLayerUpdate === "function") {
      for (const layer of this.dirtyLayers) {
        tex.addLayerUpdate(layer);
      }
    }
    this.dirtyLayers.clear();
    this.texture.needsUpdate = true;
  }

  stats(): Part2AtlasStats {
    // RGBA8 + 1.33x mipmap pyramid overhead
    const bytes = this.layerStride * this.maxLayers * 1.333;
    return {
      tileSize: this.tileSize,
      maxLayers: this.maxLayers,
      usedLayers: this.slots.size,
      loadedLayers: this.loadedCount,
      evictions: this.evictions,
      vramMb: Math.round((bytes / (1024 * 1024)) * 10) / 10,
      anisotropy: this.texture.anisotropy,
    };
  }

  dispose(): void {
    this.disposed = true;
    if (this.flushTimer !== null) {
      clearTimeout(this.flushTimer);
      this.flushTimer = null;
    }
    this.dirtyLayers.clear();
    this.slots.clear();
    this.freeLayers.length = 0;
    this.texture.dispose();
    this.materials.opaque.dispose();
    this.materials.cutout.dispose();
    this.materials.transparent.dispose();
    this.cutoutDepthMaterial.dispose();
    this.canvas = null;
    this.ctx2d = null;
  }
}
