import { canStand, type Plan } from "./roomPlan";
import * as T from "three";

// The pocket door opens along −Z on the right wall. The stone returns
// occupy x=3.14..3.36. Collision margins include the camera near plane.
export const portal = { x: 3.25, z: 2.55, half: 0.66, head: 2.35, slide: 1.4 };
export const kitchenSeat = [6.39, 1.29, 2.76] as const;
export const kitchenEntry = [3.94, 1.57, 2.62] as const;
export const kitchenLook = [-0.205, -0.64, 0] as const;
export interface KitchenState {
  lamp: boolean;
  work: boolean;
  cabinet: boolean;
  tap: boolean;
}
export const freshKitchen = (): KitchenState => ({ lamp: true, work: false, cabinet: false, tap: false });

export function throughDoor(x: number, z: number) {
  return x > 2.87 && x < 3.62 && Math.abs(z - portal.z) < portal.half + 0.17;
}

// Movement and occlusion use the same edge of the sliding panel.
// Hold a 22 cm clearance at either jamb and at the moving stile.
export function canVisit(plan: Plan, x: number, z: number, slide: number) {
  if (x <= 2.87) {
    if (canStand(plan, x, z)) return true;
    // There is a clear crossing beyond the foot of the second divan.
    return plan === "salon" && x > 1.66 && z > 1.66 && z <= 3.01;
  }
  if (x < 3.62) {
    const edge = portal.z + portal.half + 0.015 - portal.slide * slide;
    return (
      slide > 0.01 && z >= Math.max(edge, portal.z - portal.half) + 0.24 && z <= portal.z + portal.half - 0.24
    );
  }
  if (x > 8.19 || z < -1.04 || z > 3.18) return false;
  if (x > 7.53 && z < 1.55) return false; // stone return
  if (x < 4.15 && z < 1.6) return false; // pantry
  if (x > 5.32 && x < 7.46 && z > 1.21 && z < 3.31) return false; // table and bench
  return true;
}

export function roomVisibility() {
  const frustum = new T.Frustum(),
    matrix = new T.Matrix4();
  // Pad the reveals. A conservative extra draw is preferable to a slit
  // when the eye is in the frame or its near plane intersects the panel.
  const opening = new T.Box3(
    new T.Vector3(3.12, -0.04, portal.z - portal.half - 0.06),
    new T.Vector3(3.38, portal.head + 0.06, portal.z + portal.half + 0.06),
  );
  return (camera: T.PerspectiveCamera, slide: number) => {
    const kitchen = camera.position.x > portal.x;
    if (slide <= 0) return { primary: !kitchen, kitchen };
    camera.updateMatrixWorld();
    frustum.setFromProjectionMatrix(
      matrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse),
    );
    opening.min.z = portal.z + portal.half - slide * portal.slide - 0.06;
    const both = throughDoor(camera.position.x, camera.position.z) || frustum.intersectsBox(opening);
    return { primary: !kitchen || both, kitchen: kitchen || both };
  };
}
