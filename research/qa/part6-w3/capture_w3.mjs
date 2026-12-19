#!/usr/bin/env node
/**
 * Part 6 Work Order 3 (Old North City: p5w8..p5w13) 1280x800 Capture Harness.
 *
 * Hard rules enforced:
 *  - EVERY output PNG is verified to be EXACTLY 1280x800 (no upscaling, no half-res).
 *  - RAM discipline: ONE station per page load, rd <= 900, pr = 1, page+context closed between stations.
 *  - In-page TOD switching via window.__jwSky.setTime(h) after streaming settles.
 *  - Records full rig-stress telemetry (timing, peak RSS/heap, page loads, errors/OOMs, sha256).
 *
 * Usage:
 *   node research/qa/part6-w3/capture_w3.mjs --mode baseline --out research/qa/part6-w3/frames
 *   node research/qa/part6-w3/capture_w3.mjs --mode baseline --terr p5w8 --pick gaitor_01
 *   node research/qa/part6-w3/capture_w3.mjs --mode after --terr p5w8,p5w10 --out research/qa/part6-w3/before_after/after
 */
import { createRequire } from "node:module";
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { profile } from "../../../tools/qa/v021/gl-profile.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(__dirname, "../../..");

const require = createRequire(import.meta.url);
let playwright;
for (const candidate of [
  "/tmp/pw/node_modules/playwright-core",
  "playwright-core",
  "playwright",
]) {
  try {
    playwright = require(candidate);
    break;
  } catch {}
}
if (!playwright) {
  console.error("FATAL: Could not load playwright-core or playwright.");
  process.exit(1);
}
const { chromium } = playwright;

const WIDTH = 1280;
const HEIGHT = 800;
const TOD_MAP = {
  "10": "day",
  "10.0": "day",
  "17.5": "golden",
  "21.5": "night",
  "6": "dawn",
};

const ALL_TERRITORIES = ["p5w8", "p5w9", "p5w10", "p5w11", "p5w12", "p5w13"];

// Heightmap reader for ground-relative camera altitude (AGL -> world Y)
const HM_BUF = fs.readFileSync(path.join(REPO, "public/world/heightmap.bin"));
const HM_N = Math.round(Math.sqrt(HM_BUF.length / 2));
function groundAt(x, z) {
  const gx = ((x + 4000) / 8000) * (HM_N - 1);
  const gz = ((z + 4000) / 8000) * (HM_N - 1);
  const i = Math.min(HM_N - 2, Math.max(0, Math.floor(gx)));
  const j = Math.min(HM_N - 2, Math.max(0, Math.floor(gz)));
  const u = Math.min(1, Math.max(0, gx - i));
  const v = Math.min(1, Math.max(0, gz - j));
  const at = (ci, cj) => HM_BUF.readUInt16LE(2 * (HM_N * cj + ci)) * 0.01;
  return (
    ((1 - u) * at(i, j) + u * at(i + 1, j)) * (1 - v) +
    ((1 - u) * at(i, j + 1) + u * at(i + 1, j + 1)) * v
  );
}

function pngDimensions(buf) {
  if (buf.length < 24 || buf.toString("ascii", 1, 4) !== "PNG") {
    throw new Error("Invalid PNG buffer");
  }
  return [buf.readUInt32BE(16), buf.readUInt32BE(20)];
}

function sha256Hex(buf) {
  return createHash("sha256").update(buf).digest("hex");
}

function getProcessTreeRssMB(rootPid) {
  try {
    const children = new Map();
    const rssMap = new Map();
    for (const entry of fs.readdirSync("/proc")) {
      if (!/^\d+$/.test(entry)) continue;
      const pid = Number(entry);
      try {
        const stat = fs.readFileSync(`/proc/${entry}/status`, "utf8");
        const pm = stat.match(/PPid:\s+(\d+)/);
        const rm = stat.match(/VmRSS:\s+(\d+)\s+kB/);
        if (pm) {
          const ppid = Number(pm[1]);
          if (!children.has(ppid)) children.set(ppid, []);
          children.get(ppid).push(pid);
        }
        if (rm) rssMap.set(pid, Number(rm[1]));
      } catch {}
    }
    if (!rootPid) return 0;
    let totalKB = 0;
    const queue = [rootPid];
    const seen = new Set();
    while (queue.length) {
      const cur = queue.shift();
      if (seen.has(cur)) continue;
      seen.add(cur);
      totalKB += rssMap.get(cur) || 0;
      for (const ch of children.get(cur) || []) queue.push(ch);
    }
    return Math.round(totalKB / 1024);
  } catch {
    return 0;
  }
}

