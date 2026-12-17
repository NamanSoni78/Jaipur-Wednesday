#!/usr/bin/env node
/**
 * Part 5 Work Order 1 (W1) — Self-contained Headless Chromium capture harness.
 * Reads public/world/heightmap.bin to convert relative camera height (j.alt)
 * into exact world-Y altitude (groundY(x, z) + j.alt).
 */
import { chromium } from "/tmp/pw-core/node_modules/playwright-core/index.mjs";
import { spawn } from "node:child_process";
import { mkdirSync, existsSync, writeFileSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { profile } from "../../../tools/qa/v021/gl-profile.mjs";
import { BASE_POSES, TODS } from "./poses_w1.mjs";

// Exact heightmap reader matching rust/crates/jw-height/src/lib.rs
const hmBuf = readFileSync("public/world/heightmap.bin");
const hmU16 = new Uint16Array(hmBuf.buffer, hmBuf.byteOffset, hmBuf.byteLength / 2);
const HM_N = 1024;
const HM_SIDE = 8000.0;
const HM_HALF = HM_SIDE / 2.0;
function groundY(x, z) {
  const fx = ((x + HM_HALF) / HM_SIDE) * (HM_N - 1);
  const fz = ((z + HM_HALF) / HM_SIDE) * (HM_N - 1);
  const cx = Math.max(0, Math.min(HM_N - 2, Math.floor(fx)));
  const cz = Math.max(0, Math.min(HM_N - 2, Math.floor(fz)));
  const tx = Math.max(0, Math.min(1, fx - cx));
  const tz = Math.max(0, Math.min(1, fz - cz));
  const h00 = hmU16[cz * HM_N + cx] / 100.0;
  const h10 = hmU16[cz * HM_N + cx + 1] / 100.0;
  const h01 = hmU16[(cz + 1) * HM_N + cx] / 100.0;
  const h11 = hmU16[(cz + 1) * HM_N + cx + 1] / 100.0;
  return (h00 * (1 - tx) + h10 * tx) * (1 - tz) + (h01 * (1 - tx) + h11 * tx) * tz;
}

const argv = process.argv.slice(2);
function getArg(name, def = "") {
  const i = argv.indexOf(`--${name}`);
  return i >= 0 && i + 1 < argv.length ? argv[i + 1] : def;
}
const hasFlag = (name) => argv.includes(`--${name}`);

const HOST = getArg("host", "127.0.0.2");
const PORT = Number(getArg("port", process.env.PORT || "3091"));
const BASE = `http://${HOST}:${PORT}`;
const MODE = getArg("mode", process.env.MODE || "after");
const OUT = getArg("out", join("research/qa/part5-w1", MODE));
const WIDTH = Number(getArg("width", "640"));
const HEIGHT = Number(getArg("height", "360"));
const RD = getArg("rd", "380");
const TIER = getArg("tier", "high");
const RECYCLE = Number(getArg("recycle", "9"));
const WAIT_S = Number(getArg("wait", "65"));
const PICK_STR = getArg("pick", "");
const PICK = PICK_STR ? new RegExp(PICK_STR) : null;
const TOD_STR = getArg("tod", "");
const TOD_FILTER = TOD_STR ? new Set(TOD_STR.split(",")) : null;
const LIMIT = Number(getArg("limit", "0"));
const FORCE = hasFlag("force");

mkdirSync(OUT, { recursive: true });

let jobs = [];
if (MODE === "before") {
  for (const p of BASE_POSES) {
    if (!p.before) continue;
    if (PICK && !PICK.test(p.id)) continue;
    jobs.push({ ...p, tod: "noon", t: "12.5", fname: `${p.id}_noon.jpg` });
  }
} else {
  for (const tod of TODS) {
    if (TOD_FILTER && !TOD_FILTER.has(tod.name)) continue;
    for (const p of BASE_POSES) {
      if (PICK && !PICK.test(p.id)) continue;
      jobs.push({ ...p, tod: tod.name, t: tod.t, fname: `${p.id}_${tod.name}.jpg` });
    }
  }
}

let serverProc = null;
async function startServer() {
  if (hasFlag("no-server")) return;
  const nodeBin = "/tmp/node22-bin/node";
  serverProc = spawn(
    nodeBin,
    ["--preserve-symlinks", "./node_modules/next/dist/bin/next", "dev", "--webpack", "-p", String(PORT), "-H", HOST],
    {
      stdio: ["ignore", "pipe", "pipe"],
      env: { ...process.env, NODE_PATH: "/tmp/jw-nm" },
    }
  );
  await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error("Server start timeout")), 45000);
    serverProc.stdout.on("data", (d) => {
      const s = d.toString();
      if (s.includes("Ready") || s.includes("started server") || s.includes(String(PORT))) {
        clearTimeout(timer);
        setTimeout(resolve, 800);
      }
    });
    serverProc.stderr.on("data", (d) => {
      if (d.toString().includes("EADDRINUSE")) {
        clearTimeout(timer);
        resolve();
      }
    });
    serverProc.on("exit", (code) => {
      clearTimeout(timer);
      if (code) reject(new Error(`Server exited with ${code}`));
    });
  });
  console.log(`Server ready on ${BASE}`);
}

