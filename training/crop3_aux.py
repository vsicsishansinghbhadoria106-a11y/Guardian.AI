"""Independent auxiliary PlantVillage potato study, separate from the Indian release path."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from . import plantvillage as pv
from .data import build_splits, split_hash

LABELS = ["early_blight","late_blight","healthy","__unknown__"]
CLASSES = dict(zip(("Potato___Early_blight","Potato___Late_blight","Potato___healthy"),LABELS))
CLASSES.update({"Apple___Apple_scab":LABELS[-1],"Tomato___Early_blight":LABELS[-1]})
SPANS = dict(pv.RANGES)
SPANS.update({
    "Potato___Early_blight":(435062179,454957679,"cfc7841ef5b2dd789a4bd1495dffe0f9de9e3253538154c289fefc4c09344c15"),
    "Potato___Late_blight":(6909394,23318116,"79893a9168a180f6e87a55a960bc12617161b2095e344982488db4c57f79b738"),
})


def obtain(root,cache=None):
    root=Path(root)
    root.mkdir(exist_ok=True,parents=True)
    def get(name,member,digest,span=None):
        for folder in (root,*(cache or [])):
            p=Path(folder)/name
            if p.exists():
                if sha256(p.read_bytes()).hexdigest()!=digest:
                    raise ValueError("Changed publisher asset "+name)
                return p
        print("Acquiring",name,flush=True)
        pv.fetch(root/name,member,digest,span)
        return root/name
    meta={Path(key).name:get(Path(key).name,key,val) for key,val in pv.META.items()}
    end=get("directory","data.zip",pv.INDEX_HASH,(pv.DIRECTORY,pv.SIZE-1))
    groups=json.loads(meta["leaf-map.json"].read_bytes())
    split={}
    for kind in ("train","test"):
        for line in meta["color_"+kind+".txt"].read_text(encoding="utf8").splitlines():
            if line in split:
                raise ValueError("Duplicate publisher split")
            split[line]=kind
    records=[]
    counts=Counter()
    with ZipFile(pv.Window(end.read_bytes(),pv.DIRECTORY)) as archive:
        for category,label in CLASSES.items():
            a,b,digest=SPANS[category]
            part=get(category+".partzip","data.zip",digest,(a,b))
            archive.fp=pv.Window(part.read_bytes(),a)
            for info in archive.infolist():
                key=PurePosixPath(info.filename)
                if info.is_dir() or key.parent!=PurePosixPath("raw/color",category):
                    continue
                if key.suffix.lower() not in (".jpg",".jpeg",".png"):
                    continue
                counts[category]+=1
                if not a<=info.header_offset<=b or info.file_size>2000000 or info.filename not in split:
                    raise ValueError("Invalid archive entry or split")
                base=key.stem.split("___")[-1].split("copy")[0].strip().lower()
                choices=[x for x in groups.get(base,[]) if x.startswith(category+":::")]
                if len(choices)!=1:
                    counts["unmapped"]+=1
                    continue
                data=archive.read(info)
                path=root/"potato"/label/(sha256(data).hexdigest()+".jpg")
                path.parent.mkdir(exist_ok=True,parents=True)
                if not path.resolve().is_relative_to(root.resolve()):
                    raise ValueError("Unsafe cache")
                if not path.exists():
                    path.open("xb").write(data)
                if sha256(path.read_bytes()).hexdigest()!=path.stem:
                    raise ValueError("Changed image")
                records.append(dict(path=path.relative_to(root).as_posix(),group="pv:"+choices[0],
                                    label=label,original=category,pool=split[info.filename]))
    multi=Counter(r["path"] for r in records)
    mapped=[r for r in records if multi[r["path"]]==1]
    print("source",counts,"exact repeat rows removed",len(records)-len(mapped),flush=True)
    rows,removed=build_splits(root,mapped,LABELS,seed=1703)
    stats={"raw":dict(counts),"excluded":removed,"exact_repeat_rows":len(records)-len(mapped),
           "split_sha256":split_hash(rows),"source":pv.REVISION,
           "folders":{s:dict(Counter(r["label"] for r in rows if r["split"]==s))
                      for s in ("train","validation","calibration","test")},
           "groups":len({r["cluster"] for r in rows})}
    print(stats)
    return rows,stats


if __name__=="__main__":
    root=Path(".local/crop3/auxiliary")
    rows,stats=obtain(root,["data/plantvillage",".local/crop3"])
    (root/"rows.json").write_text(json.dumps(rows))
    (root/"audit.json").write_text(json.dumps(stats))
