"""Package native capture.mjs runs with explicit image review and matched telemetry."""
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

root = Path("research/qa/part6-w7")
ledger = Path("tools/qa/ledger-v023/w7.jsonl")
old_life = Path("research/qa/part6-w6/streetlife")


def measure(path):
    with Image.open(path) as im:
        assert im.format == "PNG" and im.size == (1280, 800)
        # Average vertical luminance jump in the middle 60% of width,
        # between 38% and 80% of height. Includes clutter and water.
        gray = im.convert("L")
        edge = ImageChops.difference(gray.crop((256,304,1024,640)), gray.crop((256,305,1024,641)))
        return round(ImageStat.Stat(edge).mean[0], 4)


def capture(meta, review, destination=None):
    d = json.loads(meta.read_text())
    phase = d["phase"]
    assert d["pageErrors"] == 0 and d["pr"] == 1 and d["rd"] == 800
    assert d["size"] == [1280,800] and d["name"] == meta.stem
    dest = ("warm_" if d["warmup"] else "")+phase
    if dest == "iter2" and d["preset"] == "high":
        if d["slot"] in ("golden","night") and d["kind"] in ("wide","contact"):
            dest = "calibration"
        if d["pose"] == "visitors" or (old_life / (meta.stem+".png")).exists():
            dest = "streetlife"
    png = meta.with_suffix(".png")
    target = root / (destination or dest) / png.name
    target.parent.mkdir(parents=True,exist_ok=True)
    digest = hashlib.sha256(png.read_bytes()).hexdigest()
    assert digest == d["sha256"]
    if not target.exists():
        shutil.copyfile(png,target)
    assert hashlib.sha256(target.read_bytes()).hexdigest() == digest
    key = ("warm_" if d["warmup"] else "")+phase+"/"+d["name"]
    score, verdict, issue, fix = review[key]
    return dict(path=str(target),location=d["location"],pose=d["pose"],kind=d["kind"],
                slot=d["slot"],preset=d["preset"],phase=phase,camera=[d[k] for k in ("x","y","z","heading","pitch")],
                rd=800,pr=1,pageErrors=0,sha256=digest,size=d["size"],bytes=target.stat().st_size,
                score_self=score,verdict=verdict,what_was_wrong=issue,fix_applied=fix,
                draws=d["drawCalls"],tris=d["triangles"],renderMs=d["renderMsPerFrame"],
                life=d["life"],visibility=d.get("visibility"),warmup=d["warmup"],ticks=d["ticks"],probeRenders=d.get("probeRenders"),darkPct=d["metrics"]["darkPct"],edge=measure(target))


def package():
    review = json.loads(Path(sys.argv[1]).read_text())
    rows = [capture(meta,review) for directory in sys.argv[2:]
            for meta in sorted(Path(directory).glob("*__*.json"))]
    assert len(rows) == len(review)
    ledger.write_text("".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows))
    base = {(Path(r["path"]).name,r["warmup"]):r for r in rows if r["phase"]=="baseline_v0235"}
    with (root/"pairs.csv").open("w",newline="") as f:
        out = csv.writer(f,lineterminator="\n")
        fields = ["edge","darkPct","draws","tris","renderMs"]
        out.writerow(["before","after"]+[k+s for k in fields for s in ("Before","After","Delta")])
        for r in rows:
            b = base.get((Path(r["path"]).name,r["warmup"]))
            if not b or r["phase"]!="iter2":
                continue
            assert all(r[k]==b[k] for k in ("camera","preset","slot","location","rd","pr"))
            out.writerow([b["path"],r["path"]]+[v for k in fields for v in (b[k],r[k],round(r[k]-b[k],4))])


