#!/usr/bin/env node
// Private N02 capture harness for hillside orbits, holdouts, controls, traverse, and warm perf benching.
// Mirrors tools/qa/v023/capture.mjs (1280x800, PR=1, RD=800, fixed seed 0x4a575022, doy=46, lunar=0.41).
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { homedir } from "node:os";
import { join } from "node:path";
import { elev, SLOTS } from "../../v022/poses.mjs";

const require = createRequire(import.meta.url);
let playwright;
for (const c of ["playwright", "playwright-core", join(homedir(), ".local/pw/node_modules/playwright-core")]) {
  try { playwright = require(c); break; } catch {}
}
if (!playwright) throw new Error("playwright-core not found");
const { chromium } = playwright;

const env = process.env;
const BASE = env.BASE || `http://127.0.0.2:${env.PORT || 3256}`;
const OUT = env.OUT || "/dev/shm/n02-caps/run";
const GROUP_FILTER = env.GROUP || ".";
const SHOT_FILTER = env.SHOT || ".";
const PRESET = env.PRESET || "high";
const SLOT_FILTER = env.SLOT || "day";
const BENCH = env.BENCH === "1";
const REPEATS = Math.max(1, Number(env.REPEATS || 1));
const FORCE = env.FORCE === "1";
const WAIT_S = Number(env.WAIT || 180);
const WIDTH = 1280;
const HEIGHT = 800;
const RD = 800;
const EXEC_PATH = env.CHROMIUM_PATH || (existsSync("/usr/bin/chromium") ? "/usr/bin/chromium" : undefined);

const launchArgs = [
  "--enable-precise-memory-info",
  "--disable-background-timer-throttling",
  "--enable-webgl",
  "--ignore-gpu-blocklist",
  "--no-sandbox",
  "--disable-dev-shm-usage",
  "--use-gl=angle",
  "--use-angle=swiftshader",
  "--enable-unsafe-swiftshader",
];

function lookAt(cx, cy, cz, tx, ty, tz) {
  const dx = tx - cx;
  const dy = ty - cy;
  const dz = tz - cz;
  const heading = +(((Math.atan2(dx, -dz) * 180) / Math.PI + 360) % 360).toFixed(1);
  const pitch = +((Math.atan2(dy, Math.hypot(dx, dz)) * 180) / Math.PI).toFixed(1);
  return { x: +cx.toFixed(2), y: +cy.toFixed(2), z: +cz.toFixed(2), heading, pitch };
}

function fromDem(x, z, h, heading, pitch) {
  return { x, y: +(elev(x, z) + h).toFixed(2), z, heading, pitch };
}

// Locked N02 camera groups across 3+ affected settings, 2 holdouts, 2 controls, and boundary traverse
export const GROUPS = {
  hillside_corridor: {
    location: "hillside",
    poses: {
      terraces: fromDem(276, 91, 25, 326, -48),
      saddle: fromDem(270, 53, 24, 318, -48),
    },
  },
  hillside_orbits: {
    location: "hillside",
    poses: {
      // z15/c10_10 id=185 (newly recovered 3-storey hillside house): downhill, uphill door, overhead
      h185_downhill: lookAt(258.5, elev(258.5, 62.5) + 4.5, 62.5, 273.2, 83.0, 59.4),
      h185_uphill: lookAt(282.5, elev(282.5, 58.5) + 1.8, 58.5, 277.1, 84.8, 59.0),
      h185_overhead: lookAt(268.0, elev(268.0, 66.0) + 24.0, 66.0, 273.2, 86.0, 59.4),
      // z15/c10_10 id=194 (door repaired from -0.614m buried -> -0.015m)
      h194_door: lookAt(281.5, elev(281.5, 44.2) + 1.65, 44.2, 278.8, 90.6, 39.7),
      // z15/c10_10 id=196 (4-lot regression house, door repaired from -0.167m -> -0.015m)
      h196_door: lookAt(261.2, elev(261.2, 79.2) + 1.65, 79.2, 266.6, 74.0, 77.8),
    },
  },
  holdout_c11_9: {
    location: "brass_lane",
    poses: {
      kits: fromDem(554, -107, 24, 310, -51),
      // Holdout 1: z15/c11_9 id=474 (door repaired from -0.536m buried -> -0.015m)
      h474_door: lookAt(703.8, elev(703.8, -301.8) + 1.65, -301.8, 702.6, 61.9, -307.2),
      h474_overhead: lookAt(706.5, elev(706.5, -299.0) + 18.0, -299.0, 701.9, 64.5, -309.3),
    },
  },
  holdout_c10_9: {
    location: "holdout_c10_9",
    poses: {
      // Holdout 2: z15/c10_9 id=124 (steep slope shell, door repaired from -0.511m -> -0.015m)
      h124_door: lookAt(342.2, elev(342.2, -333.8) + 1.65, -333.8, 336.9, 82.5, -331.6),
      h124_downhill: lookAt(325.0, elev(325.0, -327.0) + 4.0, -327.0, 334.6, 84.5, -331.2),
      h124_overhead: lookAt(340.0, elev(340.0, -323.0) + 18.0, -323.0, 334.6, 86.0, -331.2),
    },
  },
  control_ramganj: {
    location: "ramganj",
    poses: {
      shop_ne: fromDem(2243, 1442.2, 1.6, 45, -18),
    },
  },
  control_nahargarh: {
    location: "nahargarh",
    poses: {
      palace_landing: fromDem(-346, 554, 7, 52, -6),
    },
  },
  traverse_boundary: {
    location: "hillside_traverse",
    poses: {
      fwd_01: fromDem(275, 55, 5.5, 0, -18),
      fwd_02: fromDem(275, 30, 5.5, 0, -18),
      fwd_03: fromDem(275, 5, 5.5, 0, -18),
      fwd_04: fromDem(275, -20, 5.5, 0, -18),
      fwd_05: fromDem(275, -45, 5.5, 0, -18),
      rev_01: fromDem(275, -45, 5.5, 180, -18),
      rev_02: fromDem(275, -20, 5.5, 180, -18),
      rev_03: fromDem(275, 5, 5.5, 180, -18),
      rev_04: fromDem(275, 30, 5.5, 180, -18),
      rev_05: fromDem(275, 55, 5.5, 180, -18),
    },
  },
};

