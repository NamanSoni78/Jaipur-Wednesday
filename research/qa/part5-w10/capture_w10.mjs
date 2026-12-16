#!/usr/bin/env node
/**
 * Part 5 Work Order 10 (z14: Nahargarh Fort & Jhotwara East) Capture Harness.
 * Self-contained: spawns Next.js production server, waits for HTTP 200, runs Playwright
 * Chromium with SwiftShader WebGL, reuses browserContext+page (hot HTTP cache),
 * groups shots by station and switches TOD in-page via window.__jwSky.setTime(h)
 * (1 page load per station = 3 TODs in ~65s at full --tier high LOD0), and kills server.
 */
import { createRequire } from "node:module";
import { spawn } from "node:child_process";
import { mkdirSync, existsSync, writeFileSync, readFileSync } from "node:fs";
import path from "node:path";
import { profile } from "../../../tools/qa/v021/gl-profile.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("/working_dir/c_4800b8453ef8575f/pw_tools/node_modules/playwright-core");

const ROOT = "/working_dir/c_4800b8453ef8575f/Jaipur-Wednesday";
const NODE20_BIN = "/tmp/node22/bin";

const HM_BUF = readFileSync(path.join(ROOT, "public/world/heightmap.bin"));
function elev(x, z) {
  const fx = ((x + 4000) * 1023) / 8000;
  const fz = ((z + 4000) * 1023) / 8000;
  const i = Math.min(1022, Math.max(0, Math.floor(fx)));
  const j = Math.min(1022, Math.max(0, Math.floor(fz)));
  const u = Math.min(1, Math.max(0, fx - i));
  const v = Math.min(1, Math.max(0, fz - j));
  const at = (ci, cj) => HM_BUF.readUInt16LE(2 * (1024 * cj + ci)) * 0.01;
  return ((1 - u) * at(i, j) + u * at(i + 1, j)) * (1 - v) + ((1 - u) * at(i, j + 1) + u * at(i + 1, j + 1)) * v;
}

