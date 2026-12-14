import * as THREE from "three";
import type { Heightfield } from "./heightfield";

type Target = "slab" | "worst" | "pivot";

export interface Survey {
  roads: Float64Array;
  roots: Float64Array;
  roadHeights?: Float64Array;
  rootHeights?: Float64Array;
}

interface Marker {
  x: number;
  y: number;
  z: number;
  yaw: number;
  width: number;
  depth: number;
  top: number;
  dem: number;
  mesh: number;
  low: number;
  high: number;
  center: number;
  delta: number;
  range: number;
  color: string;
}

const RAD = Math.PI / 180;
const settings: Target[] = ["slab", "worst", "pivot"];
const fmt = (m: number) => (m > 0 ? "+" : "") + (m * 100).toFixed(1) + " cm";
const red = "#ff485d",
  cyan = "#4de3ff",
  green = "#5bebaa";

/** Ground-truth inspection only. Project the actual, unmodified placement
 * footprints over the final image so exposure/tonemapping can't alter the key.
 * The table and the CLI both use Heightfield.grade on the 51×51 ground. */
export class GradeOverlay {
  private mode = 0;
  private readonly byGroup = new Map<THREE.Object3D, Survey>();
  private readonly markers: Marker[] = [];
  private readonly view = new THREE.Matrix4();
  private readonly lastView = new THREE.Matrix4();
  private readonly point = new THREE.Vector3();
  private readonly corner = new THREE.Vector3();
  private canvas?: HTMLCanvasElement;
  private dirty = true;

  constructor(
    private readonly field: Heightfield,
    private readonly host: HTMLElement,
  ) {
    const flag = new URLSearchParams(location.search).get("gradeDebug");
    if (flag === "1" || flag === "2" || flag === "3") this.setMode(Number(flag));
    window.addEventListener("keydown", this.toggle);
  }

  add(group: THREE.Object3D, survey: Survey) {
    this.byGroup.set(group, survey);
    this.dirty = true;
  }

  remove(group: THREE.Object3D) {
    if (this.byGroup.delete(group)) this.dirty = true;
  }

  private readonly toggle = (e: KeyboardEvent) => {
    if (e.code !== "F4" || e.repeat || e.altKey || e.ctrlKey || e.metaKey) return;
    e.preventDefault();
    this.setMode((this.mode + 1) % 4);
  };

  private setMode(mode: number) {
    this.mode = mode;
    this.dirty = true;
    if (!mode) {
      this.canvas?.remove();
      this.canvas = undefined;
      this.markers.length = 0;
      return;
    }
    if (!this.canvas) {
      const c = document.createElement("canvas");
      c.className = "jw-grade";
      c.style.cssText = "position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:33";
      this.host.appendChild(c);
      this.canvas = c;
    }
  }

