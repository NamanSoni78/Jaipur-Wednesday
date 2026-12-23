#!/usr/bin/env node
// Private P6W7 N03 visual & performance capture harness.
// Preserves the exact v023 capture.mjs contract (1280x800, PR=1, RD=800, fixed seed 0x4a575022,
// rAF pause during CDP screenshot, zero pageerror tolerance, identical telemetry schema)
// while reusing one WebGL context per preset (teleport + stream-settle) for fast Mesa llvmpipe capture.
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { homedir } from "node:os";
import { join } from "node:path";

const require = createRequire(import.meta.url);
let playwright;
for (const candidate of [
  "playwright",
  "playwright-core",
  join(homedir(), ".local/pw/node_modules/playwright-core"),
]) {
  try {
    playwright = require(candidate);
    break;
  } catch {
    // try next
  }
}
if (!playwright) {
  throw new Error("Neither playwright nor playwright-core could be resolved.");
}
const { chromium } = playwright;

const env = process.env;
const BASE = env.BASE || "http://127.0.0.1:3163";
const MODE = env.MODE || "n03_candidate";
const SUITE = env.SUITE || "main"; // main | tryA | orbit | traverse | perf | reload
const OUT = env.OUT || `/dev/shm/cap-n03/${MODE}/${SUITE}`;
const WIDTH = 1280;
const HEIGHT = 800;
const FORCE = env.FORCE === "1";
const WAIT_S = Number(env.WAIT || 420);
const RD = 800;
const TICKS = Math.max(1, Number(env.TICKS || 1));
const EXEC_PATH =
  env.CHROMIUM_PATH ||
  (existsSync("/tmp/pw-browsers/chromium-1260/chrome-linux64/chrome")
    ? "/tmp/pw-browsers/chromium-1260/chrome-linux64/chrome"
    : existsSync("/usr/bin/chromium")
      ? "/usr/bin/chromium"
      : undefined);

const SLOTS = {
  day: 11.2,
  golden: 17.35,
  night: 22.5,
};

function lookAtPose(cx, cy, cz, tx, ty, tz) {
  const dx = tx - cx;
  const dz = tz - cz;
  const dy = ty - cy;
  const horiz = Math.hypot(dx, dz) || 1e-6;
  const heading = ((Math.atan2(dx, -dz) * 180) / Math.PI + 360) % 360;
  const pitch = (Math.atan2(dy, horiz) * 180) / Math.PI;
  return {
    x: +cx.toFixed(2),
    y: +cy.toFixed(2),
    z: +cz.toFixed(2),
    heading: +heading.toFixed(1),
    pitch: +pitch.toFixed(1),
  };
}

function offsetFromTarget(tx, gy, tz, rotDeg, dist, eyeH, targetH = 2.0, sideOffset = 0) {
  const r = (rotDeg * Math.PI) / 180;
  const nx = Math.sin(r);
  const nz = Math.cos(r);
  const rx = Math.cos(r);
  const rz = -Math.sin(r);
  const cx = tx + nx * dist + rx * sideOffset;
  const cz = tz + nz * dist + rz * sideOffset;
  return lookAtPose(cx, gy + eyeH, cz, tx, gy + targetH, tz);
}