// 30 fixed camera stations covering all 15 chunks of z14 (c5_9..c9_11)
export const STATIONS = [
  // Hero Landmarks (6)
  { id: "hero_madhavendra", cat: "hero", chunk: "c9_11", pos: "-150,560", alt: 18, heading: 35, pitch: -12, desc: "Nahargarh Fort Madhavendra Bhawan" },
  { id: "hero_wax_museum", cat: "hero", chunk: "c9_10", pos: "-160,290", alt: 12, heading: 45, pitch: -8, desc: "Jaipur Wax Museum / Vishram Griha" },
  { id: "hero_padao_baori", cat: "hero", chunk: "c9_11", pos: "-380,570", alt: 8, heading: 55, pitch: -10, desc: "Padao Sunset Terrace & Rang De Basanti Baori" },
  { id: "hero_kali_burj", cat: "hero", chunk: "c8_11", pos: "-525,695", alt: 10, heading: 65, pitch: -8, desc: "Sunset Point / Kali Burj Promenade" },
  { id: "hero_bilal_masjid", cat: "hero", chunk: "c6_9", pos: "-1385,-165", alt: 4, heading: 355, pitch: -4, desc: "Bilal Masjid & 90 Feet Road Bazaar" },
  { id: "hero_firdaus_masjid", cat: "hero", chunk: "c5_9", pos: "-1745,-80", alt: 4, heading: 315, pitch: -4, desc: "Firdaus Masjid Sanctuary Precinct" },

  // Street-Level (8)
  { id: "st_90ft_bazaar", cat: "street", chunk: "c6_9", pos: "-1350,-240", alt: 2.2, heading: 190, pitch: -3, desc: "90 Feet Road Bazaar Street-Level" },
  { id: "st_firdaus_rd", cat: "street", chunk: "c5_9", pos: "-1685,-215", alt: 2.2, heading: 225, pitch: -3, desc: "Firdaus Masjid Road Bazaar" },
  { id: "st_vidyadhar_mid", cat: "street", chunk: "c5_10", pos: "-1750,200", alt: 2.2, heading: 160, pitch: -3, desc: "Vidyadhar Nagar Road Mid-Corridor" },
  { id: "st_vidyadhar_sw", cat: "street", chunk: "c5_11", pos: "-1790,660", alt: 2.2, heading: 20, pitch: -3, desc: "Vidyadhar Nagar Rd SW & Science Park Border" },
  { id: "st_shastri_central", cat: "street", chunk: "c6_10", pos: "-1445,325", alt: 2.2, heading: 355, pitch: -3, desc: "Central Shastri Nagar & Hanuman-Shiva Temple" },
  { id: "st_shastri_south", cat: "street", chunk: "c6_11", pos: "-1380,620", alt: 2.2, heading: 90, pitch: -3, desc: "South Shastri Nagar Residential Street" },
  { id: "st_nahri_ka_naka", cat: "street", chunk: "c7_11", pos: "-1020,620", alt: 2.2, heading: 60, pitch: -3, desc: "Nahri Ka Naka & Ram Nagar Foothills" },
  { id: "st_bhatta_basti", cat: "street", chunk: "c7_10", pos: "-1020,210", alt: 2.2, heading: 80, pitch: -3, desc: "Bhatta Basti East & Sanjay Nagar Cascade" },

  // Intersections (3)
  { id: "ix_firdaus_90ft", cat: "intersection", chunk: "c5_9", pos: "-1615,-290", alt: 3.5, heading: 215, pitch: -6, desc: "Firdaus Rd Eastern Bazaar Bend Junction" },
  { id: "ix_shastri_main", cat: "intersection", chunk: "c6_10", pos: "-1390,190", alt: 3.5, heading: 135, pitch: -6, desc: "Shastri Nagar Main Crossroad" },
  { id: "ix_fort_switchback", cat: "intersection", chunk: "c9_10", pos: "-115,270", alt: 4.5, heading: 20, pitch: -8, desc: "Nahargarh Fort Approach Switchback" },

  // Rooftops & Terraces (3)
  { id: "roof_fort_rampart", cat: "rooftop", chunk: "c9_9", pos: "-150,-140", alt: 14, heading: 160, pitch: -10, desc: "Nahargarh North Rampart Walk" },
  { id: "roof_sanjay_terrace", cat: "rooftop", chunk: "c7_9", pos: "-980,-160", alt: 14, heading: 100, pitch: -6, desc: "Upper Sanjay Nagar Terraces to Fort" },
  { id: "roof_shastri_sky", cat: "rooftop", chunk: "c6_10", pos: "-1410,110", alt: 16, heading: 105, pitch: -8, desc: "Shastri Nagar Rooftop Horizon" },

  // Skylines Looking IN (3)
  { id: "sky_from_west", cat: "skyline", chunk: "c5_10", pos: "-1940,200", alt: 45, heading: 92, pitch: -10, desc: "Skyline Looking East from Jhotwara East" },
  { id: "sky_from_south", cat: "skyline", chunk: "c6_11", pos: "-1220,760", alt: 55, heading: 40, pitch: -12, desc: "Skyline Looking North toward Fort Ridge" },
  { id: "sky_fort_ridge", cat: "skyline", chunk: "c8_10", pos: "-680,240", alt: 70, heading: 85, pitch: -18, desc: "High Skyline over Aravalli Slope & Fort Crown" },

  // Ground Closeups (4)
  { id: "gnd_fort_switchback", cat: "ground", chunk: "c9_10", pos: "-105,345", alt: 1.8, heading: 10, pitch: -22, desc: "Fort Switchback Road & Retaining Edge" },
  { id: "gnd_aravalli_slope", cat: "ground", chunk: "c8_9", pos: "-655,-310", alt: 2.0, heading: 50, pitch: -18, desc: "Aravalli North Slope & Watch-Chowki Trail" },
  { id: "gnd_sanjay_toe", cat: "ground", chunk: "c8_10", pos: "-720,180", alt: 1.8, heading: 90, pitch: -20, desc: "Sanjay Nagar Toe-Slope Road & Plinths" },
  { id: "gnd_firdaus_kerb", cat: "ground", chunk: "c5_9", pos: "-1760,-120", alt: 1.5, heading: 30, pitch: -22, desc: "Firdaus Masjid Road Kerb & Shop Apron" },

  // Water / Courtyard / Garden / Baori (3)
  { id: "yard_baori", cat: "yard", chunk: "c9_11", pos: "-365,555", alt: 4.5, heading: 55, pitch: -15, desc: "Rang De Basanti Baori Courtyard" },
  { id: "yard_fort_court", cat: "yard", chunk: "c9_11", pos: "-245,475", alt: 6.0, heading: 50, pitch: -10, desc: "Madhavendra Bhawan Inner Courtyard" },
  { id: "yard_watch_chowki", cat: "yard", chunk: "c8_9", pos: "-645,-320", alt: 3.0, heading: 280, pitch: -8, desc: "Aravalli Forest Beat Watch-Chowki Yard" },
];

