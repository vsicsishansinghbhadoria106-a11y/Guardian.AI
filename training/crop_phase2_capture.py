"""Private Phase 2 measurements. Only the explicitly authorized public sample can be sent."""
import json
from hashlib import sha256
from pathlib import Path
import time
import tomllib

from crop_scan import observations,provider,quality
from .crop_demo_capture import cases,PUBLIC

ROOT = Path(".local/crop-phase2")
PANEL = ("C003","C004","C007","C010","C011","C016","C023","C025","C028","C033",
         "C038","C043","C052","C055","C058","C063","M01","M03","M07","M09")


def eligible():
    for base,row in cases():
        if row["source"] in PUBLIC and row["license"]=="https://creativecommons.org/licenses/by/4.0/":
            yield row["id"],base/(row["id"]+".jpg"),row["sha256"]


def collect(entries,models,folder="development"):
    path = Path(".streamlit/secrets.toml")
    secrets = tomllib.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}
    key = provider.configured(secrets)
    if not key or not set(models)<=set(observations.MODELS):
        raise ValueError("Configure the verified free project only")
    for name,path,digest in entries:
        raw = path.read_bytes()
        if sha256(raw).hexdigest()!=digest:
            raise ValueError("Changed public input")
        photo = quality.inspect(raw)
        if photo.issue:
            print(name,"quality failure")
            continue
        for model in models:
            dest=ROOT/folder/model/(name+".json")
            if dest.exists():
                continue
            dest.parent.mkdir(exist_ok=True,parents=True)
            start=time.monotonic()
            result,reason=provider.analyze([photo.image],key,True,model=model)
            seconds=time.monotonic()-start
            print(name,model,round(seconds,2),reason or "parsed",flush=True)
            if reason in ("Quota or rate limit reached","Access denied","Invalid credentials","Cloud request rejected"):
                return
            with dest.open("x",encoding="utf8") as f:
                json.dump(dict(sha256=digest,model=model,seconds=seconds,response=result,reason=reason),f)
            time.sleep(max(.4,4-seconds))


if __name__=="__main__":
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("study",choices=["compare","development"])
    args=cli.parse_args()
    if args.study=="compare":
        collect((r for r in eligible() if r[0] in PANEL),observations.MODELS,"comparison")
    else:
        collect(eligible(),[provider.ACTIVE])
