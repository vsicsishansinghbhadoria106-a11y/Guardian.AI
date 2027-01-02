"""Public test sample acquisition. No training split, archive paths or full PLDD download."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256, file_digest
from pathlib import Path
import time
from zipfile import ZipFile

import requests

from .crop3_models import ROOT
from .plantvillage import Window

PLDD = {
    "EB": ("5717ac85-cf61-461d-bf70-e1e5af2f2c53",2766326616,4803,
           "da6f2c10fb63d2388b164fa34fe3f06439146f1e8b8f874153f7efa36d21ffb8","early blight"),
    "LB": ("35ff7712-865c-41bf-96b1-d25d84af7b95",2323338293,6116,
           "3dc35ca81cc48356271a775cfaedc71f2c494acc34d7b62be141c0cf352a5695","late blight"),
    "Healthy": ("d4ce2acf-3af8-416e-90bc-bb834ba9da66",3683027938,4600,
                "a75d7104d325bb286b6d3e1b666381f785174dd4d4d7ad25180906ed531f461e","Healthy"),
}
RICE = "82960b6f6fc2c64667c76e08160435de19dbe4368af07b3166ac81bd4acde3ec"
URL = "https://data.mendeley.com/public-files/datasets/{}/files/{}/file_downloaded"


def bounded(url,start,end,total):
    for retry in range(3):
        try:
            with requests.get(url,headers={"Range":f"bytes={start}-{end}"},stream=True,timeout=(12,60)) as r:
                r.raise_for_status()
                if r.status_code!=206 or r.headers.get("Content-Range")!=f"bytes {start}-{end}/{total}":
                    raise ValueError("Range mismatch")
                data=r.raw.read(end-start+2,decode_content=True)
                if len(data)!=end-start+1:
                    raise ValueError("Short range")
                return data
        except requests.RequestException:
            if retry==2:
                raise
            time.sleep(3*(retry+1))


def potato(folder,indices=None):
    uid,size,n,pin,label=PLDD[folder]
    url=URL.format("3j4nfkvp2n",uid)
    index=ROOT/(folder+".zip.index")
    start=size-750000
    if not index.exists():
        data=bounded(url,start,size-1,size)
        if sha256(data).hexdigest()!=pin:
            raise ValueError("Unknown directory")
        index.open("xb").write(data)
    tail=index.read_bytes()
    if sha256(tail).hexdigest()!=pin:
        raise ValueError("Damaged directory")
    with ZipFile(Window(tail,start)) as z:
        all_photos=[i for i in z.infolist() if not i.is_dir()]
        if len(all_photos)!=n:
            raise ValueError("Archive count")
        chosen=sorted((x for x in all_photos if 90000<x.file_size<5500000 and
                       x.filename.lower().endswith((".jpg",".png",".jpeg"))),
                      key=lambda x:sha256(("external-3:"+x.filename).encode()).digest())[:18]
        for index,info in enumerate(chosen):
            if indices is not None and index not in indices:
                continue
            a=info.header_offset
            b=min(size-1,a+info.compress_size+4096)
            if b-a>6000000 or not info.filename.startswith(folder+"/"):
                raise ValueError("Unexpected member")
            target=ROOT/"ranges"/f"{folder}-{index}.part"
            target.parent.mkdir(exist_ok=True)
            raw=target.read_bytes() if target.exists() else bounded(url,a,b,size)
            z.fp=Window(raw,a)
            data=z.read(info)
            if len(data)!=info.file_size:
                raise ValueError("Member size")
            if not target.exists():
                target.open("xb").write(raw)
            yield data,label


def rice():
    path=ROOT/"Primitive_Rice_OnField_new.zip"
    if not path.exists():
        url=URL.format("jthrm4mj5r","0708af29-5639-40f8-85c5-e5bdf20b8f8d")
        with requests.get(url,stream=True,timeout=100) as r:
            r.raise_for_status()
            with path.open("xb") as out:
                for block in r.iter_content(512*1024):
                    if out.tell()+len(block)>177505815:
                        raise ValueError("Oversize rice archive")
                    out.write(block)
    with path.open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=RICE:
            raise ValueError("Wrong rice archive")
    with ZipFile(path) as z:
        for i in sorted(z.infolist(),key=lambda x:sha256(("phase3:"+x.filename).encode()).digest()):
            if i.filename.lower().endswith((".jpg",".jpeg",".png")) and i.file_size<12000000:
                yield z.read(i)


def acquire():
    from .crop_demo_maize import prepare
    ROOT.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(3) as pool:
        for count in pool.map(lambda x:sum(1 for _ in potato(x)),PLDD):
            print("potato candidates",count,flush=True)
    prepare(ROOT/"maize-sample",salt="phase3:",limit=6)
    print("maize downloaded")
    print("rice members",sum(1 for _ in rice()))


if __name__=="__main__":
    acquire()
