// One independently loadable camera per residual centreline interval.
// The camera is offset toward a map-interior viewpoint near the boundary.
// Heading is a compass bearing, looking down the actual interval.
export function intervalViews(rows) {
  const routes = {};
  for (const [tile, data] of Object.entries(rows)) {
    if (!/^c\d+_\d+$/.test(tile)) continue;
    data.gaps.forEach(([, ax, az, bx, bz], index) => {
      const mx = (ax + bx) / 2,
        mz = (az + bz) / 2;
      const length = Math.hypot(bx - ax, bz - az);
      const height = Math.max(28, Math.min(110, length * 0.85));
      // Frame both endpoints inside the vertical field at high pitch.
      const back = height * 0.56;
      let dx = (bx - ax) / length,
        dz = (bz - az) / length;
      if (mx * dx + mz * dz < 0) {
        dx = -dx;
        dz = -dz;
      }
      const clamp = (x) => +Math.max(-3995, Math.min(3995, x)).toFixed(2);
      const x = clamp(mx - dx * back),
        z = clamp(mz - dz * back);
      const heading = ((Math.atan2(mx - x, z - mz) * 180) / Math.PI + 360) % 360;
      const pitch = (-Math.atan2(height, Math.hypot(mx - x, mz - z)) * 180) / Math.PI;
      routes["check_" + tile + "_" + index] = {
        interval: [x, z, +height.toFixed(2), +heading.toFixed(2), +Math.max(-82, pitch).toFixed(2)],
      };
    });
  }
  return routes;
}