function tick(page, n = 1) {
  return page.evaluate(
    (count) =>
      new Promise((resolve) => {
        window.__qaResume?.();
        let left = count;
        const step = () => {
          if (--left <= 0) return resolve();
          window.__qaOrigRAF(step);
        };
        window.__qaOrigRAF(step);
      }),
    n,
  );
}

function pngDimensions(buf) {
  if (buf.length < 24 || buf.subarray(0, 8).toString("hex") !== "89504e470d0a1a0a") return [0, 0];
  return [buf.readUInt32BE(16), buf.readUInt32BE(20)];
}

mkdirSync(OUT, { recursive: true });

const groupRe = new RegExp(GROUP_FILTER);
const shotRe = new RegExp(SHOT_FILTER);
const slotRe = new RegExp(SLOT_FILTER);

const selected = [];
for (const [gName, g] of Object.entries(GROUPS)) {
  if (!groupRe.test(gName)) continue;
  const shots = [];
  for (const slot of ["day", "golden", "night"]) {
    if (!slotRe.test(slot)) continue;
    for (const [poseName, cam] of Object.entries(g.poses)) {
      if (!shotRe.test(poseName)) continue;
      shots.push({
        group: gName,
        location: g.location,
        pose: poseName,
        preset: PRESET,
        slot,
        t: SLOTS[slot],
        ...cam,
        name: [g.location, poseName, PRESET, slot].join("__"),
      });
    }
  }
  if (shots.length) selected.push({ gName, location: g.location, preset: PRESET, shots });
}
if (!selected.length) throw new Error("No matching N02 poses");

console.log(`[n02-capture] base=${BASE} groups=${selected.length} preset=${PRESET} bench=${BENCH} repeats=${REPEATS} out=${OUT}`);

