#!/usr/bin/env node
/**
 * Part 5 W5 (z08: Jal Mahal & Man Sagar Lake) Fixed-Camera Vision Capture Harness.
 * 52 fixed cameras x 3 ToD (day=10, golden=17.5, night=21.5) = 156 distinct frames.
 * RAM-safe: ONE camera scene per page load (closes browser after capturing requested ToDs
 * for that camera via window.__jwSky.setTime), rd<=800, pr=1, 640x360.
 */
import { createRequire } from "node:module";
import { mkdirSync, existsSync, readFileSync } from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require("/working_dir/c_a7f5fcd94c71fa7f/pw/node_modules/playwright-core");

import { fileURLToPath } from "node:url";
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../..");
const hBuf = readFileSync(path.join(ROOT, "public/world/heightmap.bin"));
function elev(x, z) {
  const fx = Math.max(0, Math.min(1022.999, ((x + 4000) * 1023) / 8000));
  const fz = Math.max(0, Math.min(1022.999, ((z + 4000) * 1023) / 8000));
  const i = Math.floor(fx), j = Math.floor(fz);
  const u = fx - i, v = fz - j;
  const at = (ii, jj) => hBuf.readUInt16LE(2 * (1024 * jj + ii)) * 0.01;
  return ((1 - u) * at(i, j) + u * at(i + 1, j)) * (1 - v) + ((1 - u) * at(i, j + 1) + u * at(i + 1, j + 1)) * v;
}

// 52 fixed cameras: [id, group, x, z, dy, heading, pitch, rd]
export const CAMERAS = [
  // --- 10 WATER & JAL MAHAL HERO CAMERAS (30 frames) ---
  ["water01_jal_west_postcard", "water", 1835, -2305, 8.5, 90, -4, 700],
  ["water02_jal_sw_angle", "water", 1875, -2215, 7.5, 48, -4, 700],
  ["water03_jal_nw_mirror", "water", 1880, -2395, 7.0, 132, -4, 700],
  ["water04_jal_east_lake", "water", 2114, -2232, 13.0, 298, -5, 700],
  ["water05_jal_close_waterline", "water", 2069, -2254, 5.5, 298, -2, 650],
  ["water06_jal_boat_landing", "water", 1938, -2268, 4.2, 55, -5, 650],
  ["water07_north_boat_ghat", "water", 1715, -2600, 4.5, 118, -5, 650],
  ["water08_mansagar_basin_south", "water", 2180, -2520, 11.0, 222, -4, 750],
  ["water09_kiari_shore_ghat", "water", 2240, -2260, 4.5, 310, -4, 650],
  ["water10_dam_spillway_water", "water", 2385, -2210, 6.0, 105, -6, 650],

  // --- 10 STREET-LEVEL & BAZAAR CAMERAS (30 frames) ---
  ["street01_amer_north_bazaar", "street", 1622, -2680, 2.6, 178, -2, 550],
  ["street02_amer_north_mid", "street", 1620, -2540, 2.6, 182, -2, 550],
  ["street03_amer_north_south", "street", 1613.2, -2440, 2.6, 358, -2, 550],
  ["street04_amer_south_havelis", "street", 1618, -2320, 2.6, 175, -2, 550],
  ["street05_amer_south_bazaar", "street", 1616, -2180, 2.6, 355, -2, 550],
  ["street06_west_promenade_walk", "street", 1685, -2310, 2.4, 175, -2, 600],
  ["street07_sw_promenade_bazaar", "street", 1720, -2160, 2.5, 130, -2, 600],
  ["street08_south_charbagh_fair", "street", 1825, -2056, 2.6, 88, -2, 600],
  ["street09_kiari_nahar_walk", "street", 2262, -2065, 2.4, 0, -2, 600],
  ["street10_dam_access_road", "street", 2465, -2185, 2.8, 325, -3, 550],

  // --- 4 LANDMARK / HERO SETPIECES (12 frames) ---
  ["hero01_promenade_archway", "landmark", 1646, -2600, 3.0, 270, 2, 550],
  ["hero02_kiari_baradari", "landmark", 2262, -2155, 4.0, 180, -2, 600],
  ["hero03_dam_sluice_face", "landmark", 2445, -2258, 4.5, 160, -4, 600],
  ["hero04_hillside_shrine_ruin", "landmark", 2545, -2160, 3.5, 72, 0, 550],

  // --- 4 INTERSECTIONS & ROAD CONTINUITY (12 frames) ---
  ["inter01_amer_north_junc", "inter", 1624, -2735, 3.2, 180, -8, 550],
  ["inter02_amer_promenade_xing", "inter", 1622, -2365, 3.2, 175, -8, 550],
  ["inter03_charbagh_south_junc", "inter", 1625, -2055, 3.2, 92, -8, 550],
  ["inter04_dam_east_junc", "inter", 2495, -2220, 3.5, 240, -8, 550],

  // --- 4 ROOFTOPS & TERRACES (12 frames) ---
  ["roof01_chameli_bagh_courtyard", "roof", 1966, -2315, 12.5, 140, -14, 600],
  ["roof02_amer_haveli_rooftops", "roof", 1645, -2520, 14.0, 220, -12, 600],
  ["roof03_kiari_garden_aerial", "roof", 2210, -2050, 16.0, 38, -16, 650],
  ["roof04_dam_overlook_terrace", "roof", 2475, -2235, 12.0, 285, -10, 650],

  // --- 4 GROUND-LEVEL CLOSEUPS (12 frames) ---
  ["ground01_wall_base_contact", "ground", 1612, -2590, 1.5, 270, -14, 480],
  ["ground02_kerb_road_seam", "ground", 1616, -2340, 1.4, 180, -18, 480],
  ["ground03_kota_paver_material", "ground", 1692, -2280, 1.5, 165, -20, 480],
  ["ground04_shoreline_masonry", "ground", 1745, -2480, 2.0, 145, -16, 520],

  // --- 12 IN-SITU PART-4 DEBT & DETAIL CLOSEUPS (36 frames) ---
  ["debt01_kb_chai_kettle_c14_3", "debt", 1621, -2472, 1.7, 270, -8, 480],
  ["debt02_kb_matka_stand_c15_4", "debt", 2100, -2105, 1.7, 270, -10, 480],
  ["debt03_kb_pwd_camper_c16_4", "debt", 2435, -2225, 1.8, 270, -8, 480],
  ["debt04_md_downpipe_c14_3", "debt", 1613, -2442, 1.7, 270, -8, 480],
  ["debt05_md_kerb_cracks_c14_3", "debt", 1618, -2510, 1.5, 210, -18, 480],
  ["debt06_md_promenade_detail", "debt", 1678, -2340, 1.6, 115, -14, 480],
  ["debt07_md_dam_signage_detail", "debt", 2452, -2232, 1.8, 300, -6, 480],
  ["debt08_mkt_chai_tapri_c14_3", "debt", 1617, -2592, 1.8, 270, -6, 480],
  ["debt09_mkt_bazaar_carts_c14_4", "debt", 1614, -2378, 1.8, 260, -6, 480],
  ["debt10_mkt_promenade_canopy", "debt", 1712, -2225, 2.0, 95, -5, 520],
  ["debt11_detail_shopfront_sign", "debt", 1624, -2615, 2.4, 275, 4, 480],
  ["debt12_detail_street_lamp_pool", "debt", 1622, -2265, 2.8, 185, -10, 520],

  // --- 4 SKYLINE FRAMES FROM OUTSIDE z08 RECT LOOKING IN (12 frames) ---
  ["skyline01_west_looking_in", "skyline", 1545, -2305, 16.0, 90, -4, 800],
  ["skyline02_south_looking_in", "skyline", 1975, -1935, 18.0, 0, -4, 800],
  ["skyline03_north_looking_in", "skyline", 2120, -2855, 22.0, 195, -5, 800],
  ["skyline04_east_looking_in", "skyline", 2855, -2220, 26.0, 268, -6, 800],
];

