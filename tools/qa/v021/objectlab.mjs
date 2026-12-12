import { chromium } from "playwright";
import { readdirSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
const dir = process.env.LAB || "research/qa/plan3/objectlab";
const base = process.env.BASE || "http://localhost:3000";
const gold = readdirSync("public/assets/objects/catalog/samples")
  .filter((s) => s.endsWith(".json"))
  .sort()
  .map((n) => n.slice(0, -5));
mkdirSync(dir, { recursive: true });
const browser = await chromium.launch({
  headless: true,
  args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox"],
});
let count = 0,
  fail = 0;
for (const light of ["day", "golden", "night"]) {
  for (const [index, object] of gold.entries()) {
    for (const lod of process.env.CHECK ? [0] : [0, 1, 2]) {
      const params = { object, light, lod, refcube: 1, batch: process.env.CHECK ? 1 : 16 };
      const path = dir + "/" + light + "-" + index + "-" + lod;
      if (existsSync(path + ".json")) continue;
      const ctx = await browser.newContext({ viewport: { width: 1000, height: 600 } });
      const page = await ctx.newPage();
      const errors = [];
      page.on("pageerror", (e) => errors.push(e.message));
      page.on("console", (m) => {
        if (m.type() === "error") errors.push(m.text().slice(0, 256));
      });
      let stats;
      try {
        await page.goto(base + "/objectlab?" + new URLSearchParams(params), {
          waitUntil: "domcontentloaded",
          timeout: 60000,
        });
        await page.waitForFunction(
          ({ batch, lod }) => {
            const lab = window.__OBJECTLAB__;
            return (
              lab?.ready &&
              lab.stats?.instances === batch &&
              lab.stats.effectiveLod === lod &&
              lab.stats.tris > 0
            );
          },
          params,
          { timeout: 60000 },
        );
        stats = await page.evaluate(() => window.__OBJECTLAB__.stats);
        await page.addStyleTag({ content: "nextjs-portal,.lab-controls{visibility:hidden!important}" });
        await page.locator(".lab-viewport canvas").screenshot({ path: path + ".png", timeout: 30000 });
      } catch (e) {
        errors.push(String(e));
      }
      await ctx.close();
      count++;
      if (errors.length) fail++;
      console.log(count, object, light, lod, stats?.tris, errors);
      writeFileSync(path + ".json", JSON.stringify({ params, stats, errors }));
      if (fail > 3) process.exit(1);
    }
  }
}
await browser.close();
console.log({ count, fail });
process.exitCode = fail ? 1 : 0;