const args = [
  "--no-sandbox",
  "--disable-dev-shm-usage",
  "--enable-precise-memory-info",
  "--disable-background-timer-throttling",
  "--enable-webgl",
  "--use-gl=angle",
  "--use-angle=swiftshader",
  "--enable-unsafe-swiftshader",
  "--ignore-gpu-blocklist",
];

let browser = null;
let sinceRecycle = 0;
let captured = 0;
let skipped = 0;
let failed = 0;
const manifest = [];

async function ensureBrowser() {
  if (!browser || sinceRecycle >= RECYCLE) {
    if (browser) { try { await browser.close(); } catch {} }
    browser = await chromium.launch({ headless: true, executablePath: "/usr/bin/google-chrome", args });
    sinceRecycle = 0;
  }
}

try {
  await startServer();
  for (let i = 0; i < jobs.length; i++) {
    const j = jobs[i];
    const outPath = join(OUT, j.fname);
    if (existsSync(outPath) && !FORCE) {
      skipped++;
      continue;
    }
    if (LIMIT > 0 && captured >= LIMIT) break;
    await ensureBrowser();
    sinceRecycle++;
    const ctx = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT } });
    const page = await ctx.newPage();
    const errors = [];
    let status = "timeout";
    const t0 = Date.now();
    try {
      await page.addInitScript(profile);
      await page.addInitScript(() => {
        let seed = 0x4a575021;
        Math.random = () => {
          seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
          return seed / 4294967296;
        };
      });
      page.on("pageerror", (e) => errors.push(String(e).slice(0, 200)));
      const worldAlt = (groundY(j.x, j.z) + j.alt).toFixed(2);
      const qs = new URLSearchParams({
        pos: `${j.x},${j.z}`,
        alt: worldAlt,
        heading: String(j.heading),
        pitch: String(j.pitch),
        t: j.t,
        tier: TIER,
        rd: RD,
        auto: "1",
        pr: "1",
      });
      await page.goto(`${BASE}/?${qs}`, { waitUntil: "domcontentloaded", timeout: 60000 });
      await page.addStyleTag({
        content: ".jw-root>:not(canvas):not(.jw-grade):not(.jw-perf),nextjs-portal{visibility:hidden!important}",
      });

      let seen = 0, unchanged = 0, key = "", last = null;
      const deadline = t0 + WAIT_S * 1000;
      while (Date.now() < deadline) {
        await page.waitForTimeout(450);
        const state = await page.evaluate(() => (window.__QA_SAMPLE ? window.__QA_SAMPLE() : null));
        if (!state || !state.st) continue;
        const { now, st, p, title, frames } = state;
        if (!seen && st.chunksR1 && p?.activeBatchedMeshes) seen = now;
        const count = st.chunksR1 + st.chunksR2 + st.chunksR3;
        const current = [count, p?.chunksLoaded, p?.activeBatchedMeshes, p?.texAtlasLoaded, p?.uploadQueueDepth, st.uploadQueueDepth].join(",");
        if (current !== key) {
          unchanged = frames.length;
          key = current;
        }
        last = state;
        if (title || !seen || st.triangles < 5000 || st.queued || p.uploadQueueDepth || p.chunksLoaded < count || (p.pendingBuilds ?? 0) > 0) {
          continue;
        }
        if (frames.length - unchanged >= 3 && !st.inFlight && !st.uploadQueueDepth) {
          status = "settled";
          break;
        }
      }
      await page.screenshot({ path: outPath, type: "jpeg", quality: 84 });
      captured++;
      const dt = ((Date.now() - t0) / 1000).toFixed(1);
      const tris = last?.st?.triangles ?? 0;
      console.log(`[${i + 1}/${jobs.length}] ${j.fname} y=${worldAlt} ${status} ${dt}s tris=${tris} errs=${errors.length}`);
      manifest.push({ file: outPath, id: j.id, zone: j.zone, chunk: j.chunk, tod: j.tod, worldAlt: Number(worldAlt), status, tris, errs: errors.length });
    } catch (e) {
      failed++;
      console.error(`[${i + 1}/${jobs.length}] FAIL ${j.fname}: ${e.message}`);
    } finally {
      try { await ctx.close(); } catch {}
    }
  }
} finally {
  if (browser) { try { await browser.close(); } catch {} }
  if (serverProc) { try { serverProc.kill("SIGTERM"); } catch {} }
}
writeFileSync(join(OUT, "_manifest.json"), JSON.stringify({ mode: MODE, captured, skipped, failed, items: manifest }, null, 2));
console.log(`DONE mode=${MODE} captured=${captured} skipped=${skipped} failed=${failed}`);
