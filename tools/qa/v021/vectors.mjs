// Freeze deterministic oracle values for every DSL operation. Keep mirror winding,
// odd segment counts, degenerate inputs and partial attributes covered even if the
// live catalog stops using them.
import { evaluateGeometry, geometryBytes } from "./oracle.mjs";
import { writeFileSync, readFileSync } from "node:fs";
import { crc32 } from "node:zlib";

const parts = [
  { op: "box" },
  { op: "plane", size: [2, 0.5], rot: [-90, 0, 45], pos: [2, 0.5, 1] },
  { op: "cyl", size: [0.25, 0.5, 2], seg: 7 },
  { op: "cyl", size: [0, 0.4, 0.75], seg: 4.5, smooth: false, capped: false },
  { op: "cyl", size: [0, 0.45, 1.1], seg: 5, smooth: false, mirror: "z" },
  { op: "cone", size: [0.4, 1.25], seg: 5 },
  { op: "cone", seg: 2, capped: false },
  { op: "sphere", seg: 5, size: [0.25] },
  {
    op: "lathe",
    profile: [
      [0, 0],
      [0.3, 0.2],
      [0.2, 0.65],
      [0, 0.8],
    ],
    seg: 7,
  },
  {
    op: "lathe",
    profile: [
      [0.1, 0.15],
      [0.1, 0.15],
    ],
    seg: 3,
  },
  {
    op: "extrude",
    shape: [
      [0, 0],
      [1, 0],
      [0.75, 0.8],
      [0.1, 0.5],
    ],
    depth: 0.17,
  },
  {
    op: "extrude",
    shape: [
      [0, 0],
      [1, 0],
      [0.75, 0.8],
      [0.1, 0.5],
    ],
    depth: 0.17,
    bevel: true,
  },
  {
    op: "tube",
    path: [
      [0.1, 0.1, 0],
      [0.1, 1, 0],
      [1.5, 1, 0.7],
      [1.6, 3.1, -0.2],
    ],
    seg: 7,
    r: 0.07,
  },
  {
    op: "tube",
    path: [
      [0, 0, 0],
      [0, 0, 0],
      [0, 0, 1],
    ],
  },
  {
    op: "raw",
    positions: [0, 0, 0, 1, 0, 0, 1, 1, 0],
    normals: [0, 0, -1],
    uvs: [0.3, 0.2],
    indices: [0, 1, 2, 4, 5, 6, -1, 1, 2, 1],
    pos: [44, 75, 96],
  },
  {
    op: "raw",
    positions: [0, 0, 0, 1, 0, 0, 1, 1, 0],
    normals: [0, 0, 1, 0, 0, 1, 0, 0, 1],
    uvs: [0, 0, 1, 0, 1, 1],
    indices: [0, 1, 2],
    rot: [5, 20, 70],
    mirror: "z",
  },
  {
    op: "box",
    size: [0.5, 0.75, 2],
    pos: [1, 0.4, 1.5],
    rot: [15, 20, 70],
    mirror: "x",
    uv: { scale: [4.5, -2], offset: [0.125, 0.25] },
  },
];
const recipes = parts.map((part, i) => ({ id: part.op + "-" + i, parts: [part] }));
recipes.push(
  { id: "empty", parts: [{ op: "lathe" }, { op: "tube" }, { op: "extrude" }, { op: "raw" }] },
  {
    id: "material-order",
    parts: [
      { ...parts[1], mat: 4 },
      { ...parts[0], mat: 2 },
      { ...parts[1], mat: 4 },
    ],
  },
  { id: "degrade", parts: [parts[0]], lod1: [parts[1]], lod2: [] },
  { id: "select", parts: [parts[1]], lod1: [parts[3]], lod2: [parts[4]] },
);
const output = recipes.flatMap((recipe) =>
  (recipe.lod1 ? [0, 1, 2] : [0]).map((lod) => {
    const e = evaluateGeometry(recipe, lod);
    return { recipe, lod, tris: e.tris, crc32: crc32(geometryBytes(e)) };
  }),
);
console.log(
  output.length,
  "vectors",
  output.reduce((n, v) => n + v.tris, 0),
  "triangles",
);
const vectorFile = process.argv[2] || "vectors.json";
const expected = "[\n" + output.map((v) => "  " + JSON.stringify(v)).join(",\n") + "\n]\n";
if (process.argv.includes("--check")) {
  if (expected !== readFileSync(vectorFile, "utf8")) throw new Error("Golden vector drift");
} else writeFileSync(vectorFile, expected);
