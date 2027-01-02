"""CPU development probe, never loaded by Streamlit. No fitting or threshold changes."""
from collections import Counter
from hashlib import sha256
import json
import time
from zipfile import ZipFile

import numpy as np
from PIL import Image, ImageOps

from crop_scan import quality, vision
from . import india_khetleaf as k
from .crop_phase2_capture import ROOT, eligible, cases

FASAL = "b891d59b1777eff8ac290aaa6bd1db16f3beb1c027e527c76a1c60f922c75d33"
ORDER = ("maize",)*4 + ("bell pepper",)*2 + ("potato",)*3 + ("tomato",)*10


def graph():
    import onnxruntime as ort
    data = (ROOT/"fasal.onnx").read_bytes()
    if sha256(data).hexdigest()!=FASAL:
        raise ValueError("Use the reviewed v0.1.0 model only")
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=2
    opt.add_session_config_entry("session.intra_op.allow_spinning","0")
    return ort.InferenceSession(data, sess_options=opt, providers=["CPUExecutionProvider"])


def probe():
    by_id = {c["id"]:c for path,c in cases()}
    model = graph()
    counts = Counter()
    times = []
    for key,path,digest in eligible():
        data=path.read_bytes()
        if sha256(data).hexdigest()!=digest:
            raise ValueError("Image changed")
        photo=quality.inspect(data)
        im=ImageOps.fit(photo.image,(224,224),method=Image.Resampling.BILINEAR)
        x=(np.asarray(im,np.float32)/255).transpose(2,0,1)[None]
        start=time.monotonic()
        probs=model.run(["probs"],{"photo":x})[0]
        times.append(time.monotonic()-start)
        if (probs.shape!=(1,19) or not np.isfinite(probs).all() or probs.min()<0
                or not np.isclose(probs.sum(),1,atol=.001)):
            raise ValueError("Invalid score vector")
        counts[by_id[key]["reference_crop"],ORDER[probs.argmax()]]+=1
    print("Fasal",counts,"mean seconds",sum(times)/len(times))


def extra():
    # A separate development draw from the training portion only.
    excluded={h for _,_,h in eligible()}
    path=k.ROOT/k.SPEC[1]
    if k.verify(path,k.SPEC)!=k.ARCHIVE_SHA:
        raise ValueError("Archive mismatch")
    totals=Counter()
    with ZipFile(path) as z:
        rows,_=k.assignments(z,k._metadata(z))
        for name in sorted(rows,key=lambda x:sha256(("offline:"+x).encode()).digest()):
            crop=next(c for c in ("Brinjal","Castor_Bean","Cotton","Indian_Flat_Beans","Long_Bean","Okra")
                      if rows[name].startswith(c+"_"))
            crop=crop.lower().replace("_"," ").replace("indian flat beans","Indian flat bean")
            if totals[crop]>=4:
                continue
            raw=z.read(name)
            digest=sha256(raw).hexdigest()
            if digest in excluded:
                continue
            totals[crop]+=1
            excluded.add(digest)
            yield raw,crop,digest


def compare():
    predict=vision.engine()
    counts=Counter()
    hashes=[]
    for raw,crop,digest in extra():
        im=quality.inspect(raw).image
        hashes.append(digest)
        for method,view in (("centre",im),("pad",ImageOps.pad(im,(224,224),color=(124,116,104)))):
            row=predict(view)
            name,margin=row["crop"]
            counts[method,"top1"]+=int(crop==name)
            counts[method,"accepted"]+=int(row["domain"]>=.005 and margin>=.022 and name in vision.CROPS)
    print("CLIP",len(hashes),counts)
    (ROOT/"offline-exclusions.json").write_text(json.dumps(hashes))


if __name__=="__main__":
    compare()
    probe()
