"""Recheck application reports against real, cached provider observations, offline."""
import csv
from hashlib import sha256
from io import BytesIO
import json
from statistics import mean
from collections import Counter
import re
from unittest.mock import patch

from crop_scan import assessment, advice, chat, pdf, provider, quality
from .crop_demo_sample import ROOT
from .crop_demo_capture import cases


def load(path, case):
    data = json.loads((path/(case["id"]+".json")).read_text())
    if data["sha256"] != case["sha256"]:
        raise ValueError("Mismatched observation")
    return data


def clean(text):
    return "".join(text.split()).casefold()


def replay(case, result_dir):
    from pypdf import PdfReader
    key = case["id"]
    base = ROOT/"maize" if key.startswith("M") else ROOT
    raw = (base/(key+".jpg")).read_bytes()
    if sha256(raw).hexdigest() != case["sha256"]:
        raise ValueError("Mismatched photo")
    genuine = case["reference_crop"] not in ("nonplant","invalid")
    cloud = load(base/"remote-v1",case) if genuine else {}
    if g := cloud.get("response"):
        fields = {k:v for k,v in g.items() if k!="model"}
        checked = provider.parse(dict(modelVersion=g["model"],candidates=[
            dict(finishReason="STOP",content=dict(parts=[dict(text=json.dumps(fields))]))]))
        assert g==checked
    try:
        ph = quality.inspect(raw)
    except ValueError as e:
        if genuine:
            raise
        out = assessment.Outcome(str(e))
        local = {}
    else:
        local = load(base/"local-v1",case) if not ph.issue else {}
        # Reproduce the decisions with recorded observations. Neither the app nor
        # the model sees labels or paths. No extra inference or quota spend.
        with patch("crop_scan.vision.engine") as engine, patch("crop_scan.provider.analyze") as request:
            engine.return_value.return_value = local.get("response")
            request.return_value = (g,cloud.get("reason",""))
            out = assessment.assess([ph], "replay" if genuine else "",genuine)
            assert request.call_count==int(genuine)
    result = out.report
    row = dict(case, mode=out.mode, model=out.model, local_seconds=local.get("seconds",""),
               api_seconds=cloud.get("seconds",""), api_error=cloud.get("reason",""),
               api_crop=g["crop"] if g else "", predicted_crop="", predicted_condition="",
               observations="",health="",severity="",urgency="",basis="",management="",
               prevention="",nutrients="",immediate="",differential="",followup="",references="",pdf_chat="",review="",crop_result="",
               health_result="",condition_result="",failure=out.message)
    row["cohort"] = "maize transfer" if key.startswith("M") else "development"
    row["local_crop"] = ""
    if genuine and local:
        row["local_crop"] = assessment.local_features([local["response"]])[0]
    if not result:
        row["review"] = "withheld" if genuine else "correct rejection"
        return row
    if not genuine:
        raise AssertionError("Nonplant received an assessment")
    report = pdf.render(result,[ph.image])
    reader = PdfReader(BytesIO(report))
    text = clean(" ".join(page.extract_text() for page in reader.pages))
    for value in [result.uid,result.time,result.model,result.mode,"ज्ञानेन रक्षणम्",
                  *(s for pair in result.sections() for s in pair),
                  *(advice.SOURCES[k].url for k in result.sources)]:
        if clean(value) not in text:
            raise AssertionError((key,"PDF disagreement",value))
    assert result.action in chat.reply("What should I do immediately?",result)
    assert result.condition in chat.reply("What disease?",result)
    assert advice.SOIL == chat.reply("Is fertilizer necessary?",result)
    assert "मिट्टी" in chat.reply("खाद डालें?",result)
    assert "phailna" in chat.reply("Kya ye bimari fail sakti hai?",result)
    assert not re.search(r"\d+\s*(%|kg|ml|mg)", result.action+advice.SOIL)
    if key in ("C003","C007","C052","C055","C058","M05"):
        (result_dir/(key+".pdf")).write_bytes(report)
    label = case["reference_condition"]
    crop_ok = result.crop == case["reference_crop"]
    health = ("unclear" if result.health=="Visible condition uncertain" else
              "match" if (result.health=="No obvious damage in this view")== (label=="Healthy") else "mismatch")
    disease = ("withheld" if result.condition==advice.UNSURE else
               "match" if result.condition=="Possible leaf miner damage" and label=="Leaf miner" and crop_ok
               else "review mismatch")
    notes = []
    if not crop_ok and result.crop!=advice.UNSURE:
        notes.append("wrong crop")
    if health=="mismatch":
        notes.append("health disagrees with source")
    if disease=="review mismatch":
        notes.append("suspected cause differs from source")
    if key in {"C055","C059","C046","C049"}:
        notes.append("possible related views")
    row.update(predicted_crop=result.crop,predicted_condition=result.condition,
               observations=", ".join(result.signs),health=result.health,severity=result.severity,
               urgency=result.risk,basis=result.reason,management=result.action,prevention=result.prevention,
               immediate=advice.NEXT, differential=result.differential, followup=advice.REFERRAL,
               nutrients=advice.SOIL,references=" | ".join(advice.SOURCES[k].url for k in result.sources),
               pdf_chat="text, links and replies checked",review="expert review pending",
               crop_result="match" if crop_ok else "withheld" if result.crop==advice.UNSURE else "mismatch",
               health_result=health,condition_result=disease,failure=" / ".join([out.message]+notes).strip(" /"))
    return row


def summarize(rows):
    crop = [r for r in rows if r["reference_crop"] not in ("invalid","nonplant")]
    for item in ("crop_result","health_result","condition_result","mode","api_error"):
        print(item,Counter(r[item] for r in crop))
    print("negative",Counter(r["review"] for r in rows if r not in crop))
    print("mean API seconds",mean(float(r["api_seconds"]) for r in crop))
    print("mean local seconds",mean(float(r["local_seconds"]) for r in crop))
    print("local",Counter(r["local_crop"] for r in crop))
    print("crop table",Counter((r["reference_crop"],r["predicted_crop"]) for r in crop))
    print("health table",Counter((r["reference_condition"]=="Healthy",r["health_result"]) for r in crop))
    f1 = []
    for name in sorted({r["reference_crop"] for r in crop}):
        n = sum(r["reference_crop"]==name for r in crop)
        m = sum(r["predicted_crop"]==name for r in crop)
        correct = sum(r["predicted_crop"]==name==r["reference_crop"] for r in crop)
        f1.append(2*correct/(n+m))
        print(name,n,m,correct,f1[-1])
    print("crop macro F1",mean(f1))


def main():
    rows = [row for _,row in cases()]
    if len(rows)!=91 or len({r["sha256"] for r in rows})!=91:
        raise ValueError("Unexpected sample")
    dest = ROOT/"review"
    dest.mkdir(exist_ok=True)
    results = []
    for case in rows:
        results.append(replay(case,dest))
        if len(results)%10==0:
            print(len(results),"reviewed")
    for row in results:
        for column in ("local_seconds","api_seconds"):
            if row[column]!="":
                row[column] = f"{row[column]:.4f}"
    with (dest/"results.csv").open("w",encoding="utf8",newline="") as output:
        writer = csv.DictWriter(output,fieldnames=results[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    summarize(results)


if __name__=="__main__":
    main()
