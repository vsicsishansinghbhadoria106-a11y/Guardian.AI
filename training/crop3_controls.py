"""New CC BY 2.0 offline-only controls from unused Open Images validation contributors."""
from collections import Counter, defaultdict
import csv
import json
import re

from .openimages import CC, GROUPS, DENY, ROOT, sha, fetch, candidates
from .crop3_models import ROOT as WORK


def controls():
    source=ROOT/"openimages"
    old=candidates(source,extra=True)
    seen={r["group"] for r in old}
    names={}
    for key in ("names.csv","classes.csv"):
        with (source/key).open(encoding="utf8",newline="") as f:
            names.update(csv.reader(f))
    annotations=defaultdict(set)
    with (source/"human.csv").open(encoding="utf8",newline="") as f:
        for row in csv.DictReader(f):
            if row["Confidence"]=="1":
                annotations[row["ImageID"]].add(names.get(row["LabelName"]))
    with (source/"authors.csv").open(encoding="utf8",newline="") as f:
        authors=sorted(csv.DictReader(f),key=lambda r:sha(("crop3:"+r["ImageID"]).encode()))
    out=WORK/"controls"
    out.mkdir(exist_ok=True)
    counts=Counter()
    rows=[]
    for row in authors:
        name=row["ImageID"]
        owner="oi:"+sha(row["AuthorProfileURL"].rstrip("/").casefold().encode())
        labels=annotations[name]
        if (not re.fullmatch("[0-9a-f]{16}",name) or not row["AuthorProfileURL"] or owner in seen
                or not row["Author"] or not row["OriginalLandingURL"].startswith(("https://","http://"))
                or row["License"]!=CC or labels & (DENY|{"Plant","Flower","Tree","Vegetable"})):
            continue
        for category in ("devices","vehicles","animals","buildings","household"):
            if counts[category]>=4 or not labels & GROUPS[category]:
                continue
            path=out/(name+".jpg")
            if not path.exists():
                data=fetch("https://open-images-dataset.s3.amazonaws.com/validation/"+name+".jpg",3000000)
                path.open("xb").write(data)
            rows.append(dict(path=path.name,sha256=sha(path.read_bytes()),source=row["OriginalLandingURL"],
                             credit=row["Author"],license=CC,category=category))
            counts[category]+=1
            seen.add(owner)
            break
        if len(rows)==20:
            break
    if len(rows)!=20:
        raise ValueError("Incomplete controls")
    target=out/"index.json"
    if not target.exists():
        target.open("x").write(json.dumps(rows))
    if json.loads(target.read_bytes())!=rows:
        raise ValueError("Changed control set")
    print(counts)


if __name__=="__main__":
    controls()
