"""Test how well simple color statistics separate image sources, without classifying disease."""
from collections import Counter
from pathlib import Path
import numpy as np

from .cohorts import LABELS, read, split_hash
from .field_fit import image
from .field_protocol import validate
from .field_transfer import plan
from .fit import dump
from guardian_ml.runtime import digest

ROLES = {"train": {"slif","pv"}, "validation": {"slif","pv"},
         "development": {"plantdoc"}, "controlled": {"pv"}, "external": {"waykule"}}


def summarize_pixels(x):
    """Equal areas. Each sample consists of 9,216 pixels."""
    if x.shape != (160,160,3) or not np.isfinite(x).all():
        raise ValueError("Need one 160 px image")
    mask = np.ones((160,160), dtype=bool)
    mask[16:-16,16:-16] = False
    def stats(view):
        rgb = view.reshape(9216,3).astype(np.float64)
        return np.concatenate([rgb.mean(axis=0), rgb.std(axis=0)])
    return np.stack([stats(x[mask]), stats(x[32:128,32:128])])


def match(controls, field, labels):
    """Match counts within each supported label before extracting any statistics."""
    for role, items in (("control", controls), ("field", field)):
        for row in items:
            if (row["source"] not in ROLES.get(row["split"], set())
                    or (row["source"] == "pv") != (role == "control")):
                raise ValueError("Forbidden image source or role")
    if not labels or not set(labels) <= set(LABELS[:-1]):
        raise ValueError("Expected supported classes only")
    paired = []
    for label in labels:
        def subset(rows):
            return sorted((r for r in rows if r["label"] == label), key=lambda r:r["sha256"])
        pv, other = subset(controls), subset(field)
        if not other or len(pv) < len(other):
            raise ValueError("Insufficient matching controls")
        paired.extend(zip(pv, other))
    members = [r for pair in paired for r in pair]
    if any(len({r[k] for r in members}) != len(members) for k in ("sha256","group")):
        raise ValueError("Duplicate member")
    return paired


def project(train, evaluation):
    """A fixed nearest-centroid rule. Fit scale and centroids on training sources only."""
    train = np.asarray(train, dtype=float)
    evaluation = np.asarray(evaluation, dtype=float)
    if any(x.ndim != 3 or x.shape[1:] != (2,6) or not len(x) or not np.isfinite(x).all()
           for x in (train, evaluation)):
        raise ValueError("Invalid paired features")
    centers = train.mean(axis=0)
    delta = centers[1]-centers[0]
    weight = delta / np.maximum(train.var(axis=(0,1)), 1.e-8)
    if np.allclose(weight, 0):
        raise ValueError("No source contrast")
    decisions = ((evaluation-centers.mean(axis=0)) @ weight) > 0
    return dict(control=int((~decisions[:,0]).sum()), field=int(decisions[:,1].sum()),
                pairs=len(evaluation), balanced_accuracy=float((decisions[:,1].mean()
                                                          + (~decisions[:,0]).mean()) / 2))


def run(manifest):
    validate(manifest)
    def subset(split):
        return [r for r in read(manifest/(split+".json")) if r["label"] in LABELS[:-1]]
    train = read(manifest/"train.json")
    design = plan([r for r in train if r["source"] in {"pv","slif"}])
    controlled = subset("controlled")
    training = match([r for r in train if r["source"]=="pv"], design["field_only"], LABELS[:-1])
    groups = {r["group"] for pair in training for r in pair}
    cache = {}
    def features(pairs):
        for pair in pairs:
            for row in pair:
                key = row["sha256"]
                if key not in cache:
                    cache[key] = summarize_pixels(image(row,160))
        return np.array([[cache[r["sha256"]] for r in pair] for pair in pairs])

    x = features(training)
    reports = {}
    probes = dict(validation=match(subset("validation"), design["validation"], LABELS[:-1]),
                  waykule=match(controlled, subset("external"), LABELS[:-1]),
                  plantdoc=match(controlled, subset("development"), LABELS[:2]))
    for key, pairs in probes.items():
        if groups.intersection(r["group"] for pair in pairs for r in pair):
            raise ValueError("Training source reused")
        y = features(pairs)
        reports[key] = {view:project(x[:,:,i], y[:,:,i]) for i,view in enumerate(("border","center"))}
        reports[key]["pairs_by_label"] = dict(Counter(pair[0]["label"] for pair in pairs))
    signature = dict(membership=manifest.name, module=digest(Path(__file__).read_bytes()),
                     numpy=np.__version__)
    target = Path(".local/source-probe")/(split_hash(signature)[:20]+".json")
    target.parent.mkdir(parents=True, exist_ok=True)
    result = dict(training_pairs=len(training), signature=signature, reports=reports)
    if target.exists():
        if read(target) != result:
            raise ValueError("Changed result for saved experiment")
    else:
        dump(target, result)
    return result


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    print(run(parser.parse_args().manifest))
