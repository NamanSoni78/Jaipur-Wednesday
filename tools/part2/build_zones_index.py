#!/usr/bin/env python3
"""build_zones_index.py — generate public/world/part2/zones.json.

Scans every public/world/part2/<zone>/zone.json and writes the global index

    { "v": 1, "zones": [ { id, name, chunks, replaces, ... }, ... ] }

(sorted by id). The Part-2 runtime (src/game/objects/part2Loader.ts,
PART2-WORLD-SPEC §9) fetches this file ONCE per session — zone agents never
hand-write it; this tool is the only writer.

Validations (any failure → exit 1, no file written):
  - zone.json is valid JSON with: id (str), name (str), chunks (non-empty
    list of "c<i>_<j>" strings), replaces (object of booleans).
  - zone id == folder name.
  - chunk indices are inside the world grid (gridN from
    public/world/manifest.json; chunk cX_Y covers world x in
    [X*chunkSizeM - sizeM/2, (X+1)*chunkSizeM - sizeM/2], same for z).
  - every chunk file referenced exists: <zone>/chunks/cX_Y.json.
  - NO chunk is owned by two zones (hard ownership error).

Usage:
    python3 tools/part2/build_zones_index.py            # write the index
    python3 tools/part2/build_zones_index.py --check    # validate only
"""

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PART2_DIR = REPO / "public" / "world" / "part2"
MANIFEST = REPO / "public" / "world" / "manifest.json"
INDEX_FILE = PART2_DIR / "zones.json"

CHUNK_RE = re.compile(r"^c(\d+)_(\d+)$")


def fail(msg: str) -> None:
    print(f"[build_zones_index] ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def load_world_grid() -> tuple[int, float, float]:
    """(gridN, chunkSizeM, sizeM) from the world manifest."""
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        fail(f"cannot read {MANIFEST}: {err}")
    try:
        return int(manifest["gridN"]), float(manifest["chunkSizeM"]), float(manifest["sizeM"])
    except (KeyError, TypeError, ValueError):
        fail("manifest.json is missing gridN / chunkSizeM / sizeM")
    raise AssertionError  # unreachable


def validate_chunk_name(zone_id: str, chunk: object, grid_n: int) -> str:
    if not isinstance(chunk, str) or not CHUNK_RE.match(chunk):
        fail(f"zone {zone_id}: chunk id {chunk!r} does not match 'c<i>_<j>'")
    i = int(chunk[1:chunk.index("_")])
    j = int(chunk[chunk.index("_") + 1:])
    if not (0 <= i < grid_n and 0 <= j < grid_n):
        fail(
            f"zone {zone_id}: chunk {chunk} is outside the {grid_n}x{grid_n} world grid"
        )
    return chunk


def main() -> int:
    check_only = "--check" in sys.argv[1:]
    grid_n, _, _ = load_world_grid()

    zones: list[dict] = []
    owner: dict[str, str] = {}  # chunk -> zone id

    if PART2_DIR.is_dir():
        zone_folders = sorted(p for p in PART2_DIR.iterdir() if p.is_dir())
    else:
        zone_folders = []

    for folder in zone_folders:
        zone_file = folder / "zone.json"
        if not zone_file.is_file():
            fail(f"{zone_file} is missing (every part2 zone needs a zone.json)")
        try:
            zone = json.loads(zone_file.read_text(encoding="utf-8"))
        except ValueError as err:
            fail(f"{zone_file} is not valid JSON: {err}")

        if not isinstance(zone, dict):
            fail(f"{zone_file}: zone.json must be a JSON object")
        zid = zone.get("id")
        name = zone.get("name")
        chunks = zone.get("chunks")
        replaces = zone.get("replaces")
        if not isinstance(zid, str) or not zid:
            fail(f"{zone_file}: 'id' must be a non-empty string")
        if zid != folder.name:
            fail(f"{zone_file}: id {zid!r} does not match folder name {folder.name!r}")
        if not isinstance(name, str) or not name:
            fail(f"{zone_file}: 'name' must be a non-empty string")
        is_overlay = zone.get("overlay") is True
        if not isinstance(chunks, list) or (not is_overlay and not chunks):
            fail(f"{zone_file}: 'chunks' must be a non-empty list")
        if not isinstance(replaces, dict):
            fail(f"{zone_file}: 'replaces' must be an object of booleans")
        for key, val in replaces.items():
            if not isinstance(val, bool):
                fail(f"{zone_file}: replaces.{key} must be a boolean, got {val!r}")
        if not is_overlay and replaces.get("buildings") is not True:
            print(
                f"[build_zones_index] WARNING: zone {zid} does not set "
                "replaces.buildings=true — its chunks keep procedural buildings "
                "(unusual; SPEC §3 mandates true for a remake zone)"
            )

        seen_in_zone: set[str] = set()
        for chunk in chunks:
            chunk = validate_chunk_name(zid, chunk, grid_n)
            if chunk in seen_in_zone:
                fail(f"zone {zid}: chunk {chunk} listed twice")
            seen_in_zone.add(chunk)
            other = owner.get(chunk)
            if other is not None:
                fail(f"chunk {chunk} is owned by TWO zones: {other} and {zid}")
            owner[chunk] = zid

            chunk_file = folder / "chunks" / f"{chunk}.json"
            if not chunk_file.is_file():
                fail(f"zone {zid} references {chunk_file} but the file is missing")

        if is_overlay:
            ov_chunks = zone.get("overlayChunks", [])
            if not isinstance(ov_chunks, list):
                fail(f"{zone_file}: 'overlayChunks' must be a list")
            seen_ov: set[str] = set()
            for chunk in ov_chunks:
                chunk = validate_chunk_name(zid, chunk, grid_n)
                if chunk in seen_ov:
                    fail(f"overlay zone {zid}: chunk {chunk} listed twice")
                seen_ov.add(chunk)
                chunk_file = folder / "chunks" / f"{chunk}.json"
                if not chunk_file.is_file():
                    fail(f"overlay zone {zid} references {chunk_file} but the file is missing")

        zones.append(zone)

    zones.sort(key=lambda z: z["id"])
    index = {"v": 1, "zones": zones}

    if check_only:
        print(f"[build_zones_index] OK — {len(zones)} zone(s), {len(owner)} chunk(s) owned")
        return 0

    PART2_DIR.mkdir(parents=True, exist_ok=True)
    INDEX_FILE.write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")
    print(
        f"[build_zones_index] wrote {INDEX_FILE.relative_to(REPO)} "
        f"({len(zones)} zone(s), {len(owner)} chunk(s))"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
