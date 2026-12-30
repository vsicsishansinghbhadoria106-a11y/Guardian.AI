"""Paired tomato development validation. Never reads independent images or outcomes."""
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import numpy as np
from PIL import Image, ImageStat

from guardian_ml.runtime import cpu_session, decide, preprocess, probabilities, run_logits
from .cohorts import LABELS
from .data import split_hash
from .india_crop import matched_arms
from .india_evaluation import validation_report
from .india_jobs import JOBS, download, readiness, unpack
from .india_policy import verify_development
from .india_runner import train_one

SIZES = (160, 224)
DRAWS = 10_000
SEED = 2026


def _rates(matrices):
    """Last column includes quality failures, explicit unknowns and uncertain answers."""
    def ratio(a, b):
        return np.divide(a, b, out=np.full(a.shape, np.nan), where=b > 0)

    known = matrices[..., :-1, :].sum(axis=(-1, -2))
    accepted = matrices[..., :, :-1].sum(axis=(-1, -2))
    bad = matrices[..., -1, :-1].sum(axis=-1)
    correct = matrices.diagonal(axis1=-2, axis2=-1)[..., :-1]
    support = matrices.sum(axis=-1)[..., :-1]
    predicted = matrices.sum(axis=-2)[..., :-1]
    f1 = ratio(2*correct, support+predicted)
    # Missing support cannot count as zero performance on an absent class.
    f1[support == 0] = np.nan
    result = dict(supported_macro_f1=f1.mean(axis=-1),
                  supported_coverage=ratio(accepted-bad, known),
                  accepted_accuracy=ratio(correct.sum(axis=-1), accepted),
                  false_acceptance=ratio(bad, matrices[..., -1, :].sum(axis=-1)))
    for i, label in enumerate(LABELS[:-1]):
        result["recall_"+label] = ratio(correct[..., i], support[..., i])
    return result


def _paired(farms):
    """Resample whole validation farms together for both sizes, in small batches."""
    totals = farms.sum(axis=0)
    original = _rates(totals)
    rng = np.random.default_rng(SEED)
    draws = {name: [] for name in original}
    for start in range(0, DRAWS, 64):
        weights = rng.multinomial(len(farms), np.full(len(farms), 1/len(farms)),
                                  size=min(64, DRAWS-start))
        sampled = np.tensordot(weights, farms, axes=(1,0))
        for name, scores in _rates(sampled).items():
            delta = scores[:,1] - scores[:,0]
            draws[name].extend(delta[np.isfinite(delta)])
    result = {}
    for name, scores in original.items():
        delta = scores[1] - scores[0]
        valid = len(draws[name])
        # Withhold an interval if any resample lacks a denominator. Constant
        # differences are also uninformative about uncertainty beyond this sample.
        bounds = np.percentile(draws[name], [2.5,97.5]) if valid == DRAWS else None
        result[name] = dict(delta=float(delta) if np.isfinite(delta) else None,
                            valid_draws=valid, ci95=(bounds.tolist() if bounds is not None
                                                     and bounds[0] < bounds[1] else None))
    return dict(farms=len(farms), direction="224 minus 160", seed=SEED, draws=DRAWS,
                method="paired validation farm percentile bootstrap", metrics=result)


