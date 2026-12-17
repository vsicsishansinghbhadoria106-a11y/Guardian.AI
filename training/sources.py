"""Public research sources only. Hash before parsing. Never print URLs from redirects."""
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen
import time


ROOT = Path("data/generalisation")


def sha(raw):
    return sha256(raw).hexdigest()


def fetch(url, limit, byte_range=None):
    for attempt in range(3):
        try:
            headers = {}
            if byte_range:
                start, end, size = byte_range
                headers["Range"] = f"bytes={start}-{end}"
            with urlopen(Request(url, headers=headers), timeout=75) as f:
                if byte_range and f.headers.get("Content-Range") != f"bytes {start}-{end}/{size}":
                    raise ValueError("Incorrect source byte range")
                raw = f.read(limit+1)
                if not raw or len(raw) > limit or (byte_range and len(raw) != end-start+1):
                    raise ValueError("Incorrect response length")
                return raw
        except OSError as exc:
            if getattr(exc, "code", 0) in (401, 403, 404) or attempt == 2:
                raise RuntimeError("Unavailable public data. Check access and retry later.") from None
            time.sleep(2**attempt)


def cached(path, url, limit, expected, byte_range=None):
    path.parent.mkdir(exist_ok=True, parents=True)
    raw = path.read_bytes() if path.exists() else fetch(url, limit, byte_range)
    if sha(raw) != expected:
        raise ValueError("Changed or incomplete source " + path.name)
    if not path.exists():
        tmp = path.with_suffix(".part")
        tmp.write_bytes(raw)
        tmp.replace(path)
    return raw
