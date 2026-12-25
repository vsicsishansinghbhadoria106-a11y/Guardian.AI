"""Isolated, explicit public benchmark experiments. Never use with user photos or clinical records."""
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import tempfile
import time
from urllib.request import Request, urlopen

from PIL import Image, ImageOps
from guardian_ml.runtime import UNKNOWN
from .data import build_splits
from .fit import Experiment, compare, dump, experiment_dir
from .export import export

PAD_REVISION = "825a9881d898db8ba10ac03eec4823652f07acc5"
PAD_URL = ("https://huggingface.co/datasets/Layered-Labs/PAD-UFES-20/resolve/"
           + PAD_REVISION + "/data/train-00000-of-00008.parquet")
PAD_SHA256 = "64ba5d9af79d232f3420dfb4597549ee12a20ecb04334ecd8f3dfc2f2d9ef66b"
PAD_SIZE = 484380228


def download_shard(path, url=PAD_URL, size=PAD_SIZE, checksum=PAD_SHA256):
    """Read fixed public bytes. Never print signed redirect URLs."""
    fingerprint = hashlib.sha256()
    with path.open("wb") as out:
        while out.tell() < size:
            start = out.tell()
            end = min(start + 16 * 1024**2, size) - 1
            for attempt in range(4):
                try:
                    request = Request(url, headers={"Range": f"bytes={start}-{end}"})
                    with urlopen(request, timeout=90) as f:
                        if f.headers.get("Content-Range") != f"bytes {start}-{end}/{size}":
                            raise ValueError("Unexpected byte range")
                        block = f.read(end - start + 2)
                        if len(block) != end - start + 1:
                            raise OSError("Short response")
                    break
                except OSError:
                    if attempt == 3:
                        raise RuntimeError("Public shard unavailable") from None
                    time.sleep(2 ** attempt)
            fingerprint.update(block)
            out.write(block)
    if fingerprint.hexdigest() != checksum:
        raise ValueError("Changed research shard")


class UnsupportedPhoto(ValueError):
    pass


def write_rgb(root, i, data, size=None):
    """Store only the pixels needed for the pilot under neutral temporary names."""
    path = f"sample-{i:05d}.png"
    with Image.open(io.BytesIO(data)) as image:
        if image.width * image.height > 16_000_000 or getattr(image, "is_animated", False):
            raise UnsupportedPhoto("Invalid source dimensions")
        rgb = ImageOps.exif_transpose(image).convert("RGB")
        if size:
            rgb = rgb.resize((size, size), Image.Resampling.BILINEAR)
        rgb.info.clear()
        rgb.save(root / path)
    return path


def select_pad(root, examples):
    # First image per patient in the pinned shard. A patient crossing source folds is fatal.
    patients = {}
    rows = []
    for row in examples:
        patient, diagnosis, fold = row["patient_id"], row["diagnostic"], row["fold"]
        if (not isinstance(patient, str) or not patient.strip() or fold not in range(5)
                or diagnosis not in {"ACK", "BCC", "SCC", "MEL", "NEV", "SEK"}):
            raise ValueError("Unknown PAD schema or label")
        if patient in patients:
            if patients[patient] != fold:
                raise ValueError("Patient crosses source folds")
            continue
        patients[patient] = fold
        i = len(rows)
        rows.append(dict(path=write_rgb(root, i, row["image"]["bytes"]), group=f"subject-{i}",
                         pool="test" if fold == 0 else "train",
                         label=diagnosis if diagnosis in ("ACK", "BCC") else UNKNOWN))
    return rows


def pad(root):
    """Public, consented Pacheco et al. benchmark with publisher clinical labels only."""
    import pyarrow.parquet as pq
    archive = root / "public.parquet"
    download_shard(archive)
    cfg = Experiment("skin", "PAD-UFES-20 shard 0@" + PAD_REVISION, "CC BY 4.0",
                     ("ACK", "BCC", UNKNOWN), batch=8)
    with pq.ParquetFile(archive) as shard:
        if shard.metadata.num_rows != 288:
            raise ValueError("Wrong public shard")
        batches = shard.iter_batches(batch_size=4, use_threads=False,
                                     columns=["patient_id", "diagnostic", "fold", "image.bytes"])
        items = select_pad(root, (r for batch in batches for r in batch.to_pylist()))
    return cfg, items


def research_run(source):
    """No saved source records, embeddings, weights or individual predictions on normal exit."""
    parent = Path(".local")
    parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        root = Path(tmp)
        cfg, items = source(root)
        rows, exclusions = build_splits(root, items, cfg.labels)
        counts = {s: dict(Counter(r["label"] for r in rows if r["split"] == s))
                  for s in ("train", "validation", "calibration", "test")}
        print(cfg.domain, counts, exclusions, flush=True)
        directory = experiment_dir(root, cfg, rows)
        winner = compare(root, rows, cfg, directory, names=("MobileNetV3Small",))
        evaluation = export(root, rows, cfg, directory, winner, int8=False)["fp32"]
        report = dict(counts=counts, exclusions=exclusions, evaluation=evaluation,
                      comparison=json.loads((directory / "comparison.json").read_text()),
                      experiment=json.loads((directory / "experiment.json").read_text()))
        target = parent / cfg.domain
        target.mkdir(exist_ok=True)
        dump(target / (directory.name + ".json"), report)
        print("Aggregate study", directory.name, flush=True)


if __name__ == "__main__":
    research_run(pad)
