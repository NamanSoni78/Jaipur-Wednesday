// Optional diagnostic pass. Keep trace/snapshot overhead out of timing runs.
import { closeSync, openSync, readFileSync, writeFileSync, writeSync } from "node:fs";
import { once } from "node:events";

export async function startTrace(ctx, page) {
  const client = await ctx.newCDPSession(page);
  const events = new Map(),
    threads = {},
    navigation = [],
    totals = {};
  const summarize = ({ value }) => {
    for (const e of value) {
      if (e.name === "thread_name") threads[e.tid] = e.args?.name;
      if (e.ph !== "X" || !e.dur) continue;
      const k = e.name;
      const row = events.get(e.tid) ?? {};
      events.set(e.tid, row);
      const s = (row[k] ??= [0, 0, 0, 0]);
      s[0]++;
      s[1] += e.dur;
      s[2] = Math.max(s[2], e.dur);
      if (e.dur >= 50000) s[3]++;
      if (
        e.dur > 100000 &&
        /FunctionCall|RunTask|MajorGC|MinorGC|GPUTask|RasterTask/.test(k) &&
        navigation.length < 200
      )
        navigation.push({
          tid: e.tid,
          event: k,
          duration: e.dur / 1000,
          time: e.ts / 1000,
          src: e.args?.data?.functionName,
        });
    }
  };
  client.on("Tracing.dataCollected", summarize);
  await client.send("Profiler.enable");
  await client.send("Profiler.setSamplingInterval", { interval: 1000 });
  await client.send("Profiler.start");
  await client.send("Tracing.start", {
    categories: "devtools.timeline,blink.user_timing,v8,disabled-by-default-v8.gc,toplevel",
    options: "record-continuously",
    transferMode: "ReportEvents",
  });
  return async function finish(path) {
    const ended = once(client, "Tracing.tracingComplete");
    await client.send("Tracing.end");
    await ended;
    const { profile } = await client.send("Profiler.stop");
    await client.send("Profiler.disable");
    client.off("Tracing.dataCollected", summarize);
    writeFileSync(path + ".cpuprofile", JSON.stringify(profile));
    const cpu = {};
    for (const node of profile.nodes) {
      const name =
        node.callFrame.functionName || node.callFrame.url.split("/").at(-1) + ":" + node.callFrame.lineNumber;
      cpu[name] = (cpu[name] || 0) + (node.hitCount || 0);
    }
    for (const [tid, ts] of events) {
      const chosen = Object.entries(ts).filter(
        ([k, v]) => v[1] > 100000 || /MajorGC|MinorGC|V8.GC|RunTask|GPUTask/.test(k),
      );
      chosen.sort(([, a], [, b]) => b[1] - a[1]);
      if (chosen.length) totals[(threads[tid] || "Thread") + " " + tid] = Object.fromEntries(chosen);
    }
    const trace = {
      perThread: totals,
      navigation,
      cpu: Object.entries(cpu)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 100),
    };
    writeFileSync(path + ".trace.json", JSON.stringify(trace));
    const before = await client.send("Runtime.getHeapUsage");
    await client.send("HeapProfiler.enable");
    const fd = openSync(path + ".heapsnapshot", "w");
    const add = ({ chunk }) => writeSync(fd, chunk);
    client.on("HeapProfiler.addHeapSnapshotChunk", add);
    try {
      await client.send("HeapProfiler.takeHeapSnapshot", {
        reportProgress: false,
        captureNumericValue: false,
      });
    } finally {
      client.off("HeapProfiler.addHeapSnapshotChunk", add);
      closeSync(fd);
    }
    const after = await client.send("Runtime.getHeapUsage");
    await client.send("HeapProfiler.disable");
    await client.detach();
    const { snapshot, nodes, strings } = JSON.parse(readFileSync(path + ".heapsnapshot", "utf8"));
    const fields = snapshot.meta.node_fields,
      types = snapshot.meta.node_types[0];
    const heap = new Map();
    for (let i = 0; i < nodes.length; i += fields.length) {
      const type = types[nodes[i]];
      const key =
        type === "object" || type === "native" || type === "array"
          ? type + " " + strings[nodes[i + 1]]
          : type;
      const row = heap.get(key) ?? [0, 0];
      ++row[0];
      row[1] += nodes[i + fields.indexOf("self_size")];
      heap.set(key, row);
    }
    const entries = Array.from(heap).sort(([, a], [, b]) => b[1] - a[1]);
    writeFileSync(
      path + ".heap.json",
      JSON.stringify({
        before,
        after,
        largest: entries.slice(0, 100),
        classes: entries.filter(([k]) => /Geometry|Material|Texture|Buffer|Array|Mesh/.test(k)).slice(0, 150),
      }),
    );
  };
}
