# WORK ORDER A — Engine fixes rebuild (V0.1.1 restore)

Project: Jaipur Wednesday — `/home/z/my-project/download/workspace/jaipur-wednesday`
Task ID: **A** (parallel with task B; do NOT touch files outside your scope)

## Context

The V0.1.1 session's engine work was lost in a sandbox rollback; you are rebuilding it.
The engine currently works (V0.1.0, Next.js 16 + three 0.187, TS strict). Your scope:
`src/engine/sky.ts`, `src/engine/engine.ts`, `src/components/GameShell.tsx`,
plus minimal read-only reference to `src/engine/chunkStreamer.ts`, `src/engine/postfx.ts`,
`src/engine/types.ts`, `src/engine/teleport.ts`, `public/world/landmarks.json`.

DO NOT touch: `public/workers/**` (another agent owns it), `scripts/**`, `public/world/**`.

## Fixes to implement

### A1. BUG-0004 — night sky whitening (sky.ts)

Root cause: `sunDirection(hours, out)` returns the MOON direction at night (elevation
+35°, `moonElevDeg`). `setTimeOfDay()` feeds that same vector into the Three.js `Sky`
dome `sunPosition` uniform → the dome renders a bright "sun above horizon" sky at night.

Fix:
1. Keep `sunDirection()` EXACTLY as-is for the DirectionalLight / shadows (moon at
   night is intended for lighting).
2. Add a new exported-internal function `skySunDirection(hours, out)` returning the
   REAL sun direction: day branch = current formula; night branch (hours > sunsetH or
   hours < sunriseH) = continue the sun BELOW the horizon. Suggested: frac =
   (hours - sunsetH) / (24 - sunsetH + sunriseH) for after-sunset (mirror for
   before-sunrise), elevationDeg = -Math.sin(Math.PI * frac) * maxElevDeg * 0.55,
   azimuth continues the 90→270 sweep. The Sky shader just needs a below-horizon
   sun at night for a dark sky; exact values are not critical.
3. In `setTimeOfDay()`: compute realSun = skySunDirection(...). Use it for:
   - `sky` and `envSky` dome `sunPosition` uniforms (dome + PMREM env must see the
     REAL sun, so night env is dark).
   - `state.isNight` and `state.nightFactor`: use the REAL sun elevationDeg
     (nightFactor = clamp((-elev + 4) / 10, 0, 1) as today).
4. `state.sunDir` (light + `updateShadow`) keeps the existing moon-at-night behavior.

### A2. BUG-0002 — hard shadow edges (engine.ts)

`renderer.shadowMap.type` is currently `BasicShadowMap` (or unset). Change to
`THREE.PCFShadowMap`.

### A3. QA Lab URL parameters (engine.ts + GameShell.tsx)

Add a client-side param system for QA screenshots. Parse `window.location.search`
ONCE in `GameShell.tsx` (it is a client component) before engine creation and pass a
typed options object into the engine. All params optional; absent params = current
default behavior EXACTLY (this is production behavior too — params are pure overrides).

Params:
- `?t=17.5` — hours (0-24). Sets initial time of day (day cycle continues from there).
- `?pr=0.75` — renderer device pixel ratio override (call setPixelRatio).
- `?rd=1600` — render distance in meters → chunk streaming ring radius. Inspect
  `chunkStreamer.ts` for the ring/radius config; add a minimal setter if none exists.
- `?fog=1.5` — FogExp2 density multiplier vs the default the sky system sets.
- `?ao=0` / `?bloom=0` / `?shadows=0` — disable GTAOPass / UnrealBloomPass /
  shadows. Value `1` = force on. Inspect `postfx.ts` + `sky.ts` for the toggle APIs;
  add minimal setters if missing. (There is already `setShadowsEnabled` in sky.ts.)
- `?spawn=hawa` — case-insensitive substring match against `public/world/landmarks.json`
  items (`n` field); first match wins; spawns camera at that landmark (x, z, height
  = hoverM). Coordinate system: world meters, x/east, z/south — read
  `landmarks.json` + `teleport.ts` to wire correctly.
- `?pos=1359.6,1476.9&alt=60&heading=90` — explicit spawn: x,z (meters), alt =
  camera altitude (meters, world Y), heading = yaw degrees (0 = north/-Z, 90 =
  east/+X, matching the sky sun azimuth convention in sky.ts).
- `?auto=1` — skip the title-screen click-through so the game starts immediately
  (QA screenshots). GameShell currently has a start gate — find it and bypass when
  auto=1.
- `spawn`/`pos` beat the default spawn point when present; `pos` beats `spawn`.

Type it cleanly (e.g. `LabParams` interface in `src/engine/types.ts` or inline in
GameShell — your choice, keep it minimal). No console spam except one debug line when
params are present.

### A4. Verify

- `npx tsc --noEmit` must pass clean (node_modules should already be installed; if
  node_modules is missing, wait/retry for up to 3 min — a parallel npm install is
  running).
- Do NOT run the dev server; do NOT run git commands.

## Report back (final message)

- Files changed + key line references.
- The exact function/option names you added for: render-distance setter, fog
  multiplier, postfx toggles, spawn override (so QA scripts can call them).
- Confirmation tsc is clean.
