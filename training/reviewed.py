"""Offline entry point for reviewed scanner datasets. No automatic health-data acquisition."""
import argparse
import json
from pathlib import Path

from .data import build_splits
from .fit import Experiment, compare, dump, experiment_dir
from .export import export

# Source grouping is domain-specific. Mixed views of one subject must stay together.
GROUP_KEY = {"skin": "patient", "oral": "patient", "reptile": "observer", "crop": "plant"}


def reviewed_data(path):
    source = json.loads(path.read_text(encoding="utf8"))
    domain = source["domain"]
    if domain not in GROUP_KEY or source["group_unit"] != GROUP_KEY[domain]:
        raise ValueError("Invalid grouping unit for scanner")
    if source.get("reviewed_for_research") is not True or not source.get("rights_reference"):
        raise ValueError("Missing permission or provenance review")
    if domain in ("skin", "oral") and source.get("clinical_data_reviewed") is not True:
        raise ValueError("Clinical data review required")
    cfg = Experiment(domain, source["dataset"], source["license"], tuple(source["labels"]),
                     size=source.get("size", 224), flip=domain == "crop")
    items = []
    for row in source["records"]:
        # Only pseudonymous IDs and redacted paths may be used in manifests.
        items.append({k: row[k] for k in ("path", "group", "label", "pool")})
    rows, exclusions = build_splits(path.parent, items, cfg.labels)
    return cfg, rows, exclusions


def train(path, out):
    cfg, rows, exclusions = reviewed_data(path)
    root = path.parent
    research = [r for r in rows if r["split"] != "external"]
    external = [r for r in rows if r["split"] == "external"]
    directory = experiment_dir(out, cfg, research)
    dump(directory / "exclusions.json", exclusions)
    winner = compare(root, research, cfg, directory)
    export(root, research, cfg, directory, winner, (root, external) if external else None)
    return directory


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--out", type=Path, default=Path("runs"))
    print(train(**vars(parser.parse_args())))
