"""Fixed Open Images sample. Keep photo credits local, distinct photographers across groups."""
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from pathlib import Path
import re

from .sources import ROOT, sha, cached, fetch
from .fit import dump
from .data import fingerprint

PREFIX = "https://storage.googleapis.com/openimages/"
FILES = {
    "authors.csv": ("2018_04/validation/validation-images-with-rotation.csv", "ed93a0e121fe345effdfc7359b848dbc64a1ff6778c8c73563157cb500b33a17"),
    "human.csv": ("v5/validation-annotations-human-imagelabels.csv", "c2bc8b312ee7ed01ac4c58a62c2432c7f6b83b320874cbb0644e2f51aed3faad"),
    "classes.csv": ("v5/class-descriptions-boxable.csv", "2fa47fb1b87e71c90b9fbee2dc1184eb8c59601bb811ea4424b200653cedff8e"),
    "names.csv": ("2018_04/class-descriptions.csv", "6301d51a91632a2199060d3a0c8cd70904c95863f6867a5a7c4d24a031ee4062"),
}
GROUPS = {
    "devices": {"Laptop", "Computer keyboard", "Computer mouse", "Television", "Mobile phone", "Computer monitor"},
    "household": {"Bed", "Chair", "Table", "Lamp", "Sofa", "Couch", "Refrigerator", "Microwave oven"},
    "landscapes": {"Mountain", "Landscape", "Beach", "Forest"},
    "animals": {"Dog", "Cat", "Horse", "Bird", "Fish", "Elephant"},
    "vehicles": {"Car", "Bus", "Truck", "Train", "Airplane"},
    "buildings": {"Building", "House", "Tower", "Skyscraper"},
    "ornamental": {"Flower", "Rose", "Sunflower"},
}
EXTRA = {"screenshots": {"Screenshot"}, "artificial": {"Illustration", "Cartoon"},
         "other_crops": {"Cucumber", "Pumpkin", "Potato", "Carrot", "Cabbage", "Broccoli"}}
ROLES = ["train"] * 18 + ["validation"] * 4 + ["calibration"] * 4 + ["unrelated"] * 12
DENY = {"Man", "Woman", "Person", "Human face", "Boy", "Girl", "Child", "Human body", "Tomato"}
CC = "https://creativecommons.org/licenses/by/2.0/"


def candidates(folder, extra=False):
    for key, (suffix, checksum) in FILES.items():
        cached(folder / key, PREFIX + suffix, 30_000_000, checksum)
    names = {}
    for key in ("names.csv", "classes.csv"):
        with (folder / key).open(encoding="utf8", newline="") as stream:
            names.update(csv.reader(stream))
    positive = defaultdict(set)
    with (folder / "human.csv").open(encoding="utf8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["Confidence"] == "1":
                positive[row["ImageID"]].add(names.get(row["LabelName"]))
    options = defaultdict(list)
    with (folder / "authors.csv").open(encoding="utf8", newline="") as stream:
        for r in csv.DictReader(stream):
            ident = r["ImageID"]
            if (not re.fullmatch("[0-9a-f]{16}", ident) or r["License"] != CC
                    or not r["AuthorProfileURL"] or not r["Author"] or not r["OriginalLandingURL"]):
                continue
            hits = positive[ident]
            if hits & DENY:
                continue
            for category, accepted in {**GROUPS, **EXTRA}.items():
                if hits & accepted:
                    options[category].append((ident, r))
    seen = set()
    chosen = []
    for category in {**GROUPS, **EXTRA}:
        if category in EXTRA and not extra:
            continue
        roles = ["unrelated"] * 12 if category in EXTRA else ROLES
        count = 0
        for ident, r in sorted(options[category], key=lambda pair: sha(("guardian/"+pair[0]).encode())):
            owner = r["AuthorProfileURL"].rstrip("/").casefold()
            group = sha(owner.encode())
            if group in seen:
                continue
            seen.add(group)
            chosen.append(dict(id=ident, author=r["Author"], attribution=r["OriginalLandingURL"],
                               license=CC, group="oi:"+group, category=category, split=roles[count]))
            count += 1
            if count == len(roles):
                break
        if count != len(roles):
            raise ValueError(f"Insufficient independent {category} photographers ({count})")
    return chosen


def check_inventory(rows):
    expected = "07bd49930b8579766b8786d6e144a2160c1e53b9d03d18bc2a2d3054d20accf2"
    if (sha("".join(r["sha256"] for r in rows).encode()) != expected
            or len(rows) != len(GROUPS)*len(ROLES)
            or len({r["group"] for r in rows}) != len(rows)
            or any(r["license"] != CC or not r["author"] or not r["attribution"] for r in rows)):
        raise ValueError("Open Images sample changed")


def acquire(folder=ROOT/"openimages"):
    folder = Path(folder)
    rows = candidates(folder, extra=True)
    def download(r):
        name = r["id"] + ".jpg"
        path = folder / name
        if not path.exists():
            raw = fetch("https://open-images-dataset.s3.amazonaws.com/validation/"+name, 3_000_000)
            tmp = path.with_suffix(".part")
            tmp.write_bytes(raw)
            tmp.replace(path)
        try:
            fingerprint(path)
        except (OSError, ValueError):
            return dict(r, path=name, excluded="input_limits", sha256=sha(path.read_bytes()))
        return dict(r, path=name, sha256=sha(path.read_bytes()))
    with ThreadPoolExecutor(4) as pool:
        saved = []
        for row in pool.map(download, rows):
            saved.append(row)
            if len(saved) % 25 == 0:
                print("Credited photos", len(saved), flush=True)
    check_inventory(saved[:len(GROUPS)*len(ROLES)])
    if (sha("".join(r["sha256"] for r in saved).encode()) !=
            "2168128e74b12df8f1ba1af60887f4ef342ed858e3a379491d13357fe8128af4"
            or len(set(r["group"] for r in saved)) != 302):
        raise ValueError("Negative set changed")
    dump(folder / "credits.json", saved)
    print(Counter(r["split"] for r in saved), sha("".join(r["sha256"] for r in saved).encode()))
    print("Excluded", Counter(r["category"] for r in saved if r.get("excluded")))
    return [r for r in saved if not r.get("excluded")]


if __name__ == "__main__":
    acquire()
