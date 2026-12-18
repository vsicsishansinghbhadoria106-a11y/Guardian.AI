"""Read-only comparison of the owner-reported T4 study against an optional Drive copy."""
from pathlib import Path
import math

from .cohorts import read, LABELS
from .field_eval import verify

# User-supplied rounded validation macro F1, never inputs to training or selection.
SCORES = {"MobileNetV3Small": (.898161, .903208), "EfficientNetB0": (.915798, .914371),
          "EfficientNetV2B0": (.856355, .881294)}
# Transcribed from the saved aggregate mixed evaluation. Rows are references.
FLAT = [[3, 7, 1, 13], [7, 4, 1, 12], [1, 1, 6, 16], [7, 0, 2, 15]]
GATED = [[0, 4, 0, 20], [3, 1, 0, 20], [1, 1, 0, 22], [2, 0, 1, 21]]


def check_external(report):
    for policy, expected in (("flat", FLAT), ("hierarchical", GATED)):
        data = report["external"][policy]
        if data["labels"] != list(LABELS) or data["confusion"] != expected:
            raise ValueError("Different label order or field matrix")
        accepted = sum(sum(r[:-1]) for r in expected)
        correct = sum(expected[i][i] for i in range(3))
        for key, counts in {"accepted_accuracy": (correct, accepted),
                            "false_rejection": (sum(r[-1] for r in expected[:-1]), 72),
                            "false_acceptance": (sum(expected[-1][:-1]), 24)}.items():
            if (data[key]["count"], data[key]["total"]) != counts:
                raise ValueError("Inconsistent " + policy + " " + key)
    far = report["unrelated"]["flat"]["false_acceptance"]
    if (far["count"], far["total"]) != (0, 142) or not math.isclose(
            report["external"]["flat"]["macro_f1"], .239340, abs_tol=.0000005):
        raise ValueError("Unexpected negative probe or field F1")


def check_drive(staged):
    folders = {}
    splits = set()
    for path in staged.glob("*/configuration.json"):
        folder = path.parent
        config = read(path)
        name = config["backbone"]
        score = read(folder/"validation.json")["heads"]["mixed"]["macro_f1"]
        if name not in SCORES or not math.isclose(score, SCORES[name][0], abs_tol=.0000005):
            continue
        if name in folders:
            raise ValueError("Ambiguous experiment selection")
        histories = list(folder.glob("progressive-*/history.json"))
        if len(histories) != 1:
            raise ValueError("Missing or ambiguous fine-tuning run")
        history = read(histories[0])
        if not history[-1]["stop"] or not math.isclose(
                max(r["score"] for r in history), SCORES[name][1], abs_tol=.0000005):
            raise ValueError("Different or incomplete tuning history")
        folders[name] = folder
        splits.add(config["manifest"])
    if folders.keys() != SCORES.keys() or len(splits) != 1:
        raise ValueError("Need three matching T4 experiments from a single cohort")
    for recipe in ("control", "mixed"):
        paths = list(folders["EfficientNetB0"].glob(recipe + "-*/manifest.json"))
        if len(paths) != 1:
            raise ValueError("Ambiguous or missing export")
        bundle = paths[0].parent
        spec = verify(bundle)
        if (spec["split_sha256"] not in splits or spec["recipe"] != recipe
                or spec["architecture"] != "EfficientNetB0" or spec["precision"] != "fp32"
                or spec["parity"]["examples"] != 12 or not 0 <= spec["parity"]["max_abs"] < .000006):
            raise ValueError("Unexpected T4 export")
        if recipe == "mixed":
            check_external(read(bundle/"evaluation.json"))
    return "T4 summaries, split, parity records and export hashes match"


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("staged", type=Path)
    print(check_drive(parser.parse_args().staged))
