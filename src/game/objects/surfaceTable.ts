import * as THREE from "three";
import type { PackedCity, RenderRecipe } from "./packedCity";

const half = THREE.DataUtils.toHalfFloat;
const color = new THREE.Color();
const galleryPane = half(5);

/** Four RGBA16F texels per material. The two-byte style address in the
 * geometry never changes when the fallback PNG LRU reuses a texture layer. */
export class SurfaceTable {
  private readonly data = new Uint16Array(65536 * 16);
  readonly texture = new THREE.DataTexture(this.data, 1024, 256, THREE.RGBAFormat, THREE.HalfFloatType);
  private readonly base = new Map<string, number>();
  private readonly dependents = new Map<string, number[]>();
  private readonly dirty = new Set<number>();
  private next = 1;

  private readonly packed?: PackedCity;
  constructor(packed?: PackedCity) {
    this.packed = packed;
    this.texture.needsUpdate = true;
    this.texture.name = "Jaipur surface parameters";
    if (packed)
      for (const recipe of packed.recipes.values()) {
        this.next = Math.max(this.next, recipe.styleBase + recipe.materials.length);
      }
  }

  register(recipe: RenderRecipe) {
    const old = this.base.get(recipe.id);
    if (old !== undefined) return old;
    const baked = this.packed?.recipes.get(recipe.id);
    const base = baked?.styleBase ?? this.next;
    if (!baked) this.next += recipe.materials.length;
    if (this.next > 65536) throw Error("Catalog exceeds v1 material table");
    this.base.set(recipe.id, base);
    const variants = "hasVariants" in recipe ? recipe.hasVariants : !!recipe.variants?.length;
    const data = this.data;
    const palace = /^handmade_z08\.jalmahal\.(facade|corner|bangaldar)\./.test(recipe.id);
    const building = recipe.tags?.includes("building") || /\.(bldg|building|house|residential|shophouse|apartment)\.|hawamahal|hawa_mahal/.test(recipe.id);
    const gallery = /^handmade_z26\.bldg\.(showroom_compact_2f|highway_(plaza_4f|showroom_3f)|bazaar_shophouse_[23]f|kiosk_shop_1f)\./.test(recipe.id);
    const retail = /showroom|highway_plaza/.test(recipe.id);
    const shop =
      retail ||
      /bazaar|shop|retail|market|store|office/.test(recipe.id) ||
      recipe.tags?.some((t) => /bazaar|retail|shop/.test(t));
    for (let i = 0; i < recipe.materials.length; i++) {
      const m = recipe.materials[i],
        idx = (base + i) * 16;
      const tint = variants && i === 0;
      color.set(tint ? "#ffffff" : (m.color ?? "#ffffff"));
      data[idx] = half(color.r);
      data[idx + 1] = half(color.g);
      data[idx + 2] = half(color.b);
      data[idx + 3] = half(tint ? 1 : 0);
      data[idx + 4] = half(m.roughness ?? 0.85);
      data[idx + 5] = half(m.metalness ?? 0);
      if (m.tex) {
        const layers = this.packed?.arrays?.slots;
        if (layers) data[idx + 6] = half(layers.get(m.tex) ?? 0);
        else {
          const rows = this.dependents.get(m.tex) ?? [];
          rows.push(idx);
          this.dependents.set(m.tex, rows);
        }
      }
      data[idx + 7] = half(m.opacity ?? 1);
      if (m.emissive) {
        color.set(m.emissive).multiplyScalar(m.emissiveIntensity ?? 1);
        data[idx + 8] = half(color.r);
        data[idx + 9] = half(color.g);
        data[idx + 10] = half(color.b);
      }
      // The unused emissive alpha carries the cornice height for all
      // materials on a building, including the depth pass.
      if (building && !recipe.id.startsWith("roads.")) data[idx + 11] = half(recipe.bbox?.[1] ?? 0);
      if (recipe.id.startsWith("roads.seg.")) {
        const slab = "slab" in recipe ? recipe.slab : recipe.parts[0]?.size;
        // Lane 15 is free in both packed and streamed material tables.
        data[idx + 15] = half((slab?.[0] ?? 0) / 2);
        data[idx + 11] = half(i === 0 ? 1 : m.tex?.startsWith("roads/asphalt_") ? 3 :
          !m.tex && /^#(e4dfd2|fff|f[0-9a-f]{5})$/i.test(m.color ?? "") ? 4 :
          m.tex?.includes("kerb") ? 5 : 2);
      }
      const backing = recipe.category === "windows" && /^#(161210|181614)$/i.test(m.color ?? "");
      const glass = /glass_tinted|glass_pane|glass\/pane/.test(m.tex ?? "");
      // A few authoring palettes use glossy near-black polished stone as
      // the glass on thin building inserts. Do not change actual countertops.
      const polished =
        building &&
        m.tex === "theme/stone_granite_black_polished" &&
        (m.roughness ?? 1) < 0.16 &&
        /^#1[8bcd]2[34]2[bce]$/i.test(m.color ?? "");
      const sign = !!m.emissive && color.b > color.r * 1.5;
      const pane =
        backing ||
        polished ||
        (recipe.category.startsWith("handmade_") &&
          !sign &&
          !!m.emissive &&
          (building || /residential|craft|villa|house/.test(recipe.id)));
      // Fourth lane is render-only. Keep the authored palette in lanes 0-2.
      data[idx + 12] = half(pane ? (gallery ? 5 : retail ? 4 : shop ? 2 : 1) : glass ? 3 : 0);
      data[idx + 13] = half(palace ? (/^#2(81b16|b1d18)$/i.test(m.color ?? "") ? 2 : 1) : 0);
      if (recipe.id.startsWith("roads.seg.")) {
        const slab = "slab" in recipe ? recipe.slab : recipe.parts[0]?.size;
        const y = "slab" in recipe ? slab?.[1] : (recipe.parts[0]?.pos?.[1] ?? 0) + (slab?.[1] ?? 0) / 2;
        data[idx + 13] = half(Math.max(0, (y ?? 0) - .048));
      }
      // Surface family travels with the material, even when the texture is streamed out.
      const texture = m.tex ?? "";
      // Walkways use metric UVs. Their long boxes otherwise stretch one
      // square swatch over the whole length of a ceramic channel.
      const paving = recipe.tags?.includes("walkway");
      let family = 0;
      if (/sandstone/.test(texture)) family = paving ? 5 : 1;
      else if (/plaster|limewash/.test(texture) || (gallery && /concrete_precast/.test(texture))) family = 2;
      else if (/glaz|ceramic/.test(texture)) family = paving ? 4 : 3;
      if (building && !recipe.id.startsWith("roads.") && !pane && !glass) {
        // Only walls and shutters receive local paint variation. Address
        // lane 15 is otherwise used by the dedicated street material.
        if (family === 1 || family === 2) data[idx+15] = half(shop ? 2 : 1);
        if (/shutter_slats/.test(texture)) data[idx+15] = half(3);
      }
      if (/statue_circle_plaza|kota_promenade|plaza_kota|water\.apron|water\.ghat\.steps/.test(recipe.id))
        data[idx + 15] = half(-1);
      // Keep the gantry panel and dedicated blue shop boards separate
      // from the glazing and mineral families, including lower LODs.
      if (recipe.id==="handmade_z26.infra.highway_gantry_4l.a" && i===2) family=-1;
      else if (recipe.id.startsWith("handmade_z26.bldg.") &&
        (m.emissive==="#3378cc" || m.emissive==="#3b7ec4")) family=-2;
      if(family<0) data[idx+15]=0;
      data[idx + 14] = half(family);
      if (pane || glass) {
        data[idx + 4] = half(backing ? 0.36 : 0.15);
        data[idx + 5] = half(retail ? 0.41 : 0.24);
      }
      this.dirty.add(idx >>> 12);
    }
    return base;
  }

  // Hash each box face in recipe space so LOD reordering, a new batch or
  // a moving camera cannot change occupancy. Non-box panels use the pivot.
  preparePanes(g: THREE.BufferGeometry) {
    const { position: p, aStyle: style } = g.attributes;
    const ids = new Uint8Array(p.count);
    const indices = g.index?.array;
    if (indices)
      for (let i = 0; i + 5 < indices.length; i += 6) {
        const a = indices[i];
        if (!this.data[style.getX(a) * 16 + 12]) continue;
        let loX = Infinity,
          loY = Infinity,
          loZ = Infinity,
          hiX = -Infinity,
          hiY = -Infinity,
          hiZ = -Infinity;
        for (let j = i; j < i + 6; j++) {
          const v = indices[j],
            x = p.getX(v),
            y = p.getY(v),
            z = p.getZ(v);
          loX = Math.min(loX, x);
          hiX = Math.max(hiX, x);
          loY = Math.min(loY, y);
          hiY = Math.max(hiY, y);
          loZ = Math.min(loZ, z);
          hiZ = Math.max(hiZ, z);
        }
        // Encode width at 1/8 m precision in the existing pane byte.
        // The top bit selects a public display. Small faces of the glass
        // box are tinted edges. Upstairs and rear rooms are offices.
        if (this.data[style.getX(a)*16+12]===galleryPane) {
          const width=Math.max(hiX-loX,hiZ-loZ);
          const entry=loY<1.05 && hiY<4 && loZ>0 && hiX-loX>2 && g.attributes.normal.getZ(a)>.99;
          const measured=width<.46 || hiY-loY<.6 ? 0 :
            Math.min(127,Math.round(width*8))+(entry ? 128 : 0);
          for(let j=i;j<i+6;j++)ids[indices[j]]=measured;
          continue;
        }
        const seed =
          ((Math.round((hiX + loX) * 2) * 31) ^
            (Math.round((hiY + loY) * 2) * 57) ^
            (Math.round((hiZ + loZ) * 2) * 17)) &
          255;
        for (let j = i; j < i + 6; j++) ids[indices[j]] = seed;
      }
    g.setAttribute("aPane", new THREE.Uint8BufferAttribute(ids, 1, true));
  }

  setLayer(id: string, layer: number) {
    const rows = this.dependents.get(id);
    if (!rows) return;
    const value = half(layer);
    for (const offset of rows) {
      if (this.data[offset + 6] === value) continue;
      this.data[offset + 6] = value;
      this.dirty.add(offset >>> 12);
    }
  }

  flush() {
    if (!this.dirty.size) return;
    for (const row of this.dirty) this.texture.addUpdateRange(row * 4096, 4096);
    this.dirty.clear();
    this.texture.needsUpdate = true;
  }
}
