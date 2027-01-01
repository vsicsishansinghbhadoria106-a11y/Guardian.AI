"""Offline nearest-neighbour comparison for a fixed collection. No remote calls."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

DIMENSIONS = 576


ROOT = Path(__file__).resolve().parent/".local"/"sikkim-examples-v3"
INDEX_SHA256 = "745d0ec10b330e76d07ade1327042cab0647d6509e04caa6734fa392c0df0ef7"
LABELS = {
    "Tomato_Early_blight": "Early blight",
    "Tomato_Late_blight": "Late blight",
    "Tomato_healthy": "Healthy",
    "Tomato_mosaic_virus": "Mosaic virus",
    "Tomato_Target_Spot": "Target spot",
    "Tomato_Septoria_leaf_spot": "Septoria leaf spot",
    "Tomato_Bacterial_spot": "Bacterial spot",
}
CREDIT = ("Sikkim Solanaceae Leaf Image Dataset v3 · Kishor Chettri, Rupert Anand Yumlembam, "
          "Biswaraj Sen and Palash Ghosal · [Mendeley Data](https://doi.org/10.17632/4wz7zbk635.3) · "
          "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). "
          "Previews resized. Visual comparisons computed locally.")


@dataclass(frozen=True)
class Example:
    key: str
    label: str
    neighbor: int
    group: int


def _read(path, limit, expected):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Missing example file")
    with path.open("rb") as stream:
        raw = stream.read(limit+1)
    if len(raw) > limit or sha256(raw).hexdigest() != expected:
        raise ValueError("Changed example file")
    return raw


def catalogue():
    """Only the locally verified replay is eligible. A missing package keeps photo checks available."""
    try:
        if ROOT.is_symlink():
            return ()
        raw = _read(ROOT/"index.json", 65536, INDEX_SHA256)
        rows = json.loads(raw)["examples"]
        if not (ROOT/"features.bin").is_file():
            return ()
        return tuple(Example(r["key"], LABELS[r["folder"]], r["neighbor"], r["group"]) for r in rows)
    except (OSError, ValueError, KeyError, TypeError):
        return ()


def image_bytes(example):
    return _read(ROOT/(example.key+".jpg"), 3_000_000, example.key)


def match(examples, data):
    """File identity determines eligibility only. Never use a filename as a label."""
    digest = sha256(data).hexdigest()
    return next((i for i, ex in enumerate(examples) if ex.key == digest), None)


def nearest(vectors, groups, query=None):
    """Cosine nearest other photograph. No labels or filenames in the search."""
    x = np.asarray(vectors, dtype=np.float64)
    if x.ndim != 2 or x.shape[0] != len(groups) or not np.isfinite(x).all():
        raise ValueError("Invalid example vectors")
    norms = np.linalg.norm(x, axis=1)
    if not np.all(norms > 0):
        raise ValueError("Empty image vector")
    x = x / norms[:, None]
    membership = np.asarray(groups)
    if membership.shape != (len(x),) or len(set(groups)) < 2:
        raise ValueError("No separate photo group")
    if query is not None:
        similarity = np.einsum("ij,j->i", x, x[query])
        similarity[membership == membership[query]] = -np.inf
        return int(similarity.argmax())
    similarity = x @ x.T
    similarity[membership[:,None] == membership[None,:]] = -np.inf
    return similarity.argmax(axis=1).tolist()


def predict(examples, index):
    """Use the query vector only after exact file membership has been checked."""
    path = ROOT/"features.bin"
    size = len(examples)*DIMENSIONS*4
    if path.is_symlink() or not path.is_file() or not 0 <= index < len(examples):
        raise ValueError("Unavailable comparison")
    with path.open("rb") as stream:
        checksum = stream.read(32)
        raw = stream.read(size+1)
    if len(raw) != size or sha256(raw).digest() != checksum:
        raise ValueError("Damaged example features")
    vectors = np.frombuffer(raw, dtype="<f4").reshape(len(examples), DIMENSIONS)
    neighbor = nearest(vectors, [ex.group for ex in examples], query=index)
    if neighbor != examples[index].neighbor:
        raise ValueError("Unverified comparison")
    return examples[neighbor]
