#!/usr/bin/env node
/**
 * Part 6 Work Order 2 (plan6/w2) — North & West Rim 1280x800 Capture Harness.
 *
 * Hard rules enforced:
 *   - EXACT 1280x800 PNG output (IHDR verified on every frame; no upscaling).
 *   - RAM discipline: ONE camera scene per browser launch, rd <= 900, pr = 1,
 *     browser closed cleanly between scenes.
 *   - Polls engine stats (window.__ENGINE_STATS + window.__PART2_DEBUG) until streaming settles.
 *   - Injects preserveDrawingBuffer:true on WebGL context creation and reads canvas.toDataURL('image/png')
 *     (~2x faster than CDP Page.captureScreenshot on SwiftShader at 1280x800, zero compositor starvation).
 *   - Measures own Chromium process-tree RSS + JS heap + exact timings for rig-stress telemetry.
 *
 * Usage:
 *   PATH="/tmp/node22/bin:$PATH" node research/qa/part6-w2/capture_w2.mjs \
 *     --base http://127.0.0.2:3156 --mode baseline --territory p5w1 --tods day,golden,night --prefix base_
 */
import { createRequire } from "node:module";
import { createHash } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
let playwright;
for (const candidate of ["/tmp/pw/node_modules/playwright-core", "playwright-core", "playwright"]) {
  try {
    playwright = require(candidate);
    break;
  } catch {}
}
if (!playwright) {
  console.error("ERROR: playwright-core not found. Install into /tmp/pw.");
  process.exit(1);
}
const { chromium } = playwright;

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "../../..");

// Exact 1280x800 law — never override below 1280x800
const WIDTH = 1280;
const HEIGHT = 800;
const TOD_HOURS = { dawn: 6.0, day: 10.0, golden: 17.5, night: 21.5 };

const argv = process.argv.slice(2);
function getArg(name, def = null) {
  const i = argv.indexOf(`--${name}`);
  if (i === -1) return def;
  return argv[i + 1] ?? true;
}
function hasFlag(name) {
  return argv.includes(`--${name}`);
}

const BASE = getArg("base", process.env.BASE || "http://127.0.0.2:3156");
const MODE = getArg("mode", "baseline"); // baseline | all
const TIER = getArg("tier", "low");
const TERRS = (getArg("territory", "p5w1,p5w2,p5w3,p5w4,p5w5,p5w6,p5w7")).split(",").filter(Boolean);
const TODS = (getArg("tods", "day,golden,night")).split(",").filter(Boolean);
const PICK = getArg("pick", null) ? new RegExp(getArg("pick")) : null;
const RD_OVERRIDE = getArg("rd", null) ? Math.min(900, Number(getArg("rd"))) : 550;
const OUT_DIR = path.resolve(ROOT, getArg("out", "research/qa/part6-w2/frames"));
const PREFIX = getArg("prefix", "");
const FORCE = hasFlag("force");
const FRESH_PER_TOD = hasFlag("fresh-per-tod");
const WAIT_SEC = Number(getArg("wait", 120));
const CHROME_BIN = process.env.CHROME_BIN || (fs.existsSync("/usr/bin/chromium") ? "/usr/bin/chromium" : undefined);

// Heightmap reader (exact bilinear match to engine heightmap.bin)
const hBuf = fs.readFileSync(path.join(ROOT, "public/world/heightmap.bin"));
function groundY(x, z) {
  const fx = Math.max(0, Math.min(1022.999, ((x + 4000) * 1023) / 8000));
  const fz = Math.max(0, Math.min(1022.999, ((z + 4000) * 1023) / 8000));
  const i = Math.floor(fx), j = Math.floor(fz);
  const u = fx - i, v = fz - j;
  const at = (ii, jj) => hBuf.readUInt16LE(2 * (1024 * jj + ii)) * 0.01;
  return (
    ((1 - u) * at(i, j) + u * at(i + 1, j)) * (1 - v) +
    ((1 - u) * at(i, j + 1) + u * at(i + 1, j + 1)) * v
  );
}

