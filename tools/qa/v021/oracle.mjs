// Evaluate the independently authored TS interpreter and the W31 synchronous
// worker fallback in Node. No browser, Rust compiler or generated TS sources.
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import ts from "typescript";
import { Color } from "three";

const root = process.env.JW_ROOT || process.cwd();
export const objects = resolve(root, "public/assets/objects");
export const world = resolve(root, "public/world/part2");
export const jsonFile = (path) => JSON.parse(readFileSync(path, "utf8"));

const transpile = (name, types = "") => {
  const path = resolve(root, "src/game/objects", name + ".ts");
  const { outputText } = ts.transpileModule(readFileSync(path, "utf8"), {
    fileName: path,
    compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext },
  });
  const js = outputText
    .replace('from "three"', 'from "' + import.meta.resolve("three") + '"')
    .replace('from "./types"', 'from "' + types + '"');
  return "data:text/javascript;base64," + Buffer.from(js).toString("base64");
};
const interpreter = await import(transpile("interpreter", transpile("types")));
const { Part2BakePool } = await import(transpile("part2Worker"));
const pool = new Part2BakePool();
export const evaluateGeometry = interpreter.evaluateGeometry;

export const catalog = jsonFile(resolve(objects, "index.json")).objects;
export const ids = Object.keys(catalog).sort();
export const recipeIndex = new Map(ids.map((id, i) => [id, i]));
export const recipe = (id) => jsonFile(resolve(objects, "catalog", catalog[id].category, id + ".json"));
export const sources = new Map();
const zones = jsonFile(resolve(world, "zones.json")).zones;
for (const overlay of [false, true])
  for (const zone of zones) {
    for (const key of overlay ? (zone.overlay ? (zone.overlayChunks ?? []) : []) : zone.chunks) {
      if (!overlay && sources.has(key)) continue;
      if (!sources.has(key)) sources.set(key, []);
      sources.get(key).push(resolve(world, zone.id, "chunks", key + ".json"));
    }
  }
export const placements = (key) => sources.get(key).flatMap((path) => jsonFile(path).placements);

function metaFor(r) {
  const vars = r.variants ?? [];
  const color = (hex) => (hex ? new Color(hex).toArray() : null);
  return {
    layer: { vegetation: "trees", lights: "lights", roads: "roads" }[r.category] ?? "buildings",
    variantNames: vars.map((v) => v.name),
    variantColors: vars.map((v) => color(v.partColors?.find(Boolean))),
    baseColor: vars.length ? color(r.materials[0]?.color) : null,
  };
}
export function table(recipes) {
  return Object.fromEntries(recipes.map((r) => [r.id, metaFor(r)]));
}
export const bakeChunk = (key, p, meta) => pool.bake(key, p, meta);

export function u32(values) {
  return Buffer.from(Uint32Array.from(values).buffer);
}
export const bytes = (a) => Buffer.from(a.buffer, a.byteOffset, a.byteLength);
export function geometryBytes(out) {
  return Buffer.concat([
    u32([out.parts.length]),
    ...out.parts.flatMap((p) => [
      u32([p.mat, p.positions.length / 3, p.indices.length]),
      bytes(p.positions),
      bytes(p.normals),
      bytes(p.uvs),
      bytes(p.indices),
    ]),
  ]);
}
export function batchBytes(out) {
  const layers = ["buildings", "roads", "trees", "lights"];
  return Buffer.concat([
    u32([out.totalPlacements, out.layers.length]),
    ...out.layers.flatMap((l) => [
      u32([layers.indexOf(l.layer), l.quadrant, l.groups.length]),
      bytes(Float32Array.from(l.sphere)),
      ...l.groups.flatMap((g) => [
        u32([recipeIndex.get(g.recipeId), g.count]),
        bytes(g.matrices),
        bytes(g.colors),
      ]),
    ]),
  ]);
}
