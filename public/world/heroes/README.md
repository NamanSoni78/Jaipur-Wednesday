# Hero landmark GLBs (Mech3D / Blender exports)

Drop hand-authored hero meshes here (GLB format) and list them in
`manifest.json` next to this file:

```json
{
  "v": 1,
  "items": [
    { "name": "Hawa Mahal", "file": "hawa_mahal.glb", "x": 1359.6, "z": 1476.9, "ry": 0, "s": 1 }
  ]
}
```

- `x`/`z`: world meters (same frame as `public/world/landmarks.json`)
- `y`: world Y; omit to sit on the terrain automatically
- `ry`: yaw radians; `s`: uniform scale
- Casts/receives shadows automatically

When Mech3D (`tools/mech3d_v10_studio.html`) exports a GLB, place it here.
Without a manifest this folder is ignored — the chunk-data heroes built by
`scripts/pipeline/06_heroes.py` remain the baseline (V0.11).