function pngDimensions(buf) {
  if (buf.length < 24 || buf.toString("ascii", 1, 4) !== "PNG") return [0, 0];
  return [buf.readUInt32BE(16), buf.readUInt32BE(20)];
}

function sha256Hex(buf) {
  return createHash("sha256").update(buf).digest("hex");
}

function getProcessTreeRssMB(rootPid) {
  if (!rootPid) return -1;
  try {
    const ppids = new Map();
    const rssMap = new Map();
    for (const pid of fs.readdirSync("/proc")) {
      if (!/^\d+$/.test(pid)) continue;
      try {
        const st = fs.readFileSync(`/proc/${pid}/status`, "utf8");
        const pm = st.match(/PPid:\s+(\d+)/);
        const rm = st.match(/VmRSS:\s+(\d+)\s+kB/);
        if (pm) ppids.set(Number(pid), Number(pm[1]));
        if (rm) rssMap.set(Number(pid), Number(rm[1]));
      } catch {}
    }
    const tree = new Set([rootPid]);
    let changed = true;
    while (changed) {
      changed = false;
      for (const [pid, ppid] of ppids.entries()) {
        if (tree.has(ppid) && !tree.has(pid)) {
          tree.add(pid);
          changed = true;
        }
      }
    }
    let totalKB = 0;
    for (const pid of tree) totalKB += rssMap.get(pid) || 0;
    return Math.round(totalKB / 1024);
  } catch {
    return -1;
  }
}

