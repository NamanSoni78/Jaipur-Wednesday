#!/usr/bin/env python3
"""generate_all.py — run every W7 furniture family module, write all recipes."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import common

MODULES = ["chairs", "stools", "sofas", "beds", "bedding", "tables", "storage", "decor", "extras"]


def main() -> int:
    import importlib
    total = 0
    for mod_name in MODULES:
        p = HERE / f"{mod_name}.py"
        if not p.exists():
            print(f"-- skip {mod_name} (not yet written)")
            continue
        print(f"== {mod_name} " + "=" * (60 - len(mod_name)))
        mod = importlib.import_module(mod_name)
        recipes = getattr(mod, "OUT", [])
        before = len(common._WRITTEN)
        common.write(recipes)
        n = len(common._WRITTEN) - before
        total += n
    print(f"\nTOTAL: {len(common._WRITTEN)} recipes -> {common.OUT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