def _balance(rows, outcomes):
    """Equal plant within farm, then equal farm within each reference class."""
    result = {}
    supported = []
    for truth, label in enumerate(LABELS):
        farms = {}
        counts = Counter()
        for row in rows:
            if row["label"] != label:
                continue
            counts[row["farm"]] += 1
            plants = farms.setdefault(row["farm"], {})
            hits = plants.setdefault(row["plant"], np.zeros((2, len(LABELS)), dtype=int))
            for index, size in enumerate(SIZES):
                hits[index, outcomes[size][row["sha256"]]] += 1
        if len(farms) < 2:
            raise ValueError("Insufficient farms for sensitivity analysis")
        rates = {}
        for farm, plants in sorted(farms.items()):
            hist = np.stack([plants[k] for k in sorted(plants)])
            rates[farm] = (hist / hist.sum(axis=-1, keepdims=True)).mean(axis=0)
        averages = np.stack(list(rates.values()))
        entry = dict(photos=counts.total(), plants=sum(map(len, farms.values())), farms=len(farms),
                     largest_farm_photo_share=max(counts.values()) / counts.total())
        if truth == len(LABELS)-1:
            entry["false_acceptance"] = (1 - averages[:, :, -1]).mean(axis=0).tolist()
            entry["highest_farm_false_acceptance"] = (1 - averages[:, :, -1]).max(axis=0).tolist()
        else:
            recalls = averages[:, :, truth]
            entry.update(recall=recalls.mean(axis=0).tolist(),
                         lowest_farm_recall=recalls.min(axis=0).tolist(),
                         coverage=(1 - averages[:, :, -1]).mean(axis=0).tolist())
            supported.append({farm: matrix[:, truth] for farm, matrix in rates.items()})
        result[label] = entry

    # Omit each whole supported farm once, including all its represented labels.
    totals = [np.stack(list(by_farm.values())).sum(axis=0) for by_farm in supported]
    macro = np.mean([s / len(f) for s, f in zip(totals, supported)], axis=0)
    deltas = []
    for farm in sorted(set().union(*supported)):
        without = [(s - f.get(farm, 0)) / (len(f) - int(farm in f))
                   for s, f in zip(totals, supported)]
        a, b = np.mean(without, axis=0)
        deltas.append(float(b - a))
    return dict(sizes=list(SIZES), classes=result, supported_macro_recall=macro.tolist(),
                delta=float(macro[1] - macro[0]), supported_farms=len(deltas),
                leave_one_farm_out_delta_range=[min(deltas), max(deltas)],
                opposite_directions=min(deltas) < -1e-12 and max(deltas) > 1e-12)


def _matched_coverage(plan, outputs, temperatures, reports, accepted):
    """Compare only attainable coverage. Never weaken either reviewed setting."""
    thresholds = {}
    for size in SIZES:
        # Reject ties as a block when making the cut stricter. Unsupported
        # examples never choose the threshold, but still count against precision.
        grouped = Counter(accepted[size])
        cuts = {}
        count = 0
        for confidence in sorted(grouped, reverse=True):
            count += grouped[confidence]
            cuts[count] = confidence
        if count:
            cuts[count] = reports[str(size)]["threshold"]
        thresholds[size] = cuts
    choices = set.intersection(*(set(cuts) for cuts in thresholds.values()))
    if not choices:
        return dict(available=False, reason="No common positive coverage without splitting ties")
    limit = max(choices)
    comparisons = {}
    for size in SIZES:
        previous = reports[str(size)]
        cut = thresholds[size][limit]
        if cut == previous["threshold"]:
            metrics = previous
        else:
            metrics = validation_report(plan, outputs[size], temperature=temperatures[size],
                                        threshold=cut, margin=previous["margin"])
        final = metrics["final"]
        if final["supported_coverage"]["count"] != limit:
            raise ValueError("Mismatched coverage after replay")
        comparisons[str(size)] = dict(threshold=cut, margin=metrics["margin"], final=final,
                                      confident_errors=metrics["confident_errors"],
                                      decisions=metrics["decisions"])
    return dict(available=True, supported_accepted=limit, validation=comparisons,
                purpose="descriptive development comparison only")


def compare(plan, outputs, temperatures):
    """Accept only complete validation logits, with a separate calibrated temperature per size."""
    matched_arms(plan)
    if set(outputs) != set(SIZES) or set(temperatures) != set(SIZES):
        raise ValueError("Both predeclared resolutions are required")
    rows = [r for r in plan["rows"] if r["split"] == "validation"]
    keys = sorted({r["farm"] for r in rows})
    indices = {key:i for i,key in enumerate(keys)}
    matrices = np.zeros((len(keys), 2, len(LABELS), len(LABELS)), dtype=np.int64)
    reports = {}
    changes = Counter()
    outcomes = {size: {} for size in SIZES}
    accepted = {size: [] for size in SIZES}
    for index, size in enumerate(SIZES):
        scores = outputs[size]
        report = validation_report(plan, scores, temperature=temperatures[size])
        reports[str(size)] = report
        for row in rows:
            key = row["sha256"]
            i, j = LABELS.index(row["label"]), len(LABELS)-1
            if scores[key] is not None:
                p = probabilities(np.asarray(scores[key])[None], temperatures[size])[0]
                decision = decide(p, LABELS, report["threshold"], report["margin"])
                if decision.label:
                    j = LABELS.index(decision.label)
                    if i != len(LABELS)-1:
                        accepted[size].append(float(p[j]))
            matrices[indices[row["farm"]],index,i,j] += 1
            if index:
                changes[f"{outcomes[SIZES[0]][key]}_to_{j}"] += 1
            outcomes[size][key] = j
        if matrices[:,index].sum(axis=0).tolist() != report["final"]["confusion"]:
            raise ValueError("Inconsistent final confusion matrix")
    return dict(stage="development", independent_test="locked", labels=list(LABELS),
                validation=reports, transitions=dict(changes), paired=_paired(matrices),
                farm_sensitivity=_balance(rows, outcomes),
                matched_coverage=_matched_coverage(plan, outputs, temperatures, reports, accepted))