async function tick(page, n) {
  await page.evaluate(
    (count) =>
      new Promise((resolve) => {
        function step() {
          if (--count <= 0) resolve();
          else requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
      }),
    n,
  );
}

async function waitForSettle(page, errors, maxSec) {
  const deadline = Date.now() + maxSec * 1000;
  let seen = 0;
  let unchanged = 0;
  let prevKey = "";
  let polls = 0;
  let lastState = null;

  while (Date.now() < deadline) {
    await page.waitForTimeout(750);
    let st;
    try {
      st = await page.evaluate(() => {
        const s = window.__ENGINE_STATS || null;
        const p = window.__PART2_DEBUG || null;
        const title = !!document.querySelector(".jw-title");
        const heap = performance?.memory?.usedJSHeapSize || 0;
        return { s, p, title, heap };
      });
    } catch {
      continue;
    }
    polls++;
    lastState = st;
    if (!st.s) {
      if (errors.some((e) => e.startsWith("pageerror")) && polls > 30) break;
      continue;
    }
    const { s, p } = st;
    const count = (s.chunksR1 || 0) + (s.chunksR2 || 0) + (s.chunksR3 || 0);
    if (!seen && (s.chunksR1 || count > 0) && (p?.activeBatchedMeshes || 0) > 0) {
      seen = Date.now();
    }
    const key = [
      count,
      p?.chunksLoaded ?? 0,
      p?.activeBatchedMeshes ?? 0,
      p?.texAtlasLoaded ?? 0,
      p?.uploadQueueDepth ?? 0,
      s.uploadQueueDepth ?? 0,
    ].join(",");
    if (key !== prevKey) {
      prevKey = key;
      unchanged = polls;
    }
    const ready =
      !st.title &&
      seen > 0 &&
      (s.triangles || 0) >= 5000 &&
      (s.queued || 0) === 0 &&
      (s.inFlight || 0) === 0 &&
      (s.uploadQueueDepth || 0) === 0 &&
      (p?.uploadQueueDepth || 0) === 0 &&
      (p?.pendingBuilds || 0) === 0 &&
      (p?.activeBatchedMeshes || 0) > 0;
    if (ready && polls - unchanged >= 2) {
      return { settled: true, state: st };
    }
    if (seen && (s.triangles || 0) >= 8000 && polls - unchanged >= 8) {
      return { settled: true, state: st, note: "stable-fallback" };
    }
  }
  return { settled: false, state: lastState };
}

async function captureScene(terr, cam, todList) {
  const rd = Math.min(900, RD_OVERRIDE ?? cam.rd ?? 550);
  const gy = groundY(cam.x, cam.z);
  const alt = +(gy + (cam.agl ?? 3.0)).toFixed(2);
  const firstTod = todList[0];
  const firstHour = TOD_HOURS[firstTod] ?? 10.0;

  const args = [
    "--enable-precise-memory-info",
    "--disable-background-timer-throttling",
    "--enable-webgl",
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
  ];
  const launchOpts = { headless: true, args };
  if (CHROME_BIN) launchOpts.executablePath = CHROME_BIN;

  const t0 = Date.now();
  const browser = await chromium.launch(launchOpts);
  const rootPid = process.pid;
  const ctx = await browser.newContext({
    viewport: { width: WIDTH, height: HEIGHT },
    deviceScaleFactor: 1,
  });
  const page = await ctx.newPage();
  const errors = [];
  const results = [];
  let peakRssMB = 0;

  try {
    await page.addInitScript(() => {
      let seed = 0x4a575026;
      Math.random = () => {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        return seed / 4294967296;
      };
      const origGetContext = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (type, attrs) {
        if (type === "webgl2" || type === "webgl" || type === "experimental-webgl") {
          attrs = Object.assign({}, attrs || {}, { preserveDrawingBuffer: true });
        }
        return origGetContext.call(this, type, attrs);
      };
    });
    page.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text().slice(0, 400));
    });
    page.on("pageerror", (e) => errors.push("pageerror: " + String(e).slice(0, 400)));

    const qs = new URLSearchParams({
      pos: `${cam.x},${cam.z}`,
      alt: String(alt),
      heading: String(cam.heading ?? 0),
      pitch: String(cam.pitch ?? -4),
      t: String(firstHour),
      tier: TIER,
      rd: String(rd),
      auto: "1",
      pr: "1",
      doy: "80",
      lunar: "0.5",
    }).toString();

    const tGoto = Date.now();
    await page.goto(`${BASE}/?${qs}`, { waitUntil: "domcontentloaded", timeout: 90000 });
    const gotoMs = Date.now() - tGoto;

    await page.addStyleTag({
      content: ".jw-root>:not(canvas):not(.jw-grade):not(.jw-perf),nextjs-portal{visibility:hidden!important}",
    });

    const tSettle = Date.now();
    const { settled, state, note } = await waitForSettle(page, errors, WAIT_SEC);
    const settleMs = Date.now() - tSettle;
    peakRssMB = Math.max(peakRssMB, getProcessTreeRssMB(rootPid));

    for (let ti = 0; ti < todList.length; ti++) {
      const tod = todList[ti];
      const hour = TOD_HOURS[tod] ?? 10.0;
      const fname = `${PREFIX}${terr}_${cam.id}_${tod}.png`;
      const fpath = path.join(OUT_DIR, fname);

      if (ti > 0) {
        await page.evaluate((h) => {
          if (window.__jwSky?.setTime) window.__jwSky.setTime(h);
        }, hour);
        await tick(page, 3);
      } else {
        await tick(page, 2);
      }

      const tShot = Date.now();
      const dataUrl = await page.evaluate(() => {
        const c = document.querySelector("canvas");
        return c ? c.toDataURL("image/png") : null;
      });
      if (!dataUrl || !dataUrl.startsWith("data:image/png;base64,")) {
        throw new Error(`Canvas readback failed on ${fname}`);
      }
      const buf = Buffer.from(dataUrl.slice("data:image/png;base64,".length), "base64");
      const shotMs = Date.now() - tShot;

      const [w, h] = pngDimensions(buf);
      if (w !== WIDTH || h !== HEIGHT) {
        throw new Error(`Dimension violation on ${fname}: got ${w}x${h}, required ${WIDTH}x${HEIGHT}`);
      }
      fs.writeFileSync(fpath, buf);
      const sha256 = sha256Hex(buf);
      const rssMB = getProcessTreeRssMB(rootPid);
      peakRssMB = Math.max(peakRssMB, rssMB);
      const heapMB = Math.round((state?.heap || 0) / 1048576);
      const st = state?.s || {};
      const p = state?.p || {};

      const rec = {
        frame: fname,
        sha256,
        territory: terr,
        zone: cam.zone,
        camera: cam.id,
        category: cam.category,
        tod: hour.toFixed(1),
        todSlot: tod,
        size: [w, h],
        pos: [cam.x, cam.z],
        groundY: +gy.toFixed(2),
        alt,
        heading: cam.heading,
        pitch: cam.pitch,
        rd,
        tier: TIER,
        settled,
        note: note || "",
        gotoMs: ti === 0 ? gotoMs : 0,
        settleMs: ti === 0 ? settleMs : 0,
        shotMs,
        totalMs: Date.now() - t0,
        heapMB,
        rssMB,
        peakRssMB,
        triangles: st.triangles || 0,
        drawCalls: st.drawCalls || 0,
        batches: p.activeBatchedMeshes || 0,
        chunks: (st.chunksR1 || 0) + (st.chunksR2 || 0) + (st.chunksR3 || 0),
        errorCount: errors.length,
        errors: errors.slice(0, 3),
        ts: new Date().toISOString(),
      };
      results.push(rec);
      console.log(
        `[OK] ${fname} | ${w}x${h} | settled=${settled} | goto=${rec.gotoMs}ms settle=${rec.settleMs}ms shot=${shotMs}ms | tris=${rec.triangles} draws=${rec.drawCalls} | heap=${heapMB}MB rss=${rssMB}MB | err=${errors.length}`,
      );
    }
  } finally {
    await ctx.close().catch(() => {});
    await browser.close().catch(() => {});
  }
  return results;
}

