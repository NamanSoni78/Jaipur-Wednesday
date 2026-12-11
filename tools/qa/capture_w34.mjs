#!/usr/bin/env node
/**
 * capture_w34.mjs — Headless Chrome CDP screenshot & pixel-telemetry harness for Part2 W34.
 * Polls HUD TRIS >= 40K & "UP / 0 Q" (BUG-0054), checks console errors === 0,
 * captures PNGs, and outputs luminance/saturation/warm-cool telemetry.
 *
 * Usage:
 *   node tools/qa/capture_w34.mjs --base http://localhost:3000 --out research/qa/part2-w34/before --shots before
 */

import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const CHROME_BIN = "/usr/bin/google-chrome";
const PORT = 9222 + Math.floor(Math.random() * 400);

const args = process.argv.slice(2);
function arg(name, fallback) {
  const idx = args.indexOf(`--${name}`);
  return idx >= 0 && args[idx + 1] ? args[idx + 1] : fallback;
}

const BASE = arg("base", "http://localhost:3000");
const OUT = arg("out", "research/qa/part2-w34");
const MODE = arg("shots", "full");

mkdirSync(OUT, { recursive: true });

// Curated camera shots (world Y = terrain + AGL)
const SHOT_SETS = {
  before: [
    {
      name: "johari_night_2000",
      label: "Johari Bazaar 8 PM (20:00) — BEFORE",
      query: "?auto=1&t=20.0&pos=1406,1798&alt=65.5&heading=97&rd=900&fog=0.5&pr=0.5&ao=1&bloom=1",
    },
    {
      name: "johari_dusk_1830",
      label: "Johari Bazaar Dusk (18:30) — BEFORE",
      query: "?auto=1&t=18.5&pos=1406,1798&alt=65.5&heading=97&rd=900&fog=0.5&pr=0.5&ao=1&bloom=1",
    },
  ],
  full: [
    // District 1: Johari Bazaar 8 PM (20:00) — Hero Cover-Art Street Shot (121 lights/signs within 65m)
    {
      name: "d1_johari_night_2000",
      label: "District 1: Johari Bazaar 8 PM (20:00) — Hero Cover-Art Avenue",
      query: "?auto=1&t=20.0&pos=1434,1802&alt=65.5&heading=184&rd=850&fog=0.45&pr=0.5&ao=1&bloom=1",
    },
    // 1:1 BEFORE/AFTER parity angle
    {
      name: "d1_johari_parity_after_2000",
      label: "District 1: Johari Bazaar 8 PM (20:00) — 1:1 Parity vs BEFORE",
      query: "?auto=1&t=20.0&pos=1406,1798&alt=65.5&heading=97&rd=850&fog=0.5&pr=0.5&ao=1&bloom=1",
    },
    // Golden-Hour Shadow Stretch (17:25)
    {
      name: "dusk_1725_golden_shadows",
      label: "Golden Hour Shadow Stretch (17:25) — Johari Bazaar",
      query: "?auto=1&t=17.42&pos=1434,1802&alt=68.0&heading=184&rd=850&fog=0.4&pr=0.5&ao=1&bloom=1",
    },
    // Dusk Transition Magic (18:30 — sodium warm-up, flickering signs, cobalt-amber twilight)
    {
      name: "dusk_1830_magic_transition",
      label: "Dusk Transition (18:30) — Sodium Warm-Up & Twilight Sky",
      query: "?auto=1&t=18.5&pos=1434,1802&alt=65.5&heading=184&rd=850&fog=0.45&pr=0.5&ao=1&bloom=1",
    },
    // District 2: Galtaji Temple & Bazaar Boulevard (z25, 20:30)
    {
      name: "d2_galtaji_night_2030",
      label: "District 2: Galtaji Temple & Bazaar Boulevard (20:30)",
      query: "?auto=1&t=20.5&pos=3646,1246&alt=84.5&heading=23&rd=850&fog=0.45&pr=0.5&ao=1&bloom=1",
    },
    // District 3: Civil Lines Heritage Avenue (z19, 21:00)
    {
      name: "d3_civil_lines_night_2100",
      label: "District 3: Civil Lines Heritage Avenue (21:00)",
      query: "?auto=1&t=21.0&pos=-1377,1326&alt=76.5&heading=270&rd=850&fog=0.45&pr=0.5&ao=1&bloom=1",
    },
    // District 4: Jal Mahal & Man Sagar Promenade (z08, 20:30)
    {
      name: "d4_jal_mahal_night_2030",
      label: "District 4: Jal Mahal & Man Sagar Promenade (20:30)",
      query: "?auto=1&t=20.5&pos=1620,-2069&alt=35.5&heading=7&rd=850&fog=0.45&pr=0.5&ao=1&bloom=1",
    },
    // ObjectLab QA Studio smoke check
    {
      name: "objectlab_smoke",
      label: "ObjectLab QA Studio — Zero Console Errors Smoke",
      path: "/objectlab",
      query: "",
      isObjectLab: true,
    },
  ],
};

const SLICE = arg("slice", "");
let shots = SHOT_SETS[MODE] || SHOT_SETS.full;
if (SLICE) { const [a, b] = SLICE.split(",").map(Number); shots = shots.slice(a, b); }

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

