// Fixed world-space cameras from the heightfield + named road centerlines at f18672c.
// Keep the actual world Y stable across captures, including later terrain corrections.
import { readFileSync } from "node:fs";
const h = readFileSync(
  process.env.JW_ROOT ? process.env.JW_ROOT + "/public/world/heightmap.bin" : "public/world/heightmap.bin",
);
function elev(x, z) {
  const fx = ((x + 4000) * 1023) / 8000,
    fz = ((z + 4000) * 1023) / 8000;
  const i = Math.floor(fx),
    j = Math.floor(fz),
    u = fx - i,
    v = fz - j;
  const at = (i, j) => h.readUInt16LE(2 * (1024 * j + i)) * 0.01;
  return (
    ((1 - u) * at(i, j) + u * at(i + 1, j)) * (1 - v) + ((1 - u) * at(i, j + 1) + u * at(i + 1, j + 1)) * v
  );
}

// x, z, height above grade, heading (degrees clockwise from north), pitch
const survey = [
  ["walled", 1396, 1476, 7, 269, 5], // z21, Hawa Mahal east facade
  ["bazaar", 1485, 2221, 3.8, 350, -1], // z23, on Johari Bazar
  ["jal", 2114, -2232, 15, 298, -5], // z08, Man Sagar
  ["nahargarh", -326, 539, 6, 52, 4], // z14, climb to fort
  ["ajmer", -990, 3358, 3.8, 46, -4], // z29, Ajmer Road
  ["rail", -2996.5, 915, 5.3, 306, -5], // z18, locomotive yard
];
const detail = [
  ["water", 2069, -2254, 6, 298, -2],
  ["glass", -2534, 2210, 5, 202, 3],
  ["ground", -1029, 3406, 1.8, 38, -21],
  ["window", -1000.5, 3361, 4.5, 280, 4],
  ["pool", -986, 3358, 4, 327, -8],
  ["market", 1478, 2194, 2.5, 272, -3],
  ["viaduct", -3890, 1642, 10, 76, -7],
  ["science", -2030, 755, 21, 292, -11],
];
const hours = { day: 10, golden: 17.5, night: 21.5, dawn: 6.5 };
const pose = ([area, x, z, dy, heading, pitch], tier, period, close = false) => {
  const alt = +(elev(x, z) + dy).toFixed(2);
  const t = hours[period],
    name = [area, tier, period].join("-");
  const p = { auto: 1, pos: [x, z], alt, heading, pitch, tier, t, pr: 1, rd: 800, doy: 80, lunar: 0.5 };
  return { name, area, tier, period, close, t, params: p, qs: "?" + new URLSearchParams(p) };
};
export const tiers = ["potato", "high", "ultra"];
export const grid = survey.flatMap((v) =>
  tiers.flatMap((tier) => ["day", "golden", "night"].map((period) => pose(v, tier, period))),
);
export const closeups = detail.flatMap((v) =>
  ({
    water: ["dawn", "golden", "night"],
    window: ["night"],
    pool: ["night"],
    market: ["night"],
    glass: ["day"],
    ground: ["day"],
    viaduct: ["golden"],
    science: ["night"],
  })[v[0]].map((p) => pose(v, "high", p, true)),
);
export const low = survey.map((v, i) => pose(v, "low", ["day", "golden", "night"][i % 3]));
export const all = [...grid, ...closeups];