def verify():
    rows = [json.loads(line) for line in ledger.read_text().splitlines()]
    paths = set()
    calibration = set()
    for r in rows:
        p = Path(r["path"])
        assert p not in paths and p.is_relative_to(root)
        paths.add(p)
        assert hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"]
        assert p.stat().st_size == r["bytes"] and measure(p) == r["edge"]
        assert r["rd"] == 800 and r["pr"] == 1 and r["pageErrors"] == 0
        if p.parent.name=="calibration":
            calibration.add((r["location"],r["slot"],r["kind"]))
    expected = {(loc,slot,kind)
                for loc in ("hawa_mahal","jal_mahal","ramganj","statue_circle","nahargarh","tonk_road")
                for slot in ("golden","night") for kind in ("wide","contact")}
    assert calibration == expected and len(paths)>=200
    assert len(list((root/"calibration").glob("*.png"))) == 24
    proof = {p.name for p in paths if p.parent.name=="streetlife"}
    assert {p.name for p in old_life.glob("*.png")} <= proof
    visitors = [r for r in rows if r["pose"]=="visitors"]
    assert len(visitors)>=8 and all(r["life"]["nonRoad"]>=5 for r in visitors)
    with (root/"pairs.csv").open() as f:
        lookup = {r["path"]:r for r in rows}
        for pair in csv.DictReader(f):
            b,a = (lookup[pair[k]] for k in ("before","after"))
            assert all(b[k]==a[k] for k in ("camera","preset","slot","rd","pr","warmup","ticks"))
            assert b["phase"]=="baseline_v0235" and a["phase"]=="iter2"
    extra = root/"corridors.csv"
    if extra.exists():
        with extra.open() as f:
            checks = list(csv.DictReader(f))
        assert len(checks) == 62
        assert {p["after"] for p in checks} == {r["path"] for r in rows if r["phase"]=="iter4" and r["location"]!="ward15"}
        for pair in checks:
            b, a = (lookup[pair[k]] for k in ("before", "after"))
            assert b["phase"]=="iter2" and a["phase"]=="iter4"
            assert all(b[k]==a[k] for k in ("camera","location","pose","preset","slot","rd","pr","warmup","ticks"))
            for field in ("draws","tris","renderMs","edge","darkPct"):
                assert float(pair[field+"Delta"]) == round(a[field]-b[field],4)
    buildings = root/"buildings.csv"
    if buildings.exists():
        with buildings.open() as f:
            checks = list(csv.DictReader(f))
        assert len(checks) == 74
        assert {p["after"] for p in checks} == {
            r["path"] for r in rows if (r["phase"]=="iter7" and r["location"] not in ("north_lots","east_seam")) or
            (r["phase"]=="iter6" and r["location"]!="ward15")
        }
        for pair in checks:
            b, a = (lookup[pair[k]] for k in ("before","after"))
            assert b["phase"]=="iter4" and a["phase"] in ("iter6","iter7")
            assert all(b[k]==a[k] for k in ("camera","location","pose","preset","slot","rd","pr","warmup","ticks"))
            for field in ("draws","tris","renderMs","edge","darkPct"):
                assert float(pair[field+"Before"]) == b[field]
                assert float(pair[field+"After"]) == a[field]
                assert float(pair[field+"Delta"]) == round(a[field]-b[field],4)
    for name, src, dst, count in (
        ("overlaps", "iter7", "iter8", 71),
        ("potato", "baseline_v0235", "iter8", 8),
        ("brass", "iter8", "iter9", 18),
    ):
        sheet = root/(name+".csv")
        expected = {r["path"] for r in rows if r["phase"]==dst and
                    bool(r["warmup"])==(name=="potato") and
                    not (dst=="iter8" and r["location"]=="brass_lane")}
        if not expected and not sheet.exists():
            continue
        with sheet.open() as f:
            checks = list(csv.DictReader(f))
        assert len(checks)==len(expected)==count and {p["after"] for p in checks}==expected
        for pair in checks:
            b, a = (lookup[pair[k]] for k in ("before","after"))
            assert (b["phase"],a["phase"]) == (src,dst)
            if name=="potato":
                assert a["preset"]=="potato" and a["ticks"]==a["warmup"]==2
            assert all(b[k]==a[k] for k in ("camera","location","pose","preset","slot","rd","pr","warmup","ticks","kind"))
            for field in ("draws","tris","renderMs","edge","darkPct"):
                assert float(pair[field+"Before"]) == b[field]
                assert float(pair[field+"After"]) == a[field]
                assert float(pair[field+"Delta"]) == round(a[field]-b[field],4)
    mid = {r["path"] for r in rows if r["phase"]=="iter10"}
    if mid:
        with (root/"shading.csv").open() as f:
            checks = list(csv.DictReader(f))
        assert len(mid)==len(checks)==14 and {p["after"] for p in checks}==mid
        for pair in checks:
            b,a = (lookup[pair[k]] for k in ("before","after"))
            assert b["phase"]=="iter9" and a["warmup"]==2
            assert all(b[k]==a[k] for k in ("camera","location","pose","preset","slot","rd","pr","warmup","ticks","kind"))
            for field in ("draws","tris","renderMs","edge","darkPct"):
                assert float(pair[field+"Delta"])==round(a[field]-b[field],4)
    for sheet,src,dst in (("streaming","iter9","iter11"),("shells","iter11","iter12")):
        warm_paths = {r["path"] for r in rows if r["phase"]==dst and r["warmup"] and r["location"]!="hillside"}
        if not warm_paths:
            continue
        with (root/(sheet+".csv")).open() as f:
            pairs=list(csv.DictReader(f))
        assert len(warm_paths)==len(pairs)==14 and {p["after"] for p in pairs}==warm_paths
        for pair in pairs:
            b,a = (lookup[pair[k]] for k in ("before","after"))
            assert b["phase"]==src
            assert all(b[k]==a[k] for k in ("camera","location","pose","preset","slot","rd","pr","warmup","ticks","kind"))
            for field in ("draws","tris","renderMs","edge","darkPct"):
                assert float(pair[field+"Delta"])==round(a[field]-b[field],4)
    for phase, sheet, direct, count, sources in (
        ("iter12","rendering","baseline12",55,("iter8","iter9")),
        ("iter13","neighborhoods","current",64,("iter12",)),
    ):
        final = {r["path"] for r in rows if r["phase"]==phase and
                 (phase!="iter12" or r["location"]!="hillside")}
        assert len(final)==count
        for name in (sheet,direct):
            with (root/(name+".csv")).open() as f:
                pairs = list(csv.DictReader(f))
            dest = {p["after"] for p in pairs}
            assert dest <= final and len(dest)==len(pairs)
            if name==sheet:
                assert dest == final
            else:
                assert len(dest)==40
            for pair in pairs:
                b,a = (lookup[pair[k]] for k in ("before","after"))
                if name==direct:
                    assert b["phase"]=="baseline_v0235"
                else:
                    assert b["phase"] in sources
                assert all(b[k]==a[k] for k in ("camera","location","pose","preset","slot","rd","pr","warmup","ticks","kind"))
                for field in ("draws","tris","renderMs","edge","darkPct"):
                    assert float(pair[field+"Before"]) == b[field]
                    assert float(pair[field+"After"]) == a[field]
                    assert float(pair[field+"Delta"]) == round(a[field]-b[field],4)
    with (root/"divided.csv").open() as f:
        pairs = list(csv.DictReader(f))
    assert len(pairs)==10
    assert sum(r["phase"]=="trial14" for r in rows)==4
    for side,phase in (("before","splitbase"),("after","iter14")):
        expected={r["path"] for r in rows if r["phase"]==phase}
        assert len(expected)==10 and {p[side] for p in pairs}==expected
    for pair in pairs:
        b,a = (lookup[pair[k]] for k in ("before","after"))
        assert all(b[k]==a[k] for k in ("camera","location","pose","preset","slot","rd","pr","warmup","ticks","kind"))
        for field in ("draws","tris","renderMs","edge","darkPct"):
            assert float(pair[field+"Before"]) == b[field]
            assert float(pair[field+"After"]) == a[field]
            assert float(pair[field+"Delta"]) == round(a[field]-b[field],4)
    # Check warm four-tick benchmarks separately from one-tick pose replays.
    for phase in ("pre17","iter17","iter18","iter19","iter20"):
        assert sum(r["phase"]==phase for r in rows)==6
    for sheet,source,target,count,warmup,ticks in (
        ("bays-first","pre17","iter19",6,2,2),
        ("bays","pre17","iter20",6,2,2),
        ("output-warm","pre15","iter15",6,2,4),
        ("output","iter13","iter15",41,0,1),
        ("baseline15","baseline_v0235","iter15",32,0,1),
    ):
        with (root/(sheet+".csv")).open() as f:
            pairs = list(csv.DictReader(f))
        expected = {r["path"] for r in rows if r["phase"]==target and r["warmup"]==warmup
                    and (sheet!="baseline15" or r["pose"]!="visitors")}
        assert len(expected)==len(pairs)==count and {p["after"] for p in pairs}==expected
        for pair in pairs:
            b,a = (lookup[pair[k]] for k in ("before","after"))
            assert b["phase"]==source and a["ticks"]==ticks
            assert all(b[k]==a[k] for k in ("camera","location","pose","preset","slot","rd","pr","warmup","ticks","kind"))
            for field in ("draws","tris","renderMs","edge","darkPct"):
                assert float(pair[field+"Before"]) == b[field]
                assert float(pair[field+"After"]) == a[field]
                assert float(pair[field+"Delta"]) == round(a[field]-b[field],4)
    for phase in ("iter21","iter22"):
        visits = [r for r in rows if r["phase"] == phase]
        v = {r["pose"]: r for r in visits}
        assert len(visits)==7 and set(v)=={"outside","inside","shut","dark","return","again","walk"}
        assert v["outside"]["house"]["frames"]==0
        assert v["return"]["house"]["frames"]==v["dark"]["house"]["frames"]
        assert v["again"]["sha256"]==v["dark"]["sha256"]
        for pose,r in v.items():
            h = r["house"]
            assert h["warm"] and h["door"]=="c10_10/75"
            assert r["warmup"]==r["ticks"]==2
            if pose in ("outside","return"):
                assert not h.get("active") and r["tris"]>100000
                continue
            assert h["active"]==h["door"]
            assert h["state"]=={"lamp":pose in ("inside","shut"),"closed":pose in ("shut","dark","again")}
            if phase=="iter22":
                assert r["draws"]<=7 and r["tris"]<18000
        if phase=="iter22":
            assert v["walk"]["house"]["position"][0]>.2
    for phase,room,door in (("iter25","salon",75),("iter26","study",73),("iter26","bedroom",77)):
        v={r["pose"]:r for r in rows if r["phase"]==phase and r["location"]==room}
        if room=="salon":
            h=v["approach"]["house"]
            assert h["warm"] and not h.get("door") and h["frames"]==0
        for name in ("outside","inside","seat","stand","return"):
            r=v[name]
            h=r["house"]
            assert h["door"]==f"c10_10/{door}" and h["warm"]
            assert r["ticks"]==r["warmup"]==2
            if name in ("outside","return"):
                assert not h.get("active")
                continue
            assert h["plan"]==room and h["active"]==h["door"]
            assert h["seated"]==(name=="seat") and h["firstSubmitMs"]>0
            assert r["draws"]<=7 and r["tris"]<12000
        assert v["outside"]["house"]["frames"]==0
        assert v["stand"]["house"]["frames"]==v["return"]["house"]["frames"]
        assert v["inside"]["sha256"]==v["stand"]["sha256"]!=v["seat"]["sha256"]
    for phase in ("pre23","iter25","pre26","iter26"):
        s=[r for r in rows if r["phase"]==phase and r["location"]=="slope"]
        assert len(s)==2 and {r["pose"] for r in s}=={"east","west"}
        if phase in ("pre23","pre26"):
            cameras={r["pose"]:r["camera"] for r in s}
        else:
            assert all(cameras[r["pose"]]==r["camera"] for r in s)
    step=[r for r in rows if r["location"]=="doorstep" and r["phase"] in ("pre27","iter27")]
    assert len(step)==2 and {r["phase"] for r in step}=={"pre27","iter27"}
    assert step[0]["camera"]==step[1]["camera"] and step[0]["camera"][-1]==-34
    comparisons = {
        ("iter33","divided","driver"): ("pre33","divided"),
        ("iter33","brahmapuri","shopfront"): ("pre33","brahmapuri"),
        ("iter33","home","outside"): ("pre33","home"),
        ("iter33","home","inside"): ("pre33","home"),
        ("iter34","home","outside"): ("pre33","home"),
        ("iter34","home","inside"): ("pre33","home"),
        ("iter32","bank_north","north"): ("pre31","bank_north"),
        ("iter32","bank_ridge","ridge"): ("pre31","bank_ridge"),
        ("iter43","brahmapuri","shopfront"): ("pre42","brahmapuri"),
        ("iter43","divided","driver"): ("pre42","divided"),
        **{("iter43","bedroom",pose): ("pre42","bedroom") for pose in ("outside","inside","seat")},
        ("iter38","brahmapuri","junction"): ("pre37","brahmapuri"),
        **{("iter38","study",pose): ("pre37","study")
           for pose in ("outside","inside","reading","seat")},
        ("iter36","study","outside"): ("pre35","study"),
        ("iter36","study","inside"): ("pre35","study"),
        ("iter36","brahmapuri","upper"): ("pre35","brahmapuri"),
        ("iter36","brahmapuri","junction"): ("pre35","brahmapuri"),
        ("iter36","divided","overhead"): ("pre35","divided"),
        ("check36","brahmapuri","shopfront"): ("iter33","brahmapuri"),
        ("iter32","banks","south"): ("pre30","banks"),
        ("iter32","slope","east"): ("iter29","slope"),
        ("iter28","home","outside"): ("iter25","salon"),
        ("iter28","home","inside"): ("iter25","salon"),
        ("iter28","home","shut"): ("iter22","home"),
        ("iter28","home","dark"): ("iter22","home"),
        ("iter29","slope","east"): ("iter26","slope"),
        ("iter29","slope","west"): ("iter26","slope"),
        ("iter29","doorstep","west"): ("iter27","doorstep"),
    }
    def frame(phase,location,pose):
        result, = [r for r in rows if (r["phase"],r["location"],r["pose"])==(phase,location,pose)]
        return result
    for key,source in comparisons.items():
        new,old=frame(*key),frame(*source,key[2])
        assert all(new[k]==old[k] for k in ("camera","slot","preset","warmup","ticks"))
        assert new["draws"]<=old["draws"]*1.05 and new["tris"]<=old["tris"]*1.05
        if key[1]=="home":
            h=new["house"]
            if key[2]=="outside":
                assert h["warm"] and h["frames"]==0
            else:
                assert h["active"]=="c10_10/75" and h["frames"]>0
                assert new["draws"]<=7 and new["tris"]<=8820
    trial=frame("iter31","bank_north","north")
    assert trial["verdict"]=="FAIL" and trial["camera"]==frame("iter32","bank_north","north")["camera"]
    assert trial["tris"]>frame("pre31","bank_north","north")["tris"]*1.05
    home={p:frame("iter34","home",p) for p in ("outside","inside","shut","dark","return","again","walk")}
    still=home["inside"]
    prior=frame("iter33","home","inside")
    assert still["sha256"]==prior["sha256"] and still["tris"]==prior["tris"]
    assert still["house"]["skipped"]>0 and still["house"]["frames"]<prior["house"]["frames"]
    assert still["tris"]<.85*frame("pre33","home","inside")["tris"]
    assert len({home[p]["sha256"] for p in ("inside","shut","dark","walk")})==4
    assert home["again"]["sha256"]==home["dark"]["sha256"]
    assert home["return"]["house"]["frames"]==home["dark"]["house"]["frames"]
    assert home["walk"]["house"]["frames"]>home["again"]["house"]["frames"]
    assert home["walk"]["house"]["position"][0]>.2
    approach=frame("iter36","study","outside")["house"]
    assert approach["warm"] and approach["frames"]==0
    off,on,back=[frame("iter36","study",p) for p in ("inside","reading","unlit")]
    assert off["sha256"]==back["sha256"]!=on["sha256"]
    assert off["tris"]<frame("pre35","study","inside")["tris"]
    for i,r in enumerate((off,on,back),1):
        h=r["house"]
        assert h["active"]=="c10_10/73" and h["frames"]==i
        assert h["state"]["desk"]==(i==2) and h["position"]==off["house"]["position"]
        assert r["draws"]==off["draws"] and r["tris"]==off["tris"]
    for phase,source in (("control38","pre37"),("control39","pre37"),
                         ("check38","iter38"),("check39","iter38"),
                         ("iter40","iter38"),("again40","iter38"),("third40","iter38"),
                         ("iter41","iter38"),("again41","iter38"),("third41","iter38")):
        for pose in ("outside","inside"):
            r,ref=frame(phase,"study",pose),frame(source,"study",pose)
            assert all(r[k]==ref[k] for k in ("camera","slot","preset","warmup","ticks","sha256","draws","tris"))
            h=r["house"]
            assert h["warm"] and h["frames"]==int(pose=="inside")
            if phase.endswith(("40","41")) and pose=="inside":
                assert 0 <= h["frameWaitMs"]+h["firstDrawMs"] <= h["firstSubmitMs"]+.001
    for pose in ("inside","reading","seat"):
        old,new=[frame(phase,"study",pose) for phase in ("pre37","iter38")]
        assert old["house"]["position"]==new["house"]["position"]
        assert old["house"]["state"]==new["house"]["state"]
        assert new["tris"]<=.90*old["tris"] and new["draws"]==old["draws"]
    for phase in ("iter42","iter43"):
        off,on,back=[frame(phase,"bedroom",p) for p in ("seat","bedside","bedsideOff")]
        assert off["sha256"]==back["sha256"]!=on["sha256"]
        for index,r in enumerate((off,on,back),2):
            h=r["house"]
            assert h["frames"]==index and h["seated"] and h["active"]=="c10_10/77"
            assert h["position"]==off["house"]["position"] and h["state"]["desk"]==(index==3)
            assert r["tris"]==off["tris"] and r["draws"]==off["draws"]
    for phase in ("iter44","again44","third44","iter45","again45","third45"):
        for pose in ("outside","inside"):
            r,ref=frame(phase,"bedroom",pose),frame("iter43","bedroom",pose)
            assert all(r[k]==ref[k] for k in ("camera","slot","preset","warmup","ticks","sha256"))
            assert r["house"]["warm"] and r["house"]["frames"]==int(pose=="inside")
            assert r["tris"]<=ref["tris"]*1.05 and r["draws"]<=ref["draws"]*1.05
    for location,poses in (("west_highway",("crossing","seam")),("tonk_road",("highway",)),
                           ("brahmapuri",("shopfront",)),("home",("outside","inside","shut","dark"))):
        for pose in poses:
            old,new=[frame(phase,location,pose) for phase in ("pre46","iter47")]
            assert all(old[k]==new[k] for k in ("camera","slot","preset","warmup","ticks","rd","pr"))
            assert new["draws"]<=old["draws"]*1.05 and new["tris"]<=old["tris"]*1.05
            if location=="home":
                if pose=="outside":
                    assert old["house"]["frames"]==new["house"]["frames"]==0
                else:
                    assert all(old["house"][k]==new["house"][k] for k in ("active","position","state"))
                    assert new["tris"]<=old["tris"]-600
    assert len({frame("iter47","home",p)["sha256"] for p in ("inside","shut","dark")})==3
    for location,poses in (("tonk_road",("highway","median","pier")),
                           ("home",("inside","outside")),("brahmapuri",("upper","shopfront"))):
        for pose in poses:
            old=frame("pre48",location,pose)
            phases=["iter49"]
            if location=="tonk_road":
                phases.append("iter50")
            if pose=="median":
                phases.append("again50")
            for phase in phases:
                r=frame(phase,location,pose)
                assert all(r[k]==old[k] for k in ("camera","slot","preset","warmup","ticks","rd","pr"))
                if r["draws"]>old["draws"]*1.05 or r["tris"]>old["tris"]*1.05:
                    assert r["verdict"]=="FAIL"
                if pose=="inside":
                    assert r["house"]["position"]==old["house"]["position"]
                    assert r["tris"]<=old["tris"]-192 and r["draws"]==old["draws"]
                if pose=="outside":
                    assert r["house"]["frames"]==0
    for pose in ("median","highway"):
        old=frame("again50" if pose=="median" else "iter50","tonk_road",pose)
        for phase in ("again51","iter52"):
            r=frame(phase,"tonk_road",pose)
            assert all(r[k]==old[k] for k in ("camera","slot","preset","warmup","ticks","rd","pr"))
            refresh=r["refresh"]
            assert 0<refresh["shadowTriangles"]<=refresh["triangles"]
            assert 0<refresh["shadowDraws"]<=refresh["draws"]
            assert r["tris"]<=old["tris"]*1.05 and r["draws"]<=old["draws"]*1.05
    spike=frame("iter50","tonk_road","median")
    measured=frame("again51","tonk_road","median")
    assert measured["refresh"]["triangles"]==spike["tris"]
    assert measured["tris"]+measured["refresh"]["shadowTriangles"]==spike["tris"]
    assert frame("iter51","home","outside")["house"]["frames"]==0
    assert frame("iter51","home","inside")["tris"]<=frame("iter49","home","inside")["tris"]-384
    for location,poses,source in (("portals",("narrow","carved"),"pre55"),
                                  ("home",("outside","inside"),"iter51")):
        for pose in poses:
            old,new=[frame(ph,location,pose) for ph in (source,"iter55")]
            assert all(new[k]==old[k] for k in ("camera","slot","preset","warmup","ticks","pr","rd"))
            assert new["draws"]<=old["draws"]*1.05 and new["tris"]<=old["tris"]*1.05
            if pose=="inside":
                assert old["house"]["active"]==new["house"]["active"]=="c10_10/75"
                assert new["tris"]<=old["tris"]-112
            if pose=="outside":
                assert new["house"]["warm"] and new["house"]["frames"]==0
    assert not frame("iter54","home","return")["house"].get("active")
    for location,pose,phases in (("waterworks","compound",("iter56","iter57")),
                                 ("market_edge","arcade",("iter56",)),
                                 ("east_corner","plaza",("iter56","iter58"))):
        old=frame("pre56",location,pose)
        for phase in phases:
            new=frame(phase,location,pose)
            assert all(old[k]==new[k] for k in ("camera","slot","preset","warmup","ticks","rd","pr"))
            assert new["tris"]<=old["tris"]*1.05 and new["draws"]<=old["draws"]*1.05
    # Keep the latest street pairs in their actual source series. The
    # lake comparison starts after the carriageway changes.
    for begin,end,location,pose in (
        ("pre90","iter94","gap_fort","bridge"),
        ("pre90","iter94","gap_north","ribbon"),
        ("pre90","iter94","johari_shop","north"),
        ("pre90","iter98","jamwa_east","cutting"),
        ("pre95","iter95","man_sagar_south","walk"),
        ("pre106","iter107","check_c1_14_0","interval"),
        ("pre106","land109","contour_lane","uphill"),
        ("pre106","iter107","contour_lane","uphill"),
        ("pre106","iter107","check_c4_16_0","interval"),
        ("prelots","lots107","valley_row","frontage"),
        ("prelots","lots107","indrapuri_north","frontage"),
        ("before101","iter104","hill_access","climb"),
        ("before101","iter104","check_c2_14_3","interval"),
        ("review98","review100","check_c12_13_10","interval"),
    ):
        before,after=(frame(series,location,pose) for series in (begin,end))
        assert all(before[k]==after[k] for k in ("camera","slot","preset","warmup","ticks","rd","pr"))
        assert before["verdict"]=="FAIL" and before["sha256"]!=after["sha256"]
        assert all(after[k]<=1.05*before[k] for k in ("draws","tris"))
    door,room=(frame("iterlots","valley_row",pose)["house"] for pose in ("outside","inside"))
    assert door["warm"] and door["frames"]==0 and door["door"]==room["active"]=="c13_3/187"
    assert room["plan"]=="bedroom" and room["views"]["primaryDrawn"] and not room["views"]["kitchenBuilt"]
    outside=frame("entry94","storefront","outside")["house"]
    inside=frame("entry94","storefront","inside")["house"]
    assert outside["warm"] and outside["frames"]==0
    assert outside["door"]==inside["active"]=="c13_15/176"
    assert inside["views"]["primaryDrawn"] and not inside["views"]["kitchenBuilt"]
    closed,opened=(frame("kitchen95","salon",pose) for pose in ("latched","reveal"))
    for r in (closed,opened):
        assert r["house"]["active"]=="c10_10/75"
        assert r["house"]["views"]["primaryDrawn"]
        assert r["house"]["views"]["kitchenBuilt"]
    assert closed["house"]["position"]==opened["house"]["position"]
    assert not closed["house"]["views"]["kitchenDrawn"] and opened["house"]["views"]["kitchenDrawn"]
    assert (closed["draws"],opened["draws"])==(1,2)
    assert paths == set(root.rglob("*.png"))
    fails = sum(r["verdict"]=="FAIL" for r in rows)
    assert fails>=10
    print(f"{len(paths)} verified native PNGs, {len(calibration)} calibration, {fails} FAIL")


if __name__ == "__main__":
    if len(sys.argv)>1:
        package()
    verify()
