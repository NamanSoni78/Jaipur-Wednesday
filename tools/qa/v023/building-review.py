"""Export a short offline comparison with original, unscaled PNGs. Run from repo root."""
import base64
import csv
import hashlib
import json
from pathlib import Path
import sys

evidence = Path("research/qa/part6-w7")
rows = {r["path"]:r for r in map(json.loads, Path("tools/qa/ledger-v023/w7.jsonl").read_text().splitlines())}
selection = [
    ("ward15","roofscape","day"),
    ("ward15","row","day"),
    ("ward15","stack","golden"),
    ("tonk_road","pier","night"),
    ("ward15","courtyard","day"),
]
comparisons = ["buildings.csv"]
if "--overlaps" in sys.argv[2:]:
    comparisons = ["overlaps.csv", "brass.csv"]
    selection = [
        ("north_lots","pair","day"),
        ("north_lots","bend","golden"),
        ("north_lots","facades","night"),
        ("east_seam","roofs","day"),
        ("brass_lane","kits","day"),
    ]
if "--rendering" in sys.argv[2:]:
    comparisons = ["rendering.csv"]
    selection = [
        ("north_lots","facades","day"),
        ("north_lots","pair","day"),
        ("north_lots","facades","night"),
        ("north_lots","ridge","day"),
        ("ramganj","establishing","day"),
    ]
if "--neighborhoods" in sys.argv[2:]:
    comparisons = ["neighborhoods.csv"]
    selection = [
        ("hillside","saddle","day"),
        ("hillside","terraces","golden"),
        ("hillside","alley","day"),
        ("hillside","saddle","night"),
        ("north_lots","facades","night"),
    ]
pairs = {}
for comparison in comparisons:
    with (evidence/comparison).open() as f:
        for entry in csv.DictReader(f):
            b,a = (rows[entry[k]] for k in ("before","after"))
            key = (a["location"],a["pose"],a["slot"])
            if key in selection and key not in pairs:
                pairs[key] = (b,a)
images = {}
metadata = []
for key in selection:
    b,a = pairs[key]
    assert all(b[k] == a[k] for k in ("camera","slot","preset","rd","pr","size"))
    sources = [b,a]
    if comparison == "rendering.csv" and a["location"]=="ramganj":
        sources.append(rows[str(evidence/"warm_iter11"/Path(a["path"]).name)])
    for row in sources:
        png = Path(row["path"]).read_bytes()
        assert hashlib.sha256(png).hexdigest() == row["sha256"]
        images[row["path"]] = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
        metadata.append(row)

page = Path(__file__).with_name("w7.html").read_text()
start, end = page.index("const data=await"), page.index("const key=r=>")
inline = "const images="+json.dumps(images)+";\nconst rows="+json.dumps(metadata).replace("<","\\u003c")+";\n"
page = page[:start]+inline+page[end:]
for name,var in (("before","b"),("after","r")):
    source = f'"../../../"+{var}.path'
    assert source in page
    page = page.replace(source, f"images[{var}.path]")
Path(sys.argv[1]).write_text(page)
