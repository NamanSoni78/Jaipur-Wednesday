#!/usr/bin/env node
// Part-6 W6 1280x800 headless capture harness.
// Enforces exact 1280x800 viewport (pr=1), reuses loaded chunks per (location, preset),
// pauses rAF cleanly during page.screenshot() so SwiftShader never starves Playwright,
// and outputs PNG + telemetry JSON.
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { homedir } from "node:os";
import { join } from "node:path";
import { buildGrid } from "./poses.mjs";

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
const BASE = env.BASE || "http://127.0.0.1:3155";
const MODE = env.MODE || "iter14"; // audit | baseline_v0234 | iterN | triads | iron
const OUT = env.OUT || "tools/qa/ledger-v023/frames/" + (env.RUN || MODE);
const WIDTH = 1280;
const HEIGHT = 800;
const FORCE = env.FORCE === "1";
const WAIT_S = Number(env.WAIT || 180);
const RD = 800;
const TICKS = Math.max(1, Number(env.TICKS || 1));
const CONCURRENCY = Math.max(1, Math.min(4, Number(env.CONCURRENCY || 1)));
const EXEC_PATH = env.CHROMIUM_PATH || (existsSync("/usr/bin/chromium") ? "/usr/bin/chromium" : undefined);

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

const jobs = buildGrid({
  mode: MODE,
  locFilter: env.LOC || null,
  presetFilter: env.PRESET || null,
  slotFilter: env.SLOT || null,
  replay: env.REPLAY,
});

const totalShots = jobs.reduce((a, j) => a + j.shots.length, 0);
if (!totalShots) throw Error("No matching poses");
console.log(
  `[v023-capture] mode=${MODE} size=${WIDTH}x${HEIGHT} groups=${jobs.length} shots=${totalShots} ticks=${TICKS} workers=${CONCURRENCY} out=${OUT}`,
);

