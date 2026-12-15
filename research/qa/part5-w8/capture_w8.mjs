#!/usr/bin/env node
// W8 Headless Capture Harness v2 — fast & rock-solid via:
// 1. Automatic heightmap groundY + eyeH -> absAlt
// 2. rAF pause during page.screenshot() so dense 1.5M-tri chunks never time out
// 3. Multi-ToD capture per camera via window.__jwSky.setTime() (3x faster!)
import { createRequire } from "node:module";
import { mkdirSync, writeFileSync, readFileSync, existsSync } from "node:fs";
import { CAMERAS, TODS } from "./poses_w8.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("/tmp/pw/node_modules/playwright-core");

const manifest = JSON.parse(readFileSync("public/world/manifest.json", "utf8"));
const H_N = Number(manifest.heightmap.res);
const H_SIDE = Number(manifest.sizeM);
const hBuf = readFileSync("public/world/heightmap.bin");
const hData = new Uint16Array(hBuf.buffer, hBuf.byteOffset, H_N * H_N);

function demHeight(x, z) {
  const half = H_SIDE * 0.5;
  const fx = ((x + half) / H_SIDE) * (H_N - 1);
  const ix = Math.max(0, Math.min(H_N - 2, Math.floor(fx)));
  const u = Math.max(0, Math.min(1, fx - ix));
  const fz = ((z + half) / H_SIDE) * (H_N - 1);
  const iz = Math.max(0, Math.min(H_N - 2, Math.floor(fz)));
  const v = Math.max(0, Math.min(1, fz - iz));
  const i = iz * H_N + ix;
  const a = hData[i], b = hData[i + 1], c = hData[i + H_N], d = hData[i + H_N + 1];
  const top = a + (b - a) * u;
  const bot = c + (d - c) * u;
  return (top + (bot - top) * v) / 100.0;
}

const env = process.env;
const BASE = env.BASE || "http://127.0.0.2:3088";
const OUT = env.OUT || "research/qa/part5-w8/before";
const WIDTH = Number(env.WIDTH || 640);
const HEIGHT = Number(env.HEIGHT || 360);
const RD = env.RD || "450";
const WAIT_S = Number(env.WAIT || 55);
const TOD_FILTER = env.TOD || "all";
const PICK = new RegExp(env.PICK || ".");
const FORCE = env.FORCE === "1";
const F4 = env.F4 === "1";

const tods = TOD_FILTER === "all" ? TODS : TODS.filter((t) => TOD_FILTER.split(",").includes(t.key));
const cams = CAMERAS.filter((c) => PICK.test(c.id));

mkdirSync(OUT, { recursive: true });
console.log(`[capture_w8] ${cams.length} cameras x ${tods.length} ToDs (${cams.length * tods.length} frames) -> ${OUT} (${WIDTH}x${HEIGHT}, rd=${RD})`);

const BROWSER_ARGS = [
  "--enable-webgl",
  "--use-gl=angle",
  "--use-angle=swiftshader",
  "--enable-unsafe-swiftshader",
  "--disable-background-timer-throttling",
  "--disable-dev-shm-usage",
  "--no-sandbox",
];

let done = 0;
let failed = 0;
const totalFrames = cams.length * tods.length;

async function waitFrames(page, n) {
  await page.evaluate(
    (count) =>
      new Promise((resolve) => {
        const orig = window.__ORIG_RAF || window.requestAnimationFrame.bind(window);
        let left = count;
        function step() {
          if (--left <= 0) resolve();
          else orig(step);
        }
        orig(step);
      }),
    n,
  );
}

