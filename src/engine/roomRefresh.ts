// The compositor retains the last presented canvas between inputs. Moving
// curtains invalidate each frame only until their target is reached.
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
