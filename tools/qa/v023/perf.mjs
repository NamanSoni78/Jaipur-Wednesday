// A strict per-view budget check. Keep the result separate from the schema
// verifier so a reproducible failed measurement remains a valid observation.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const ledger = readFileSync("tools/qa/ledger-v023/ledger.jsonl", "utf8").trim().split("\n").map(JSON.parse);
const cases = [
  ["before", ["textiles", "final"]],
  ["warm_before", ["warm_after"]],
  ["latest/warm_before", ["latest/warm_after"]],
  ["roadbench/warm_before", ["roadbench/warm_after"]],
  ["repeat/warm_before", ["repeat/warm_after"]],
  ["bench12/warm_before", ["bench12/warm_after"]],
  ["bench14/warm_before", ["bench14/warm_after"]],
];
const signature = ({ location, pose, slot, preset }) => [location, pose, preset, slot].join("__");
let failed = false;
for (const [control, runs] of cases) {
  let paired = 0,
    geometry = 0,
    potato = 0,
    time = 0;
  const before = ledger.filter((row) => row.run === control);
  const after = new Map();
  for (const run of runs) {
    for (const row of ledger) {
      if (row.run === run && !after.has(signature(row))) after.set(signature(row), row);
    }
  }
  for (const b of before) {
    const a = after.get(signature(b));
    if (!a) continue;
    assert.deepEqual(b.camera, a.camera);
    const x = b.telemetry,
      y = a.telemetry;
    for (const sample of [x, y]) {
      assert.equal(sample.rd, 800);
      assert.equal(sample.pr, 1);
    }
    assert.equal(x.ticks, y.ticks);
    assert.equal(x.warmup, y.warmup);
    paired++;
    if (b.preset === "potato") potato++;
    const over = y.draws > x.draws * 1.05 || y.tris > x.tris * 1.05;
    const slow = b.preset === "potato" && Math.abs(y.renderMs - x.renderMs) > 0.1 * x.renderMs;
    if (over) geometry++;
    if (slow) time++;
    if (over || slow) {
      console.log(
        "FAIL",
        signature(b),
        a.run,
        "draws",
        x.draws,
        y.draws,
        "tris",
        x.tris,
        y.tris,
        "ms",
        x.renderMs,
        y.renderMs,
      );
    }
  }
  assert.ok(paired > 0 && potato > 0);
  if (control.includes("warm")) assert.equal(paired, control.startsWith("repeat/") ? 3 : 6);
  console.log(control, "matched", paired, "geometry over", geometry, "potato outside ±10%", time, "of", potato);
  failed ||= Boolean(geometry || time);
}
if (failed) process.exitCode = 1;
