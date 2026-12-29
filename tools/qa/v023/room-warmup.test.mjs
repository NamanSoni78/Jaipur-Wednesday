import test from "node:test";
import assert from "node:assert/strict";
import { afterCityCommands } from "../../../src/engine/roomWarmup.ts";

function fixture(t, statuses, revision) {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  const events = [];
  const fence = {};
  const gl = {
    TIMEOUT_EXPIRED: 1,
    CONDITION_SATISFIED: 2,
    ALREADY_SIGNALED: 3,
    WAIT_FAILED: 4,
    SYNC_GPU_COMMANDS_COMPLETE: 5,
    fenceSync: () => fence,
    flush: () => events.push("flush"),
    isContextLost: () => false,
    clientWaitSync(sync, flags, timeout) {
      assert.equal(sync, fence);
      assert.equal(flags, 0);
      assert.equal(timeout, 0);
      events.push("poll");
      return statuses.shift() ?? 1;
    },
    deleteSync(sync) {
      assert.equal(sync, fence);
      events.push("delete");
    },
  };
  const cancel = afterCityCommands(gl, () => events.push("ready"), revision);
  return { events, gl, cancel };
}

test("shader lookup waits for a nonblocking fence and runs once", (t) => {
  const { events, cancel } = fixture(t, [1, 1, 2]);
  assert.deepEqual(events, ["flush"]);
  t.mock.timers.tick(1);
  t.mock.timers.tick(16);
  assert.deepEqual(events, ["flush", "poll", "poll"]);
  t.mock.timers.tick(16);
  cancel();
  assert.deepEqual(events.slice(3), ["poll", "delete", "ready"]);
});
test("entering early or disposing cancels the warmup", (t) => {
  const { events, cancel } = fixture(t, [3]);
  cancel();
  cancel();
  t.mock.timers.tick(100);
  assert.deepEqual(events, ["flush", "delete"]);
});
test("lost context skips GPU calls and never runs stale work", (t) => {
  const { events, gl } = fixture(t, [3]);
  gl.isContextLost = () => true;
  t.mock.timers.tick(10);
  assert.deepEqual(events, ["flush"]);
});
test("a failed wait releases its fence and leaves first use lazy", (t) => {
  const { events } = fixture(t, [4]);
  t.mock.timers.tick(10);
  assert.deepEqual(events, ["flush", "poll", "delete"]);
});
test("a later exterior draw invalidates an earlier fence before lookup", (t) => {
  let frame = 0;
  const { events } = fixture(t, [3], () => frame);
  frame++;
  t.mock.timers.tick(1);
  assert.deepEqual(events, ["flush", "delete", "flush"]);
  t.mock.timers.tick(4);
  assert.deepEqual(events, [
    "flush",
    "delete",
    "flush",
    "poll",
    "delete",
    "ready",
  ]);
});
test("bounded polling leaves a permanently busy GPU alone", (t) => {
  const { events } = fixture(t, []);
  for (let i = 0; i < 100; i++) t.mock.timers.tick(10);
  assert.equal(events.filter((e) => e === "poll").length, 90);
  assert.equal(events.at(-1), "delete");
});
