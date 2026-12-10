#!/usr/bin/env node
/**
 * w9_uv_all.js — W9 QA wrapper: run the UV harness over ALL 400 chunks
 * (the stock harness checks one chunk per invocation; the fleet gate wants
 * 400/400 PASS). Also prints per-chunk failures and a final summary.
 *
 * Usage: node scripts/qa/w9_uv_all.js [all|a9]
 *   all = 400 chunks, a9 = the 45 chunks of area a9 (i17-19 x j5-19)
 */
"use strict";
const { spawnSync } = require("node:child_process");
const path = require("node:path");

const ROOT = path.join(__dirname, "..", "..");
const MODE = process.argv[2] === "a9" ? "a9" : "all";

const targets = [];
if (MODE === "all") {
  for (let i = 0; i < 20; i++) for (let j = 0; j < 20; j++) targets.push([i, j]);
} else {
  for (let i = 17; i <= 19; i++) for (let j = 5; j <= 19; j++) targets.push([i, j]);
}

let pass = 0;
const failures = [];
for (const [i, j] of targets) {
  const r = spawnSync(
    process.execPath,
    [path.join(ROOT, "scripts", "qa", "test_worker_uvs.js"), String(i), String(j), "1"],
    { encoding: "utf8" },
  );
  const ok = r.status === 0;
  if (ok) pass++;
  else {
    const tail = (r.stdout || r.stderr || "").split("\n").filter(Boolean).slice(-3).join(" | ");
    failures.push(`c${i}_${j}: ${tail}`);
  }
  if ((pass + failures.length) % 50 === 0) {
    console.log(`  ... ${pass + failures.length}/${targets.length} checked (${pass} pass)`);
  }
}
console.log(`\nUV QA ALL (${MODE}): ${pass}/${targets.length} PASS`);
if (failures.length) {
  console.log("FAILURES:");
  for (const f of failures) console.log("  " + f);
  process.exit(1);
}
console.log("UV QA: PASS");
