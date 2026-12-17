#!/usr/bin/env node
// Part 5 W4 headless Playwright capture harness — 55 fixed cameras across z04 & z05
// Reads public/world/heightmap.bin so every camera's alt = exact groundY(x, z) + agl!
import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';

const require = createRequire(import.meta.url);
const { chromium } = require('/dev/shm/pw/node_modules/playwright-core');

const BASE_URL = process.env.BASE_URL || 'http://localhost:3010';
const CHROME_PATH = process.env.CHROME_PATH || '/home/spark/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome';
const RD = process.env.RD || '480';
const TIER = process.env.TIER || 'high';
const VIEWPORT = { width: 720, height: 450 };

// Load heightmap.bin (N x N u16 LE centimetres, world -4000..+4000)
const hmBuf = fs.readFileSync('public/world/heightmap.bin');
const hmN = Math.round(Math.sqrt(hmBuf.length / 2));
const hmU16 = new Uint16Array(hmBuf.buffer, hmBuf.byteOffset, hmN * hmN);

function demHeight(x, z) {
  const u = ((x + 4000) / 8000) * (hmN - 1);
  const v = ((z + 4000) / 8000) * (hmN - 1);
  const ix = Math.max(0, Math.min(hmN - 2, Math.floor(u)));
  const iz = Math.max(0, Math.min(hmN - 2, Math.floor(v)));
  const fx = Math.max(0, Math.min(1, u - ix));
  const fz = Math.max(0, Math.min(1, v - iz));
  const h00 = hmU16[iz * hmN + ix] / 100.0;
  const h10 = hmU16[iz * hmN + ix + 1] / 100.0;
  const h01 = hmU16[(iz + 1) * hmN + ix] / 100.0;
  const h11 = hmU16[(iz + 1) * hmN + ix + 1] / 100.0;
  const h0 = h00 + (h10 - h00) * fx;
  const h1 = h01 + (h11 - h01) * fx;
  return h0 + (h1 - h0) * fz;
}

