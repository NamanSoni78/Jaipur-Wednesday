// Green holds wheel position only inside the road. Outside the shoulder
// it is free for the signed distance to a Kota stone walk. Never change R
// (the road mask) or overwrite an avenue or a wheel record.
export type Walkway = { pads: number[]; path: number[]; oxide?: boolean };
export function stonePath(data: Uint8Array, x0: number, z0: number, n: number, paths: readonly number[]) {
  if (!paths.length) return data;
  const count = n * n,
    step = 400 / n;
  const dst = data.length === count ? new Uint8Array(count * 2) : data;
  if (dst !== data) for (let i = 0; i < count; i++) dst[2 * i] = data[i];
  const channels = dst.length / count;
  for (let k = 0; k < paths.length; k += 4) {
    const x = paths[k] * 0.01 - x0,
      z = paths[k + 1] * 0.01 - z0;
    const x1 = paths[k + 2] * 0.01 - x0,
      z1 = paths[k + 3] * 0.01 - z0;
    const dx = x1 - x,
      dz = z1 - z,
      den = dx * dx + dz * dz;
    if (den < 0.01) continue;
    const minX = Math.max(0, Math.floor((Math.min(x, x1) - 2) / step));
    const minZ = Math.max(0, Math.floor((Math.min(z, z1) - 2) / step));
    const maxX = Math.min(n - 1, Math.floor((Math.max(x, x1) + 2) / step));
    const maxZ = Math.min(n - 1, Math.floor((Math.max(z, z1) + 2) / step));
    for (let j = minZ; j <= maxZ; j++)
      for (let i = minX; i <= maxX; i++) {
        const q = (j * n + i) * channels;
        if (dst[q] >= 103 || (channels === 4 && dst[q + 2])) continue;
        const u = (i + 0.5) * step - x,
          v = (j + 0.5) * step - z;
        const t = Math.min(1, Math.max(0, (u * dx + v * dz) / den));
        const d = Math.sqrt((u - dx * t) ** 2 + (v - dz * t) ** 2);
        dst[q + 1] = Math.max(dst[q + 1], Math.min(255, Math.round(128 + 124 * (1.08 - d))));
      }
  }
  return dst;
}
