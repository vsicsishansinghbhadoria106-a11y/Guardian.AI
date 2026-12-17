"""Optional progressive fine tuning. Keep all normalization statistics frozen."""
from pathlib import Path

import numpy as np
from guardian_ml.metrics import evaluate
from guardian_ml.runtime import digest
from .cohorts import LABELS, DOMAINS, read
from .field_fit import CONFIG, image
from .fit import dump, encoder, load


def targets(rows, key, labels):
    y = np.asarray([labels.index(r[key]) for r in rows], dtype=np.int32)
    counts = np.bincount(y, minlength=len(labels))
    if not np.all(counts):
        raise ValueError("Insufficient training coverage")
    return y, (len(y)/(len(labels)*counts[y])).astype("float32")


def setup(name, folder):
    from tensorflow import keras
    base = encoder(name, CONFIG)
    x = keras.Input((CONFIG.size, CONFIG.size, 3), name="rgb")
    v = base(x, training=False)
    outputs = []
    for kind, head, classes in [("mixed", "task", LABELS), ("domain", "gate", DOMAINS)]:
        params = load(folder/kind/"weights.npz")
        layer = keras.layers.Dense(len(classes), name=head)
        outputs.append(layer(v))
        layer.set_weights([params["kernel"], params["bias"]])
    return keras.Model(x, outputs)


def configure(model, depth, rate):
    from tensorflow import keras
    base = next(l for l in model.layers if isinstance(l, keras.Model))
    base.trainable = True
    for i, layer in enumerate(base.layers):
        layer.trainable = i >= len(base.layers)-depth and not isinstance(layer, keras.layers.BatchNormalization)
    losses = [keras.losses.SparseCategoricalCrossentropy(from_logits=True) for _ in range(2)]
    model.compile(optimizer=keras.optimizers.Adam(rate, clipnorm=1.), loss=losses, loss_weights=[1., .4])


def validate(model, rows):
    if not rows or any(r["split"] != "validation" for r in rows):
        raise ValueError("Validation only")
    logits = []
    for j in range(0, len(rows), CONFIG.batch):
        batch = np.stack([image(r, CONFIG.size) for r in rows[j:j+CONFIG.batch]])
        logits.append(model(batch, training=False)[0].numpy())
    actual = [LABELS.index(r["label"]) for r in rows]
    return evaluate(np.concatenate(logits), actual, LABELS, 1., .75, .15)["raw"]["macro_f1"]


def tune(manifest, folder, until=6):
    from tensorflow import keras
    meta = read(folder/"configuration.json")
    if manifest.name != meta["manifest"]:
        raise ValueError("Different experiment")
    train, valid = [read(manifest/f"{role}.json") for role in ("train", "validation")]
    if not train or any(r["split"] != "train" for r in train):
        raise ValueError("Training only")
    y, w = targets(train, "label", LABELS)
    d, v = targets(train, "domain", DOMAINS)
    path = folder / ("progressive-"+digest(Path(__file__).read_bytes())[:12])
    path.mkdir(exist_ok=True)
    state_file = path/"history.json"
    history = read(state_file) if state_file.exists() else []
    if history and history[-1]["stop"]:
        return history
    keras.utils.set_random_seed(CONFIG.seed)
    if history:
        model = keras.models.load_model(path/history[-1]["file"])
    else:
        model = setup(meta["backbone"], folder)
    for epoch in range(len(history), min(until, 6)):
        # Recompile only after deliberately unfreezing another group of layers.
        if epoch in (0, 3):
            configure(model, 12 if epoch == 0 else 32, 3e-5 if epoch == 0 else 8e-6)
        keras.utils.set_random_seed(CONFIG.seed + epoch)
        order = np.random.default_rng(CONFIG.seed+epoch).permutation(len(train))
        model.reset_metrics()
        for start in range(0, len(train), CONFIG.batch):
            ids = order[start:start+CONFIG.batch]
            batch = np.stack([image(train[i], CONFIG.size, epoch+1) for i in ids])
            result = model.train_on_batch(batch, [y[ids], d[ids]], sample_weight=[w[ids], v[ids]], return_dict=True)
        score = validate(model, valid)
        previous = [e["score"] for e in history]
        stale = len(previous)-int(np.argmax(previous)) if previous and score <= max(previous) else 0
        name = f"epoch-{epoch+1}.keras"
        entry = dict(epoch=epoch+1, score=score, loss=float(result["loss"]), file=name,
                     lr=float(model.optimizer.learning_rate.numpy()), stop=stale>=3 or epoch==5)
        if not np.isfinite(entry["loss"]):
            raise ValueError("Nonfinite loss")
        model.save(path/"writing.keras")
        (path/"writing.keras").replace(path/name)
        history.append(entry)
        dump(state_file, history)
        print(entry, flush=True)
        if entry["stop"]:
            break
    return history


def select(runs):
    """No test scores. Prefer the smaller frozen solution within one macro-F1 point."""
    if len({read(folder/"configuration.json")["manifest"] for folder in runs}) != 1:
        raise ValueError("Incomparable splits")
    entries = []
    for folder in runs:
        results = read(folder/"validation.json")
        size = results["encoder_parameters"]
        entries.append((results["heads"]["mixed"]["macro_f1"], size, folder, None))
        path = folder / ("progressive-"+digest(Path(__file__).read_bytes())[:12])
        if (path/"history.json").exists():
            history = read(path/"history.json")
            if not history[-1]["stop"]:
                raise ValueError("Resume the interrupted run first")
            best = max(history, key=lambda item:item["score"])
            entries.append((best["score"], size, folder, path/best["file"]))
    best = max(entry[0] for entry in entries)
    return min([entry for entry in entries if entry[0]>=best-.01],
               key=lambda row:(row[1], row[3] is not None, -row[0]))