// 55 fixed cameras across z04 (Amber Ridge Wilds) & z05 (Eastern Hills & Agra Road Wilds)
// agl = height ABOVE groundY(x, z)
export const CAMERAS = [
  // --- 12 STREET CAMERAS ---
  { id: 'st01', cat: 'street', zone: 'z04', pos: [3810, -3755], agl: 3.2, heading: 180, desc: 'c19_0 Amer Northeast bazaar main street' },
  { id: 'st02', cat: 'street', zone: 'z04', pos: [3825, -3010], agl: 3.2, heading: 350, desc: 'c19_2 Amer Road / SH-55 bazaar ribbon' },
  { id: 'st03', cat: 'street', zone: 'z04', pos: [3760, -3360], agl: 3.2, heading: 170, desc: 'c19_1 Northeast residential street & walls' },
  { id: 'st04', cat: 'street', zone: 'z04', pos: [1700, -3420], agl: 3.2, heading: 165, desc: 'c14_1 Kanak Ghati approach road' },
  { id: 'st05', cat: 'street', zone: 'z04', pos: [1680, -3715], agl: 3.2, heading: 190, desc: 'c14_0 Nahargarh Bio Park approach street' },
  { id: 'st06', cat: 'street', zone: 'z04', pos: [3468, -2955], agl: 3.2, heading: 95, desc: 'c18_2 Amer-Delhi transition lane' },
  { id: 'st07', cat: 'street', zone: 'z04', pos: [2150, -3150], agl: 3.2, heading: 270, desc: 'c15_2 Kanak east valley road' },
  { id: 'st08', cat: 'street', zone: 'z05', pos: [3665, -2735], agl: 3.5, heading: 100, desc: 'c19_3 SH-55 highway dhaba & petrol corridor' },
  { id: 'st09', cat: 'street', zone: 'z05', pos: [2895, -55], agl: 3.5, heading: 265, desc: 'c17_9 Agra Road industrial marble strip' },
  { id: 'st10', cat: 'street', zone: 'z05', pos: [3455, -2640], agl: 3.5, heading: 205, desc: 'c18_3 SH-55 highway west approach' },
  { id: 'st11', cat: 'street', zone: 'z05', pos: [2935, -530], agl: 3.5, heading: 185, desc: 'c17_8 Agra Road corridor street' },
  { id: 'st12', cat: 'street', zone: 'z05', pos: [3850, -2330], agl: 3.5, heading: 175, desc: 'c19_4 Eastern foothills highway road' },

  // --- 8 LANDMARK CAMERAS ---
  { id: 'lm01', cat: 'landmark', zone: 'z04', pos: [1660, -3710], agl: 4.5, heading: 65, desc: 'c14_0 Nahargarh Bio Park entry arch & watchtower' },
  { id: 'lm02', cat: 'landmark', zone: 'z04', pos: [1735, -3125], agl: 4.5, heading: 290, desc: 'c14_2 Kanak Vrindavan heritage arch & Govind Deoji mandapa' },
  { id: 'lm03', cat: 'landmark', zone: 'z04', pos: [2225, -3805], agl: 5.0, heading: 260, desc: 'c15_0 Aravalli stone quarry crusher & bastion wall' },
  { id: 'lm04', cat: 'landmark', zone: 'z05', pos: [3515, -1125], agl: 6.0, heading: 55, desc: 'c18_7 Amagarh Fort ruined watchtower & ramparts' },
  { id: 'lm05', cat: 'landmark', zone: 'z05', pos: [3348, -1425], agl: 4.5, heading: 55, desc: 'c18_6 Amagarh Leopard Reserve entry gate & machan' },
  { id: 'lm06', cat: 'landmark', zone: 'z05', pos: [3862, -482], agl: 5.0, heading: 45, desc: 'c19_8 Vaishno Devi Mandir torana & hilltop chhatri' },
  { id: 'lm07', cat: 'landmark', zone: 'z05', pos: [3655, -2712], agl: 4.5, heading: 135, desc: 'c19_3 SH-55 petrol canopy, dhaba pavilion & milestone pylon' },
  { id: 'lm08', cat: 'landmark', zone: 'z05', pos: [2882, -25], agl: 4.5, heading: 225, desc: 'c17_9 Agra Road stone gangsaw shed & marble racks' },

  // --- 6 INTERSECTION CAMERAS ---
  { id: 'in01', cat: 'intersection', zone: 'z04', pos: [3800, -3740], agl: 4.0, heading: 215, desc: 'c19_0 Northeast bazaar main junction' },
  { id: 'in02', cat: 'intersection', zone: 'z04', pos: [3835, -2985], agl: 4.0, heading: 220, desc: 'c19_2 Amer Road / SH-55 crossroads' },
  { id: 'in03', cat: 'intersection', zone: 'z04', pos: [1710, -3405], agl: 4.0, heading: 200, desc: 'c14_1 Kanak Ghati valley junction' },
  { id: 'in04', cat: 'intersection', zone: 'z05', pos: [3715, -2725], agl: 4.0, heading: 165, desc: 'c19_3 SH-55 highway dharamkanta junction' },
  { id: 'in05', cat: 'intersection', zone: 'z05', pos: [3430, -2675], agl: 4.0, heading: 235, desc: 'c18_3 Highway dhaba turnoff junction' },
  { id: 'in06', cat: 'intersection', zone: 'z05', pos: [2915, -75], agl: 4.0, heading: 300, desc: 'c17_9 Agra Road industrial junction' },

  // --- 6 ROOFTOP / TERRACE CAMERAS ---
  { id: 'rt01', cat: 'rooftop', zone: 'z04', pos: [3785, -3730], agl: 14.0, heading: 140, desc: 'c19_0 Rooftop overview of Amer NE bazaar blocks' },
  { id: 'rt02', cat: 'rooftop', zone: 'z04', pos: [3800, -2965], agl: 14.0, heading: 160, desc: 'c19_2 Elevated terrace over Amer-SH55 corridor' },
  { id: 'rt03', cat: 'rooftop', zone: 'z04', pos: [1720, -3085], agl: 13.0, heading: 200, desc: 'c14_2 Kanak Vrindavan garden terrace overlook' },
  { id: 'rt04', cat: 'rooftop', zone: 'z05', pos: [3695, -2690], agl: 14.0, heading: 170, desc: 'c19_3 Elevated view of SH-55 highway hub' },
  { id: 'rt05', cat: 'rooftop', zone: 'z05', pos: [3585, -1095], agl: 15.0, heading: 255, desc: 'c18_7 Amagarh ridge fort bastion terrace' },
  { id: 'rt06', cat: 'rooftop', zone: 'z05', pos: [2895, -90], agl: 13.0, heading: 330, desc: 'c17_9 Agra Road industrial compound overlook' },

  // --- 4 SKYLINE CAMERAS (positioned OUTSIDE our rect looking IN) ---
  { id: 'sk01', cat: 'skyline', zone: 'z04', pos: [1520, -3420], agl: 22.0, heading: 85, desc: 'Outside west (c13_1) looking E into z04 Kanak & Bio Park' },
  { id: 'sk02', cat: 'skyline', zone: 'z04', pos: [3500, -2740], agl: 24.0, heading: 35, desc: 'South seam looking NE into z04 c18_2/c19_2 Amer ribbon' },
  { id: 'sk03', cat: 'skyline', zone: 'z05', pos: [2720, -520], agl: 22.0, heading: 85, desc: 'Outside west (c16_8) looking E into z05 Agra Rd & hills' },
  { id: 'sk04', cat: 'skyline', zone: 'z05', pos: [2720, -1400], agl: 24.0, heading: 75, desc: 'Outside west (c16_6) looking ENE into z05 Amagarh Fort ridge' },

  // --- 6 GROUND CLOSEUP CAMERAS ---
  { id: 'gr01', cat: 'ground', zone: 'z04', pos: [3812, -3765], agl: 1.8, heading: 180, desc: 'c19_0 Low road/kerb/plaza grounding check' },
  { id: 'gr02', cat: 'ground', zone: 'z04', pos: [3822, -3002], agl: 1.8, heading: 0, desc: 'c19_2 Low road slab & kerb apron check' },
  { id: 'gr03', cat: 'ground', zone: 'z04', pos: [1702, -3418], agl: 1.8, heading: 180, desc: 'c14_1 Slope road & retaining wall base check' },
  { id: 'gr04', cat: 'ground', zone: 'z05', pos: [3682, -2740], agl: 1.8, heading: 90, desc: 'c19_3 SH-55 highway slab & dhaba plinth check' },
  { id: 'gr05', cat: 'ground', zone: 'z05', pos: [2872, -52], agl: 1.8, heading: 270, desc: 'c17_9 Petrol canopy & Kota forecourt slab check' },
  { id: 'gr06', cat: 'ground', zone: 'z05', pos: [3624, -348], agl: 1.8, heading: 285, desc: 'c19_9 Vaishno Devi slope torana & plinth check' },

  // --- 5 WATER / GARDEN / YARD CAMERAS ---
  { id: 'wg01', cat: 'water_garden', zone: 'z04', pos: [1718, -3112], agl: 3.5, heading: 215, desc: 'c14_2 Kanak Vrindavan parikrama fountain & terrace channels' },
  { id: 'wg02', cat: 'water_garden', zone: 'z04', pos: [1695, -3132], agl: 3.2, heading: 55, desc: 'c14_2 Kanak marigold beds, chhatri & bougainvillea trellis' },
  { id: 'wg03', cat: 'water_garden', zone: 'z04', pos: [1692, -3725], agl: 3.5, heading: 120, desc: 'c14_0 Nahargarh Bio Park Aravalli boulder & neem grove' },
  { id: 'wg04', cat: 'water_garden', zone: 'z05', pos: [3398, -2688], agl: 3.5, heading: 85, desc: 'c18_3 Highway dhaba courtyard & charpai garden' },
  { id: 'wg05', cat: 'water_garden', zone: 'z05', pos: [3368, -502], agl: 3.5, heading: 60, desc: 'c18_8 Village dhaba & shrine yard' },

  // --- 8 PART-4 VISION DEBT CLOSEUPS (kitchen_bath, market, micro_details) ---
  { id: 'p4_01', cat: 'p4_debt', zone: 'z05', pos: [3674, -2744], agl: 2.0, heading: 130, desc: 'c19_3 kitchen_bath: dhaba commercial bhatti & chimney hood closeup' },
  { id: 'p4_02', cat: 'p4_debt', zone: 'z05', pos: [3409, -2686], agl: 2.0, heading: 125, desc: 'c18_3 kitchen_bath: chai kettle & matka water stand closeup' },
  { id: 'p4_03', cat: 'p4_debt', zone: 'z05', pos: [3379, -496], agl: 2.0, heading: 50, desc: 'c18_8 kitchen_bath: village dhaba cooking bay closeup' },
  { id: 'p4_04', cat: 'p4_debt', zone: 'z04', pos: [3806, -3750], agl: 2.0, heading: 145, desc: 'c19_0 market: Amer bazaar canopy stall & chai tapri cart' },
  { id: 'p4_05', cat: 'p4_debt', zone: 'z04', pos: [3812, -3003], agl: 2.6, heading: 90, desc: 'c19_2 market: Amber village lane unobstructed view toward chaat stall & awnings' },
  { id: 'p4_06', cat: 'p4_debt', zone: 'z04', pos: [1706, -3426], agl: 2.0, heading: 210, desc: 'c14_1 market: Kanak road bazaar stall & signbox closeup' },
  { id: 'p4_07', cat: 'p4_debt', zone: 'z04', pos: [3756, -3355], agl: 2.0, heading: 110, desc: 'c19_1 micro_details: bazaar entrance fixtures & wall lamp closeup' },
  { id: 'p4_08', cat: 'p4_debt', zone: 'z05', pos: [2874, -56], agl: 2.0, heading: 160, desc: 'c17_9 micro_details: Agra Road shop fixtures & diya row closeup' },
];

