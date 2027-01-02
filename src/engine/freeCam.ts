/**
 * freeCam.ts — pointer-lock fly camera (SPEC-ENGINE §7).
 *
 * Mouse look (yaw/pitch, ±89° clamp), WASD on the camera-yaw plane, Q/E
 * down/up, Shift x4, wheel adjusts base speed 4-120 m/s (default 18),
 * exponential smoothing (0.12/frame made frame-rate independent), camera Y
 * clamped to heightAt(x,z) + 0.6 and world XZ clamped inside the 8 km tile.
 */

import * as THREE from "three";

export interface FreeCamOptions {
  onLockChange?: (locked: boolean) => void;
  suspended?: () => boolean;
  onSpeedChange?: (speed: number) => void;
}

export interface FreeCamSystem {
  readonly locked: boolean;
  readonly baseSpeed: number;
  requestLock(): void;
  exitLock(): void;
  /** advance movement; disabled while intro/teleport own the camera */
  update(dt: number, heightAt: (x: number, z: number) => number): void;
  headingDeg(): number;
  speedKmh(): number;
  /** re-derive yaw/pitch from the camera (after intro / teleport) */
  syncFromCamera(camera: THREE.PerspectiveCamera): void;
  dispose(): void;
}

const MIN_SPEED = 4;
const MAX_SPEED = 120;
const PITCH_LIMIT = THREE.MathUtils.degToRad(89);
const SENSITIVITY = 0.0022;

