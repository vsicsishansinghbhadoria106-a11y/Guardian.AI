"""India development jobs. An inventory lead cannot authorize a cloud transfer."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
from types import MappingProxyType
from urllib.request import urlopen
from zipfile import ZipFile

# A reviewed entry pins the public development-only archive and processing scope.
# The independent review pin in india_policy also binds each resulting split.
JOBS = MappingProxyType({})
BLOCKERS = {
    "crop": "No verified Indian early, late and healthy cohort with disjoint farm and plant groups.",
    "reptile": "Licensed QC copies lack adequate species, sequence and independent observer review.",
    "skin": "No approved Indian patient-linked originals, clinical consent or site manifest.",
    "oral": "Historical SMART-OM groups overlap. A new clinical site and consent review are required.",
}


def readiness(domain, cloud=True):
    if domain not in BLOCKERS:
        raise ValueError("Unknown India study")
    job = JOBS.get(domain)
    if not job:
        return {"domain": domain, "ready": False, "reason": BLOCKERS[domain]}
    if cloud and (job.get("colab_permitted") is not True or domain in ("oral", "skin")):
        return {"domain": domain, "ready": False, "reason": "Local-only processing. No clinical transfer."}
    if not job.get("reviewed") or job["reviewed"] is not True:
        raise ValueError("Unreviewed job")
    return {"domain": domain, "ready": True, "bytes": job["bytes"]}


def download(job, folder):
    """Only an explicitly pinned development ZIP. Never execute source scripts."""
    url, size = job["url"], job["bytes"]
    if not url.startswith("https://") or type(size) is not int or size <= 0:
        raise ValueError("Invalid approved archive")
    if shutil.disk_usage(folder).free < 2*size+3_000_000_000:
        raise ValueError("Insufficient temporary storage")
    dest = folder/"development.zip"
    h = sha256()
    with urlopen(url, timeout=120) as stream, dest.open("xb") as out:
        if stream.geturl() != url or stream.status != 200:
            raise ValueError("Unexpected development source")
        while out.tell() < size:
            data = stream.read(min(1024**2, size-out.tell()))
            if not data:
                raise ValueError("Incomplete development download")
            h.update(data)
            out.write(data)
        if stream.read(1) or h.hexdigest() != job["sha256"]:
            raise ValueError("Development archive integrity check failed")
    return dest


def unpack(path, domain, root):
    from .india_partition import approved_partition
    from .india_policy import verify_development
    with ZipFile(path, allowZip64=True) as archive:
        names = archive.namelist()
        if len(set(names)) != len(names) or "catalogue.json" not in names:
            raise ValueError("Invalid archive directory")
        if archive.getinfo("catalogue.json").file_size > 64*1024**2:
            raise ValueError("Oversized catalogue")
        catalogue = json.loads(archive.read("catalogue.json"))
        if catalogue["domain"] != domain:
            raise ValueError("Wrong study archive")
        plan = approved_partition(catalogue)
        allowed = {r["sha256"] for r in plan["rows"] if r["split"] != "locked"}
        if set(names) != {"catalogue.json"} | {"originals/"+x for x in allowed}:
            raise ValueError("Unexpected file, missing original or protected image")
        if sum(f.file_size for f in archive.infolist()) > shutil.disk_usage(root).free-1_000_000_000:
            raise ValueError("Insufficient extraction space")
        for key in sorted(allowed):
            member = "originals/"+key
            if not 0 < archive.getinfo(member).file_size <= 32_000_000:
                raise ValueError("Unsupported original size")
            data = archive.read(member)
            if sha256(data).hexdigest() != key:
                raise ValueError("Changed original")
            with (root/key).open("xb") as f:
                f.write(data)
    verify_development(plan, root)
    return plan
