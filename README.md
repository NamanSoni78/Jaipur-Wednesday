# JAIPUR WEDNESDAY

An open-world game set in a 1:1 real-data Jaipur — Nahargarh hills, the Walled Pink City, Jal Mahal on Man Sagar Lake, Jaigarh Fort — running in a browser tab. GTA-class graphics target: golden-hour lighting, PBR materials, cascaded-style shadows, GTAO, bloom, a full day-night cycle.

**Stack:** Next.js 16 (App Router) · TypeScript · Three.js 0.187 · (planned: Rapier physics, AI-driven NPCs via any OpenAI-compatible API).

## Quickstart.

```bash
npm install
npm run dev        # http://localhost:3000 (in this sandbox: preview panel, port 3000)
# production
npm run build && npm start
```

## Controls (V0.1 world viewer)

| Key | Action |
| --- | --- |
| Mouse | Look (click canvas to lock pointer) |
| W A S D | Fly |
| Q / E | Down / Up |
| Shift | Speed x4 |
| Mouse wheel | Adjust base fly speed |
| M | Big map (click to teleport) |
| Esc | Release pointer |

HUD: stats (FPS, draw calls, triangles, loaded chunks, position), layer toggles, render-distance + quality settings, time-of-day slider, teleport menu.

## Regenerating the world (real Jaipur data)

```bash
cd scripts/pipeline
python3 -m venv ../../tools/venv-pipeline && ../../tools/venv-pipeline/bin/pip install -r requirements.txt
./run_all.sh     # downloads Overture + Copernicus GLO-30, writes public/world/
```

## Data sources & attribution

- Building/road/water/land data: **Overture Maps Foundation** (includes OpenStreetMap under ODbL). Map data (c) OpenStreetMap contributors.
- Elevation: **Copernicus DEM GLO-30** — contains modified Copernicus data.
- Textures: **ambientCG** (CC0) + procedural originals + AI accents.
- All rights respected; attribution is also shown in-app.

## Project discipline (for future agents)

Read in order: `worklog.md` → `PLANV1.md` → `FILESTRUCTURE.md` → `Bugfix.md` → `skills/` (the project skill library). Interfaces are specified in `docs/SPEC-*.md`. Never break a spec; propose a versioned change in `worklog.md` instead.

## Repo

https://github.com/NamanSoni78/Jaipur-Wednesday
