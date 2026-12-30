"""Public metadata and private byte verification for two Indian crop releases.

K. Chettri et al., doi:10.17632/4wz7zbk635.3 and S. Khan et al.,
doi:10.17632/rv3kxfv47y.1, Mendeley Data, CC BY 4.0. No file download,
archive extraction, independent outcomes or classification.
"""
from dataclasses import dataclass, replace
from hashlib import file_digest
import json
from pathlib import Path
import time
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class Release:
    key: str
    version: int
    name: str
    file_id: str
    size: int
    sha256: str
    description: tuple
    folders: tuple = ()

    @property
    def doi(self):
        return f"10.17632/{self.key}.{self.version}"


RELEASES = {
    "sikkim": Release("4wz7zbk635", 3, "Sikkim Solanaceae Leaf Image Dataset.zip",
                      "23a902c9-9fea-4113-97db-8fee07632abd", 170561971,
                      "5288c8f9d4628049ae1f827c961dc3df97167de294cec020cbce0bc19b2574dc",
                      ("Sikkim, India", "field-acquired")),
    "dapoli": Release("rv3kxfv47y", 1, "Real world data.7z",
                      "d0826669-59cf-43cf-8748-4cdc6e90629a", 511675277,
                      "f0daf517dc40a084858a6bb6ee64cc91532374a5c99b616d96d58b6c369f6698",
                      ("Maharashtra", "Dapoli,India", "paper in background"),
                      ("4d47f029-8356-4fb1-b454-363543304c82", "bcd16da7-ecae-4733-9975-08536c17becf")),
}
ROOT = "https://data.mendeley.com"
CACHE = Path(".local/india-catalogues")


def _read(url, accept="application/json"):
    time.sleep(1.2)
    req = Request(url, headers={"Accept": accept, "User-Agent": "GuardianAI-research/1.0 (dataset review)"})
    with urlopen(req, timeout=40) as response:
        if response.status != 200 or response.geturl() != url:
            raise ValueError("Unexpected metadata response")
        raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("Oversized metadata")
    return json.loads(raw)


def check_record(spec, record):
    info = record["data"]["attributes"]
    terms = info["rightsList"]
    description = " ".join(r["description"] for r in info["descriptions"]
                           if r.get("descriptionType") == "Abstract")
    if (info["doi"] != spec.doi or info["url"] != f"{ROOT}/datasets/{spec.key}/{spec.version}"
            or len(terms) != 2
            or {r.get("rightsUri") for r in terms} != {
                "info:eu-repo/semantics/openAccess", "https://creativecommons.org/licenses/by/4.0/legalcode"}
            or not any(r.get("rightsIdentifier") == "cc-by-4.0"
                       and r.get("rightsUri") == "https://creativecommons.org/licenses/by/4.0/legalcode"
                       for r in terms)
            or any(term not in description for term in spec.description)):
        raise ValueError("Recheck DOI, rights and collection setting")


def check_folders(spec, folders):
    parents = dict(zip(spec.folders, ("root", *spec.folders)))
    if (len(folders) != len(parents)
            or {r["id"]: r.get("parent_id", "root") for r in folders} != parents):
        raise ValueError("Source folder tree changed")


def check_files(spec, listings):
    expected = ("root", *spec.folders)
    if (set(listings) != set(expected) or not all(isinstance(v, list) for v in listings.values())
            or any(listings[k] for k in expected[:-1]) or len(listings[expected[-1]]) != 1):
        raise ValueError("Incomplete or changed source file list")
    item = listings[expected[-1]][0]
    detail = item["content_details"]
    link = f"{ROOT}/public-files/datasets/{spec.key}/files/{spec.file_id}/file_downloaded"
    if (item.get("folder_id", "root") != expected[-1] or item.get("id") != spec.file_id
            or item["filename"] != spec.name or item.get("status") != "COMPLETED"
            or item["size"] != spec.size or detail["size"] != spec.size
            or detail.get("sha256_hash") != spec.sha256 or detail.get("download_url") != link):
        raise ValueError("Changed file, location or publisher digest")


def verify_local(path, spec):
    if path.is_symlink() or not path.is_file() or path.stat().st_size != spec.size:
        raise ValueError("Expected a complete, local source file")
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != spec.sha256:
            raise ValueError("Publisher SHA-256 mismatch")


def _catalogue(spec):
    check_record(spec, _read("https://api.datacite.org/dois/" + spec.doi))
    url = f"{ROOT}/public-api/datasets/{spec.key}/"
    accept = "application/vnd.mendeley-public-dataset.1+json"
    check_folders(spec, _read(url + f"folders/{spec.version}", accept))
    files = {key: _read(url + f"files?folder_id={key}&version={spec.version}", accept)
             for key in ("root", *spec.folders)}
    check_files(spec, files)


def sikkim_versions():
    """All DOI and file listings must still point to exactly the same release."""
    spec = RELEASES["sikkim"]
    versions = list(range(1, spec.version + 1))
    for version in versions:
        _catalogue(replace(spec, version=version))
    return dict(same_archive_versions=versions, publisher_file_id=spec.file_id,
                published_sha256=spec.sha256, training_authorized=False)


def review(name, root=CACHE):
    spec = RELEASES[name]
    _catalogue(spec)
    local = root / f"{name}-v{spec.version}" / spec.name
    if local.exists() or local.is_symlink():
        verify_local(local, spec)
        verified = True
    else:
        verified = False
    return dict(doi=spec.doi, published_bytes=spec.size, published_sha256=spec.sha256,
                metadata_matched=True, archive_verified=verified,
                verified_plant_groups=0, training_authorized=False)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=[*RELEASES, "all", "sikkim-versions"])
    args = parser.parse_args()
    for source in RELEASES if args.source == "all" else [args.source]:
        try:
            report = sikkim_versions() if source == "sikkim-versions" else review(source)
            print(json.dumps(report, sort_keys=True), flush=True)
        except (ValueError, OSError, KeyError, TypeError) as error:
            raise SystemExit(f"{source} metadata or byte check failed ({type(error).__name__}). "
                             "Keep this source closed and review the publisher listing.") from None
