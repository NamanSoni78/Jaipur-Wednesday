/**
 * Opt-in compositor scaling. The canvas, DOM and capture dimensions stay
 * fixed. Suppress resize churn from isolated spikes, loading and background
 * tabs. A failed upshift lengthens the next recovery window.
 */
export class ResolutionGovernor {
  scale = 1;
  private elapsed = 0;
  private sampleCount = 0;
  private smoothed = 16.7;
  private healthyMs = 0;
  private recoveryMs = 6000;
  private sinceRise = Infinity;

  reset() {
    this.scale = 1;
    this.elapsed = this.sampleCount = this.healthyMs = 0;
    this.smoothed = 16.7;
    this.recoveryMs = 6000;
    this.sinceRise = Infinity;
  }

  sample(ms: number): boolean {
    if (ms > 250 || ms <= 0) return false;
    const cost = Math.min(50, ms);
    this.smoothed += (cost - this.smoothed) * 0.075;
    this.elapsed += ms;
    this.sinceRise += ms;
    this.sampleCount++;
    this.healthyMs = this.smoothed < 17.6 ? this.healthyMs + ms : 0;
    if (this.elapsed < 1400 || this.sampleCount < 30) return false;
    this.elapsed = this.sampleCount = 0;
    if (this.smoothed > 20 && this.scale > 0.625) {
      this.scale -= 0.125;
      this.healthyMs = 0;
      if (this.sinceRise < 4000) this.recoveryMs = Math.min(48000, this.recoveryMs * 2);
      return true;
    }
    if (this.healthyMs >= this.recoveryMs && this.scale < 1) {
      this.scale += 0.125;
      this.sinceRise = this.healthyMs = 0;
      return true;
    }
    return false;
  }
}
