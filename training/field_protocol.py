"""Run the registered field comparison in separate processes. No application imports this."""
from pathlib import Path
import json

from .cohorts import audit_roles, freeze, read, reserve, split_hash
from .field_eval import check_manifest, export_candidate, independent_once, verify
from .field_fit import fit
from .fit import BACKBONES
from .progressive import select, tune

# Portable membership checks complement hashes of bytes produced by the installed image libraries.
DEVELOPMENT = "aaedb65582af734502bff97970ff102fcd701560254fad62972a8fe8452bc4f8"
INDEPENDENT = "8ff1bfddd9e19ee9f03ce255cedcdc9b08d0be97536582a33fef1fa43b5e6052"


def membership(rows):
    keys = ("source", "group", "label", "domain", "category", "split")
    return split_hash(sorted([r[key] for key in keys] for r in rows))


def validate(folder):
    check_manifest(folder)
    rows = [r for path in folder.glob("*.json") for r in read(path)]
    audit_roles(rows)
    if membership(rows) != DEVELOPMENT:
        raise ValueError("Cohort membership changed. Review the sources before a new experiment.")


def prepare():
    folder = freeze()
    validate(folder)
    return folder


def train(folder, dest, name, progressive):
    validate(folder)
    out = fit(folder, dest / ("staged" if progressive else "frozen"), name)
    if progressive:
        tune(folder, out)
    return out


def choose(folder, runs):
    validate(folder)
    names = [read(run/"configuration.json")["backbone"] for run in runs]
    if len(set(names)) != len(names) or set(names) not in ({BACKBONES[0]}, set(BACKBONES)):
        raise ValueError("Use the baseline alone or all three encoders")
    score, _, winner, tuned = select(runs)
    if read(winner/"configuration.json")["manifest"] != folder.name:
        raise ValueError("Wrong experiment")
    return dict(runs=[str(run) for run in runs], validation_macro_f1=score,
                winner=str(winner), checkpoint=str(tuned) if tuned else None, cohort=folder.name)


def export_selection(folder, info):
    # Verify the decision against validation data again, before reading development scores.
    if info != choose(folder, [Path(s) for s in info["runs"]]):
        raise ValueError("Stale selection")
    winner = Path(info["winner"])
    artifacts = {}
    for name in ("control", "mixed", "fine"):
        if name == "fine" and not info["checkpoint"]:
            continue
        checkpoint = Path(info["checkpoint"]) if name == "fine" else None
        bundle = export_candidate(folder, winner, name, checkpoint)
        spec = verify(bundle)
        if spec["recipe"] != name or spec["split_sha256"] != folder.name:
            raise ValueError("Unexpected export")
        print(name, spec["parity"], spec["model_sha256"], flush=True)
        artifacts[name] = str(bundle)
    return artifacts


def final_test(folder, bundle, save):
    """Evaluate once per persistent study location. The caller must freeze the protocol first."""
    validate(folder)
    receipt = save/"independent-result.json"
    if receipt.exists() or (save/"independent-started.json").exists():
        raise ValueError("An independent test was already started at this location")
    spec = verify(bundle)
    if spec["recipe"] not in ("mixed", "fine") or spec["split_sha256"] != folder.name:
        raise ValueError("Wrong experiment")
    rows = reserve(folder)
    if membership(rows) != INDEPENDENT:
        raise ValueError("Reserved sources changed")
    with (save/"independent-started.json").open("x", encoding="utf8") as f:
        json.dump(dict(model=spec["model_sha256"], membership=INDEPENDENT, split=split_hash(rows)), f)
    return independent_once(folder, bundle, rows, receipt)


def lesson(status):
    """Research report text only. Do not reveal a candidate class, confidence or treatment."""
    return {
        "quality": "Retake in even daylight. Keep the whole leaf in focus and avoid reflections.",
        "plant_gate": "The subject is unclear. Photograph a single leaf and record the whole plant separately.",
        "crop_gate": "This exercise covers tomato leaves only. Verify the crop with the grower.",
        "unsupported": "The example is outside the supported set. Ask a local agricultural specialist.",
        "uncertain": "No reliable match. Record the date and how symptoms change across leaves.",
        "accepted": "Experimental match withheld. Compare both leaf surfaces and seek expert review."
    }.get(status, "No result. Keep the original photo for an agricultural specialist.")


def education(report):
    return [{"examples": n, "guidance": lesson(reason)} for reason, n in report["reasons"].items() if n]
