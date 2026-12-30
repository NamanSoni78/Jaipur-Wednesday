import { afterCityCommands } from "./roomWarmup";
import { canStand, type Plan } from "./roomPlan";
import * as T from "three";
import type { Entrance } from "../game/objects/thresholds";
import { RoomRefresh } from "./roomRefresh";
import { sittingRoom } from "./sittingRoom";

export function houseVisit(
  canvas: HTMLCanvasElement,
  renderer: T.WebGLRenderer,
) {
  const camera = new T.PerspectiveCamera(73, 1, 0.04, 20);
  camera.rotation.order = "YXZ";
  const keys = new Set<string>();
  const states = new Map<
    string,
    { lamp: boolean; closed: boolean; desk: boolean; curtains: boolean }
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
  let cityRevision = 0, drape = 0;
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
    const message = active
      ? (seated ? "R · Stand" : "WASD · Walk  /  R · Sit") +
        (plan === "study"
          ? "  /  T · Desk lamp"
          : plan === "bedroom"
            ? "  /  T · Bedside lamp"
            : "") +
        "  /  L · Lamp  /  B · Shutters  /  C · Curtains  /  G · Leave"
      : door
        ? "G · Enter home"
        : "";
    if (hint.textContent !== message) hint.textContent = message;
    hint.hidden = !message || document.pointerLockElement !== canvas;
  }
  function exit() {
    active = undefined;
    seated = false;
    startedAt = 0;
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
        refresh.invalidate();
        cancelWarmup?.();
        active = door.key;
        startedAt = performance.now();
        frameWaitMs = firstDrawMs = firstSubmitMs = 0;
        plan = room.furnish(active);
        if (!states.has(active))
          states.set(active, { lamp: true, closed: false, desk: false, curtains: false });
        drape = Number(states.get(active)!.curtains);
        camera.position.set(0, 1.57, 2.82);
        camera.rotation.set(-0.13, 0, 0);
        updateHint();
      }
      return;
    }
    if (!active) return;
    refresh.invalidate();
    if (e.code === "KeyR") {
      if (seated) {
        camera.position.copy(standing);
        camera.rotation.copy(looking);
      } else {
        standing.copy(camera.position);
        looking.copy(camera.rotation);
        camera.position.set(-2.16, 1.33, -0.42);
        camera.rotation.set(-0.18, -1.32, 0);
      }
      seated = !seated;
      keys.clear();
      updateHint();
      return;
    }
    keys.add(e.code);
    const state = states.get(active)!;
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
      const target =
        next && (eye.x - next.x) ** 2 + (eye.z - next.z) ** 2 <= 16
          ? next
          : undefined;
      if (door === target && (!next || room)) return;
      door = target;
      if (next && !room) {
        room = sittingRoom();
        room.furnish(next.key);
        // Prepare programs once on approach. Never submit a room draw outdoors.
        void renderer.compileAsync(room.scene, camera).then((scene) => {
          if (
            room?.scene !== scene ||
            active ||
            renderer.getContext().isContextLost()
          )
            return;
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
      const { lamp, closed, desk, curtains } = states.get(active)!;
      const target = Number(curtains);
      if (drape !== target) {
        const step = Math.max(0,dt)*2.75;
        drape = Math.abs(target-drape) <= step ? target : drape + Math.sign(target-drape)*step;
        refresh.invalidate();
      }

      if (camera.aspect !== aspect) {
        refresh.invalidate();
        camera.aspect = aspect;
        camera.updateProjectionMatrix();
      }
      const f = +keys.has("KeyW") - +keys.has("KeyS"),
        r = +keys.has("KeyD") - +keys.has("KeyA");
      const speed = (dt * 2.35) / Math.max(1, Math.hypot(f, r));
      const c = Math.cos(camera.rotation.y),
        s = Math.sin(camera.rotation.y);
      const p = camera.position;
      const x = p.x + speed * (c * r - s * f);
      const z = T.MathUtils.clamp(p.z - speed * (s * r + c * f), -3.02, 3.01);
      const oldX = p.x,
        oldZ = p.z;
      if (!seated && canStand(plan, x, p.z)) p.x = x;
      if (!seated && canStand(plan, p.x, z)) p.z = z;
      if (oldX !== p.x || oldZ !== p.z) refresh.invalidate();
      if (
        !refresh.needsDraw(
          performance.now(),
          night,
          renderer.toneMappingExposure,
        )
      )
        return;
      room.light(lamp, closed, night, desk, drape*drape*(3-2*drape));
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
