"""Crop routing and independent visual verification. Releases require explicit review."""
from dataclasses import dataclass
import math

from . import verification as evidence
from .vision import CROPS

STUDY_HOSTS = frozenset({"tomato","maize","potato"})
BLIGHT = {"early blight","late blight"}


def coverage(crop, hint=None):
    note = ("Crop unresolved. Add a whole-plant view." if crop not in CROPS else
            "General vision only. A specialist for this crop is under evaluation." if crop in STUDY_HOSTS else
            "General vision only. No specialist coverage for this crop.")
    if hint in CROPS:
        note += f" User-supplied crop: {hint}. This is context only."
        if crop in CROPS and hint!=crop:
            note += " Crop identities differ. Verify the host before acting."
    return note


def needs_detail(row):
    # A second view of the same pixels can help adjudicate reassurance or
    # a suspected pattern. Preserve it for ambiguous and conflicting cases.
    return (row["appearance"]!="visible damage" or row["uncertainty"]!="limited"
            or any(item["cause"] in evidence.PATTERNS for item in row["candidates"])
            or bool(set(row["signs"]) & (evidence.CLEAR | {"shadows or glare","isolated small blemish",
                        "winding trails on leaves","brown spots on leaves","interveinal yellowing"})))


@dataclass(frozen=True)
class Routing:
    state: str
    candidate: str = ""
    support: tuple = ()


def reconcile(crop, observations, detail, predictions, accepted=()):
    """Research-only comparison. All argmaxes are global, before any host checks.

    Never use a model score as evidence of health. Avoid false agreement when
    a model is missing a condition, and never veto a separately supported pest.
    """
    if crop not in CROPS:
        return Routing("ambiguous host")
    if crop not in STUDY_HOSTS:
        return Routing("unsupported host")
    if not predictions:
        return Routing("specialist unavailable")
    if len(set(predictions))!=1:
        return Routing("different views disagree")
    host,_,cause=predictions[0].partition("/")
    if host!=crop:
        return Routing("wrong model host")
    if not observations or observations.get("domain")!="plant" or observations.get("crop")!=crop:
        return Routing("missing or conflicting independent host")
    if cause=="healthy":
        return Routing("healthy class cannot rule out hidden injury")
    if cause not in BLIGHT or crop not in {"tomato","potato"}:
        return Routing("condition outside verified specialist scope")
    if accepted and cause not in accepted:
        return Routing("alternative supported cause")
    if evidence.interpret(observations,detail) in {evidence.NORMAL,evidence.MINOR,evidence.UNCLEAR}:
        return Routing("inconclusive injury")
    if detail and detail["spot"]=="absent":
        return Routing("detail conflict")
    exclusions={a for c in observations["candidates"] if c["cause"]==cause for a in c["against"]}
    fact=dict(support=observations["signs"],against=exclusions)
    marks=evidence.PATTERNS[cause].evidence(crop,observations,fact)
    if not marks:
        return Routing("defining evidence missing or contradicted")
    return Routing("research hypothesis only",cause,tuple(marks))


def uncertainty(scores):
    """No host masking or cut-off guessed from a closed-set output."""
    if len(scores)<2 or any(not math.isfinite(x) or x<0 or x>1 for x in scores) or abs(sum(scores)-1)>.025:
        raise ValueError("Invalid probabilities")
    a,b=sorted(scores,reverse=True)[:2]
    return a-b,-sum(p*math.log(p) for p in scores if p>0)/math.log(len(scores))


def investigate(crop,images,primary,detail,ranked,engine):
    """Opt-in research path only. Never choose a model from a reference label."""
    if crop not in STUDY_HOSTS or not primary or primary.get("crop")!=crop:
        return reconcile(crop,primary,detail,[],ranked)
    if primary.get("part") not in {"leaf","whole plant"}:
        return Routing("unsupported plant part")
    try:
        outputs=[engine(image) for image in images]
        for scores,_ in outputs:
            uncertainty(scores)
            if len(scores)!=len(engine.names):
                raise ValueError("Output labels")
        predictions=[engine.names[max(range(len(p)),key=p.__getitem__)] for p,_ in outputs]
        return reconcile(crop,primary,detail,predictions,ranked)
    except (OSError,RuntimeError,ValueError,IndexError):
        return Routing("specialist unavailable")
