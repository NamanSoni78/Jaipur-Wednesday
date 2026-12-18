#!/usr/bin/env node
// Part 5 W7 (z12 — Man Sagar South & Shastri Nagar) fast single-page fixed-camera capture harness.
// Uses window.__jwSky.setCameraPos + setTime on a single loaded page (~20-30x faster than full reloads).
import { createRequire } from "node:module";
import { mkdirSync, readFileSync, existsSync } from "node:fs";

const require = createRequire(import.meta.url);
const { chromium } = require("/tmp/pw/node_modules/playwright-core");

const env = process.env;
const BASE = env.BASE || "http://localhost:3000";
const PASS = env.PASS || "pass1";
const OUT = env.OUT || `research/qa/part5-w7/${PASS}`;
const WIDTH = Number(env.WIDTH || 640);
const HEIGHT = Number(env.HEIGHT || 400);
const RD = Number(env.RD || 380);
const PICK = env.PICK ? new RegExp(env.PICK) : null;
const FORCE = !!env.FORCE;
const CHROME_BIN = env.CHROME_BIN || "/tmp/pw-browsers/chromium_headless_shell-1161/chrome-linux/headless_shell";
const SHARD_IDX = Number(env.SHARD_IDX || 0);
const SHARD_TOT = Number(env.SHARD_TOT || 1);

const hbuf = readFileSync("public/world/heightmap.bin");
function elev(x, z) {
  const fx = ((x + 4000) * 1023) / 8000;
  const fz = ((z + 4000) * 1023) / 8000;
  const i = Math.max(0, Math.min(1022, Math.floor(fx)));
  const j = Math.max(0, Math.min(1022, Math.floor(fz)));
  const u = Math.max(0, Math.min(1, fx - i));
  const v = Math.max(0, Math.min(1, fz - j));
  const at = (a, b) => hbuf.readUInt16LE(2 * (1024 * b + a)) * 0.01;
  return (
    ((1 - u) * at(i, j) + u * at(i + 1, j)) * (1 - v) +
    ((1 - u) * at(i, j + 1) + u * at(i + 1, j + 1)) * v
  );
}

// 42 core fixed camera positions x 3 ToDs (day=10, golden=17.5, night=21.5) = 126 frames
export const CORE_CAMERAS = [
  // --- Street-level (14 cameras across all major corridors & mohallas) ---
  ["st01_amer_rd_north",      1810.0, -1750.0, 3.6, 185, -3, "street"],
  ["st02_amer_rd_mid",        1734.9, -1141.0, 3.6, 190, -3, "street"],
  ["st03_amer_rd_south",      1701.3,  -527.1, 3.6, 355, -3, "street"],
  ["st04_new_ramgarh_w",      1960.0, -1485.0, 3.5,  95, -3, "street"],
  ["st05_new_ramgarh_mid",    2130.4, -1457.6, 3.5, 110, -3, "street"],
  ["st06_new_ramgarh_e",      2668.6, -1540.4, 3.5, 195, -3, "street"],
  ["st07_new_rambah_w",       1068.2,  -828.1, 3.5,  60, -3, "street"],
  ["st08_new_rambah_mid",     1275.2, -1041.6, 3.5,  50, -3, "street"],
  ["st09_shankar_nagar",      1544.8, -1227.4, 3.4, 120, -3, "street"],
  ["st10_brahmapuri_e",        950.7,  -469.4, 3.5,  35, -3, "street"],
  ["st11_govind_nagar_e",     2354.3, -1090.7, 3.4, 180, -3, "street"],
  ["st12_parasrampuri",       2390.8,  -441.7, 3.5, 350, -3, "street"],
  ["st13_punjabi_colony",     2673.8, -1013.8, 3.5, 175, -3, "street"],
  ["st14_laxman_dungri",      2633.5,  -737.4, 3.6,   5, -3, "street"],

  // --- Landmarks / Hero Setpieces (6 cameras) ---
  ["lm01_karbala_masjid",     1915.0, -1578.0, 4.5,  90, -2, "landmark"],
  ["lm02_astro_museum",       1735.0, -1165.0, 4.2, 290, -2, "landmark"],
  ["lm03_agog_inst",          1628.0,  -906.0, 4.5, 188, -2, "landmark"],
  ["lm04_wax_museum",         1698.0,  -684.0, 4.2, 210, -2, "landmark"],
  ["lm05_bangali_baba",       2665.0, -1570.0, 4.5,  95, -2, "landmark"],
  ["lm06_promenade_hero",     1780.0, -1955.0, 3.8,  20, -3, "landmark"],

  // --- Intersections (4 cameras) ---
  ["ix01_amer_ramgarh",       1820.0, -1515.0, 5.5, 130, -8, "intersection"],
  ["ix02_amer_rambah",        1660.0, -1285.0, 5.5,  75, -8, "intersection"],
  ["ix03_ramgarh_mod",        1710.0,  -555.0, 5.5,  25, -8, "intersection"],
  ["ix04_bypass_ne",          2743.3, -1794.1, 5.5, 210, -8, "intersection"],

  // --- Rooftops / Terraces (4 cameras) ---
  ["rf01_shankar_roofs",      1410.0, -1380.0, 18.0,  70, -14, "rooftop"],
  ["rf02_govind_roofs",       2180.0, -1010.0, 18.0, 290, -14, "rooftop"],
  ["rf03_brahmapuri_roofs",   1050.0,  -620.0, 18.0,  55, -14, "rooftop"],
  ["rf04_punjabi_roofs",      2560.0, -1420.0, 18.0, 250, -14, "rooftop"],

  // --- Edge Skylines looking IN (4 cameras) ---
  ["sk01_nw_escarpment",       920.0, -1840.0, 22.0, 130, -10, "skyline_in"],
  ["sk02_sw_corner",           880.0,  -480.0, 22.0,  50, -10, "skyline_in"],
  ["sk03_se_laxman",          2720.0,  -480.0, 22.0, 315, -10, "skyline_in"],
  ["sk04_ne_foothill",        2700.0, -1880.0, 22.0, 225, -10, "skyline_in"],

  // --- Ground-level Closeups (4 cameras) ---
  ["gr01_amer_kerb",          1734.9, -1120.0, 1.8, 195, -18, "ground"],
  ["gr02_shankar_wallbase",   1331.7, -1712.3, 1.8,  90, -14, "ground"],
  ["gr03_slope_santosh",      1187.1, -1251.7, 2.0, 180, -16, "ground"],
  ["gr04_punjabi_grade",      2668.6, -1515.0, 1.8, 165, -16, "ground"],

  // --- Water / Garden / Yard (6 cameras) ---
  ["wt01_promenade_west",     1420.0, -1955.0, 3.6,  35, -4, "water"],
  ["wt02_promenade_center",   1659.2, -1940.0, 3.6,  15, -4, "water"],
  ["wt03_promenade_east",     2118.1, -1935.0, 3.6, 330, -4, "water"],
  ["wt04_wetland_shoal",      2280.0, -1920.0, 4.0, 310, -5, "water"],
  ["wt05_karbala_courtyard",  1932.0, -1568.0, 2.6, 155, -5, "water"],
  ["wt06_temple_courtyard",   2684.0, -1568.0, 2.6, 130, -5, "water"],
];

