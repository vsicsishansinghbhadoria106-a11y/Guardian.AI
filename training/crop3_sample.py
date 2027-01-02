"""Image-disjoint public evaluation manifest. Author, crop and condition stay outside prompts."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image

from .crop3_benchmark import historical
from .crop3_models import ROOT
from .crop3_sources import potato, rice, PLDD
from .crop_demo_sample import gujarat, maharashtra, BY
from .crop_phase2_sample import fingerprints
from .crop_phase2_offline import extra

OUT=ROOT/"external"
PIN="d8e29ff1319f3a3950db399c1a36ba58953a96aef23bcd1a2adc00c7963e3001"


def inputs():
    for name in PLDD:
        for data,label in potato(name):
            yield data,"potato",label,"https://doi.org/10.17632/3j4nfkvp2n.1","Singh et al.",BY
    for i,raw in enumerate(rice()):
        if i>=50:
            break
        yield raw,"rice","Unlabelled","https://doi.org/10.17632/jthrm4mj5r.1","Sethy and Pamirelli",BY
    folder=ROOT/"maize-sample"
    for r in json.loads((folder/"cases.json").read_bytes()):
        data=(folder/(r["id"]+".jpg")).read_bytes()
        if sha256(data).hexdigest()!=r["sha256"]:
            raise ValueError("Changed maize file")
        yield data,"maize",r["reference_condition"],r["source"],r["credit"],r["license"]
    yield from maharashtra(32,"crop3:")
    yield from gujarat(5,"crop3:")


SUPPLEMENT="76da4731e4271925a13cb1753069d9d5932592188b84acd402bdcac09750a2a8"


def prepare(supplement=False):
    OUT.mkdir(exist_ok=True)
    known=set()
    signatures=[]
    for _,path,h,_,_ in historical():
        data=path.read_bytes()
        if sha256(data).hexdigest()!=h:
            raise ValueError("Changed history")
        known.add(h)
        signatures.append(next(fingerprints(data)))
    for raw,_,h in extra():
        known.add(h)
        signatures.append(next(fingerprints(raw)))
    print("History excluded",len(known),flush=True)
    aux=json.loads((ROOT/"auxiliary/rows.json").read_bytes())
    known.update(Path(r["path"]).stem for r in aux)
    signatures.extend(r["dhash"] for r in aux)
    quota=dict(potato=30,rice=15,tomato=20,maize=15,other=20)
    counts=Counter()
    classes=Counter()
    rows=[]
    if supplement:
        for r,path in cases(base_only=True):
            known.add(r["sha256"])
            signatures.append(next(fingerprints(path.read_bytes())))
        quota=dict(other=17)
    source_rows=gujarat(10,"phase3-supplement:") if supplement else inputs()
    for raw,crop,label,source,credit,lic in source_rows:
        name=crop if crop in quota else "other"
        if counts[name]>=quota[name] or classes[crop,label]>={"potato":10,"maize":3,"other":2}.get(name,20):
            continue
        digest=sha256(raw).hexdigest()
        if digest in known or len(raw)>12000000:
            continue
        with Image.open(BytesIO(raw)) as im:
            if im.width*im.height>16000000 or im.format not in ("JPEG","PNG"):
                continue
            im.verify()
        views=list(fingerprints(raw))
        if any((a^b).bit_count()<=6 for a in views for b in signatures):
            continue
        known.add(digest)
        signatures.append(views[0])
        counts[name]+=1
        classes[crop,label]+=1
        key=f"P{len(rows)+(84 if supplement else 1):03}"
        path=OUT/(key+".jpg")
        if not path.exists():
            path.open("xb").write(raw)
        if sha256(path.read_bytes()).hexdigest()!=digest or lic!=BY:
            raise ValueError("Invalid sample")
        rows.append(dict(id=key,sha256=digest,reference_crop=crop,reference_condition=label,
                         license=lic,source=source,credit=credit))
        if len(rows)==(17 if supplement else 100):
            break
    print(counts,classes)
    path=OUT/("extra.json" if supplement else "index.json")
    data=json.dumps(rows,sort_keys=True).encode()
    if not path.exists():
        path.open("xb").write(data)
    if path.read_bytes()!=data:
        raise ValueError("Different cohort")
    print("pin",sha256(data).hexdigest())


def cases(base_only=False):
    raw=(OUT/"index.json").read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError("Unreviewed sample")
    rows=json.loads(raw)
    if not base_only and SUPPLEMENT:
        extra=(OUT/"extra.json").read_bytes()
        if sha256(extra).hexdigest()!=SUPPLEMENT:
            raise ValueError("Unreviewed supplement")
        rows.extend(json.loads(extra))
    for r in rows:
        path=OUT/(r["id"]+".jpg")
        if sha256(path.read_bytes()).hexdigest()!=r["sha256"] or r["license"]!=BY:
            raise ValueError("Public photo identity mismatch")
        yield r,path


if __name__=="__main__":
    prepare()
    prepare(True)
