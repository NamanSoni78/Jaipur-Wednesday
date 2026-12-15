#!/usr/bin/env node
// Part 5 W16 fixed-camera capture harness for z21 (City Palace, Jantar Mantar & Palace Quarter).
// Usage:
//   PASS=before TODS=day PICK="lm_|st_johari|ix_badi|cu_ground" CONC=2 node research/qa/part5-w16/capture_w16.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require("playwright")); } catch { ({ chromium } = require("/dev/shm/pw_node/node_modules/playwright-core")); }
import { mkdirSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import { join } from "node:path";

const env = process.env;
const ROOT = env.JW_ROOT || process.cwd();
import { profile } from "../../../tools/qa/v021/gl-profile.mjs";
const BASE = env.BASE || "http://localhost:3000";
const PASS = env.PASS || "before";
const OUT = env.OUT || join(ROOT, "research/qa/part5-w16", PASS);
const WIDTH = Number(env.WIDTH || 960);
const HEIGHT = Number(env.HEIGHT || 600);
const CONC = Math.max(1, Number(env.CONC || 2));
const WAIT_S = Number(env.WAIT || 150);
const TIER = env.TIER || "high";
const TODS = (env.TODS || "day,golden,night").split(",").map((s) => s.trim()).filter(Boolean);
const PICK = env.PICK ? new RegExp(env.PICK) : null;
const MODE = env.MODE || "all"; // grid | closeups | all
const FORCE = env.FORCE === "1";

const hm = readFileSync(join(ROOT, "public/world/heightmap.bin"));
function elev(x, z) {
  const fx = ((x + 4000) * 1023) / 8000;
  const fz = ((z + 4000) * 1023) / 8000;
  const i = Math.max(0, Math.min(1022, Math.floor(fx)));
  const j = Math.max(0, Math.min(1022, Math.floor(fz)));
  const u = Math.max(0, Math.min(1, fx - i));
  const v = Math.max(0, Math.min(1, fz - j));
  const at = (ix, iz) => hm.readUInt16LE(2 * (1024 * iz + ix)) * 0.01;
  return (
    ((1 - u) * at(i, j) + u * at(i + 1, j)) * (1 - v) +
    ((1 - u) * at(i, j + 1) + u * at(i + 1, j + 1)) * v
  );
}

// [name, x, z, dyAboveGrade, headingDegCWFromNorth, pitchDeg, rd, category]
export const GRID_CAMS = [
  // Landmarks / Hero Setpieces (8)
  ["lm_hawa_mahal_east",     1396, 1476, 7.0, 269,  5, 650, "landmark"],
  ["lm_city_palace_mubarak", 1002, 1435, 5.0,   0,  4, 650, "landmark"],
  ["lm_chandra_mahal",        942, 1325, 8.0,   0,  8, 650, "landmark"],
  ["lm_diwan_i_khas",        1038, 1412, 4.0, 350,  3, 600, "landmark"],
  ["lm_jantar_mantar_samrat",1115, 1510, 6.0,   0,  6, 650, "landmark"],
  ["lm_govind_dev_ji",        918, 1098, 5.0,   0,  4, 600, "landmark"],
  ["lm_tripolia_gate",        988, 1640, 5.0,   0,  5, 600, "landmark"],
  ["lm_gemstone_museum",     1344,  932, 5.0,   0,  4, 600, "landmark"],
  // Street-level (9)
  ["st_johari_bazaar_n",     1440, 1680, 2.2, 175, -2, 550, "street"],
  ["st_johari_lmb",          1455, 1850, 2.2, 290,  2, 550, "street"],
  ["st_tripolia_bazaar",      920, 1632, 2.2,  90, -1, 550, "street"],
  ["st_chaura_rasta",         992, 1775, 2.2,   0, -1, 550, "street"],
  ["st_sireh_deori",         1398, 1345, 2.2, 180, -1, 550, "street"],
  ["st_amer_road_n",         1396, 1020, 2.2, 180, -2, 550, "street"],
  ["st_gopalji_rasta",       1310, 1808, 2.0,  90, -2, 500, "street"],
  ["st_haldiyon_rasta",      1500, 1784, 2.0, 270, -2, 500, "street"],
  ["st_dhabhai_galli",       1295, 1360, 2.0,  90, -2, 500, "street"],
  // Intersections (3)
  ["ix_badi_chaupar",        1412, 1530, 5.5, 180, -8, 600, "intersection"],
  ["ix_tripolia_chaura",      965, 1635, 4.5, 135, -7, 600, "intersection"],
  ["ix_kanwar_nagar",        1075, 1140, 4.0, 220, -8, 550, "intersection"],
  // Rooftops & Terraces (3)
  ["rf_wind_view_cafe",      1412, 1477,12.0, 270, -2, 700, "rooftop"],
  ["rf_palace_skyline",       965, 1350,18.0, 125,-10, 800, "rooftop"],
  ["rf_johari_terrace",      1410, 1750,14.0,  35, -8, 700, "rooftop"],
  // Water / Garden / Yards (2)
  ["gd_jai_niwas",            945,  995, 4.0, 350, -6, 600, "garden"],
  ["gd_jantar_court",        1100, 1455, 3.5, 150, -5, 600, "garden"],
  // Outside-rect Edge Skylines Looking IN (3)
  ["sk_west_in",              755, 1625,16.0,  85, -6, 850, "skyline_outside"],
  ["sk_east_in",             1645, 1480,18.0, 270, -6, 850, "skyline_outside"],
  ["sk_south_in",            1460, 2045,16.0, 355, -6, 850, "skyline_outside"],
];

export const CLOSEUP_CAMS = [
  // Ground / Kerb / Wall closeups (4)
  ["cu_ground_johari",       1455, 1720, 1.6, 180,-22, 400, "closeup_ground"],
  ["cu_ground_tripolia",      960, 1632, 1.6,  85,-22, 400, "closeup_ground"],
  ["cu_ground_amer",         1396, 1080, 1.6, 180,-22, 400, "closeup_ground"],
  ["cu_wall_palace",         1065, 1475, 2.2, 270, -5, 450, "closeup_wall"],
  // Part-4 vision debt closeups: market, micro_details, kitchen_bath (8)
  ["cu_market_lmb",          1448, 1842, 1.9, 270, -8, 400, "closeup_market"],
  ["cu_market_bangle",       1445, 1765, 1.8, 265, -8, 400, "closeup_market"],
  ["cu_market_chai",         1385, 1435, 1.8, 270, -8, 400, "closeup_market"],
  ["cu_market_spice",        1305, 1805, 1.8,   0,-10, 400, "closeup_market"],
  ["cu_micro_shrine",        1355, 1685, 1.7, 260,-10, 400, "closeup_micro"],
  ["cu_micro_courtyard",     1008, 1405, 1.7,  30,-10, 400, "closeup_micro"],
  ["cu_kitchen_dhaba",       1388, 1510, 1.8, 270,-10, 400, "closeup_kitchen"],
  ["cu_kitchen_haveli",      1335,  920, 1.8, 350,-10, 400, "closeup_kitchen"],
];

const HOURS = { day: 10, golden: 17.5, night: 21.5 };

let cams = [];
if (MODE === "grid") cams = GRID_CAMS;
else if (MODE === "closeups") cams = CLOSEUP_CAMS;
else cams = [...GRID_CAMS, ...CLOSEUP_CAMS];

const jobs = [];
for (const c of cams) {
  for (const tod of TODS) {
    const id = `${c[0]}_${tod}`;
    if (PICK && !PICK.test(id)) continue;
    const alt = +(elev(c[1], c[2]) + c[3]).toFixed(2);
    const params = new URLSearchParams({
      auto: "1",
      pos: `${c[1]},${c[2]}`,
      alt: String(alt),
      heading: String(c[4]),
      pitch: String(c[5]),
      tier: TIER,
      t: String(HOURS[tod] ?? 10),
      pr: "1",
      rd: String(env.RD ? Math.min(c[6], Number(env.RD)) : c[6]),
      doy: "80",
      lunar: "0.5",
    });
    jobs.push({
      id,
      cam: c[0],
      tod,
      x: c[1],
      z: c[2],
      alt,
      heading: c[4],
      pitch: c[5],
      category: c[7],
      qs: "/?" + params.toString(),
    });
  }
}

mkdirSync(OUT, { recursive: true });
console.log(`Pass=${PASS} jobs=${jobs.length} conc=${CONC} out=${OUT}`);

const CHROMIUM_ARGS = [
  "--enable-precise-memory-info",
  "--disable-background-timer-throttling",
  "--enable-webgl",
  "--use-gl=angle",
  "--use-angle=swiftshader",
  "--enable-unsafe-swiftshader",
];

async function runJob(job, idx) {
  const pngPath = join(OUT, `${job.id}.png`);
  const metaPath = join(OUT, `${job.id}.json`);
  if (!FORCE && existsSync(pngPath) && existsSync(metaPath)) {
    console.log(`[${idx + 1}/${jobs.length}] SKIP ${job.id}`);
    return;
  }
  const execPath = existsSync("/home/spark/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell") ? "/home/spark/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell" : undefined;
  const browser = await chromium.launch({ headless: true, executablePath: execPath, args: CHROMIUM_ARGS });
  const ctx = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT } });
  const page = await ctx.newPage();
  const errors = [];
  let status = "timeout";
  const t0 = Date.now();
  try {
    await page.addInitScript(() => {
      const origGC = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (type, attrs) {
        if (type === "webgl2" || type === "webgl") {
          attrs = { ...(attrs || {}), preserveDrawingBuffer: true };
        }
        return origGC.call(this, type, attrs);
      };
    });
    await page.addInitScript(profile);
    await page.addInitScript(() => {
      let seed = 0x4a575021;
      Math.random = () => {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        return seed / 4294967296;
      };
    });
    page.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text().slice(0, 500));
    });
    page.on("pageerror", (e) => errors.push("pageerror: " + String(e).slice(0, 500)));

    console.log(`[${idx+1}/${jobs.length}] START ${job.id} ${job.qs}`);
    await page.goto(BASE + job.qs, { waitUntil: "domcontentloaded", timeout: 60000 });
    await page.addStyleTag({
      content: ".jw-root>:not(canvas),nextjs-portal{visibility:hidden!important}",
    });

    let seen = 0;
    let unchanged = 0;
    let lastKey = "";
    let lastState = null;
    const deadline = t0 + WAIT_S * 1000;

    while (Date.now() < deadline) {
      await page.waitForTimeout(500);
      const state = await Promise.race([page.evaluate(() => window.__QA_SAMPLE()), new Promise((_, rej) => setTimeout(() => rej(new Error("eval_timeout")), 15000))]);
      const { st, p, title, frames } = state;
      if (!st) continue;
      const count = (st.chunksR1 || 0) + (st.chunksR2 || 0) + (st.chunksR3 || 0);
      if (!seen && st.chunksR1 && p?.activeBatchedMeshes) seen = Date.now() - t0;
      const key = `${count},${p?.chunksLoaded},${p?.activeBatchedMeshes},${p?.texAtlasLoaded},${p?.uploadQueueDepth},${st.uploadQueueDepth}`;
      if (key !== lastKey) {
        unchanged = frames.length;
        lastKey = key;
      }
      lastState = state;
      if (
        title ||
        !seen ||
        (st.triangles || 0) < 10000 ||
        st.queued ||
        (p?.uploadQueueDepth || 0) > 0 ||
        (p?.chunksLoaded || 0) < count ||
        (p?.pendingBuilds || 0) > 0
      ) {
        continue;
      }
      if (frames.length - unchanged >= 5 && !st.inFlight && !st.uploadQueueDepth) {
        status = "settled";
        break;
      }
    }

    if (status !== "settled") console.log(`  [${job.id}] not settled at deadline, snapping anyway`);
    // Wait 2 rAF ticks (max 15s)
    await page.evaluate(
      () =>
        new Promise((resolve) => {
          let n = 2; setTimeout(resolve, 12000);
          function f() {
            if (--n <= 0) resolve();
            else requestAnimationFrame(f);
          }
          requestAnimationFrame(f);
        }),
    );

    const dataUrl = await page.evaluate(() => {
      const c = document.querySelector("canvas");
      return c ? c.toDataURL("image/png") : null;
    });
    if (!dataUrl) throw new Error("No canvas found");
    writeFileSync(pngPath, Buffer.from(dataUrl.split(",")[1], "base64"));
    const elapsed = Math.round((Date.now() - t0) / 1000);
    const meta = {
      ...job,
      pass: PASS,
      status,
      elapsedSec: elapsed,
      triangles: lastState?.st?.triangles ?? 0,
      drawCalls: lastState?.st?.drawCalls ?? 0,
      batches: lastState?.p?.activeBatchedMeshes ?? 0,
      placements: lastState?.p?.placements ?? 0,
      backend: lastState?.p?.backend ?? "unknown",
      errorCount: errors.length,
      errors: errors.slice(0, 5),
    };
    writeFileSync(metaPath, JSON.stringify(meta, null, 2));
    console.log(
      `[${idx + 1}/${jobs.length}] ${status} ${job.id} (${elapsed}s, tri=${meta.triangles}, batches=${meta.batches}, err=${meta.errorCount})`,
    );
  } catch (e) {
    console.error(`[${idx + 1}/${jobs.length}] ERROR ${job.id}: ${e.message}`);
  } finally {
    await browser.close().catch(() => {});
  }
}

let cursor = 0;
async function worker() {
  while (cursor < jobs.length) {
    const i = cursor++;
    await runJob(jobs[i], i);
  }
}

await Promise.all(Array.from({ length: Math.min(CONC, jobs.length) }, () => worker()));
console.log("DONE");