const TOD_MAP = { day: 10, golden: 17.5, night: 21.5 };

async function captureCamera(cam, camIdx, camTotal, todList, cfg) {
  const [id, group, x, z, dy, heading, pitch, rd] = cam;
  const needed = todList.filter((t) => cfg.force || !existsSync(path.join(cfg.outDir, `${id}_${t}.png`)));
  if (needed.length === 0) return { ok: 0, skipped: todList.length, failed: 0 };

  const alt = +(elev(x, z) + dy).toFixed(2);
  const firstTod = TOD_MAP[needed[0]];
  const params = new URLSearchParams({
    auto: "1",
    pos: `${x},${z}`,
    alt: String(alt),
    heading: String(heading),
    pitch: String(pitch),
    tier: cfg.tier,
    t: String(firstTod),
    pr: "1",
    rd: String(rd),
    doy: "80",
    lunar: "0.5",
  });

  const t0 = Date.now();
  const browser = await chromium.launch({
    headless: true,
    executablePath: "/home/spark/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome",
    args: [
      "--disable-background-timer-throttling",
      "--enable-webgl",
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader",
      "--no-sandbox",
      "--disable-dev-shm-usage",
    ],
  });
  let ok = 0, failed = 0;
  try {
    const ctx = await browser.newContext({ viewport: { width: cfg.width, height: cfg.height } });
    const page = await ctx.newPage();
    const errors = [];
    page.on("pageerror", (e) => errors.push(String(e).slice(0, 300)));
    page.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text().slice(0, 300));
    });
    await page.addInitScript(() => {
      let seed = 0x4a575021;
      Math.random = () => {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        return seed / 4294967296;
      };
    });

    await page.goto(`${cfg.base}/?${params}`, { waitUntil: "domcontentloaded", timeout: 90000 });
    await page.addStyleTag({
      content: ".jw-root>:not(canvas):not(.jw-grade):not(.jw-perf),nextjs-portal{visibility:hidden!important}",
    });

    const deadline = Date.now() + cfg.waitSec * 1000;
    let settled = false;
    let lastKey = "";
    let stableTicks = 0;
    let lastStats = null;

    while (Date.now() < deadline) {
      await page.waitForTimeout(500);
      const st = await page.evaluate(() => {
        const s = window.__ENGINE_STATS;
        const p = window.__PART2_DEBUG;
        const title = !!document.querySelector(".jw-title");
        return s ? {
          title,
          r1: s.chunksR1 || 0,
          r2: s.chunksR2 || 0,
          r3: s.chunksR3 || 0,
          tris: s.triangles || 0,
          q: s.uploadQueueDepth || 0,
          inFlight: s.inFlight || 0,
          pLoaded: p?.chunksLoaded || 0,
          pBatches: p?.activeBatchedMeshes || 0,
          pQ: p?.uploadQueueDepth || 0,
          pPending: p?.pendingBuilds || 0,
          pTex: p?.texAtlasLoaded || 0,
        } : null;
      });
      if (!st) continue;
      lastStats = st;
      const chunks = st.r1 + st.r2 + st.r3;
      const k = `${chunks},${st.pLoaded},${st.pBatches},${st.pTex},${st.q},${st.pQ}`;
      if (k !== lastKey) {
        lastKey = k;
        stableTicks = 0;
      } else {
        stableTicks++;
      }
      const ready = !st.title && st.r1 > 0 && st.tris >= 8000 && st.q === 0 && st.inFlight === 0 && st.pQ === 0 && st.pPending === 0 && st.pBatches > 0;
      if (ready && stableTicks >= 2) {
        settled = true;
        break;
      }
    }

    if (cfg.f4) {
      await page.keyboard.press("F4");
      await page.waitForTimeout(800);
    }

    for (let ti = 0; ti < needed.length; ti++) {
      const todName = needed[ti];
      const todHour = TOD_MAP[todName];
      if (ti > 0) {
        await page.evaluate((h) => {
          window.__jwSky?.setTime?.(h);
        }, todHour);
        // Wait 4 rAFs for sky, lights, water reflections, and postfx to update
        await page.evaluate(() => new Promise((r) => {
          let n = 4;
          const step = () => (--n <= 0 ? r() : requestAnimationFrame(step));
          requestAnimationFrame(step);
        }));
      }
      const fname = `${id}_${todName}.png`;
      const outPath = path.join(cfg.outDir, fname);
      await page.screenshot({ path: outPath, timeout: 90000, animations: "disabled" });
      ok++;
    }
    const sec = ((Date.now() - t0) / 1000).toFixed(1);
    console.log(
      `[${camIdx + 1}/${camTotal}] ${settled ? "OK" : "TIMEOUT"} ${id} (${needed.join(",")}) ${sec}s tris=${lastStats?.tris ?? 0} batches=${lastStats?.pBatches ?? 0} errs=${errors.length}`
    );
  } catch (e) {
    failed += needed.length - ok;
    console.error(`[${camIdx + 1}/${camTotal}] ERR ${id}:`, e.message.split("\n")[0]);
  } finally {
    await browser.close();
  }
  return { ok, skipped: todList.length - needed.length, failed };
}