// 12 Part-4 debt closeups (kitchen_bath x4, micro_details x4, market x4)
export const DEBT_SHOTS = [
  { id: "debt_kb_cylinder1", cat: "debt_kitchen_bath", chunk: "c5_9", pos: "-1832,-303", alt: 1.4, heading: 135, pitch: -20, desc: "Kitchen/Bath 19kg Cylinder Trolley (c5_9)" },
  { id: "debt_kb_cylinder2", cat: "debt_kitchen_bath", chunk: "c5_9", pos: "-1877,-280", alt: 1.4, heading: 135, pitch: -20, desc: "Kitchen/Bath Dhaba Gas Trolley (c5_9)" },
  { id: "debt_kb_stove1", cat: "debt_kitchen_bath", chunk: "c5_9", pos: "-1961,-187", alt: 1.5, heading: 135, pitch: -18, desc: "Kitchen/Bath 2-Burner Steel Stove (c5_9)" },
  { id: "debt_kb_dhaba2", cat: "debt_kitchen_bath", chunk: "c5_9", pos: "-1635,-384", alt: 1.4, heading: 135, pitch: -20, desc: "Kitchen/Bath Commercial Cylinder (c5_9)" },

  { id: "debt_md_plaque", cat: "debt_micro_details", chunk: "c5_9", pos: "-1809,-282", alt: 2.0, heading: 135, pitch: -5, desc: "Micro-details Ceramic House Plaque (c5_9)" },
  { id: "debt_md_cctv", cat: "debt_micro_details", chunk: "c5_9", pos: "-1913,-168", alt: 2.4, heading: 135, pitch: -8, desc: "Micro-details Parapet CCTV Camera (c5_9)" },
  { id: "debt_md_rooftop", cat: "debt_micro_details", chunk: "c5_9", pos: "-1892,-116", alt: 6.5, heading: 135, pitch: -15, desc: "Micro-details Rooftop Sky Clutter (c5_9)" },
  { id: "debt_md_tankpipe", cat: "debt_micro_details", chunk: "c5_9", pos: "-1735,-338", alt: 8.0, heading: 135, pitch: -15, desc: "Micro-details Overflow Tank Pipe (c5_9)" },

  { id: "debt_mkt_counter1", cat: "debt_market", chunk: "c5_9", pos: "-1825,-377", alt: 1.5, heading: 135, pitch: -15, desc: "Market Steel Shop Counter (c5_9)" },
  { id: "debt_mkt_bench1", cat: "debt_market", chunk: "c5_9", pos: "-1618,-118", alt: 1.5, heading: 135, pitch: -15, desc: "Market Shopfront Plank Bench (c5_9)" },
  { id: "debt_mkt_fridge1", cat: "debt_market", chunk: "c5_9", pos: "-1691,-164", alt: 1.5, heading: 135, pitch: -15, desc: "Market Shopfront Visicooler Fridge (c5_9)" },
  { id: "debt_mkt_counter2", cat: "debt_market", chunk: "c5_9", pos: "-1753,-74", alt: 1.5, heading: 135, pitch: -15, desc: "Market Firdaus Precinct Counter (c5_9)" },
];

