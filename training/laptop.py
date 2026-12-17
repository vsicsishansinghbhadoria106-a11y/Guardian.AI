"""Reproduce the two-stage laptop study. No app imports and no model registration."""
import argparse
import json
from pathlib import Path
from collections import Counter

from guardian_ml.runtime import (cpu_session, decide, digest, probabilities, run_logits,
                                 validate_labels, validate_manifest)
from .data import audit, components, split_hash
from .export import export, tensor
from .fit import BACKBONES, compact, compare, crop_config, dump, experiment_dir
from .plantdoc import probe
from .reviewed import reviewed_data

CROP_SPLIT = "5f123dc34d3c8ca7d58ca062244ad2cfadbc9f6115abe10c27453cb012b5c6d0"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def verify(directory):
    """Check the local research files without deserializing graphs or reading image pixels."""
    cfg = read(directory / "experiment.json")
    rows = read(directory / "splits.json")
    audit(rows, cfg["config"]["labels"])
    if split_hash(rows) != cfg["split_sha256"]:
        raise ValueError("Changed split")
    winner = read(directory / "comparison.json")["winner"]
    for precision in (("fp32", "int8") if cfg["config"]["domain"] == "crop" else ("fp32",)):
        folder = directory / precision
        meta = read(folder / "manifest.json")
        if (meta["architecture"] != winner or meta["precision"] != precision
                or meta["status"] != "candidate" or meta["domain"] != cfg["config"]["domain"]
                or meta["split_sha256"] != cfg["split_sha256"]
                or read(folder / "labels.json") != cfg["config"]["labels"]):
            raise ValueError("Candidate identity mismatch")
        for name, stem in [("model.onnx", "model"), ("labels.json", "labels"), ("evaluation.json", "evaluation")]:
            if digest((folder / name).read_bytes()) != meta[stem + "_sha256"]:
                raise ValueError("Changed candidate artifact")
        report = read(folder / "evaluation.json")
        if (report["model_sha256"] != meta["model_sha256"] or report["split_sha256"] != cfg["split_sha256"]
                or report["locked_test"]["evaluation_sha256"] != split_hash([r for r in rows if r["split"] == "test"])):
            raise ValueError("Results do not correspond to the run")
        if meta["domain"] == "crop" and "external" not in report:
            raise ValueError("Missing source-shift probe")
        print(directory.name, precision, "verified", flush=True)


def crop(root, out):
    """Train three compact candidates, then just the validation winner on the full split."""
    info = read(root / "audit.json")
    rows = read(root / "splits.json")
    if split_hash(rows) != CROP_SPLIT or info["split_sha256"] != CROP_SPLIT:
        raise ValueError("Run training.data and verify the published split")
    selected = None
    for stage, subset, batch in [("pilot", compact(rows), 8), ("full", rows, 16)]:
        cfg = crop_config(info, batch=batch)
        destination = experiment_dir(out / stage, cfg, subset)
        selected = compare(root, subset, cfg, destination, names=(selected,) if selected else BACKBONES)
        other = root.parent / "plantdoc"
        external = probe(other, rows)
        dump(destination / "external_sources.json", external)
        export(root, subset, cfg, destination, selected, external=(other, external))
        verify(destination)


def wildlife(root, out):
    cfg, rows, exclusions = reviewed_data(root / "research.json")
    if cfg.domain != "reptile" or any(r["split"] == "external" for r in rows):
        raise ValueError("Use training.reviewed for other studies")
    dest = experiment_dir(out, cfg, rows)
    dump(dest / "exclusions.json", exclusions)
    selected = compare(root, rows, cfg, dest, names=("MobileNetV3Small",))
    export(root, rows, cfg, dest, selected, int8=False)
    verify(dest)


def reject_unrelated(directory, source):
    """Evaluate only the trusted local FP32 crop experiment on the unrelated wildlife sample."""
    verify(directory)
    root = directory / "fp32"
    meta = read(root / "manifest.json")
    labels = validate_labels(read(root / "labels.json"))
    validate_manifest(meta, labels, "crop")
    cfg = crop_config(dict(revision=meta["dataset"], labels=labels), size=meta["size"])
    other, rows, _ = reviewed_data(source / "research.json")
    if other.domain != "reptile" or not rows:
        raise ValueError("Missing wildlife sample")
    training = read(directory / "splits.json")
    if any(len({r["domain"] for r in group}) > 1 for group in components(
            [dict(r, domain="crop") for r in training] + [dict(r, domain="wildlife") for r in rows])):
        raise ValueError("Potential training overlap")
    weights = (root / "model.onnx").read_bytes()
    if digest(weights) != meta["model_sha256"]:
        raise ValueError("Changed export")
    session = cpu_session(weights, meta)
    statuses, errors = Counter(), Counter()
    for row in rows:
        photo = tensor(source, row, cfg)
        scores = probabilities(run_logits(session, photo, meta), meta["temperature"])[0]
        decision = decide(scores, labels, meta["threshold"], meta["margin"])
        statuses[decision.status] += 1
        if decision.label:
            errors[decision.label] += 1
    report = dict(model_sha256=meta["model_sha256"], probe_sha256=split_hash(rows),
                  count=len(rows), statuses=dict(statuses), incorrect_labels=dict(errors),
                  false_acceptance=statuses["accepted"] / len(rows))
    dump(directory / "unrelated.json", report)
    print(json.dumps(report))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--crop", action="store_true")
    mode.add_argument("--wildlife", action="store_true")
    mode.add_argument("--verify", type=Path, nargs="+")
    mode.add_argument("--probe", type=Path, help="Directory of your trusted local crop run")
    args = parser.parse_args()
    if args.verify:
        for directory in args.verify:
            verify(directory)
    elif args.probe:
        reject_unrelated(args.probe, Path("data/wildlife"))
    elif args.crop:
        crop(Path("data/plantvillage"), Path(".local"))
    else:
        wildlife(Path("data/wildlife"), Path(".local/reptile"))
