#!/usr/bin/env node
/**
 * Part 5 — Work Order 6 (Zone z10: Jhotwara West & Village Fringe)
 * Playwright headless capture harness (SwiftShader WebGL, 1 scene per browser, exact heightmap AGL).
 *
 * Usage:
 *   node research/qa/part5-w6/capture_w6.mjs --mode before [--base http://localhost:3155]
 *   node research/qa/part5-w6/capture_w6.mjs --mode after  [--pick "^ba0[1-5]"] [--force]
 *   node research/qa/part5-w6/capture_w6.mjs --mode grade  [--pick "^ba0[1-3]"]
 */
import { createRequire } from "node:module";
import { readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("/tmp/pw/node_modules/playwright-core");

const __dir = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(__dir, "../../..");

// --- Exact Heightfield sampler (matches src/engine/heightfield.ts) ---
const manifest = JSON.parse(readFileSync(resolve(ROOT, "public/world/manifest.json"), "utf8"));
const HM_RES = manifest.heightmap.res;
const SIZE_M = manifest.sizeM;
const hmBuf = readFileSync(resolve(ROOT, "public/world/heightmap.bin"));
const hmData = new Uint16Array(hmBuf.buffer, hmBuf.byteOffset, hmBuf.byteLength / 2);

function heightAt(x, z) {
  const half = SIZE_M * 0.5;
  const fx = ((x + half) / SIZE_M) * (HM_RES - 1);
  const fz = ((z + half) / SIZE_M) * (HM_RES - 1);
  const cx = Math.min(HM_RES - 2, Math.max(0, Math.floor(fx)));
  const cz = Math.min(HM_RES - 2, Math.max(0, Math.floor(fz)));
  const tx = Math.min(1, Math.max(0, fx - cx));
  const tz = Math.min(1, Math.max(0, fz - cz));
  const i = cz * HM_RES + cx;
  const top = hmData[i] + (hmData[i + 1] - hmData[i]) * tx;
  const bot = hmData[i + HM_RES] + (hmData[i + HM_RES + 1] - hmData[i + HM_RES]) * tx;
  return (top + (bot - top) * tz) / 100;
}

function groundMeshHeightAt(x, z, chunkSizeM = 400, gridN = 51) {
  const half = SIZE_M * 0.5;
  const gridChunks = Math.max(1, Math.round(SIZE_M / chunkSizeM));
  const ci = Math.max(0, Math.min(gridChunks - 1, Math.floor((x + half) / chunkSizeM)));
  const cj = Math.max(0, Math.min(gridChunks - 1, Math.floor((z + half) / chunkSizeM)));
  const x0 = -half + ci * chunkSizeM;
  const z0 = -half + cj * chunkSizeM;
  const step = chunkSizeM / (gridN - 1);
  const gx = Math.max(0, Math.min(gridN - 2, Math.floor((x - x0) / step)));
  const gz = Math.max(0, Math.min(gridN - 2, Math.floor((z - z0) / step)));
  const lx = Math.max(0, Math.min(1, (x - (x0 + gx * step)) / step));
  const lz = Math.max(0, Math.min(1, (z - (z0 + gz * step)) / step));
  const vx0 = x0 + gx * step;
  const vz0 = z0 + gz * step;
  const y00 = heightAt(vx0, vz0) + 0.02;
  const y10 = heightAt(vx0 + step, vz0) + 0.02;
  const y01 = heightAt(vx0, vz0 + step) + 0.02;
  const y11 = heightAt(vx0 + step, vz0 + step) + 0.02;
  if (lx + lz <= 1) return y00 + lx * (y10 - y00) + lz * (y01 - y00);
  return y11 + (1 - lx) * (y01 - y11) + (1 - lz) * (y10 - y11);
}

// Compute yaw (deg) looking from (x,z) to (tx,tz) in Three.js FreeCam convention
// In Jaipur-Wednesday FreeCam: yaw=0 looks -Z (North), yaw=90 looks -X (West), yaw=-90/270 looks +X (East), yaw=180 looks +Z (South).
function yawTo(x, z, tx, tz) {
  const dx = tx - x;
  const dz = tz - z;
  const rad = Math.atan2(dx, -dz);
  return Math.round(((rad * 180) / Math.PI + 360) % 360);
}

// --- 60 Camera Definitions (168 total distinct frames across ToDs) ---
// Categories: street, landmark, intersection, rooftop, skyline, ground, yard, closeup_kb, closeup_md, closeup_mkt
const CAMERAS = [
  // === 10 BEFORE/AFTER HERO CAMERAS (3 ToDs = 30 shots) ===
  { id: "ba01", chunk: "c5_8", cat: "landmark", label: "Vidyadhar Nagar Sec 6-9 Gated Entry & Auto Stand", x: -1924, z: -440, agl: 2.2, yaw: yawTo(-1924, -440, -1910, -455), pitch: -6, tods: ["day", "golden", "night"] },
  { id: "ba02", chunk: "c5_8", cat: "street", label: "Naya Khera Kirana Shop Street", x: -1940, z: -742, agl: 2.0, yaw: yawTo(-1940, -742, -1928, -755), pitch: -5, tods: ["day", "golden", "night"] },
  { id: "ba03", chunk: "c5_8", cat: "landmark", label: "Shankar Colony 3F Balcony Flat & Peepal Chowk", x: -1680, z: -690, agl: 2.5, yaw: yawTo(-1680, -690, -1664, -702), pitch: -4, tods: ["day", "golden", "night"] },
  { id: "ba04", chunk: "c5_7", cat: "intersection", label: "Naya Khera Coaching Chowk & Chai Tapri", x: -1810, z: -948, agl: 2.2, yaw: yawTo(-1810, -948, -1795, -960), pitch: -6, tods: ["day", "golden", "night"] },
  { id: "ba05", chunk: "c5_7", cat: "landmark", label: "Jagdamba Colony Builder-Flat Construction Site", x: -1748, z: -1110, agl: 2.6, yaw: yawTo(-1748, -1110, -1730, -1125), pitch: -6, tods: ["day", "golden", "night"] },
  { id: "ba06", chunk: "c6_8", cat: "street", label: "Vivekanand Colony Bazaar & Auto Stand", x: -1530, z: -518, agl: 2.2, yaw: yawTo(-1530, -518, -1515, -530), pitch: -6, tods: ["day", "golden", "night"] },
  { id: "ba07", chunk: "c5_6", cat: "yard", label: "Kishan Bagh Dairy Shed, Hanuman Chabutra & Village Fringe", x: -1804, z: -1212, agl: 2.6, yaw: yawTo(-1804, -1212, -1782, -1224), pitch: -7, tods: ["day", "golden", "night"] },
  { id: "ba08", chunk: "c6_7", cat: "landmark", label: "Kishan Bagh Foothill Hamlet & Papad Ke Hanuman Ji Shrine", x: -1472, z: -945, agl: 2.5, yaw: yawTo(-1472, -945, -1455, -960), pitch: -6, tods: ["day", "golden", "night"] },
  { id: "ba09", chunk: "c9_8", cat: "landmark", label: "Nahargarh Western Ridge Road & 4-Pillar Chhatri", x: -286, z: -510, agl: 3.0, yaw: yawTo(-286, -510, -303, -527), pitch: -7, tods: ["day", "golden", "night"] },
  { id: "ba10", chunk: "c8_8", cat: "yard", label: "Aravalli Caretaker & Goat-Herder Hamlet", x: -438, z: -650, agl: 2.8, yaw: yawTo(-438, -650, -454, -664), pitch: -7, tods: ["day", "golden", "night"] },

  // === 34 ADDITIONAL TERRITORY CAMERAS (3 ToDs = 102 shots) ===
  // Street-level & wall continuity across urban colonies
  { id: "cam11", chunk: "c5_8", cat: "street", label: "Jagdamba Colony West Feeder Road", x: -1954, z: -600, agl: 2.0, yaw: 45, pitch: -5, tods: ["day", "golden", "night"] },
  { id: "cam12", chunk: "c5_8", cat: "street", label: "Krishna Colony Compound Wall Corridor", x: -1833.2, z: -568.5, agl: 2.0, yaw: 350, pitch: -5, tods: ["day", "golden", "night"] },
  { id: "cam13", chunk: "c5_8", cat: "street", label: "Shankar Colony Hanuman Chabutra & Peepal Chowk", x: -1680, z: -465, agl: 2.0, yaw: yawTo(-1680, -465, -1665, -475), pitch: -5, tods: ["day", "golden", "night"] },
  { id: "cam14", chunk: "c5_8", cat: "intersection", label: "Naya Khera South Crossroad", x: -1760, z: -640, agl: 2.2, yaw: 45, pitch: -6, tods: ["day", "golden", "night"] },
  { id: "cam15", chunk: "c5_7", cat: "street", label: "Sikar Road West Industrial Edge", x: -1955, z: -1020, agl: 2.0, yaw: 240, pitch: -5, tods: ["day", "golden", "night"] },
  { id: "cam16", chunk: "c5_7", cat: "street", label: "Vijay Vihar Residential Gali", x: -1710, z: -935, agl: 1.9, yaw: 20, pitch: -5, tods: ["day", "golden", "night"] },
  { id: "cam17", chunk: "c5_7", cat: "intersection", label: "AWHO Sugan Vihar & Sector 6 Junction", x: -1870, z: -875, agl: 2.3, yaw: 135, pitch: -6, tods: ["day", "golden", "night"] },
  { id: "cam18", chunk: "c6_8", cat: "street", label: "Papad Ke Hanuman Ji Bazaar Approach", x: -1465, z: -610, agl: 2.0, yaw: 300, pitch: -5, tods: ["day", "golden", "night"] },
  { id: "cam19", chunk: "c6_8", cat: "intersection", label: "Vivekanand-Shankar Colony Junction", x: -1565, z: -665, agl: 2.2, yaw: 215, pitch: -6, tods: ["day", "golden", "night"] },
  { id: "cam20", chunk: "c6_8", cat: "street", label: "Kishan Bagh West Gali Foothill Seam", x: -1355, z: -585, agl: 2.2, yaw: 270, pitch: -5, tods: ["day", "golden", "night"] },

  // Ground closeups (burial/float war verification)
  { id: "cam21", chunk: "c5_7", cat: "ground", label: "Ground Closeup: c5_7 Deepest Baseline Road Slab (-1933,-1005)", x: -1940, z: -1000, agl: 1.2, yaw: yawTo(-1940, -1000, -1933, -1005), pitch: -18, tods: ["day", "golden", "night"] },
  { id: "cam22", chunk: "c6_8", cat: "ground", label: "Ground Closeup: c6_8 Highest Baseline Road Slab (-1532,-684)", x: -1540, z: -678, agl: 1.2, yaw: yawTo(-1540, -678, -1532, -684), pitch: -18, tods: ["day", "golden", "night"] },
  { id: "cam23", chunk: "c5_8", cat: "ground", label: "Ground Closeup: c5_8 Kerb, Shoulder & Compound Wall Footing", x: -1895, z: -520, agl: 1.1, yaw: 280, pitch: -16, tods: ["day", "golden", "night"] },
  { id: "cam24", chunk: "c9_7", cat: "ground", label: "Ground Closeup: Nahargarh Ridge Road Slope Edge", x: -238, z: -985, agl: 1.3, yaw: 175, pitch: -16, tods: ["day", "golden", "night"] },

  // Rooftops / terraces (3+)
  { id: "cam25", chunk: "c5_8", cat: "rooftop", label: "Rooftop Overlook: Naya Khera South Terraces & Tanks", x: -1820, z: -610, agl: 13.5, yaw: 245, pitch: -15, tods: ["day", "golden", "night"] },
  { id: "cam26", chunk: "c5_7", cat: "rooftop", label: "Rooftop Overlook: Vidyadhar Nagar Edge & Coaching Belt", x: -1760, z: -960, agl: 14.0, yaw: 160, pitch: -16, tods: ["day", "golden", "night"] },
  { id: "cam27", chunk: "c6_8", cat: "rooftop", label: "Rooftop Overlook: Shankar Colony East Looking to Aravalli", x: -1550, z: -600, agl: 13.5, yaw: 85, pitch: -10, tods: ["day", "golden", "night"] },

  // Village fringe custom hero setpieces (brick kiln, scrapyard, roadside tea/puncture, dairy)
  { id: "cam28", chunk: "c5_6", cat: "landmark", label: "Village Fringe Brick Kiln (Bhatta) & Brick Stacks", x: -1862, z: -1315, agl: 2.8, yaw: yawTo(-1862, -1315, -1840, -1335), pitch: -6, tods: ["day", "golden", "night"] },
  { id: "cam29", chunk: "c5_6", cat: "yard", label: "Jhotwara Fringe Scrapyard & Junkyard Enclosure", x: -1728, z: -1285, agl: 2.4, yaw: yawTo(-1728, -1285, -1710, -1300), pitch: -7, tods: ["day", "golden", "night"] },
  { id: "cam30", chunk: "c6_7", cat: "street", label: "Roadside Tea & Puncture Repair Shack on Foothill Lane", x: -1520, z: -910, agl: 2.0, yaw: yawTo(-1520, -910, -1505, -922), pitch: -6, tods: ["day", "golden", "night"] },

  // Remaining chunks: dunes, ravines, escarpment watchposts, ridge road
  { id: "cam31", chunk: "c6_6", cat: "yard", label: "Kishan Bagh North Sand-Dune Depression & Neem Scrub", x: -1410, z: -1390, agl: 3.5, yaw: 230, pitch: -8, tods: ["day", "golden", "night"] },
  { id: "cam32", chunk: "c7_6", cat: "yard", label: "Aravalli North Ravine & Talus Slope", x: -1020, z: -1380, agl: 4.0, yaw: 200, pitch: -10, tods: ["day", "golden", "night"] },
  { id: "cam33", chunk: "c7_7", cat: "yard", label: "Mid-Escarpment Woodland & Quartzite Outcrop", x: -1010, z: -990, agl: 4.0, yaw: 250, pitch: -8, tods: ["day", "golden", "night"] },
  { id: "cam34", chunk: "c7_8", cat: "landmark", label: "Nahargarh Western Escarpment Round Watchpost", x: -1068, z: -535, agl: 2.8, yaw: yawTo(-1068, -535, -1050, -550), pitch: -6, tods: ["day", "golden", "night"] },
  { id: "cam35", chunk: "c8_6", cat: "yard", label: "Upper Aravalli North Ravine & Dry Scrub", x: -620, z: -1390, agl: 4.0, yaw: 180, pitch: -10, tods: ["day", "golden", "night"] },
  { id: "cam36", chunk: "c8_7", cat: "landmark", label: "Mid-Ridge Outpost Square Bastion", x: -568, z: -1035, agl: 2.8, yaw: yawTo(-568, -1035, -550, -1050), pitch: -6, tods: ["day", "golden", "night"] },
  { id: "cam37", chunk: "c9_6", cat: "street", label: "North Ridge Forest Trail Entry", x: -55, z: -1580, agl: 2.4, yaw: 120, pitch: -6, tods: ["day", "golden", "night"] },
  { id: "cam38", chunk: "c9_7", cat: "landmark", label: "Nahargarh Ridge Road North & Square Watchtower", x: -232, z: -1034, agl: 2.8, yaw: yawTo(-232, -1034, -250, -1050), pitch: -6, tods: ["day", "golden", "night"] },
  { id: "cam39", chunk: "c9_8", cat: "street", label: "Nahargarh Ridge Road South Lamp Corridor", x: -272, z: -430, agl: 2.4, yaw: 10, pitch: -6, tods: ["day", "golden", "night"] },

  // Extra urban street / border stitching cameras
  { id: "cam40", chunk: "c5_8", cat: "street", label: "West Border Stitch: x=-1995 Sikar Rd Fringe", x: -1982, z: -520, agl: 2.0, yaw: 90, pitch: -5, tods: ["day", "golden", "night"] },
  { id: "cam41", chunk: "c5_8", cat: "street", label: "South Border Stitch: z=-405 Colony Arterial", x: -1790, z: -415, agl: 2.2, yaw: 0, pitch: -6, tods: ["day", "golden", "night"] },
  { id: "cam42", chunk: "c5_7", cat: "street", label: "Naya Khera North Gali & Scooter Row", x: -1660, z: -1060, agl: 1.9, yaw: 90, pitch: -5, tods: ["day", "golden", "night"] },
  { id: "cam43", chunk: "c6_8", cat: "street", label: "Shankar Colony East Compound Wall & Gate", x: -1485, z: -740, agl: 2.0, yaw: 180, pitch: -5, tods: ["day", "golden", "night"] },
  { id: "cam44", chunk: "c5_6", cat: "street", label: "North Fringe Fodder Lane & Boundary Wall", x: -1765, z: -1255, agl: 2.0, yaw: 140, pitch: -6, tods: ["day", "golden", "night"] },

  // === 12 IN-SITU VERIFICATION-DEBT CLOSEUPS (kitchen_bath x4, micro_details x4, market x4) x 2 ToDs = 24 shots ===
  { id: "cu01", chunk: "c5_7", cat: "closeup_kb", label: "In-Situ Debt (kitchen_bath): Ceramic Barni & Phool Broom Courtyard", x: -1747.5, z: -985.5, agl: 1.4, yaw: yawTo(-1747.5, -985.5, -1750.6, -988.0), pitch: -16, tods: ["day", "golden"] },
  { id: "cu02", chunk: "c5_7", cat: "closeup_kb", label: "In-Situ Debt (kitchen_bath): Atta Drum & Kitchen Utility Corner", x: -1732.0, z: -999.0, agl: 1.4, yaw: yawTo(-1732.0, -999.0, -1735.5, -1001.8), pitch: -16, tods: ["day", "golden"] },
  { id: "cu03", chunk: "c5_7", cat: "closeup_kb", label: "In-Situ Debt (kitchen_bath): Porch Broom & Storage Barni", x: -1720.5, z: -898.0, agl: 1.4, yaw: yawTo(-1720.5, -898.0, -1723.1, -900.4), pitch: -16, tods: ["day", "golden"] },
  { id: "cu04", chunk: "c5_7", cat: "closeup_kb", label: "In-Situ Debt (kitchen_bath): Veranda Storage & Cleaning Gear", x: -1699.0, z: -929.5, agl: 1.4, yaw: yawTo(-1699.0, -929.5, -1701.6, -931.7), pitch: -16, tods: ["day", "golden"] },

  { id: "cu05", chunk: "c5_7", cat: "closeup_md", label: "In-Situ Debt (micro_details): Broken Taped Downpipe on Wall", x: -1742.0, z: -997.5, agl: 1.6, yaw: yawTo(-1742.0, -997.5, -1745.1, -1000.2), pitch: -12, tods: ["day", "golden"] },
  { id: "cu06", chunk: "c5_7", cat: "closeup_md", label: "In-Situ Debt (micro_details): Weathered Bullet CCTV Fixture", x: -1741.0, z: -985.5, agl: 1.8, yaw: yawTo(-1741.0, -985.5, -1744.0, -987.8), pitch: -10, tods: ["day", "golden"] },
  { id: "cu07", chunk: "c5_7", cat: "closeup_md", label: "In-Situ Debt (micro_details): Chipped Steel Bollard at Road Edge", x: -1631.5, z: -1014.0, agl: 1.3, yaw: yawTo(-1631.5, -1014.0, -1634.4, -1016.6), pitch: -16, tods: ["day", "golden"] },
  { id: "cu08", chunk: "c5_7", cat: "closeup_md", label: "In-Situ Debt (micro_details): Corner Rope Bollard at Gali Turn", x: -1612.5, z: -801.0, agl: 2.2, yaw: yawTo(-1612.5, -801.0, -1615.5, -803.5), pitch: -16, tods: ["day", "golden"] },

  { id: "cu09", chunk: "c5_7", cat: "closeup_mkt", label: "In-Situ Debt (market): Chai Tapri Cart & Plank Bench", x: -1784.0, z: -952.5, agl: 1.6, yaw: yawTo(-1784.0, -952.5, -1788.2, -956.3), pitch: -12, tods: ["day", "night"] },
  { id: "cu10", chunk: "c5_7", cat: "closeup_mkt", label: "In-Situ Debt (market): Book Stall at Coaching Chowk", x: -1783.5, z: -958.5, agl: 1.6, yaw: yawTo(-1783.5, -958.5, -1787.3, -961.2), pitch: -12, tods: ["day", "night"] },
  { id: "cu11", chunk: "c5_7", cat: "closeup_mkt", label: "In-Situ Debt (market): Bhajiya Stall on Colony Lane", x: -1737.0, z: -1005.5, agl: 1.6, yaw: yawTo(-1737.0, -1005.5, -1740.9, -1008.7), pitch: -12, tods: ["day", "night"] },
  { id: "cu12", chunk: "c5_7", cat: "closeup_mkt", label: "In-Situ Debt (market): Stepped Fruit Display Stand", x: -1758.5, z: -1002.0, agl: 1.6, yaw: yawTo(-1758.5, -1002.0, -1762.2, -1005.3), pitch: -12, tods: ["day", "night"] },

  // === 4 OUTSIDE-RECT SKYLINE CAMERAS LOOKING IN (3 ToDs = 12 shots) ===
  { id: "sky01", chunk: "outside_west", cat: "skyline", label: "Skyline from West (z09) Looking East into Naya Khera", x: -2110, z: -650, agl: 22.0, yaw: 90, pitch: -10, tods: ["day", "golden", "night"] },
  { id: "sky02", chunk: "outside_south", cat: "skyline", label: "Skyline from South (z14) Looking North into Jhotwara West", x: -1750, z: -290, agl: 24.0, yaw: 0, pitch: -10, tods: ["day", "golden", "night"] },
  { id: "sky03", chunk: "outside_north", cat: "skyline", label: "Skyline from North (z06) Looking South into Village Fringe", x: -1780, z: -1710, agl: 20.0, yaw: 180, pitch: -10, tods: ["day", "golden", "night"] },
  { id: "sky04", chunk: "outside_east", cat: "skyline", label: "Skyline from East (z11) Looking West onto Nahargarh Ridge", x: 110, z: -760, agl: 26.0, yaw: 270, pitch: -10, tods: ["day", "golden", "night"] },

  // === 12 EXTRA PASS-3 TERRITORY CAMERAS (3 ToDs = 36 shots -> 204 total after shots) ===
  { id: "x01", chunk: "c5_8", cat: "street", label: "Naya Khera East 2F House Row", x: -1622, z: -784, agl: 2.1, yaw: yawTo(-1622, -784, -1609, -798), pitch: -5, tods: ["day", "golden", "night"] },
  { id: "x02", chunk: "c5_8", cat: "street", label: "Vidyadhar Nagar West Shopfront Lane", x: -1908, z: -764, agl: 2.0, yaw: yawTo(-1908, -764, -1894, -778), pitch: -5, tods: ["day", "golden", "night"] },
  { id: "x03", chunk: "c5_8", cat: "street", label: "Krishna Colony 1F Homes & Wall Corridor", x: -1846, z: -590, agl: 2.0, yaw: yawTo(-1846, -590, -1832, -605), pitch: -5, tods: ["day", "golden", "night"] },
  { id: "x04", chunk: "c5_7", cat: "street", label: "Jagdamba Colony North 2F Terraces", x: -1744, z: -1140, agl: 2.1, yaw: yawTo(-1744, -1140, -1731, -1155), pitch: -5, tods: ["day", "golden", "night"] },
  { id: "x05", chunk: "c5_7", cat: "street", label: "Sikar Rd East Feeder Shopfront", x: -1910, z: -926, agl: 2.0, yaw: yawTo(-1910, -926, -1925, -941), pitch: -5, tods: ["day", "golden", "night"] },
  { id: "x06", chunk: "c5_7", cat: "street", label: "Coaching Belt Inner Gali", x: -1852, z: -976, agl: 2.0, yaw: yawTo(-1852, -976, -1838, -991), pitch: -5, tods: ["day", "golden", "night"] },
  { id: "x07", chunk: "c6_8", cat: "street", label: "Kishan Bagh Foothill Edge Shopfront", x: -1394, z: -740, agl: 2.1, yaw: yawTo(-1394, -740, -1378, -755), pitch: -5, tods: ["day", "golden", "night"] },
  { id: "x08", chunk: "c6_8", cat: "street", label: "Shankar Colony Mid-Block 2F Houses", x: -1498, z: -636, agl: 2.1, yaw: yawTo(-1498, -636, -1483, -651), pitch: -5, tods: ["day", "golden", "night"] },
  { id: "x09", chunk: "c6_8", cat: "street", label: "Vivekanand Colony East Lane", x: -1456, z: -658, agl: 2.0, yaw: yawTo(-1456, -658, -1442, -672), pitch: -5, tods: ["day", "golden", "night"] },
  { id: "x10", chunk: "c5_6", cat: "yard", label: "Kishan Bagh Dairy Fringe Reverse Angle", x: -1786, z: -1246, agl: 2.3, yaw: yawTo(-1786, -1246, -1771, -1233), pitch: -6, tods: ["day", "golden", "night"] },
  { id: "x11", chunk: "c6_7", cat: "street", label: "Kishan Bagh Foothill Shop & Grove", x: -1534, z: -948, agl: 2.1, yaw: yawTo(-1534, -948, -1518, -961), pitch: -5, tods: ["day", "golden", "night"] },
  { id: "x12", chunk: "c8_8", cat: "yard", label: "Aravalli Caretaker Hamlet Reverse Angle", x: -478, z: -676, agl: 2.5, yaw: yawTo(-478, -676, -459, -660), pitch: -6, tods: ["day", "golden", "night"] },
];

const TOD_T = { day: 10, golden: 17.5, night: 21.5 };

// --- CLI args ---
const argv = process.argv.slice(2);
function arg(name, def = "") {
  const i = argv.indexOf("--" + name);
  return i >= 0 && i + 1 < argv.length ? argv[i + 1] : def;
}
const hasFlag = (name) => argv.includes("--" + name);

const MODE = arg("mode", "after"); // before | after | grade
const BASE = arg("base", "http://localhost:3155");
const PICK = arg("pick", ".");
const FORCE = hasFlag("force");
const WIDTH = Number(arg("width", "640"));
const HEIGHT = Number(arg("height", "360"));
const RD = Number(arg("rd", "210"));
const MAX_CAMS = Number(arg("max-cams", "5"));
const WAIT_SEC = Number(arg("wait", "45"));
const OUT = resolve(__dir, arg("out", MODE === "before" ? "before" : MODE === "grade" ? "grade_debug" : "after"));

mkdirSync(OUT, { recursive: true });

// Build shot list
const shots = [];
for (const c of CAMERAS) {
  let tods = c.tods;
  if (MODE === "before") {
    // 10 before/after pairs in day + 5 night/golden diagnostics on ba01,ba04,ba06,ba07,ba09
    if (!c.id.startsWith("ba")) continue;
    tods = ["ba01", "ba04", "ba06", "ba07", "ba09"].includes(c.id) ? ["day", "night"] : ["day"];
  } else if (MODE === "grade") {
    if (!c.id.startsWith("ba") && c.cat !== "ground") continue;
    tods = ["day"];
  }
  for (const tod of tods) {
    const name = `${c.id}_${tod}`;
    if (!new RegExp(PICK).test(name)) continue;
    const groundY = groundMeshHeightAt(c.x, c.z);
    const alt = +(groundY + c.agl).toFixed(2);
    shots.push({ ...c, tod, t: TOD_T[tod], name, groundY: +groundY.toFixed(2), alt });
  }
}

console.log(`[capture_w6] mode=${MODE} shots=${shots.length} out=${OUT} ${WIDTH}x${HEIGHT} rd=${RD}`);
if (hasFlag("list")) {
  for (const s of shots) console.log(`  ${s.name} (${s.chunk}, ${s.cat}) @ (${s.x}, ${s.alt}, ${s.z}) yaw=${s.yaw} pitch=${s.pitch} t=${s.t}`);
  process.exit(0);
}

const CHROME_ARGS = [
  "--no-sandbox",
  "--disable-dev-shm-usage",
  "--disable-background-timer-throttling",
  "--enable-webgl",
  "--use-gl=angle",
  "--use-angle=swiftshader",
  "--enable-unsafe-swiftshader",
];

let captured = 0, skipped = 0, failed = 0;

// Filter shots that need capturing
const pending = [];
for (const s of shots) {
  const pngPath = resolve(OUT, `${s.name}.png`);
  const metaPath = resolve(OUT, `${s.name}.json`);
  if (!FORCE && existsSync(pngPath) && existsSync(metaPath)) {
    skipped++;
  } else {
    pending.push(s);
  }
}

if (pending.length === 0) {
  console.log(`[capture_w6] Done: captured=0 skipped=${skipped} failed=0`);
  process.exit(0);
}

// Group pending shots by (rdBucket, cameraId) so we teleport once per camera & sweep ToDs in <1s each
const groupsByRd = new Map();
for (const s of pending) {
  const rdVal = s.cat === "skyline" ? Math.max(RD, 520) : RD;
  if (!groupsByRd.has(rdVal)) groupsByRd.set(rdVal, new Map());
  const byCam = groupsByRd.get(rdVal);
  if (!byCam.has(s.id)) byCam.set(s.id, []);
  byCam.get(s.id).push(s);
}

async function waitSettle(page, maxSec) {
  const deadline = Date.now() + maxSec * 1000;
  let unchanged = 0;
  let prevKey = "";
  let stats = null;
  let status = "timeout";
  // Run 2 animation frames so chunkStreamer.update() registers the new camera position & queues new chunks
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  await page.waitForTimeout(2200);
  while (Date.now() < deadline) {
    await page.waitForTimeout(350);
    const st = await page.evaluate(() => {
      const s = window.__ENGINE_STATS;
      if (!s) return null;
      return {
        tris: s.triangles || 0,
        draws: s.drawCalls || 0,
        r1: s.chunksR1 || 0,
        r2: s.chunksR2 || 0,
        r3: s.chunksR3 || 0,
        queued: s.queued || 0,
        inFlight: s.inFlight || 0,
        upQ: s.uploadQueueDepth || 0,
      };
    });
    if (!st) continue;
    stats = st;
    const totalChunks = st.r1 + st.r2 + st.r3;
    const key = `${totalChunks},${st.upQ},${st.tris}`;
    if (key === prevKey) unchanged++;
    else {
      prevKey = key;
      unchanged = 0;
    }
    if (
      st.tris > 8000 &&
      totalChunks >= 1 &&
      st.queued === 0 &&
      st.inFlight === 0 &&
      st.upQ === 0 &&
      unchanged >= 2
    ) {
      status = "settled";
      break;
    }
  }
  return { status, stats };
}

let shotCounter = 0;
for (const [rdVal, byCam] of groupsByRd.entries()) {
  const camEntries = Array.from(byCam.entries());
  const firstShot = camEntries[0][1][0];
  const params = new URLSearchParams({
    auto: "1",
    pos: `${firstShot.x},${firstShot.z}`,
    alt: String(firstShot.alt),
    heading: String(firstShot.yaw),
    pitch: String(firstShot.pitch),
    tier: "low",
    t: String(firstShot.t),
    pr: "1",
    rd: String(rdVal),
    doy: "80",
    lunar: "0.5",
  });
  if (MODE === "grade") params.set("gradeDebug", "1");
  const initUrl = `${BASE}/?${params.toString()}`;

  const execPath = ["/home/spark/.cache/ms-playwright/chromium_headless_shell-1148/chrome-linux/headless_shell"].find((x) => existsSync(x));
  const browser = await chromium.launch({ headless: true, executablePath: execPath, args: CHROME_ARGS });
  const errors = [];
  try {
    const ctx = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    page.on("console", (m) => { if (m.type() === "error") errors.push(m.text().slice(0, 400)); });
    page.on("pageerror", (e) => errors.push("pageerror: " + String(e).slice(0, 400)));

    await page.goto(initUrl, { waitUntil: "domcontentloaded", timeout: 60000 });
    await page.addStyleTag({
      content: ".jw-root>:not(canvas):not(.jw-grade),nextjs-portal{visibility:hidden!important}",
    });
    // Wait until __jwSky is ready
    await page.waitForFunction(() => Boolean(window.__jwSky && window.__ENGINE_STATS), null, { timeout: 120000 });
    const cdp = await ctx.newCDPSession(page);

    for (let ci = 0; ci < Math.min(camEntries.length, MAX_CAMS); ci++) {
      const [camId, camShots] = camEntries[ci];
      const baseShot = camShots[0];
      const tCam0 = Date.now();
      await page.evaluate(
        ({ x, y, z, yaw, pitch, t }) => {
          window.__jwSky.setCameraPos(x, y, z, yaw, pitch);
          window.__jwSky.setTime(t);
        },
        { x: baseShot.x, y: baseShot.alt, z: baseShot.z, yaw: baseShot.yaw, pitch: baseShot.pitch, t: baseShot.t },
      );
      const { status, stats } = await waitSettle(page, ci === 0 ? WAIT_SEC : 20);

      for (const s of camShots) {
        shotCounter++;
        const tShot0 = Date.now();
        const pngPath = resolve(OUT, `${s.name}.png`);
        const metaPath = resolve(OUT, `${s.name}.json`);
        try {
          await page.evaluate((t) => {
            window.__jwSky.setTime(t);
          }, s.t);
          await page.evaluate(
            () => new Promise((r) => requestAnimationFrame(r)),
          );
          const { data } = await cdp.send("Page.captureScreenshot", { format: "png" });
          writeFileSync(pngPath, Buffer.from(data, "base64"));
          const elapsedMs = Date.now() - tShot0;
          writeFileSync(
            metaPath,
            JSON.stringify({ ...s, status, elapsedMs, camSettleMs: Date.now() - tCam0, stats, errorCount: errors.length }, null, 2),
          );
          captured++;
          console.log(
            `[${shotCounter}/${pending.length}] ${status.toUpperCase()} ${s.name} (${(elapsedMs / 1000).toFixed(1)}s) tris=${stats?.tris ?? 0} errs=${errors.length}`,
          );
        } catch (err) {
          failed++;
          console.error(`[${shotCounter}/${pending.length}] FAIL ${s.name}: ${err.message}`);
        }
      }
    }
  } finally {
    await browser.close();
  }
}

console.log(`[capture_w6] Done: captured=${captured} skipped=${skipped} failed=${failed}`);
process.exit(failed > 0 ? 1 : 0);