// 12 dedicated technical closeups
export const CLOSEUP_CAMERAS = [
  ["cu01_wall_base_contact",  1725.0, -1140.0, 1.6, 260, -14, "day"],
  ["cu02_kerb_road_seam",     1810.0, -1720.0, 1.5, 190, -20, "day"],
  ["cu03_ground_material",    1780.0, -1950.0, 1.5,  45, -22, "day"],
  ["cu04_shopfront_signage",  1730.0, -1135.0, 2.4, 275,   2, "golden"],
  ["cu05_night_window_wall",  1732.0, -1148.0, 3.2, 265,   6, "night"],
  ["cu06_streetlight_pool",   1810.0, -1740.0, 3.5, 185, -12, "night"],
  ["cu07_power_lines",        1544.8, -1215.0, 5.0, 110,  10, "golden"],
  ["cu08_market_goods",       1720.0,  -705.0, 2.2, 265,  -8, "golden"],
  ["cu09_rooftop_life",       1415.0, -1375.0, 13.5, 85, -18, "day"],
  ["cu10_worst_spot_fixed",   2733.0,  -815.0, 2.2,   5, -14, "day"],
  ["cu11_wax_night_glow",     1705.0,  -700.0, 3.0, 270,   2, "night"],
  ["cu12_promenade_night",    1780.0, -1950.0, 3.2,  35,  -4, "night"],
];

// 12 Part-4 in-situ debt closeups framed directly at DEBT_CLUSTERS (kitchen_bath, micro_details, market)
export const DEBT_CAMERAS = [
  ["dt01_karbala_debt",       1916.0, -1572.0, 2.2, 180, -10, "day"],
  ["dt02_amer_bazaar_debt",   1745.0, -1412.0, 2.2, 180, -10, "golden"],
  ["dt03_astro_dhaba_debt",   1742.0, -1137.0, 2.2, 180, -10, "day"],
  ["dt04_agog_chai_debt",     1650.0,  -952.0, 2.2, 180, -10, "golden"],
  ["dt05_wax_market_debt",    1712.0,  -707.0, 2.2, 180, -10, "day"],
  ["dt06_temple_lane_debt",   2670.0, -1557.0, 2.2, 180, -10, "golden"],
  ["dt07_shastri_wash_debt",  1420.0, -1372.0, 2.2, 180, -10, "day"],
  ["dt08_govind_cart_debt",   1460.0, -1012.0, 2.2, 180, -10, "night"],
  ["dt09_shankar_mkt_debt",   2210.0, -1402.0, 2.2, 180, -10, "golden"],
  ["dt10_punjabi_tapri_debt", 2180.0,  -982.0, 2.2, 180, -10, "day"],
  ["dt11_west_shastri_debt",  1040.0, -1432.0, 2.2, 180, -10, "golden"],
  ["dt12_lakefront_kiosk",    1810.0, -1927.0, 2.2, 180, -10, "night"],
];