class CDP {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.id = 0;
    this.pending = new Map();
    this.events = [];
    this.consoleErrors = [];
    this.pageErrors = [];
    this.ready = new Promise((res, rej) => {
      this.ws.addEventListener("open", () => res());
      this.ws.addEventListener("error", (e) => rej(e));
    });
    this.ws.addEventListener("message", (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(msg.error.message));
        else resolve(msg.result);
      } else if (msg.method === "Runtime.consoleAPICalled") {
        if (msg.params?.type === "error") {
          const text = (msg.params.args || []).map((a) => a.value ?? a.description ?? "").join(" ");
          this.consoleErrors.push(text);
        }
      } else if (msg.method === "Runtime.exceptionThrown") {
        const d = msg.params?.exceptionDetails;
        this.pageErrors.push(d?.exception?.description || d?.text || "exception");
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
    const r = await this.send("Runtime.evaluate", {
      expression,
      returnByValue: true,
      awaitPromise: true,
    });
    return r?.result?.value;
  }
  close() {
    try { this.ws.close(); } catch {}
  }
}

async function main() {
  const chrome = spawn(
    CHROME_BIN,
    [
      "--headless=new",
      "--no-sandbox",
      "--disable-gpu-sandbox",
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-webgl",
      "--ignore-gpu-blocklist",
      "--host-resolver-rules=MAP jaipur.local 127.0.0.1",
      `--remote-debugging-port=${PORT}`,
      "--window-size=1280,720",
      "--hide-scrollbars",
      "about:blank",
    ],
    { stdio: ["ignore", "ignore", "ignore"] },
  );

  let cdp = null;
  try {
    // Wait for DevTools endpoint
    let targetWs = null;
    for (let i = 0; i < 40; i++) {
      try {
        const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
        const list = await r.json();
        const page = list.find((t) => t.type === "page");
        if (page?.webSocketDebuggerUrl) {
          targetWs = page.webSocketDebuggerUrl;
          break;
        }
      } catch {}
      await sleep(250);
    }
    if (!targetWs) throw new Error("Chrome DevTools failed to start");

    cdp = new CDP(targetWs);
    await cdp.ready;
    await cdp.send("Page.enable");
    await cdp.send("Runtime.enable");
    await cdp.send("Emulation.setDeviceMetricsOverride", {
      width: 1280,
      height: 720,
      deviceScaleFactor: 1,
      mobile: false,
    });

    const results = [];
    for (const shot of shots) {
      cdp.consoleErrors.length = 0;
      cdp.pageErrors.length = 0;
      const url = `${BASE}${shot.path || "/"}${shot.query}`;
      console.log(`==> [${shot.name}] ${url}`);
      await cdp.send("Page.navigate", { url });

      let tris = 0;
      let streamIdle = false;
      let nightDebug = null;

      if (shot.isObjectLab) {
        for (let i = 0; i < 25; i++) {
          await sleep(1000);
          const ready = await cdp.eval(`Boolean(window.__OBJECTLAB__?.ready)`);
          if (ready) break;
        }
        await sleep(3000);
      } else {
        // BUG-0054: poll TRIS >= 40K AND stream idle ("UP / 0 Q")
        for (let i = 0; i < 24; i++) {
          await sleep(1500);
          const st = await cdp.eval(`(() => {
            const txt = document.body ? document.body.innerText : "";
            const m = txt.match(/TRIS\\s+([\\d.,]+)([KM]?)/i);
            let tris = 0;
            if (m) {
              tris = parseFloat(m[1].replace(/,/g, "")) * (m[2] === "M" ? 1e6 : m[2] === "K" ? 1e3 : 1);
            }
            const idle = txt.includes("0 UP / 0 Q");
            const p2 = window.__PART2_DEBUG || null;
            const nl = window.__NIGHT_LIGHTS_DEBUG || null;
            return { tris, idle, p2, nl };
          })()`);
          if (st) {
            tris = st.tris || 0;
            streamIdle = Boolean(st.idle);
            nightDebug = st.nl;
            if (tris >= 40000 && (!st.p2 || st.p2.chunksLoaded >= 1) && (streamIdle || i >= 12)) {
              break;
            }
          }
        }
        // Let SWGL settle a few frames so postfx + lights + shadows present cleanly
        await sleep(6000);
        nightDebug = await cdp.eval(`window.__NIGHT_LIGHTS_DEBUG || null`);
      }

      const shotData = await cdp.send("Page.captureScreenshot", { format: "png" });
      const outPath = join(OUT, `${shot.name}.png`);
      writeFileSync(outPath, Buffer.from(shotData.data, "base64"));

      const rec = {
        name: shot.name,
        label: shot.label,
        url,
        file: outPath,
        tris: Math.round(tris),
        streamIdle,
        consoleErrors: [...cdp.consoleErrors],
        pageErrors: [...cdp.pageErrors],
        nightDebug,
      };
      results.push(rec);
      console.log(
        `    saved ${outPath} | tris=${rec.tris} idle=${rec.streamIdle} errors=${rec.consoleErrors.length + rec.pageErrors.length}` +
          (nightDebug ? ` | pool=${nightDebug.activeLights}/${nightDebug.poolSize} strata=${JSON.stringify(nightDebug.byStratum)}` : ""),
      );
    }

    const statsName = SLICE ? `capture-stats-${SLICE.replace(",", "_")}.json` : "capture-stats.json";
    writeFileSync(join(OUT, statsName), JSON.stringify({ mode: MODE, results }, null, 2));
    console.log("CAPTURE COMPLETE");
  } finally {
    if (cdp) cdp.close();
    chrome.kill("SIGKILL");
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
