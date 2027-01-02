"""Replay pinned observations through the app. No live calls or fitting in this module."""
from collections import Counter
import csv
from hashlib import sha256
from io import BytesIO
import json
from contextlib import nullcontext
import re
from statistics import mean, median
from unittest.mock import patch

from crop_scan import advice, assessment, chat, observations, pdf, provider, quality
from crop_scan import verification as v
from .crop_demo_capture import cases, PUBLIC
from .crop_demo_review import clean, load
from .crop_phase2_capture import ROOT, PANEL
from .crop_phase2_sample import fresh

SPECIFIC = {"Cutworm":"cutworm", "Cutworms":"cutworm", "Leaf miner":"leaf miner",
            "Aphids":"aphids","Alternaria Leaf Spot":"Alternaria leaf spot",
            "Alternaria Blight":"Alternaria leaf spot","Cercospora Leaf Spot":"Cercospora leaf spot"}
NUTRIENTS = {"Nitrogen","Magnesium","Potassium","Phosphorus"}


def grade(reference, predicted, crop_ok):
    if reference in SPECIFIC:
        target = SPECIFIC[reference]
        kind = "named pest or disease"
    elif reference in NUTRIENTS:
        kind,target = "nutrient hypothesis",reference.lower()+" deficiency"
    else:
        kind = {"Healthy":"healthy","Alternaria":"genus","Alternaria+Leafminer":"mixed",
                "Physiological disorder":"ambiguous","Leaf Reddening":"symptom"}.get(reference,"broad")
        return kind,"unscored","unscored"
    if not predicted:
        return kind,"withheld","withheld"
    return (kind,"match" if crop_ok and predicted[0]==target else "mismatch",
            "match" if crop_ok and target in predicted[:3] else "mismatch")


def verify(report,photo,folder,key):
    from pypdf import PdfReader
    data=pdf.render(report,[photo.image])
    reader=PdfReader(BytesIO(data))
    text=clean(" ".join(page.extract_text() for page in reader.pages))
    for value in [report.uid,report.model,report.time,report.mode,"ज्ञानेन रक्षणम्",
                  *(s for pair in report.sections() for s in pair),
                  *(advice.SOURCES[k].url for k in report.sources)]:
        if clean(value) not in text:
            raise AssertionError((key,"PDF disagreement",value))
    assert report.action in chat.reply("What should I do immediately?",report)
    assert report.condition in chat.reply("What disease?",report)
    assert report.reasoning in chat.reply("What disease?",report)
    assert advice.SOIL == chat.reply("Is fertilizer necessary?",report)
    assert "मिट्टी" in chat.reply("खाद डालें?",report)
    assert "phailna" in chat.reply("Kya ye bimari fail sakti hai?",report)
    assert all(advice.SOURCES[k].url in chat.reply("sources",report) for k in report.sources)
    assert not re.search(r"\d+\s*(%|kg|ml|mg)",report.action+report.prevention+advice.SOIL)
    if key in {"C003","C004","C007","C052","C054","C055","M03","F001"} or report.ranked:
        path=folder/(key+".pdf")
        if not path.exists():
            path.open("xb").write(data)


def validate(record, model, detail=False):
    row = record["response"]
    if row:
        raw={k:x for k,x in row.items() if k!="model"}
        check=provider.parse(dict(modelVersion=row["model"],candidates=[
            dict(finishReason="STOP",content=dict(parts=[dict(text=json.dumps(raw))]))]),
            model,detail=detail)
        if row!=check or record["model"]!=model:
            raise ValueError("Invalid observation cache")
    return row


