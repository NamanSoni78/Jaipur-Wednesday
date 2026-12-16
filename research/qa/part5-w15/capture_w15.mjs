#!/usr/bin/env node
import { spawnSync } from "node:child_process";
const res = spawnSync("python3", ["research/qa/part5-w15/capture_w15.py", ...process.argv.slice(2)], {
  stdio: "inherit",
  env: process.env,
});
process.exit(res.status ?? 1);