for (const job of selected) {
  const pending = FORCE
    ? job.shots
    : job.shots.filter((s) => !existsSync(join(OUT, s.name + ".png")) || !existsSync(join(OUT, s.name + ".json")));
  if (!pending.length) {
    console.log(`[skip] ${job.gName} (${job.shots.length} shots already exist)`);
    continue;
  }

  const browser = await chromium.launch({ headless: true, executablePath: EXEC_PATH, args: launchArgs });
  const ctx = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  const cdp = await ctx.newCDPSession(page);
  const pageErrors = [];
  page.on("pageerror", (e) => pageErrors.push("pageerror: " + String(e).slice(0, 500)));
  page.on("console", (m) => { if (m.type() === "error") pageErrors.push("console.error: " + m.text().slice(0, 500)); });

  try {
    await page.addInitScript(() => {
      let seed = 0x4a575022;
      Math.random = () => {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        return seed / 4294967296;
      };
      const origRAF = window.requestAnimationFrame.bind(window);
      window.__qaOrigRAF = origRAF;
      window.__qaPaused = false;
      window.__qaQueued = [];
      window.requestAnimationFrame = (cb) => {
        if (window.__qaPaused) { window.__qaQueued.push(cb); return 0; }
        return origRAF(cb);
      };
      window.__qaPause = () => { window.__qaPaused = true; };
      window.__qaResume = () => {
        if (!window.__qaPaused) return;
        window.__qaPaused = false;
        const q = window.__qaQueued.splice(0);
        for (const cb of q) origRAF(cb);
      };
    });

    const a = pending[0];
    const qs = new URLSearchParams({
      auto: "1", pos: `${a.x},${a.z}`, alt: String(a.y),
      heading: String(a.heading), pitch: String(a.pitch),
      tier: job.preset, t: String(a.t), pr: "1", rd: String(RD), doy: "46", lunar: "0.41",
    });
    console.log(`[group] ${job.gName} (${job.preset}) -> ${pending.length} shots`);
    await page.goto(`${BASE}/?${qs.toString()}`, { waitUntil: "domcontentloaded", timeout: 90000 });
    await page.addStyleTag({ content: ".jw-root>:not(canvas),nextjs-portal{visibility:hidden!important}" });

    const deadline = Date.now() + WAIT_S * 1000;
    let settled = false, stableTicks = 0, lastSig = "";
    while (Date.now() < deadline) {
      await page.waitForTimeout(500);
      const st = await page.evaluate(() => {
        const s = window.__ENGINE_STATS, p = window.__PART2_STATS;
        const title = document.querySelector(".jw-loading, .jw-title");
        return { s, p, loading: Boolean(title && getComputedStyle(title).display !== "none") };
      });
      if (!st.s || st.loading) continue;
      const chunks = st.s.chunksR1 + st.s.chunksR2 + st.s.chunksR3;
      const sig = `${chunks},${st.s.triangles},${st.p?.activeBatchedMeshes ?? 0},${st.p?.uploadQueueDepth ?? 0},${st.s.uploadQueueDepth}`;
      if (st.s.triangles > 8000 && !st.s.queued && !st.s.inFlight && !st.s.uploadQueueDepth && !(st.p?.uploadQueueDepth ?? 0) && !(st.p?.pendingBuilds ?? 0)) {
        if (sig === lastSig) stableTicks++; else stableTicks = 0;
        lastSig = sig;
        if (stableTicks >= 1) { await page.evaluate(() => window.__qaPause()); settled = true; break; }
      } else { lastSig = sig; stableTicks = 0; }
    }
    if (!settled) throw Error("Streaming timeout " + lastSig);

    let lastSlot = null;
    for (let idx = 0; idx < pending.length; idx++) {
      const shot = pending[idx];
      const slotChanged = shot.slot !== lastSlot;
      await page.evaluate(({ x, y, z, heading, pitch, t, slotChanged }) => {
        const sky = window.__jwSky;
        if (!sky) throw Error("Missing sky");
        sky.setLifeTime?.(12);
        if (slotChanged) { sky.setTime(t); sky.refreshEnv?.(); }
        sky.setCameraPos(x, y, z, heading, pitch);
      }, { ...shot, slotChanged });
      if (slotChanged) lastSlot = shot.slot;

      // If camera jumped far (>40m), wait briefly for chunks to settle
      if (idx > 0 && Math.hypot(shot.x - pending[idx - 1].x, shot.z - pending[idx - 1].z) > 40) {
        await tick(page, 2);
        const dl = Date.now() + 60000;
        while (Date.now() < dl) {
          await page.waitForTimeout(300);
          const st = await page.evaluate(() => ({ s: window.__ENGINE_STATS, p: window.__PART2_STATS }));
          if (!st.s?.queued && !st.s?.inFlight && !st.s?.uploadQueueDepth && !(st.p?.pendingBuilds ?? 0)) break;
        }
      }

      if (BENCH) await tick(page, 2);
      const samples = [];
      for (let r = 0; r < REPEATS; r++) {
        const t0 = Date.now();
        await tick(page, 1);
        samples.push(Date.now() - t0);
      }
      const renderMs = Math.round(samples.reduce((a, b) => a + b, 0) / samples.length);

      await page.evaluate(() => window.__qaPause?.());
      const cdpRes = await cdp.send("Page.captureScreenshot", { format: "png" });
      const png = Buffer.from(cdpRes.data, "base64");
      const [w, h] = pngDimensions(png);
      if (w !== WIDTH || h !== HEIGHT) throw new Error(`Bad size ${w}x${h}`);
      const sha256 = createHash("sha256").update(png).digest("hex");
      const tele = await page.evaluate(() => ({
        stats: window.__ENGINE_STATS ?? null,
        sky: window.__jwSky?.getState?.() ?? null,
      }));
      if (pageErrors.length) throw Error(pageErrors.join("\n"));

      writeFileSync(join(OUT, shot.name + ".png"), png);
      const meta = {
        ...shot,
        rd: RD, pr: 1, size: [w, h], sha256,
        renderMsPerFrame: renderMs,
        renderMsSamples: samples,
        drawCalls: tele.stats?.drawCalls ?? null,
        triangles: tele.stats?.triangles ?? null,
        pageErrors: pageErrors.length,
      };
      writeFileSync(join(OUT, shot.name + ".json"), JSON.stringify(meta, null, 2));
      console.log(`  [${idx + 1}/${pending.length}] ${shot.name} ${w}x${h} draws=${meta.drawCalls} tris=${meta.triangles} ${renderMs}ms/f samples=[${samples.join(",")}] err=0`);
    }
  } finally {
    await browser.close();
  }
}