// 16 Extra Hero/Wall/Detail Closeups across z14 (including flat-summit fort landmarks)
export const EXTRA_CLOSEUPS = [
  { id: "cu_madhavendra_summit", cat: "closeup", chunk: "c9_11", pos: "-255,485", alt: 10.0, heading: 52, pitch: -10, desc: "Madhavendra Bhawan Flat Summit Complex" },
  { id: "cu_padao_summit", cat: "closeup", chunk: "c9_11", pos: "-385,575", alt: 8.0, heading: 55, pitch: -8, desc: "Padao Sunset Terrace & Baori Flat Plateau" },
  { id: "cu_kali_burj_summit", cat: "closeup", chunk: "c8_11", pos: "-515,660", alt: 8.0, heading: 48, pitch: -8, desc: "Kali Burj Bastion Flat Crest" },
  { id: "cu_fort_approach_walls", cat: "closeup", chunk: "c9_10", pos: "-180,380", alt: 8.0, heading: 340, pitch: -8, desc: "Nahargarh Approach Ramparts & Terraces" },
  { id: "cu_fort_wall_north", cat: "closeup", chunk: "c9_9", pos: "-170,-110", alt: 5.0, heading: 110, pitch: -10, desc: "Nahargarh North Rampart Wall Continuity" },
  { id: "cu_fort_gate_tadi", cat: "closeup", chunk: "c9_11", pos: "-210,560", alt: 4.0, heading: 70, pitch: -8, desc: "Nahargarh Tadigate & Fort Approach Wall" },
  { id: "cu_kali_burj_edge", cat: "closeup", chunk: "c8_11", pos: "-488,672", alt: 3.5, heading: 40, pitch: -12, desc: "Kali Burj Bastion & Vendor Parapet" },
  { id: "cu_bilal_dome", cat: "closeup", chunk: "c6_9", pos: "-1388,-182", alt: 6.0, heading: 0, pitch: -5, desc: "Bilal Masjid Facade & Compound Wall" },
  { id: "cu_firdaus_gate", cat: "closeup", chunk: "c5_9", pos: "-1760,-95", alt: 3.0, heading: 340, pitch: -6, desc: "Firdaus Masjid Entrance & Wall" },
  { id: "cu_hanuman_shrine", cat: "closeup", chunk: "c6_10", pos: "-1450,310", alt: 3.0, heading: 0, pitch: -8, desc: "Shastri Nagar Hanuman-Shiva Temple" },
  { id: "cu_sector8_temple", cat: "closeup", chunk: "c5_11", pos: "-1784,680", alt: 3.0, heading: 0, pitch: -8, desc: "Sector 8 Temple & Vidyadhar Corner" },
  { id: "cu_nahri_bazaar", cat: "closeup", chunk: "c7_11", pos: "-980,640", alt: 2.5, heading: 30, pitch: -6, desc: "Nahri Ka Naka Shopfronts & Signage" },
  { id: "cu_bhatta_walls", cat: "closeup", chunk: "c7_10", pos: "-960,240", alt: 2.5, heading: 110, pitch: -8, desc: "Bhatta Basti Retaining & Compound Walls" },
  { id: "cu_sanjay_stairs", cat: "closeup", chunk: "c7_9", pos: "-940,-180", alt: 2.5, heading: 85, pitch: -10, desc: "Upper Sanjay Nagar Foothill Street" },
  { id: "cu_shastri_plinths", cat: "closeup", chunk: "c6_11", pos: "-1320,580", alt: 2.2, heading: 270, pitch: -12, desc: "South Shastri Nagar Plinths & Kerbs" },
  { id: "cu_vidyadhar_corner", cat: "closeup", chunk: "c5_10", pos: "-1720,160", alt: 2.5, heading: 180, pitch: -8, desc: "Vidyadhar Nagar Road Bazaar Signage" },
];

