#!/usr/bin/env node
/**
 * capture_signage.mjs — headless /objectlab QA screenshots for W15 Signage & Graphics.
 * Uses SwiftShader WebGL via system chromium + playwright-core.
 */
import { createRequire } from "node:module";
import { mkdirSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require("/tmp/pw/node_modules/playwright-core");

const BASE = process.argv[2] || "http://localhost:3000";
const OUT = path.dirname(fileURLToPath(import.meta.url));

const SHOTS = [
  ["01-shop-kirana-day-lod0", "?object=signage.shop.kirana.a&light=day&lod=0&bbox=1&refcube=1"],
  ["02-shop-arch-heritage-golden-lod0", "?object=signage.shop.arch.heritage.a&light=golden&lod=0"],
  ["03-shop-led-pharmacy-night-lod0", "?object=signage.shop.led.pharmacy.a&light=night&lod=0"],
  ["04-shop-flex-mobile-night-lod0", "?object=signage.shop.flex.mobile.a&light=night&lod=0"],
  ["05-hoarding-unipole-double-golden-lod0", "?object=signage.hoarding.unipole.double.a&light=golden&lod=0"],
  ["06-hoarding-rooftop-mega-night-lod0", "?object=signage.hoarding.rooftop.mega.a&light=night&lod=0"],
  ["07-poster-torn-layer-day-lod0", "?object=signage.poster.torn.layer.b&light=day&lod=0"],
  ["08-poster-movie-display-night-lod0", "?object=signage.poster.movie.display.a&light=night&lod=0"],
  ["09-reg-traffic-stop-day-lod0", "?object=signage.reg.traffic.stop.a&light=day&lod=0&bbox=1"],
  ["10-reg-traffic-cattle-golden-lod0", "?object=signage.reg.traffic.cattle.a&light=golden&lod=0"],
  ["11-reg-gantry-day-lod0", "?object=signage.reg.traffic.gantry.a&light=day&lod=0"],
  ["12-biz-menu-dhaba-golden-lod0", "?object=signage.biz.menu.dhaba.a&light=golden&lod=0"],
  ["13-wallart-map-kiosk-night-lod0", "?object=signage.wallart.map.walledcity.a&light=night&lod=0"],
  ["14-batch16-shop-lod2", "?object=signage.shop.kirana.a&light=day&lod=2&batch=16"],
];

async function main() {
  mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({
    args: [
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader",
      "--disable-gpu-sandbox",
      "--no-sandbox",
    ],
  });
  const page = await browser.newPage({ viewport: { width: 1024, height: 640 } });
  const errors = [];
  page.on("console", (msg) => {
    if (msg.type() === "error") errors.push(msg.text().slice(0, 180));
  });
  page.on("pageerror", (err) => errors.push(String(err).slice(0, 180)));

  const summary = [];
  for (const [name, query] of SHOTS) {
    const url = `${BASE}/objectlab${query}`;
    await page.goto(url, { waitUntil: "networkidle" });
    try {
      await page.waitForFunction(() => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready && window.__OBJECTLAB__.stats && window.__OBJECTLAB__.stats.instances > 0), { timeout: 25000 });
    } catch {
      console.log(`  WARN: ${name} ready timeout`);
    }
    await page.waitForTimeout(1600);
    const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
    const file = path.join(OUT, `${name}.png`);
    await page.screenshot({ path: file });
    console.log(`  OK ${name}.png`, stats ? `tris=${stats.tris} calls=${stats.drawCalls} tex=${stats.textures} inst=${stats.instances}` : "n/a");
    summary.push({ name, query, stats });
  }
  await browser.close();
  writeFileSync(path.join(OUT, "capture-stats.json"), JSON.stringify({ shots: summary, consoleErrors: errors }, null, 2) + "\n");
  console.log(`Captured ${summary.length} screenshots (${errors.length} console errors).`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
