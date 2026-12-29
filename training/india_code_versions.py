"""Compare public CODE catalogue entries only. Never follow clinical file links."""
import json
import re
import time
from urllib.request import HTTPRedirectHandler, build_opener

ARTICLE = 30550889
VERSIONS = (4, 5)


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError("Review changed clinical metadata endpoint")


def read_listing(version):
    if type(version) is not int or version not in VERSIONS:
        raise ValueError("Unexpected CODE release")
    url = f"https://api.figshare.com/v2/articles/{ARTICLE}/versions/{version}"
    with build_opener(_NoRedirect()).open(url, timeout=35) as response:
        if response.status != 200 or response.headers.get_content_type() != "application/json":
            raise ValueError("Expected public JSON catalogue")
        raw = response.read(1_000_001)
    if len(raw) > 1_000_000:
        raise ValueError("Oversized catalogue")
    return json.loads(raw)


def _files(record, version):
    if (record.get("doi") != f"10.6084/m9.figshare.{ARTICLE}.v{version}"
            or record.get("version") != version or record.get("is_embargoed") is not False
            or not isinstance(record.get("files"), list) or not record["files"]):
        raise ValueError("Unknown, incomplete or embargoed CODE catalogue")
    seen = {}
    for item in record["files"]:
        checksum = item.get("computed_md5")
        size = item.get("size")
        if (not isinstance(checksum, str) or not re.fullmatch("[a-f0-9]{32}", checksum)
                or item.get("supplied_md5") != checksum or checksum in seen
                or type(size) is not int or size <= 0 or item.get("is_link_only")):
            raise ValueError("Invalid, repeated or conflicting package declaration")
        seen[checksum] = size
    return seen


def compare(older, newer):
    """Declared MD5 and byte counts flag potential reuse. No inference about patient totals."""
    left, right = (_files(record, v) for record, v in zip((older, newer), VERSIONS))
    shared = left.keys() & right.keys()
    if any(left[k] != right[k] for k in shared):
        raise ValueError("Inconsistent sizes for matching package checksums")
    return dict(v4_files=len(left), v5_files=len(right), v4_bytes=sum(left.values()),
                v5_bytes=sum(right.values()), matching_files=len(shared),
                matching_bytes=sum(left[key] for key in shared),
                additional_v5_bytes=sum(right[key] for key in right.keys()-shared),
                missing_licence_fields=sum(not (r.get("license") or {}).get("url")
                                           for r in (older, newer)),
                patient_overlap_known=False, independent_authorized=False,
                clinical_access_authorized=False)


def review():
    older = read_listing(4)
    time.sleep(1.5)
    return compare(older, read_listing(5))


if __name__ == "__main__":
    print(json.dumps(review(), sort_keys=True))
