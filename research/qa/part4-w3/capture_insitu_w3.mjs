#!/usr/bin/env node
/**
 * capture_insitu_w3.mjs — V5 In-Situ Context Capture for Part 4 W3 (windows).
 *
 * Captures 24 in-situ frames:
 *  - 12 Jaipur city-scene views (Walled City, Johari Bazaar, Hawa Mahal, Bapu Bazaar
 *    at day, golden hour, and night) via the V0.20 smoke-capture pattern
 *  - 12 ObjectLab multi-instance architectural facade sets (day, golden, night)
 */

import { mkdirSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import path from "node:path";

const PW_PATH = process.env.PW_PATH || "/tmp/pw-tools/node_modules/playwright-core/index.mjs";
const BASE = process.env.OBJECTLAB_URL || "http://localhost:3033";
const OUT = process.argv[2] || "/tmp/w3_captures/insitu";
mkdirSync(OUT, { recursive: true });

function loadFilteredIndexJson() {
  const idx = JSON.parse(readFileSync("public/assets/objects/index.json", "utf8"));
  const keepCats = new Set(["windows", "samples"]);
  const categories = {};
  const objects = {};
  for (const [cat, info] of Object.entries(idx.categories)) {
    if (!keepCats.has(cat)) continue;
    categories[cat] = info;
    for (const id of info.ids) {
      if (idx.objects[id]) objects[id] = idx.objects[id];
    }
  }
  return JSON.stringify({ ...idx, categories, objects });
}

const CITY_SHOTS = [
  { name: "insitu_walled_city_day",    q: "?auto=1&t=11.5&pos=1434,1802&alt=28&heading=184&rd=600&pr=1", shot: "day",    asset: "windows.jharokha.single_sandstone.a" },
  { name: "insitu_walled_city_golden", q: "?auto=1&t=17.4&pos=1434,1802&alt=28&heading=184&rd=600&pr=1", shot: "golden", asset: "windows.jharokha.single_sandstone.a" },
  { name: "insitu_walled_city_night",  q: "?auto=1&t=20.5&pos=1434,1802&alt=28&heading=184&rd=600&pr=1", shot: "night",  asset: "windows.jaali.glass.arched.a" },
  { name: "insitu_johari_day",         q: "?auto=1&t=11.0&pos=1520,1920&alt=24&heading=90&rd=600&pr=1",  shot: "day",    asset: "windows.arch.cusped_rajasthani.a" },
  { name: "insitu_johari_golden",      q: "?auto=1&t=17.5&pos=1520,1920&alt=24&heading=90&rd=600&pr=1",  shot: "golden", asset: "windows.arch.cusped_rajasthani.a" },
  { name: "insitu_johari_night",       q: "?auto=1&t=21.0&pos=1520,1920&alt=24&heading=90&rd=600&pr=1",  shot: "night",  asset: "windows.jaali.glass.sandstone.glow" },
  { name: "insitu_bapu_bazaar_day",    q: "?auto=1&t=12.0&pos=1320,2100&alt=25&heading=270&rd=600&pr=1", shot: "day",    asset: "windows.shutter.batten.double_open" },
  { name: "insitu_bapu_bazaar_golden", q: "?auto=1&t=17.3&pos=1320,2100&alt=25&heading=270&rd=600&pr=1", shot: "golden", asset: "windows.shutter.batten.double_open" },
  { name: "insitu_bapu_bazaar_night",  q: "?auto=1&t=20.8&pos=1320,2100&alt=25&heading=270&rd=600&pr=1", shot: "night",  asset: "windows.jaali.glass.teak.glow" },
  { name: "insitu_hawa_corridor_day",  q: "?auto=1&t=10.5&pos=1610,1650&alt=32&heading=210&rd=600&pr=1", shot: "day",    asset: "windows.chajja.jaipur.scalloped" },
  { name: "insitu_hawa_corridor_golden",q: "?auto=1&t=17.6&pos=1610,1650&alt=32&heading=210&rd=600&pr=1", shot: "golden", asset: "windows.chajja.jaipur.scalloped" },
  { name: "insitu_hawa_corridor_night",q: "?auto=1&t=21.2&pos=1610,1650&alt=32&heading=210&rd=600&pr=1", shot: "night",  asset: "windows.jaali.glass.marble.palace" },
];

const LAB_CONTEXT_SHOTS = [
  { name: "ctx_jharokha_row_day",     id: "windows.jharokha.triple_haveli.a",      light: "day",    batch: 8 },
  { name: "ctx_jharokha_row_golden",  id: "windows.jharokha.triple_haveli.a",      light: "golden", batch: 8 },
  { name: "ctx_jharokha_row_night",   id: "windows.jharokha.triple_haveli.a",      light: "night",  batch: 8 },
  { name: "ctx_jaali_glow_day",       id: "windows.jaali.glass.arched.a",          light: "day",    batch: 12 },
  { name: "ctx_jaali_glow_golden",    id: "windows.jaali.glass.arched.a",          light: "golden", batch: 12 },
  { name: "ctx_jaali_glow_night",     id: "windows.jaali.glass.arched.a",          light: "night",  batch: 12 },
  { name: "ctx_arch_arcade_day",      id: "windows.arch.cusped_rajasthani.a",      light: "day",    batch: 12 },
  { name: "ctx_arch_arcade_golden",   id: "windows.arch.cusped_rajasthani.a",      light: "golden", batch: 12 },
  { name: "ctx_shutter_street_day",   id: "windows.shutter.batten.double_open",    light: "day",    batch: 12 },
  { name: "ctx_shutter_street_golden",id: "windows.shutter.batten.double_open",    light: "golden", batch: 12 },
  { name: "ctx_planter_balcony_day",  id: "windows.planter.terracotta.marigold",   light: "day",    batch: 12 },
  { name: "ctx_planter_balcony_golden",id: "windows.planter.terracotta.marigold",  light: "golden", batch: 12 },
];

async function main() {
  const { chromium } = await import(PW_PATH);
  const browser = await chromium.launch({
    args: [
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader",
      "--disable-gpu-sandbox",
      "--no-sandbox",
      "--disable-dev-shm-usage",
    ],
  });

  const meta = [];

  // 1) ObjectLab multi-instance context scenes (fast, filtered index)
  const filteredIndexBody = loadFilteredIndexJson();
  const labPage = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  await labPage.route("**/assets/objects/index.json", async (route) => {
    await route.fulfill({ status: 200, contentType: "application/json", body: filteredIndexBody });
  });
  for (const s of LAB_CONTEXT_SHOTS) {
    const outPath = path.join(OUT, `${s.name}.png`);
    if (existsSync(outPath)) {
      meta.push({ ...s, filename: `${s.name}.png`, ok: true, skipped: true });
      continue;
    }
    const url = `${BASE}/objectlab?object=${encodeURIComponent(s.id)}&light=${s.light}&lod=0&batch=${s.batch}`;
    try {
      await labPage.goto(url, { waitUntil: "domcontentloaded", timeout: 45000 });
      await labPage.waitForFunction(() => Boolean(window.__OBJECTLAB__?.ready), { timeout: 45000 });
      await labPage.waitForTimeout(700);
      await labPage.screenshot({ path: outPath, timeout: 60000 });
      meta.push({ ...s, filename: `${s.name}.png`, ok: true });
      console.log(`  [OK] ${s.name}.png`);
    } catch (e) {
      meta.push({ ...s, filename: `${s.name}.png`, ok: false, error: e.message.split("\n")[0] });
      console.error(`  [FAIL] ${s.name}: ${e.message.split("\n")[0]}`);
    }
  }
  await labPage.close();

  // 2) Live Jaipur city scenes (v020_smoke pattern)
  const cityPage = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  for (const s of CITY_SHOTS) {
    const outPath = path.join(OUT, `${s.name}.png`);
    if (existsSync(outPath)) {
      meta.push({ ...s, filename: `${s.name}.png`, ok: true, skipped: true });
      continue;
    }
    try {
      await cityPage.goto(`${BASE}/${s.q}`, { waitUntil: "domcontentloaded", timeout: 60000 });
      await cityPage.waitForTimeout(14000);
      await cityPage.screenshot({ path: outPath, timeout: 60000 });
      meta.push({ ...s, filename: `${s.name}.png`, ok: true });
      console.log(`  [OK] ${s.name}.png`);
    } catch (e) {
      meta.push({ ...s, filename: `${s.name}.png`, ok: false, error: e.message.split("\n")[0] });
      console.error(`  [FAIL] ${s.name}: ${e.message.split("\n")[0]}`);
    }
  }
  await cityPage.close();

  await browser.close();
  writeFileSync(path.join(OUT, "insitu-meta.json"), JSON.stringify(meta, null, 2) + "\n");
  console.log(`In-situ done: ${meta.filter((m) => m.ok).length}/${meta.length}`);
}

main().catch((e) => { console.error(e); process.exit(1); });