export function createFreeCam(
  canvas: HTMLCanvasElement,
  camera: THREE.PerspectiveCamera,
  opts: FreeCamOptions = {},
): FreeCamSystem {
  let yaw = 0;
  let pitch = 0;
  let locked = false;
  let baseSpeed = 18;
  const vel = new THREE.Vector3();
  const keys = new Set<string>();

  const forward = new THREE.Vector3();
  const right = new THREE.Vector3();
  const wish = new THREE.Vector3();

  // sync initial orientation
  {
    const e = new THREE.Euler().setFromQuaternion(camera.quaternion, "YXZ");
    yaw = e.y;
    pitch = e.x;
  }

  const applyRotation = () => {
    camera.rotation.order = "YXZ";
    camera.rotation.set(pitch, yaw, 0);
  };

  const onKeyDown = (ev: KeyboardEvent) => {
    // never swallow keys while an overlay input could have focus
    const target = ev.target as HTMLElement | null;
    if (target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA")) return;
    if (opts.suspended?.()) return;
    keys.add(ev.code);
    if (locked && (ev.code === "Space" || ev.code.startsWith("Arrow"))) ev.preventDefault();
  };
  const onKeyUp = (ev: KeyboardEvent) => {
    keys.delete(ev.code);
  };

  const onMouseMove = (ev: MouseEvent) => {
    if (!locked || opts.suspended?.()) return;
    yaw -= ev.movementX * SENSITIVITY;
    pitch -= ev.movementY * SENSITIVITY;
    if (pitch > PITCH_LIMIT) pitch = PITCH_LIMIT;
    if (pitch < -PITCH_LIMIT) pitch = -PITCH_LIMIT;
    if (yaw > Math.PI) yaw -= Math.PI * 2;
    if (yaw < -Math.PI) yaw += Math.PI * 2;
    applyRotation();
  };

  const onPointerLockChange = () => {
    locked = document.pointerLockElement === canvas;
    if (!locked) keys.clear();
    opts.onLockChange?.(locked);
  };

  const onCanvasPointerDown = () => {
    if (!locked) requestLock();
  };

  const onWheel = (ev: WheelEvent) => {
    if (!locked || opts.suspended?.()) return;
    baseSpeed = THREE.MathUtils.clamp(
      baseSpeed * Math.exp(-ev.deltaY * 0.0011),
      MIN_SPEED,
      MAX_SPEED,
    );
    opts.onSpeedChange?.(baseSpeed);
  };

  function requestLock() {
    if (document.pointerLockElement !== canvas) {
      const p = canvas.requestPointerLock() as unknown as Promise<void> | undefined;
      // Chrome returns a promise that rejects when re-locking too fast
      if (p && typeof p.catch === "function") p.catch(() => undefined);
    }
  }

  canvas.addEventListener("pointerdown", onCanvasPointerDown);
  document.addEventListener("pointerlockchange", onPointerLockChange);
  document.addEventListener("mousemove", onMouseMove);
  document.addEventListener("keydown", onKeyDown);
  document.addEventListener("keyup", onKeyUp);
  canvas.addEventListener("wheel", onWheel, { passive: true });

  applyRotation();

  return {
    get locked() {
      return locked;
    },
    get baseSpeed() {
      return baseSpeed;
    },
    requestLock,
    exitLock() {
      if (document.pointerLockElement === canvas) document.exitPointerLock();
    },
    update(dt: number, heightAt: (x: number, z: number) => number) {
      if (!locked) {
        vel.multiplyScalar(Math.max(0, 1 - dt * 6));
        return;
      }
      const boost = keys.has("ShiftLeft") || keys.has("ShiftRight") ? 4 : 1;
      const speed = baseSpeed * boost;

      // yaw-plane basis
      forward.set(-Math.sin(yaw), 0, -Math.cos(yaw));
      right.set(Math.cos(yaw), 0, -Math.sin(yaw));

      const f = (keys.has("KeyW") || keys.has("ArrowUp") ? 1 : 0) -
        (keys.has("KeyS") || keys.has("ArrowDown") ? 1 : 0);
      const r = (keys.has("KeyD") || keys.has("ArrowRight") ? 1 : 0) -
        (keys.has("KeyA") || keys.has("ArrowLeft") ? 1 : 0);
      const v = (keys.has("KeyE") ? 1 : 0) - (keys.has("KeyQ") ? 1 : 0);

      wish.set(0, 0, 0);
      wish.addScaledVector(forward, f);
      wish.addScaledVector(right, r);
      if (wish.lengthSq() > 0) wish.normalize().multiplyScalar(speed);
      wish.y += v * speed * 0.7;

      // frame-rate independent version of lerp(., ., 0.12) @60 fps
      const k = 1 - Math.pow(1 - 0.12, dt * 60);
      vel.lerp(wish, Math.min(1, k));

      camera.position.addScaledVector(vel, dt);

      // terrain + world clamps
      const minY = heightAt(camera.position.x, camera.position.z) + 0.6;
      if (camera.position.y < minY) camera.position.y = minY;
      const bound = 3960;
      if (camera.position.x > bound) camera.position.x = bound;
      if (camera.position.x < -bound) camera.position.x = -bound;
      if (camera.position.z > bound) camera.position.z = bound;
      if (camera.position.z < -bound) camera.position.z = -bound;
    },
    headingDeg() {
      return ((-yaw * 180) / Math.PI % 360 + 360) % 360;
    },
    speedKmh() {
      return vel.length() * 3.6;
    },
    syncFromCamera(cam: THREE.PerspectiveCamera) {
      const e = new THREE.Euler().setFromQuaternion(cam.quaternion, "YXZ");
      yaw = e.y;
      pitch = THREE.MathUtils.clamp(e.x, -PITCH_LIMIT, PITCH_LIMIT);
      vel.set(0, 0, 0);
      applyRotation();
    },
    dispose() {
      canvas.removeEventListener("pointerdown", onCanvasPointerDown);
      document.removeEventListener("pointerlockchange", onPointerLockChange);
      document.removeEventListener("mousemove", onMouseMove);
      document.removeEventListener("keydown", onKeyDown);
      document.removeEventListener("keyup", onKeyUp);
      canvas.removeEventListener("wheel", onWheel);
      keys.clear();
    },
  };
}
