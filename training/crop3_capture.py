"""Image-only measurements. External requests are limited to a pinned public set."""
from hashlib import sha256
import json
from pathlib import Path
import time
import tomllib

from crop_scan import provider,quality,vision,routing
from .crop3_sample import cases,OUT
from .crop3_models import ROOT

CONTROL_PIN="4e56dfc2aa5b0bdb6dc57cf26e5b4d6c4802b84f6c10fb2425fed2c3cbcd6342"


def controls():
    data=(ROOT/"controls/index.json").read_bytes()
    if sha256(data).hexdigest()!=CONTROL_PIN:
        raise ValueError("Changed controls")
    for i,r in enumerate(json.loads(data)):
        path=ROOT/"controls"/r["path"]
        if sha256(path.read_bytes()).hexdigest()!=r["sha256"]:
            raise ValueError("Changed photo")
        yield dict(r,id=f"N{i:03}",reference_crop="nonplant",reference_condition=r["category"]),path


def record(stage,r,fn):
    path=OUT/stage/(r["id"]+".json")
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        t=time.perf_counter()
        result,reason=fn()
        elapsed=time.perf_counter()-t
        if reason in ("Quota or rate limit reached","Access denied","Invalid credentials","Cloud request rejected"):
            raise RuntimeError(reason)
        with path.open("x",encoding="utf8") as f:
            json.dump(dict(sha256=r["sha256"],response=result,reason=reason,seconds=elapsed),f)
        if stage!="local":
            print(r["id"],stage,round(elapsed,2),reason or "parsed",flush=True)
            time.sleep(max(.2,4-elapsed))
    saved=json.loads(path.read_bytes())
    if saved["sha256"]!=r["sha256"]:
        raise ValueError("Mismatched recording")
    return saved


def run(live=False,worker="all"):
    key=""
    if live:
        path=Path(".streamlit/secrets.toml")
        secrets=tomllib.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}
        key=provider.configured(secrets)
        if not key:
            raise ValueError("Missing free-project verification")
    predict=None if worker=="followup" else vision.engine()
    for source,public in ((controls(),False),(cases(),True)):
        for row,path in source:
            try:
                photo=quality.inspect(path.read_bytes())
            except ValueError:
                continue
            if photo.issue:
                continue
            if worker=="followup":
                deadline=time.monotonic()+120
                while not (OUT/"local"/(row["id"]+".json")).exists():
                    if time.monotonic()>deadline:
                        raise TimeoutError("Awaiting local results")
                    time.sleep(2)
            local=record("local",row,lambda:(predict(photo.image),""))
            if local["response"]["domain"]<.005 or not public or not live:
                continue
            def call(model=None,detail=False):
                return provider.analyze([photo.image],key,True,model=model,detail=detail)
            if worker=="followup":
                deadline=time.monotonic()+120
                while not (OUT/"primary"/(row["id"]+".json")).exists():
                    if time.monotonic()>deadline:
                        raise TimeoutError("Awaiting primary results")
                    time.sleep(2)
            first=record("primary",row,lambda:call(provider.ACTIVE))
            if worker=="primary":
                continue
            cloud=first["response"]
            if provider.needs_identity(cloud,first["reason"]):
                old=record("identity",row,call)["response"]
                if old and old["domain"]!="plant":
                    continue
                if cloud and old and cloud["crop"]!=old["crop"]:
                    cloud=dict(cloud,candidates=[],cues=[])
            if cloud and cloud["domain"]=="plant" and routing.needs_detail(cloud):
                record("detail",row,lambda:call(provider.MODEL,True))


if __name__=="__main__":
    import argparse
    cli=argparse.ArgumentParser()
    cli.add_argument("--public-free-gemini",action="store_true")
    cli.add_argument("--worker",choices=("all","primary","followup"),default="all")
    args=cli.parse_args()
    run(args.public_free_gemini,args.worker)
