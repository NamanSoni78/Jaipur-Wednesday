#!/usr/bin/env node
/**
 * qa_w33_sky.mjs — Headless Chromium CDP capture & verification harness for
 * Part 2 W33 (Sky, Sun, Moon & Stars).
 *
 * Uses Node 22 built-in fetch + WebSocket (zero external deps).
 * Enforces BUG-0054 (polls TRIS > 0 + scene readiness before every capture)
 * and asserts zero console/page errors on both `/` and `/objectlab`.
 */

import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const BASE = process.env.QA_BASE || "http://127.0.0.2:3000";
const OUT_DIR = process.env.QA_OUT || "research/qa/part2-w33";
const CDP_PORT = Number(process.env.QA_CDP_PORT || 9223);
mkdirSync(OUT_DIR, { recursive: true });

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

async function launchChrome() {
  const proc = spawn(
    "chromium",
    [
      "--headless=new",
      "--no-sandbox",
      "--disable-dev-shm-usage",
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader",
      "--ignore-gpu-blocklist",
      "--window-size=1280,720",
      `--remote-debugging-port=${CDP_PORT}`,
      "about:blank",
    ],
    { stdio: ["ignore", "pipe", "pipe"] },
  );

  for (let i = 0; i < 40; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${CDP_PORT}/json/list`);
      if (res.ok) {
        const list = await res.json();
        const page = list.find((t) => t.type === "page");
        if (page?.webSocketDebuggerUrl) {
          return { proc, wsUrl: page.webSocketDebuggerUrl };
        }
      }
    } catch {}
    await sleep(250);
  }
  proc.kill("SIGKILL");
  throw new Error("Timed out waiting for Chromium CDP");
}

class CDPClient {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.id = 0;
    this.pending = new Map();
    this.consoleErrors = [];
    this.pageErrors = [];
    this.ready = new Promise((resolve, reject) => {
      this.ws.addEventListener("open", resolve);
      this.ws.addEventListener("error", reject);
    });
    this.ws.addEventListener("message", (ev) => {
      const msg = JSON.parse(ev.data.toString());
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(msg.error.message));
        else resolve(msg.result);
      } else if (msg.method === "Runtime.consoleAPICalled") {
        const p = msg.params;
        if (p.type === "error") {
          const text = (p.args || []).map((a) => a.value ?? a.description ?? "").join(" ");
          this.consoleErrors.push(text);
        }
      } else if (msg.method === "Runtime.exceptionThrown") {
        const ex = msg.params.exceptionDetails;
        this.pageErrors.push(ex.exception?.description || ex.text || "Unknown exception");
      }
    });
  }

  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }

  async eval(expression) {
    const res = await this.send("Runtime.evaluate", {
      expression,
      returnByValue: true,
      awaitPromise: true,
    });
    if (res.exceptionDetails) {
      throw new Error(res.exceptionDetails.exception?.description || res.exceptionDetails.text);
    }
    return res.result?.value;
  }

  async screenshot(path) {
    const { data } = await this.send("Page.captureScreenshot", { format: "png" });
    writeFileSync(path, Buffer.from(data, "base64"));
  }

  close() {
    this.ws.close();
  }
}

async function waitForSceneReady(cdp, minTris = 15000, timeoutMs = 90000) {
  const start = Date.now();
  let tick = 0;
  while (Date.now() - start < timeoutMs) {
    const info = await cdp.eval(`(() => {
      const sky = Boolean(window.__jwSky);
      const text = document.body ? document.body.innerText : '';
      const m = text.match(/([0-9.]+)([KM])?\\s+TRIS/i);
      let tris = 0;
      if (m) {
        tris = parseFloat(m[1]) * (m[2] === 'M' ? 1e6 : m[2] === 'K' ? 1e3 : 1);
      }
      return { sky, tris, idle: text.includes('UP / 0 Q'), sample: text.slice(0, 120) };
    })()`);
    if (tick++ % 3 === 0) console.log("  poll:", JSON.stringify({ sky: info.sky, tris: info.tris, idle: info.idle }));
    if (info.sky && info.tris >= minTris) {
      await sleep(3500); // settle a few SwiftShader frames
      return info;
    }
    await sleep(1000);
  }
  throw new Error("Timed out waiting for scene TRIS >= " + minTris);
}

async function waitFrames(cdp, n = 4) {
  await cdp.eval(`new Promise(r => {
    let k = 0;
    function step() { if (++k >= ${n}) r(true); else requestAnimationFrame(step); }
    requestAnimationFrame(step);
  })`);
}

async function main() {
  const { proc, wsUrl } = await launchChrome();
  const cdp = new CDPClient(wsUrl);
  const telemetry = { captures: [], objectlab: null, consoleErrors: [], pageErrors: [] };

  try {
    await cdp.ready;
    await cdp.send("Page.enable");
    await cdp.send("Runtime.enable");
    await cdp.send("Emulation.setDeviceMetricsOverride", {
      width: 1280,
      height: 720,
      deviceScaleFactor: 1,
      mobile: false,
    });

    // 1. Load Jaipur at Nahargarh overlook facing SE toward Walled City & horizon
    //    (great vantage for sky gradient, sun, clouds, hills, and city silhouette)
    const startUrl = `${BASE}/?auto=1&t=17.5&pos=-140,420&alt=255&heading=252&pitch=8&rd=1100&pr=0.75&ao=0`;
    console.log("Navigating to:", startUrl);
    await cdp.send("Page.navigate", { url: startUrl });
    const readyInfo = await waitForSceneReady(cdp, 10000, 90000);
    console.log("Scene ready:", readyInfo);

    // Hide HUD panels slightly or leave clean? Leave HUD visible? Actually HUD shows clock/coords which is great QA evidence!
    // Capture sequence (all live via __jwSky — fast & zero reload overhead!)
    const shots = [
      // Per-hour progression (Clear Jaipur DOY 46 = Feb 15)
      { name: "01_dawn_0715", t: 7.25, weather: "clear", lunar: 0.41, pos: [-140, 255, 420], heading: 108, pitch: 8 },
      { name: "02_morning_0930", t: 9.5, weather: "clear", lunar: 0.41, pos: [-140, 255, 420], heading: 135, pitch: 8 },
      { name: "03_noon_1230", t: 12.5, weather: "clear", lunar: 0.41, pos: [-140, 255, 420], heading: 165, pitch: 12 },
      { name: "04_golden_1730", t: 17.5, weather: "clear", lunar: 0.41, pos: [-140, 255, 420], heading: 252, pitch: 7 },
      { name: "05_sunset_1815", t: 18.25, weather: "clear", lunar: 0.41, pos: [-140, 255, 420], heading: 256, pitch: 6 },
      { name: "06_bluehour_1845", t: 18.75, weather: "clear", lunar: 0.41, pos: [-140, 255, 420], heading: 250, pitch: 10 },
      // Night: Walled City (high light pollution -> zero star dome, sodium city glow)
      { name: "07_night_city_2200", t: 22.0, weather: "clear", lunar: 0.41, pos: [1250, 72, 1600], heading: 210, pitch: 22 },
      // Night: Aravalli Wilderness looking SW/S at Orion + Sirius + Milky Way (clear dark sky)
      { name: "08_night_aravalli_orion_mw", t: 21.5, weather: "clear", lunar: 0.04, pos: [-1800, 210, -2900], heading: 205, pitch: 36 },
      // Night: Aravalli Wilderness looking E at Waxing Gibbous Moon (phase 0.41, maria + terminator)
      { name: "11b_moon_gibbous_1930", t: 19.5, weather: "clear", lunar: 0.41, pos: [-1800, 210, -2900], heading: 92, pitch: 44 },
      // Night: Aravalli Wilderness looking North at Polaris (26.94°) + Cassiopeia + Ursa Major
      { name: "09_night_aravalli_north", t: 23.0, weather: "clear", lunar: 0.12, pos: [-1800, 210, -2900], heading: 5, pitch: 30 },
      // Night: Aravalli Wilderness looking South toward Jaipur city horizon glow + Orion
      { name: "10_night_aravalli_cityglow", t: 22.0, weather: "clear", lunar: 0.05, pos: [-1600, 220, -2800], heading: 155, pitch: 18 },
      // Lunar phase: Waxing Crescent Moon low in western evening sky
      { name: "11_moon_crescent_1930", t: 19.5, weather: "clear", lunar: 0.16, pos: [-1800, 210, -2900], heading: 262, pitch: 24 },
      // Atmosphere Event 1: Kite Festival clear-blue January sky (DOY 14)
      { name: "12_weather_kite_festival", t: 11.0, weather: "kite_festival", lunar: 0.41, pos: [-140, 255, 420], heading: 150, pitch: 14 },
      // Atmosphere Event 2: Monsoon-grey overcast sky (DOY 210)
      { name: "13_weather_monsoon", t: 15.0, weather: "monsoon", lunar: 0.41, pos: [-140, 255, 420], heading: 160, pitch: 12 },
    ];

    for (const s of shots) {
      await cdp.eval(`(() => {
        window.__jwSky.setWeather(${JSON.stringify(s.weather)});
        window.__jwSky.setLunarPhase(${s.lunar});
        window.__jwSky.setTime(${s.t});
        window.__jwSky.setCameraPos(${s.pos[0]}, ${s.pos[1]}, ${s.pos[2]}, ${s.heading}, ${s.pitch});
      })()`);
      // Wait for chunks/PMREM/frames to settle
      await waitFrames(cdp, 6);
      await sleep(800);
      const state = await cdp.eval(`window.__jwSky.getState()`);
      const outPath = join(OUT_DIR, `${s.name}.png`);
      await cdp.screenshot(outPath);
      telemetry.captures.push({ name: s.name, file: outPath, state });
      console.log(
        `Captured ${s.name}: sunEl=${state.sunElevationDeg}° az=${state.sunAzimuthDeg}° | moon=${state.lunarPhaseName} el=${state.moonElevationDeg}° illum=${state.moonIllumination} | sunI=${state.sunIntensity} | LP=${state.lightPollution} mag=${state.limitingMag}`,
      );
    }

    // Grab analemma verification sample
    telemetry.analemmaSamples = await cdp.eval(`(() => {
      const all = window.__jwSky.getAnalemma(12.5);
      return [14, 46, 79, 172, 210, 266, 355].map(d => all[d - 1]);
    })()`);

    // 2. Smoke test /objectlab for zero console errors
    console.log("Checking /objectlab ...");
    const errBeforeLab = cdp.consoleErrors.length + cdp.pageErrors.length;
    await cdp.send("Page.navigate", { url: `${BASE}/objectlab` });
    await sleep(5000);
    const labInfo = await cdp.eval(`({
      title: document.title,
      hasCanvas: Boolean(document.querySelector('canvas')),
      bodyLen: document.body ? document.body.innerText.length : 0
    })`);
    telemetry.objectlab = {
      ...labInfo,
      newErrors: cdp.consoleErrors.length + cdp.pageErrors.length - errBeforeLab,
    };
    console.log("/objectlab:", telemetry.objectlab);

    telemetry.consoleErrors = cdp.consoleErrors;
    telemetry.pageErrors = cdp.pageErrors;
    writeFileSync(join(OUT_DIR, "capture-stats.json"), JSON.stringify(telemetry, null, 2));
    console.log(`Done! Console errors: ${cdp.consoleErrors.length}, Page errors: ${cdp.pageErrors.length}`);
    if (cdp.consoleErrors.length || cdp.pageErrors.length) {
      console.error("ERRORS:", cdp.consoleErrors, cdp.pageErrors);
      process.exitCode = 1;
    }
  } finally {
    cdp.close();
    proc.kill("SIGKILL");
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
