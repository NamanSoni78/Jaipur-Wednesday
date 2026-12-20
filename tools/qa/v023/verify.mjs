import { readFileSync, readdirSync } from "node:fs";
import { basename, join } from "node:path";
import { createHash } from "node:crypto";
import assert from "node:assert/strict";
import { LOCATIONS } from "../v022/poses.mjs";

const rows = readFileSync("tools/qa/ledger-v023/ledger.jsonl", "utf8")
  .trim()
  .split("\n")
  .map((s) => JSON.parse(s));
const root = "research/qa/part6-w6";
const stats = new Map(),
  required = new Set();
for (const { id } of LOCATIONS)
  for (const slot of ["golden", "night"])
    for (const kind of ["wide", "contact"]) required.add([id, slot, kind].join("/"));
const paths = new Set(),
  hashes = new Set(),
  samples = new Map();
let checked = 0;
for (const row of rows) {
  const { path, sha256, location, pose, kind, slot, preset, verdict, phase, score_self, telemetry } = row;
  assert.ok(path && location && pose && slot && preset && /^(baseline_v0234|iter\d+)$/.test(phase));
  assert.ok(Number.isFinite(score_self) && score_self >= 0 && score_self <= 10);
  assert.ok(["PASS", "FAIL"].includes(verdict));
  assert.ok(typeof row.what_was_wrong === "string" && typeof row.fix_applied === "string");
  assert.ok(!paths.has(path), path);
  paths.add(path);
  assert.match(sha256, /^[a-f0-9]{64}$/);
  assert.equal(row.pageErrors, 0);
  assert.deepEqual(row.size, [1280, 800]);
  assert.equal(telemetry.rd, 800);
  assert.equal(telemetry.pr, 1);
  for (const key of ["draws", "tris", "renderMs"]) assert.ok(telemetry[key] > 0);
  // The same camera can render byte-identical pixels across independent
  // experiments. Forbid duplicates across views and within committed proof.
  const signature = JSON.stringify([location, pose, preset, slot, row.camera]);
  if (samples.has(sha256)) assert.equal(samples.get(sha256), signature, path);
  samples.set(sha256, signature);
  const proof = path.startsWith(root + "/");
  if (proof || process.env.ALL_FRAMES || process.env.CAPTURE_ROOT) {
    const file = !proof && process.env.CAPTURE_ROOT
      ? join(process.env.CAPTURE_ROOT, row.run, basename(path))
      : path;
    const data = readFileSync(file);
    assert.equal(data.subarray(0, 8).toString("hex"), "89504e470d0a1a0a");
    assert.equal(data.readUInt32BE(16), 1280);
    assert.equal(data.readUInt32BE(20), 800);
    assert.equal(createHash("sha256").update(data).digest("hex"), sha256);
    checked++;
    if (proof) {
      assert.ok(!hashes.has(sha256));
      hashes.add(sha256);
    }
    if (path.startsWith(root + "/calibration/")) assert.ok(required.delete([location, slot, kind].join("/")));
  }
  const key = phase + " " + slot;
  const group = stats.get(key) ?? { n: 0, sum: 0, fail: 0 };
  group.n++;
  group.sum += score_self;
  group.fail += Number(verdict === "FAIL");
  stats.set(key, group);
}
assert.equal(required.size, 0);
for (const [dir, count] of [
  ["calibration", 24],
  ["streetlife", 8],
]) {
  const files = readdirSync(root + "/" + dir).filter((s) => s.endsWith(".png"));
  assert.equal(files.length, count);
  for (const file of files) assert.ok(paths.has(root + "/" + dir + "/" + file));
}
assert.ok(samples.size >= 200 && rows.filter((r) => r.verdict === "FAIL").length >= 10);
for (const [key, { n, sum, fail }] of stats)
  console.log(key, n, "rows", fail, "FAIL", (sum / n).toFixed(2), "mean");
console.log(rows.length, "rows,", samples.size, "distinct hashes,", checked, "PNG hashes checked");
