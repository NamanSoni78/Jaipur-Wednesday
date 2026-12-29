// Uniform reflection can block on earlier city draws even after program
// linking completes. Poll one fence for the first room, never the frame loop.
// If the player beats the fence, let Three resolve uniforms on first use.
export function afterCityCommands(
  gl: WebGL2RenderingContext,
  ready: () => void,
  revision: () => number = () => 0,
) {
  let city = revision();
  let fence = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
  if (!fence) return;
  let timer: ReturnType<typeof setTimeout>;
  let pending = true;
  let remaining = 90;
  function cancel() {
    if (!pending) return;
    pending = false;
    clearTimeout(timer);
    if (!gl.isContextLost()) gl.deleteSync(fence);
  }
  const poll = () => {
    if (!pending || !fence) return;
    if (gl.isContextLost()) return cancel();
    // Another exterior frame can queue behind a signalled fence. In
    // that case the old fence tells us nothing about the current backlog.
    if (revision() !== city) {
      if (--remaining <= 0) return cancel();
      gl.deleteSync(fence);
      city = revision();
      fence = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
      if (!fence) {
        pending = false;
        return;
      }
      gl.flush();
      timer = setTimeout(poll, 4);
      return;
    }
    const status = gl.clientWaitSync(fence, 0, 0);
    if (status === gl.TIMEOUT_EXPIRED && --remaining > 0) {
      timer = setTimeout(poll, 8);
      return;
    }
    cancel();
    if (status === gl.ALREADY_SIGNALED || status === gl.CONDITION_SATISFIED)
      ready();
  };
  gl.flush();
  timer = setTimeout(poll, 0);
  return cancel;
}
