import { afterCityCommands } from "./roomWarmup";
import type { Plan } from "./roomPlan";
import {
  canVisit,
  throughDoor,
  portal,
  freshKitchen,
  kitchenEntry,
  kitchenSeat,
  kitchenLook,
  type KitchenState,
} from "./kitchenPlan";
import * as T from "three";
import type { Entrance } from "../game/objects/thresholds";
import { RoomRefresh } from "./roomRefresh";
import { sittingRoom } from "./sittingRoom";

export function houseVisit(canvas: HTMLCanvasElement, renderer: T.WebGLRenderer) {
  const camera = new T.PerspectiveCamera(73, 1, 0.04, 20);
  camera.rotation.order = "YXZ";
  const keys = new Set<string>();
  const states = new Map<
    string,
    { lamp: boolean; closed: boolean; desk: boolean; curtains: boolean; kitchen: KitchenState }
  >();
  const hint = document.createElement("div");
  hint.style.cssText =
    "position:absolute;bottom:14%;left:50%;transform:translateX(-50%);padding:10px 16px;background:#211912e6;color:#ffe6ba;font:600 14px system-ui;pointer-events:none;z-index:6;border-radius:5px;text-align:center";
  hint.hidden = true;
  (canvas.parentElement ?? document.body).append(hint);
  let room: ReturnType<typeof sittingRoom> | undefined,
    door: Entrance | undefined,
    active: string | undefined;
  const refresh = new RoomRefresh();
  let cityRevision = 0,
    drape = 0;
  let slide = 0,
    cabinet = 0,
    open = false,
    flowTime = 0;
  const inKitchen = () => camera.position.x > portal.x;
  let cancelWarmup: (() => void) | undefined;
  let frames = 0,
    reflectionMs = 0;
  let plan: Plan = "salon",
    seated = false,
    startedAt = 0,
    firstSubmitMs = 0,
    frameWaitMs = 0,
    firstDrawMs = 0;
  const standing = new T.Vector3(),
    looking = new T.Euler();
  function updateHint() {
    let message = door ? "G · Enter home" : "";
    if (active) {
      const travel = seated
        ? "R · Stand"
        : "WASD · Walk  /  R · Sit  /  K · " + (inKitchen() ? "Main room" : "Kitchen");
      const controls = inKitchen()
        ? "L · Pendant  /  T · Counter light  /  B · Cabinet  /  C · Tap" + (seated ? "" : "  /  U · Sink")
        : "L · Lamp  /  B · Shutters  /  C · Curtains" +
          (plan === "study" ? "  /  T · Desk lamp" : plan === "bedroom" ? "  /  T · Bedside lamp" : "");
      message =
        travel + "  /  E · " + (open ? "Close door" : "Open door") + "  /  " + controls + "  /  G · Leave";
    }
    if (hint.textContent !== message) hint.textContent = message;
    hint.hidden = !message || document.pointerLockElement !== canvas;
  }
  function exit() {
    if (active) states.get(active)!.kitchen.tap = false;
    open = false;
    slide = cabinet = flowTime = 0;
    active = undefined;
    seated = false;
    startedAt = 0;
    door = undefined;
    keys.clear();
    updateHint();
  }
  function down(e: KeyboardEvent) {
    if (document.pointerLockElement !== canvas || e.repeat || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.code === "KeyG") {
      if (active) exit();
      else if (door && room) {
        refresh.invalidate();
        cancelWarmup?.();
        active = door.key;
        startedAt = performance.now();
        frameWaitMs = firstDrawMs = firstSubmitMs = 0;
        plan = room.furnish(active);
        if (!states.has(active))
          states.set(active, {
            lamp: true,
            closed: false,
            desk: false,
            curtains: false,
            kitchen: freshKitchen(),
          });
        cabinet = Number(states.get(active)!.kitchen.cabinet);
        drape = Number(states.get(active)!.curtains);
        camera.position.set(0, 1.57, 2.82);
        camera.rotation.set(-0.13, 0, 0);
        updateHint();
      }
      return;
    }
    if (!active) return;
    refresh.invalidate();
    const state = states.get(active)!;
    // The leaf cannot slide through the eye, even part-way through a visit.
    if (e.code === "KeyE") {
      if (!open || !throughDoor(camera.position.x, camera.position.z)) open = !open;
      updateHint();
      return;
    }
    if (!seated && e.code === "KeyK") {
      // Accessible shortcut. Ordinary WASD movement uses the same opening.
      open = true;
      slide = 1;
      if (inKitchen()) {
        camera.position.set(1.49, 1.57, 2.61);
        camera.rotation.set(-0.108, -1.57, 0);
      } else {
        camera.position.set(...kitchenEntry);
        camera.rotation.set(...kitchenLook);
      }
      keys.clear();
      updateHint();
      return;
    }
    if (e.code === "KeyR") {
      if (seated) {
        camera.position.copy(standing);
        camera.rotation.copy(looking);
      } else {
        standing.copy(camera.position);
        looking.copy(camera.rotation);
        if (inKitchen()) {
          camera.position.set(...kitchenSeat);
          camera.rotation.set(-0.211, 0.027, 0);
        } else {
          camera.position.set(-2.16, 1.33, -0.42);
          camera.rotation.set(-0.18, -1.32, 0);
        }
      }
      seated = !seated;
      keys.clear();
      updateHint();
      return;
    }
    keys.add(e.code);
    if (inKitchen()) {
      const kitchen = state.kitchen;
      if (e.code === "KeyL") kitchen.lamp = !kitchen.lamp;
      if (e.code === "KeyT") kitchen.work = !kitchen.work;
      if (e.code === "KeyB") kitchen.cabinet = !kitchen.cabinet;
      if (e.code === "KeyC") kitchen.tap = !kitchen.tap;
      if (!seated && e.code === "KeyU") {
        camera.position.set(4.84, 1.57, -0.527);
        camera.rotation.set(-0.478, -0.065, 0);
        keys.clear();
      }
      return;
    }
    if (plan !== "salon" && e.code === "KeyT") state.desk = !state.desk;
    if (e.code === "KeyL") state.lamp = !state.lamp;
    if (e.code === "KeyC") state.curtains = !state.curtains;
    if (e.code === "KeyB") state.closed = !state.closed;
  }
  function up(e: KeyboardEvent) {
    keys.delete(e.code);
  }
  function move(e: MouseEvent) {
    if (active && document.pointerLockElement === canvas) {
      refresh.invalidate();
      camera.rotation.y -= e.movementX * 0.0022;
      camera.rotation.x = T.MathUtils.clamp(camera.rotation.x - e.movementY * 0.0022, -1.53, 1.53);
    }
  }
  function lock() {
    keys.clear();
    updateHint();
  }
  window.addEventListener("resize", refresh.invalidate);
  document.addEventListener("visibilitychange", refresh.invalidate);
  canvas.addEventListener("webglcontextrestored", refresh.invalidate);
  document.addEventListener("keydown", down);
  document.addEventListener("keyup", up);
  document.addEventListener("mousemove", move);
  document.addEventListener("pointerlockchange", lock);
  return {
    get warm() {
      return !!room;
    },
    get inside() {
      return !!active;
    },
    stats() {
      return {
        active,
        plan: active ? plan : undefined,
        seated,
        room: active ? (inKitchen() ? "kitchen" : "primary") : undefined,
        slide: active ? slide : undefined,
        cabinet: active ? cabinet : undefined,
        views: active ? room?.views() : undefined,
        drape: active ? drape : undefined,
        firstSubmitMs,
        frameWaitMs,
        firstDrawMs,
        reflectionMs,
        door: door?.key,
        warm: !!room,
        position: active ? camera.position.toArray() : undefined,
        frames,
        skipped: refresh.skipped,
        state: active ? states.get(active) : undefined,
      };
    },
    approach(next: Entrance | undefined, eye: T.Vector3) {
      cityRevision++;
      const target = next && (eye.x - next.x) ** 2 + (eye.z - next.z) ** 2 <= 16 ? next : undefined;
      if (door === target && (!next || room)) return;
      door = target;
      if (next && !room) {
        room = sittingRoom();
        room.furnish(next.key);
        // Prepare programs once on approach. Never submit a room draw outdoors.
        void renderer.compileAsync(room.scene, camera).then((scene) => {
          if (room?.scene !== scene || active || renderer.getContext().isContextLost()) return;
          // Three links during compileAsync, then looks up uniform and
          // attribute locations lazily. Resolve those caches once after
          // link completion. Unknown backends retain lazy first use.
          const gl = renderer.getContext() as WebGL2RenderingContext;
          cancelWarmup = afterCityCommands(
            gl,
            () => {
              const start = performance.now();
              scene.traverse((node) => {
                if (!(node instanceof T.Mesh)) return;
                const props = renderer.properties.get(node.material) as {
                  currentProgram?: { getUniforms?: () => unknown };
                };
                props.currentProgram?.getUniforms?.();
              });
              reflectionMs = performance.now() - start;
            },
            () => cityRevision,
          );
        });
      } else if (room && target) {
        room.furnish(target.key);
      }
      updateHint();
    },
    exit,
    render(dt: number, aspect: number, night: number) {
      if (!active || !room) return;
      if (startedAt) frameWaitMs = performance.now() - startedAt;
      const { lamp, closed, desk, curtains, kitchen } = states.get(active)!;
      function animate(t: number, goal: number) {
        if (t === goal) return goal;
        refresh.invalidate();
        const step = 2.23 * Math.max(0, dt);
        return Math.abs(goal - t) <= step ? goal : t + Math.sign(goal - t) * step;
      }
      slide = animate(slide, Number(open));
      cabinet = animate(cabinet, Number(kitchen.cabinet));
      if (kitchen.tap && room.views().kitchenDrawn) {
        flowTime = (flowTime + dt) % 1024;
        refresh.invalidate();
      }
      const target = Number(curtains);
      if (drape !== target) {
        const step = Math.max(0, dt) * 2.75;
        drape = Math.abs(target - drape) <= step ? target : drape + Math.sign(target - drape) * step;
        refresh.invalidate();
      }

      if (camera.aspect !== aspect) {
        refresh.invalidate();
        camera.aspect = aspect;
        camera.updateProjectionMatrix();
      }
      const f = +keys.has("KeyW") - +keys.has("KeyS"),
        r = +keys.has("KeyD") - +keys.has("KeyA");
      if (!seated && (f || r)) {
        const distance = Math.min(Math.max(dt, 0), 0.23) * 2.35;
        const steps = Math.max(1, Math.ceil(distance / 0.105));
        const speed = distance / (steps * Math.hypot(f, r));
        const c = Math.cos(camera.rotation.y),
          s = Math.sin(camera.rotation.y);
        const p = camera.position;
        const oldX = p.x,
          oldZ = p.z;
        // Substep both axis tests so a delayed frame cannot tunnel through
        // the stone jamb, a partly open door, or a narrow chair leg.
        for (let i = 0; i < steps; i++) {
          const x = p.x + speed * (c * r - s * f),
            z = p.z - speed * (s * r + c * f);
          if (canVisit(plan, x, p.z, open ? slide : 0)) p.x = x;
          if (canVisit(plan, p.x, z, open ? slide : 0)) p.z = z;
        }
        if (oldX !== p.x || oldZ !== p.z) refresh.invalidate();
        if (oldX > portal.x !== inKitchen()) updateHint();
      }
      if (!refresh.needsDraw(performance.now(), night, renderer.toneMappingExposure)) return;
      room.light(lamp, closed, night, desk, drape * drape * (3 - 2 * drape));
      room.rooms(camera, slide, cabinet, kitchen, night, flowTime);
      renderer.info.reset();
      renderer.setRenderTarget(null);
      const drawStart = startedAt ? performance.now() : 0;
      renderer.render(room.scene, camera);
      if (startedAt) {
        // Submission is a CPU measurement, not a GPU fence or display time.
        const submitted = performance.now();
        firstDrawMs = submitted - drawStart;
        firstSubmitMs = submitted - startedAt;
        startedAt = 0;
      }
      frames++;
    },
    dispose() {
      window.removeEventListener("resize", refresh.invalidate);
      document.removeEventListener("visibilitychange", refresh.invalidate);
      canvas.removeEventListener("webglcontextrestored", refresh.invalidate);
      document.removeEventListener("keydown", down);
      document.removeEventListener("keyup", up);
      document.removeEventListener("mousemove", move);
      document.removeEventListener("pointerlockchange", lock);
      hint.remove();
      cancelWarmup?.();
      room?.dispose();
      room = undefined;
      states.clear();
    },
  };
}
