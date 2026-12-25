"""Public condition research only. Keep patient images, group IDs and weights temporary."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path, PurePosixPath
import tempfile
from zipfile import ZipFile

from guardian_ml.runtime import UNKNOWN
from .clinical_bench import PAD_URL, UnsupportedPhoto, write_rgb, download_shard
from .data import audit, components, fingerprint
from .export import export
from .fit import Experiment, compare, experiment_dir
from .oral_views import INDEX, INDEX_SHA256, SIZE, PATTERN, fetch
from .plantvillage import Window

SHARDS = (
    (484380228, "64ba5d9af79d232f3420dfb4597549ee12a20ecb04334ecd8f3dfc2f2d9ef66b"),
    (422762845, "83378ac9042d8f66c76669fc14a69f7791905d734884dc331f0304c7f95b81bd"),
    (441863329, "4c775c7b527b9ab01b8554db1b2cccd06ba6a10053674fe16c7500521068cff4"),
    (494110807, "38b86df1ea1358f253c21ec81b1536bcbec309f17369829afb1481f5c85f213a"),
    (462099772, "0e042c636cebf75d0b10ff9aa232a12cade5329b472761df45108d961d10ca4c"),
    (419511778, "27dc286633ab9091fad453b7655e8c5b67cd76fbbd34574ed7507f2bf2d2040a"),
    (451769637, "b9cb58ce01ace3487b2b55ee579b352e93c00db9d1faffc62d101826f3675775"),
    (430594144, "f455f8dc96dbf8d95612b6099cb641f63e6ebf1749f06e62e3fcfcd1e4c093b7"),
)
PAD_LABELS = ("ACK", "BCC", "NEV", "SEK", UNKNOWN)
FOLDS = ("test", "validation", "calibration", "train", "train")
ORAL_LABELS = ("variation", "opmd", UNKNOWN)
CATEGORIES = {"01. Normal": UNKNOWN, "02. Variation from normal": "variation", "03. OPMD": "opmd"}


def choose_pad(records):
    seen = {}
    for index, row in records:
        patient, fold, diagnosis = row["patient_id"], row["fold"], row["diagnostic"]
        if (not isinstance(patient, str) or not patient.strip() or type(fold) is not int
                or fold not in range(5) or diagnosis not in (*PAD_LABELS[:-1], "SCC", "MEL")):
            raise ValueError("Invalid PAD metadata")
        if patient in seen:
            if seen[patient] != fold:
                raise ValueError("Patient crosses groups")
            continue
        seen[patient] = fold
        if index:
            label = diagnosis if diagnosis in PAD_LABELS else UNKNOWN
            yield FOLDS[fold], label, row["image"]["bytes"]


def pad_records(root):
    import pyarrow.parquet as pq
    path = root/"shard.parquet"
    for index, (size, sha) in enumerate(SHARDS):
        url = PAD_URL.replace("train-00000-", f"train-{index:05d}-")
        download_shard(path, url, size, sha)
        with pq.ParquetFile(path) as dataset:
            if dataset.metadata.num_rows != (288 if index < 2 else 287):
                raise ValueError("PAD row count changed")
            cols = ["patient_id", "diagnostic", "fold"]
            if index:
                cols.append("image.bytes")
            for batch in dataset.iter_batches(columns=cols, batch_size=4, use_threads=False):
                for row in batch.to_pylist():
                    yield index, row
        print("Verified PAD shard", index + 1, "/ 8", flush=True)


def oral_choices(names):
    """One strict original per code. Exclude cancer, annotations and cross-site IDs."""
    people = defaultdict(list)
    for name in sorted(names):
        parts = PurePosixPath(name).parts
        if (len(parts) < 4 or parts[0] != "SMART-OM" or parts[1] not in CATEGORIES
                or parts[2] != "01. Unannotated"):
            continue
        match = PATTERN.fullmatch(parts[-1])
        if match:
            person, site, _ = match.groups()
            people[person.upper()].append((site, CATEGORIES[parts[1]], name))
    selected = {}
    for choices in people.values():
        if len({r[0] for r in choices}) != 1:
            continue
        # Prefer uncommon image categories. Never copy labels across views.
        site, label, name = min(choices, key=lambda r: (
            ("opmd", "variation", UNKNOWN).index(r[1]), hashlib.sha256(r[2].encode()).digest()))
        selected[name] = (site, label)
    for label in ORAL_LABELS:
        group = sorted((k for k,v in selected.items() if v == ("R", label)),
                       key=lambda k:hashlib.sha256(("2026/"+k).encode()).digest())
        n = max(1, round(.15*len(group)))
        for i, name in enumerate(group):
            selected[name] = ("validation" if i < n else "calibration" if i < 2*n else "train", label)
    return {k:("test" if site == "W" else site, label) for k,(site,label) in selected.items()}


def oral_records(root):
    tail = fetch(INDEX, SIZE)
    if hashlib.sha256(tail).hexdigest() != INDEX_SHA256:
        raise ValueError("Changed SMART-OM directory")
    with ZipFile(Window(tail, INDEX)) as z:
        choices = oral_choices(z.namelist())
        infos = sorted([z.getinfo(n) for n in choices], key=lambda i:i.header_offset)
    if any(i.file_size > 8_000_000 or i.compress_size > 8_000_000 for i in infos):
        raise ValueError("Unexpected original size")
    path = root/"source.zip"
    chunk = 16*1024**2
    with path.open("wb") as f:
        for start in range(0, INDEX, chunk):
            end = min(start+chunk, INDEX)
            if any(i.header_offset < end and i.header_offset+i.compress_size+4096 > start for i in infos):
                f.seek(start)
                f.write(fetch(start, end))
        f.seek(INDEX)
        f.write(tail)
    with ZipFile(path) as z:
        for i in infos:
            yield *choices[i.filename], z.read(i.filename)


def study_items(root, records, labels):
    rows = []
    dropped = Counter()
    for i,(split,label,raw) in enumerate(records):
        if split not in FOLDS or label not in labels:
            raise ValueError("Invalid clinical role")
        try:
            name = write_rgb(root, i, raw, size=160)
        except UnsupportedPhoto:
            dropped["invalid_dimensions"] += 1
            continue
        pixels, dhash = fingerprint(root/name)
        rows.append(dict(path=name, split=split, label=label, group=f"participant-{i}",
                         pixels=pixels, dhash=dhash))
    clean = []
    for family in components(rows):
        if len(family) != 1:
            dropped["similar_photos"] += len(family)
        else:
            clean.extend(family)
    audit(clean, labels)
    return clean, dict(dropped)


def run(domain):
    if domain not in ("oral", "skin"):
        raise ValueError("Unknown study")
    oral = domain == "oral"
    cfg = Experiment(domain, "SMART-OM v1 original image labels" if oral else "PAD-UFES-20 eight shards",
                     "CC BY 4.0", ORAL_LABELS if oral else PAD_LABELS, batch=8)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        records = oral_records(root) if oral else choose_pad(pad_records(root))
        rows, excluded = study_items(root, records, cfg.labels)
        counts = {split:dict(Counter(r["label"] for r in rows if r["split"] == split))
                  for split in dict.fromkeys(FOLDS)}
        print("Counts after exclusions", counts, excluded, flush=True)
        directory = experiment_dir(root, cfg, rows)
        winner = compare(root, rows, cfg, directory, names=("MobileNetV3Small",))
        result = export(root, rows, cfg, directory, winner, int8=False)["fp32"]
        comparison = json.loads((directory/"comparison.json").read_text())
        return dict(comparison=comparison, evaluation=result, counts=counts, exclusions=excluded)
