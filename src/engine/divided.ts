import type { LanePaint } from "./markedRoads";

// Endpoints are shared to the centimetre. The outer half-width is
// measured in decimetres. Flag 8 marks the sole geometry owner. Nearby
// tiles keep only their own distance and paint samples at stream cuts.
export function dividedLanes(sections: number[][]) {
  const paint: LanePaint[] = [];
  const pavement = new Float64Array(sections.length * 6);
  let k = 0;
  for (const [ax, az, bx, bz, w0, w1, flags, at] of sections) {
    const dx = (bx - ax) * 0.01,
      dz = (bz - az) * 0.01,
      d = Math.hypot(dx, dz);
    const axis = { x: (ax + bx) * 0.005, z: (az + bz) * 0.005, c: dz / d, s: dx / d };
    const width: [number, number] = [w0 * 0.1, w1 * 0.1];
    const length = d + 0.8;
    pavement.set([axis.x, axis.z, axis.c, axis.s, width[0] + width[1], length], k);
    k += 6;
    paint.push({
      axis,
      origin: axis,
      inward: 1,
      width,
      length,
      phase: at * 0.01 + d * 0.5,
      divider: !!(flags & 1),
      owner: !!(flags & 8),
    });
  }
  return { paint, pavement };
}