// 6 External skyline frames from outside z12 rect looking IN
export const EXTERNAL_SKYLINES = [
  ["ex01_from_z08_lake_n",    1800.0, -2180.0, 14.0, 180, -4, "day"],
  ["ex02_from_z08_lake_n",    1800.0, -2180.0, 14.0, 180, -4, "golden"],
  ["ex03_from_z16_south",     1680.0,  -240.0, 18.0,   5, -6, "day"],
  ["ex04_from_z16_south",     1680.0,  -240.0, 18.0,   5, -6, "golden"],
  ["ex05_from_z11_west",       660.0, -1100.0, 20.0,  90, -8, "day"],
  ["ex06_from_z11_west",       660.0, -1100.0, 20.0,  90, -8, "night"],
];

const HOURS = { day: 10, golden: 17.5, night: 21.5 };

function buildShotList() {
  const shots = [];
  for (const [id, x, z, dy, heading, pitch, cat] of CORE_CAMERAS) {
    for (const tod of ["day", "golden", "night"]) {
      shots.push({ name: `${id}_${tod}`, x, z, dy, heading, pitch, tod, hour: HOURS[tod], cat });
    }
  }
  for (const [id, x, z, dy, heading, pitch, tod] of CLOSEUP_CAMERAS) {
    shots.push({ name: `${id}_${tod}`, x, z, dy, heading, pitch, tod, hour: HOURS[tod], cat: "closeup" });
  }
  for (const [id, x, z, dy, heading, pitch, tod] of DEBT_CAMERAS) {
    shots.push({ name: `${id}_${tod}`, x, z, dy, heading, pitch, tod, hour: HOURS[tod], cat: "debt" });
  }
  for (const [id, x, z, dy, heading, pitch, tod] of EXTERNAL_SKYLINES) {
    shots.push({ name: `${id}_${tod}`, x, z, dy, heading, pitch, tod, hour: HOURS[tod], cat: "skyline_out" });
  }
  return shots;
}

const allShots = buildShotList();
const shots = PICK ? allShots.filter((s) => PICK.test(s.name)) : allShots;
mkdirSync(OUT, { recursive: true });

// Filter out already-captured unless FORCE
const sliceSize = Math.ceil(shots.length / SHARD_TOT);
const sharded = SHARD_TOT > 1 ? shots.slice(SHARD_IDX * sliceSize, (SHARD_IDX + 1) * sliceSize) : shots;
const MAX_SHOTS = Number(env.MAX_SHOTS || 999);
const pending = sharded.filter((s) => FORCE || !existsSync(`${OUT}/${s.name}.png`)).slice(0, MAX_SHOTS);
console.log(`Capture W7 FAST: PASS=${PASS} OUT=${OUT} pending=${pending.length}/${shots.length} ${WIDTH}x${HEIGHT} rd=${RD}`);

if (pending.length === 0) {
  console.log("All requested shots already exist. Done.");
  process.exit(0);
}

const browser = await chromium.launch({
  executablePath: CHROME_BIN,
  headless: true,
  args: [
    "--enable-webgl",
    "--ignore-gpu-blocklist",
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--disable-background-timer-throttling",
    "--no-sandbox",
    "--disable-dev-shm-usage",
  ],
});

let ctx = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT } });
let page = await ctx.newPage();
let cdp = await ctx.newCDPSession(page);
const pageErrors = [];
page.on("pageerror", (e) => pageErrors.push(String(e).slice(0, 200)));

const first = pending[0];
const firstAlt = +(elev(first.x, first.z) + first.dy).toFixed(2);
const initParams = new URLSearchParams({
  auto: "1",
  pos: `${first.x},${first.z}`,
  alt: String(firstAlt),
  heading: String(first.heading),
  pitch: String(first.pitch),
  tier: env.TIER || "medium",
  t: String(first.hour),
  pr: "1",
  rd: String(RD),
  doy: "80",
  lunar: "0.5",
});

