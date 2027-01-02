import type { WebGLRenderer } from "three";

// Count the actual Three shadow pass, including both sunlight cascades.
// Keep the renderer totals untouched. One frame can include several views.
export function trackShadowWork(renderer: WebGLRenderer) {
  const work = { draws: 0, triangles: 0 };
  const original = renderer.shadowMap.render;
  renderer.shadowMap.render = function (lights, scene, camera) {
    const info = renderer.info.render;
    const draws = info.calls, triangles = info.triangles;
    original.call(this, lights, scene, camera);
    work.draws += info.calls - draws;
    work.triangles += info.triangles - triangles;
  };
  return work;
}

// For a hidden replacement, completion is when it can first cast.
// Removal of its predecessor is handled separately, including demotions.
export function casterChanged(ring: number, hasParent: boolean, visible: boolean) {
  return ring === 1 && hasParent && visible;
}
