export const plans = ["salon", "study", "bedroom"] as const;
export type Plan = (typeof plans)[number];

export function houseStyle(key: string) {
  let hash = 0;
  for (const ch of key) hash = (Math.imul(hash, 31) + ch.charCodeAt(0)) >>> 0;
  return {
    plan: plans[hash % plans.length],
    palette: Math.floor(hash / 3) % 3,
  };
}

// Axis-aligned walk limits include 22 cm clearance at furniture edges.
// The left divan and rear doorway are shared across all layouts.
export function canStand(plan: Plan, x: number, z: number) {
  if (x < -1.66 || x > 2.87 || z < -3.02 || z > 3.01) return false;
  if (plan === "salon")
    return x <= 1.66 && (Math.abs(x) > 0.9 || Math.abs(z) > 1.19);
  if (plan === "study") {
    if (x > 2.43 && z > -2.7 && z < 1.84) return false;
    return Math.abs(x) > 1.23 || Math.abs(z + 0.67) > 0.71;
  }
  if (x > 0.49 && z > -2.3 && z < 0.37) return false;
  return !(x > 2.18 && z > 0.36 && z < 1.56);
}

// Pigment and print vary within a layout. Keep the original layout and
// palette identifiers stable for saved seat positions and portal actions.
export function roomFinish(key:string){
 let seed=0;
 for (const ch of key) seed=(Math.imul(seed,37)+ch.charCodeAt(0))>>>0;
 const mixed=Math.imul(seed,2654435761)>>>0;
 return { art:mixed/4294967296, range:(mixed>>>14)%4, street:(mixed>>>6)%127 };
}
