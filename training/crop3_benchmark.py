"""Frozen specialist development probes. Cache vectors outside Git and never send them."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import time

import numpy as np
from PIL import Image, ImageOps
import psutil

from .crop3_models import ROOT, asset
from .crop_demo_capture import cases, PUBLIC
from .crop_phase2_sample import fresh

SIKKIM = "745d0ec10b330e76d07ade1327042cab0647d6509e04caa6734fa392c0df0ef7"
FIELD = {
    "mobile":("ec1ca9809c3ae1eb8610/mixed-11d521498e36","839d8d02f469724581929d26c5783dc8ab3e59b1ad6820aa6b0ee5e68a5b79a3"),
    "b0":("9edb000db20bdc9efba7/mixed-628e4e4145af","f3c43bb6e6977351f87b03f433bbc2d3e14f0b1f071b76ee464cc995209d092a"),
}


def labels(key):
    if key in FIELD:
        return ["tomato/"+x for x in ("early blight","late blight","healthy","unknown")]
    if key.startswith("maize"):
        return ["mixed/healthy","maize/common rust","maize/blight","cassava/mosaic","bean/spot"]
    names=json.loads(asset("labels"))["id2label"]
    crops={"Corn_(maize)":"maize","Pepper,_bell":"bell pepper"}
    result=[]
    for i in range(38):
        host,cause=names[str(i)].split("___")
        cause=cause.replace("_"," ").strip().lower().removeprefix("tomato ")
        result.append(crops.get(host,host.lower())+"/"+cause)
    return result[7:11]+result[18:23]+result[28:] if key=="fasal" else result


def inputs(im,key):
    im=im.convert("RGB")
    if key in FIELD:
        return np.asarray(im.resize((160,160),Image.Resampling.BILINEAR),np.float32)[None]
    if key.startswith("maize"):
        return np.asarray(im.resize((224,224),Image.Resampling.BILINEAR),np.float32)[None]/255
    if key=="fasal":
        im=ImageOps.fit(im,(224,224),method=Image.Resampling.BILINEAR)
    elif key=="dino":
        w,h=im.size
        im=im.resize((w*256//min(w,h),h*256//min(w,h)),Image.Resampling.BICUBIC)
        x,y=(im.width-224)//2,(im.height-224)//2
        im=im.crop((x,y,x+224,y+224))
    else:
        raise ValueError("Unknown graph")
    arr=np.asarray(im,np.float32)/255
    if key=="dino":
        arr -= [.485,.456,.406]
        arr /= [.229,.224,.225]
    return np.ascontiguousarray(arr.transpose(2,0,1)[None])


def probability(logits):
    x=np.exp(logits-logits.max())
    return x/x.sum()


class Engine:
    def __init__(self,key):
        import onnxruntime as ort
        self.key=key
        self.names=labels(key)
        if key in FIELD:
            sub,pin=FIELD[key]
            path=Path(".local/field")/sub
            model=(path/"model.onnx").read_bytes()
            if sha256(model).hexdigest()!=pin:
                raise ValueError("Unrecognized export")
            self.temp=[h["temperature"] for h in json.loads((path/"manifest.json").read_bytes())["calibration"]]
        else:
            model=asset(key)
        options=ort.SessionOptions()
        options.intra_op_num_threads=2
        options.inter_op_num_threads=1
        options.add_session_config_entry("session.intra_op.allow_spinning","0")
        self.session=ort.InferenceSession(model,sess_options=options,providers=["CPUExecutionProvider"])
        self.size=len(model)
        self.output=self.session.get_outputs()[0].name
        self.input=self.session.get_inputs()[0].name

    def __call__(self,im):
        x=inputs(im,self.key)
        raw=self.session.run([self.output],{self.input:x})[0]
        expected=7 if self.key in FIELD else len(self.names)
        if raw.shape!=(1,expected) or not np.isfinite(raw).all():
            raise ValueError("Output contract")
        p=raw[0]
        domain=[]
        if self.key=="dino":
            p=probability(p)
        elif self.key in FIELD:
            domain=probability(p[4:]/self.temp[1]).tolist()
            p=probability(p[:4]/self.temp[0])
        if p.min() < 0 or abs(p.sum()-1) > (.025 if self.key=="maize8" else .001):
            raise ValueError("Activation contract")
        return p.tolist(),domain


def historical():
    for base,r in [*cases(),*fresh()]:
        if r["source"] in PUBLIC:
            yield r["id"],base/(r["id"]+".jpg"),r["sha256"],r["reference_crop"],r["reference_condition"]
    base=Path(".local/sikkim-examples-v3")
    raw=(base/"index.json").read_bytes()
    if sha256(raw).hexdigest()!=SIKKIM:
        raise ValueError("Demo identity")
    for i,r in enumerate(json.loads(raw)["examples"]):
        yield f"S{i:03}",base/(r["key"]+".jpg"),r["key"],"tomato",r["folder"][7:].replace("_"," ").lower()


def read_image(path,digest):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError("Public photo changed")
    with Image.open(BytesIO(raw)) as im:
        if im.width*im.height>30_000_000 or getattr(im,"n_frames",1)!=1:
            raise ValueError("Unsafe pixel count")
        im=ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((960,960))
        return im


def measure(key,rows,group="history"):
    dest=ROOT/group/key
    dest.mkdir(exist_ok=True,parents=True)
    rss=lambda:psutil.Process().memory_info().rss
    start=rss()
    engine=Engine(key)
    peak=rss()
    summary=Counter()
    times=[]
    for n,(i,path,digest,crop,condition) in enumerate(rows):
        target=dest/(i+".json")
        if not target.exists():
            image=read_image(path,digest)
            t=time.perf_counter()
            scores,domain=engine(image)
            seconds=time.perf_counter()-t
            mirror=None
            if n%5==0:
                mirror=engine(ImageOps.mirror(image))[0]
            result=dict(scores=scores,domain=domain,seconds=seconds,sha256=digest,mirror=mirror)
            with target.open("x") as out:
                json.dump(result,out)
        rec=json.loads(target.read_bytes())
        if rec["sha256"]!=digest:
            raise ValueError("Input changed")
        top=engine.names[np.argmax(rec["scores"])]
        times.append(rec["seconds"])
        peak=max(peak,rss())
        summary["exact" if i.startswith("S") and top==crop+"/"+condition else "other" if i.startswith("S")
                else "correct host" if top.split("/")[0]==crop else "wrong host"]+=1
    stat=dict(size=engine.size,rss=peak,increment=max(0,peak-start),mean=float(np.mean(times)),median=float(np.median(times)))
    if not (dest/"stats.json").exists():
        (dest/"stats.json").write_text(json.dumps(stat))
    print(key,summary,stat,flush=True)


if __name__=="__main__":
    import sys
    measure(sys.argv[1],historical())
