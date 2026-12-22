import type { BakedChunkResult, BakedRecipeGroup } from "./part2Worker";
import type { RenderRecipe } from "./packedCity";

interface Span {
  group: BakedRecipeGroup;
  offset: number;
  x: number;
  y: number;
  z: number;
  s: number;
  c: number;
  width: number;
  length: number;
  sx: number;
  sz: number;
  baseLength: number;
  groundOffset: number;
}

// Fit compatible longitudinal road spans to shared endpoint midpoints across
// straight and gently curved carriageways. Parent IDs are local to a chunk.
// Source matrices stay immutable for grade diagnostics, caching and ring changes.
export function joinRoadSpans(
  chunk: BakedChunkResult,
  recipes: ReadonlyMap<string, RenderRecipe>,
  height: (x: number, z: number) => number,
) {
  const roads = new Map<number, Span[]>();
  for (const layer of chunk.layers) {
    if (layer.layer !== "roads") continue;
    for (const group of layer.groups) {
      if (!group.sources || !group.recipeId.startsWith("roads.seg.")) continue;
      const r = recipes.get(group.recipeId);
      if (!r) continue;
      const size =
        "slab" in r
          ? r.slab
          : r.parts[0]?.op === "box"
            ? r.parts[0].size
            : undefined;
      if (!size) continue;
      const m = group.matrices;
      for (let i = 0; i < group.count; i++) {
        const id = group.sources[i],
          offset = i * 16;
        if (id <= 0x80000000) continue;
        const x = m[offset + 12],
          y = m[offset + 13],
          z = m[offset + 14];
        const sx = Math.hypot(m[offset], m[offset + 2]);
        const sz = Math.hypot(m[offset + 8], m[offset + 10]);
        if (sx < 1e-6 || sz < 1e-6) continue;
        const length = size[2] * sz,
          width = size[0] * sx;
        const groundOffset = y - height(x, z);
        if (
          length < 3 ||
          length > 20 ||
          width < 2.5 ||
          Math.abs(groundOffset) > 1.25
        )
          continue;
        const spans = roads.get(id) ?? [];
        spans.push({
          group,
          offset,
          x,
          y,
          z,
          s: m[offset + 8] / sz,
          c: m[offset + 10] / sz,
          width,
          length,
          sx,
          sz,
          baseLength: size[2],
          groundOffset,
        });
        roads.set(id, spans);
      }
    }
  }

  // Shared tangent / profile fit with reciprocal endpoint matching and mild
  // overlap relief. Track nearest compatible partner and nearest on-axis
  // blocker separately so off-axis slivers never block a highway continuation,
  // while true intervening bends or width changes still block bridging past them.
  const copies = new Map<BakedRecipeGroup, Float32Array>();
  for (const spans of roads.values()) {
    const n = spans.length;
    if (n < 2 || n > 512) continue;
    const bestPartner = new Int32Array(n * 2).fill(-1);
    const bestPartnerDist = new Float64Array(n * 2).fill(Infinity);
    const blockerDist = new Float64Array(n * 2).fill(Infinity);

    for (let i = 0; i < n; i++) {
      const a = spans[i];
      for (let j = 0; j < n; j++) {
        if (i === j) continue;
        const b = spans[j];
        const dx = b.x - a.x,
          dz = b.z - a.z;
        const along = dx * a.s + dz * a.c;
        const absAlong = Math.abs(along);
        if (absAlong < 0.25) continue;
        const gap = absAlong - (a.length + b.length) * 0.5;
        if (gap > 12) continue;

        const minW = Math.min(a.width, b.width);
        const latTol = Math.min(1.15, 0.35 * minW);
        const acrossA = Math.abs(dx * a.c - dz * a.s);
        const signA = along > 0 ? 1 : -1;
        const endA = i * 2 + (signA > 0 ? 1 : 0);

        const alongB = -dx * b.s - dz * b.c;
        const signB = alongB > 0 ? 1 : -1;
        const endB = j * 2 + (signB > 0 ? 1 : 0);

        // Facing endpoint vector E = P_b - P_a
        const ax = a.x + signA * 0.5 * a.length * a.s;
        const az = a.z + signA * 0.5 * a.length * a.c;
        const bx = b.x + signB * 0.5 * b.length * b.s;
        const bz = b.z + signB * 0.5 * b.length * b.c;
        const ex = bx - ax,
          ez = bz - az;
        const endDist = Math.hypot(ex, ez);
        const endAcrossA = Math.abs(ex * a.c - ez * a.s);
        const endAcrossB = Math.abs(ex * b.c - ez * b.s);

        const dot = Math.abs(a.s * b.s + a.c * b.c);
        const facingGap =
          endDist <= 0.05 ||
          (ex * signA * a.s + ez * signA * a.c > 0.65 * endDist &&
            -ex * signB * b.s - ez * signB * b.c > 0.65 * endDist);
        // Mild straight overlap on the same carriageway: retract both ends to
        // their shared midpoint to eliminate overdraw and doubled lane paint.
        const mildOverlap =
          gap < -0.02 &&
          gap >= -0.85 &&
          dot > 0.985 &&
          endAcrossA <= 0.5 &&
          endAcrossB <= 0.5 &&
          ex * signA * a.s + ez * signA * a.c < 0 &&
          -ex * signB * b.s - ez * signB * b.c < 0;

        const compatible =
          Math.abs(a.width - b.width) < 0.08 * minW &&
          Math.abs(a.y - b.y) < 0.18 * absAlong + 0.25 &&
          ((gap >= -0.05 &&
            dot > 0.965 &&
            facingGap &&
            endAcrossA <= latTol &&
            endAcrossB <= latTol) ||
            mildOverlap);

        if (compatible) {
          if (absAlong < bestPartnerDist[endA]) {
            bestPartnerDist[endA] = absAlong;
            bestPartner[endA] = endB;
          }
        } else if (acrossA <= latTol) {
          // Only truly on-axis incompatible spans act as intervening blockers.
          if (absAlong < blockerDist[endA]) blockerDist[endA] = absAlong;
        }
      }
    }

    // Collect updated transforms first so span endpoints stay symmetric for
    // both partners, then commit to matrices and refresh span geometry for the
    // downstream footpath-culling spatial index.
    const updates: {
      span: Span;
      cx: number;
      cy: number;
      cz: number;
      ns: number;
      nc: number;
      newLen: number;
    }[] = [];

    for (let i = 0; i < n; i++) {
      const a = spans[i];
      const origBackX = a.x - 0.5 * a.length * a.s;
      const origBackZ = a.z - 0.5 * a.length * a.c;
      const origFrontX = a.x + 0.5 * a.length * a.s;
      const origFrontZ = a.z + 0.5 * a.length * a.c;
      let bxTarget = origBackX,
        bzTarget = origBackZ;
      let fxTarget = origFrontX,
        fzTarget = origFrontZ;
      let changed = false;

      for (const side of [0, 1]) {
        const endA = i * 2 + side;
        const endB = bestPartner[endA];
        if (endB < 0 || bestPartner[endB] !== endA) continue;
        // Reject if an incompatible on-axis span lies closer than the partner.
        if (
          blockerDist[endA] < bestPartnerDist[endA] - 0.05 ||
          blockerDist[endB] < bestPartnerDist[endB] - 0.05
        )
          continue;

        const j = endB >> 1;
        const b = spans[j];
        const signA = side ? 1 : -1;
        const signB = endB & 1 ? 1 : -1;
        const ax = a.x + signA * 0.5 * a.length * a.s;
        const az = a.z + signA * 0.5 * a.length * a.c;
        const bx = b.x + signB * 0.5 * b.length * b.s;
        const bz = b.z + signB * 0.5 * b.length * b.c;
        if (Math.hypot(bx - ax, bz - az) < 0.02) continue;

        const mx = 0.5 * (ax + bx),
          mz = 0.5 * (az + bz);
        if (side) {
          fxTarget = mx;
          fzTarget = mz;
        } else {
          bxTarget = mx;
          bzTarget = mz;
        }
        changed = true;
      }

      if (!changed) continue;
      let vx = fxTarget - bxTarget,
        vz = fzTarget - bzTarget;
      let newLen = Math.hypot(vx, vz);
      if (newLen < a.length * 0.78 || newLen > a.length * 2.6) continue;
      let ns = vx / newLen,
        nc = vz / newLen;
      let cx = 0.5 * (bxTarget + fxTarget),
        cz = 0.5 * (bzTarget + fzTarget);

      // Bound heading adjustment to <= 8.1 deg; otherwise project onto original axis.
      if (ns * a.s + nc * a.c < 0.99) {
        const fExt =
          (fxTarget - origFrontX) * a.s + (fzTarget - origFrontZ) * a.c;
        const bExt =
          (origBackX - bxTarget) * a.s + (origBackZ - bzTarget) * a.c;
        const nextLen = a.length + fExt + bExt;
        if (
          Math.abs(fExt) + Math.abs(bExt) < 0.02 ||
          nextLen < a.length * 0.78 ||
          nextLen > a.length * 2.6
        )
          continue;
        newLen = nextLen;
        ns = a.s;
        nc = a.c;
        cx = a.x + (fExt - bExt) * 0.5 * a.s;
        cz = a.z + (fExt - bExt) * 0.5 * a.c;
      }

      const cy = height(cx, cz) + a.groundOffset;
      updates.push({ span: a, cx, cy, cz, ns, nc, newLen });
    }

    for (const u of updates) {
      const a = u.span;
      const m = copies.get(a.group) ?? a.group.matrices.slice();
      copies.set(a.group, m);
      const k = a.offset;
      const newSz = u.newLen / a.baseLength;
      m[k + 0] = a.sx * u.nc;
      m[k + 2] = -a.sx * u.ns;
      m[k + 8] = newSz * u.ns;
      m[k + 10] = newSz * u.nc;
      m[k + 12] = u.cx;
      m[k + 13] = u.cy;
      m[k + 14] = u.cz;
      a.x = u.cx;
      a.y = u.cy;
      a.z = u.cz;
      a.s = u.ns;
      a.c = u.nc;
      a.length = u.newLen;
      a.sz = newSz;
    }
  }

  // Adjacent carriageways sometimes each bring their own inner footpath.
  // Index the joined surface spans once. Reject only a parallel module centred
  // inside another road at the same grade, never an elevated crossing.
  const cells = new Map<number, Span[]>();
  const cell = (x: number, z: number) =>
    Math.floor(x / 16) * 1024 + Math.floor(z / 16);
  for (const list of roads.values())
    for (const span of list) {
      const key = cell(span.x, span.z);
      const bucket = cells.get(key) ?? [];
      bucket.push(span);
      cells.set(key, bucket);
    }
  const filtered = new Map<BakedRecipeGroup, BakedRecipeGroup>();
  for (const layer of chunk.layers) {
    if (layer.layer !== "roads") continue;
    for (const group of layer.groups) {
      if (!group.sources || !group.recipeId.startsWith("roads.footpath."))
        continue;
      const m = group.matrices;
      const keep: number[] = [];
      for (let i = 0; i < group.count; i++) {
        const k = i * 16,
          x = m[k + 12],
          z = m[k + 14],
          key = cell(x, z);
        const parent = group.sources[i];
        const scale = Math.hypot(m[k + 8], m[k + 10]);
        let covered = false;
        if (
          parent > 0x80000000 &&
          scale &&
          Math.abs(m[k + 13] - height(x, z)) < 0.6
        ) {
          search: for (let a = -1; a <= 1; a++)
            for (let b = -1; b <= 1; b++) {
              const nearby = cells.get(key + a * 1024 + b);
              if (!nearby) continue;
              for (const road of nearby) {
                if (
                  road.group.sources![road.offset / 16] === parent ||
                  Math.abs(m[k + 8] * road.s + m[k + 10] * road.c) <
                    0.97 * scale
                )
                  continue;
                const dx = x - road.x,
                  dz = z - road.z;
                if (
                  Math.abs(dx * road.c - dz * road.s) < road.width / 2 - 0.5 &&
                  Math.abs(dx * road.s + dz * road.c) <= road.length / 2 &&
                  Math.abs(m[k + 13] - road.y) <= 1.25
                ) {
                  covered = true;
                  break search;
                }
              }
            }
        }
        if (!covered) keep.push(i);
      }
      if (keep.length === group.count) continue;
      const matrices = new Float32Array(keep.length * 16),
        colors = new Float32Array(keep.length * 3);
      const sources = new Uint32Array(keep.length);
      keep.forEach((from, to) => {
        matrices.set(m.subarray(from * 16, from * 16 + 16), to * 16);
        colors.set(group.colors.subarray(from * 3, from * 3 + 3), to * 3);
        sources[to] = group.sources![from];
      });
      filtered.set(group, {
        ...group,
        count: keep.length,
        matrices,
        colors,
        sources,
      });
    }
  }
  if (!copies.size && !filtered.size) return chunk;
  return {
    ...chunk,
    layers: chunk.layers.map((layer) =>
      layer.layer !== "roads"
        ? layer
        : {
            ...layer,
            totalInstances: layer.groups.reduce(
              (n, g) => n + (filtered.get(g) ?? g).count,
              0,
            ),
            groups: layer.groups
              .map((g) => {
                if (filtered.has(g)) return filtered.get(g)!;
                const matrices = copies.get(g);
                return matrices ? { ...g, matrices } : g;
              })
              .filter((g) => g.count),
          },
    ),
  };
}
