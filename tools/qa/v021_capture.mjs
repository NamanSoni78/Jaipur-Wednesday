#!/usr/bin/env node
// Fresh browser for every pose. Profile stock rAF intervals, never the engine's clamped simulation dt.
import { chromium } from "playwright";
import { mkdirSync, writeFileSync, existsSync } from "node:fs";
import { all, low } from "./v021/poses.mjs";
import { profile } from "./v021/gl-profile.mjs";
import { photograph, frameStats, pssKiB } from "./v021/measure.mjs";
import { startTrace } from "./v021/trace.mjs";

const env = process.env;
const root = env.BASE || "http://localhost:3155";
const out = env.OUT || "research/qa/plan3/" + (env.PASS || "candidate");
const width = Number(env.WIDTH || 640);
const height = Number(env.HEIGHT || (width * 9) / 16);
const shots = (env.LOW ? [...all, ...low] : all).filter((v) => new RegExp(env.PICK || ".").test(v.name));
const sampleFrames = Math.max(1, Number(env.N || 12));
const args = ["--enable-precise-memory-info", "--disable-background-timer-throttling", "--enable-webgl"];
if (!env.GPU) args.push("--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader");
if (env.CHROMIUM_ARGS) args.push(...env.CHROMIUM_ARGS.split(" "));
const tick = async (page, n) =>
  page.evaluate(
    (n) =>
      new Promise((resolve) => {
        function frame() {
          if (--n <= 0) resolve();
          else requestAnimationFrame(frame);
        }
        requestAnimationFrame(frame);
      }),
    n,
  );
