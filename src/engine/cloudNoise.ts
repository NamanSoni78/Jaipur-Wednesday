import * as THREE from "three";

// Tileable weather field. The old sky rebuilt four lattice octaves and
// nine Worley neighbours per ray step (including every sun-shadow step).
// Separate channels keep coverage, billows and shear independently tunable.
// No PNG fetch, Math.random, canvas, worker dependency or per-frame uploads.
export function cloudPixels(seed = 0x4a57) {
  const size = 256;
  const data = new Uint8Array(size * size * 4);
  const noise = new Float32Array(size * size);
  for (let i = 0; i < noise.length; i++) {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    noise[i] = seed / 4294967296;
  }
  function value(x: number, z: number, cells: number, layer: number) {
    const u = x * cells,
      v = z * cells,
      i = u | 0,
      j = v | 0,
      mask = cells - 1;
    const a = u - i,
      b = v - j,
      s = a * a * (3 - 2 * a),
      t = b * b * (3 - 2 * b);
    const l = i & mask,
      r = (i + 1) & mask,
      n = (j & mask) * size,
      f = ((j + 1) & mask) * size;
    return (
      (1 - t) * ((1 - s) * noise[layer + n + l] + s * noise[layer + n + r]) +
      t * ((1 - s) * noise[layer + f + l] + s * noise[layer + f + r])
    );
  }
  for (let row = 0; row < size; row++) {
    const z = (row + 0.5) / size;
    for (let col = 0; col < size; col++) {
      const x = (col + 0.5) / size;
      const idx = 4 * (row * size + col);
      const a = value(x, z, 8, 0),
        b = value(x, z, 16, 8 * size),
        c = value(x, z, 32, 24 * size),
        d = value(x, z, 64, 56 * size),
        e = value(x, z, 128, 120 * size);
      let nearest = 1;
      const u = x * 32,
        v = z * 32;
      for (let j = (v | 0) - 1; j <= (v | 0) + 1; j++) {
        for (let i = (u | 0) - 1; i <= (u | 0) + 1; i++) {
          const k = (j & 31) * size + (i & 31) + 160;
          const dx = u - i - noise[k],
            dz = v - j - noise[k + 32];
          nearest = Math.min(nearest, dx * dx + dz * dz);
        }
      }
      data[idx] = Math.round(255 * (0.54 * a + 0.24 * b + 0.13 * c + 0.065 * d + 0.025 * e));
      data[idx + 1] = Math.round(255 * (1 - Math.sqrt(nearest)));
      data[idx + 2] = Math.round(255 * (0.49 * c + 0.34 * d + 0.17 * e));
      data[idx + 3] = Math.round(255 * (0.54 * b + 0.28 * c + 0.18 * e));
    }
  }
  return data;
}

export function cloudNoise(data: Uint8Array = cloudPixels()) {
  if (data.length !== 256 * 256 * 4) throw Error("Unexpected cloud field size");
  const map = new THREE.DataTexture(data, 256, 256, THREE.RGBAFormat);
  map.name = "Jaipur · periodic cloud field";
  map.wrapS = map.wrapT = THREE.RepeatWrapping;
  map.magFilter = THREE.LinearFilter;
  map.minFilter = THREE.LinearMipmapLinearFilter;
  map.generateMipmaps = true;
  map.needsUpdate = true;
  return map;
}