def score(base,case,study,folder=None,solo=False,model=None):
    key=case["id"]
    raw=(base/(key+".jpg")).read_bytes()
    if sha256(raw).hexdigest()!=case["sha256"]:
        raise ValueError("Changed public input")
    eligible=case["source"] in PUBLIC
    local,first,second,identity = {},{},{},{}
    primary=detail=photo=None
    try:
        photo=quality.inspect(raw)
    except ValueError as e:
        if eligible:
            raise
        out=assessment.Outcome(str(e))
    else:
        if not photo.issue:
            local=load(base/"local-v1",case)
        if eligible and local and local["response"]["domain"]>=.005:
            directory=ROOT/"comparison"/model if model else ROOT/study/provider.ACTIVE
            if model and not (ROOT/"comparison").exists():
                directory=ROOT/model  # Original paired pilot archive.
            first=load(directory,case)
            primary=validate(first,model or provider.ACTIVE)
            if primary and primary["domain"]=="plant" and not solo:
                second=load(ROOT/(study+"-detail")/provider.MODEL,case)
                detail=validate(second,provider.MODEL,True)
        responses=[(primary,first.get("reason",""))]
        if first and not solo and provider.needs_identity(*responses[0]):
            directory = base/"remote-v1" if study=="development" else ROOT/"fresh-identity"/provider.MODEL
            identity=load(directory,case)
            if identity["response"]:
                entry=identity["response"]
                fields={k:x for k,x in entry.items() if k!="model"}
                assert entry==provider.parse(dict(modelVersion=entry["model"],candidates=[
                    dict(finishReason="STOP",content=dict(parts=[dict(text=json.dumps(fields))]))]))
            responses.append((identity["response"],identity.get("reason","")))
        if (primary and primary["domain"]=="plant" and identity.get("reason") not in
                {"Quota or rate limit reached","Access denied","Invalid credentials"}):
            responses.append((detail,second.get("reason","Second reading disabled")))
        context = patch("crop_scan.provider.needs_identity",return_value=False) if solo else nullcontext()
        with context, patch("crop_scan.vision.engine") as engine, patch("crop_scan.provider.analyze",side_effect=responses) as api:
            engine.return_value.return_value=local.get("response")
            out=assessment.assess([photo],"replay" if eligible else "",eligible,phase3=False)
            rejected = identity.get("response") and identity["response"]["domain"]!="plant"
            assert api.call_count==(2 if rejected else len(responses) if first else 0)
    report=out.report
    if not eligible and report:
        raise AssertionError("Rejection regression")
    if report and folder:
        verify(report,photo,folder,key)
    crop=report.crop if report else advice.UNSURE
    label=case["reference_condition"]
    correct=crop==case["reference_crop"]
    names=report.ranked if report else ()
    if report and not report.requests and report.condition != advice.UNSURE:
        names=(report.condition.removeprefix("Possible ").removesuffix(" damage"),)
    kind,top,three=grade(label,names,correct)
    health=report.health if report else v.UNCLEAR
    result=("uncertain" if health==v.UNCLEAR else "minor" if health==v.MINOR else
            "match" if (health==v.NORMAL)==(label=="Healthy") else
            "false concern" if label=="Healthy" else "false reassurance")
    return dict(case,study=study if eligible else "rejection",category=kind if eligible else "negative",
                mode=out.mode,first_seconds=round(first.get("seconds",0),3),
                detail_seconds=round(second.get("seconds",0),3),
                identity_seconds=round(identity.get("seconds",0),3),identity_issue=identity.get("reason",""),
                api_seconds=round(first.get("seconds",0)+second.get("seconds",0)+identity.get("seconds",0),3),
                first_issue=first.get("reason",""),detail_issue=second.get("reason",""),
                local_crop=assessment.local_features([local["response"]])[0] if local and eligible else "",
                predicted_crop=crop,crop_result=("match" if correct else "withheld" if crop==advice.UNSURE
                                                 else "mismatch") if eligible else "rejected",
                health=health if report else "",health_result=result if eligible else "rejected",
                candidates=" | ".join(names),specific_result=top,top_three=three,
                observations=", ".join(report.signs) if report else "",
                severity=report.severity if report else "",evidence=report.reasoning if report else "",
                checks=report.requests if report else "",alternative=report.differential if report else "",
                management=report.action if report else "",
                sources=" | ".join(advice.SOURCES[k].url for k in report.sources) if report else "",
                consistency="PDF and chat checked" if report and folder else "",notes=out.message)


def summary(rows):
    print("N",len(rows))
    for key in ["crop_result","health_result","category","first_issue","detail_issue","specific_result","top_three"]:
        print(key,Counter(r[key] for r in rows))
    print("healthy",Counter(r["health_result"] for r in rows if r["category"]=="healthy"))
    print("named",[(r["id"],r["reference_condition"],r["candidates"]) for r in rows if r["candidates"]])
    print("reference",Counter((r["reference_crop"],r["crop_result"]) for r in rows))
    print("offline",Counter(r["local_crop"] for r in rows))
    times=[r["api_seconds"] for r in rows if r["api_seconds"]]
    if times:
        print("API mean, median",mean(times),median(times))


def run(study,folder=None,solo=False,model=None):
    data=fresh() if study=="fresh" else cases()
    rows=[score(base,r,study,folder,solo,model) for base,r in data if not model or r["id"] in PANEL]
    print(study,model, "solo" if solo else "combined")
    summary([r for r in rows if r["category"]!="negative"])
    if folder:
        with (folder/(study+".csv")).open("x",encoding="utf8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=rows[0],lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    return rows


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study",choices=["development","fresh","compare","solo"])
    parser.add_argument("--reports",action="store_true")
    args=parser.parse_args()
    if args.study=="compare":
        for m in observations.MODELS:
            run("development",solo=True,model=m)
    elif args.study=="solo":
        run("development",solo=True)
    else:
        folder=ROOT/"verified-reports" if args.reports else None
        if folder:
            folder.mkdir(exist_ok=True)
        run(args.study,folder)
