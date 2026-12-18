#!/usr/bin/env node
// Part 5 W16 fixed-camera capture harness for z21 (City Palace, Jantar Mantar & Palace Quarter).
// Persistent-page teleport mode (grouped by camera across day/golden/night for 10-20x speedup).
// Usage:
//   BASE=http://localhost:3160 PASS=after2 TIER=low WIDTH=800 HEIGHT=500 TODS=day,night PICK="lm_hawa|lm_city|lm_jantar|lm_tripolia" node research/qa/part5-w16/capture_w16.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
let chromium;
for (const mod of [
  "playwright",
  "/tmp/pw_w16/node_modules/playwright-core",
  "/dev/shm/pw_node/node_modules/playwright-core",
]) {
  try {
    ({ chromium } = require(mod));
    break;
  } catch {}
}
if (!chromium) throw new Error("playwright / playwright-core not found");

import { mkdirSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import { join } from "node:path";

const env = process.env;
const ROOT = env.JW_ROOT || process.cwd();
import { profile } from "../../../tools/qa/v021/gl-profile.mjs";
const BASE = env.BASE || "http://localhost:3160";
const PASS = env.PASS || "after2";
const OUT = env.OUT || join(ROOT, "research/qa/part5-w16", PASS);
const WIDTH = Number(env.WIDTH || 800);
const HEIGHT = Number(env.HEIGHT || 500);
const CONC = Math.max(1, Number(env.CONC || 1));
const WAIT_S = Number(env.WAIT || 120);
const TIER = env.TIER || "low";
const TODS = (env.TODS || "day,golden,night").split(",").map((s) => s.trim()).filter(Boolean);
const PICK = env.PICK ? new RegExp(env.PICK) : null;
const MODE = env.MODE || "all"; // grid | closeups | extra | all
const FORCE = env.FORCE === "1";

const CHROMIUM_ARGS = [
  "--no-sandbox",
  "--disable-setuid-sandbox",
  "--disable-dev-shm-usage",
  "--enable-webgl",
  "--use-gl=angle",
  "--use-angle=swiftshader",
  "--enable-unsafe-swiftshader",
];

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

export const EXTRA_CAMS = [
  // 14 additional Royal Core viewpoints (total = 54 cams x 3 ToDs = 162 distinct frames)
  ["ex_hawa_mahal_south",    1392, 1515, 5.5, 315,  4, 600, "extra_landmark"],
  ["ex_hawa_mahal_north",    1392, 1435, 5.5, 225,  4, 600, "extra_landmark"],
  ["ex_sarvatobhadra_e",     1045, 1395, 4.5, 270,  2, 600, "extra_palace"],
  ["ex_pitam_niwas_s",        945, 1340, 4.0,   0,  6, 600, "extra_palace"],
  ["ex_jantar_ram_yantra",   1135, 1502, 4.0, 270,  2, 550, "extra_observatory"],
  ["ex_jantar_jaiprakash",   1110, 1495, 4.0, 260,  0, 550, "extra_observatory"],
  ["ex_govind_shikhara",      902, 1068, 5.0, 290,  6, 600, "extra_temple"],
  ["ex_badi_chaupar_nw",     1385, 1520, 4.5, 135, -5, 600, "extra_chowk"],
  ["ex_badi_chaupar_se",     1445, 1595, 4.5, 315, -5, 600, "extra_chowk"],
  ["ex_tripolia_east",       1040, 1632, 3.0, 270,  1, 550, "extra_bazaar"],
  ["ex_johari_mid",          1448, 1740, 2.5, 180, -1, 550, "extra_bazaar"],
  ["ex_sireh_deori_north",   1396, 1220, 2.5, 180, -1, 550, "extra_bazaar"],
  ["ex_palace_wall_west",     845, 1340, 5.0,  85, -3, 600, "extra_wall"],
  ["ex_royal_core_aerial",   1180, 1580,45.0, 325,-18, 850, "extra_aerial"],
];

const HOURS = { day: 10, golden: 17.5, night: 21.5 };

let cams = [];
if (MODE === "grid") cams = GRID_CAMS;
else if (MODE === "closeups") cams = CLOSEUP_CAMS;
else if (MODE === "extra") cams = EXTRA_CAMS;
else cams = [...GRID_CAMS, ...CLOSEUP_CAMS, ...EXTRA_CAMS];

const camGroups = [];
for (const c of cams) {
  const alt = +(elev(c[1], c[2]) + c[3]).toFixed(2);
  const todsForCam = [];
  for (const tod of TODS) {
    const id = `${c[0]}_${tod}`;
    if (PICK && !PICK.test(id)) continue;
    const pngPath = join(OUT, `${id}.png`);
    if (!FORCE && existsSync(pngPath)) {
      console.log(`[skip] ${id}`);
      continue;
    }
    todsForCam.push({ id, tod, hour: HOURS[tod] ?? 10 });
  }
  if (todsForCam.length > 0) {
    camGroups.push({
      cam: c[0],
      x: c[1],
      z: c[2],
      alt,
      heading: c[4],
      pitch: c[5],
      rd: env.RD ? Math.min(c[6], Number(env.RD)) : c[6],
      category: c[7],
      tods: todsForCam,
    });
  }
}

const totalShots = camGroups.reduce((a, g) => a + g.tods.length, 0);
mkdirSync(OUT, { recursive: true });
console.log(`Pass=${PASS} tier=${TIER} ${WIDTH}x${HEIGHT} cams=${camGroups.length} shots=${totalShots} conc=${CONC} out=${OUT}`);

if (totalShots === 0) {
  console.log("DONE (nothing to capture)");
  process.exit(0);
}

async function waitSettle(page, maxWaitSec, minFrames = 3) {
  const deadline = Date.now() + maxWaitSec * 1000;
  let seen = 0;
  let unchanged = 0;
  let lastKey = "";
  let lastState = null;
  const t0 = Date.now();
  while (Date.now() < deadline) {
    await page.waitForTimeout(600);
    let state;
    try {
      state = await Promise.race([
        page.evaluate(() => window.__QA_SAMPLE()),
        new Promise((_, rej) => setTimeout(() => rej(new Error("eval_timeout")), 15000)),
      ]);
    } catch {
      continue;
    }
    const { st, p, title, frames } = state;
    lastState = state;
    if (!st) continue;
    const count = (st.chunksR1 || 0) + (st.chunksR2 || 0) + (st.chunksR3 || 0);
    if (!seen && st.chunksR1 && p?.activeBatchedMeshes) seen = Date.now() - t0;
    const key = `${count},${p?.chunksLoaded},${p?.activeBatchedMeshes},${p?.texAtlasLoaded},${p?.uploadQueueDepth},${st.uploadQueueDepth}`;
    if (key !== lastKey) {
      unchanged = frames.length;
      lastKey = key;
    }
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
    if (frames.length - unchanged >= minFrames && !st.inFlight && !st.uploadQueueDepth) {
      return { status: "settled", state };
    }
  }
  return { status: "timeout", state: lastState };
}

async function waitRaf(page, n = 2, capMs = 20000) {
  await page.evaluate(
    ({ count, cap }) =>
      new Promise((resolve) => {
        let left = count;
        const timer = setTimeout(resolve, cap);
        function step() {
          if (--left <= 0) {
            clearTimeout(timer);
            resolve();
          } else {
            requestAnimationFrame(step);
          }
        }
        requestAnimationFrame(step);
      }),
    { count: n, cap: capMs },
  );
}

let groupCursor = 0;
let doneShots = 0;

async function worker(workerId) {
  const execPath = existsSync(
    "/home/spark/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell",
  )
    ? "/home/spark/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell"
    : undefined;
  const browser = await chromium.launch({
    headless: true,
    executablePath: execPath,
    args: CHROMIUM_ARGS,
  });
  const errors = [];
  try {
    const context = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT }, deviceScaleFactor: 1 });
    const page = await context.newPage();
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
    page.on("pageerror", (e) => errors.push(String(e).slice(0, 300)));
    page.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text().slice(0, 300));
    });

    let bootstrapped = false;
    while (true) {
      const gi = groupCursor++;
      if (gi >= camGroups.length) break;
      const g = camGroups[gi];
      let settleRes;

      if (!bootstrapped) {
        const params = new URLSearchParams({
          auto: "1",
          pos: `${g.x},${g.z}`,
          alt: String(g.alt),
          heading: String(g.heading),
          pitch: String(g.pitch),
          tier: TIER,
          t: String(g.tods[0].hour),
          pr: "1",
          rd: String(g.rd),
          doy: "80",
          lunar: "0.5",
        });
        await page.goto(BASE + "/?" + params.toString(), { waitUntil: "domcontentloaded", timeout: 60000 });
        await page.addStyleTag({
          content: ".jw-root>:not(canvas),nextjs-portal{visibility:hidden!important}",
        });
        bootstrapped = true;
        settleRes = await waitSettle(page, WAIT_S, 3);
      } else {
        await page.evaluate(
          ({ x, alt, z, heading, pitch, hour }) => {
            window.__jwSky.setCameraPos(x, alt, z, heading, pitch);
            window.__jwSky.setTime(hour);
          },
          { x: g.x, alt: g.alt, z: g.z, heading: g.heading, pitch: g.pitch, hour: g.tods[0].hour },
        );
        settleRes = await waitSettle(page, Math.min(WAIT_S, 60), 2);
      }

      for (let ti = 0; ti < g.tods.length; ti++) {
        const shot = g.tods[ti];
        const tShot0 = Date.now();
        if (ti > 0) {
          await page.evaluate((h) => window.__jwSky.setTime(h), shot.hour);
        }
        await waitRaf(page, 2, 20000);
        const state = await page.evaluate(() => window.__QA_SAMPLE()).catch(() => settleRes.state);
        const dataUrl = await page.evaluate(() => {
          const c = document.querySelector("canvas");
          return c ? c.toDataURL("image/png") : null;
        });
        if (!dataUrl) throw new Error(`No canvas for ${shot.id}`);
        const pngPath = join(OUT, `${shot.id}.png`);
        const metaPath = join(OUT, `${shot.id}.json`);
        writeFileSync(pngPath, Buffer.from(dataUrl.split(",")[1], "base64"));
        const elapsed = Math.round((Date.now() - tShot0) / 1000);
        const meta = {
          id: shot.id,
          cam: g.cam,
          tod: shot.tod,
          x: g.x,
          z: g.z,
          alt: g.alt,
          heading: g.heading,
          pitch: g.pitch,
          category: g.category,
          pass: PASS,
          tier: TIER,
          status: settleRes.status,
          elapsedSec: elapsed,
          triangles: state?.st?.triangles ?? 0,
          drawCalls: state?.st?.drawCalls ?? 0,
          batches: state?.p?.activeBatchedMeshes ?? 0,
          placements: state?.p?.placements ?? 0,
          backend: state?.p?.backend ?? "unknown",
          errorCount: errors.length,
        };
        writeFileSync(metaPath, JSON.stringify(meta, null, 2));
        doneShots++;
        console.log(
          `[w${workerId} ${doneShots}/${totalShots}] ${settleRes.status} ${shot.id} (${elapsed}s, tri=${meta.triangles}, batches=${meta.batches}, err=${meta.errorCount})`,
        );
      }
    }
  } finally {
    await browser.close().catch(() => {});
  }
}

await Promise.all(Array.from({ length: Math.min(CONC, camGroups.length) }, (_, i) => worker(i + 1)));
console.log("DONE");
