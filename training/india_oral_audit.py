"""Directory-only audit of historical SMART-OM selections, before image QC."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import PurePosixPath
from zipfile import ZipFile

from .condition_studies import oral_choices, ORAL_LABELS
from .oral_views import INDEX, INDEX_SHA256, SIZE, PATTERN, fetch, select_views
from .plantvillage import Window


def assess(names):
    names = list(names)
    if len(names) != len(set(names)):
        raise ValueError("Repeated archive member")
    chosen = oral_choices(names)
    views = select_views(names)

    def key(name):
        return PATTERN.fullmatch(PurePosixPath(name).name).group(1).upper()

    participants = {key(n) for n in chosen}
    framing = {key(n) for n in views}
    if not participants or len(participants) != len(chosen) or len(framing) != len(views):
        raise ValueError("Invalid participant allocation")
    table = defaultdict(lambda: defaultdict(Counter))
    for name, (role, label) in chosen.items():
        # W has already been examined. Never use it for fitting or the shortcut probe.
        if role == "test":
            continue
        view = PATTERN.fullmatch(PurePosixPath(name).name).group(3)
        table[role][label][view] += 1
    train = table["train"]
    if set(train) != set(ORAL_LABELS) or set(table["validation"]) != set(ORAL_LABELS):
        raise ValueError("Incomplete training or validation categories")
    prior = max(ORAL_LABELS, key=lambda label: sum(train[label].values()))
    good = total = constant = 0
    for label, counts in table["validation"].items():
        for view, n in counts.items():
            best = max(ORAL_LABELS, key=lambda k: train[k][view])
            prediction = best if train[best][view] else prior
            good += n * (prediction == label)
            constant += n * (prior == label)
            total += n
    return dict(condition_codes=len(participants), framing_codes=len(framing),
                shared_codes=len(participants & framing), identical_selections=len(set(chosen) & set(views)),
                validation_count=total, view_only_correct=good, constant_correct=constant,
                development_views=table)


def directory():
    tail = fetch(INDEX, SIZE)
    if sha256(tail).hexdigest() != INDEX_SHA256:
        raise ValueError("Changed SMART-OM directory")
    with ZipFile(Window(tail, INDEX)) as z:
        return assess(z.namelist())


if __name__ == "__main__":
    print(json.dumps(directory(), sort_keys=True))
