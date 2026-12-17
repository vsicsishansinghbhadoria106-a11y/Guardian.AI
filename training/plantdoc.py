"""Small independent source-shift stress probe, never training data or release evidence."""
import hashlib
import json
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

from .data import components, fingerprint
from guardian_ml.runtime import UNKNOWN

REPO = "pratikkayal/PlantDoc-Dataset"
REV = "5467f6012d78d1c446145d5f582da6096f852ae8"
MAPPING = {"Tomato Early blight leaf": "early_blight", "Tomato leaf late blight": "late_blight",
           "Tomato leaf": "healthy", "Tomato leaf mosaic virus": UNKNOWN}


def probe(root, reference):
    """Deterministic hash sample. 'Tomato leaf' is a provisional healthy proxy only."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    tree = root / "tree.json"
    if not tree.exists():
        url = f"https://api.github.com/repos/{REPO}/git/trees/{REV}?recursive=1"
        with urlopen(url, timeout=40) as f:
            tree.write_bytes(f.read())
    directory = json.loads(tree.read_bytes())
    if directory["sha"] != REV or directory["truncated"]:
        raise ValueError("Unexpected repository revision")
    external = []
    for category, label in MAPPING.items():
        files = [f for f in directory["tree"] if Path(f["path"]).parent.name == category
                 and Path(f["path"]).suffix.lower() in (".jpg", ".jpeg", ".png") and f["size"] < 4_000_000]
        for f in sorted(files, key=lambda f: f["sha"])[:12]:
            name = f["sha"] + ".img"
            dest = root / name
            if not dest.exists():
                url = f"https://raw.githubusercontent.com/{REPO}/{REV}/" + quote(f["path"])
                with urlopen(url, timeout=45) as response:
                    data = response.read(f["size"] + 1)
            else:
                data = dest.read_bytes()
            if hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() != f["sha"]:
                raise ValueError("Unexpected external image bytes")
            if not dest.exists():
                dest.write_bytes(data)
            pixels, dhash = fingerprint(dest)
            external.append(dict(path=name, source=f["path"], group="plantdoc:" + f["sha"], label=label,
                                 pixels=pixels, dhash=dhash, split="external"))
    # Drop overlap with ANY primary image or ambiguous cluster. Count only one view per cluster.
    holdout = [group[0] for group in components(reference + external)
               if all(r["split"] == "external" for r in group) and len(set(r["label"] for r in group)) == 1]
    if {r["label"] for r in holdout} != set(MAPPING.values()):
        raise ValueError("Incomplete external coverage")
    return holdout


if __name__ == "__main__":
    print("Initial external inventory", len(probe("data/plantdoc", [])))
