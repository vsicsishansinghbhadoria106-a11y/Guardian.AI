"""Build an offline Sikkim-only example set from CC BY 4.0 originals.

Kishor Chettri, Rupert Anand Yumlembam, Biswaraj Sen and Palash Ghosal,
doi:10.17632/4wz7zbk635.3. No fine-tuning, site inference or production bundle.
"""
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image

from guardian_crop import INDEX_SHA256, LABELS, nearest, DIMENSIONS
from guardian_ml.runtime import preprocess
from .cohorts import variants
from .data import components, fingerprint
from .india_mendeley import CACHE, RELEASES, verify_local
from .india_sikkim_review import _observation
from .india_size_bench import CACHE as WEIGHTS
from .india_tomato_qc import FOLDERS, _sikkim

OUTPUT = Path(".local/sikkim-examples-v3")
ENCODER = "MobileNetV3Small"
SIZE = 224


def extract(records, weights):
    # Read an already verified ImageNet backbone. No task-specific weights.
    import tensorflow as tf
    tf.keras.utils.set_random_seed(2026)
    base = tf.keras.applications.MobileNetV3Small(
        input_shape=(SIZE,SIZE,3), weights=None, include_top=False, pooling="avg")
    base.load_weights(weights)
    base.trainable = False
    features = []
    for offset in range(0, len(records), 8):
        batch = []
        for record in records[offset:offset+8]:
            with Image.open(BytesIO(record["raw"])) as image:
                batch.append(preprocess(image, SIZE)[0])
        features.extend(base(np.stack(batch), training=False).numpy())
    return np.stack(features)


def families(records):
    # Block every known same-camera day and any linked variants. Missing EXIF
    # cannot establish separate plants. Never assert group independence.
    expanded = []
    for i, record in enumerate(records):
        raw = record["raw"]
        obs = _observation("", raw)
        day = (obs["camera"], obs["when"].date()) if obs["camera"] and obs["when"] else i
        pixels, dh = fingerprint(BytesIO(raw))
        for h in variants(BytesIO(raw)) | {dh}:
            expanded.append(dict(group=day, pixels=pixels, dhash=h, index=i))
    groups = [None]*len(records)
    for family in components(expanded):
        tag = min(r["index"] for r in family)
        for row in family:
            groups[row["index"]] = tag
    return groups


def save_once(path, raw):
    if path.is_symlink():
        raise ValueError("Unsafe example destination")
    if path.exists():
        if not path.is_file() or path.stat().st_size != len(raw) or path.read_bytes() != raw:
            raise ValueError("Existing example differs. Preserved without replacement.")
    else:
        with path.open("xb") as stream:
            stream.write(raw)


def acquire_weights():
    """Optional one-time setup. The app itself never downloads anything."""
    from urllib.request import urlopen

    filename, expected = WEIGHTS[ENCODER]
    directory = Path(os.environ.get("KERAS_HOME", ".local/keras"))/"models"
    path = directory/filename
    if path.exists() or path.is_symlink():
        return  # prepare verifies local contents before any loading
    url = "https://storage.googleapis.com/tensorflow/keras-applications/mobilenet_v3/"+filename
    with urlopen(url, timeout=90) as response:
        if response.status != 200 or response.geturl() != url:
            raise ValueError("Unexpected Keras weights source")
        raw = response.read(8_000_001)
        if len(raw) > 8_000_000 or sha256(raw).hexdigest() != expected:
            raise ValueError("Changed Keras weights")
    directory.mkdir(parents=True, exist_ok=True)
    save_once(path, raw)


def prepare():
    spec = RELEASES["sikkim"]
    archive = CACHE/f"sikkim-v{spec.version}"/spec.name
    verify_local(archive, spec)
    filename, expected = WEIGHTS[ENCODER]
    path = Path(os.environ.get("KERAS_HOME", ".local/keras"))/"models"/filename
    if (path.is_symlink() or not path.is_file() or path.stat().st_size > 8_000_000
            or sha256(path.read_bytes()).hexdigest() != expected):
        raise ValueError("Missing or changed MobileNetV3Small ImageNet weights")
    photos = [dict(raw=raw, key=sha256(raw).hexdigest(), folder=folder)
              for folder, raw in _sikkim(archive)]
    photos.sort(key=lambda r:r["key"])
    if len({r["key"] for r in photos}) != len(photos) or Counter(r["folder"] for r in photos) != FOLDERS:
        raise ValueError("Unexpected source photos")
    groups = families(photos)
    with patch("socket.socket.connect", side_effect=RuntimeError("Offline extraction only")):
        vectors = extract(photos, path)
        if vectors.shape != (len(photos), DIMENSIONS):
            raise ValueError("Unexpected MobileNet feature shape")
        neighbors = nearest(vectors, groups)
    matrix = np.zeros((len(FOLDERS), len(FOLDERS)), dtype=int)
    labels = list(FOLDERS)
    index = []
    for i,j in enumerate(neighbors):
        a,b = photos[i], photos[j]
        if i == j or groups[i] == groups[j]:
            raise ValueError("Query leakage")
        matrix[labels.index(a["folder"]), labels.index(b["folder"])] += 1
        index.append(dict(key=a["key"], folder=a["folder"], neighbor=j, group=groups[i]))
    document = dict(archive_sha256=spec.sha256, weights_sha256=expected, examples=index)
    raw = json.dumps(document, sort_keys=True, separators=(",",":")).encode()
    if set(LABELS) != set(FOLDERS) or sha256(raw).hexdigest() != INDEX_SHA256:
        raise ValueError("Different source or comparison results. Review before updating the example index.")
    OUTPUT.mkdir(exist_ok=True, parents=True)
    if OUTPUT.is_symlink() or OUTPUT.resolve().parent != Path(".local").resolve():
        raise ValueError("Unexpected demo folder")
    for record in photos:
        save_once(OUTPUT/(record["key"]+".jpg"), record["raw"])
    features = np.asarray(vectors, dtype="<f4").tobytes()
    save_once(OUTPUT/"features.bin", sha256(features).digest()+features)
    save_once(OUTPUT/"index.json", raw)
    print(json.dumps(dict(index_sha256=sha256(raw).hexdigest(), photos=len(index),
                          groups=len(set(groups)), largest=max(Counter(groups).values()),
                          matches=int(matrix.trace()), labels=labels, confusion=matrix.tolist())))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="Acquire the verified public archive and ImageNet weights")
    if parser.parse_args().fetch:
        from .india_crop_fetch import acquire
        acquire("sikkim")
        acquire_weights()
    prepare()
