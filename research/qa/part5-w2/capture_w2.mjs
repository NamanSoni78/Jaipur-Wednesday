#!/usr/bin/env node
/**
 * Part 5 Work Order 2 (z02 + z06) headless visual capture harness.
 * Groups cameras by spatial cluster so each cluster reuses a warm WebGL context
 * (cutting capture time 5-6x while closing contexts between groups to keep RAM low).
 *
 * Usage:
 *   node research/qa/part5-w2/capture_w2.mjs --mode before [--port 3001] [--filter substr] [--resume]
 *   node research/qa/part5-w2/capture_w2.mjs --mode after  [--port 3001] [--group g01] [--filter substr] [--resume]
 */
import { createRequire } from "node:module";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("/tmp/pw/node_modules/playwright-core");

const __dir = dirname(fileURLToPath(import.meta.url));
const CAMERAS = JSON.parse(readFileSync(join(__dir, "cameras_w2.json"), "utf8"));

const args = process.argv.slice(2);
function argVal(flag, def = null) {
  const i = args.indexOf(flag);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : def;
}
const hasFlag = (flag) => args.includes(flag);

const MODE = argVal("--mode", "after"); // before | after
const PORT = argVal("--port", "3001");
const FILTER = argVal("--filter", "");
const GROUP = argVal("--group", "");
const RESUME = hasFlag("--resume");
const F4_DEBUG = hasFlag("--f4");
const WIDTH = Number(argVal("--w", "800"));
const HEIGHT = Number(argVal("--h", "450"));
const RD = Number(argVal("--rd", "550"));
const TIER = argVal("--tier", "high");
const BASE_URL = `http://localhost:${PORT}`;
const OUT_DIR = join(__dir, MODE === "before" ? "before" : "after");
mkdirSync(OUT_DIR, { recursive: true });

const TOD_HOURS = { day: 10.0, golden: 17.5, night: 21.5 };

const CHROME_CANDIDATES = [
  "/home/spark/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome",
  "/usr/bin/chromium",
  "/usr/bin/chromium-browser",
  "/usr/bin/google-chrome",
];
const EXEC_PATH = CHROME_CANDIDATES.find((p) => existsSync(p));

async function tick(page, frames = 2) {
  await page.evaluate(
    (n) =>
      new Promise((res) => {
        let left = n;
        const step = () => (--left <= 0 ? res() : requestAnimationFrame(step));
        requestAnimationFrame(step);
      }),
    frames
  );
}

async function waitForSettle(page, maxMs = 45000, minWaitMs = 2500) {
  const t0 = Date.now();
  let seen = false;
  let stable = 0;
  let lastKey = "";
  while (Date.now() - t0 < maxMs) {
    await page.waitForTimeout(400);
    const st = await page.evaluate(() => {
      const s = window.__ENGINE_STATS;
      if (!s) return null;
      const p = s.part2 || {};
      return {
        chunks: (s.chunksR1 || 0) + (s.chunksR2 || 0) + (s.chunksR3 || 0),
        r1: s.chunksR1 || 0,
        tris: s.triangles || 0,
        q: s.uploadQueueDepth || 0,
        inFlight: s.inFlight || 0,
        queued: s.queued || 0,
        p2Chunks: p.chunksLoaded || 0,
        p2Meshes: p.activeBatchedMeshes || 0,
        p2Q: p.uploadQueueDepth || 0,
        p2Pend: p.pendingBuilds || 0,
        p2Tex: p.texAtlasLoaded || 0,
        hasSky: Boolean(window.__jwSky?.setTime),
        titleVisible: Boolean(document.querySelector(".jw-title")),
      };
    });
    if (!st || !st.hasSky || st.titleVisible) continue;
    if (!seen && st.r1 > 0 && st.tris > 8000 && st.p2Meshes > 0) seen = true;
    const key = `${st.chunks},${st.p2Chunks},${st.p2Meshes},${st.p2Q},${st.p2Pend},${st.q},${st.p2Tex}`;
    if (key === lastKey) stable++;
    else {
      stable = 0;
      lastKey = key;
    }
    const elapsed = Date.now() - t0;
    if (seen && elapsed >= minWaitMs && st.q === 0 && st.p2Q === 0 && st.p2Pend === 0 && st.inFlight === 0 && st.queued === 0 && stable >= 2) {
      return { status: "settled", ms: elapsed, st };
    }
    if (seen && elapsed >= 10000 && st.p2Q === 0 && st.p2Pend === 0 && stable >= 4) {
      return { status: "settled_soft", ms: elapsed, st };
    }
  }
  return { status: "timeout", ms: Date.now() - t0, st: null };
}

function selectCameras() {
  let list = CAMERAS;
  if (MODE === "before") list = list.filter((c) => c.before);
  if (GROUP) {
    const groups = new Set(GROUP.split(","));
    list = list.filter((c) => groups.has(c.group));
  }
  if (FILTER) list = list.filter((c) => c.id.includes(FILTER) || c.chunk.includes(FILTER));
  return list;
}

