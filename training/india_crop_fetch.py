"""Acquire the two pinned CC BY 4.0 tomato archives for private catalogue QC only.

Chettri et al. 10.17632/4wz7zbk635.3 and Khan et al. 10.17632/rv3kxfv47y.1.
Original bytes stay under the ignored .local tree. No images, URLs or tokens in logs.
"""
from http.client import HTTPException
import json
from urllib.request import Request, urlopen

from .india_mendeley import CACHE, RELEASES, ROOT, review, verify_local


def _transfer(spec, target):
    """Resume only an exact range, or verify the received prefix before appending."""
    partial = target.with_name(target.name + ".partial")
    if partial.is_symlink() or (partial.exists() and not partial.is_file()):
        raise ValueError("Unsafe partial file")
    offset = partial.stat().st_size if partial.exists() else 0
    if offset > spec.size:
        raise ValueError("Unexpected partial size")
    if offset < spec.size:
        url = f"{ROOT}/public-files/datasets/{spec.key}/files/{spec.file_id}/file_downloaded"
        headers = {"User-Agent": "GuardianAI-research/1.0 (dataset review)",
                   "Accept-Encoding": "identity"}
        if offset:
            headers["Range"] = f"bytes={offset}-"
        with urlopen(Request(url, headers=headers), timeout=90) as response:
            content_range = response.headers.get("Content-Range")
            if (not response.geturl().startswith("https://")
                    or response.headers.get("Content-Encoding", "identity") != "identity"
                    or response.headers.get("Content-Type", "").lower().startswith("text/")):
                raise ValueError("Unexpected archive response")
            if response.status == 206 and offset:
                if content_range != f"bytes {offset}-{spec.size-1}/{spec.size}":
                    raise ValueError("Unexpected byte range")
            elif response.status == 200 and not content_range:
                if offset:
                    with partial.open("rb") as existing:
                        while chunk := existing.read(1024 * 1024):
                            if response.read(len(chunk)) != chunk:
                                raise ValueError("Changed partial archive")
            else:
                raise ValueError("Unexpected HTTP status")
            with partial.open("ab" if partial.exists() else "xb") as stream:
                if stream.tell() != offset:
                    raise ValueError("Partial changed during request")
                while stream.tell() < spec.size:
                    block = response.read(min(spec.size-stream.tell(), 1024 * 1024))
                    if not block:
                        raise ValueError("Interrupted archive")
                    stream.write(block)
                if response.read(1):
                    raise ValueError("Oversized archive")
    verify_local(partial, spec)
    # A hard link creates the verified name only if absent. Retain the partial
    # through every failure and never overwrite an earlier verified result.
    target.hardlink_to(partial)
    partial.unlink()


def acquire(key, root=CACHE):
    spec = RELEASES[key]
    result = review(key, root)
    if not result["archive_verified"]:
        target = root / f"{key}-v{spec.version}" / spec.name
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.parent.resolve().parent != root.resolve():
            raise ValueError("Unexpected archive directory")
        _transfer(spec, target)
        verify_local(target, spec)
        result["archive_verified"] = True
    return result


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", choices=[*RELEASES, "all"])
    selected = cli.parse_args().source
    failed = False
    for key in RELEASES if selected == "all" else [selected]:
        try:
            print(json.dumps(acquire(key), sort_keys=True), flush=True)
        except (ValueError, OSError, KeyError, TypeError, HTTPException) as exc:
            print(f"{key} acquisition stopped ({type(exc).__name__}). "
                  "Preserve partial data and check the publisher record.", flush=True)
            failed = True
    if failed:
        raise SystemExit(1)