function parseArgs() {
  const args = process.argv.slice(2);
  const opts = {
    mode: "baseline", // baseline | full | custom
    terr: ALL_TERRITORIES,
    out: path.join(REPO, "research/qa/part6-w3/frames"),
    prefix: "",
    suffix: "",
    tods: ["10", "17.5", "21.5"],
    pick: null,
    tier: "high",
    rdCap: 900,
    port: 3030,
    base: null,
    waitSec: 75,
    force: false,
    metricsOut: path.join(REPO, "research/qa/part6-w3/rig-stress-metrics.json"),
    limit: 0,
  };
  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a === "--mode") opts.mode = args[++i];
    else if (a === "--terr") opts.terr = args[++i].split(",");
    else if (a === "--out") opts.out = path.resolve(args[++i]);
    else if (a === "--prefix") opts.prefix = args[++i];
    else if (a === "--suffix") opts.suffix = args[++i];
    else if (a === "--tods") opts.tods = args[++i].split(",");
    else if (a === "--pick") opts.pick = new RegExp(args[++i]);
    else if (a === "--tier") opts.tier = args[++i];
    else if (a === "--rd-cap") opts.rdCap = Math.min(900, Number(args[++i]));
    else if (a === "--port") opts.port = Number(args[++i]);
    else if (a === "--base") opts.base = args[++i];
    else if (a === "--wait") opts.waitSec = Number(args[++i]);
    else if (a === "--metrics") opts.metricsOut = path.resolve(args[++i]);
    else if (a === "--limit") opts.limit = Number(args[++i]);
    else if (a === "--force") opts.force = true;
  }
  return opts;
}

async function waitForServer(url, timeoutMs = 45000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const r = await fetch(url);
      if (r.ok) return true;
    } catch {}
    await new Promise((r) => setTimeout(r, 500));
  }
  return false;
}

