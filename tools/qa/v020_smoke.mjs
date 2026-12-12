#!/usr/bin/env node
/**
 * V0.20 integration smoke test — headless WebGL runtime verification.
 * Loads the game at multiple times of day / districts, checks:
 *  - 0 page errors, 0 console errors (non-404)
 *  - engine stats report (tris, draw calls, part2 chunks, stream hitches)
 *  - captures screenshots for visual review
 */
import { chromium } from "playwright";
import { mkdirSync } from "node:fs";

const BASE = "http://localhost:3155";
const OUT = "research/qa/v020-smoke";
mkdirSync(OUT, { recursive: true });

const SHOTS = [
  { name: "walled_city_day",     q: "?auto=1&t=12.0&pos=1434,1802&alt=65&heading=184&rd=900&pr=1" },
  { name: "walled_city_night",   q: "?auto=1&t=20.0&pos=1434,1802&alt=65&heading=184&rd=850&pr=1" },
  { name: "golden_hour",         q: "?auto=1&t=17.3&pos=1434,1802&alt=65&heading=97&rd=850&pr=1" },
  { name: "jal_mahal_water",     q: "?auto=1&t=16.5&pos=1975,-2300&alt=80&heading=10&rd=900&pr=1" },
  { name: "metro_ajmer_road",    q: "?auto=1&t=12.0&pos=-2600,2950&alt=70&heading=45&rd=900&pr=1" },
];

const browser = await chromium.launch({ headless: true, args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox"] });
const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } });
const page = await ctx.newPage();
const consoleErrors = [];
const pageErrors = [];
page.on("console", (m) => { if (m.type() === "error" && !m.text().includes("404") && !m.text().includes("INSUFFICIENT_RESOURCES")) consoleErrors.push(m.text().slice(0, 200)); });
page.on("pageerror", (e) => pageErrors.push(String(e).slice(0, 200)));

let failures = 0;
for (const s of SHOTS) {
  consoleErrors.length = 0; pageErrors.length = 0;
  try {
    await page.goto(`${BASE}/${s.q}`, { waitUntil: "domcontentloaded", timeout: 60000 });
    // Wait for engine to stream chunks & settle
    await page.waitForTimeout(14000);
    const stats = await page.evaluate(() => {
      const st = window.__ENGINE_STATS ?? null;
      if (!st) return null;
      return {
        fps: st.fps, tris: st.tris, drawCalls: st.drawCalls,
        chunks: st.chunks ?? st.ringChunks, part2: st.part2 ?? null,
        hitches: st.streamHitches ?? null, jsHeapMb: st.jsHeapMb,
      };
    }).catch(() => null);
    const hudText = await page.evaluate(() => document.body.innerText.slice(0, 400)).catch(() => "");
    await page.screenshot({ path: `${OUT}/${s.name}.png` });
    const ok = consoleErrors.length === 0 && pageErrors.length === 0 && !!stats;
    if (!ok) failures++;
    console.log(`[${ok ? "OK" : "FAIL"}] ${s.name}: stats=${JSON.stringify(stats)} | pageErr=${pageErrors.length} consoleErr=${consoleErrors.length}`);
    if (consoleErrors.length) console.log("   console:", consoleErrors.slice(0, 3).join(" | "));
    if (pageErrors.length) console.log("   pageErr:", pageErrors.slice(0, 2).join(" | "));
  } catch (e) {
    failures++;
    console.log(`[ERROR] ${s.name}: ${String(e).slice(0, 150)}`);
  }
}
await browser.close();
console.log(failures === 0 ? "\nSMOKE TEST: ALL PASS" : `\nSMOKE TEST: ${failures} FAILURE(S)`);
process.exit(failures === 0 ? 0 : 1);
