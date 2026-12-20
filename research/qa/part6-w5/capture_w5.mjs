#!/usr/bin/env node
/**
 * Part 6 W5 (South & East Ring) — 1280x800 Full-Resolution Capture Harness.
 *
 * HARD RULE: Every frame is captured at EXACTLY 1280x800 (verified via PNG IHDR).
 * Uses preserveDrawingBuffer + direct WebGL canvas PNG readback to avoid SwiftShader
 * Page.captureScreenshot compositor timeouts/OOMs under 1280x800 software GL.
 * RAM discipline: Fresh Chromium launch & close per scene, rd <= 900, pr = 1.
 * Per-zone execution only (never per-slice).
 */
import { createRequire } from "node:module";
import { createHash } from "node:crypto";
import { execSync } from "node:child_process";
import { readFileSync, writeFileSync, appendFileSync, mkdirSync, existsSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(__dirname, "../../..");
const require = createRequire(import.meta.url);

let chromium;
try {
  ({ chromium } = require("playwright"));
} catch {
  ({ chromium } = require("/tmp/pw/node_modules/playwright-core"));
}

const WIDTH = 1280;
const HEIGHT = 800;

const env = process.env;
const BASE = env.BASE || "http://127.0.0.1:3065";
const TERRITORIES = (env.TERRITORY || "p5w25")
  .split(",")
  .map((s) => s.trim())
  .filter(Boolean);
const MODE = env.MODE || "baseline";
const PICK = env.PICK ? new RegExp(env.PICK) : null;
const TOD_MAP = { day: "10", golden: "17.5", night: "21.5", dawn: "6" };
const TODS = (env.TODS || "day,golden,night")
  .split(",")
  .map((s) => s.trim())
  .filter((t) => TOD_MAP[t]);
const OUT_DIR = resolve(ROOT, env.OUT_DIR || "research/qa/part6-w5/frames");
const SUFFIX = env.SUFFIX || "";
const TIER = env.TIER || "low";
const RD_CAP = Math.min(900, Number(env.RD || 500));
const WAIT_SEC = Number(env.WAIT || 75);
const FORCE = env.FORCE === "1";
const METRICS_FILE = resolve(__dirname, "rig-metrics.jsonl");
const CHROME_EXE = env.CHROME_EXE || undefined;

mkdirSync(OUT_DIR, { recursive: true });

function pngDimensions(buf) {
  if (buf.length < 24 || buf.toString("ascii", 1, 4) !== "PNG") return [0, 0];
  return [buf.readUInt32BE(16), buf.readUInt32BE(20)];
}

function getChromiumTotalRssMb() {
  try {
    const out = execSync("ps -eo comm,rss | awk '/chrom/{sum+=$2} END{print sum+0}'", {
      encoding: "utf8",
    }).trim();
    return Math.round((Number(out) / 1024) * 10) / 10;
  } catch {
    return null;
  }
}

const CHROMIUM_ARGS = [
  "--no-sandbox",
  "--disable-dev-shm-usage",
  "--enable-precise-memory-info",
  "--disable-background-timer-throttling",
  "--enable-webgl",
  "--use-gl=angle",
  "--use-angle=swiftshader",
  "--enable-unsafe-swiftshader",
];

const jobs = [];
for (const terr of TERRITORIES) {
  const wpPath = resolve(__dirname, `waypoints-${terr}.json`);
  if (!existsSync(wpPath)) {
    console.error(`Missing waypoint file: ${wpPath}`);
    process.exit(1);
  }
  const wp = JSON.parse(readFileSync(wpPath, "utf8"));
  const cams = (wp.cameras || []).filter((c) => {
    if (PICK) return PICK.test(c.id);
    if (MODE === "baseline") return Boolean(c.baseline);
    return true;
  });
  for (const cam of cams) {
    for (const tod of TODS) {
      const filename = `${terr}_${cam.id}_${tod}${SUFFIX}.png`;
      jobs.push({
        territory: terr,
        zone: wp.zone,
        cam,
        tod,
        todVal: TOD_MAP[tod],
        filename,
        pngPath: resolve(OUT_DIR, filename),
      });
    }
  }
}

console.log(
  `P6W5 Capture: territories=[${TERRITORIES.join(",")}] mode=${MODE} jobs=${jobs.length} size=${WIDTH}x${HEIGHT} rd<=${RD_CAP} tier=${TIER} out=${OUT_DIR}`
);

let captured = 0;
let skipped = 0;
let failed = 0;

for (const [idx, job] of jobs.entries()) {
  if (!FORCE && existsSync(job.pngPath)) {
    skipped++;
    continue;
  }

  const tStart = Date.now();
  let browser = null;
  let status = "timeout";
  const errors = [];
  let lastStats = null;
  let peakHeapMb = 0;
  let browserRssMb = null;

  try {
    browser = await chromium.launch({
      headless: true,
      executablePath: CHROME_EXE,
      args: CHROMIUM_ARGS,
    });
    const ctx = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT } });
    const page = await ctx.newPage();

    // Force preserveDrawingBuffer so canvas.toDataURL captures the exact rendered 1280x800 WebGL frame
    await page.addInitScript(() => {
      const orig = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (type, attrs) {
        if (type === "webgl" || type === "webgl2" || type === "experimental-webgl") {
          attrs = Object.assign({}, attrs || {}, { preserveDrawingBuffer: true });
        }
        return orig.call(this, type, attrs);
      };
      let seed = 0x4a575036;
      Math.random = () => {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        return seed / 4294967296;
      };
    });

    page.on("pageerror", (e) => errors.push("pageerror: " + String(e).slice(0, 240)));
    page.on("console", (m) => {
      if (m.type() === "error") errors.push("console: " + m.text().slice(0, 240));
    });

    const rd = Math.min(job.cam.rd || RD_CAP, RD_CAP);
    const params = new URLSearchParams({
      pos: `${job.cam.x},${job.cam.z}`,
      alt: String(job.cam.alt),
      heading: String(job.cam.heading),
      pitch: String(job.cam.pitch),
      t: job.todVal,
      tier: TIER,
      rd: String(rd),
      auto: "1",
      pr: "1",
    });

    const url = `${BASE}/?${params}`;
    await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });

    let seen = false;
    let unchanged = 0;
    let prevKey = "";
    const deadline = tStart + WAIT_SEC * 1000;

    while (Date.now() < deadline) {
      await page.waitForTimeout(500);
      const state = await page.evaluate(() => {
        const st = window.__ENGINE_STATS;
        const p = window.__PART2_DEBUG?.getStats?.() || window.__PART2_DEBUG;
        const heap = performance?.memory?.usedJSHeapSize || 0;
        return { st, p, heap };
      });
      if (!state || !state.st) continue;
      const { st, p, heap } = state;
      if (heap) peakHeapMb = Math.max(peakHeapMb, Math.round((heap / 1048576) * 10) / 10);

      const count = (st.chunksR1 || 0) + (st.chunksR2 || 0) + (st.chunksR3 || 0);
      if (!seen && st.chunksR1 && st.triangles > 10000) seen = true;

      const key = `${count},${p?.chunksLoaded},${p?.activeBatchedMeshes},${st.uploadQueueDepth},${st.triangles}`;
      if (key !== prevKey) {
        unchanged = 0;
        prevKey = key;
      } else {
        unchanged++;
      }

      lastStats = {
        tris: st.triangles,
        draws: st.drawCalls,
        chunks: count,
        pLoaded: p?.chunksLoaded ?? 0,
        pBatches: p?.activeBatchedMeshes ?? 0,
        pPlacements: p?.placements ?? 0,
        upQ: st.uploadQueueDepth ?? 0,
        pUpQ: p?.uploadQueueDepth ?? 0,
        pending: p?.pendingBuilds ?? 0,
      };

      if (
        !seen ||
        st.triangles < 10000 ||
        st.queued ||
        st.inFlight ||
        st.uploadQueueDepth ||
        (p?.uploadQueueDepth ?? 0) > 1 ||
        (p?.pendingBuilds ?? 0) > 0
      ) {
        continue;
      }

      if (unchanged >= 2) {
        status = "settled";
        break;
      }
    }

    const tSettled = Date.now();
    // Wait one rAF so final frame is in the preserved WebGL drawing buffer, then pause rAF during PNG encode
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => {
      window.requestAnimationFrame = () => 0;
      r();
    })));

    const cap = await page.evaluate(() => {
      const c = document.querySelector("canvas");
      if (!c) return null;
      return { w: c.width, h: c.height, url: c.toDataURL("image/png") };
    });
    if (!cap || !cap.url) throw new Error("Canvas missing or empty");

    const pngBuf = Buffer.from(cap.url.split(",")[1], "base64");
    const [w, h] = pngDimensions(pngBuf);
    if (w !== WIDTH || h !== HEIGHT) {
      throw new Error(`Dimension violation: got ${w}x${h}, required ${WIDTH}x${HEIGHT}`);
    }

    writeFileSync(job.pngPath, pngBuf);
    const sha256 = createHash("sha256").update(pngBuf).digest("hex");
    browserRssMb = getChromiumTotalRssMb();

    const tEnd = Date.now();
    const record = {
      ts: new Date().toISOString(),
      frame: job.filename,
      territory: job.territory,
      zone: job.zone,
      camera: job.cam.id,
      tod: job.todVal,
      size: [w, h],
      sha256,
      status,
      elapsed_ms: tEnd - tStart,
      settle_ms: tSettled - tStart,
      shot_ms: tEnd - tSettled,
      rd,
      tier: TIER,
      peak_heap_mb: peakHeapMb,
      browser_rss_mb: browserRssMb,
      stats: lastStats,
      error_count: errors.length,
    };
    appendFileSync(METRICS_FILE, JSON.stringify(record) + "\n");
    captured++;
    console.log(
      `[${idx + 1}/${jobs.length}] ${job.filename} ${w}x${h} ${status} ${((tEnd - tStart) / 1000).toFixed(1)}s (settle=${((tSettled - tStart) / 1000).toFixed(1)}s, readback=${((tEnd - tSettled) / 1000).toFixed(1)}s) tris=${lastStats?.tris ?? 0} draws=${lastStats?.draws ?? 0} heap=${peakHeapMb}MB errs=${errors.length}`
    );
  } catch (err) {
    failed++;
    const tEnd = Date.now();
    const record = {
      ts: new Date().toISOString(),
      frame: job.filename,
      territory: job.territory,
      zone: job.zone,
      camera: job.cam.id,
      tod: job.todVal,
      size: [0, 0],
      status: "error",
      elapsed_ms: tEnd - tStart,
      error: String(err).slice(0, 300),
      error_count: errors.length + 1,
    };
    appendFileSync(METRICS_FILE, JSON.stringify(record) + "\n");
    console.error(`[${idx + 1}/${jobs.length}] FAIL ${job.filename}: ${String(err).slice(0, 200)}`);
  } finally {
    if (browser) {
      await browser.close().catch(() => {});
    }
  }
}

console.log(`Done: captured=${captured} skipped=${skipped} failed=${failed}`);
if (failed > 0) process.exit(1);
