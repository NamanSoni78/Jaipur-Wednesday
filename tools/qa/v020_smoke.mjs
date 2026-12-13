#!/usr/bin/env node
/**
 * V0.20 integration smoke test — headless WebGL runtime verification.
 * Loads the game at multiple times of day / districts, checks:
 *  - 0 page errors, 0 console errors, a visible city and complete uploads
 *  - engine stats report (tris, draw calls, part2 chunks, stream hitches)
 *  - captures screenshots for visual review
 */
import { chromium } from "playwright";
import { mkdirSync } from "node:fs";

import { grid } from "./v021/poses.mjs";

const BASE = process.env.BASE || "http://localhost:3155";
const OUT = process.env.OUT || "research/qa/plan3/smoke";
mkdirSync(OUT, { recursive: true });

const SHOTS = [
  { name: "walled_city_day", q: "?auto=1&t=12.0&pos=1434,1802&alt=65&heading=184&rd=900&pr=1" },
  { name: "walled_city_night", q: "?auto=1&t=20.0&pos=1434,1802&alt=65&heading=184&rd=850&pr=1" },
  { name: "golden_hour", q: "?auto=1&t=17.3&pos=1434,1802&alt=65&heading=97&rd=850&pr=1" },
  { name: "jal_mahal_water", q: "?auto=1&t=16.5&pos=1975,-2300&alt=80&heading=10&rd=900&pr=1" },
  { name: "metro_ajmer_road", q: "?auto=1&t=12.0&pos=-2600,2950&alt=70&heading=45&rd=900&pr=1" },
];

// Keep every legacy camera. Exercise the six new poses, all tiers and both
// direct-to-canvas and compositor materials. A loading screen cannot pass.
const districtChecks = [
  "walled-high-day",
  "bazaar-ultra-night",
  "jal-high-night",
  "nahargarh-potato-day",
  "ajmer-high-golden",
  "rail-high-day",
];
for (const name of districtChecks) SHOTS.push({ name, q: grid.find((s) => s.name === name).qs });
SHOTS.push({
  name: "viaduct_low",
  q: "?auto=1&t=17.5&pos=-3890,1642&alt=65&heading=76&rd=800&pr=1&tier=low",
});

