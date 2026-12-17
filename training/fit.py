"""Checkpointed transfer learning. Freeze each encoder, then fit a regularized softmax head."""
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import time

import numpy as np
from PIL import Image

from guardian_ml.metrics import evaluate
from guardian_ml.runtime import preprocess, probabilities, validate_labels, DOMAINS
from .data import audit, split_hash

BACKBONES = ("MobileNetV3Small", "EfficientNetB0", "EfficientNetV2B0")


@dataclass(frozen=True)
class Experiment:
    domain: str
    dataset: str
    license: str
    labels: tuple
    size: int = 160
    seed: int = 2026
    epochs: int = 25
    batch: int = 16
    flip: bool = False

    def __post_init__(self):
        validate_labels(list(self.labels))
        if self.domain not in DOMAINS or not self.license or not self.dataset:
            raise ValueError("Missing provenance")
        if self.batch < 1 or self.epochs < 1 or not 64 <= self.size <= 512:
            raise ValueError("Invalid experiment dimensions")


def dump(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf8")
    tmp.replace(path)


def checkpoint(path, **arrays):
    tmp = path.with_suffix(".partial")
    with tmp.open("wb") as stream:
        np.savez(stream, **arrays)
    tmp.replace(path)


def load(path):
    with np.load(path, allow_pickle=False) as archive:
        return dict(archive)


def encoder(name, cfg):
    from tensorflow import keras
    if name not in BACKBONES:
        raise ValueError("Unsupported backbone")
    keras.backend.clear_session()
    keras.utils.set_random_seed(cfg.seed)
    model = getattr(keras.applications, name)(include_top=False, pooling="avg",
        input_shape=(cfg.size, cfg.size, 3), weights="imagenet")
    model.trainable = False
    return model


def batches(root, rows, cfg):
    for i in range(0, len(rows), cfg.batch):
        arrays = []
        for r in rows[i:i + cfg.batch]:
            with Image.open(root / r["path"]) as image:
                arrays.append(preprocess(image, cfg.size)[0])
        yield np.stack(arrays)


def features(model, root, rows, cfg, folder, split):
    import tensorflow as tf
    infer = tf.function(lambda x: model(x, training=False), autograph=False, reduce_retracing=True)
    chunks = []
    # Bound GPU memory and allow a free runtime to restart partway through extraction.
    for i in range(0, len(rows), 256):
        path = folder / f"{split}-{i}.npz"
        group = rows[i:i+256]
        if not path.exists():
            start = time.perf_counter()
            parts, targets = [], []
            for x in batches(root, group, cfg):
                parts.append(infer(x).numpy())
            targets = [cfg.labels.index(r["label"]) for r in group]
            if cfg.flip and split == "train":
                for x in batches(root, group, cfg):
                    parts.append(infer(np.ascontiguousarray(x[:, :, ::-1])).numpy())
                targets = targets * 2
            checkpoint(path, x=np.concatenate(parts), y=np.array(targets), seconds=time.perf_counter()-start)
            print(model.name, split, i + len(group), "/", len(rows), flush=True)
        chunks.append(load(path))
    return (np.concatenate([c["x"] for c in chunks]), np.concatenate([c["y"] for c in chunks]),
            sum(float(c["seconds"]) for c in chunks))


def fit_head(train, valid, cfg, folder, until=None):
    """Atomic epoch snapshots include optimizer moments, schedule, best model and patience."""
    x, y = train[:2]
    vx, vy = valid[:2]
    n = len(cfg.labels)
    counts = np.bincount(y, minlength=n)
    if not np.all(counts):
        raise ValueError("Missing training class")
    weights = (len(y) / (n * counts)).astype("float32")
    mean, sigma = x.mean(0), np.maximum(x.std(0), .05)
    def design(a):
        return np.column_stack([(a - mean) / sigma, np.ones(len(a), "float32")])
    x, vx = design(x), design(vx)
    filename = folder / "head.npz"
    w = np.zeros((x.shape[1], n), "float32")
    state = dict(w=w, m=w.copy(), v=w.copy(), best=w.copy(), epoch=0, step=0,
                 best_epoch=0, score=-1., stale=0, lr=.001, history=np.empty((0, 4)))
    if filename.exists():
        state.update(load(filename))
        for k in ("epoch", "best_epoch", "step", "stale", "score", "lr"):
            state[k] = state[k].item()
    while state["epoch"] < (until or cfg.epochs) and state["stale"] < 6:
        epoch = state["epoch"]
        order = np.random.default_rng(cfg.seed + epoch).permutation(len(x))
        w, m, v = state["w"], state["m"], state["v"]
        for j in range(0, len(x), 64):
            ids = order[j:j+64]
            p = probabilities(x[ids] @ w, 1.)
            p[np.arange(len(ids)), y[ids]] -= 1
            grad = x[ids].T @ (p * weights[y[ids], None]) / len(ids)
            grad[:-1] += .0001 * w[:-1]
            state["step"] += 1
            k = state["step"]
            m[:] = .9 * m + .1 * grad
            v[:] = .999 * v + .001 * grad * grad
            w -= state["lr"] * (m / (1 - .9**k)) / (np.sqrt(v / (1 - .999**k)) + 1e-7)
        result = evaluate(vx @ w, vy, cfg.labels, 1., .75, .15)["raw"]
        score = result["macro_f1"]
        state["history"] = np.vstack([state["history"], [epoch + 1, state["lr"], score, result["accuracy"]]])
        state["epoch"] += 1
        if score > state["score"] + 1e-6:
            state.update(best=w.copy(), best_epoch=epoch + 1, score=score, stale=0)
        else:
            state["stale"] += 1
            if state["stale"] % 2 == 0:
                state["lr"] *= .5
        checkpoint(filename, **state)
    # Fold standardization into the Dense weights. Reproduce the same logits at export.
    best = state["best"]
    kernel = best[:-1] / sigma[:, None]
    bias = best[-1] - mean @ kernel
    return kernel, bias, state


def experiment_dir(out, cfg, rows):
    import tensorflow as tf
    from PIL import __version__ as pillow
    audit(rows, cfg.labels)
    spec = dict(config=asdict(cfg), split_sha256=split_hash(rows), tensorflow=tf.__version__,
                keras=tf.keras.__version__, numpy=np.__version__, pillow=pillow,
                code=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    run_id = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:20]
    directory = Path(out) / run_id
    directory.mkdir(exist_ok=True, parents=True)
    dump(directory / "experiment.json", spec)
    dump(directory / "splits.json", rows)
    return directory


def compare(root, rows, cfg, directory, names=BACKBONES):
    results = {}
    for name in names:
        folder = directory / name
        folder.mkdir(exist_ok=True)
        result = folder / "validation.json"
        if not result.exists():
            model = encoder(name, cfg)
            train, valid = [features(model, root, [r for r in rows if r["split"] == s], cfg, folder, s)
                            for s in ("train", "validation")]
            kernel, bias, state = fit_head(train, valid, cfg, folder)
            checkpoint(folder / "dense.npz", kernel=kernel, bias=bias)
            report = evaluate(valid[0] @ kernel + bias, valid[1], cfg.labels, 1., .75, .15)
            dump(result, dict(macro_f1=report["raw"]["macro_f1"], raw=report["raw"],
                parameters=model.count_params() + kernel.size + bias.size, epoch=state["best_epoch"],
                history=state["history"].tolist(), extraction_seconds=train[2]+valid[2]))
            del model, train, valid
        results[name] = json.loads(result.read_text())
        print(name, results[name]["macro_f1"], flush=True)
    # Predeclared tie-breaker. Within one validation F1 point, prefer fewer parameters.
    top = max(r["macro_f1"] for r in results.values())
    winner = min((k for k, v in results.items() if v["macro_f1"] >= top - .01),
                 key=lambda k: results[k]["parameters"])
    dump(directory / "comparison.json", dict(winner=winner, validation=results))
    return winner


def compact(rows, train=64, validation=20, calibration=20, test=32):
    """Small local pilot. One photo per group, equal caps. Never mix with full-run metrics."""
    subset = []
    for split, limit in dict(train=train, validation=validation, calibration=calibration, test=test).items():
        for label in sorted({r["label"] for r in rows}):
            groups = {r["cluster"]: r for r in rows if r["split"] == split and r["label"] == label}
            subset.extend(groups[k] for k in sorted(groups)[:limit])
    return sorted(subset, key=lambda r: r["path"])


def crop_config(info, **kwargs):
    return Experiment("crop", "PlantVillage@" + info["revision"], "CC BY-SA 3.0 (publisher card)",
                      tuple(info["labels"]), flip=True, **kwargs)
