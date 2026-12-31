import * as T from "three";
import { bakeRoom, type Furnishing, type Pattern } from "./roomMesh";
import { portal } from "./kitchenPlan";

// A single shared indexed batch. Contact, animation and brass highlights
// are evaluated in the same room coordinates as the other room. Build it
// only if someone opens the connecting door, never on a street approach.
export function kitchenMesh() {
  const box = new T.BoxGeometry();
  const round = new T.CylinderGeometry(0.5, 0.5, 1, 12);
  const bowl = new T.CylinderGeometry(0.5, 0.32, 1, 14, 1, true);
  const fruit = new T.SphereGeometry(0.5, 9, 6);
  const shade = new T.CylinderGeometry(0.18, 0.5, 1, 18, 1, true);
  const handle = new T.TorusGeometry(0.36, 0.066, 5, 13, Math.PI);
  const parts: Furnishing[] = [];
  const t = new T.Object3D();
  function put(
    pattern: Pattern,
    color: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    shape: T.BufferGeometry = box,
    ry = 0,
    rz = 0,
    rx = 0,
  ) {
    t.position.set(x, y, z);
    t.scale.set(w, h, d);
    t.rotation.set(rx, ry, rz);
    t.updateMatrix();
    parts.push({ shape, pattern, color, matrix: t.matrix.clone() });
  }
  const plaster = 0xf1d8ac,
    gold = 0xcf883b,
    brass = 0xe5b157,
    teak = 0x8c4f2c,
    wood = 0x633721,
    cream = 0xffe8c7,
    blue = 0x125a60,
    ink = 0x20292c,
    stone = 0x534c46,
    terracotta = 0xb84a2b,
    steel = 0x999c9a;
  // Limewash and a pale flagstone floor over the door threshold.
  put("kFloor", 0xd7b385, 5.85, -0.05, 0.8, 5.3, 0.1, 5.6);
  put("plain", plaster, 5.85, 3.46, 0.8, 5.32, 0.12, 5.6);
  for (const z of [-2.05, 3.65]) {
    put("plain", plaster, 5.9, 1.7, z, 5.24, 3.4, 0.1);
    put("oak", wood, 5.9, 3.25, z < 0 ? -1.98 : 3.58, 5.22, 0.136, 0.1);
    put("oak", teak, 5.9, 0.095, z < 0 ? -1.96 : 3.56, 5.22, 0.19, 0.1);
  }
  put("plain", plaster, 8.55, 1.7, 0.8, 0.1, 3.4, 5.6);
  put("oak", teak, 8.46, 0.095, 0.8, 0.1, 0.19, 5.6);
  for (const x of [3.39, 8.41]) {
    put("oak", wood, x, 3.25, 0.8, 0.18, 0.15, 5.6);
    put("trim", brass, x, 3.135, 0.8, 0.11, 0.04, 5.6);
  }
  for (const z of [-1.19, 0.222, 1.61, 3.01]) put("oak", teak, 5.9, 3.356, z, 5.2, 0.118, 0.11);
  const lo = portal.z - portal.half,
    hi = portal.z + portal.half;
  put("plain", plaster, 3.257, 1.7, (-2 + lo) / 2, 0.086, 3.4, 2 + lo);
  put("plain", plaster, 3.257, 1.7, (hi + 3.6) / 2, 0.086, 3.4, 3.6 - hi);
  put("plain", plaster, 3.257, (portal.head + 3.4) / 2, portal.z, 0.086, 3.4 - portal.head, hi - lo);
  for (const z of [lo - 0.05, hi + 0.05]) put("oak", teak, 3.31, 1.19, z, 0.135, 2.38, 0.115);
  put("oak", wood, 3.31, 2.414, portal.z, 0.17, 0.134, 1.62);
  put("pocket", teak, 3.283, 1.18, portal.z, 0.012, 2.36, 1.352);

  // Main run. Open sink cutout in the worktop, silver liner and curved
  // tap. The stream terminates on the bottom of the real recessed bowl.
  put("plain", ink, 5.9, 0.42, -1.68, 5.16, 0.84, 0.62);
  put("ceramic", cream, 5.91, 1.35, -1.986, 5.17, 0.94, 0.032);
  put("ceramic", cream, 8.477, 1.35, -0.29, 0.046, 0.94, 3.44);
  put("granite", stone, 3.855, 0.906, -1.631, 1.11, 0.083, 0.711);
  put("granite", stone, 6.915, 0.906, -1.631, 3.17, 0.083, 0.711);
  for (const z of [-1.925, -1.337]) put("granite", stone, 4.87, 0.906, z, 0.92, 0.083, 0.123);
  for (const z of [-1.868, -1.394]) put("copper", steel, 4.87, 0.89, z, 0.91, 0.1, 0.015);
  for (const x of [4.41, 5.33]) put("copper", steel, x, 0.89, -1.631, 0.015, 0.1, 0.47);
  put("bowl", steel, 4.87, 0.845, -1.631, 0.92, 0.018, 0.47);
  put("iron", ink, 4.87, 0.856, -1.638, 0.11, 0.006, 0.11, round);
  put("copper", steel, 4.87, 1.066, -1.919, 0.043, 0.25, 0.043, round);
  put("copper", steel, 4.87, 1.185, -1.788, 0.353, 0.355, 0.32, handle, Math.PI / 2);
  put("copper", steel, 4.87, 1.171, -1.661, 0.052, 0.057, 0.052, round);
  put("stream", 0xd1ecf2, 4.87, 0.997, -1.661, 0.023, 0.293, 0.023, round);
  put("copper", steel, 4.99, 0.987, -1.914, 0.082, 0.077, 0.079, round);
  put("copper", steel, 5.035, 1.027, -1.914, 0.139, 0.024, 0.03);
  // Window over the basin, shaped lintel, fluted sill and iron grille.
  put("window", 0x94bed1, 4.87, 1.947, -1.947, 1.7, 1.63, 0.03);
  for (const x of [4.0, 4.87, 5.74]) put("oak", wood, x, 1.947, -1.91, 0.072, 1.71, 0.084);
  for (const y of [1.108, 2.358, 2.79]) put("oak", teak, 4.87, y, -1.887, 1.87, 0.076, 0.146);
  for (let i = 1; i < 8; i++) if (i !== 4) put("iron", ink, 4 + i * 0.2175, 1.74, -1.888, 0.012, 1.18, 0.017);
  put("iron", ink, 4.87, 1.687, -1.88, 1.7, 0.02, 0.023);
  // Raised panel cupboard fronts. A dark recess around each door and
  // the small hand pulls remain visible at a grazing angle.
  function panel(x: number, y: number, z: number, w: number, h: number, side = false, tone = blue) {
    const place = (
      pat: Pattern,
      col: number,
      u: number,
      v: number,
      front: number,
      width: number,
      height: number,
      d: number,
    ) => {
      if (side) put(pat, col, x - front, y + v, z + u, d, height, width);
      else put(pat, col, x + u, y + v, z + front, width, height, d);
    };
    place("oak", tone, 0, 0, 0, w, h, 0.049);
    place("oak", tone, 0, 0, 0.024, w - 0.119, h - 0.104, 0.023);
    place("copper", brass, w * 0.27, h * 0.3, 0.066, 0.111, 0.023, 0.049);
  }
  for (let i = 0; i < 7; i++) {
    const x = 3.62 + i * 0.64;
    if (i === 4 || i === 5) for (let j = 0; j < 3; j++) panel(x, 0.234 + 0.245 * j, -1.35, 0.622, 0.231);
    else panel(x, 0.463, -1.35, 0.622, 0.75);
  }
  put("plain", ink, 8.155, 0.426, 0.014, 0.617, 0.852, 2.68);
  put("granite", stone, 8.133, 0.906, 0.023, 0.73, 0.083, 2.62);
  for (let i = 0; i < 4; i++) panel(7.817, 0.46, -0.965 + 0.648 * i, 0.62, 0.749, true);
  // Cooktop, knobs, a handled copper pot and extractor.
  put("iron", ink, 6.851, 0.968, -1.626, 1.31, 0.053, 0.58);
  for (const x of [6.5, 7.18]) {
    put("copper", steel, x, 1.003, -1.7, 0.389, 0.019, 0.389, round);
    put("iron", ink, x, 1.014, -1.7, 0.341, 0.019, 0.341, round);
    put("copper", steel, x, 1.021, -1.412, 0.092, 0.052, 0.092, round);
  }
  put("copper", 0xd66d37, 6.5, 1.137, -1.7, 0.385, 0.223, 0.385, round);
  put("copper", brass, 6.5, 1.256, -1.7, 0.418, 0.025, 0.418, round);
  put("iron", ink, 6.5, 1.289, -1.7, 0.127, 0.054, 0.127, round);
  for (const x of [6.266, 6.734]) put("iron", ink, x, 1.201, -1.7, 0.127, 0.044, 0.116);
  put("copper", steel, 6.851, 2.7, -1.79, 0.51, 1.398, 0.376);
  put("iron", ink, 6.851, 2.02, -1.713, 1.325, 0.154, 0.568);
  put("work", cream, 6.851, 1.938, -1.481, 1.18, 0.014, 0.056);
  for (const x of [3.646, 6.015, 7.921]) {
    const w = x > 7 ? 0.81 : 0.49;
    put("oak", wood, x, 2.335, -1.775, w, 1.129, 0.412);
    panel(x, 2.335, -1.548, w - 0.022, 1.11, false, teak);
    put("work", cream, x, 1.768, -1.597, w - 0.044, 0.014, 0.061);
  }
  // A roll-up tambour on the right reveals a spice cupboard.
  put("oak", wood, 8.464, 2.259, 0.04, 0.053, 1.124, 2.268);
  for (const z of [-1.08, 1.16]) put("oak", wood, 8.238, 2.259, z, 0.477, 1.124, 0.054);
  for (const y of [1.724, 2.247, 2.794]) put("oak", teak, 8.227, y, 0.04, 0.475, 0.064, 2.24);
  put("rack", teak, 7.966, 2.26, 0.04, 0.043, 1.032, 2.19);
  put("work", cream, 8.014, 1.687, 0.04, 0.048, 0.019, 2.185);
  for (let i = 0; i < 7; i++) {
    const z = -0.86 + i * 0.295;
    const h = 0.214 + (i % 3) * 0.058;
    put(
      "glass",
      [0xe99c26, 0xa83b22, 0xd6bf80, 0x687844][i % 4],
      8.2,
      1.76 + h * 0.5,
      z,
      0.217,
      h,
      0.217,
      round,
    );
    put("copper", gold, 8.2, 1.783 + h, z, 0.218, 0.044, 0.218, round);
    put("ceramic", cream, 8.21, 2.39, z, 0.19, 0.219, 0.19, round);
  }
  // Larder opposite the kitchen counter.
  put("oak", wood, 3.567, 1.345, -0.163, 0.53, 2.69, 2.61);
  for (const z of [-1.125, -0.48, 0.165, 0.81]) {
    put("oak", blue, 3.854, 1.317, z, 0.045, 2.399, 0.621);
    for (const y of [0.693, 1.931]) put("oak", blue, 3.88, y, z, 0.027, 1.012, 0.472);
    put("copper", brass, 3.92, 1.348, z + 0.21, 0.078, 0.284, 0.026);
  }
  // Breakfast table, woven runner, a long bench and two place settings.
  put("dinner", teak, 6.39, 0.785, 1.959, 1.63, 0.103, 0.931);
  put("clothRunner", terracotta, 6.39, 0.845, 1.959, 0.468, 0.017, 0.921);
  for (const z of [1.615, 2.312, 2.754])
    for (const x of [5.73, 7.05]) {
      const h = z > 2.4 ? 0.43 : 0.744;
      put("oak", wood, x, h / 2, z, 0.105, h, 0.105);
    }
  put("oak", wood, 6.39, 0.468, 2.754, 1.606, 0.114, 0.477);
  put("plain", blue, 6.39, 0.568, 2.754, 1.573, 0.103, 0.442);
  for (const x of [5.925, 6.855]) {
    put("ceramic", cream, x, 0.848, 2.027, 0.364, 0.024, 0.364, round);
    put("dinner", brass, x, 0.862, 2.027, 0.321, 0.009, 0.321, round);
    put("ceramic", cream, x, 0.871, 2.027, 0.303, 0.012, 0.303, round);
    put("copper", steel, x + 0.201, 0.849, 2.027, 0.022, 0.023, 0.287);
    put("ceramic", cream, x, 0.902, 1.716, 0.129, 0.128, 0.129, round);
    put("iron", wood, x, 0.966, 1.716, 0.11, 0.005, 0.11, round);
  }
  put("copper", gold, 6.39, 0.919, 1.954, 0.374, 0.125, 0.374, bowl);
  for (let i = 0; i < 4; i++) {
    const x = 6.39 + 0.077 * Math.sin(i * 2.1);
    put(
      "plain",
      [0xe87613, 0xa3a446, 0xcc4722, 0xe8a523][i],
      x,
      i === 3 ? 1.039 : 0.96,
      1.954 + 0.073 * Math.cos(i * 2.1),
      0.136,
      0.129,
      0.136,
      fruit,
    );
  }
  put("iron", ink, 6.39, 2.948, 1.959, 0.024, 0.925, 0.024, round);
  put("copper", gold, 6.39, 2.504, 1.959, 0.697, 0.299, 0.697, shade);
  put("light", cream, 6.39, 2.359, 1.959, 0.65, 0.021, 0.65, round);
  // The eye can reach the portal from either side. Keep the return faces.
  const sight = new T.Box3(new T.Vector3(3.19, 1.21, -1.1), new T.Vector3(8.23, 1.71, 3.22));
  const g = bakeRoom(parts, "salon", [], sight);
  g.name = "Dining kitchen";
  for (const shape of [box, round, bowl, fruit, shade, handle]) shape.dispose();
  return g;
}
