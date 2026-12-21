export interface Street {
  x: number;
  z: number;
  c: number;
  s: number;
  width: number;
  length: number;
  lift: number;
  shoulder?: boolean;
}
export type Kind = "walker" | "cycle" | "auto" | "cow";
export interface Agent {
  street: Street;
  kind: Kind;
  side: number;
  seed: number;
  speed: number;
  offset: number;
  cross: boolean;
}
export const caps = { potato: 12, low: 24, high: 48, ultra: 48 };
export const recipes = {
  cycle: "vehicles.cyclerickshaw.decorated.a",
  auto: "vehicles.erickshaw.canopy.a",
  cow: "handmade_z_vibes.wildlife.cattle.gali_cow_standing.a",
};

// Join adjacent slabs with matching tangent and grade. Never bridge a junction
// by interpolating between parallel streets.
export function routes(spans: Street[]) {
  const streets: Street[] = [];
  for (const span of spans.sort((a, b) => a.x - b.x || a.z - b.z)) {
    let run = { ...span };
    for (let i = streets.length - 1; i >= 0; i--) {
      const p = streets[i],
        dx = p.x - run.x,
        dz = p.z - run.z;
      if (
        Math.abs(p.width - run.width) > 0.8 ||
        Math.abs(p.c * run.c + p.s * run.s) < 0.997 ||
        Math.abs(dx * run.c - dz * run.s) > 0.55
      )
        continue;
      const along = dx * run.s + dz * run.c;
      if (Math.abs(along) > (p.length + run.length) / 2 + 2) continue;
      const min = Math.min(-run.length / 2, along - p.length / 2),
        max = Math.max(run.length / 2, along + p.length / 2);
      run.x += (run.s * (min + max)) / 2;
      run.z += (run.c * (min + max)) / 2;
      run.length = max - min;
      streets.splice(i, 1);
    }
    streets.push(run);
  }
  return streets;
}

export function population(spans: Street[], x: number, z: number, cap: number) {
  const candidates: (Agent & { distance: number })[] = [];
  for (const street of routes(spans)) {
    const { width, length, c, s } = street;
    if (length < 3 || width < 2) continue;
    const bazaar = street.z > 950 && street.z < 2100 && street.x > 180 && street.x < 2550;
    const hash = Math.abs(Math.floor(street.x * 97 + street.z * 113));
    const count = Math.max(1, Math.floor(length / (bazaar ? 2.25 : 3.6)));
    const motor = length >= 13 && width >= 3.5;
    const add = (kind: Kind, side: number, offset: number, speed: number, seed: number, cross = false) => {
      const dx = street.x + s * offset + c * side * width * 0.4 - x,
        dz = street.z + c * offset - s * side * width * 0.4 - z;
      const distance = Math.hypot(dx, dz);
      if (distance <= 150) candidates.push({ street, kind, side, offset, speed, seed, distance, cross });
    };
    for (let i = 0; i < count; i++) {
      const seed = hash + 17 * i;
      const cow = i === 0 && length > 7 && hash % 6 === 0;
      add(
        cow ? "cow" : "walker",
        seed % 2 ? 1 : -1,
        length * ((i + 0.5) / count - 0.5),
        cow ? 0 : 1.03 + 0.072 * (seed % 9),
        seed,
        !motor && !cow && i === 1 && hash % 3 === 0,
      );
    }
    if (motor)
      add(
        (bazaar && hash % 3 !== 0) || hash % 2 ? "cycle" : "auto",
        hash % 2 ? 1 : -1,
        0,
        bazaar ? 3.1 : 4.6,
        hash,
      );
  }
  return candidates.sort((a, b) => a.distance - b.distance).slice(0, cap);
}

export function locate(a: Agent, time: number) {
  const { street: r, side, kind, offset, speed } = a;
  const vehicle = kind === "cycle" || kind === "auto";
  const span = r.length - (vehicle ? 2.8 : 1);
  const phase = (((offset + span / 2 + time * speed) % (2 * span)) + 2 * span) % (2 * span);
  const dir = phase < span ? 1 : -1;
  const along = Math.min(phase, 2 * span - phase) - span / 2;
  // A busy two-lane frontage has a paved strip beyond the raised
  // kerb. Keep variable clearance from the edge and leave crossings free.
  const onFootpath = kind === "walker" && r.shoulder && !a.cross;
  const verge = r.width / 2 + (onFootpath ? 0.67 + (a.seed % 5) * 0.091 : -0.42);
  // Left-hand traffic. Turn around over the last metre at a dead end.
  const turn = Math.min(1, (span / 2 - Math.abs(along)) / 1.3);
  const lane = vehicle ? dir * r.width * 0.22 * turn : side * verge;
  const lateral = a.cross ? lane * Math.max(-1, Math.min(1, along / verge)) : lane;
  return {
    lift: onFootpath ? 0 : r.lift,
    x: r.x + r.s * along + r.c * lateral,
    z: r.z + r.c * along - r.s * lateral,
    yaw:
      Math.atan2(r.s, r.c) +
      (dir < 0 ? Math.PI : 0) +
      (vehicle ? (-dir * Math.sign(along) * (1 - turn) * Math.PI) / 2 : 0) +
      (a.cross && Math.abs(along) < verge ? (side * Math.PI) / 4 : 0),
  };
}

// Spawn seeds advance by 17. Mixing only neighbouring low bits makes
// whole stretches of the same road select one outfit.
export function outfitSeed(seed: number) {
  let x = Math.imul(seed ^ (seed >>> 16), 0x7feb352d);
  x = Math.imul(x ^ (x >>> 15), 0x846ca68b);
  return (x ^ (x >>> 16)) >>> 0;
}
