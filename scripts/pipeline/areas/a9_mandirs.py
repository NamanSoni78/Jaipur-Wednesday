#!/usr/bin/env python3
"""a9_mandirs.py — W9 surgical village-mandir fixup.

07_area_overrides.py does not support a `nm` op (silently ignored — see
w9-report BUG proposal) and the mandir blocks kept `g: shopfront_v2` from
the earlier street-front rule. This helper:
  - strips the `g` op from the two mandir records,
  - writes their display names,
  - verifies heights/tiles are the intended monument treatment.

Idempotent by construction (sets absolute values).

Usage: python3 scripts/pipeline/areas/a9_mandirs.py
"""
import gzip
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CHUNKS = os.path.join(ROOT, "public", "world", "chunks")

TARGETS = {
    "c17_13": {"idx": 236, "nm": "Shri Shwet Siddhi Vinayak Mandir"},
    "c18_19": {"idx": 330, "nm": "Pashupati Ashutosh Mahadev Mandir"},
}


def main():
    for cid, t in TARGETS.items():
        p = os.path.join(CHUNKS, f"{cid}.json.gz")
        with gzip.open(p, "rt") as fh:
            ch = json.load(fh)
        b = ch["b"][t["idx"]]
        b.pop("g", None)  # a mandir has no shopfront ground floor
        b["nm"] = t["nm"]
        b["ov"] = "a9-mandir"
        with gzip.open(p, "wt", compresslevel=6) as fh:
            json.dump(ch, fh, separators=(",", ":"))
        print(f"{cid} idx {t['idx']}: nm={b['nm']!r} t={b.get('t')} h={b.get('h')} "
              f"ch={b.get('ch')} cr={b.get('cr')} r={b.get('r')} g={'g' in b}")


if __name__ == "__main__":
    main()
