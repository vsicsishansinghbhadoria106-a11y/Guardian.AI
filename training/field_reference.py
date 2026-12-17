"""Re-score a locally created frozen FP32 baseline, keeping its original temperature."""
from pathlib import Path
import argparse
import json
import time

from guardian_ml.runtime import cpu_session, digest, validate_manifest
from .cohorts import LABELS, PRIMARY, read
from .field_eval import check_manifest, classify_sample, verify, PARTITIONS
from .field_metrics import report


def compare_reference(manifest, original, mixed):
    check_manifest(manifest)
    reference = read(original/"manifest.json")
    gate = verify(mixed)
    labels = read(original/"labels.json")
    validate_manifest(reference, labels, "crop")
    if (reference["split_sha256"] != PRIMARY or list(LABELS) != labels
            or reference["precision"] != "fp32" or reference["size"] != gate["size"]
            or reference["architecture"] != "MobileNetV3Small" or gate["recipe"] != "mixed"
            or gate["split_sha256"] != manifest.name):
        raise ValueError("Expected full baseline and comparable field candidate")
    source = (original/"model.onnx").read_bytes()
    if (digest(source) != reference["model_sha256"]
            or digest((original/"labels.json").read_bytes()) != reference["labels_sha256"]):
        raise ValueError("Baseline changed")
    first = cpu_session(source, reference)
    second = cpu_session((mixed/"model.onnx").read_bytes(), gate)
    temperatures = [reference["temperature"], gate["calibration"][1]["temperature"]]
    result = dict(model=reference["model_sha256"], gate=gate["model_sha256"],
                  split=manifest.name, temperatures=temperatures)
    for name in PARTITIONS:
        start = time.perf_counter()
        records = []
        for r in read(manifest/(name+".json")):
            if r["split"] != name:
                raise ValueError("Role changed")
            entry = classify_sample(r, first, reference)
            if entry["quality"] == "ok":
                entry["domain_logits"] = classify_sample(r, second, gate)["domain_logits"]
            records.append(entry)
        result[name] = dict(size=len(records), seconds=time.perf_counter()-start,
                            flat=report(records, temperatures, False),
                            hierarchical=report(records, temperatures, True))
        print(name, result[name]["flat"]["accepted_accuracy"], flush=True)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("manifest", "original", "mixed", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = compare_reference(args.manifest, args.original, args.mixed)
    with args.output.open("x", encoding="utf8") as f:
        json.dump(result, f, allow_nan=False, indent=2)