// Target definitions grounded directly from 400-chunk audit + hf.heightAt
const TARGETS = {
  z07_arcade: {
    front: offsetFromTarget(1148.8, 41.6, -2450.1, 72.2, 11.0, 2.2, 2.6, 1.5),
  },
  z08_wicket: {
    front: offsetFromTarget(2083.8, 29.1, -2108.1, 23.1, 9.5, 2.0, 2.2, 0.8),
  },
  z08_narrow: {
    front: offsetFromTarget(2093.0, 29.1, -2120.5, 211.8, 9.0, 2.0, 2.2, 0.5),
  },
  z08_shutter: {
    front: offsetFromTarget(1622.5, 27.0, -2418.6, 92.7, 11.5, 2.4, 3.0, 1.2),
  },
  z15_lcorner: {
    front: offsetFromTarget(179.6, 54.3, 304.0, 108.0, 15.0, 6.5, 3.2, 0.0),
  },
  z15_3bay: {
    front: offsetFromTarget(134.7, 60.4, 347.1, 324.0, 13.5, 4.5, 2.8, 2.0),
  },
  z23_palace_gate: {
    front: offsetFromTarget(729.4, 55.1, 2419.4, 269.5, 11.0, 2.2, 2.2, 0.0),
  },
  z23_wood_gate: {
    front: offsetFromTarget(422.7, 54.1, 2529.1, 274.0, 10.5, 2.2, 2.4, 0.5),
  },
  z03_parapet: {
    front: offsetFromTarget(324.2, 241.3, -3221.8, 174.0, 11.5, 2.4, 2.4, 1.5),
  },
  ctrl_ward15_row: {
    front: { x: 156, y: 60.34, z: 284, heading: 262, pitch: -3 },
  },
  ctrl_ramganj_market: {
    front: { x: 2228, y: 64.97, z: 1494, heading: 0, pitch: -8 },
  },
};

function makeShot(location, shotId, preset, slot, pose) {
  return {
    name: `${location}__${shotId}__${preset}__${slot}`,
    location,
    shot: shotId,
    preset,
    slot,
    t: SLOTS[slot],
    ...pose,
  };
}

