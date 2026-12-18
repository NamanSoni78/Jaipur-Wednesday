#!/usr/bin/env node
// Node entry point for §8 QA gate: delegates to capture_w24.py (Python Playwright).
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const dir = dirname(fileURLToPath(import.meta.url));
const py = join(dir, "capture_w24.py");
const r = spawnSync("python3", [py, ...process.argv.slice(2)], { stdio: "inherit" });
process.exit(r.status ?? 1);