mkdirSync(out, { recursive: true });
let failures = 0;
for (const [index, s] of shots.entries()) {
  const path = out + "/" + s.name;
  if (existsSync(path + ".json") && !env.FORCE) continue;
  const browser = await chromium.launch({ headless: true, args });
  const ctx = await browser.newContext({ viewport: { width, height } });
  const page = await ctx.newPage();
  const errors = [],
    warnings = [],
    log = [],
    timeline = [],
    resources = {};
  const session = await browser.newBrowserCDPSession();
  let status = "timeout";
  const begin = Date.now();
  try {
    const finishTrace = env.TRACE ? await startTrace(ctx, page) : null;
    await page.addInitScript(profile);
    // Fix external randomness for cloud/stars and Three's resource IDs.
    await page.addInitScript(() => {
      let seed = 0x4a575021;
      Math.random = () => {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        return seed / 4294967296;
      };
    });
    page.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text().slice(0, 2048));
      else if (m.type() === "warning" && warnings.length < 40) warnings.push(m.text().slice(0, 512));
      else if (/\[JW|\[Part2|\[Engine/.test(m.text()) && log.length < 10) log.push(m.text().slice(0, 250));
    });
    page.on("pageerror", (e) => errors.push("pageerror " + String(e).slice(0, 1000)));
    page.on("response", (r) => {
      const url = new URL(r.url());
      const route = url.pathname.split("/").slice(1, 3).join("/");
      const k = (r.status() === 200 ? "" : String(r.status()) + " ") + route;
      resources[k] = (resources[k] || 0) + 1;
    });
    const params = new URLSearchParams(s.params);
    if (env.NATIVE) {
      params.delete("pr");
      params.delete("rd");
    }
    for (const [key, value] of new URLSearchParams(env.PARAMS || "")) params.set(key, value);
    const qs = "/?" + params;
    console.log(new Date().toISOString(), index + 1, "/", shots.length, s.name, qs);
    await page.goto(root + qs, { waitUntil: "domcontentloaded", timeout: 90000 });
    await page.addStyleTag({
      content:
        ".jw-root>:not(canvas):not(.jw-grade):not(.jw-perf),nextjs-portal{visibility:hidden!important}",
    });
    let seen = 0,
      unchanged = 0,
      key = "",
      last = null;
    const deadline = begin + 1000 * Number(env.WAIT || 240);
    while (Date.now() < deadline) {
      await page.waitForTimeout(500);
      const state = await page.evaluate(() => window.__QA_SAMPLE());
      const { now, st, p, title, frames } = state;
      if (!st) {
        if (errors.some((e) => e.startsWith("pageerror")) && now > 30000) break;
        continue;
      }
      if (!seen && st.chunksR1 && p?.activeBatchedMeshes) seen = now;
      const count = st.chunksR1 + st.chunksR2 + st.chunksR3;
      const current = [
        count,
        p?.chunksLoaded,
        p?.activeBatchedMeshes,
        p?.texAtlasLoaded,
        p?.uploadQueueDepth,
        st.uploadQueueDepth,
      ].join(",");
      if (current !== key) {
        unchanged = frames.length;
        key = current;
        timeline.push([
          Math.round(now),
          frames.length,
          count,
          st.triangles,
          st.drawCalls,
          st.uploadQueueDepth,
          p?.placements,
          p?.activeBatchedMeshes,
          p?.uploadQueueDepth,
          p?.texAtlasLoaded,
          Math.round(state.heap / 1048576),
        ]);
        if (env.VERBOSE) console.log("  ", timeline.at(-1).join(" "));
      }
      last = state;
      if (
        title ||
        !seen ||
        st.triangles < 10000 ||
        st.queued ||
        p.uploadQueueDepth ||
        p.chunksLoaded < count ||
        (p.pendingBuilds ?? 0) > 0
      )
        continue;
      if (frames.length - unchanged >= 5 && !st.inFlight && !st.uploadQueueDepth) {
        status = "settled";
        break;
      }
      if (
        env.BASELINE &&
        st.uploadQueueDepth === st.inFlight &&
        st.inFlight > 0 &&
        frames.length - unchanged >= 12
      ) {
        status = "stalled";
        break;
      }
    }
    if (!last?.st) throw Error("Missing engine statistics");
    if (env.KEY) {
      await page.keyboard.press(env.KEY);
      await tick(page, 5);
    }
    let travel;
    if (env.SPRINT) {
      // FreeCam deliberately ignores movement without pointer lock. Fail
      // loudly if the browser refuses it, or a "sprint" would time an idle pose.
      await page.mouse.click(width / 2, height / 2);
      await page.waitForFunction(() => document.pointerLockElement?.tagName === "CANVAS", null, {
        timeout: 10000,
      });
      travel = await page.evaluate(() => ({ x: window.__ENGINE_STATS.x, z: window.__ENGINE_STATS.z }));
      await page.keyboard.down("ShiftLeft");
      await page.keyboard.down("KeyW");
    }
    await tick(page, sampleFrames + 1);
    if (env.SPRINT) {
      await page.keyboard.up("KeyW");
      await page.keyboard.up("ShiftLeft");
      await tick(page, 2);
    }
    const sample = await page.evaluate(() => window.__QA_SAMPLE());
    if (travel) {
      const chunk = (n) => Math.floor((n + 4000) / 400);
      travel.distance = Math.round(Math.hypot(sample.st.x - travel.x, sample.st.z - travel.z));
      travel.crossed = chunk(travel.x) !== chunk(sample.st.x) || chunk(travel.z) !== chunk(sample.st.z);
      if (!travel.crossed) errors.push("Sprint did not cross a chunk boundary");
    }
    const pss = await pssKiB(session);
    const png = await page.screenshot({ timeout: 90000 });
    const { metrics, bytes, sha256 } = await photograph(png);
    writeFileSync(path + ".webp", bytes);
    if (env.PNG) writeFileSync(path + ".png", png);
    const dt = sample.frames.map((f) => +f[1].toFixed(2));
    const perf = frameStats(dt.slice(-sampleFrames));
    const startup = frameStats(dt.slice(0, -sampleFrames));
    const errorsByType = {};
    for (const e of errors) errorsByType[e.slice(0, 120)] = (errorsByType[e.slice(0, 120)] || 0) + 1;
    const result = {
      ...s,
      qs,
      timestamp: new Date().toISOString(),
      sha256,
      metrics,
      status,
      firstBatchMs: Math.round(seen),
      sampleMs: Math.round(sample.now),
      perf,
      startup,
      travel,
      pss,
      sky: await page.evaluate(() => window.__jwSky?.getState?.()),
      lamps: await page.evaluate(() => window.__NIGHT_LIGHTS_DEBUG),
      heap: sample.heap,
      alloc: sample.alloc,
      st: sample.st,
      p: sample.p,
      loaderCount: sample.loaderCount,
      longTasks: sample.long.length,
      longMax: sample.long.reduce((x, y) => Math.max(x, y[1]), 0),
      errorCount: errors.length,
      errorsByType,
      errors: errors.slice(0, 5),
      warnings,
      log,
      resources,
    };
    if (env.RAW) writeFileSync(path + ".raw.json", JSON.stringify({ dt, timeline, long: sample.long }));
    if (finishTrace) await finishTrace(path);
    writeFileSync(path + ".json", JSON.stringify(result));
    if (env.EXPECT_BACKEND && sample.p?.backend !== env.EXPECT_BACKEND) {
      console.error("Unexpected delivery backend", sample.p?.backend);
      failures++;
    }
    const fail =
      errors.length || sample.p?.fallbacks || status !== "settled" || !perf || !sample.p?.activeBatchedMeshes;
    if (fail) failures++;
    console.log(
      status,
      s.name,
      Math.round(sample.now / 1000) + "s",
      perf?.fps,
      "fps",
      perf?.p99,
      "p99",
      sample.st.triangles,
      "triangles",
      sample.st.drawCalls,
      "draws",
      sample.p?.activeBatchedMeshes,
      "batches",
      metrics.l50,
      "L50",
      metrics.allBelow12,
      "% black",
      errors.length,
      "errors",
    );
  } catch (e) {
    ++failures;
    console.log("FAIL", s.name, String(e), errors.slice(0, 3));
    await page.screenshot({ path: path + "-failed.png", timeout: 30000 }).catch(() => {});
  } finally {
    await ctx.close();
    await browser.close();
  }
}
console.log("Capture issues:", failures);
if (failures && !env.BASELINE) process.exitCode = 1;