for (const cam of cams) {
  const neededTods = tods.filter((tod) => FORCE || !existsSync(`${OUT}/${cam.id}_${tod.key}.png`));
  if (neededTods.length === 0) {
    done += tods.length;
    continue;
  }

  const [px, pz] = cam.pos.split(",").map(Number);
  const groundY = demHeight(px, pz) + 0.02;
  const absAlt = (groundY + Number(cam.alt)).toFixed(2);
  const firstTod = neededTods[0];

  const t0 = Date.now();
  const browser = await chromium.launch({
    headless: true,
    executablePath: "/usr/bin/chromium",
    args: BROWSER_ARGS,
  });
  const ctx = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT } });
  const page = await ctx.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e).slice(0, 300)));
  page.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text().slice(0, 300));
  });

  try {
    await page.addInitScript(() => {
      let seed = 0x4a575021;
      Math.random = () => {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        return seed / 4294967296;
      };
      // Pausable rAF wrapper so page.screenshot() never starves on SwiftShader
      const origRaf = window.requestAnimationFrame.bind(window);
      window.__ORIG_RAF = origRaf;
      window.__PAUSE_RAF = false;
      window.__QUEUED_RAF = [];
      window.requestAnimationFrame = (cb) => {
        if (window.__PAUSE_RAF) {
          window.__QUEUED_RAF.push(cb);
          return 0;
        }
        return origRaf(cb);
      };
      window.__RESUME_RAF = () => {
        window.__PAUSE_RAF = false;
        const q = window.__QUEUED_RAF.splice(0);
        for (const cb of q) origRaf(cb);
      };
    });

    const params = new URLSearchParams({
      pos: cam.pos,
      alt: absAlt,
      heading: cam.heading,
      pitch: cam.pitch,
      t: firstTod.t,
      tier: "high",
      rd: RD,
      auto: "1",
      pr: "1",
      wasm: "0",
    });
    const url = `${BASE}/?${params.toString()}`;
    await page.goto(url, { waitUntil: "domcontentloaded", timeout: 90000 });
    await page.addStyleTag({
      content: ".jw-root>:not(canvas):not(.jw-grade),nextjs-portal{visibility:hidden!important}",
    });

    const deadline = t0 + WAIT_S * 1000;
    let status = "timeout";
    let lastKey = "";
    let stableTicks = 0;
    let lastState = null;

    while (Date.now() < deadline) {
      await page.waitForTimeout(400);
      const state = await page.evaluate(() => {
        const st = window.__ENGINE_STATS;
        const p = window.__PART2_DEBUG;
        return {
          hasSt: Boolean(st),
          r1: st?.chunksR1 ?? 0,
          r2: st?.chunksR2 ?? 0,
          r3: st?.chunksR3 ?? 0,
          tris: st?.triangles ?? 0,
          draws: st?.drawCalls ?? 0,
          queued: st?.queued ?? 0,
          inFlight: st?.inFlight ?? 0,
          stUp: st?.uploadQueueDepth ?? 0,
          pChunks: p?.chunksLoaded ?? 0,
          pBatches: p?.activeBatchedMeshes ?? 0,
          pPlacements: p?.placements ?? 0,
          pUp: p?.uploadQueueDepth ?? 0,
          pPend: p?.pendingBuilds ?? 0,
          hasP: Boolean(p),
        };
      });
      lastState = state;
      const rCount = state.r1 + state.r2 + state.r3;
      const key = `${rCount},${state.tris},${state.pChunks},${state.pBatches},${state.pUp},${state.stUp},${state.inFlight}`;
      if (key === lastKey) stableTicks++;
      else {
        lastKey = key;
        stableTicks = 0;
      }
      const ready =
        state.hasSt &&
        rCount > 0 &&
        state.tris >= 8000 &&
        !state.queued &&
        !state.inFlight &&
        !state.stUp &&
        (!state.hasP || (!state.pUp && state.pPend === 0 && state.pChunks >= rCount));
      if (ready && stableTicks >= 3) {
        status = "settled";
        break;
      }
      if (state.hasSt && rCount > 0 && state.tris >= 10000 && stableTicks >= 12) {
        status = "stable_fallback";
        break;
      }
    }

    if (F4) {
      await page.keyboard.press("F4");
      await waitFrames(page, 3);
    }

    for (let ti = 0; ti < neededTods.length; ti++) {
      const tod = neededTods[ti];
      const name = `${cam.id}_${tod.key}`;
      const pngPath = `${OUT}/${name}.png`;
      const metaPath = `${OUT}/${name}.json`;

      if (ti > 0) {
        await page.evaluate((h) => window.__jwSky?.setTime?.(h), Number(tod.t));
        await waitFrames(page, 3);
      } else {
        await waitFrames(page, 2);
      }

      // Pause rAF so screenshot returns in < 0.5s!
      await page.evaluate(() => { window.__PAUSE_RAF = true; });
      await page.waitForTimeout(80);
      await page.screenshot({ path: pngPath, timeout: 90000, animations: "disabled" });
      await page.evaluate(() => { window.__RESUME_RAF?.(); });

      const dt = ((Date.now() - t0) / 1000).toFixed(1);
      const todParams = new URLSearchParams(params);
      todParams.set("t", tod.t);
      writeFileSync(
        metaPath,
        JSON.stringify({
          name,
          id: cam.id,
          zone: cam.zone,
          chunk: cam.chunk,
          group: cam.group,
          tod: tod.key,
          t: tod.t,
          pos: cam.pos,
          eyeH: cam.alt,
          absAlt,
          groundY: Number(groundY.toFixed(2)),
          heading: cam.heading,
          pitch: cam.pitch,
          desc: cam.desc,
          url: `/?${todParams.toString()}`,
          status,
          elapsedS: Number(dt),
          triangles: lastState?.tris ?? 0,
          drawCalls: lastState?.draws ?? 0,
          placements: lastState?.pPlacements ?? 0,
          batches: lastState?.pBatches ?? 0,
          errors: errors.slice(0, 5),
        }, null, 2),
      );
      done++;
      console.log(
        `[${done}/${totalFrames}] ${status} ${name} (${dt}s, alt=${absAlt}, tris=${lastState?.tris ?? 0}, batches=${lastState?.pBatches ?? 0}, errs=${errors.length})`,
      );
    }
  } catch (e) {
    failed += neededTods.length;
    console.error(`[FAIL] ${cam.id}: ${e.message}`);
  } finally {
    await ctx.close().catch(() => {});
    await browser.close().catch(() => {});
  }
}

console.log(`[capture_w8] DONE: ${done} captured, ${failed} failed.`);
if (failed > 0) process.exitCode = 1;
