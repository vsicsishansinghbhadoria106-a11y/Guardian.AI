"""Observer-separated Indian reptiles. Public records only. No safety inference."""
from collections import Counter
import json
from pathlib import Path
import re
import time
from urllib.request import urlopen

from guardian_ml.runtime import UNKNOWN, digest
from .data import audit, components, fingerprint, split_hash
from .export import export
from .fit import compare, dump, Experiment, experiment_dir
from .wildlife import ALLOWED, SOURCE, download, eligible

KNOWN = ("Lycodon aulicus", "Bungarus caeruleus", "Ptyas mucosa", "Naja naja",
         "Varanus bengalensis", "Chamaeleo zeylanicus")
BACKGROUND = "Fowlea piscator"
UNSEEN = ("Amphiesma stolatum", "Hemidactylus flaviviridis")
LABELS = (*KNOWN, UNKNOWN)


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def fetch_record(key, taxon):
    if not re.fullmatch(r"[0-9]+", key):
        raise ValueError("Invalid GBIF occurrence")
    for attempt in range(3):
        time.sleep(1.1 * 2**attempt)
        try:
            with urlopen("https://api.gbif.org/v1/occurrence/"+key, timeout=50) as response:
                occurrence = json.load(response)
            break
        except OSError:
            if attempt == 2:
                raise RuntimeError("Public GBIF record unavailable") from None
    row = eligible(occurrence, taxon)
    if (not row or row["gbif"] != key or occurrence.get("datasetKey") != SOURCE
            or occurrence.get("basisOfRecord") != "HUMAN_OBSERVATION"
            or occurrence.get("occurrenceStatus") not in {"PRESENT", "DETECTED"}):
        raise ValueError("Occurrence, species or media rights changed")
    return row


def check_cohort(records, observers):
    if len(records) != 128 or len({r["gbif"] for r in records}) != 128:
        raise ValueError("Incomplete snapshot")
    for key in ("group", "author", "sha"):
        values = {r[key].strip().casefold() for r in records}
        if len(values) != len(records) or "" in values:
            raise ValueError("Repeated observer, creator or photo")
    if (any(r["license"] not in ALLOWED for r in records)
            or split_hash([r["group"] for r in records]) != observers):
        raise ValueError("Changed media rights or observer assignment")
    for name in (*KNOWN, BACKGROUND, *UNSEEN):
        required = (dict(test=8) if name in UNSEEN else
                    dict(train=12, validation=2, calibration=2) if name == BACKGROUND else
                    dict(train=9, validation=2, calibration=2, test=3))
        if Counter(r["role"] for r in records if r["taxon"] == name) != required:
            raise ValueError("Invalid species partition")


def acquire(root):
    root.mkdir(exist_ok=True, parents=True)
    spec = read(Path(__file__).with_name("india_snapshot.json"))
    credits, rows = [], []
    for key, expected, taxon, role in spec["photos"]:
        item = fetch_record(key, taxon)
        path = root/(key+".jpg")
        raw = path.read_bytes() if path.exists() else download(item)
        if not 1000 <= len(raw) <= 2_000_000 or digest(raw) != expected:
            raise ValueError("Changed or missing public image")
        if not path.exists():
            path.write_bytes(raw)
        pixels, dhash = fingerprint(path)
        credits.append(dict(item, sha=expected, role=role, derivative="medium.jpg"))
        rows.append(dict(path=path.name, pixels=pixels, dhash=dhash, group=item["group"],
                         label=taxon if taxon in KNOWN else UNKNOWN, split=role, species=taxon))
        if len(rows) % 16 == 0:
            print("Verified public media", len(rows), "/ 128", flush=True)
    check_cohort(credits, spec["observers"])
    audit(rows, LABELS)
    if len(components(rows)) != len(rows):
        raise ValueError("Duplicate or related species photos")
    dump(root/"attribution.json", credits)
    return rows


def pair_report(test):
    answer = {}
    for policy in ("raw", "after_rejection"):
        matrix = test[policy]["confusion"]
        answer[policy] = {KNOWN[i]: dict(total=sum(matrix[i]), correct=matrix[i][i],
                                         mistaken_for_other=matrix[i][1-i],
                                         other_or_rejected=matrix[i][-1]) for i in (0,1)}
    return answer


def run(root, save):
    rows = acquire(root)
    cfg = Experiment("reptile", "GBIF "+SOURCE+" India 128, observer separated",
                     "CC BY 4.0 or CC0 per image", LABELS, batch=8, flip=True)
    folder = experiment_dir(save, cfg, rows)
    dump(folder/"attribution.json", read(root/"attribution.json"))
    name = compare(root, rows, cfg, folder, names=("MobileNetV3Small",))
    target = folder/"fp32"
    if not (target/"manifest.json").exists():
        export(root, rows, cfg, folder, name, int8=False)
    meta = read(target/"manifest.json")
    for file, key in (("model.onnx","model"), ("labels.json","labels"), ("evaluation.json","evaluation")):
        if digest((target/file).read_bytes()) != meta[key+"_sha256"]:
            raise ValueError("Changed export")
    if (meta["split_sha256"] != split_hash(rows) or read(target/"labels.json") != list(LABELS)
            or meta["architecture"] != name or meta["status"] != "candidate"):
        raise ValueError("Mismatched research bundle")
    test = read(target/"evaluation.json")["locked_test"]
    dump(folder/"stress.json", dict(pair=pair_report(test), unseen_species=list(UNSEEN),
                                    accepted_unseen=sum(test["after_rejection"]["confusion"][-1][:-1]),
                                    unseen_count=sum(test["after_rejection"]["confusion"][-1])))
    return folder


if __name__ == "__main__":
    print(run(Path("data/reptiles-india"), Path(".local/india-research")))