function buildJobs(suite) {
  const jobs = [];
  const addGroup = (location, preset, shots) => {
    jobs.push({ location, preset, anchor: shots[0], shots });
  };

  if (suite === "main") {
    // One WebGL context for ALL high shots, one for ALL potato shots!
    addGroup("main_high", "high", [
      makeShot("z07_arcade", "front", "high", "day", TARGETS.z07_arcade.front),
      makeShot("z07_arcade", "front", "high", "golden", TARGETS.z07_arcade.front),
      makeShot("z08_wicket", "front", "high", "day", TARGETS.z08_wicket.front),
      makeShot("z08_wicket", "front", "high", "night", TARGETS.z08_wicket.front),
      makeShot("z08_narrow", "front", "high", "day", TARGETS.z08_narrow.front),
      makeShot("z08_shutter", "front", "high", "day", TARGETS.z08_shutter.front),
      makeShot("z08_shutter", "front", "high", "golden", TARGETS.z08_shutter.front),
      makeShot("z15_lcorner", "front", "high", "day", TARGETS.z15_lcorner.front),
      makeShot("z15_lcorner", "front", "high", "night", TARGETS.z15_lcorner.front),
      makeShot("z15_3bay", "front", "high", "day", TARGETS.z15_3bay.front),
      makeShot("ctrl_ward15_row", "front", "high", "day", TARGETS.ctrl_ward15_row.front),
      makeShot("z23_palace_gate", "front", "high", "day", TARGETS.z23_palace_gate.front),
      makeShot("z23_palace_gate", "front", "high", "golden", TARGETS.z23_palace_gate.front),
      makeShot("z23_wood_gate", "front", "high", "day", TARGETS.z23_wood_gate.front),
      makeShot("ctrl_ramganj_market", "front", "high", "day", TARGETS.ctrl_ramganj_market.front),
    ]);
    addGroup("main_potato", "potato", [
      makeShot("z07_arcade", "front", "potato", "day", TARGETS.z07_arcade.front),
      makeShot("z08_wicket", "front", "potato", "day", TARGETS.z08_wicket.front),
      makeShot("z08_narrow", "front", "potato", "day", TARGETS.z08_narrow.front),
      makeShot("z15_lcorner", "front", "potato", "day", TARGETS.z15_lcorner.front),
      makeShot("ctrl_ward15_row", "front", "potato", "day", TARGETS.ctrl_ward15_row.front),
      makeShot("z23_palace_gate", "front", "potato", "day", TARGETS.z23_palace_gate.front),
      makeShot("ctrl_ramganj_market", "front", "potato", "day", TARGETS.ctrl_ramganj_market.front),
    ]);
  } else if (suite === "tryA") {
    addGroup("tryA_high", "high", [
      makeShot("z08_narrow", "front", "high", "day", TARGETS.z08_narrow.front),
      makeShot("z08_wicket", "front", "high", "day", TARGETS.z08_wicket.front),
      makeShot("z15_lcorner", "front", "high", "day", TARGETS.z15_lcorner.front),
      makeShot("z23_palace_gate", "front", "high", "day", TARGETS.z23_palace_gate.front),
    ]);
  } else if (suite === "orbit") {
    const makeOrbit = (loc, tx, gy, tz, baseRot, dist) => [
      makeShot(loc, "orb_front", "high", "day", offsetFromTarget(tx, gy, tz, baseRot, dist, 2.2, 2.2)),
      makeShot(loc, "orb_obliqL", "high", "day", offsetFromTarget(tx, gy, tz, baseRot - 45, dist, 3.0, 2.2)),
      makeShot(loc, "orb_obliqR", "high", "day", offsetFromTarget(tx, gy, tz, baseRot + 45, dist, 3.0, 2.2)),
      makeShot(loc, "orb_rear", "high", "day", offsetFromTarget(tx, gy, tz, baseRot + 180, dist + 2, 3.5, 2.2)),
      makeShot(loc, "orb_over", "high", "day", offsetFromTarget(tx, gy, tz, baseRot + 25, dist * 0.9, 14.0, 2.0)),
    ];
    addGroup("orbit_all", "high", [
      ...makeOrbit("z08_wicket", 2083.3, 29.1, -2109.2, 23.1, 10.0),
      ...makeOrbit("z08_shutter", 1621.2, 27.0, -2418.5, 92.7, 11.5),
      ...makeOrbit("z15_lcorner", 179.6, 54.3, 304.0, 108.0, 13.5),
    ]);
  } else if (suite === "traverse") {
    const fwd = [];
    const rev = [];
    for (let i = 0; i < 5; i++) {
      const t = i / 4;
      const x = 145 + t * 50;
      const z = 290 + t * 20;
      fwd.push(makeShot("trav_w15", `fwd_${i}`, "potato", "day", lookAtPose(x, 60.5, z, x + 20, 58.0, z + 8)));
      rev.push(makeShot("trav_w15", `rev_${i}`, "potato", "day", lookAtPose(x, 60.5, z, x - 20, 58.0, z - 8)));
    }
    rev.reverse();
    addGroup("traverse_w15", "potato", [...fwd, ...rev]);
  } else if (suite === "round2") {
    addGroup("round2_high", "high", [
      makeShot("z08_wicket", "front", "high", "day", TARGETS.z08_wicket.front),
      makeShot("z08_wicket", "front", "high", "night", TARGETS.z08_wicket.front),
      makeShot("z03_parapet", "front", "high", "day", TARGETS.z03_parapet.front),
      makeShot("z07_arcade", "front", "high", "day", TARGETS.z07_arcade.front),
      makeShot("z15_lcorner", "front", "high", "day", TARGETS.z15_lcorner.front),
      makeShot("z23_palace_gate", "front", "high", "day", TARGETS.z23_palace_gate.front),
      makeShot("ctrl_ward15_row", "front", "high", "day", TARGETS.ctrl_ward15_row.front),
    ]);
  } else if (suite === "round2_base_extra") {
    addGroup("round2_base_extra", "high", [
      makeShot("z03_parapet", "front", "high", "day", TARGETS.z03_parapet.front),
    ]);
  } else if (suite === "perf") {
    const presets = env.PRESET_ONLY ? [env.PRESET_ONLY] : ["high", "potato"];
    for (const preset of presets) {
      const shots = [];
      for (let r = 1; r <= 5; r++) shots.push(makeShot("perf_z15_lcorner", `run${r}`, preset, "day", TARGETS.z15_lcorner.front));
      for (let r = 1; r <= 5; r++) shots.push(makeShot("perf_ctrl_ward15", `run${r}`, preset, "day", TARGETS.ctrl_ward15_row.front));
      for (let r = 1; r <= 5; r++) shots.push(makeShot("perf_z08_shutter", `run${r}`, preset, "day", TARGETS.z08_shutter.front));
      addGroup(`perf_${preset}`, preset, shots);
    }
  } else {
    throw new Error(`Unknown SUITE=${suite}`);
  }
  return jobs;
}