const width = Number(process.env.WIDTH || 1280);
const height = Number(process.env.HEIGHT || Math.round((width * 9) / 16));
const timeout = Number(process.env.WAIT || 300) * 1000;
const browser = await chromium.launch({
  headless: true,
  args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox"],
});
let failures = 0;
for (const s of SHOTS) {
  const ctx = await browser.newContext({ viewport: { width, height } });
  const page = await ctx.newPage();
  const started = Date.now();
  console.log(new Date().toISOString(), "Loading", s.name);
  const consoleErrors = [],
    pageErrors = [];
  page.on("console", (m) => {
    const text = m.text();
    if (process.env.VERBOSE && (m.type() === "error" || /^\[JW\]/.test(text)))
      console.log(text.slice(0, 1024));
    if (
      m.type() === "error" ||
      /WebGLProgram: Shader Error|GL_INVALID_|shader failed to compile|CONTEXT_LOST_WEBGL/i.test(text)
    )
      consoleErrors.push(text.slice(0, 1600));
  });
  page.on("pageerror", (e) => {
    if (process.env.VERBOSE && !pageErrors.length) console.error(String(e).slice(0, 500));
    pageErrors.push(String(e).slice(0, 500));
  });
  page.on("crash", () => pageErrors.push("Renderer crashed"));
  const heartbeat =
    process.env.VERBOSE &&
    setInterval(async () => {
      try {
        const info = await page.evaluate(() => {
          const p = window.__PART2_DEBUG,
            st = window.__ENGINE_STATS;
          return [
            p?.backend,
            p?.chunksLoaded,
            p?.activeBatchedMeshes,
            p?.pendingBuilds,
            p?.uploadQueueDepth,
            st?.triangles,
          ];
        });
        console.log("  streaming", s.name, Math.round((Date.now() - started) / 1000), ...info);
      } catch {
        /* page closed during diagnostic */
      }
    }, 30000);
  try {
    const params = new URLSearchParams(s.q);
    for (const [key, value] of new URLSearchParams(process.env.PARAMS || "")) params.set(key, value);
    await page.goto(BASE + "/?" + params, { waitUntil: "domcontentloaded", timeout: 60_000 });
    await page.waitForFunction(
      () => {
        const st = window.__ENGINE_STATS;
        const p = window.__PART2_DEBUG;
        const n = st && st.chunksR1 + st.chunksR2 + st.chunksR3;
        return (
          n > 0 &&
          st.chunksR1 > 0 &&
          st.triangles > 10000 &&
          st.drawCalls > 0 &&
          p?.activeBatchedMeshes > 0 &&
          p.chunksLoaded >= n &&
          !p.pendingBuilds &&
          !p.uploadQueueDepth &&
          !st.inFlight &&
          !st.queued &&
          !st.uploadQueueDepth &&
          !document.querySelector(".jw-title")
        );
      },
      null,
      { timeout, polling: 300 },
    );
    await page.addStyleTag({
      content: ".jw-root > :not(canvas):not(.jw-title), nextjs-portal {visibility:hidden!important}",
    });
    // Allow the post stack, asynchronous shadow and material passes to render.
    await page.evaluate(
      () =>
        new Promise((done) => {
          let left = 5;
          function frame() {
            if (--left === 0) done();
            else requestAnimationFrame(frame);
          }
          requestAnimationFrame(frame);
        }),
    );
    const stats = await page.evaluate(() => {
      const st = window.__ENGINE_STATS,
        p = window.__PART2_DEBUG;
      return {
        fps: st.fps,
        tris: st.triangles,
        drawCalls: st.drawCalls,
        chunks: st.chunksR1 + st.chunksR2 + st.chunksR3,
        part2: p.activeBatchedMeshes,
        materials: p.texAtlasLoaded,
        backend: p.backend,
        fallbacks: p.fallbacks,
        hitches: st.streamHitches,
        jsHeapMb: st.jsHeapMb,
        planar: window.__jwSky?.getState()?.planar,
      };
    });
    await page.screenshot({ path: OUT + "/" + s.name + ".png", timeout: 90_000 });
    const ok =
      !consoleErrors.length &&
      !pageErrors.length &&
      stats.tris > 0 &&
      stats.part2 > 0 &&
      stats.materials > 0 &&
      (s.name !== "jal-high-night" || stats.planar?.renders > 0) &&
      (!process.env.EXPECT_BACKEND || (stats.backend === process.env.EXPECT_BACKEND && !stats.fallbacks));
    if (!ok) failures++;
    console.log(
      "[" + (ok ? "OK" : "FAIL") + "]",
      s.name,
      JSON.stringify(stats),
      "durationMs=" + (Date.now() - started),
      "pageErr=" + pageErrors.length,
      "consoleErr=" + consoleErrors.length,
    );
  } catch (e) {
    failures++;
    await page.screenshot({ path: OUT + "/" + s.name + "-failed.png", timeout: 30000 }).catch(() => null);
    console.error("[ERROR]", s.name, String(e).slice(0, 500));
    console.log(await page.evaluate(() => [window.__ENGINE_STATS, window.__PART2_DEBUG]).catch(() => null));
  } finally {
    if (heartbeat) clearInterval(heartbeat);
    if (consoleErrors.length) console.error(consoleErrors.slice(0, 3));
    if (pageErrors.length) console.error(pageErrors.slice(0, 3));
    await ctx.close();
  }
}
await browser.close();
console.log(failures ? "SMOKE TEST: " + failures + " FAILURE(S)" : "SMOKE TEST: ALL PASS");
process.exitCode = Number(failures !== 0);