async function main() {
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const tasks = [];
  for (const terr of TERRS) {
    const wpPath = path.join(__dirname, `waypoints-${terr}.json`);
    if (!fs.existsSync(wpPath)) {
      console.error(`Missing ${wpPath}`);
      continue;
    }
    const wp = JSON.parse(fs.readFileSync(wpPath, "utf8"));
    for (const cam of wp.waypoints) {
      if (MODE === "baseline" && !cam.baselineHero) continue;
      if (PICK && !PICK.test(`${terr}_${cam.id}`)) continue;
      tasks.push({ terr, cam });
    }
  }

  console.log(`Part6 W2 Capture Harness | mode=${MODE} | tier=${TIER} | rd=${RD_OVERRIDE} | tasks=${tasks.length} | tods=${TODS.join(",")} | ${WIDTH}x${HEIGHT} | freshPerTod=${FRESH_PER_TOD}`);
  const allResults = [];
  let failures = 0;

  for (let i = 0; i < tasks.length; i++) {
    const { terr, cam } = tasks[i];
    const pendingTods = TODS.filter((tod) => {
      const fname = `${PREFIX}${terr}_${cam.id}_${tod}.png`;
      return FORCE || !fs.existsSync(path.join(OUT_DIR, fname));
    });
    if (pendingTods.length === 0) {
      console.log(`[SKIP] ${terr}_${cam.id} (all tods exist)`);
      continue;
    }
    console.log(`\n--- [${i + 1}/${tasks.length}] ${terr} / ${cam.id} (${cam.zone}) ---`);
    try {
      if (FRESH_PER_TOD) {
        for (const tod of pendingTods) {
          const res = await captureScene(terr, cam, [tod]);
          allResults.push(...res);
        }
      } else {
        const res = await captureScene(terr, cam, pendingTods);
        allResults.push(...res);
      }
    } catch (e) {
      failures++;
      console.error(`[FAIL] ${terr}_${cam.id}:`, e?.message || e);
    }
  }

  const metaPath = path.join(OUT_DIR, `_capture_meta_${Date.now()}.json`);
  fs.writeFileSync(metaPath, JSON.stringify({ width: WIDTH, height: HEIGHT, mode: MODE, tier: TIER, rd: RD_OVERRIDE, failures, results: allResults }, null, 2) + "\n");
  console.log(`\nDone: ${allResults.length} frames captured, ${failures} scene failures. Meta -> ${metaPath}`);
  if (failures > 0) process.exitCode = 1;
}

main();