const BEFORE_IDS = new Set([
  "hero_madhavendra", "hero_wax_museum", "hero_kali_burj", "hero_bilal_masjid", "hero_firdaus_masjid",
  "st_90ft_bazaar", "st_firdaus_rd", "st_nahri_ka_naka",
  "gnd_fort_switchback", "sky_from_west",
]);

function parseArgs() {
  const args = process.argv.slice(2);
  const opts = {
    set: "before",
    out: "/tmp/p5w10_before",
    skipDir: null,
    tods: ["10"],
    pick: null,
    width: 800,
    height: 450,
    rd: 350,
    tier: "high",
    port: 3010,
    force: false,
    waitSec: 35,
    offset: 0,
    limit: 0,
  };
  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a === "--set") opts.set = args[++i];
    else if (a === "--out") opts.out = args[++i];
    else if (a === "--skip-dir") opts.skipDir = args[++i];
    else if (a === "--tods") opts.tods = args[++i].split(",");
    else if (a === "--pick") opts.pick = new RegExp(args[++i]);
    else if (a === "--width") opts.width = Number(args[++i]);
    else if (a === "--height") opts.height = Number(args[++i]);
    else if (a === "--rd") opts.rd = Number(args[++i]);
    else if (a === "--tier") opts.tier = args[++i];
    else if (a === "--port") opts.port = Number(args[++i]);
    else if (a === "--wait") opts.waitSec = Number(args[++i]);
    else if (a === "--offset") opts.offset = Number(args[++i]);
    else if (a === "--limit") opts.limit = Number(args[++i]);
    else if (a === "--force") opts.force = true;
  }
  return opts;
}

async function waitForServer(url, timeoutMs = 45000) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeoutMs) {
    try {
      const r = await fetch(url);
      if (r.ok) return true;
    } catch {}
    await new Promise((r) => setTimeout(r, 800));
  }
  throw new Error(`Server at ${url} did not start within ${timeoutMs}ms`);
}

function buildStationGroups(opts) {
  let pool = [];
  if (opts.set === "before") {
    pool = STATIONS.filter((s) => BEFORE_IDS.has(s.id));
  } else if (opts.set === "grid") {
    pool = STATIONS;
  } else if (opts.set === "debt") {
    pool = DEBT_SHOTS;
  } else if (opts.set === "closeups") {
    pool = EXTRA_CLOSEUPS;
  } else if (opts.set === "all") {
    pool = [...STATIONS, ...DEBT_SHOTS, ...EXTRA_CLOSEUPS];
  }
  if (opts.pick) pool = pool.filter((s) => opts.pick.test(s.id));

  const groups = [];
  for (const s of pool) {
    const jobs = [];
    for (const tod of opts.tods) {
      const tag = tod === "10" ? "day" : tod === "17.5" ? "golden" : tod === "21.5" ? "night" : `t${tod}`;
      const name = `${s.id}_${tag}`;
      const existsInOut = existsSync(path.join(opts.out, `${name}.png`));
      const existsInSkip = opts.skipDir ? existsSync(path.join(opts.skipDir, `${name}.png`)) : false;
      if (opts.force || (!existsInOut && !existsInSkip)) {
        jobs.push({ ...s, tod, tag, name });
      }
    }
    if (jobs.length > 0) groups.push({ station: s, jobs });
  }
  return groups;
}

