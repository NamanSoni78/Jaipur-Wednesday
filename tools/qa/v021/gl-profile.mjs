// Inject before app scripts in Playwright. Estimate requested WebGL storage independently of Three's object counters.
export function profile() {
  const loaders = [];
  Object.defineProperty(window, "__PART2_DEBUG", {
    configurable: true,
    set(debug) {
      loaders.push(debug);
    },
    get() {
      return loaders.at(-1);
    },
  });
  const p = WebGL2RenderingContext.prototype;
  const counts = { geometry: 0, textures: 0, atlas: 0, renderbuffer: 0 };
  const sizes = new WeakMap(),
    state = new WeakMap();
  function get(gl) {
    let s = state.get(gl);
    if (!s) {
      s = { slot: 0 };
      state.set(gl, s);
    }
    return s;
  }
  function replace(obj, kind, n) {
    if (!obj) return;
    const old = sizes.get(obj);
    if (old) counts[old[0]] -= old[1];
    if (n) {
      sizes.set(obj, [kind, n]);
      counts[kind] += n;
    } else sizes.delete(obj);
  }
  function after(k, fn) {
    const old = p[k];
    p[k] = function (...args) {
      const result = old.apply(this, args);
      fn(get(this), ...args);
      return result;
    };
  }
  after("bindBuffer", (s, t, o) => (s[t] = o));
  after("bufferData", (s, t, src, usage, offset, length) =>
    replace(
      s[t],
      "geometry",
      typeof src === "number" ? src : length ? length * src.BYTES_PER_ELEMENT : (src?.byteLength ?? 0),
    ),
  );
  after("bindRenderbuffer", (s, t, o) => (s[t] = o));
  after("activeTexture", (s, n) => (s.slot = n - 33984));
  function target(t) {
    return t >= 34069 && t <= 34074 ? 34067 : t;
  }
  after("bindTexture", (s, t, o) => (s[target(t) * 64 + s.slot] = o));
  const bpp = {
    33321: 1,
    33323: 2,
    32849: 3,
    32856: 4,
    35907: 4,
    35905: 3,
    33325: 2,
    33326: 4,
    33327: 4,
    33328: 8,
    33334: 4,
    34842: 8,
    34836: 16,
    34843: 6,
    34837: 12,
    33189: 2,
    33190: 4,
    36012: 4,
    35056: 4,
    36168: 1,
    6402: 4,
    6408: 4,
    6407: 3,
    33776: 0.5,
    33777: 0.5,
    33778: 1,
    33779: 1,
    36492: 1,
    36493: 1,
    35916: 0.5,
    35917: 0.5,
    35918: 1,
    35919: 1,
    37492: 0.5,
    37496: 1,
  };
  after("renderbufferStorage", (s, t, f, w, h) => replace(s[t], "renderbuffer", (bpp[f] ?? 4) * w * h));
  after("renderbufferStorageMultisample", (s, t, n, f, w, h) =>
    replace(s[t], "renderbuffer", (bpp[f] ?? 4) * w * h * Math.max(1, n)),
  );
  function storage(s, t, l, f, w, h, d = 1) {
    let n = 0;
    for (let i = 0; i < l; i++) {
      if ((bpp[f] ?? 4) < 2 && f >= 33776) n += Math.ceil(w / 4) * Math.ceil(h / 4) * 16 * d * bpp[f];
      else n += w * h * d * (bpp[f] ?? 4);
      w = Math.max(w >> 1, 1);
      h = Math.max(h >> 1, 1);
      if (t === 32879) d = Math.max(d >> 1, 1);
    }
    replace(
      s[target(t) * 64 + s.slot],
      t === 35866 ? "atlas" : "textures",
      n * (target(t) === 34067 ? 6 : 1),
    );
  }
  after("texStorage2D", storage);
  after("texStorage3D", storage);
  after("texImage2D", (s, t, l, f, ...args) => {
    if (l === 0)
      storage(
        s,
        t,
        1,
        f,
        ...(args.length >= 6 ? [args[0], args[1]] : [args[2]?.width ?? 0, args[2]?.height ?? 0]),
      );
  });
  after("texImage3D", (s, t, l, f, w, h, d) => {
    if (l === 0) storage(s, t, 1, f, w, h, d);
  });
  for (const k of ["deleteTexture", "deleteBuffer", "deleteRenderbuffer"])
    after(k, (_, obj) => replace(obj, null, 0));
  const frames = [],
    long = [];
  let last = 0;
  function frame(now) {
    if (last && window.__ENGINE_STATS) frames.push([now, now - last]);
    last = now;
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
  new PerformanceObserver((list) => {
    for (const e of list.getEntries()) long.push([e.startTime, e.duration]);
  }).observe({ type: "longtask" });
  window.__QA_SAMPLE = () => ({
    now: performance.now(),
    alloc: { ...counts },
    st: window.__ENGINE_STATS,
    p: [...loaders].sort((a, b) => b.placements - a.placements)[0],
    loaderCount: loaders.length,
    frames,
    long,
    heap: performance.memory?.usedJSHeapSize,
    title: !!document.querySelector(".jw-title"),
  });
}
