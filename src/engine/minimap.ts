/**
 * minimap.ts — HUD minimap + big map (SPEC-ENGINE §8).
 *
 * Bottom-left 220 px north-up canvas crop of world/minimap.png centered on
 * the player, landmark dots, player arrow with view cone; clicking the
 * minimap teleports to that world point. The big map (M) is a fullscreen
 * overlay with the full minimap image, labeled landmark dots, a tag-grouped
 * fast-travel list, and click-to-teleport.
 *
 * Plain TS DOM — no React. All classes live in globals.css.
 */

import type { Landmark } from "./types";

export interface MinimapSystem {
  /** called by the engine every frame; internally throttled to ~10 Hz */
  update(x: number, z: number, headingDeg: number): void;
  setBigMapOpen(open: boolean): void;
  toggleBigMap(): boolean;
  isBigMapOpen(): boolean;
  dispose(): void;
}

interface Style {
  bg: string;
  accent: string;
  ring: string;
  text: string;
}

const TAG_LABELS: Record<string, string> = {
  monument: "Monuments",
  fort: "Forts",
  palace: "Palaces",
  temple: "Temples",
  museum: "Museums",
  market: "Markets",
  gate: "Gates",
  park: "Parks",
  lake: "Lakes",
  transit: "Transit",
  civic: "Civic",
};

const TAG_ORDER = ["monument", "fort", "palace", "temple", "museum", "market", "gate", "park", "lake", "transit", "civic"];

/** world meters spanned by the 220 px minimap */
const MINI_VIEW_M = 1600;
const MINI_PX = 220;

