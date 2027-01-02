"""Reproduce public photo measurements. No app upload paths or unreviewed files allowed."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import time
import tomllib

from crop_scan import provider, quality, vision
from .crop_demo_sample import ROOT

PUBLIC = {
    "https://doi.org/10.5281/zenodo.22937994",
    "https://doi.org/10.17632/rv3kxfv47y.1",
    "https://doi.org/10.17632/34gb2gr7p2.1",
}
PINS = ("98659ec5a8ce6965d6d546bed8eab484947caa9f62d7da7fb7b1ec3338f81235",
        "22a778abbd7baf0ba8cb768aa125c5611d58b72c67f8dab12bc123009c0f2ad7")


def cases():
    for base,pin in zip((ROOT,ROOT/"maize"),PINS):
        raw = (base/"cases.json").read_bytes()
        if sha256(raw.replace(b"\r\n",b"\n")).hexdigest()!=pin:
            raise ValueError("Unexpected sample identity. Stop before sending any data.")
        for row in json.loads(raw):
            yield base,row


def capture(live=False):
    path = Path(".streamlit/secrets.toml")
    config = tomllib.loads(path.read_text(encoding="utf-8-sig")) if live and path.exists() else {}
    key = provider.configured(config) if live else ""
    if live and not key:
        raise ValueError("An unbilled project and GEMINI_API_KEY must be configured")
    predict = vision.engine()
    for base,row in cases():
        name = row["id"]
        raw = (base/(name+".jpg")).read_bytes()
        if sha256(raw).hexdigest()!=row["sha256"]:
            raise ValueError("Changed image")
        dest = base/"local-v1"/(name+".json")
        remote = base/"remote-v1"/(name+".json")
        dest.parent.mkdir(exist_ok=True)
        t = time.perf_counter()
        try:
            photo = quality.inspect(raw)
        except ValueError:
            if name!="C081":
                raise
            continue
        if photo.issue:
            continue
        if dest.exists():
            record = json.loads(dest.read_text())
            if record["sha256"]!=row["sha256"]:
                raise ValueError("Changed local cache")
            local = record["response"]
        else:
            local = predict(photo.image)
            with dest.open("x") as file:
                json.dump(dict(sha256=row["sha256"],response=local,seconds=time.perf_counter()-t),file)
        if (not live or remote.exists() or row["source"] not in PUBLIC or local["domain"]<.005
                or row["license"]!="https://creativecommons.org/licenses/by/4.0/"):
            continue
        remote.parent.mkdir(exist_ok=True)
        t = time.perf_counter()
        result,reason = provider.analyze([photo.image],key,True)
        seconds = time.perf_counter()-t
        with remote.open("x") as file:
            json.dump(dict(sha256=row["sha256"],response=result,reason=reason,seconds=seconds),file)
        if reason and reason!="Invalid or incomplete cloud response":
            print(reason)
            return
        time.sleep(max(0,7-seconds))


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--public-free-gemini", action="store_true")
    capture(cli.parse_args().public_free_gemini)
