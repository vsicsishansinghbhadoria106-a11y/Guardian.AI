"""Separate provider observations, policy, advice and rendering."""
from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import uuid4

from . import provider, vision, verification, routing
from .advice import NEXT, REFERRAL, SOIL, UNSURE, LIMIT, review


@dataclass(frozen=True)
class Report:
    uid: str
    time: str
    mode: str
    model: str
    crop: str
    part: str
    stage: str
    signs: tuple
    health: str
    severity: str
    evidence: str
    condition: str
    differential: str
    action: str
    prevention: str
    risk: str
    reason: str
    sources: tuple
    limitation: str
    checks: tuple
    ranked: tuple = ()
    reasoning: str = ""
    requests: str = ""
    scope: str = ""

    @property
    def name(self):
        if self.crop not in vision.CROPS:
            return "Crop uncertain"
        latin, local, category = vision.CROPS[self.crop]
        return f"Possible {self.crop} / {local} / {latin} / {category}"

    def sections(self):
        return (
            ("Crop identification", f"{self.name}. View: {self.part}. Stage: {self.stage}. Evidence: {self.evidence}. {self.scope}".strip()),
            ("Health summary", f"{self.health}. Visible severity: {self.severity}. Urgency: {self.risk}. {self.reason}."),
            ("Visible features", ", ".join(self.signs) or "No specific sign resolved. Add a closer view."),
            ("Possible cause", f"{self.condition}. {self.differential}"),
            *((("Evidence review", self.reasoning), ("Additional views and checks", self.requests)) if self.requests else ()),
            ("Immediate steps", NEXT),
            ("Management", self.action),
            ("Fertilizer and nutrients", SOIL),
            ("Prevention", self.prevention),
            ("Follow-up", REFERRAL),
            ("Evidence and limits", self.limitation+" "+LIMIT),
            ("Photo checks", " ".join(f"{i}. {c}" for i,c in enumerate(self.checks,1))),
        )


@dataclass(frozen=True)
class Outcome:
    message: str
    report: Report | None = None
    mode: str = "Image quality check only"
    model: str = ""


def local_features(rows):
    # Similarity margins are retrieval heuristics. They are never probabilities.
    names = {name for row in rows for name, margin in [row["crop"]] if margin >= .022}
    crop = next(iter(names)) if len(names)==1 else UNSURE
    if crop not in vision.CROPS:
        crop = UNSURE
    signs = tuple(dict.fromkeys(sign for row in rows for sign, margin in [row["sign"]]
                                if margin >= .009 and sign != vision.SIGNS[0]))
    parts = {part for row in rows for part, margin in [row["part"]] if margin >= .006}
    return crop, signs, next(iter(parts)) if len(parts)==1 else UNSURE


