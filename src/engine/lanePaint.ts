import type { LanePaint } from "./markedRoads";

// Extend the resident distance map only where there are certified painted
// spans. Red stays identical to the terrain's original signed distance.
// Green stores signed metres from the median. Blue stores the fractional remainder
// and is zero outside the strip. Alpha is the along-strip distance
// to the nearest dash. Shading sub-texel paint from interpolated distances
// avoids a second coplanar surface and follows the DEM exactly.
export function paintLanes(
  pavement: Uint8Array, x0: number, z0: number, n: number,
  spans: LanePaint[],
) {
  const step=400/n;
  let data: Uint8Array | undefined;
  for (const {axis:a, origin, length, inward} of spans) {
    const w=7.8, h=length/2;
    const rx=Math.abs(a.c)*w+Math.abs(a.s)*h+step;
    const rz=Math.abs(a.s)*w+Math.abs(a.c)*h+step;
    const x=a.x-x0, z=a.z-z0;
    if (x < -rx || z < -rz || x>400+rx || z>400+rz) continue;
    if (!data) {
      data = new Uint8Array(n*n*4);
      for (let i=0; i<pavement.length; i++) data[i*4]=pavement[i];
    }
    const col0=Math.max(0, Math.floor((x-rx)/step));
    const col1=Math.min(n, Math.ceil((x+rx)/step));
    const row0=Math.max(0, Math.floor((z-rz)/step));
    const row1=Math.min(n, Math.ceil((z+rz)/step));
    // Use the same perpendicular in both directions of travel. Folding
    // the coordinate *after* interpolation keeps the twin lines at the
    // median separate, even if they occupy the same texture cell.
    const sign = Math.sign(Math.abs(a.c)>Math.abs(a.s) ? a.c : a.s)*inward;
    const bias=(a.x-origin.x)*a.s+(a.z-origin.z)*a.c;
    for (let j=row0;j<row1;j++) {
      const dz=(j+.5)*step-z;
      for (let i=col0;i<col1;i++) {
        const dx=(i+.5)*step-x;
        const u=(dx*a.c-dz*a.s)*inward, v=dx*a.s+dz*a.c;
        if (u < -w || u > 4.75 || Math.abs(v)>h) continue;
        const k=(j*n+i)*4;
        // A median can lie in both strips. Select the nearer lane and
        // break exact ties by proximity to the original paint anchor.
        const median=(u-3.75)*sign*10;
        const lateral=Math.round(median);
        const dash=Math.min(255,Math.round(Math.abs(v+bias)*48));
        const prior=Math.abs(Math.abs(data[k+1]-128)-37.5);
        const next=Math.abs(Math.abs(lateral)-37.5);
        if (data[k+2] && (prior<next ||
            (prior===next && data[k+3]<=dash))) continue;
        data[k+1]=128+lateral;
        data[k+2]=223+Math.round((median-lateral)*56);
        data[k+3]=dash;
      }
    }
  }
  return data ?? pavement;
}
