# PART 1 — 22 WORK ORDERS — DISPATCH GUIDE

Generated: 2026-12-10 | Baseline: v0.16.0 (commit 60ca8ef) | PRs merge into v0.17

Give `part1-work{N}.md` to agent instance {N}. Work1-10 = GLM agents (wide catalogs,
up to 5 subagents each). Work11-22 = Gemini Neon Tasks agents (precision + theme).

| # | Type | Category folder | Title | Min objects |
|---|---|---|---|---|
| 1 | GLM | `walls_gates` | Exterior Walls, Boundary Walls, Fences & Gates | 300 |
| 2 | GLM | `doors` | Doors & Door Hardware | 280 |
| 3 | GLM | `windows` | Windows, Jaali Screens & Shutters | 300 |
| 4 | GLM | `rooftop` | Rooftop World | 320 |
| 5 | GLM | `street` | Street Furniture & Traffic | 280 |
| 6 | GLM | `vegetation` | Vegetation & Nature | 320 |
| 7 | GLM | `furniture` | Furniture — Living & Bedroom | 300 |
| 8 | GLM | `decor` | Interior Decor, Textiles & Electronics | 350 |
| 9 | GLM | `kitchen_bath` | Kitchen & Bath | 280 |
| 10 | GLM | `interior_arch` | Interior Architecture Kit | 250 |
| 11 | GEMINI | `roads` | Road System Kit | 200 |
| 12 | GEMINI | `vehicles` | Static Vehicles | 150 |
| 13 | GEMINI | `power_infra` | Overhead Power & Telecom Infrastructure | 150 |
| 14 | GEMINI | `lights` | Lights & Night Fixtures | 150 |
| 15 | GEMINI | `signage` | Signage & Graphics | 180 |
| 16 | GEMINI | `glass` | Glass, Mirrors & Transparency Library | 100 |
| 17 | GEMINI | `stairs_balconies` | Stairs, Railings, Balconies, Chajjas & Pergolas | 150 |
| 18 | GEMINI | `heritage` | Temple & Heritage Architecture | 150 |
| 19 | GEMINI | `market` | Market & Commerce | 180 |
| 20 | GEMINI | `micro_details` | Micro-Details & Connective Tissue | 200 |
| 21 | GEMINI | `soft_cloth` | Cloth, Soft Props & Celebratory | 180 |
| 22 | GEMINI | `theme` | Master Material & THEME Library (the GTA-6 look bible) | 150 |

**Total minimum: 4920 objects** (stretch ~7080).

Merge order (orchestrator): theme (W22) first for palette review, then W11 roads,
then W1-10 + W13-21 in catalog order; regenerate index.json after all merges.

All agents get: repo URL + PAT + Pollinations key (embedded in work orders),
the locked spec (docs/PART1-OBJECT-SPEC.md), 14 gold samples, /objectlab QA studio,
and the four QA gates (objects:qa / tex:qa / tsc / build).