const launchArgs = [
  "--enable-precise-memory-info",
  "--disable-background-timer-throttling",
  "--enable-webgl",
  "--ignore-gpu-blocklist",
  "--no-sandbox",
  "--disable-dev-shm-usage",
];
if (env.MESA) launchArgs.push("--use-gl=angle", "--use-angle=gl", "--disable-software-rasterizer");
else if (!env.GPU) {
  launchArgs.push("--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader");
}

mkdirSync(OUT, { recursive: true });
const allJobs = buildJobs(SUITE);
const jobs = allJobs.filter((j) => {
  if (env.PRESET && j.preset !== env.PRESET) return false;
  if (env.GROUP && !new RegExp(env.GROUP).test(j.location)) return false;
  return true;
});
const totalShots = jobs.reduce((a, j) => a + j.shots.length, 0);
console.log(`[n03-capture] mode=${MODE} suite=${SUITE} base=${BASE} groups=${jobs.length} shots=${totalShots} ticks=${TICKS} out=${OUT}`);

async function waitSettled(page) {
  await page.evaluate(() => window.__qaResume && window.__qaResume());
  const deadline = Date.now() + WAIT_S * 1000;
  let stableTicks = 0;
  let lastSig = "";
  while (Date.now() < deadline) {
    await page.waitForTimeout(500);
    const st = await page.evaluate(() => {
      const s = window.__ENGINE_STATS;
      const p = window.__PART2_STATS;
      const title = document.querySelector(".jw-loading, .jw-title");
      return { s, p, loading: Boolean(title && getComputedStyle(title).display !== "none") };
    });
    if (!st.s || st.loading) continue;
    const chunks = st.s.chunksR1 + st.s.chunksR2 + st.s.chunksR3;
    const sig = `${chunks},${st.s.triangles},${st.p?.activeBatchedMeshes ?? 0},${st.p?.uploadQueueDepth ?? 0},${st.s.uploadQueueDepth}`;
    if (
      st.s.triangles > 8000 &&
      !st.s.queued &&
      !st.s.inFlight &&
      !st.s.uploadQueueDepth &&
      !(st.p?.uploadQueueDepth ?? 0) &&
      !(st.p?.pendingBuilds ?? 0)
    ) {
      if (sig === lastSig) stableTicks++;
      else stableTicks = 0;
      lastSig = sig;
      if (stableTicks >= 1) {
        await page.evaluate(() => window.__qaPause && window.__qaPause());
        return;
      }
    } else {
      lastSig = sig;
      stableTicks = 0;
    }
  }
  throw Error("Streaming timeout " + lastSig);
}

async function tick(page, n = 1) {
  await page.evaluate(
    (count) =>
      new Promise((resolve) => {
        if (window.__qaResume) window.__qaResume();
        let left = count;
        function step() {
          if (--left <= 0) {
            window.__qaPause();
            const canvas = document.querySelector(".jw-root canvas");
            const gl = canvas.getContext("webgl2");
            gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
            resolve();
          } else window.__qaOrigRAF(step);
        }
        window.__qaOrigRAF(step);
      }),
    n,
  );
}