async function main() {
  const cams = selectCameras();
  if (!cams.length) {
    console.error("No cameras matched filters.");
    process.exit(1);
  }

  // Group cameras by spatial cluster so each cluster shares 1 warm WebGL context
  const byGroup = new Map();
  for (const c of cams) {
    const tods = MODE === "before" ? ["day"] : c.tods;
    const pending = RESUME ? tods.filter((t) => !existsSync(join(OUT_DIR, `${c.id}_${t}.jpg`))) : tods;
    if (!pending.length) continue;
    if (!byGroup.has(c.group)) byGroup.set(c.group, []);
    byGroup.get(c.group).push({ cam: c, tods: pending });
  }

  console.log(`[capture_w2] mode=${MODE} groups=${byGroup.size} out=${OUT_DIR} ${WIDTH}x${HEIGHT}`);
  if (!byGroup.size) {
    console.log("[capture_w2] All requested frames already exist (--resume).");
    return;
  }

  const browser = await chromium.launch({
    executablePath: EXEC_PATH,
    headless: true,
    args: [
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader",
      "--ignore-gpu-blocklist",
      "--no-sandbox",
      "--disable-dev-shm-usage",
    ],
  });

  const manifest = [];
  let done = 0;
  let failed = 0;

  for (const [grp, entries] of byGroup.entries()) {
    const first = entries[0].cam;
    const firstTod = entries[0].tods[0];
    const context = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT }, deviceScaleFactor: 1 });
    const page = await context.newPage();
    const errors = [];
    page.on("pageerror", (e) => {
      errors.push(String(e));
      console.error("  [pageerror]", String(e).slice(0, 160));
    });
    page.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text());
    });

    const qs = new URLSearchParams({
      pos: `${first.x},${first.z}`,
      alt: String(first.y),
      heading: String(first.heading),
      pitch: String(first.pitch),
      t: String(TOD_HOURS[firstTod]),
      tier: TIER,
      rd: String(first.tags.includes("skyline") ? 900 : RD),
      auto: "1",
      pr: "1",
      doy: "80",
      lunar: "0.5",
    });

    try {
      await page.goto(`${BASE_URL}/?${qs}`, { waitUntil: "domcontentloaded", timeout: 60000 });
      await page.addStyleTag({
        content: ".jw-root>:not(canvas):not(.jw-grade),nextjs-portal{visibility:hidden!important}",
      });
      await waitForSettle(page, 45000, 3000);

      let prevX = first.x;
      let prevZ = first.z;

      for (const { cam, tods } of entries) {
        const dist = Math.hypot(cam.x - prevX, cam.z - prevZ);
        await page.evaluate(
          ({ h, x, y, z, hd, pt }) => {
            window.__jwSky?.setTime?.(h);
            window.__jwSky?.setCameraPos?.(x, y, z, hd, pt);
          },
          { h: TOD_HOURS[tods[0]], x: cam.x, y: cam.y, z: cam.z, hd: cam.heading, pt: cam.pitch }
        );
        if (dist > 60) {
          await waitForSettle(page, 30000, 2000);
        }
        prevX = cam.x;
        prevZ = cam.z;

        for (const tod of tods) {
          await page.evaluate(
            ({ h, x, y, z, hd, pt }) => {
              window.__jwSky?.setTime?.(h);
              window.__jwSky?.setCameraPos?.(x, y, z, hd, pt);
            },
            { h: TOD_HOURS[tod], x: cam.x, y: cam.y, z: cam.z, hd: cam.heading, pt: cam.pitch }
          );
          await tick(page, 3);
          const outFile = join(OUT_DIR, `${cam.id}_${tod}.jpg`);
          await page.screenshot({ path: outFile, type: "jpeg", quality: 86, timeout: 60000 });
          done++;
          manifest.push({
            id: `${cam.id}_${tod}`,
            camId: cam.id,
            tod,
            zone: cam.zone,
            chunk: cam.chunk,
            tags: cam.tags,
            file: outFile,
            errors: errors.length,
          });
          console.log(`[${done}] (${grp}) ${cam.id}_${tod}.jpg (errs=${errors.length})`);
        }

        if (F4_DEBUG && (cam.tags.includes("road") || cam.tags.includes("hero"))) {
          await page.evaluate(() => window.__jwSky?.setTime?.(10.0));
          await page.keyboard.press("F4");
          await tick(page, 3);
          await page.screenshot({ path: join(OUT_DIR, `${cam.id}_f4.jpg`), type: "jpeg", quality: 86, timeout: 60000 });
          await page.keyboard.press("F4");
          await tick(page, 1);
        }
      }
    } catch (err) {
      failed++;
      console.error(`[FAIL group=${grp}]`, err.message || err);
    } finally {
      await context.close();
    }
  }

  await browser.close();
  writeFileSync(join(OUT_DIR, `manifest_${GROUP || "all"}.json`), JSON.stringify(manifest, null, 2) + "\n");
  console.log(`[capture_w2] COMPLETE: captured=${done} failed=${failed}`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
