"""Fixed, native-pixel wall-foot crops, identical on both builds and tiers."""
import csv
from pathlib import Path
from PIL import Image, ImageChops, ImageStat

crops = {
    "hawa_mahal": (652, 532, 1140, 572),
    "nahargarh": (482, 440, 725, 491),
    "statue_circle": (541, 408, 753, 454),
    "ramganj": (951, 505, 1100, 562),
}
root = Path("research/qa/part6-w7")


def edge(path, box):
    with Image.open(path) as im:
        assert im.size == (1280, 800)
        patch = im.crop(box).convert("L")
        w, h = patch.size
        diff = ImageChops.difference(patch.crop((0,0,w,h-1)), patch.crop((0,1,w,h)))
        return round(ImageStat.Stat(diff).mean[0], 4)


with (root / "pairs.csv").open() as src, (root / "bases.csv").open("w",newline="") as out:
    writer = csv.writer(out,lineterminator="\n")
    writer.writerow(["pose","left","top","right","bottom","edgeBefore","edgeAfter","delta"])
    for pair in csv.DictReader(src):
        path = Path(pair["after"])
        loc, pose, tier, slot = path.stem.split("__")
        if path.parent.name.startswith("warm") or pose!="establishing" or slot=="night" or loc not in crops:
            continue
        box = crops[loc]
        before, after = [edge(pair[k],box) for k in ("before","after")]
        writer.writerow([path.stem,*box,before,after,round(after-before,4)])
