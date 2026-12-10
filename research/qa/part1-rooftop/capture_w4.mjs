#!/usr/bin/env node
/**
 * capture_w4.mjs — headless QA screenshots for the rooftop category (W4).
 * Pattern from research/qa/part1-objectlab/capture_objectlab.mjs (Task B):
 * SwiftShader WebGL, waits for the __OBJECTLAB__.ready flag, stats dumped.
 *
 * 16 shots: day/golden/night x lod0/lod2 + batch16 + kit bundles.
 */

import { chromium } from "playwright";
import { mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const BASE = process.argv[2] || "http://localhost:3000";
const OUT = path.dirname(fileURLToPath(import.meta.url));

const SHOTS = [
  // [name, query]
  ["01-tank1000-day-lod0", "?object=rooftop.tank.vertical.1000&light=day&lod=0&bbox=1&refcube=1"],
  ["02-tank1000-golden-lod0", "?object=rooftop.tank.vertical.1000&light=golden&lod=0&bbox=1"],
  ["03-dish-cband-day-lod0", "?object=rooftop.dish.cband.6ft&light=day&lod=0"],
  ["04-merlon-golden-lod0", "?object=rooftop.parapet.merlon.a&light=golden&lod=0"],
  ["05-mom-room-day-lod0", "?object=rooftop.mom.room.a&light=day&lod=0&bbox=1"],
  ["06-combo-tank-dish-golden-lod0", "?object=rooftop.combo.tank.dish&light=golden&lod=0"],
  ["07-mandir-night-lod0", "?object=rooftop.mandir.mini&light=night&lod=0"],
  ["08-bulb-string-night-lod0", "?object=rooftop.light.bulb.string&light=night&lod=0"],
  ["09-kit-home-full-day-lod0", "?object=rooftop.kit.home.full&light=day&lod=0"],
  ["10-kit-hostel-night-lod0", "?object=rooftop.kit.hostel&light=night&lod=0"],
  ["11-tank-onstand-lod2-day", "?object=rooftop.tank.onstand.4leg.1000&light=day&lod=2&bbox=1"],
  ["12-solar-wh-lod2-day", "?object=rooftop.solar.wh.100lpd&light=day&lod=2&bbox=1"],
  ["13-ac-unit-night-lod0", "?object=rooftop.ac.outdoor.a&light=night&lod=0"],
  ["14-matka-cluster-golden-lod0", "?object=rooftop.pot.matka.cluster&light=golden&lod=0"],
  ["15-coop-day-lod0", "?object=rooftop.coop.pigeon.a&light=day&lod=0"],
  ["16-batch16-tank-day-lod1", "?object=rooftop.tank.vertical.1000&light=day&lod=1&batch=16"],
  ["17-kit-family-terrace-day-lod0", "?object=rooftop.kit.family.terrace&light=day&lod=0"],
  ["18-solar-array8-golden-lod0", "?object=rooftop.solar.array.8&light=golden&lod=0"],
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
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  page.on("console", (msg) => {
    if (msg.type() === "error") console.log("  [console.error]", msg.text().slice(0, 200));
  });
  page.on("pageerror", (err) => console.log("  [pageerror]", String(err).slice(0, 200)));

  const summary = [];
  for (const [name, query] of SHOTS) {
    const url = `${BASE}/objectlab${query}`;
    console.log(`== ${name}`);
    await page.goto(url, { waitUntil: "domcontentloaded" });
    try {
      await page.waitForFunction(
        () => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready),
        { timeout: 30000 },
      );
    } catch {
      console.log("  WARN: ready flag never set — capturing anyway");
    }
    await page.waitForTimeout(2200); // texture + orbit settle
    const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
    const file = path.join(OUT, `${name}.png`);
    await page.screenshot({ path: file });
    console.log(
      `  -> ${name}.png`,
      stats ? `fps=${stats.fps} tris=${stats.tris} calls=${stats.drawCalls} inst=${stats.instances}` : "",
    );
    summary.push({ name, url, stats });
  }
  await browser.close();
  const { writeFileSync } = await import("node:fs");
  writeFileSync(path.join(OUT, "capture-stats.json"), JSON.stringify(summary, null, 2) + "\n");
  console.log(`done — ${SHOTS.length} shots`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