export function createMinimap(
  container: HTMLElement,
  minimapUrl: string,
  landmarks: Landmark[],
  worldSizeM: number,
  onTeleport: (x: number, z: number, label?: string) => void,
): MinimapSystem {
  const style: Style = {
    bg: "rgba(8,10,14,0.92)",
    accent: "#ffb26b",
    ring: "rgba(255,200,150,0.35)",
    text: "#e8ddcf",
  };
  const dpr = Math.min(2, window.devicePixelRatio || 1);

  let playerX = 0;
  let playerZ = 0;
  let heading = 0;
  let lastDraw = 0;
  // W16 (PERF-A): last values actually drawn — skips the canvas redraw when
  // the player has not moved/turned beyond a small epsilon
  let lastDrawX = NaN;
  let lastDrawZ = NaN;
  let lastDrawHeading = NaN;
  let disposed = false;

  /* ------------------------------ image ------------------------------ */
  const img = new Image();
  let imgReady = false;
  img.onload = () => {
    imgReady = true;
    lastDraw = 0; // force redraw
    lastDrawX = NaN; // epsilon gate must not swallow the first map draw
  };
  img.src = minimapUrl;

  /* ---------------------------- mini canvas ---------------------------- */
  const miniWrap = document.createElement("div");
  miniWrap.className = "jw-minimap";
  const miniCanvas = document.createElement("canvas");
  miniCanvas.className = "jw-minimap-canvas";
  miniCanvas.width = MINI_PX * dpr;
  miniCanvas.height = MINI_PX * dpr;
  miniWrap.appendChild(miniCanvas);
  container.appendChild(miniWrap);
  const mctx = miniCanvas.getContext("2d");

  const miniClick = (ev: MouseEvent) => {
    const rect = miniCanvas.getBoundingClientRect();
    if (rect.width < 1) return;
    const px = (ev.clientX - rect.left) / rect.width; // 0..1
    const py = (ev.clientY - rect.top) / rect.height;
    const wx = playerX + (px - 0.5) * MINI_VIEW_M;
    const wz = playerZ + (py - 0.5) * MINI_VIEW_M;
    onTeleport(
      Math.max(-3950, Math.min(3950, wx)),
      Math.max(-3950, Math.min(3950, wz)),
    );
  };
  miniCanvas.addEventListener("click", miniClick);

  function drawMini(): void {
    if (!mctx || disposed) return;
    const ctx = mctx;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const pxPerM = MINI_PX / MINI_VIEW_M;

    ctx.fillStyle = style.bg;
    ctx.fillRect(0, 0, MINI_PX, MINI_PX);

    if (imgReady) {
      const full = worldSizeM * pxPerM; // full-image dest size in px
      const dx = MINI_PX / 2 - (playerX + worldSizeM / 2) * pxPerM;
      const dy = MINI_PX / 2 - (playerZ + worldSizeM / 2) * pxPerM;
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(img, dx, dy, full, full);

      // landmark dots (only those on screen)
      for (const l of landmarks) {
        const lx = (l.x - playerX) * pxPerM + MINI_PX / 2;
        const ly = (l.z - playerZ) * pxPerM + MINI_PX / 2;
        if (lx < -4 || ly < -4 || lx > MINI_PX + 4 || ly > MINI_PX + 4) continue;
        ctx.beginPath();
        ctx.arc(lx, ly, 3, 0, Math.PI * 2);
        ctx.fillStyle = style.accent;
        ctx.fill();
      }
    } else {
      ctx.strokeStyle = style.ring;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.arc(MINI_PX / 2, MINI_PX / 2, 60, 0, Math.PI * 2);
      ctx.stroke();
    }

    // player arrow + view cone (north-up, heading clockwise from north)
    const cx = MINI_PX / 2;
    const cy = MINI_PX / 2;
    const rad = (heading * Math.PI) / 180;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.arc(0, 0, 64, rad - Math.PI / 2 - 0.56, rad - Math.PI / 2 + 0.56);
    ctx.closePath();
    ctx.fillStyle = "rgba(255,178,107,0.10)";
    ctx.fill();
    ctx.rotate(rad);
    ctx.beginPath();
    ctx.moveTo(0, -9);
    ctx.lineTo(6, 7);
    ctx.lineTo(0, 3.5);
    ctx.lineTo(-6, 7);
    ctx.closePath();
    ctx.fillStyle = style.accent;
    ctx.strokeStyle = "rgba(0,0,0,0.55)";
    ctx.lineWidth = 1;
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }

  /* ----------------------------- big map ----------------------------- */
  const big = document.createElement("div");
  big.className = "jw-bigmap";
  big.hidden = true;
  const panel = document.createElement("div");
  panel.className = "jw-bigmap-panel";
  const head = document.createElement("div");
  head.className = "jw-bigmap-head";
  const title = document.createElement("span");
  title.className = "jw-bigmap-title";
  title.textContent = "JAIPUR";
  const closeBtn = document.createElement("button");
  closeBtn.className = "jw-bigmap-close";
  closeBtn.type = "button";
  closeBtn.textContent = "CLOSE";
  const onCloseClick = () => setBigMapOpen(false);
  closeBtn.addEventListener("click", onCloseClick);
  head.appendChild(title);
  head.appendChild(closeBtn);
  const body = document.createElement("div");
  body.className = "jw-bigmap-body";
  const bigCanvas = document.createElement("canvas");
  bigCanvas.className = "jw-bigmap-canvas";
  const list = document.createElement("div");
  list.className = "jw-bigmap-list";
  body.appendChild(bigCanvas);
  body.appendChild(list);
  panel.appendChild(head);
  panel.appendChild(body);
  big.appendChild(panel);
  container.appendChild(big);
  const bctx = bigCanvas.getContext("2d");

  const BIG_PX = 720; // css px, canvas is square
  bigCanvas.width = BIG_PX * dpr;
  bigCanvas.height = BIG_PX * dpr;

  let bigOpen = false;

  function drawBig(): void {
    if (!bctx || disposed) return;
    const ctx = bctx;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#0a0c10";
    ctx.fillRect(0, 0, BIG_PX, BIG_PX);
    const mapPx = BIG_PX - 8;
    const off = 4;
    if (imgReady) {
      ctx.drawImage(img, off, off, mapPx, mapPx);
    }
    const toPx = (wx: number, wz: number): [number, number] => [
      off + ((wx + worldSizeM / 2) / worldSizeM) * mapPx,
      off + ((wz + worldSizeM / 2) / worldSizeM) * mapPx,
    ];

    // landmark dots + labels
    ctx.font = "11px Inter, system-ui, sans-serif";
    ctx.textBaseline = "bottom";
    for (const l of landmarks) {
      const [lx, ly] = toPx(l.x, l.z);
      ctx.beginPath();
      ctx.arc(lx, ly, 4, 0, Math.PI * 2);
      ctx.fillStyle = style.accent;
      ctx.strokeStyle = "rgba(0,0,0,0.6)";
      ctx.lineWidth = 1.5;
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "rgba(0,0,0,0.65)";
      ctx.fillText(l.n, lx + 6, ly + 1);
      ctx.fillStyle = style.text;
      ctx.fillText(l.n, lx + 5, ly);
    }

    // player marker
    const [px, py] = toPx(playerX, playerZ);
    const rad = (heading * Math.PI) / 180;
    ctx.save();
    ctx.translate(px, py);
    ctx.rotate(rad);
    ctx.beginPath();
    ctx.moveTo(0, -8);
    ctx.lineTo(5.5, 6);
    ctx.lineTo(0, 3);
    ctx.lineTo(-5.5, 6);
    ctx.closePath();
    ctx.fillStyle = "#ffffff";
    ctx.strokeStyle = "rgba(0,0,0,0.7)";
    ctx.lineWidth = 1.5;
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }

  function buildList(): void {
    list.textContent = "";
    const groups = new Map<string, Landmark[]>();
    for (const l of landmarks) {
      const arr = groups.get(l.tag) ?? [];
      arr.push(l);
      groups.set(l.tag, arr);
    }
    const tags = [...groups.keys()].sort(
      (a, b) => TAG_ORDER.indexOf(a) - TAG_ORDER.indexOf(b),
    );
    if (tags.length === 0) {
      const empty = document.createElement("div");
      empty.className = "jw-bigmap-empty";
      empty.textContent = "No landmarks available.";
      list.appendChild(empty);
      return;
    }
    for (const tag of tags) {
      const items = groups.get(tag);
      if (!items) continue;
      const h = document.createElement("div");
      h.className = "jw-bigmap-group";
      h.textContent = TAG_LABELS[tag] ?? tag.toUpperCase();
      list.appendChild(h);
      for (const l of items) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "jw-bigmap-item";
        btn.textContent = l.n;
        btn.addEventListener("click", () => {
          setBigMapOpen(false);
          onTeleport(l.x, l.z, l.n);
        });
        list.appendChild(btn);
      }
    }
  }
  buildList();

  const bigClick = (ev: MouseEvent) => {
    const rect = bigCanvas.getBoundingClientRect();
    if (rect.width < 1) return;
    const px = (ev.clientX - rect.left) / rect.width;
    const py = (ev.clientY - rect.top) / rect.height;
    const wx = (px - 0.5) * worldSizeM;
    const wz = (py - 0.5) * worldSizeM;
    onTeleport(
      Math.max(-3950, Math.min(3950, wx)),
      Math.max(-3950, Math.min(3950, wz)),
    );
  };
  bigCanvas.addEventListener("click", bigClick);

  function setBigMapOpen(open: boolean): void {
    bigOpen = open;
    big.hidden = !open;
    if (open) {
      drawBig();
      buildList();
    }
  }

  return {
    update(x: number, z: number, headingDeg: number) {
      playerX = x;
      playerZ = z;
      heading = ((headingDeg % 360) + 360) % 360;
      const now = performance.now();
      if (now - lastDraw > 100) {
        // W16 (PERF-A): 10 Hz cap + skip entirely when nothing changed by
        // more than ~0.5 m / 0.75 deg since the last actual draw
        const changed =
          !Number.isFinite(lastDrawX) ||
          Math.abs(x - lastDrawX) > 0.5 ||
          Math.abs(z - lastDrawZ) > 0.5 ||
          Math.abs(heading - lastDrawHeading) > 0.75;
        if (!changed) return;
        lastDrawX = x;
        lastDrawZ = z;
        lastDrawHeading = heading;
        lastDraw = now;
        drawMini();
        if (bigOpen) drawBig();
      }
    },
    setBigMapOpen,
    toggleBigMap() {
      setBigMapOpen(!bigOpen);
      return bigOpen;
    },
    isBigMapOpen() {
      return bigOpen;
    },
    dispose() {
      disposed = true;
      miniCanvas.removeEventListener("click", miniClick);
      bigCanvas.removeEventListener("click", bigClick);
      closeBtn.removeEventListener("click", onCloseClick);
      miniWrap.remove();
      big.remove();
    },
  };
}
