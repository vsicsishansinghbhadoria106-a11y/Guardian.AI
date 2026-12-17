"""Small transfer experiment. Training sees only training and validation partitions."""
from pathlib import Path
import json
import time
from dataclasses import asdict, replace

import numpy as np
from PIL import Image, ImageOps, ImageEnhance

from guardian_ml.runtime import digest, preprocess
from .cohorts import LABELS, DOMAINS, read, audit_roles
from .fit import BACKBONES, Experiment, encoder, fit_head, checkpoint, dump, load
from .data import split_hash

CONFIG = Experiment("crop", "PV compact + SLIF v1 raw + OI validation subset",
                    "CC BY-SA 3.0 (PV card), CC BY 4.0, CC BY 2.0. Private research.",
                    LABELS, size=160, batch=12, epochs=22)


def identity(manifest, out, name, cfg=CONFIG):
    import tensorflow as tf
    import PIL
    if name not in BACKBONES:
        raise ValueError("Unknown backbone")
    # A different source revision, environment or recipe cannot resume a stale head.
    spec = dict(manifest=manifest.name, backbone=name, config=asdict(cfg),
                versions=[tf.__version__, tf.keras.__version__, np.__version__, PIL.__version__],
                implementation={f: digest(Path(__file__).with_name(f).read_bytes()) for f in
                                ("fit.py", "field_fit.py", "cohorts.py")})
    key = digest(json.dumps(spec, sort_keys=True).encode())[:20]
    target = Path(out) / key
    target.mkdir(parents=True, exist_ok=True)
    if not (target / "configuration.json").exists():
        dump(target / "configuration.json", spec)
    return target


def image(row, size, epoch=None):
    path = Path(row["path"])
    if digest(path.read_bytes()) != row["sha256"]:
        raise ValueError("Changed image")
    with Image.open(path) as src:
        if src.width*src.height > 16_000_000 or getattr(src, "is_animated", False):
            raise ValueError("Unsupported photo")
        if epoch is None:
            return preprocess(src, size)[0]
        if row["split"] != "train":
            raise ValueError("Augmentation outside training")
        img = ImageOps.exif_transpose(src).convert("RGB")
    rng = np.random.default_rng(int(row["sha256"][:12], 16) + 2026 + epoch)
    if rng.random() < .5:
        img = ImageOps.mirror(img)
    img = ImageEnhance.Brightness(img).enhance(rng.uniform(.85, 1.15))
    img = ImageEnhance.Contrast(img).enhance(rng.uniform(.9, 1.1))
    # Retain the center, vary framing and edge background, never recolor disease spots.
    pad = int(min(img.size)*rng.uniform(.01, .07))
    fill = tuple(map(int, rng.integers(48, 191, size=3)))
    img = img.rotate(rng.uniform(-9, 9), Image.Resampling.BILINEAR, fillcolor=fill)
    img = ImageOps.expand(img, border=pad, fill=fill)
    return preprocess(img, size)[0]


def extract(base, rows, directory, split, cfg):
    import tensorflow as tf
    if split not in {"train", "validation"} or any(r["split"] != split for r in rows):
        raise ValueError("Wrong extraction role")
    encode = tf.function(lambda x: base(x, training=False), reduce_retracing=True, autograph=False)
    blocks = []
    for start in range(0, len(rows), 96):
        subset = rows[start:start+96]
        dest = directory / f"{split}-{start}.npz"
        if not dest.exists():
            t = time.perf_counter()
            outputs = []
            for epoch in ([None, 0] if split == "train" else [None]):
                for j in range(0, len(subset), cfg.batch):
                    batch = np.stack([image(r, cfg.size, epoch) for r in subset[j:j+cfg.batch]])
                    outputs.append(encode(batch).numpy())
            checkpoint(dest, x=np.concatenate(outputs), seconds=time.perf_counter()-t,
                       group=split_hash(subset))
        saved = load(dest)
        if saved["group"].item() != split_hash(subset) or not np.isfinite(saved["x"]).all():
            raise ValueError("Corrupt or stale feature chunk")
        blocks.append((saved["x"], subset * (2 if split == "train" else 1), float(saved["seconds"])))
        print(split, start+len(subset), "/", len(rows), flush=True)
    return np.concatenate([b[0] for b in blocks]), sum((b[1] for b in blocks), []), sum(b[2] for b in blocks)


def sample(block, kind):
    data, entries, _ = block
    key, labels = ("domain", DOMAINS) if kind == "domain" else ("label", LABELS)
    idx = [i for i, r in enumerate(entries) if kind != "control" or r["source"] == "pv"]
    return data[idx], np.array([labels.index(entries[i][key]) for i in idx])


def fit(manifest, out, name="MobileNetV3Small", cfg=CONFIG):
    train, valid = [read(manifest / (s+".json")) for s in ("train", "validation")]
    audit_roles(train + valid + read(manifest / "calibration.json"))
    folder = identity(manifest, out, name, cfg)
    if (folder / "validation.json").exists():
        print("Reusing completed heads", folder)
        return folder
    base = encoder(name, cfg)
    blocks = (extract(base, train, folder, "train", cfg), extract(base, valid, folder, "validation", cfg))
    result = dict(architecture=name, encoder_parameters=base.count_params(),
                  extraction_seconds=sum(b[2] for b in blocks), heads={})
    for kind in ("control", "mixed", "domain"):
        target = folder / kind
        target.mkdir(exist_ok=True)
        conf = replace(cfg, labels=DOMAINS) if kind == "domain" else cfg
        args = [sample(b, kind) for b in blocks]
        kernel, bias, state = fit_head(*args, conf, target)
        checkpoint(target / "weights.npz", kernel=kernel, bias=bias)
        result["heads"][kind] = dict(best_epoch=state["best_epoch"], macro_f1=state["score"],
                                    history=state["history"].tolist(), training_views=len(args[0][1]))
        print(kind, state["score"], flush=True)
    dump(folder / "validation.json", result)
    return folder


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--out", type=Path, default=Path(".local/field"))
    parser.add_argument("--name", choices=BACKBONES, default=BACKBONES[0])
    print(fit(**vars(parser.parse_args())))
