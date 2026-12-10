/**
 * teleport.ts — landmark / map-click flyTo tween.
 *
 * Cinematic arc: position eases (in-out cubic) from the current camera pose
 * to the target hover point with a sinusoidal altitude bump, while the view
 * blends from the current look target to the destination. Any user input
 * (click / key / new teleport) cancels into freecam at the current pose.
 */

import * as THREE from "three";

export interface TeleportSystem {
  readonly active: boolean;
  /** returns true if a flight started */
  start(x: number, z: number, hoverM: number): boolean;
  cancel(): void;
  update(dt: number): void;
  dispose(): void;
}

interface Flight {
  t: number;
  duration: number;
  from: THREE.Vector3;
  to: THREE.Vector3;
  lookFrom: THREE.Vector3;
  lookTo: THREE.Vector3;
  arcH: number;
}

function easeInOutCubic(t: number): number {
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

export function createTeleport(
  camera: THREE.PerspectiveCamera,
  heightAt: (x: number, z: number) => number,
  onEnd: (arrived: boolean) => void,
): TeleportSystem {
  let flight: Flight | null = null;
  const look = new THREE.Vector3();

  return {
    get active() {
      return flight !== null;
    },
    start(x: number, z: number, hoverM: number) {
      if (x < -3960 || x > 3960 || z < -3960 || z > 3960) return false;
      const from = camera.position.clone();
      const groundY = heightAt(x, z);
      const to = new THREE.Vector3(x, groundY + Math.max(8, hoverM), z);
      const dist = from.distanceTo(to);
      const duration = THREE.MathUtils.clamp(dist / 450, 1.2, 3.5);
      // current look direction, projected forward as the flight start view
      const dir = new THREE.Vector3();
      camera.getWorldDirection(dir);
      const lookFrom = from.clone().addScaledVector(dir, 200);
      const lookTo = new THREE.Vector3(x, groundY + 10, z);
      flight = {
        t: 0,
        duration,
        from,
        to,
        lookFrom,
        lookTo,
        arcH: Math.min(120, dist * 0.18),
      };
      return true;
    },
    cancel() {
      if (flight) {
        flight = null;
        onEnd(false);
      }
    },
    update(dt: number) {
      if (!flight) return;
      flight.t += dt / flight.duration;
      const t = Math.min(1, flight.t);
      const e = easeInOutCubic(t);
      camera.position.lerpVectors(flight.from, flight.to, e);
      camera.position.y += Math.sin(Math.PI * t) * flight.arcH;
      look.lerpVectors(flight.lookFrom, flight.lookTo, Math.min(1, e * 1.35));
      camera.lookAt(look);
      if (t >= 1) {
        flight = null;
        onEnd(true);
      }
    },
    dispose() {
      flight = null;
    },
  };
}
