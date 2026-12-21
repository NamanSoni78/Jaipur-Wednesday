import * as THREE from "three";

// Seamless 12 m road sample. Pack stone, binder variation, sealant and
// tar repairs together so the mip chain filters all four at street level.
export function roadWear() {
  const n = 512,
    pixels = new Uint8Array(n * n * 4);
  let seed = 2147;
  const random = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
  const at = (x: number, y: number) => ((y & 511) * n + (x & 511)) * 4;
  const field = new Float32Array(n * n);
  for (const step of [64, 32, 16, 8, 4]) {
    const side = n / step;
    const grid = Float32Array.from({ length: side * side }, () => random() - 0.5);
    const value = (x: number, y: number) => grid[(y % side) * side + (x % side)];
    for (let j = 0; j < n; j++)
      for (let i = 0; i < n; i++) {
        const x = Math.floor(i / step),
          y = Math.floor(j / step);
        const s = i / step - x,
          t = j / step - y;
        field[j * n + i] +=
          ((1 - t) * ((1 - s) * value(x, y) + s * value(x + 1, y)) +
            t * ((1 - s) * value(x, y + 1) + s * value(x + 1, y + 1))) *
          Math.sqrt(step / 64);
      }
  }
  for (let i = 0; i < n * n; i++) {
    pixels[4 * i] = random() * 255;
    pixels[4 * i + 1] = Math.max(0, Math.min(255, 128 + field[i] * 101));
  }
  function fracture(x: number, y: number, angle: number, length: number, fork: boolean) {
    for (let i = 0; i < length; i++) {
      if (i % 6 === 0) angle += (random() - 0.5) * 0.78;
      x += Math.cos(angle);
      y += Math.sin(angle);
      const idx = at(Math.floor(x), Math.floor(y));
      pixels[idx + 2] = Math.max(pixels[idx + 2], (fork ? 180 : 248) * Math.min(1, (length - i) * 0.08));
      if (!fork && random() < 0.022) fracture(x, y, angle + 1.1, 10 + random() * 44, true);
    }
  }
  for (let i = 0; i < 11; i++)
    fracture(random() * n, random() * n, random() * 6.28, 50 + random() * 140, false);
  for (let i = 0; i < 4; i++) {
    const x = random() * n,
      y = random() * n,
      w = 16 + random() * 28,
      h = 12 + random() * 37;
    for (let j = -60; j <= 60; j++)
      for (let k = -60; k <= 60; k++) {
        const idx = at(x + k, y + j);
        const edge = Math.max(Math.abs(k) - w, Math.abs(j) - h) + field[idx / 4] * 3 + random();
        if (edge < 0) pixels[idx + 3] = edge > -1.6 ? 255 : 148;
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
