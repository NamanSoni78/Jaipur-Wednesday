#!/usr/bin/env node
/**
 * capture_theme.mjs — headless QA screenshots for W22 theme catalog in /objectlab.
 */
import { createRequire } from "node:module";
import { mkdirSync, writeFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const require = createRequire(import.meta.url);
let chromium;
try {
  ({ chromium } = require("playwright"));
} catch {
  ({ chromium } = require("/tmp/pw/node_modules/playwright"));
}

const BASE = process.argv[2] || "http://localhost:3000";
const OUT = path.dirname(fileURLToPath(import.meta.url));

const SHOTS = [
  ["01_aging_ladder_day_lod0", "?object=theme.showcase.aging.ladder.a&light=day&lod=0&bbox=1"],
  ["02_aging_ladder_golden_lod0", "?object=theme.showcase.aging.ladder.a&light=golden&lod=0"],
  ["03_aging_ladder_lod2", "?object=theme.showcase.aging.ladder.a&light=day&lod=2"],
  ["04_district_wall_golden", "?object=theme.showcase.district.wall.a&light=golden&lod=0"],
  ["05_pbr_calib_day", "?object=theme.showcase.pbr.calib.a&light=day&lod=0"],
  ["06_pbr_calib_night", "?object=theme.showcase.pbr.calib.a&light=night&lod=0"],
  ["07_haveli_swatch_golden", "?object=theme.showcase.haveli.swatch.a&light=golden&lod=0&bbox=1"],
  ["08_wall_pink_batch16", "?object=theme.wall.plaster.jaipur_pink_fresh&light=golden&lod=1&batch=16"],
  ["09_overlay_demo_monsoon_day", "?object=theme.overlay.demo.pink_monsoon&light=day&lod=0"],
  ["10_roof_terracotta_golden", "?object=theme.roof.terracotta.fresh&light=golden&lod=0&bbox=1"],
  ["11_floor_marble_inlay_day", "?object=theme.floor.marble.inlay_floral&light=day&lod=0"],
  ["12_palette_chip_batch16", "?object=theme.palette.c02.jaipur_pink_canonical&light=day&lod=0&batch=16"],
];

async function main() {
  mkdirSync(OUT, { recursive: true });
  const execPath = existsSync("/usr/bin/chromium")
    ? "/usr/bin/chromium"
    : existsSync("/usr/bin/google-chrome")
      ? "/usr/bin/google-chrome"
      : undefined;

  const browser = await chromium.launch({
    // use bundled Playwright chromium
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
    console.log(`== ${name}: ${url}`);
    await page.goto(url, { waitUntil: "domcontentloaded" });
    try {
      await page.waitForFunction(
        () => Boolean(window.__OBJECTLAB__ && window.__OBJECTLAB__.ready),
        { timeout: 30000 },
      );
    } catch {
      console.log("  WARN: ready flag never set — capturing anyway");
    }
    await page.waitForTimeout(2000);
    const stats = await page.evaluate(() => window.__OBJECTLAB__?.stats ?? null);
    const file = path.join(OUT, `${name}.png`);
    await page.screenshot({ path: file });
    console.log(
      `  -> ${path.basename(file)} stats:`,
      stats
        ? `fps=${stats.fps} tris=${stats.tris} calls=${stats.drawCalls} geom=${stats.geometries} tex=${stats.textures} inst=${stats.instances}`
        : "n/a",
    );
    summary.push({ name, url, stats });
  }
  await browser.close();
  writeFileSync(
    path.join(OUT, "capture-stats.json"),
    JSON.stringify(summary, null, 2) + "\n",
  );
  console.log("done — captured", summary.length, "shots");
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