  draw(camera: THREE.PerspectiveCamera) {
    const canvas = this.canvas;
    if (!canvas) return;
    const w = this.host.clientWidth,
      h = this.host.clientHeight;
    if (w < 1 || h < 1) return;
    this.view.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    if (!this.dirty && this.lastView.equals(this.view) && canvas.width === w && canvas.height === h) return;
    this.dirty = false;
    this.lastView.copy(this.view);
    if (canvas.width !== w) canvas.width = w;
    if (canvas.height !== h) canvas.height = h;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    ctx.clearRect(0, 0, w, h);
    const mode = settings[this.mode - 1],
      road = mode !== "pivot";
    const lowLimit = road ? -0.01 : -0.12;
    let buried = 0,
      floating = 0,
      focus: Marker | undefined,
      minDist = Infinity;
    this.markers.length = 0;
    for (const [group, data] of this.byGroup) {
      if (!group.visible || !group.parent) continue;
      const inputs = road ? data.roads : data.roots;
      if (!inputs.length) continue;
      let heights = road ? data.roadHeights : data.rootHeights;
      for (let i = 0, k = 0; i < inputs.length; i += 7, k += 6) {
        const x = inputs[i],
          y = inputs[i + 1],
          z = inputs[i + 2];
        const range = this.point.set(x, y, z).distanceToSquared(camera.position);
        if (range > 240 * 240 || range < 0.25) continue;
        const p = this.point.applyMatrix4(this.view);
        if (p.z < -1 || p.z > 1 || Math.abs(p.x) > 1.15 || Math.abs(p.y) > 1.15) continue;
        if (!heights) {
          heights = this.field.grades(inputs);
          if (road) data.roadHeights = heights;
          else data.rootHeights = heights;
        }
        const center = heights[k + 3],
          low = heights[k + 4],
          high = heights[k + 5];
        const delta = mode === "worst" ? (low < lowLimit ? low : high) : center;
        const color = delta < lowLimit ? red : delta > 0.18 ? cyan : green;
        if (color === red) buried++;
        if (color === cyan) floating++;
        const marker = {
          x,
          y,
          z,
          yaw: inputs[i + 3] * RAD,
          width: inputs[i + 4],
          top: inputs[i + 5],
          depth: inputs[i + 6],
          dem: heights[k],
          mesh: heights[k + 1],
          center,
          low,
          high,
          delta,
          range,
          color,
        };
        this.markers.push(marker);
        const dist = (p.x * w) ** 2 + (p.y * h) ** 2 + range * 0.08;
        if (dist < minDist) {
          focus = marker;
          minDist = dist;
        }
      }
    }
    this.markers.sort((a, b) => b.range - a.range);
    for (const m of this.markers) {
      const p = this.point.set(m.x, m.mesh + 0.07, m.z).applyMatrix4(this.view);
      const cx = (1 + p.x) * 0.5 * w,
        cy = (1 - p.y) * 0.5 * h;
      ctx.beginPath();
      let valid = true;
      if (road) {
        const c = Math.cos(m.yaw),
          s = Math.sin(m.yaw);
        for (let i = 0; i < 4; i++) {
          const dx = (i === 0 || i === 3 ? -0.5 : 0.5) * m.width,
            dz = (i < 2 ? -0.5 : 0.5) * m.depth;
          const x = m.x + c * dx + s * dz,
            z = m.z - s * dx + c * dz;
          const q = this.corner.set(x, this.field.groundMeshHeightAt(x, z) + 0.07, z).applyMatrix4(this.view);
          if (q.z > 1 || q.z < -1) {
            valid = false;
            break;
          }
          const u = (1 + q.x) * 0.5 * w,
            v = (1 - q.y) * 0.5 * h;
          if (!i) ctx.moveTo(u, v);
          else ctx.lineTo(u, v);
        }
        ctx.closePath();
      } else {
        ctx.arc(cx, cy, Math.max(2, Math.min(10, (h * 0.27) / Math.sqrt(m.range))), 0, Math.PI * 2);
      }
      if (!valid) continue;
      ctx.fillStyle = m.color;
      ctx.strokeStyle = m === focus ? "#fff" : m.color;
      ctx.lineWidth = m === focus ? 2 : 1;
      ctx.globalAlpha = m === focus ? 0.62 : 0.32;
      ctx.fill();
      ctx.globalAlpha = m === focus ? 1 : 0.68;
      ctx.stroke();
      if (m === focus) {
        ctx.beginPath();
        ctx.arc(cx, cy, 4, 0, Math.PI * 2);
        ctx.fillStyle = "#fff";
        ctx.fill();
      }
    }
    ctx.globalAlpha = 1;
    const font = Math.max(10, Math.min(14, w / 58));
    ctx.font = "bold " + font + "px monospace";
    const step = Math.ceil(font * 1.5);
    const row = h - 14 - step * (focus ? 3 : 1);
    ctx.fillStyle = "rgba(10,18,27,.94)";
    ctx.fillRect(8, row - step + 2, Math.min(w - 16, font * 39), h - row + step - 10);
    ctx.fillStyle = "#fff";
    const label = road ? (mode === "worst" ? "ROAD FOOTPRINT" : "ROAD CENTRE") : "PLACEMENT PIVOT";
    ctx.fillText("F4   " + label + "   /   " + this.markers.length + " in view (240 m)", 16, row);
    ctx.fillStyle = red;
    ctx.fillText("Buried " + buried + " < " + (lowLimit * 100).toFixed() + " cm", 16, row + step);
    ctx.fillStyle = green;
    ctx.fillText("OK " + (this.markers.length - buried - floating), 16 + font * 13, row + step);
    ctx.fillStyle = cyan;
    ctx.fillText("Float " + floating + " > 18 cm", 16 + font * 21, row + step);
    if (focus) {
      ctx.fillStyle = "#fff";
      const f = focus;
      ctx.fillText(
        "DEM " +
          f.dem.toFixed(2) +
          " m   Ground " +
          f.mesh.toFixed(2) +
          " m   Pivot " +
          f.y.toFixed(2) +
          " m   Δ " +
          fmt(f.y - f.dem),
        16,
        row + step * 2,
      );
      ctx.fillStyle = f.color;
      ctx.fillText(
        road
          ? "Top " +
              (f.y + f.top).toFixed(2) +
              " m   Centre " +
              fmt(f.center) +
              "   Range " +
              fmt(f.low) +
              " … " +
              fmt(f.high)
          : "Pivot − ground " + fmt(f.center),
        16,
        row + step * 3,
      );
    }
  }

  dispose() {
    window.removeEventListener("keydown", this.toggle);
    this.setMode(0);
    this.byGroup.clear();
  }
}