async function run() {
  const env = process.env;
  const cfg = {
    base: env.BASE || "http://127.0.0.1:3205",
    outDir: env.OUT || path.join(ROOT, "research/qa/part5-w5/frames"),
    width: Number(env.WIDTH || 640),
    height: Number(env.HEIGHT || 360),
    tier: env.TIER || "high",
    force: env.FORCE === "1",
    f4: env.F4 === "1",
    waitSec: Number(env.WAIT || 120),
  };
  const pickRe = env.PICK ? new RegExp(env.PICK) : null;
  const todList = (env.TOD || "day,golden,night").split(",").map((s) => s.trim()).filter((t) => t in TOD_MAP);

  mkdirSync(cfg.outDir, { recursive: true });
  const cams = CAMERAS.filter((c) => !pickRe || pickRe.test(c[0]) || pickRe.test(c[1]));
  console.log(`Capture W5: ${cams.length} cameras x [${todList.join(",")}] -> ${cfg.outDir} (${cfg.width}x${cfg.height}, tier=${cfg.tier})`);

  let ok = 0, skipped = 0, failed = 0;
  for (let i = 0; i < cams.length; i++) {
    const r = await captureCamera(cams[i], i, cams.length, todList, cfg);
    ok += r.ok; skipped += r.skipped; failed += r.failed;
  }
  console.log(`Done: ok=${ok} skipped=${skipped} failed=${failed}`);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  run().catch((e) => {
    console.error(e);
    process.exit(1);
  });
}
