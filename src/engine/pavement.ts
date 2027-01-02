// A flat sequence of five decimetre integers per segment. Both endpoints
// are tile-local (a few are outside the tile for the four metre shoulder).
// The survey duplicates just the fringe, so either side of a streaming
// boundary has a complete receiver without fetching its neighbour.
export type PavedStreets = Record<string, number[]>;

export function roadInfill(x0: number, z0: number, rows: readonly number[]) {
  const result = new Float64Array((rows.length / 5) * 6);
  for (let i = 0, j = 0; i < rows.length; i += 5, j += 6) {
    const dx = (rows[i + 2] - rows[i]) * 0.1,
      dz = (rows[i + 3] - rows[i + 1]) * 0.1;
    const d = Math.hypot(dx, dz),
      width = rows[i + 4] * 0.1;
    result[j] = x0 + (rows[i] + rows[i + 2]) * 0.05;
    result[j + 1] = z0 + (rows[i + 1] + rows[i + 3]) * 0.05;
    result[j + 2] = dz / d;
    result[j + 3] = dx / d;
    result[j + 4] = width;
    // Slight lap at bends, in addition to the 46 cm mask end cap.
    result[j + 5] = d + Math.min(1.24, 0.2 * width);
  }
  return result;
}

// Infills are terminal surfaces. Do not feed them back into the heuristic
// road joiner, or a rear lane next to an unbuilt gap can grow a new spur.
export function completePavement(original: Float64Array, links: readonly number[], recovered: Float64Array) {
  if (!links.length && !recovered.length) return original;
  const pavement = new Float64Array(original.length + links.length + recovered.length);
  pavement.set(original);
  pavement.set(links, original.length);
  pavement.set(recovered, original.length + links.length);
  return pavement;
}
