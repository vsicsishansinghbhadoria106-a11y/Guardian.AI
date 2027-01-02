"""Optional public transfer sample. Vishnu Khade 10.17632/34gb2gr7p2.1, CC BY 4.0."""
from hashlib import sha256
import json

import requests

from .crop_demo_sample import ROOT, BY

KEY = "34gb2gr7p2"
LABELS = {"Helathy":"Healthy", "Magnessium":"Magnesium", "Nitrogen":"Nitrogen",
          "Phosphorous":"Phosphorus", "Pottasium":"Potassium"}


def listing(endpoint):
    r = requests.get("https://data.mendeley.com/public-api/datasets/"+KEY+"/"+endpoint,
                     headers={"Accept":"application/vnd.mendeley-public-dataset.1+json"},timeout=30)
    r.raise_for_status()
    return r.json()


def prepare(base=ROOT/"maize", *, salt='', limit=2):
    base.mkdir(exist_ok=True)
    doi = "10.17632/"+KEY+".1"
    data = requests.get("https://api.datacite.org/dois/"+doi,timeout=30).json()["data"]["attributes"]
    if (data["doi"]!=doi or not any(x.get("rightsIdentifier")=="cc-by-4.0" for x in data["rightsList"])
            or "Mangsuli and Bedag" not in data["descriptions"][0]["description"]):
        raise ValueError("Dataset identity, location or licence changed")
    rows = []
    for folder in listing("folders/1"):
        if folder["name"] not in LABELS:
            continue
        files = listing("files?folder_id="+folder["id"]+"&version=1")
        count = 0
        for item in sorted(files,key=lambda r:sha256((salt+r["id"]).encode()).digest()):
            if not item["filename"].lower().endswith((".jpg",".jpeg")) or item["size"]>12*1024*1024:
                continue
            meta = item["content_details"]
            url = f"https://data.mendeley.com/public-files/datasets/{KEY}/files/{item['id']}/file_downloaded"
            if meta["download_url"]!=url:
                raise ValueError("Changed source URL")
            name = f"M{len(rows)+1:02d}"
            path = base/(name+".jpg")
            if path.exists():
                raw = path.read_bytes()
            else:
                with requests.get(url,timeout=40,stream=True) as req:
                    req.raise_for_status()
                    raw = req.raw.read(item["size"]+1,decode_content=True)
            digest = sha256(raw).hexdigest()
            if digest!=meta["sha256_hash"] or len(raw)!=item["size"]:
                raise ValueError("Maize integrity failure")
            if any(row["sha256"]==digest for row in rows):
                continue
            if not path.exists():
                path.open("xb").write(raw)
            rows.append(dict(id=name,sha256=digest,reference_crop="maize",
                             reference_condition=LABELS[folder["name"]],source="https://doi.org/"+doi,
                             credit="Vishnu Khade",license=BY))
            count += 1
            if count==limit:
                break
    if len(rows)!=limit*len(LABELS):
        raise ValueError("Incomplete maize sample")
    target = base/"cases.json"
    if target.exists():
        if json.loads(target.read_text())!=rows:
            raise ValueError("Changed sample")
    else:
        with target.open("x",encoding="utf8") as stream:
            json.dump(rows,stream,indent=2)


if __name__=="__main__":
    prepare()
