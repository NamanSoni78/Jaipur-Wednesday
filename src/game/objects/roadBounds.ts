// Margin in recipe units for the road vertex shader. Three scales a
// geometry sphere by the largest matrix column. Include the additional
// stretch of a sheared connector and both angular and height offsets.
// Compute once while assembling a resident batch, never per frame.
export function roadMargin(
  grid: ArrayLike<number> | null,
  stride: 1 | 2,
  matrix: ArrayLike<number>,
  size: readonly number[],
) {
  const m = matrix,
    x = m[12],
    y = m[13],
    z = m[14];
  const sx = Math.hypot(m[0], m[2]),
    sz = Math.hypot(m[8], m[10]),
    sy = Math.abs(m[5]);
  const scale = Math.max(sx, sy, sz);
  if (!(scale > 0) || !grid || grid.length !== 1001 * 1001) return Infinity;
  const shear = Math.abs(m[0] * m[8] + m[2] * m[10]);
  // max |smoothstep(t) - t| < .097. The split slab is ten metres long.
  const bend = shear > 0.009 ? shear * sx : 0;
  const rx = 0.5 * (Math.abs(m[0]) * size[0] + Math.abs(m[8]) * size[2]) + bend + 0.5;
  const rz = 0.5 * (Math.abs(m[2]) * size[0] + Math.abs(m[10]) * size[2]) + bend + 0.5;
  const step = stride * 8;
  const i0 = Math.min(1000, Math.max(0, Math.floor((x - rx + 4000) / step) * stride));
  const i1 = Math.max(0, Math.min(1000, Math.ceil((x + rx + 4000) / step) * stride));
  const j0 = Math.min(1000, Math.max(0, Math.floor((z - rz + 4000) / step) * stride));
  const j1 = Math.max(0, Math.min(1000, Math.ceil((z + rz + 4000) / step) * stride));
  // Every possible interpolated height is bounded by the vertices
  // of the intersected grid cells, including cells in adjoining tiles.
  let delta = 0;
  for (let j = j0; j <= j1; j += stride)
    for (let i = i0; i <= i1; i += stride) delta = Math.max(delta, Math.abs(grid[1001 * j + i] - y));
  if (!Number.isFinite(delta)) return Infinity;
  const extra = Math.sqrt(scale * scale + shear) - scale;
  const stretch = extra * 0.5 * Math.hypot(size[0], size[1], size[2]);
  return (Math.hypot(bend, delta + 0.12 + 2 * sy * size[1]) + stretch) / scale + 0.05;
}