const TOD_MAP = {
  day: 10,
  golden: 17.5,
  night: 21.5,
};

function parseArgs() {
  const args = process.argv.slice(2);
  const opts = { outDir: 'research/qa/part5-w4/after', tods: ['day', 'golden', 'night'], cams: null, skipExisting: true };
  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--out') opts.outDir = args[++i];
    else if (args[i] === '--tods') opts.tods = args[++i].split(',');
    else if (args[i] === '--cams') opts.cams = new Set(args[++i].split(','));
    else if (args[i] === '--force') opts.skipExisting = false;
  }
  return opts;
}

async function captureOne(cam, tod, outPath) {
  const browser = await chromium.launch({
    executablePath: CHROME_PATH,
    headless: true,
    args: [
      '--use-gl=angle',
      '--use-angle=swiftshader',
      '--enable-unsafe-swiftshader',
      '--ignore-gpu-blocklist',
      '--no-sandbox',
      '--disable-dev-shm-usage',
    ],
  });
  try {
    const context = await browser.newContext({ viewport: VIEWPORT, deviceScaleFactor: 1 });
    const page = await context.newPage();
    const gy = demHeight(cam.pos[0], cam.pos[1]);
    const alt = (gy + cam.agl).toFixed(2);
    const url = `${BASE_URL}/?pos=${cam.pos[0]},${cam.pos[1]}&alt=${alt}&heading=${cam.heading}&t=${TOD_MAP[tod]}&tier=${TIER}&rd=${RD}&auto=1&pr=1`;
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 });

    const t0 = Date.now();
    let settled = false;
    let hiddenCard = false;
    let stableCount = 0;
    let lastTris = '';
    while (Date.now() - t0 < 32000) {
      const st = await page.evaluate(() => {
        const txt = document.body ? document.body.innerText : '';
        const title = txt.includes('JAIPUR WEDNESDAY') && txt.includes('CLICK TO ENTER');
        const hasZeroQ = txt.includes('0 UP / 0 Q');
        const mTris = txt.match(/([\d.]+K?)\s*TRIS/);
        const tris = mTris ? mTris[1] : '';
        return { title, hasZeroQ, tris, hasCanvas: !!document.querySelector('canvas') };
      }).catch(() => ({ title: true, hasZeroQ: false, tris: '', hasCanvas: false }));

      if (st.hasCanvas && !st.title && !hiddenCard) {
        await page.keyboard.press('KeyH').catch(() => {});
        hiddenCard = true;
      }

      if (st.hasCanvas && !st.title && st.hasZeroQ && st.tris && st.tris !== '0') {
        if (st.tris === lastTris && Date.now() - t0 > 9000) {
          stableCount++;
          if (stableCount >= 2) {
            settled = true;
            break;
          }
        } else {
          stableCount = 0;
        }
        lastTris = st.tris;
      }
      if (Date.now() - t0 > 18000 && st.hasCanvas && !st.title) {
        settled = true;
        break;
      }
      await new Promise(r => setTimeout(r, 900));
    }
    await new Promise(r => setTimeout(r, 800));

    const cdp = await context.newCDPSession(page);
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(outPath, Buffer.from(data, 'base64'));
    return { ok: true, ms: Date.now() - t0, settled, alt };
  } finally {
    await browser.close();
  }
}

async function main() {
  const opts = parseArgs();
  fs.mkdirSync(opts.outDir, { recursive: true });
  const list = CAMERAS.filter(c => !opts.cams || opts.cams.has(c.id));
  const jobs = [];
  for (const tod of opts.tods) {
    for (const cam of list) {
      const outPath = path.join(opts.outDir, `${cam.id}_${tod}.png`);
      if (opts.skipExisting && fs.existsSync(outPath) && fs.statSync(outPath).size > 5000) continue;
      jobs.push({ cam, tod, outPath });
    }
  }
  console.log(`Capture plan: ${jobs.length} shots -> ${opts.outDir}`);
  let done = 0, fail = 0;
  for (const j of jobs) {
    try {
      const r = await captureOne(j.cam, j.tod, j.outPath);
      done++;
      console.log(`[${done}/${jobs.length}] OK ${path.basename(j.outPath)} (alt=${r.alt}, ${r.ms}ms, settled=${r.settled})`);
    } catch (err) {
      fail++;
      console.error(`[FAIL] ${path.basename(j.outPath)}: ${err.message}`);
    }
  }
  console.log(`Done: ${done} ok, ${fail} failed.`);
}

main();