def assess(photos, key="", consent=False, spreading=False, progress=lambda stage: None, *, crop_hint=None, phase3=True):
    if not 1 <= len(photos) <= 3:
        return Outcome("Use one to three views of the same plant.")
    for i,photo in enumerate(photos,1):
        if photo.issue:
            return Outcome(f"Photo {i}. {photo.issue}")
    images = [p.image for p in photos]
    notes, models = [], []
    progress("Checking for a plant on this device")
    try:
        predict = vision.engine()
        rows = [predict(im) for im in images]
        models.append(vision.MODEL)
    except Exception:
        rows = []
        notes.append("Local model unavailable or failed verification.")
    if any(r["domain"] < .005 for r in rows):
        return Outcome("A suitable plant is unclear in at least one photo. Center the plant, "
                       "remove unrelated views and avoid screen captures.",mode="Local AI analysis",model=vision.MODEL)
    cloud = None
    skip_detail = identity_conflict = False
    if consent and key:
        progress("Analysing plant features with Gemini")
        cloud, failure = provider.analyze(images,key,consent,model=provider.ACTIVE)
        if provider.needs_identity(cloud,failure):
            progress("Checking crop identity separately")
            baseline, problem = provider.analyze(images,key,consent)
            if baseline and baseline["domain"]!="plant":
                return Outcome("Plant subject unclear. Add a clear view of one plant.",model=baseline["model"])
            if not cloud and baseline:
                notes.append("Detailed reading unavailable. Using the original visual checks.")
                cloud, failure = baseline, ""
            elif cloud:
                if baseline:
                    models.append(baseline["model"])
                    if cloud["crop"]!=baseline["crop"]:
                        notes.append("Crop readings differ. Using the original crop check. Verify identity before action.")
                        identity_conflict = True
                        cloud = dict(cloud,candidates=[],cues=[])
                    cloud = dict(cloud,crop=baseline["crop"])
                else:
                    notes.append(problem+". Crop identity could not be checked.")
                    cloud = dict(cloud,crop="unclear")
                    if problem in {"Quota or rate limit reached","Access denied","Invalid credentials"}:
                        skip_detail = True
        if failure:
            notes.append(failure+". No cloud conclusion used.")
        if cloud:
            models.append(cloud["model"])
    if not cloud and not rows:
        return Outcome(" ".join(notes)+" No assessment available. "+photos[0].check)
    v2 = cloud and "appearance" in cloud
    detail = None
    if (v2 and cloud["domain"]=="plant" and not skip_detail
            and (not phase3 or routing.needs_detail(cloud))):
        progress("Checking foreground detail separately")
        detail, failure = provider.analyze(images,key,consent,model=provider.MODEL,detail=True)
        if detail:
            if detail["model"] not in models:
                models.append(detail["model"])
        else:
            notes.append(failure+". Second reading unavailable.")
    mode = ("Hybrid AI analysis" if rows else "Cloud AI analysis") if cloud else "Local AI analysis"
    model = " + ".join(models)
    if cloud and cloud["domain"] != "plant":
        return Outcome("Plant subject unclear. Use views of one crop without text or other objects.",
                       mode=mode, model=model)
    progress("Reviewing visible features and agricultural guidance")
    stage, severity, evidence = UNSURE, UNSURE, "Limited"
    crop, signs, part = local_features(rows)
    if cloud:
        other = cloud["crop"] if cloud["crop"] in vision.CROPS else UNSURE
        if crop != UNSURE and other != UNSURE and crop != other:
            notes.append("The providers disagreed about crop identity. Include fruit or flowers.")
            crop = UNSURE
        else:
            if crop == other and crop != UNSURE:
                evidence = "Moderate, matching crop candidates"
            crop = other
        if crop in verification.BEANS and (not verification.bean_identified(crop,cloud) if v2 else cloud["part"]=="leaf"):
            crop = UNSURE
            notes.append("Bean leaves are difficult to separate. Include the pods to check the crop.")
        if v2:
            if cloud["uncertainty"] == "insufficient":
                crop = UNSURE
            if cloud["cues"] and crop != UNSURE:
                evidence += " ("+", ".join(cloud["cues"])+")"
            notes.append("Visual uncertainty is "+cloud["uncertainty"]+".")
        stage = cloud["stage"] if cloud["stage"]!="unclear" else UNSURE
        part = cloud["part"] if cloud["part"]!="unclear" else UNSURE
        signs = tuple(cloud["signs"])
        severity = {"none obvious":"No obvious visible damage","localized":"Mild",
                    "multiple areas":"Moderate","extensive":"Severe","unclear":UNSURE}[cloud["damage"]]
    else:
        notes.append("Local visual similarity only. Crop and symptom matches may be wrong.")
    if part=="leaf" and stage=="vegetative":
        stage = UNSURE
    if crop == UNSURE:
        evidence = "Insufficient for crop identification"
        notes.append("Include a whole plant, fruit or flower for identification.")
    health = "Visible condition uncertain"
    if set(signs) == {"holes in leaves"}:
        health = "Visible holes, cause uncertain"
    elif "reddish leaf discoloration" in signs:
        health = "Leaf reddening, cause uncertain"
    elif signs and vision.SIGNS[0] not in signs:
        health = "Possible visible damage or stress"
    elif severity == "No obvious visible damage":
        health = "No obvious damage in this view"
    if spreading:
        notes.append("User reports rapid spread. This was not inferred from the image.")
    extra = ()
    if v2:
        health = verification.interpret(cloud,detail)
        extensive = severity == "Severe"
        if health == verification.UNCLEAR:
            severity = UNSURE
        elif health == verification.MINOR:
            severity = "Limited marks"
        checked_crop = UNSURE if identity_conflict else crop
        if phase3:
            cloud = verification.reconcile_mines(checked_crop,cloud,detail)
        advice, extra = verification.verify(checked_crop, cloud, detail, spreading, health, extensive)
    else:
        advice = review(crop, signs, spreading, severity=="Severe")
    if crop_hint is not None and crop_hint not in vision.CROPS:
        raise ValueError("Unsupported crop hint")
    if crop_hint and crop in vision.CROPS and crop != crop_hint:
        advice = (UNSURE,"Check the host before comparing possible causes.",
                  "Ask a local adviser to check the whole plant and affected part.",
                  "Track changes with dated photographs.",advice[4],advice[5],("expert","soil"))
        extra = ((),"The entered crop differs from the visual identification.",
                 "Include the whole plant, flowers or fruit.")
        health, severity = verification.UNCLEAR, UNSURE
    report = Report(uuid4().hex[:12].upper(), datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                    mode, model, crop, part, stage, signs, health, severity, evidence, *advice,
                    " ".join(notes) or "Single visual assessment.",tuple(p.check for p in photos),*extra,
                    scope=routing.coverage(crop,crop_hint) if phase3 else "")
    return Outcome(" ".join(notes),report,mode,model)
