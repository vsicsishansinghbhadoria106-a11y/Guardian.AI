"""A frozen, image-disjoint public-photo challenge. No locked study partitions."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
from itertools import chain
import json
import time

import numpy as np
from PIL import Image, ImageOps

from crop_scan import vision
from . import crop_demo_maize as maize
from .crop_demo_sample import gujarat, maharashtra, BY
from .crop_phase2_capture import ROOT, eligible, provider, quality, PUBLIC, collect, second
from .crop_phase2_offline import extra

BASE = ROOT/"fresh"
PIN = "62e5e299abe970652e77cddca6c1b72aaea939703058c9969bd6050171d108ac"


def fingerprints(raw):
    with Image.open(BytesIO(raw)) as im:
        im.draft("L",(64,64))
        plane = ImageOps.exif_transpose(im).convert("L").resize((48,48))
    for orientation in [None,*Image.Transpose]:
        view = plane.transpose(orientation) if orientation is not None else plane
        grid = np.asarray(view.resize((9,8), Image.Resampling.LANCZOS))
        yield int.from_bytes(np.packbits(grid[:,1:]>grid[:,:-1]).tobytes(),"big")


def corn():
    target = ROOT/"field-maize"
    maize.prepare(target,salt="phase2:",limit=4)
    for row in json.loads((target/"cases.json").read_text()):
        yield ((target/(row["id"]+".jpg")).read_bytes(),"maize",row["reference_condition"],
               row["source"],row["credit"],row["license"])


def assemble():
    BASE.mkdir(exist_ok=True,parents=True)
    seen = set()
    signatures = []
    for _,path,digest in eligible():
        raw = path.read_bytes()
        if sha256(raw).hexdigest()!=digest:
            raise ValueError("Changed prior photo")
        seen.add(digest)
        signatures.append(next(fingerprints(raw)))
    for raw,_,digest in extra():
        seen.add(digest)
        signatures.append(next(fingerprints(raw)))
    print("prior photos excluded",len(seen))
    counts = Counter()
    rows = []
    for raw,crop,label,url,author,rights in chain(gujarat(9,"phase2:"),
                                                maharashtra(12,"phase2:"),corn()):
        group = (crop,label)
        if counts[group] >= (4 if crop=="tomato" else 2):
            continue
        digest = sha256(raw).hexdigest()
        if digest in seen:
            continue
        views = list(fingerprints(raw))
        if any((x^y).bit_count()<=6 for x in views for y in signatures):
            continue
        signatures.append(views[0])
        seen.add(digest)
        counts[group] += 1
        name = f"F{len(rows)+1:03d}"
        dest=BASE/(name+".jpg")
        if not dest.exists():
            dest.open("xb").write(raw)
        elif sha256(dest.read_bytes()).hexdigest()!=digest:
            raise ValueError("Sample order changed")
        rows.append(dict(id=name,sha256=digest,reference_crop=crop,reference_condition=label,
                         source=url,credit=author,license=rights))
    data = json.dumps(rows,indent=2).encode()
    print("image count",len(rows),"pin",sha256(data).hexdigest())
    if len(rows)<50 or PIN and sha256(data).hexdigest()!=PIN:
        raise ValueError("Incomplete or changed sample")
    path=BASE/"cases.json"
    if path.exists():
        if path.read_bytes()!=data:
            raise ValueError("Changed manifest")
    else:
        path.open("xb").write(data)


def fresh():
    data=(BASE/"cases.json").read_bytes()
    if sha256(data).hexdigest()!=PIN:
        raise ValueError("Sample identity")
    for row in json.loads(data):
        if row["source"] not in PUBLIC or row["license"]!=BY:
            raise ValueError("Check rights")
        yield BASE,row


def local():
    predict = vision.engine()
    for base,row in fresh():
        name,digest = row["id"],row["sha256"]
        path = base/(name+".jpg")
        raw = path.read_bytes()
        if sha256(raw).hexdigest()!=digest:
            raise ValueError("Changed photo")
        photo=quality.inspect(raw)
        if photo.issue:
            continue
        dest=base/"local-v1"/(name+".json")
        dest.parent.mkdir(exist_ok=True)
        if not dest.exists():
            start=time.monotonic()
            response=predict(photo.image)
            with dest.open("x") as f:
                json.dump(dict(sha256=digest,response=response,seconds=time.monotonic()-start),f)
        saved=json.loads(dest.read_text())
        if saved["sha256"]!=digest:
            raise ValueError("Cache identity")
        if saved["response"]["domain"]>=.005:
            yield name,path,digest


if __name__=="__main__":
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("task",choices=["assemble","local","public-free-gemini","detail","identity"])
    task=cli.parse_args().task
    if task=="assemble":
        assemble()
    elif task=="local":
        print(len(list(local())))
    elif task=="public-free-gemini":
        collect(local(),[provider.ACTIVE],"fresh")
    elif task=="identity":
        collect(second(local(),"fresh",identity=True),[provider.MODEL],"fresh-identity",baseline=True)
    else:
        collect(second(local(),"fresh"),[provider.MODEL],"fresh-detail",detail=True)