async function main() {
  const opts = parseArgs();
  mkdirSync(opts.out, { recursive: true });
  let groups = buildStationGroups(opts);
  const totalPendingStations = groups.length;
  if (opts.offset > 0) groups = groups.slice(opts.offset);
  if (opts.limit > 0) groups = groups.slice(0, opts.limit);
  const totalShots = groups.reduce((acc, g) => acc + g.jobs.length, 0);
  console.log(`Stations: ${totalPendingStations} pending total, running ${groups.length} stations (${totalShots} shots) -> ${opts.out}`);
  if (groups.length === 0) return;

  const baseUrl = `http://127.0.0.1:${opts.port}`;
  const server = spawn(
    `${NODE20_BIN}/node`,
    ["node_modules/next/dist/bin/next", "start", "-p", String(opts.port)],
    {
      cwd: ROOT,
      env: { ...process.env, PATH: `${NODE20_BIN}:${process.env.PATH}` },
      stdio: ["ignore", "pipe", "pipe"],
    }
  );
  server.stderr.on("data", (d) => {
    const s = d.toString();
    if (/Error|EADDRINUSE/i.test(s)) process.stderr.write(`[next] ${s}`);
  });

  const cleanup = () => {
    try { server.kill("SIGTERM"); } catch {}
    setTimeout(() => { try { server.kill("SIGKILL"); } catch {} }, 1500);
  };
  process.on("SIGINT", () => { cleanup(); process.exit(1); });
  process.on("SIGTERM", () => { cleanup(); process.exit(1); });

  try {
    await waitForServer(baseUrl);
    console.log(`Next.js server ready on ${baseUrl}`);

    const launchArgs = [
      "--no-sandbox",
      "--disable-dev-shm-usage",
      "--disable-background-timer-throttling",
      "--enable-webgl",
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader",
      "--host-resolver-rules=MAP jw.local 127.0.0.1",
    ];

    const manifestPath = path.join(opts.out, "manifest.json");
    let results = [];
    if (existsSync(manifestPath)) {
      try { results = JSON.parse(readFileSync(manifestPath, "utf8")); } catch {}
    }
    const resultByName = new Map(results.map((r) => [r.name, r]));

    let browser = null;
    let ctx = null;
    let page = null;
    let errors = [];

    const openFreshPage = async () => {
      if (ctx) { try { await ctx.close(); } catch {} }
      if (browser) { try { await browser.close(); } catch {} }
      browser = await chromium.launch({
        headless: true,
        executablePath: "/usr/bin/google-chrome",
        args: launchArgs,
      });
      ctx = await browser.newContext({ viewport: { width: opts.width, height: opts.height } });
      page = await ctx.newPage();
      await page.addInitScript(profile);
      page.on("pageerror", (e) => errors.push(String(e).slice(0, 300)));
      page.on("console", (m) => {
        if (m.type() === "error") errors.push(m.text().slice(0, 300));
      });
    };

    let shotCounter = 0;
    for (let gIdx = 0; gIdx < groups.length; gIdx++) {
      const { station, jobs } = groups[gIdx];
      if (!browser || !page || true) {
        await openFreshPage();
      }
      errors = [];

      const firstJob = jobs[0];
      const [px, pz] = station.pos.split(",").map(Number);
      const worldAlt = +(elev(px, pz) + station.alt).toFixed(2);
      const params = new URLSearchParams({
        pos: station.pos,
        alt: String(worldAlt),
        heading: String(station.heading),
        pitch: String(station.pitch),
        t: String(firstJob.tod),
        tier: opts.tier,
        rd: String(opts.rd),
        auto: "1",
        pr: "1",
        doy: "80",
        lunar: "0.5",
      });
      const url = `http://jw.local:${opts.port}/?${params.toString()}`;
      const t0 = Date.now();
      let settled = false;
      let triCount = 0;
      try {
        await page.goto(url, { waitUntil: "domcontentloaded", timeout: 120000 });
        await page.addStyleTag({
          content: ".jw-root>:not(canvas):not(.jw-grade):not(.jw-perf),nextjs-portal{visibility:hidden!important}",
        });

        let seen = 0, unchanged = 0, lastKey = "";
        const deadline = Date.now() + opts.waitSec * 1000;
        while (Date.now() < deadline) {
          await page.waitForTimeout(400);
          const state = await page.evaluate(() => window.__QA_SAMPLE ? window.__QA_SAMPLE() : null);
          if (!state || !state.st) continue;
          const { now, st, p, title, frames } = state;
          triCount = st.triangles || 0;
          if (!seen && st.chunksR1 && p?.activeBatchedMeshes) seen = now;
          const count = (st.chunksR1 || 0) + (st.chunksR2 || 0) + (st.chunksR3 || 0);
          const cur = [count, p?.chunksLoaded, p?.activeBatchedMeshes, p?.texAtlasLoaded, p?.uploadQueueDepth, st.uploadQueueDepth].join(",");
          if (cur !== lastKey) {
            unchanged = frames.length;
            lastKey = cur;
          }
          if (title || !seen || triCount < 10000 || st.queued || p?.uploadQueueDepth || (p?.chunksLoaded || 0) < count || (p?.pendingBuilds ?? 0) > 0) continue;
          if (frames.length - unchanged >= 2 && !st.inFlight && !st.uploadQueueDepth) {
            settled = true;
            break;
          }
        }
        await page.evaluate(() => new Promise((r) => requestAnimationFrame(r)));

        // Capture first TOD
        {
          const outPath = path.join(opts.out, `${firstJob.name}.png`);
          await page.screenshot({ path: outPath, type: "png", timeout: 120000, animations: "disabled" });
          shotCounter++;
          const dt = ((Date.now() - t0) / 1000).toFixed(1);
          console.log(`[${shotCounter}/${totalShots}] ${firstJob.name} (load, ${settled ? "settled" : "timeout"}, ${dt}s, tris=${triCount}, errs=${errors.length})`);
          resultByName.set(firstJob.name, { name: firstJob.name, id: firstJob.id, cat: firstJob.cat, chunk: firstJob.chunk, pos: firstJob.pos, alt: firstJob.alt, heading: firstJob.heading, pitch: firstJob.pitch, tod: firstJob.tod, tag: firstJob.tag, desc: firstJob.desc, settled, sec: Number(dt), tris: triCount, errors: errors.slice(0, 3) });
        }

        // Capture remaining TODs in-page via window.__jwSky.setTime(h) — ~4s per TOD!
        for (let j = 1; j < jobs.length; j++) {
          const job = jobs[j];
          const tj0 = Date.now();
          const switched = await page.evaluate((h) => {
            if (window.__jwSky && typeof window.__jwSky.setTime === "function") {
              window.__jwSky.setTime(h);
              return true;
            }
            return false;
          }, Number(job.tod));
          if (!switched) {
            throw new Error("window.__jwSky.setTime not available");
          }
          await page.waitForTimeout(250);
          await page.evaluate(() => new Promise((r) => requestAnimationFrame(r)));
          const outPath = path.join(opts.out, `${job.name}.png`);
          await page.screenshot({ path: outPath, type: "png", timeout: 120000, animations: "disabled" });
          shotCounter++;
          const dt = ((Date.now() - tj0) / 1000).toFixed(1);
          console.log(`[${shotCounter}/${totalShots}] ${job.name} (setTime, ${dt}s, tris=${triCount}, errs=${errors.length})`);
          resultByName.set(job.name, { name: job.name, id: job.id, cat: job.cat, chunk: job.chunk, pos: job.pos, alt: job.alt, heading: job.heading, pitch: job.pitch, tod: job.tod, tag: job.tag, desc: job.desc, settled, sec: Number(dt), tris: triCount, errors: errors.slice(0, 3) });
        }
      } catch (err) {
        console.error(`[station ${gIdx + 1}/${groups.length}] FAILED ${station.id}: ${err.message}`);
        for (const job of jobs) {
          if (!resultByName.has(job.name)) {
            resultByName.set(job.name, { name: job.name, error: err.message });
          }
        }
        await openFreshPage();
      }
      writeFileSync(manifestPath, JSON.stringify([...resultByName.values()], null, 2));
    }
    if (ctx) await ctx.close();
    if (browser) await browser.close();
  } finally {
    cleanup();
  }
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
