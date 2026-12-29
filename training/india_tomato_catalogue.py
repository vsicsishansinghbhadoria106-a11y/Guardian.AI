"""Audit public tomato file listings against the historical PlantVillage ZIP index.

No photo downloads, split labels, archive extraction, model scoring or approvals.
"""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
from time import sleep
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zipfile import ZipFile

from .plantvillage import DIRECTORY, INDEX_HASH, Window


@dataclass(frozen=True)
class Listing:
    ref: str
    dataset_id: int
    version: int
    license: str
    size: int
    manifest: str
    prefix_files: int = 0


SOURCES = {
    "tnau-stages": Listing("arjunsudheer326/tomato-plant-stages-dataset", 6645661, 1,
                           "CC BY-NC-SA 4.0", 1681292273,
                           "8561e6f2a25fef9db38a7667785546a1d854c237409971b8e277bc09d42527bb"),
    "dindigul": Listing("arjunchristopher/tomato-greenhouse-environment-growth-and-disease",
                        9566625, 5, "CC BY-SA 4.0", 6211214111,
                        "7fae99e83d6a9d94238ab54d576f7b4c3e3e1eb0e72e4f7a24c640e2057fdd9c", 24000),
}
API = "https://www.kaggle.com/api/v1/datasets/"
INDEX = Path("data/plantvillage/directory")


def reference(path):
    """Only read the original central directory, never open an image or holdout."""
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != INDEX_HASH:
        raise ValueError("Historical archive index mismatch")
    with ZipFile(Window(raw, DIRECTORY)) as catalog:
        return {(PurePosixPath(i.filename).name, i.file_size) for i in catalog.infolist()
                if i.filename.startswith("raw/color/Tomato___") and not i.is_dir()}


def _read(endpoint):
    req = Request(API + endpoint, headers={"Accept": "application/json",
                                          "User-Agent": "GuardianAI-research/1.0 (metadata only)"})
    with urlopen(req, timeout=30) as response:
        if response.status != 200 or response.geturl() != req.full_url:
            raise ValueError("Unexpected catalogue response")
        raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("Oversized catalogue response")
    return json.loads(raw)


def _verify_card(spec, card):
    if (card.get("ref") != spec.ref or card.get("id") != spec.dataset_id
            or card.get("currentVersionNumber") != spec.version
            or card.get("totalBytes") != spec.size or card.get("licenseName") != spec.license
            or card.get("isPrivate") is not False):
        raise ValueError("Recheck dataset identity, licence and version")


def listing(spec, read=_read, pause=sleep):
    _verify_card(spec, read("view/" + spec.ref))
    files, seen = {}, set()
    query = {"pageSize": 200}
    for _ in range(240):
        pause(1.5)
        page = read("list/" + spec.ref + "?" + urlencode(query))
        if (page.get("hasErrorMessage") is not False or page.get("errorMessage")
                or not isinstance(page.get("datasetFiles"), list) or not page["datasetFiles"]):
            raise ValueError("Incomplete catalogue page")
        for item in page["datasetFiles"]:
            name, size = item["name"], item["totalBytes"]
            if (not isinstance(name, str) or not name or name in files
                    or name.startswith("/") or "\\" in name or ".." in name.split("/")
                    or type(size) is not int or size < 0):
                raise ValueError("Duplicate or invalid file entry")
            files[name] = size
        token = page.get("nextPageToken", "")
        if (not isinstance(token, str) or page.get("hasNextPageToken") is not bool(token)
                or token in seen):
            raise ValueError("Broken pagination")
        if not token or (spec.prefix_files and len(files) >= spec.prefix_files):
            break
        seen.add(token)
        query["pageToken"] = token
    else:
        raise ValueError("Catalogue page limit exceeded")
    digest = sha256(json.dumps(sorted(files.items()), separators=(",", ":")).encode()).hexdigest()
    if spec.prefix_files:
        if len(files) != spec.prefix_files or not token or sum(files.values()) >= spec.size:
            raise ValueError("Changed scope for partial catalogue")
    elif token or sum(files.values()) != spec.size:
        raise ValueError("Incomplete catalogue")
    if digest != spec.manifest:
        raise ValueError("Incomplete or changed file manifest")
    return files


def audit(files, historical, prior=None):
    totals, matches, shared = Counter(), Counter(), Counter()
    earlier = {(PurePosixPath(k).name, v) for k, v in (prior or {}).items()}
    for name, size in files.items():
        path = PurePosixPath(name)
        if path.suffix.lower() in {".jpg", ".jpeg", ".png"}:
            totals[path.parent.name] += 1
            if (path.name, size) in historical:
                matches[path.parent.name] += 1
            if (path.name, size) in earlier:
                shared[path.parent.name] += 1
    return dict(files=len(files), listed_images=totals.total(), image_folders=dict(totals),
                plantvillage_name_size=matches.total(), matched_folders=dict(matches),
                prior_name_size=shared.total(), prior_folders=dict(shared),
                verified_originals=0, verified_independent_groups=0, training_authorized=False)


if __name__ == "__main__":
    historical = reference(INDEX)
    stages = None
    for key, source in SOURCES.items():
        try:
            files = listing(source)
            result = audit(files, historical, stages)
            result["partial"] = bool(source.prefix_files)
            print(json.dumps({key: result}, sort_keys=True), flush=True)
            if key == "tnau-stages":
                stages = files
        except (OSError, ValueError, TypeError, KeyError) as error:
            raise SystemExit(f"{key} catalogue check failed ({type(error).__name__}). "
                             "Keep closed until the pinned listing is verified.") from None
