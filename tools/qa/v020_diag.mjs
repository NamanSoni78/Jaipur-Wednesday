#!/usr/bin/env node
/** Single-page shader error diagnosis */
import { chromium } from "playwright";
const browser = await chromium.launch({ headless: true, args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox"] });
const page = await (await browser.newContext({ viewport: { width: 960, height: 540 } })).newPage();
const errs = [];
page.on("console", (m) => { if (m.type() === "error") errs.push(m.text()); });
page.on("pageerror", (e) => errs.push("PAGE: " + String(e)));
await page.goto("http://localhost:3141/?auto=1&t=20.0&pos=1434,1802&alt=65&heading=97&rd=850&pr=1", { waitUntil: "domcontentloaded", timeout: 60000 });
await page.waitForTimeout(15000);
console.log("ERRORS CAPTURED:", errs.length);
for (const e of errs) console.log("-----\n" + e.slice(0, 1200));
await browser.close();
