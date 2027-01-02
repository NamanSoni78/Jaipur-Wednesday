// R remains the measured asphalt coverage, in 1/32 m. G carries transverse
// distance to a lane centre, in centimetres. Interpolating a continuous
// coordinate instead of baking two black stripes into the mask lets the
// same dry or wet material shade a narrow joint and a physical road.
// Only near tiles use a second byte. Distant tiles keep the R8 receiver.
export function laneFinish(
  distance: Uint8Array,
  x0: number,
  z0: number,
  n: number,
  boxes: Float64Array,
  reuse?: Uint8Array,
) {
  if (!boxes.length) return distance;
  const size = n * n;
  // A painted tile can still contain minor streets. Keep their wheel
  // polish in the spare green channel wherever blue has no lane record.
  const stride = reuse?.length === size * 4 ? 4 : 2;
  const dst = reuse?.length === size * stride ? reuse : new Uint8Array(size * stride);
  if (stride === 2)
    for (let i = 0; i < size; i++) {
      dst[2 * i] = distance[i];
      dst[2 * i + 1] = 0;
    }
  const step = 400 / n;
  for (let k = 0; k < boxes.length; k += 6) {
    const x = boxes[k] - x0,
      z = boxes[k + 1] - z0,
      c = boxes[k + 2],
      s = boxes[k + 3];
    const width = boxes[k + 4],
      w = 0.5 * width,
      h = 0.5 * boxes[k + 5] + 0.46;
    const across = Math.abs(width - 15) < 0.02 ? 7 : Math.max(2, width);
    const pitch = across / Math.max(1, Math.round(across / 3.35));
    const rx = (w + step) * Math.abs(c) + (h + step) * Math.abs(s);
    const rz = (h + step) * Math.abs(c) + (w + step) * Math.abs(s);
    const left = Math.max(0, Math.floor((x - rx) / step)),
      right = Math.min(n, Math.ceil((x + rx) / step));
    const top = Math.max(0, Math.floor((z - rz) / step)),
      bottom = Math.min(n, Math.ceil((z + rz) / step));
    if (right <= left || bottom <= top) continue;
    for (let row = top; row < bottom; row++) {
      const dz = (row + 0.5) * step - z;
      for (let col = left; col < right; col++) {
        const i = row * n + col;
        if (distance[i] < 108 || (stride === 4 && dst[4 * i + 2])) continue;
        const dx = (col + 0.5) * step - x;
        const gutter = w - Math.abs(dx * c - dz * s),
          end = h - Math.abs(dx * s + dz * c);
        // At a junction follow the lane containing this point most
        // deeply. Break ties independently of the tile streaming order.
        if (Math.min(gutter, end) * 32 + 128.51 < distance[i]) continue;
        const u = Math.abs(gutter - pitch * (Math.floor(gutter / pitch) + 0.5));
        const code = 1 + Math.round(100 * u);
        const idx = stride * i + 1;
        if (dst[idx] === 0 || code < dst[idx]) dst[idx] = code;
      }
    }
  }
  return dst;
}
