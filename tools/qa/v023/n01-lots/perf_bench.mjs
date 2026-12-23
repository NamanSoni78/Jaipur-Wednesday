// 5x repeated warm perf benchmark comparing baseline (3155) vs final (3161)
// across 2 affected scenes (hillside__alley, north_lots__pair) + 1 control (brass_lane__kits)
// on both high and potato tiers under identical warm protocol (pr=1, rd=800, seed 0x4a575022).
import { createRequire } from "node:module";
import { writeFileSync } from "node:fs";
import { buildGrid } from "../poses.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("/tmp/pw/node_modules/playwright");

const BASE = process.env.BASE || "http://127.0.0.1:3155";
const CAND = process.env.CAND || "http://127.0.0.1:3161";
const CHROME = process.env.CHROMIUM_PATH || "/tmp/pw-browsers/chromium-1260/chrome-linux64/chrome";
const RUNS = Number(process.env.RUNS || 5);
const OUT = process.env.OUT || "research/qa/part6-w7/n01-lots/perf.json";

const TARGETS = [
  { loc: "hillside", pose: "alley", role: "affected" },
  { loc: "north_lots", pose: "pair", role: "affected" },
  { loc: "brass_lane", pose: "kits", role: "control" },
];
const TIERS = (process.env.TIERS || "high,potato").split(",");

function median(arr) {
  const s = [...arr].sort((a, b) => a - b);
  const m = Math.floor(s.length / 2);
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}

async function tick(page, n) {
  await page.evaluate(
    (count) =>
      new Promise((resolve) => {
        let left = count;
        const step = () => {
          if (--left <= 0) resolve();
          else requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
      }),
    n,
  );
}

async function measureBuildTier(browser, baseUrl, tier, shots) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  let pageErrors = 0;
  page.on("pageerror", () => pageErrors++);

  const first = shots[0];
  const url = `${baseUrl}/?auto=1&pos=${encodeURIComponent(`${first.x},${first.z}`)}&alt=${first.y}&heading=${first.heading}&pitch=${first.pitch}&tier=${tier}&t=${first.t}&pr=1&rd=800&doy=46&lunar=0.41`;
  await page.goto(url, { waitUntil: "domcontentloaded", timeout: 120000 });

  await page.waitForFunction(
    () => {
      const s = window.__ENGINE_STATS;
      const p2 = window.__PART2_STATS || window.__PART2_DEBUG;
      return !!(window.__jwSky && s && s.drawCalls > 0 && (!p2 || p2.pendingBuilds === 0));
    },
    undefined,
    { timeout: 240000, polling: 500 },
  );

  const out = new Map();
  for (const shot of shots) {
    await page.evaluate(
      ({ x, y, z, heading, pitch, t }) => {
        const sky = window.__jwSky;
        sky.setLifeTime?.(12);
        sky.setTime(t);
        if (typeof sky.refreshEnv === "function") sky.refreshEnv();
        sky.setCameraPos(x, y, z, heading, pitch);
      },
      shot,
    );
    await tick(page, 2);
    // Wait for any newly streamed chunks after camera move
    await page.waitForFunction(
      () => {
        const p2 = window.__PART2_STATS || window.__PART2_DEBUG;
        return !p2 || p2.pendingBuilds === 0;
      },
      undefined,
      { timeout: 120000, polling: 250 },
    );
    // Warmup 2 steady frames (matches capture.mjs BENCH=1)
    await tick(page, 2);

    const samples = [];
    for (let i = 0; i < RUNS; i++) {
      const t0 = Date.now();
      await tick(page, 1);
      const ms = Date.now() - t0;
      const stats = await page.evaluate(() => ({
        draws: window.__ENGINE_STATS?.drawCalls ?? null,
        tris: window.__ENGINE_STATS?.triangles ?? null,
      }));
      samples.push({ ms, draws: stats.draws, tris: stats.tris });
    }
    out.set(`${shot.location}__${shot.pose}`, {
      samples,
      medMs: +median(samples.map((s) => s.ms)).toFixed(1),
      medDraws: median(samples.map((s) => s.draws ?? 0)),
      medTris: median(samples.map((s) => s.tris ?? 0)),
      pageErrors,
    });
  }

  await ctx.close();
  return out;
}

const grid = buildGrid({ corridors: true });
const shotsByKey = new Map(
  grid.flatMap((g) => g.shots).filter((s) => s.slot === "day").map((s) => [`${s.location}/${s.pose}/${s.preset}`, s]),
);

const browser = await chromium.launch({
  executablePath: CHROME,
  headless: false,
  args: [
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--enable-webgl",
    "--ignore-gpu-blocklist",
    "--use-gl=angle",
    "--use-angle=gl",
    "--enable-unsafe-swiftshader",
    "--disable-software-rasterizer",
  ],
});

const results = [];
try {
  for (const tier of TIERS) {
    const shots = TARGETS.map((t) => shotsByKey.get(`${t.loc}/${t.pose}/high`));
    console.log(`=== Benchmarking tier=${tier} (BASE ${BASE}) ===`);
    const baseMap = await measureBuildTier(browser, BASE, tier, shots);
    console.log(`=== Benchmarking tier=${tier} (CAND ${CAND}) ===`);
    const candMap = await measureBuildTier(browser, CAND, tier, shots);
    for (const tgt of TARGETS) {
      const key = `${tgt.loc}__${tgt.pose}`;
      const base = baseMap.get(key);
      const cand = candMap.get(key);
      const drawPct = base.medDraws ? +(((cand.medDraws - base.medDraws) / base.medDraws) * 100).toFixed(2) : 0;
      const triPct = base.medTris ? +(((cand.medTris - base.medTris) / base.medTris) * 100).toFixed(2) : 0;
      const msPct = base.medMs ? +(((cand.medMs - base.medMs) / base.medMs) * 100).toFixed(2) : 0;
      const row = { scene: key, role: tgt.role, tier, runs: RUNS, base, cand, drawPct, triPct, msPct };
      results.push(row);
      console.log(
        `${tier.padEnd(6)} ${key.padEnd(18)} | draws: ${base.medDraws}->${cand.medDraws} (${drawPct}%) | tris: ${base.medTris}->${cand.medTris} (${triPct}%) | medMs: ${base.medMs}->${cand.medMs} (${msPct}%) | err: ${base.pageErrors}/${cand.pageErrors}`,
      );
    }
    writeFileSync(OUT, JSON.stringify({ runs: RUNS, baseUrl: BASE, candUrl: CAND, results }, null, 2) + "\n");
  }
} finally {
  await browser.close();
}

console.log(`Wrote ${OUT}`);
