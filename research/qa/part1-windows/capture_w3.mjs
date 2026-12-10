#!/usr/bin/env node
/**
 * capture_w3.mjs — headless QA screenshots for the W3 windows catalog.
 * Reuses the repo's SwiftShader capture pattern (research/qa/part1-objectlab/).
 * Shots: day/golden/night x lod0/lod2 for key objects + 2 batch views.
 */
import { chromium } from "playwright-core";
import { mkdirSync } from "node:fs";
import path from "node:path";

// playwright-core needs an explicit executable path; reuse the repo's cached chromium.
const EXE = "/home/z/.cache/ms-playwright/chromium-1200/chrome-linux64/chrome";

const BASE = process.argv[2] || "http://localhost:3000";
const OUT = "/home/z/my-project/Jaipur-Wednesday/research/qa/part1-windows";
mkdirSync(OUT, { recursive: true });

const SHOTS = [
  // jaali hero set (the soul of Jaipur)
  ["w3-jaali-star-stone-day", "?object=windows.jaali.star.stone&light=day&lod=0&bbox=1"],
  ["w3-jaali-star-stone-golden", "?object=windows.jaali.star.stone&light=golden&lod=0"],
  ["w3-jaali-star-stone-night", "?object=windows.jaali.star.stone&light=night&lod=0"],
  ["w3-jaali-star-stone-lod2", "?object=windows.jaali.star.stone&light=day&lod=2"],
  ["w3-jaali-pinwheel-wood", "?object=windows.jaali.pinwheel.wood&light=golden&lod=0&bbox=1"],
  ["w3-jaali-floral-concrete", "?object=windows.jaali.floral.concrete&light=day&lod=0"],
  ["w3-jaali-circles-large", "?object=windows.jaali.circles.stone.large&light=golden&lod=0"],
  // windows
  ["w3-sliding-silver-day", "?object=windows.sliding.two.m.silver&light=day&lod=0&bbox=1"],
  ["w3-sliding-silver-night", "?object=windows.sliding.two.m.silver&light=night&lod=0"],
  ["w3-casement-steel-open", "?object=windows.casement.steel.m.open&light=golden&lod=0&bbox=1"],
  ["w3-arch-keystone", "?object=windows.arch.keystone.a&light=golden&lod=0&bbox=1"],
  ["w3-jharokha-home", "?object=windows.jharokha.home.pink&light=golden&lod=0&bbox=1"],
  ["w3-jharokha-night", "?object=windows.jharokha.home.stone&light=night&lod=0"],
  // grills + shutters
  ["w3-grill-window", "?object=windows.grill.window.barsv.s&light=day&lod=0"],
  ["w3-roll-shutter", "?object=windows.shutter.roll.shop&light=golden&lod=0"],
  ["w3-collapsible-gate", "?object=windows.shutter.gate.m&light=day&lod=0"],
  ["w3-wood-shutter-open", "?object=windows.shutter.wood.teak.open&light=golden&lod=0"],
  // dressings + AC
  ["w3-ac-unit", "?object=windows.ac.unit.std&light=day&lod=0&bbox=1"],
  ["w3-planter-money", "?object=windows.planter.ms.money&light=day&lod=0"],
  ["w3-chajja-rcc", "?object=windows.chajja.rcc&light=golden&lod=0&bbox=1"],
  ["w3-glass-shards", "?object=windows.security.shard.m&light=day&lod=0"],
  // specials
  ["w3-grilled-plant-window", "?object=windows.grilled.plant.money&light=day&lod=0&bbox=1"],
  ["w3-jali-glass-inlay", "?object=windows.jaali.glass.amber&light=golden&lod=0"],
  ["w3-mandir-niche-night", "?object=windows.mandir.niche&light=night&lod=0"],
  ["w3-shop-display", "?object=windows.shop.display&light=day&lod=0"],
  ["w3-mezzanine", "?object=windows.mezzanine.shutter&light=golden&lod=0"],
  // LOD2 silhouettes
  ["w3-jharokha-lod2", "?object=windows.jharokha.home.pink&light=day&lod=2"],
  ["w3-roll-shutter-lod2", "?object=windows.shutter.roll.shop&light=day&lod=2"],
  // batch views (instancing proof)
  ["w3-batch16-jaali", "?object=windows.jaali.hexagon.stone&light=golden&lod=1&batch=16"],
  ["w3-batch16-sliding", "?object=windows.sliding.two.m.silver&light=day&lod=1&batch=16"],
];

async function main() {
  const browser = await chromium.launch({
    executablePath: EXE,
    args: [
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader",
      "--disable-gpu-sandbox",
      "--no-sandbox",
    ],
  });
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  page.on("pageerror", (err) => console.log("  [pageerror]", String(err).slice(0, 160)));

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
    await page.waitForTimeout(2400); // textures + orbit settle
    const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
    await page.screenshot({ path: path.join(OUT, `${name}.png`) });
    console.log(
      "  ->",
      stats
        ? `fps=${stats.fps} tris=${stats.tris} calls=${stats.drawCalls} instances=${stats.instances}`
        : "no stats",
    );
    summary.push({ name, url, stats: stats ?? null });
  }
  await browser.close();
  const { writeFileSync } = await import("node:fs");
  writeFileSync(
    path.join(OUT, "capture-stats.json"),
    JSON.stringify(summary, null, 2) + "\n",
  );
  console.log(`done — ${SHOTS.length} shots in ${OUT}`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
