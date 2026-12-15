#!/usr/bin/env node
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const py = path.join(__dirname, 'capture_w21.py');
const res = spawnSync('python3', [py, ...process.argv.slice(2)], { stdio: 'inherit' });
process.exit(res.status ?? 1);
