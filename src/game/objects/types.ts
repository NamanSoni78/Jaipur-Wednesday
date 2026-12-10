/**
 * PLACEABLE OBJECT SCHEMA — TypeScript mirror of docs/PART1-OBJECT-SPEC.md (v1.0, LOCKED).
 *
 * Recipes are pure JSON at public/assets/objects/catalog/{category}/{id}.json and are
 * rendered by src/game/objects/interpreter.ts. These types are the single source of
 * truth for the runtime; the python QA (tools/objects/qa_objects.py) mirrors them.
 */

export type Vec2 = [number, number];
export type Vec3 = [number, number, number];
export type Euler3 = [number, number, number]; // degrees, XYZ

/** PBR material of one part-slot (index into PlaceableRecipe.materials). */
export interface MaterialSpec {
  /** texture id "{texCategory}/{name}" -> public/assets/objects/tex/{texCategory}/{name}.png (optional) */
  tex?: string;
  /** albedo tint (multiplies texture); default #ffffff */
  color?: string;
  /** 0..1, default 0.85 */
  roughness?: number;
  /** 0..1, default 0 */
  metalness?: number;
  emissive?: string;
  emissiveIntensity?: number;
  transparent?: boolean;
  opacity?: number;
  /** cutout threshold (grills, foliage) — requires alpha in texture */
  alphaTest?: number;
  side?: "front" | "back" | "double";
}

/** One color variant; partColors[i] overrides materials[i].color. */
export interface VariantSpec {
  name: string;
  partColors?: (string | undefined)[];
}

/** UV transform applied on top of the op's default mapping. */
export interface UvTransform {
  scale?: Vec2;
  offset?: Vec2;
}

/**
 * Geometry primitive recipe. Common fields on every op; `size`/`profile`/`shape`/`path`
 * are op-specific (see PART1-OBJECT-SPEC.md §3 for the exact table).
 */
export interface PartRecipe {
  op: "box" | "plane" | "cyl" | "cone" | "sphere" | "lathe" | "extrude" | "tube" | "raw";
  /** box:[w,h,d] plane:[w,h] cyl:[rTop,rBottom,h] cone:[r,h] sphere:[r] */
  size?: Vec3;
  /** cyl/cone/sphere/lathe/tube: radial segments (default 12; tube: per path segment, default 4) */
  seg?: number;
  /** cyl only */
  smooth?: boolean;
  capped?: boolean;
  /** lathe only: [[r, y], ...] r >= 0, y ascending */
  profile?: Array<[number, number]>;
  /** extrude only: closed 2D outline [[x, y], ...] CCW */
  shape?: Array<[number, number]>;
  /** extrude only */
  depth?: number;
  bevel?: boolean;
  /** tube only: polyline of points */
  path?: Vec3[];
  /** tube only: radius */
  r?: number;
  /** raw only */
  positions?: number[];
  normals?: number[];
  uvs?: number[];
  indices?: number[];

  /** part center (raw: unused, vertices are explicit) */
  pos?: Vec3;
  /** degrees XYZ */
  rot?: Euler3;
  /** material index into PlaceableRecipe.materials */
  mat?: number;
  /** duplicate this part mirrored across the x=0 ("x") or z=0 ("z") plane */
  mirror?: "x" | "z";
  uv?: UvTransform;
}

export interface PlaceableRecipe {
  /** MUST equal the filename without .json */
  id: string;
  label: string;
  /** MUST equal the catalog subfolder */
  category: string;
  /** "class:default" (default) | "class:detail" | "class:hero" | "class:vegetation" via tags */
  tags: string[];
  /** [W, H, D] meters; geometry must fit (QA tolerance +2 cm) */
  bbox: Vec3;
  materials: MaterialSpec[];
  /** 3–6 color variants for colorable objects */
  variants?: VariantSpec[];
  /** LOD0 — full detail parts */
  parts: PartRecipe[];
  /** optional; build_lods.py auto-fills when missing */
  lod1?: PartRecipe[];
  lod2?: PartRecipe[];
  /** named attachment points in object space (e.g. lightEmit) for Part-2 */
  anchors?: Record<string, Vec3>;
  notes?: string;
}

/** Entry of the generated public/assets/objects/index.json. */
export interface ObjectIndexEntry {
  id: string;
  category: string;
  label: string;
  bbox: Vec3;
  tags: string[];
  variants?: number;
  /** triangle counts after QA: [lod0, lod1, lod2] */
  tris?: [number, number, number];
}

export interface ObjectIndex {
  version: 1;
  generatedAt: string;
  categories: Record<string, { count: number; ids: string[] }>;
  objects: Record<string, ObjectIndexEntry>;
}

export const BUDGETS: Record<string, [number, number, number]> = {
  default: [350, 140, 60],
  detail: [1200, 450, 180],
  hero: [3000, 1000, 350],
  vegetation: [800, 300, 100],
};

export function classOf(recipe: PlaceableRecipe): string {
  for (const t of recipe.tags) {
    const m = /^class:(\w+)$/.exec(t);
    if (m && BUDGETS[m[1]]) return m[1];
  }
  return "default";
}
