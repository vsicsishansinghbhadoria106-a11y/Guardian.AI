"""Fixed input/output contract shared by training, evaluation and local inference."""
from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import re
from types import MappingProxyType

import numpy as np
from PIL import Image, ImageOps, ImageStat

UNKNOWN = "__unknown__"
DOMAINS = ("oral", "skin", "crop", "reptile")
# Only a reviewed code change may pin (version, manifest SHA-256) for a domain.
# A downloaded model, local environment variable or self-asserted status cannot do so.
RELEASES = MappingProxyType(dict.fromkeys(DOMAINS))
MAX_MODEL = 80 * 1024 * 1024


class InvalidBundle(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise InvalidBundle(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate_labels(labels):
    require(isinstance(labels, list) and 3 <= len(labels) <= 4096, "label count")
    require(all(type(x) is str and x.isprintable() and x.strip() == x and 0 < len(x) <= 128
                for x in labels), "invalid label")
    require(len(set(x.casefold() for x in labels)) == len(labels), "duplicate label")
    require(labels[-1] == UNKNOWN, "last output must be a trained reject class")
    return tuple(labels)


def image_contract(size):
    require(type(size) is int and 64 <= size <= 512, "image size")
    return {"shape": [1, size, size, 3], "dtype": "float32", "layout": "NHWC",
            "color": "RGB", "range": [0, 255], "resize": "bilinear-stretch",
            "orientation": "exif", "normalization": "embedded"}


def preprocess(photo, size):
    image_contract(size)
    require(0 < photo.width * photo.height <= 16_000_000 and not getattr(photo, "is_animated", False),
            "unsupported image")
    rgb = ImageOps.exif_transpose(photo).convert("RGB")
    return np.asarray(rgb.resize((size, size), Image.Resampling.BILINEAR), dtype=np.float32)[None]


def probabilities(logits, temperature):
    values = np.asarray(logits, dtype=np.float64)
    require(values.ndim == 2 and values.shape[1] >= 3 and np.isfinite(values).all(), "invalid logits")
    require(type(temperature) in (float, int) and 0.05 <= temperature <= 20, "temperature")
    scaled = (values - values.max(axis=1, keepdims=True)) / temperature
    exp = np.exp(scaled)
    return exp / exp.sum(axis=1, keepdims=True)


@dataclass(frozen=True)
class Decision:
    status: str
    label: str | None = None


def decide(row, labels, threshold, margin):
    require(row.shape == (len(labels),) and np.isfinite(row).all()
            and (row >= 0).all() and np.isclose(row.sum(), 1), "invalid probabilities")
    best, second = np.argsort(-row)[:2]
    if best == len(labels) - 1:
        return Decision("unsupported")
    if row[best] < threshold or row[best] - row[second] < margin or np.isclose(row[best], row[second]):
        return Decision("uncertain")
    return Decision("accepted", labels[best])


def validate_manifest(meta, labels, domain):
    require(isinstance(meta, dict) and domain in DOMAINS and meta.get("domain") == domain, "domain")
    require(meta.get("schema") == 1 and meta.get("status") in ("candidate", "validated"), "status")
    require(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", str(meta.get("version"))) is not None, "version")
    require(meta.get("input") == image_contract(meta.get("size")), "preprocessing")
    require(meta.get("output") == {"shape": [1, len(labels)], "dtype": "float32", "kind": "logits"},
            "output contract")
    for key in ("architecture", "dataset", "license", "intended_use"):
        require(isinstance(meta.get(key), str) and meta[key].strip(), key)
    for key in ("model_sha256", "labels_sha256", "split_sha256"):
        require(re.fullmatch("[0-9a-f]{64}", str(meta.get(key))) is not None, key)
    for key, low, high in (("temperature", .05, 20), ("threshold", .01, 1), ("margin", .001, 1)):
        v = meta.get(key)
        require(type(v) in (int, float) and math.isfinite(v) and low <= v <= high, key)


def read_bounded(path, limit):
    require(path.is_file() and not path.is_symlink() and 0 < path.stat().st_size <= limit, "asset size")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    require(0 < len(data) <= limit, "invalid asset")
    return data


def load_assets(folder, domain, release):
    """Read exactly the bytes that will be passed to ORT. Never deserialize legacy HDF5."""
    folder = Path(folder)
    raw = read_bounded(folder / "manifest.json", 65536)
    require(release and digest(raw) == release[1], "untrusted manifest")
    meta = json.loads(raw)
    raw_labels = read_bounded(folder / "labels.json", 524288)
    labels = validate_labels(json.loads(raw_labels))
    validate_manifest(meta, labels, domain)
    require(meta["status"] == "validated" and meta["version"] == release[0], "unreleased")
    require(digest(raw_labels) == meta["labels_sha256"], "label mapping changed")
    evidence = read_bounded(folder / "evaluation.json", 8 * 1024 * 1024)
    require(digest(evidence) == meta.get("evaluation_sha256"), "evaluation changed")
    report = json.loads(evidence)
    require(report.get("model_sha256") == meta["model_sha256"]
            and report.get("split_sha256") == meta["split_sha256"]
            and report.get("independent_review") == "passed"
            and report.get("unknown_review") == "passed", "missing validation")
    model = read_bounded(folder / "model.onnx", MAX_MODEL)
    require(digest(model) == meta["model_sha256"], "model changed")
    return meta, labels, model


def cpu_session(model, meta, threads=1):
    """Only pass reviewed bytes or a locally generated research export."""
    import onnxruntime as ort
    require(threads in (1, 2), "thread budget")
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = threads
    opts.inter_op_num_threads = 1
    opts.add_session_config_entry("session.intra_op.allow_spinning", "0")
    opts.enable_cpu_mem_arena = False
    session = ort.InferenceSession(model, sess_options=opts, providers=["CPUExecutionProvider"])
    for ports, key in ((session.get_inputs(), "input"), (session.get_outputs(), "output")):
        require(len(ports) == 1 and ports[0].type == "tensor(float)"
                and ports[0].shape == meta[key]["shape"], "unexpected " + key)
    return session


def run_logits(session, tensor, meta):
    require(list(tensor.shape) == meta["input"]["shape"] and tensor.dtype == np.float32
            and np.isfinite(tensor).all() and tensor.min() >= 0 and tensor.max() <= 255, "bad input")
    result, = session.run(None, {session.get_inputs()[0].name: tensor})
    require(list(result.shape) == meta["output"]["shape"] and result.dtype == np.float32
            and np.isfinite(result).all(), "bad output")
    return result


@lru_cache(maxsize=1)
def _active(folder, domain, release):
    meta, labels, model = load_assets(folder, domain, release)
    return meta, labels, cpu_session(model, meta)


def classify(domain, image, root=Path(__file__).resolve().parents[1] / "models"):
    release = RELEASES.get(domain)
    if not release:
        return Decision("unavailable")
    try:
        meta, labels, session = _active(Path(root) / domain / release[0], domain, release)
        if min(image.size) < meta["size"]:
            return Decision("retake")
        x = preprocess(image, meta["size"])
        stats = ImageStat.Stat(Image.fromarray(x[0].astype("uint8")).convert("L"))
        if not 45 <= stats.mean[0] <= 220 or stats.stddev[0] < 12:
            return Decision("retake")
        row = probabilities(run_logits(session, x, meta), meta["temperature"])[0]
        return decide(row, labels, meta["threshold"], meta["margin"])
    except Exception:
        # File, decoder, dependency and native runtime failures expose no data or guesses.
        return Decision("unavailable")