async function tick(page, n = 2) {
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
    let dark = 0;
    let bright = 0;
    let sumR = 0;
    let sumG = 0;
    let sumB = 0;
    const n = d.length / 4;
    for (let i = 0; i < d.length; i += 4) {
      const r = d[i];
      const g = d[i + 1];
      const b = d[i + 2];
      sumR += r;
      sumG += g;
      sumB += b;
      const l = 0.2126 * r + 0.7152 * g + 0.0722 * b;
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

// Optional visit sequence. All input passes through ordinary controller
// bindings. Stop the walk on the far side of the sliding door.
const kitchenKeys={kitchen:"k", worktop:"t",cupboard:"b",breakfast:"r",rise:"r",
  basin:"u",tap:"c",dry:"c",restore:"bt",passage:"k",latched:"e",reveal:"e",walkKitchen:"",backKitchen:"k"};
async function runJob(job) {
  const planVisit=!!job.homePlan || ["salon","study","bedroom"].includes(job.location);
  const pending = FORCE || planVisit || job.location === "home"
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
    if (env.DRAW_PROFILE) await page.addInitScript(() => {
      // Opt-in diagnostics only. Keep the normal measured path untouched.
      // Three publishes renderers through the same hook as its devtools.
      window.__qaCalls = [];
      window.__THREE_DEVTOOLS__ = new EventTarget();
      window.__THREE_DEVTOOLS__.addEventListener("observe", ({detail:renderer}) => {
        if(!renderer.isWebGLRenderer)return;
        const submit=renderer.renderBufferDirect;
        renderer.renderBufferDirect=function(...args){
          const {render}=this.info;
          const before=render.calls,tri=render.triangles;
          const result=submit.apply(this,args);
          const mesh=args[4];
          if(render.calls>before)window.__qaCalls.push([
            mesh.parent?.name,mesh.name,mesh.userData.layer,mesh.material?.name,
            render.calls-before,render.triangles-tri,mesh.id
          ]);
          return result;
        };
      });
    });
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
      window.__qaPause = () => {
        window.__qaPaused = true;
      };
      window.__qaResume = () => {
        if (!window.__qaPaused) return;
        window.__qaPaused = false;
        const q = window.__qaQueued.splice(0);
        for (const cb of q) origRAF(cb);
      };
    });

    const a = job.anchor;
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
    if (process.env.NO_OCCLUSION) qs.set("occlusion","0");
    console.log(`[group] ${job.location} (${job.preset}) -> ${pending.length} shots`);
    await page.goto(`${BASE}/?${qs.toString()}`, { waitUntil: "domcontentloaded", timeout: 90000 });
    await page.addStyleTag({
      content: ".jw-root>:not(canvas),nextjs-portal{visibility:hidden!important}",
    });

    // Wait for chunks + part2 batches to settle
    const deadline = Date.now() + WAIT_S * 1000;
    let settled = false;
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
      if (env.DEBUG)
        console.log(st.s?.triangles, st.s?.queued, st.p?.pendingBuilds, st.loading, pageErrors.slice(0, 1));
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
          await page.evaluate(() => window.__qaPause());
          settled = true;
          break;
        }
      } else {
        lastSig = sig;
        stableTicks = 0;
      }
    }
    if (!settled) {
      throw Error("Streaming timeout " + lastSig);
    }

    if (env.PROBE_HOMES) console.log("HOUSES",JSON.stringify(await page.evaluate(()=>window.__jwSky.houseProbes())));
    let lastSlot = null;
    for (const shot of pending) {
      const slotChanged = shot.slot !== lastSlot;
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
      if(planVisit){
        if(shot===pending[0]){
          await page.mouse.click(640,400);
          await page.waitForFunction(()=>!!document.pointerLockElement,null,{polling:100,timeout:5000});
        }
        if(env.KITCHEN && Object.hasOwn(kitchenKeys,shot.pose)) {
          for (const key of kitchenKeys[shot.pose])await page.keyboard.press(key);
          if(["cupboard","restore","latched","reveal"].includes(shot.pose))await tick(page,40);
          if(shot.pose==="walkKitchen"){
            await page.keyboard.down("w");
            try {
              for(let i=0;i<18;i++) {
                await tick(page,6);
                if(await page.evaluate(()=>window.__jwSky.getState().house.position[0]>4.02))break;
              }
            } finally { await page.keyboard.up("w"); }
          }
        }
        if(["inside","return"].includes(shot.pose))await page.keyboard.press("g");
        if(["reading","unlit","bedside","bedsideOff"].includes(shot.pose))await page.keyboard.press("t");
        if(["seat","stand"].includes(shot.pose))await page.keyboard.press("r");
        if (["drawn","opened"].includes(shot.pose)) {
          await page.keyboard.press("c");
          await tick(page,30);
        }
      }
      if (job.location === "home") {
        if (shot.pose === "outside") {
          await page.mouse.click(640,400);
          await page.waitForFunction(()=>!!document.pointerLockElement,null,{polling:100,timeout:5000});
        }
        const key = {inside:"g",shut:"b",dark:"l",return:"g",again:"g"}[shot.pose];
        if (key) await page.keyboard.press(key);
        if (shot.pose==="walk") {
          await page.keyboard.press("b");
          await page.keyboard.down("d");
          await tick(page,10);
          await page.keyboard.up("d");
        }
      }
      // Optional paired diagnostic, before the regular steady-frame sample.
      // Reapply the same time to force a complete shadow refresh.
      let refresh;
      if (env.SHADOW_PAIR && job.location !== "home" && !planVisit) {
        // The engine queues its successor before rendering. Sample in
        // the same RAF turn, before another queued frame can overwrite it.
        refresh = await page.evaluate(t => new Promise(resolve => {
          window.__qaResume();
          window.__qaOrigRAF(() => {
            window.__jwSky.setTime(t);
            window.__qaOrigRAF(() => {
              window.__qaPause();
              resolve(window.__jwSky.getState().submission);
            });
          });
        }), shot.t);
        if (!(refresh?.shadowDraws > 0)) throw Error("Expected a day shadow refresh");
      }
      // Bench mode separates the shadow/PMREM refresh from steady frames.
      if (env.BENCH) await tick(page, 2);
      const probeBefore = env.BENCH
        ? await page.evaluate(() => window.__jwSky.getState().planar?.renders)
        : undefined;
      if (env.DRAW_PROFILE) await page.evaluate(() => { window.__qaCalls = []; });
      const t0 = Date.now();
      const nTicks = TICKS;
      await tick(page, nTicks);
      const renderMs = Math.round((Date.now() - t0) / nTicks);

      // Pause rAF cleanly so CDP screenshot completes instantly without SwiftShader starvation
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
      if(env.DRAW_PROFILE)console.log("SUBMISSIONS",shot.name,JSON.stringify(await page.evaluate(()=>window.__qaCalls)));
      if (tele.stats.renderScale !== 1) throw Error("Dynamic resolution");
      const canvas = await page.evaluate(() =>
        Array.from(document.querySelectorAll("canvas")).some((c) => c.width === 1280 && c.height === 800),
      );
      if (!canvas) throw Error("Wrong canvas resolution");

      writeFileSync(join(OUT, shot.name + ".png"), png);
      if(planVisit){
        const h=tele.sky?.house;
        const kitchenShot=!!env.KITCHEN && Object.hasOwn(kitchenKeys,shot.pose);
        const interior=kitchenShot || ["inside","drawn","opened","reading","unlit","seat","bedside","bedsideOff","stand"].includes(shot.pose);
        if(kitchenShot){
          const primary=["passage","latched","reveal","backKitchen"].includes(shot.pose);
          const k=h?.state?.kitchen;
          if(h?.room!==(primary?"primary":"kitchen") || !k) throw Error("Wrong side of the pocket door");
          if(h.slide!==Number(shot.pose!=="latched") ||
            (primary && (!h.views.primaryDrawn || h.views.kitchenDrawn!==!!h.slide)) ||
            (!primary && !h.views.kitchenDrawn))throw Error("Room visibility disagrees with doorway");
          if(k.tap!==(shot.pose==="tap") || k.cabinet!==["cupboard","breakfast","rise","basin","tap","dry"].includes(shot.pose) ||
            h.cabinet!==Number(k.cabinet) || k.work!==["worktop","cupboard","breakfast","rise","basin","tap","dry"].includes(shot.pose))
            throw Error("Kitchen fixture did not settle");
          if(shot.pose==="walkKitchen" && h.position[0]<3.8)throw Error("Did not walk through entrance");
        }
        if (["drawn","opened"].includes(shot.pose) &&
            (h?.state?.curtains!==(shot.pose==="drawn") || h.drape!==Number(h.state.curtains)))
          throw Error("Curtain motion did not settle");
        if(["reading","unlit"].includes(shot.pose) && h?.state?.desk!==(shot.pose==="reading")) throw Error("Desk lamp did not switch");
        if(["bedside","bedsideOff"].includes(shot.pose) && h?.state?.desk!==(shot.pose==="bedside")) throw Error("Bedside lamp did not switch");
        console.log("room",shot.pose,JSON.stringify(h));
        if (job.homeKey && shot.pose!=="frontage" && (h?.door!==job.homeKey ||
            (interior && h.active!==job.homeKey))) throw Error("Wrong street door");
        if(shot.pose!=="frontage" && (!h?.warm || !!h.active!==interior || !!h.door!==(shot.pose!=="approach") ||
          (interior && (h.plan!==(job.homePlan ?? job.location) || h.seated!==["seat","bedside","bedsideOff","breakfast"].includes(shot.pose))))) throw Error("Unexpected room or camera state");
      }
      if (job.location==="home") {
        const h=tele.sky?.house;
        console.log("visit", shot.pose,h);
        const inside=!["outside","return"].includes(shot.pose);
        if(!h?.warm || !!h.active!==inside || !h.door ||
           (inside && (h.state.closed!==["shut","dark","again"].includes(shot.pose) ||
            h.state.lamp!==["inside","shut"].includes(shot.pose)))) throw Error("Wrong visit state");
      }
      const submission = tele.sky?.submission;
      const meta = {
        ...shot,
        rd: RD,
        pr: 1,
        life: tele.sky?.life,
        house: tele.sky?.house,
        phase: MODE,
        size: [w, h],
        sha256,
        metrics,
        renderMsPerFrame: renderMs,
        warmup: env.BENCH ? 2 : 0,
        probeRenders: probeBefore === undefined ? undefined : tele.sky.planar.renders - probeBefore,
        ticks: TICKS,
        drawCalls: submission?.draws ?? tele.stats?.drawCalls ?? null,
        triangles: submission?.triangles ?? tele.stats?.triangles ?? null,
        shadowDraws: submission?.shadowDraws,
        shadowTriangles: submission?.shadowTriangles,
        refresh,
        visibility: tele.part2 ? {
          backend: tele.part2.backend,
          candidates: submission?.candidates ?? tele.part2.totalInstances,
          retained: submission?.retained ?? tele.part2.visibleInstances,
          cullMs: submission?.cullMs ?? tele.part2.cullMs,
          pending: tele.part2.pendingBuilds,
        } : null,
        fps: tele.stats?.fps ?? null,
        calibration: tele.sky?.calibration ?? null,
        sunElevationDeg: tele.sky?.sunElevationDeg ?? null,
        sunAzimuthDeg: tele.sky?.sunAzimuthDeg ?? null,
        pageErrors: pageErrors.length,
        ts: new Date().toISOString(),
      };
      writeFileSync(join(OUT, shot.name + ".json"), JSON.stringify(meta, null, 2));
      summaryRows.push(meta);
      captured++;
      console.log(
        `  [${captured}/${totalShots}] ${shot.name} ${w}x${h} L50=${metrics.l50} dark=${metrics.darkPct}% warmRG=${metrics.warmthRG} draws=${meta.drawCalls} tris=${meta.triangles} ${renderMs}ms/f err=${pageErrors.length}`,
      );
    }
    if (pageErrors.length) {
      errorsTotal += pageErrors.length;
      console.error(`  [errors] ${job.location} (${job.preset}):`, pageErrors.slice(0, 5));
    }
  } finally {
    await browser.close();
  }
}

let cursor = 0;
async function worker() {
  while (cursor < jobs.length) {
    const idx = cursor++;
    for (let attempt = 1; attempt <= 3; attempt++) {
      try {
        await runJob(jobs[idx]);
        break;
      } catch (err) {
        console.warn(
          `  [retry ${attempt}/3] ${jobs[idx].location} (${jobs[idx].preset}): ${String(err).slice(0, 580)}`,
        );
        if (attempt === 3) throw err;
        await new Promise((r) => setTimeout(r, 2500));
      }
    }
  }
}
await Promise.all(Array.from({ length: CONCURRENCY }, () => worker()));

writeFileSync(
  join(OUT, "_summary.json"),
  JSON.stringify({ mode: MODE, captured, skipped, errorsTotal, rows: summaryRows }, null, 2),
);
console.log(`[v023-capture] DONE captured=${captured} skipped=${skipped} errors=${errorsTotal}`);
process.exit(errorsTotal > 0 ? 1 : 0);
