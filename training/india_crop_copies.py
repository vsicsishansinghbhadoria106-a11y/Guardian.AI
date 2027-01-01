"""Count candidate copies in two pinned Indian catalogues, without model calls.

Sikkim tomato, Chettri et al., 10.17632/4wz7zbk635.3, and KhetLeaf publisher
training split, Chaudhari & Jani, 10.5281/zenodo.22937994. Both CC BY 4.0.
"""
from collections import Counter
from io import BytesIO
import json
from zipfile import ZipFile

from . import india_khetleaf as kh
from .cohorts import variants
from .data import components, fingerprint
from .india_mendeley import CACHE, RELEASES, verify_local
from .india_tomato_qc import _sikkim


def _training(archive):
    training, _ = kh.assignments(archive, kh._metadata(archive))
    for key, folder in training.items():
        yield folder, archive.read(key)


def _count(rows):
    families = []
    for cluster in components(rows):
        originals = {r["group"]: r for r in cluster}
        if len(originals) > 1:
            families.append(list(originals.values()))
    by_source = Counter()
    for family in families:
        by_source.update({r["source"] for r in family})
    return dict(families=len(families), files=sum(map(len, families)),
                families_by_source=dict(by_source),
                multi_folder=sum(len({r["folder"] for r in f}) > 1 for f in families),
                cross_source=sum(len({r["source"] for r in f}) > 1 for f in families))


def compare(catalogues):
    direct, expanded, counts = [], [], Counter()
    for source, images in catalogues.items():
        for folder, raw in images:
            # Index every entry, including exact copies. Never count views as extra files.
            pixels, dh = fingerprint(BytesIO(raw))
            row = dict(group=len(direct), pixels=pixels, dhash=dh, source=source, folder=folder)
            counts[source] += 1
            direct.append(row)
            expanded.extend(dict(row, dhash=h) for h in variants(BytesIO(raw)) | {dh})
    return dict(files=dict(counts), direct=_count(direct), orientations=_count(expanded),
                training_authorized=False, verified_plant_groups=0)


def audit():
    spec = RELEASES["sikkim"]
    tomato = CACHE / f"sikkim-v{spec.version}" / spec.name
    verify_local(tomato, spec)
    path = kh.ROOT / kh.SPEC[1]
    if path.is_symlink() or kh.verify(path, kh.SPEC) != kh.ARCHIVE_SHA:
        raise ValueError("Unexpected KhetLeaf archive")
    with ZipFile(path, allowZip64=True) as archive:
        return compare({"sikkim": _sikkim(tomato), "khetleaf_train": _training(archive)})


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True))
