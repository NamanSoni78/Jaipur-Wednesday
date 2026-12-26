export interface Street {
  x: number;
  z: number;
  c: number;
  s: number;
  width: number;
  length: number;
  lift: number;
  shoulder?: boolean;
  deck?: number;
  radius?: number;
  surface?: "plaza" | "landing" | "ghat" | "shore";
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
    // A stair tread has its own world height. Never merge it into
    // the adjacent road or interpolate across gaps between landings.
    if (span.surface) {
      streets.push(span);
      continue;
    }
    let run = { ...span };
    for (let i = streets.length - 1; i >= 0; i--) {
      const p = streets[i],
        dx = p.x - run.x,
        dz = p.z - run.z;
      if (
        p.surface || Math.abs(p.width - run.width) > 0.8 ||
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
    if (length < 3 || (!street.surface && width < 2)) continue;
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
    if (street.surface) {
      const visitors = street.radius ? 12 : street.surface === "landing" ? 10 : street.surface === "plaza" ? 3 :
        street.surface === "shore" ? 1 : 2;
      for (let i = 0; i < visitors; i++) {
        const seed = hash + 17 * i;
        const offset = (length - 1.3) * ((i + .5) / visitors - .5);
        // Sightseers pause at the water edge. Walkers stay on one tread.
        add("walker", (i % 2 ? 1 : -1) * (.12 + .68 * ((seed % 11) / 10)),
          offset, seed % 3 === 0 ? 0 : .68 + .06 * (seed % 6), seed);
      }
      continue;
    }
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
  if (r.radius) {
    const theta = (offset + time * speed * Math.sign(side)) / r.radius;
    const radius = r.radius + side * .56;
    return {
      x: r.x + radius * Math.sin(theta), z: r.z + radius * Math.cos(theta),
      yaw: theta + Math.sign(side) * Math.PI / 2, lift: 0,
    };
  }
  const vehicle = kind === "cycle" || kind === "auto";
  const span = r.length - (vehicle ? 2.8 : 1);
  const phase = (((offset + span / 2 + time * speed) % (2 * span)) + 2 * span) % (2 * span);
  const dir = phase < span ? 1 : -1;
  const along = Math.min(phase, 2 * span - phase) - span / 2;
  // A busy two-lane frontage has a paved strip beyond the raised
  // kerb. Keep variable clearance from the edge and leave crossings free.
  const onFootpath = kind === "walker" && r.shoulder && !a.cross;
  const verge = r.surface ? Math.max(0, r.width / 2 - .36) : r.width / 2 + (onFootpath ? 0.67 + (a.seed % 5) * 0.091 : -0.42);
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

// Dimensions are in recipe metres. Transform the centre of each usable
// tread, including its authored elevation, into the streamed tile.
export function pedestrianSurfaces(out: Street[], id: string, m: Float32Array, k: number) {
  const sx = Math.hypot(m[k],m[k+2]), sz = Math.hypot(m[k+8],m[k+10]);
  if (!sx || !sz) return;
  function deck(surface: Street["surface"], width: number, length: number, h: number, z = 0, across = false) {
    out.push({
      x: m[k+12] + z*m[k+8], z: m[k+14] + z*m[k+10],
      deck: m[k+13] + h*m[k+5], lift: 0, surface,
      s: across ? m[k]/sx : m[k+8]/sz, c: across ? m[k+2]/sx : m[k+10]/sz,
      width: width*(across ? sz : sx), length: length*(across ? sx : sz),
    });
  }
  switch (id) {
    case "handmade_z30.landmark.statue_circle_plaza.a":
      // Fountain coping ends at r=5.38. Stay inside the bollards at 7.45.
      deck("plaza",1.6,2*Math.PI*6.35,.82);
      out[out.length-1].radius = 6.35*sx;
      break;
    case "handmade_p5w10.ground.plaza_kota.a": deck("landing",10.8,10.8,.28); break;
    case "handmade_p5w25.plaza.kota_promenade.a": deck("plaza",5.2,5.2,.06); break;
    case "handmade_p5w5.footpath.kota_promenade_5m.a": deck("shore",1.5,4.8,.32); break;
    case "handmade_z08.jalmahal.water.apron.a":
      deck("ghat",1.8,6,1.3,-1.16,true);
      deck("ghat",1.15,6,.88,.36,true);
      break;
    case "heritage.water.ghat.steps.a":
      deck("ghat",.36,3.5,1.32,-.43,true);
      deck("ghat",.36,3.5,.66,.65,true);
      break;
  }
}