function pngDimensions(buf) {
  if (
    buf.length < 24 ||
    buf.subarray(0, 8).toString("hex") !== "89504e470d0a1a0a" ||
    buf.toString("ascii", 12, 16) !== "IHDR"
  )
    return [0, 0];
  return [buf.readUInt32BE(16), buf.readUInt32BE(20)];
}

async function analyzeBuffer(page, pngBase64) {
  return page.evaluate(async (b64) => {
    const img = new Image();
    img.src = "data:image/png;base64," + b64;
    await img.decode();
    const c = document.createElement("canvas");
    c.width = 160;
    c.height = 100;
    const ctx = c.getContext("2d");
    ctx.drawImage(img, 0, 0, 160, 100);
    const d = ctx.getImageData(0, 0, 160, 100).data;
    const lumas = [];
    let dark = 0, bright = 0, sumR = 0, sumG = 0, sumB = 0;
    const n = d.length / 4;
    for (let i = 0; i < d.length; i += 4) {
      const r = d[i], g = d[i + 1], b = d[i + 2];
      sumR += r; sumG += g; sumB += b;
      const l = 0.2126 * r + 0.7152 * g + 0.722 * b;
      lumas.push(l);
      if (l < 14) dark++;
      if (l > 240) bright++;
    }
    lumas.sort((a, b) => a - b);
    const pct = (p) => Math.round(lumas[Math.min(lumas.length - 1, Math.floor(lumas.length * p))] * 10) / 10;
    return {
      l10: pct(0.1),
      l50: pct(0.5),
      l90: pct(0.9),
      darkPct: Math.round((dark / n) * 1000) / 10,
      brightPct: Math.round((bright / n) * 1000) / 10,
      meanRgb: [Math.round(sumR / n), Math.round(sumG / n), Math.round(sumB / n)],
      warmthRG: Math.round(((sumR - sumB) / n) * 10) / 10,
    };
  }, pngBase64);
}

let captured = 0;
let skipped = 0;
let errorsTotal = 0;
const summaryRows = [];

