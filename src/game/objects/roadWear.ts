import * as THREE from "three";

// Seamless 12 m road sample. Pack multi-scale crushed aggregate (R), low-repeat
// bitumen/oxidation binder field (G), anti-aliased sealant fractures (B), and
// irregular cold-patch / trench repairs (A) so mipmaps filter cleanly at range.
export function roadWear() {
  const n = 512,
    mask = n - 1,
    pixels = new Uint8Array(n * n * 4);
  let seed = 2147;
  const random = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
  const at = (x: number, y: number) => (((y | 0) & mask) * n + ((x | 0) & mask)) * 4;

  // Periodic quintic-smoothstep value noise for binder oxidation.
  // Restrained 128 px amplitude avoids visible 12 m macro-tiling on highways
  // while preserving natural mid-scale oxidation and C2 wrap continuity.
  const field = new Float32Array(n * n);
  const microField = new Float32Array(n * n);
  const smooth = (t: number) => t * t * t * (t * (t * 6 - 15) + 10);
  const octaves: Array<[number, number, boolean]> = [
    [128, 0.10, false],
    [64, 0.24, false],
    [32, 0.26, false],
    [16, 0.21, true],
    [8, 0.14, true],
    [4, 0.08, true],
  ];
  for (const [step, amp, isMicro] of octaves) {
    const side = n / step;
    const grid = new Float32Array(side * side);
    for (let k = 0; k < grid.length; k++) grid[k] = random() - 0.5;
    const sLut = new Float32Array(step);
    for (let k = 0; k < step; k++) sLut[k] = smooth(k / step);
    const inv = 1 / step;
    for (let j = 0; j < n; j++) {
      const y = (j * inv) | 0;
      const y1 = (y + 1) % side;
      const ty = sLut[j - y * step];
      const row0 = y * side;
      const row1 = y1 * side;
      const dst = j * n;
      for (let i = 0; i < n; i++) {
        const x = (i * inv) | 0;
        const x1 = (x + 1) % side;
        const tx = sLut[i - x * step];
        const a = grid[row0 + x];
        const b = grid[row0 + x1];
        const c = grid[row1 + x];
        const d = grid[row1 + x1];
        const top = a + (b - a) * tx;
        const bot = c + (d - c) * tx;
        const v = (top + (bot - top) * ty) * amp * 2.35;
        field[dst + i] += v;
        if (isMicro) microField[dst + i] += v;
      }
    }
  }

  // Decorrelated multi-scale crushed aggregate in R:
  // Combines micro octaves (<= 16 px), triangular mineral grit, and periodic
  // crushed limestone/quartzite chips + dark air-void pits (zero Math.sqrt).
  const agg = new Float32Array(n * n);
  for (let i = 0; i < n * n; i++) {
    const grit = (random() + random()) * 0.5 - 0.5;
    agg[i] = 0.5 + grit * 0.50 + microField[i] * 0.42;
  }

  const chipCount = 13500;
  for (let c = 0; c < chipCount; c++) {
    const cx = random() * n;
    const cy = random() * n;
    const isLight = random() < 0.62;
    const rad = random() < 0.76 ? 1.2 + random() * 0.85 : 2.15 + random() * 1.1;
    const delta = isLight ? 0.17 + random() * 0.25 : -(0.15 + random() * 0.22);
    const ri = Math.ceil(rad);
    const invR2 = 1 / (rad * rad);
    const bx = Math.floor(cx);
    const by = Math.floor(cy);
    for (let dy = -ri; dy <= ri; dy++) {
      const py = (by + dy) & mask;
      const row = py * n;
      const dy2 = dy * dy;
      for (let dx = -ri; dx <= ri; dx++) {
        const u = 1 - (dx * dx + dy2) * invR2;
        if (u <= 0) continue;
        const px = (bx + dx) & mask;
        agg[row + px] += delta * u * u;
      }
    }
  }

  for (let i = 0; i < n * n; i++) {
    pixels[4 * i] = Math.max(0, Math.min(255, Math.round(agg[i] * 255)));
    pixels[4 * i + 1] = Math.max(0, Math.min(255, Math.round(128 + field[i] * 118)));
  }

  // Anti-aliased tapered sealant cracks (B channel) with soft cross-section.
  function stampCrack(cx: number, cy: number, strength: number, radius: number) {
    const ri = Math.ceil(radius);
    const bx = Math.floor(cx);
    const by = Math.floor(cy);
    const invR2 = 1 / (radius * radius);
    for (let dy = -ri; dy <= ri; dy++) {
      const py = (by + dy) & mask;
      const row = py * n;
      const oy = by + dy - cy;
      const oy2 = oy * oy;
      for (let dx = -ri; dx <= ri; dx++) {
        const ox = bx + dx - cx;
        const u = 1 - (ox * ox + oy2) * invR2;
        if (u <= 0) continue;
        const val = Math.round(strength * Math.min(1, u * 1.35));
        const px = (bx + dx) & mask;
        const idx = (row + px) * 4;
        if (val > pixels[idx + 2]) pixels[idx + 2] = val;
      }
    }
  }

  function fracture(x: number, y: number, angle: number, length: number, fork: boolean) {
    let curAngle = angle;
    for (let i = 0; i < length; i++) {
      if (i % 5 === 0) curAngle += (random() - 0.5) * 0.62;
      x += Math.cos(curAngle);
      y += Math.sin(curAngle);
      const taper = Math.min(1, i * 0.14) * Math.min(1, (length - i) * 0.09);
      const strength = (fork ? 175 : 245) * taper;
      const radius = fork ? 0.92 : 1.18;
      stampCrack(x, y, strength, radius);
      if (!fork && i > 10 && i < length - 14 && random() < 0.023) {
        const sign = random() < 0.5 ? 1 : -1;
        fracture(x, y, curAngle + sign * (0.72 + random() * 0.58), 16 + random() * 40, true);
      }
    }
  }
  for (let i = 0; i < 9; i++) {
    fracture(random() * n, random() * n, random() * Math.PI * 2, 50 + random() * 110, false);
  }

  // Organic multi-lobe cold-patch repairs + 1 narrow utility trench patch (A channel).
  const patches: Array<{ x: number; y: number; r: number }> = [];
  let attempts = 0;
  while (patches.length < 4 && attempts < 60) {
    attempts++;
    const isTrench = patches.length === 3;
    const x = random() * n;
    const y = random() * n;
    const w = isTrench ? 28 + random() * 18 : 16 + random() * 16;
    const h = isTrench ? 7 + random() * 5 : 13 + random() * 14;
    const r = Math.hypot(w, h) + 14;
    let overlaps = false;
    for (const p of patches) {
      let dx = Math.abs(x - p.x);
      let dy = Math.abs(y - p.y);
      if (dx > n * 0.5) dx = n - dx;
      if (dy > n * 0.5) dy = n - dy;
      if (Math.hypot(dx, dy) < r + p.r) {
        overlaps = true;
        break;
      }
    }
    if (overlaps) continue;
    patches.push({ x, y, r });
    const theta = random() * Math.PI;
    const ct = Math.cos(theta);
    const st = Math.sin(theta);
    // Secondary offset lobe breaks elliptical/boxy symmetry on pothole patches.
    const lobeX = isTrench ? 0 : (random() - 0.5) * w * 0.9;
    const lobeY = isTrench ? 0 : (random() - 0.5) * h * 0.9;
    const lobeW = w * (0.55 + random() * 0.25);
    const lobeH = h * (0.55 + random() * 0.25);
    const span = Math.ceil(Math.max(w, h) + 18);
    for (let dy = -span; dy <= span; dy++) {
      for (let dx = -span; dx <= span; dx++) {
        const lx = dx * ct + dy * st;
        const ly = -dx * st + dy * ct;
        const idx = at(x + dx, y + dy);
        const f = field[idx >> 2];
        let dist: number;
        if (isTrench) {
          const qx = Math.abs(lx) / w;
          const qy = Math.abs(ly) / h;
          dist = Math.max(qx, qy) + f * 0.28;
        } else {
          const d1 = Math.hypot(lx / w, ly / h);
          const d2 = Math.hypot((lx - lobeX) / lobeW, (ly - lobeY) / lobeH);
          dist = Math.min(d1, d2) + f * 0.42;
        }
        if (dist < 1.04) {
          const inner = Math.max(0, Math.min(1, (1.04 - dist) / 0.16));
          const edgeBead = Math.exp(-Math.pow((dist - 0.93) / 0.08, 2)) * 0.24;
          const val = Math.round(Math.min(255, inner * 165 + edgeBead * 145));
          if (val > pixels[idx + 3]) pixels[idx + 3] = val;
        }
      }
    }
  }

  // Couple fresh bitumen patches and poured crack sealant subtly into G so
  // asphaltRoughness() gives them smoother grazing-angle specular contrast
  // against dusty rough aggregate with zero extra texture fetches or loops.
  for (let i = 0; i < n * n; i++) {
    const idx = i * 4;
    const crackSmooth = (pixels[idx + 2] / 255) * 42;
    const patchSmooth = (pixels[idx + 3] / 255) * 52;
    if (crackSmooth > 0 || patchSmooth > 0) {
      pixels[idx + 1] = Math.max(20, Math.round(pixels[idx + 1] - Math.max(crackSmooth, patchSmooth)));
    }
  }

  const texture = new THREE.DataTexture(pixels, n, n);
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  texture.minFilter = THREE.LinearMipmapLinearFilter;
  texture.magFilter = THREE.LinearFilter;
  texture.generateMipmaps = true;
  texture.needsUpdate = true;
  return texture;
}

// The terrain infill and every slab use the same phase and reflectance.
// Only lane-relative tyre polishing and kerb dust fade at a crossing.
export const asphaltGLSL = `
uniform sampler2D uRoadWear;
vec3 asphaltAt(float wet, float polish, float detail, vec4 wear, float fleck) {
  float binder = wear.g-.5;
  float repair = wear.a;
  float grain = mix(.26,.58,detail)*fleck;
  vec3 base = vec3(.072,.071,.074)*(1.+.36*binder+grain);
  float chip = clamp((fleck-.05)*2.8,0.,1.);
  base = mix(base, base*vec3(1.06,1.01,.93), chip*.55*detail);
  float dust = clamp((.46-.68*polish)*(.14+max(0.,binder)),0.,.28)*(1.-wet);
  base += vec3(.011,.0095,.0075)*dust;
  return base*(1.-.18*polish-.30*repair-.58*wear.b*detail)*(1.-.36*wet);
}
float asphaltRoughness(float wet, float polish, float binder) {
  float dry = .80 + .24*(binder-.5) - .25*polish;
  return clamp(mix(dry,.22-.08*polish,wet),.14,.94);
}`;