async function tick(page, n) {
  await page.evaluate(
    (count) =>
      new Promise((resolve) => {
        let left = count;
        function step() {
          if (--left <= 0) resolve();
          else requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
      }),
    n,
  );
}

async function main() {
  const opts = parseArgs();
  fs.mkdirSync(opts.out, { recursive: true });

  // Load waypoints
  let stations = [];
  for (const t of opts.terr) {
    const wpPath = path.join(__dirname, `waypoints-${t}.json`);
    const data = JSON.parse(fs.readFileSync(wpPath, "utf8"));
    for (const c of data.cameras) {
      if (opts.mode === "baseline" && !c.baseline) continue;
      if (opts.pick && !opts.pick.test(c.id) && !opts.pick.test(`${c.territory}_${c.id}`)) continue;
      stations.push(c);
    }
  }
  if (opts.limit > 0) stations = stations.slice(0, opts.limit);
  console.log(`[capture_w3] mode=${opts.mode} stations=${stations.length} tods=${opts.tods.join(",")} size=${WIDTH}x${HEIGHT}`);
  if (stations.length === 0) {
    console.log("No stations matched. Exiting.");
    return;
  }

  let serverProc = null;
  let baseUrl = opts.base;
  if (!baseUrl) {
    baseUrl = `http://127.0.0.2:${opts.port}`;
    const alreadyUp = await waitForServer(baseUrl, 2000);
    if (!alreadyUp) {
      console.log(`[capture_w3] Starting Next.js production server on :${opts.port}...`);
      const nextBin = path.join(REPO, "node_modules/.bin/next");
      serverProc = spawn(nextBin, ["start", "-p", String(opts.port), "-H", "127.0.0.2"], {
        cwd: REPO,
        stdio: ["ignore", "pipe", "pipe"],
        env: { ...process.env },
      });
      serverProc.stderr.on("data", (d) => {
        const s = d.toString().trim();
        if (s && !s.includes("ExperimentalWarning")) console.error("[next]", s);
      });
      const ok = await waitForServer(baseUrl, 45000);
      if (!ok) {
        serverProc.kill("SIGTERM");
        throw new Error(`Next.js server failed to start on ${baseUrl}`);
      }
      console.log(`[capture_w3] Server ready at ${baseUrl}`);
    } else {
      console.log(`[capture_w3] Reusing running server at ${baseUrl}`);
    }
  }

  // Load existing metrics if present so incremental runs accumulate
  let metrics = { runs: [], frames: [] };
  if (fs.existsSync(opts.metricsOut)) {
    try {
      metrics = JSON.parse(fs.readFileSync(opts.metricsOut, "utf8"));
    } catch {}
  }

  const runSummary = {
    startedAt: new Date().toISOString(),
    mode: opts.mode,
    size: [WIDTH, HEIGHT],
    tier: opts.tier,
        ao: "0",
    stationsRequested: stations.length,
    pageLoads: 0,
    framesCaptured: 0,
    failures: 0,
    ooms: 0,
    peakRssMB: 0,
    peakHeapMB: 0,
  };

  const launchArgs = [
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--enable-precise-memory-info",
    "--disable-background-timer-throttling",
    "--enable-webgl",
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
  ];

  try {
    for (let si = 0; si < stations.length; si++) {
      const st = stations[si];
      // Check if all requested TODs already exist
      const pendingTods = opts.tods.filter((tod) => {
        const slot = TOD_MAP[tod] || `t${tod}`;
        const fname = `${opts.prefix}${st.territory}_${st.id}_${slot}${opts.suffix}.png`;
        return opts.force || !fs.existsSync(path.join(opts.out, fname));
      });
      if (pendingTods.length === 0) {
        console.log(`[${si + 1}/${stations.length}] SKIP ${st.territory}_${st.id} (all TODs exist)`);
        continue;
      }

      const rd = Math.min(opts.rdCap, Number(st.rd || 550));
      const firstTod = pendingTods[0];
      const gY = groundAt(st.x, st.z);
      const qs = new URLSearchParams({
        pos: `${st.x},${st.z}`,
        alt: (gY + Number(st.alt)).toFixed(2),
        heading: String(st.heading),
        pitch: String(st.pitch),
        t: String(firstTod),
        tier: opts.tier,
        ao: "0",
        rd: String(rd),
        pr: "1",
        auto: "1",
      });
      const url = `${baseUrl}/?${qs.toString()}`;
      const stStart = Date.now();
      let browser = null;
      const errors = [];
      runSummary.pageLoads += 1;

      try {
        browser = await chromium.launch({
          headless: true,
          executablePath: "/usr/bin/chromium",
          args: launchArgs,
        });
        const context = await browser.newContext({
          viewport: { width: WIDTH, height: HEIGHT },
          deviceScaleFactor: 1,
        });
        const page = await context.newPage();
        await page.addInitScript(profile);
        await page.addInitScript(() => {
          let seed = 0x4a575021;
          Math.random = () => {
            seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
            return seed / 4294967296;
          };
        });
        page.on("console", (m) => {
          if (m.type() === "error") errors.push(m.text().slice(0, 300));
        });
        page.on("pageerror", (e) => errors.push("pageerror: " + String(e).slice(0, 300)));
        page.on("crash", () => {
          errors.push("PAGE_CRASH_OOM");
          runSummary.ooms += 1;
        });

        console.log(`[${si + 1}/${stations.length}] LOAD ${st.territory}_${st.id} (${st.zone}/${st.chunk}, rd=${rd}, gY=${gY.toFixed(1)})`);
        await page.goto(url, { waitUntil: "domcontentloaded", timeout: 90000 });
        await page.addStyleTag({
          content: ".jw-root>:not(canvas),nextjs-portal{visibility:hidden!important}",
        });

        // Poll until streaming settles
        const deadline = Date.now() + opts.waitSec * 1000;
        let seen = false;
        let unchanged = 0;
        let lastKey = "";
        let settled = false;
        let lastHeapMB = 0;
        let lastTris = 0;

        while (Date.now() < deadline) {
          await page.waitForTimeout(500);
          const state = await page.evaluate(() => (window.__QA_SAMPLE ? window.__QA_SAMPLE() : null));
          if (!state || !state.st) continue;
          const { st: eng, p, title, frames, heap } = state;
          lastHeapMB = Math.round((heap || 0) / 1048576);
          lastTris = eng.triangles || 0;
          if (lastHeapMB > runSummary.peakHeapMB) runSummary.peakHeapMB = lastHeapMB;

          const count = (eng.chunksR1 || 0) + (eng.chunksR2 || 0) + (eng.chunksR3 || 0);
          if (!seen && eng.chunksR1 && p?.activeBatchedMeshes) seen = true;
          const key = [
            count,
            p?.chunksLoaded,
            p?.activeBatchedMeshes,
            p?.texAtlasLoaded,
            p?.uploadQueueDepth,
            eng.uploadQueueDepth,
          ].join(",");
          if (key !== lastKey) {
            unchanged = frames.length;
            lastKey = key;
          }
          if (
            !title &&
            seen &&
            eng.triangles >= 5000 &&
            !eng.queued &&
            !p?.uploadQueueDepth &&
            (p?.chunksLoaded ?? 0) >= count &&
            (p?.pendingBuilds ?? 0) === 0 &&
            frames.length - unchanged >= 4 &&
            !eng.inFlight &&
            !eng.uploadQueueDepth
          ) {
            settled = true;
            break;
          }
        }

        const settleMs = Date.now() - stStart;
        const rssMB = getProcessTreeRssMB(process.pid);
        if (rssMB > runSummary.peakRssMB) runSummary.peakRssMB = rssMB;

        for (let ti = 0; ti < pendingTods.length; ti++) {
          const tod = pendingTods[ti];
          const slot = TOD_MAP[tod] || `t${tod}`;
          const fname = `${opts.prefix}${st.territory}_${st.id}_${slot}${opts.suffix}.png`;
          const outPath = path.join(opts.out, fname);
          const fStart = Date.now();

          if (ti > 0) {
            await page.evaluate((h) => {
              if (window.__jwSky && typeof window.__jwSky.setTime === "function") {
                window.__jwSky.setTime(Number(h));
              }
            }, tod);
            await tick(page, 2);
          } else {
            await tick(page, 2);
          }

          const png = await page.screenshot({ timeout: 120000, type: "png" });
          const [w, h] = pngDimensions(png);
          if (w !== WIDTH || h !== HEIGHT) {
            throw new Error(`Dimension mismatch for ${fname}: got ${w}x${h}, required ${WIDTH}x${HEIGHT}`);
          }
          fs.writeFileSync(outPath, png);
          const hash = sha256Hex(png);
          const capMs = Date.now() - fStart;
          const curRss = getProcessTreeRssMB(process.pid);
          if (curRss > runSummary.peakRssMB) runSummary.peakRssMB = curRss;

          runSummary.framesCaptured += 1;
          metrics.frames.push({
            frame: fname,
            territory: st.territory,
            zone: st.zone,
            camera: st.id,
            tod: String(tod),
            size: [w, h],
            sha256: hash,
            settled,
            settleMs: ti === 0 ? settleMs : 0,
            captureMs: capMs,
            rssMB: curRss,
            heapMB: lastHeapMB,
            triangles: lastTris,
            errors: errors.length,
            ts: new Date().toISOString(),
          });
          console.log(
            `   -> ${fname} [${w}x${h}] settled=${settled} settle=${ti === 0 ? settleMs : 0}ms cap=${capMs}ms rss=${curRss}MB heap=${lastHeapMB}MB tris=${lastTris} sha=${hash.slice(0, 10)}`,
          );
        }

        await page.close();
        await context.close();
      } catch (err) {
        runSummary.failures += 1;
        console.error(`   FAIL ${st.territory}_${st.id}:`, err.message);
        metrics.frames.push({
          frame: `${st.territory}_${st.id}_ERROR`,
          territory: st.territory,
          zone: st.zone,
          camera: st.id,
          error: err.message,
          ts: new Date().toISOString(),
        });
      } finally {
        if (browser) {
          try {
            await browser.close();
          } catch {}
        }
      }

      // Persist metrics incrementally after every station
      fs.writeFileSync(opts.metricsOut, JSON.stringify(metrics, null, 2));
    }
  } finally {
    runSummary.finishedAt = new Date().toISOString();
    metrics.runs.push(runSummary);
    fs.writeFileSync(opts.metricsOut, JSON.stringify(metrics, null, 2));
    if (serverProc) {
      serverProc.kill("SIGTERM");
    }
  }
  console.log("[capture_w3] DONE:", JSON.stringify(runSummary));
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