def _predict(plan, root, cfg, selected, assets, architecture, temperature):
    """Only use bytes just produced and parity-checked by the India training engine."""
    model = assets["model.onnx"]
    meta = json.loads(assets["manifest.json"])
    if (meta["size"] != cfg.size or meta["architecture"] != architecture
            or meta["training_sha256"] != split_hash(sorted(selected))
            or meta["temperature"] != temperature or meta["threshold"] != .75 or meta["margin"] != .15
            or sha256(model).hexdigest() != meta["model_sha256"]):
        raise ValueError("Changed candidate or mismatched comparison arm")
    session = cpu_session(model, meta, threads=2)
    scores = {}
    for row in plan["rows"]:
        if row["split"] != "validation":
            continue
        key = row["sha256"]
        with Image.open(root/key) as image:
            if min(image.size) < cfg.size:
                scores[key] = None
                continue
            batch = preprocess(image, cfg.size)
        stats = ImageStat.Stat(Image.fromarray(batch[0].astype("uint8")).convert("L"))
        if not 45 <= stats.mean[0] <= 220 or stats.stddev[0] < 12:
            scores[key] = None
            continue
        scores[key] = run_logits(session, batch, meta)[0]
    return scores, meta["model_sha256"]


def run(work):
    """Opt-in only via a reviewed crop job. No changes to any app default."""
    status = readiness("crop", cloud=False)
    if not status["ready"]:
        return status
    job = JOBS["crop"]
    if job.get("resolution_comparison") is not True:
        raise ValueError("No reviewed resolution comparison")
    from .fit import Experiment
    import tensorflow as tf

    work.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=work) as tmp:
        temp = Path(tmp)
        root = temp/"originals"
        root.mkdir()
        plan = unpack(download(job, temp), "crop", root)
        pin = verify_development(plan, root)["plan_sha256"]
        arms = matched_arms(plan)
        code = {p.name:sha256(p.read_bytes()).hexdigest() for p in Path(__file__).parent.glob("*.py")}
        experiment = split_hash([pin, job["sha256"], code, tf.__version__, np.__version__])
        directory = work/("resolution-"+uuid4().hex)
        directory.mkdir()
        seen = set()
        for arm, selected in arms.items():
            for architecture in ("MobileNetV3Small","EfficientNetB0"):
                outputs, temperatures, runs = {}, {}, {}
                for size in SIZES:
                    cfg = Experiment("crop", "India "+pin, job["license"], tuple(LABELS),
                                     size=size, seed=SEED, flip=True)
                    key = split_hash([experiment, architecture, arm, asdict(cfg), selected])
                    result, assets = train_one(plan, root, cfg, selected, arm, architecture,
                                               work/"checkpoints"/key)
                    temperatures[size] = result["validation"]["temperature"]
                    outputs[size], model_id = _predict(plan, root, cfg, selected, assets,
                                                       architecture, temperatures[size])
                    if model_id in seen:
                        raise ValueError("Repeated graph across comparison arms")
                    seen.add(model_id)
                    runs[str(size)] = dict(model_sha256=model_id, **result)
                    del assets
                summary = compare(plan, outputs, temperatures)
                summary.update(experiment=experiment, training_sha256=split_hash(sorted(selected)),
                               runs_before_quality_checks=runs, attribution=job["attribution"])
                with (directory/f"{arm}-{architecture}.json").open("x", encoding="utf8") as stream:
                    json.dump(summary, stream, allow_nan=False, indent=2)
    return dict(ready=True, reports=6, directory=str(directory), independent_test="locked")


if __name__ == "__main__":
    print(json.dumps(run(Path(".local/india-crop-size")), allow_nan=False))