console.log(`Bootstrapping single page at ${first.name}...`);
await page.goto(`${BASE}/?${initParams}`, { waitUntil: "domcontentloaded", timeout: 60000 });
await page.addStyleTag({
  content: ".jw-root>:not(canvas):not(.jw-grade),nextjs-portal{visibility:hidden!important}",
});

async function waitSettle(maxMs, fastTodOnly, movedFar) {
  if (fastTodOnly) {
    await page.waitForTimeout(250);
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(r)));
    return await page.evaluate(() => ({ e: window.__ENGINE_STATS || null, p: window.__PART2_DEBUG || null }));
  }
  if (movedFar) {
    // Give engine chunk streamer time to detect new camera position and queue chunk builds
    await page.waitForTimeout(2500);
  }
  const deadline = Date.now() + maxMs;
  let stable = 0;
  let lastKey = "";
  let lastStats = null;
  while (Date.now() < deadline) {
    await page.waitForTimeout(450);
    const st = await page.evaluate(() => ({
      e: window.__ENGINE_STATS || null,
      p: window.__PART2_DEBUG || null,
      sky: !!window.__jwSky,
    }));
    if (!st.e || !st.sky) continue;
    lastStats = st;
    const chunks = (st.e.chunksR1 || 0) + (st.e.chunksR2 || 0) + (st.e.chunksR3 || 0);
    const pLoaded = st.p?.chunksLoaded || 0;
    const pQ = st.p?.uploadQueueDepth || 0;
    const pPend = st.p?.pendingBuilds || 0;
    const tris = st.e.triangles || 0;
    const k = `${chunks},${pLoaded},${pQ},${pPend},${st.e.uploadQueueDepth || 0}`;
    if (k === lastKey) stable++;
    else { lastKey = k; stable = 0; }
    if (chunks > 0 && tris >= 45000 && pLoaded >= chunks && pQ === 0 && pPend === 0 && !st.e.inFlight && !st.e.uploadQueueDepth && stable >= 3) {
      break;
    }
  }
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(r)));
  return lastStats;
}

let prevX = null;
let prevZ = null;
let ok = 0;
let fail = 0;
const tAll = Date.now();

for (let i = 0; i < pending.length; i++) {
  const s = pending[i];
  const pngPath = `${OUT}/${s.name}.png`;
  const alt = +(elev(s.x, s.z) + s.dy).toFixed(2);
  const samePos = prevX !== null && Math.hypot(s.x - prevX, s.z - prevZ) < 15.0;
  const t0 = Date.now();
  try {
    const movedFar = prevX !== null && Math.hypot(s.x - prevX, s.z - prevZ) >= 150.0;
    if (i > 0 && movedFar) {
      const p2 = new URLSearchParams({
        auto: "1", pos: `${s.x},${s.z}`, alt: String(alt),
        heading: String(s.heading), pitch: String(s.pitch),
        tier: env.TIER || "medium", t: String(s.hour), pr: "1", rd: String(RD), doy: "80", lunar: "0.5",
      });
      await page.close().catch(() => {});
      await ctx.close().catch(() => {});
      ctx = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT } });
      page = await ctx.newPage();
      cdp = await ctx.newCDPSession(page);
      await page.goto(`${BASE}/?${p2}`, { waitUntil: "domcontentloaded", timeout: 60000 });
      await page.addStyleTag({ content: ".jw-root>:not(canvas):not(.jw-grade),nextjs-portal{visibility:hidden!important}" });
    } else if (i > 0) {
      await page.evaluate(
        ({ x, y, z, h, p, hr }) => {
          if (window.__jwSky) {
            window.__jwSky.setCameraPos(x, y, z, h, p);
            window.__jwSky.setTime(hr);
          }
        },
        { x: s.x, y: alt, z: s.z, h: s.heading, p: s.pitch, hr: s.hour }
      );
    }
    const st = await waitSettle(65000, i > 0 && samePos, false);
    const { data } = await cdp.send("Page.captureScreenshot", { format: "png" });
    const { writeFileSync } = await import("node:fs");
    writeFileSync(pngPath, Buffer.from(data, "base64"));
    const ms = Date.now() - t0;
    const tris = st?.e?.triangles || 0;
    const plcs = st?.p?.placements || 0;
    console.log(`[${i + 1}/${pending.length}] ${s.name} ${ms}ms tris=${tris} plcs=${plcs}`);
    prevX = s.x;
    prevZ = s.z;
    ok++;
  } catch (err) {
    console.error(`[${i + 1}/${pending.length}] ${s.name} FAIL:`, err.message);
    fail++;
  }
}

await browser.close();
console.log(`Capture W7 DONE: ok=${ok} fail=${fail} pageErrors=${pageErrors.length} total=${((Date.now() - tAll) / 1000).toFixed(1)}s`);
