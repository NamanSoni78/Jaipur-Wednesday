// Rooms have no animated props or post-processing history. The compositor
// retains the last presented canvas while input and game ticks continue.
export class RoomRefresh {
  private dirty = true;
  private last = -Infinity;
  private night = -1;
  private exposure = -1;
  skipped = 0;

  invalidate = () => {
    this.dirty = true;
  };

  needsDraw(now: number, night: number, exposure: number) {
    // Periodic refresh also covers browser surface restoration and
    // renderer changes without a corresponding DOM event.
    if (
      !this.dirty &&
      now - this.last < 500 &&
      this.night === night &&
      this.exposure === exposure
    ) {
      this.skipped++;
      return false;
    }
    this.dirty = false;
    this.last = now;
    this.night = night;
    this.exposure = exposure;
    return true;
  }
}