async function runJob(job) {
  const pending = FORCE
    ? job.shots
    : job.shots.filter(
        (s) => !existsSync(join(OUT, s.name + ".png")) || !existsSync(join(OUT, s.name + ".json")),
      );
  if (!pending.length) {
    skipped += job.shots.length;
    return;
  }

  const browser = await chromium.launch({
    headless: !env.MESA,
    executablePath: EXEC_PATH,
    args: launchArgs,
  });
  const ctx = await browser.newContext({ viewport: { width: WIDTH, height: HEIGHT }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  const cdp = await ctx.newCDPSession(page);
  const pageErrors = [];
  page.on("pageerror", (e) => pageErrors.push("pageerror: " + String(e).slice(0, 500)));
  page.on("console", (m) => {
    if (m.type() === "error") pageErrors.push("console.error: " + m.text().slice(0, 500));
  });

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
        if (window.__qaPaused) {
          window.__qaQueued.push(cb);
          return 0;
        }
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
      auto: "1",
      pos: `${a.x},${a.z}`,
      alt: String(a.y),
      heading: String(a.heading),
      pitch: String(a.pitch),
      tier: job.preset,
      t: String(a.t),
      pr: "1",
      rd: String(RD),
      doy: "46",
      lunar: "0.41",
    });
    console.log(`[group] ${job.location} (${job.preset}) -> ${pending.length} shots`);
    await page.goto(`${BASE}/?${qs.toString()}`, { waitUntil: "domcontentloaded", timeout: 90000 });
    await page.addStyleTag({
      content: ".jw-root>:not(canvas),nextjs-portal{visibility:hidden!important}",
    });
    await waitSettled(page);

    let lastSlot = a.slot;
    let lastPos = [a.x, a.z];
    for (const shot of pending) {
      const slotChanged = shot.slot !== lastSlot;
      const movedFar = Math.hypot(shot.x - lastPos[0], shot.z - lastPos[1]) > 80;
      await page.evaluate(
        ({ x, y, z, heading, pitch, t, slotChanged }) => {
          const sky = window.__jwSky;
          if (!sky) throw Error("Missing sky");
          sky.setLifeTime?.(12);
          if (slotChanged) {
            sky.setTime(t);
            if (typeof sky.refreshEnv === "function") sky.refreshEnv();
          }
          sky.setCameraPos(x, y, z, heading, pitch);
        },
        { ...shot, slotChanged },
      );
      if (slotChanged) {
        const hasInstantEnv = await page.evaluate(() => typeof window.__jwSky?.refreshEnv === "function");
        if (!hasInstantEnv) await page.waitForTimeout(2200);
        lastSlot = shot.slot;
      }
      if (movedFar) {
        // Give streaming engine a couple frames to enqueue new chunks, then settle
        await tick(page, 2);
        await waitSettled(page);
      }
      lastPos = [shot.x, shot.z];

      if (env.BENCH) await tick(page, 2);
      const t0 = Date.now();
      await tick(page, TICKS);
      const renderMs = Math.round((Date.now() - t0) / TICKS);

      await page.evaluate(() => window.__qaPause && window.__qaPause());
      const cdpRes = await cdp.send("Page.captureScreenshot", { format: "png" });
      const png = Buffer.from(cdpRes.data, "base64");
      const [w, h] = pngDimensions(png);
      if (w !== WIDTH || h !== HEIGHT) {
        throw new Error(`Resolution violation on ${shot.name}: got ${w}x${h}, expected ${WIDTH}x${HEIGHT}`);
      }
      const sha256 = createHash("sha256").update(png).digest("hex");
      const metrics = await analyzeBuffer(page, png.toString("base64"));
      const tele = await page.evaluate(() => ({
        stats: window.__ENGINE_STATS ?? null,
        sky: window.__jwSky?.getState?.() ?? null,
        part2: window.__PART2_STATS ?? window.__PART2_DEBUG ?? null,
      }));
      if (pageErrors.length) throw Error(pageErrors.join("\n"));
      if (tele.stats.renderScale !== 1) throw Error("Dynamic resolution");

      writeFileSync(join(OUT, shot.name + ".png"), png);
      const meta = {
        ...shot,
        rd: RD,
        pr: 1,
        phase: MODE,
        suite: SUITE,
        size: [w, h],
        sha256,
        metrics,
        renderMsPerFrame: renderMs,
        ticks: TICKS,
        drawCalls: tele.stats?.drawCalls ?? null,
        triangles: tele.stats?.triangles ?? null,
        fps: tele.stats?.fps ?? null,
        pageErrors: pageErrors.length,
        ts: new Date().toISOString(),
      };
      writeFileSync(join(OUT, shot.name + ".json"), JSON.stringify(meta, null, 2));
      summaryRows.push(meta);
      captured++;
      console.log(
        `  [${captured}/${totalShots}] ${shot.name} ${w}x${h} L50=${metrics.l50} draws=${meta.drawCalls} tris=${meta.triangles} ${renderMs}ms/f err=${pageErrors.length}`,
      );
    }
    if (pageErrors.length) errorsTotal += pageErrors.length;
  } finally {
    await browser.close();
  }
}

for (const job of jobs) {
  for (let attempt = 1; attempt <= 3; attempt++) {
    try {
      await runJob(job);
      break;
    } catch (err) {
      console.warn(`  [retry ${attempt}/3] ${job.location} (${job.preset}): ${String(err).slice(0, 140)}`);
      if (attempt === 3) throw err;
      await new Promise((r) => setTimeout(r, 2500));
    }
  }
}

writeFileSync(
  join(OUT, "_summary.json"),
  JSON.stringify({ mode: MODE, suite: SUITE, captured, skipped, errorsTotal, rows: summaryRows }, null, 2),
);
console.log(`[n03-capture] DONE captured=${captured} skipped=${skipped} errors=${errorsTotal}`);
process.exit(errorsTotal > 0 ? 1 : 0);
