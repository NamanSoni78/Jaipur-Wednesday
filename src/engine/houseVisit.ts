import * as T from "three";
import type { Entrance } from "../game/objects/thresholds";
import { sittingRoom } from "./sittingRoom";

export function houseVisit(
  canvas: HTMLCanvasElement,
  renderer: T.WebGLRenderer,
) {
  const camera = new T.PerspectiveCamera(73, 1, 0.04, 20);
  camera.rotation.order = "YXZ";
  const keys = new Set<string>();
  const states = new Map<string, { lamp: boolean; closed: boolean }>();
  const hint = document.createElement("div");
  hint.style.cssText =
    "position:absolute;bottom:14%;left:50%;transform:translateX(-50%);padding:10px 16px;background:#211912e6;color:#ffe6ba;font:600 14px system-ui;pointer-events:none;z-index:6;border-radius:5px;text-align:center";
  hint.hidden = true;
  (canvas.parentElement ?? document.body).append(hint);
  let room: ReturnType<typeof sittingRoom> | undefined,
    door: Entrance | undefined,
    active: string | undefined;
  let frames = 0;
  function updateHint() {
    const message = active
      ? "WASD · Walk    /    L · Lamp    /    B · Shutters    /    G · Leave"
      : door
        ? "G · Enter home"
        : "";
    if (hint.textContent !== message) hint.textContent = message;
    hint.hidden = !message || document.pointerLockElement !== canvas;
  }
  function exit() {
    active = undefined;
    door = undefined;
    keys.clear();
    updateHint();
  }
  function down(e: KeyboardEvent) {
    if (
      document.pointerLockElement !== canvas ||
      e.repeat ||
      e.metaKey ||
      e.ctrlKey ||
      e.altKey
    )
      return;
    if (e.code === "KeyG") {
      if (active) exit();
      else if (door && room) {
        active = door.key;
        room.furnish(active);
        if (!states.has(active))
          states.set(active, { lamp: true, closed: false });
        camera.position.set(0, 1.57, 2.82);
        camera.rotation.set(-0.13, 0, 0);
        updateHint();
      }
      return;
    }
    if (!active) return;
    keys.add(e.code);
    const state = states.get(active)!;
    if (e.code === "KeyL") state.lamp = !state.lamp;
    if (e.code === "KeyB") state.closed = !state.closed;
  }
  function up(e: KeyboardEvent) {
    keys.delete(e.code);
  }
  function move(e: MouseEvent) {
    if (active && document.pointerLockElement === canvas) {
      camera.rotation.y -= e.movementX * 0.0022;
      camera.rotation.x = T.MathUtils.clamp(
        camera.rotation.x - e.movementY * 0.0022,
        -1.53,
        1.53,
      );
    }
  }
  function lock() {
    keys.clear();
    updateHint();
  }
  document.addEventListener("keydown", down);
  document.addEventListener("keyup", up);
  document.addEventListener("mousemove", move);
  document.addEventListener("pointerlockchange", lock);
  return {
    get inside() {
      return !!active;
    },
    stats() {
      return {
        active,
        door: door?.key,
        warm: !!room,
        position: active ? camera.position.toArray() : undefined,
        frames,
        state: active ? states.get(active) : undefined,
      };
    },
    approach(next?: Entrance) {
      if (door === next) return;
      door = next;
      if (next && !room) {
        room = sittingRoom();
        // Prepare programs once on approach. Never submit a room draw outdoors.
        renderer.compile(room.scene, camera);
      }
      updateHint();
    },
    exit,
    render(dt: number, aspect: number, night: number) {
      if (!active || !room) return;
      const { lamp, closed } = states.get(active)!;
      room.light(lamp, closed, night);
      if (camera.aspect !== aspect) {
        camera.aspect = aspect;
        camera.updateProjectionMatrix();
      }
      const f = +keys.has("KeyW") - +keys.has("KeyS"),
        r = +keys.has("KeyD") - +keys.has("KeyA");
      const speed = (dt * 2.35) / Math.max(1, Math.hypot(f, r));
      const c = Math.cos(camera.rotation.y),
        s = Math.sin(camera.rotation.y);
      const p = camera.position;
      const x = T.MathUtils.clamp(p.x + speed * (c * r - s * f), -1.66, 1.66);
      const z = T.MathUtils.clamp(p.z - speed * (s * r + c * f), -3.02, 3.01);
      if (Math.abs(x) > 0.9 || Math.abs(p.z) > 1.19) p.x = x;
      if (Math.abs(p.x) > 0.9 || Math.abs(z) > 1.19) p.z = z;
      renderer.info.reset();
      renderer.setRenderTarget(null);
      renderer.render(room.scene, camera);
      frames++;
    },
    dispose() {
      document.removeEventListener("keydown", down);
      document.removeEventListener("keyup", up);
      document.removeEventListener("mousemove", move);
      document.removeEventListener("pointerlockchange", lock);
      hint.remove();
      room?.dispose();
      states.clear();
    },
  };
}
