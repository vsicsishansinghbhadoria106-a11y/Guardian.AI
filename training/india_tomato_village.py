"""Noncommercial Tomato-Village-OD provenance review. Never returns a training source.

Gehlot, Saxena & Gandhi (2023), doi:10.1007/s00530-023-01158-y.
Nzegha Fountsop et al. (2026), doi:10.5281/zenodo.25513536, CC BY-NC 4.0.
"""
from collections import Counter
import csv
from datetime import datetime
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile

from .india_icvdd import BASE, acquire_reviewed, verify

ARCHIVE_SHA = "b00257a1cc35d61ea277e40acb67562ce891cec108c38cb68eb3babe870b9966"
ROOT = Path(".local/india-catalogues/tomato-village-od")
SPEC = (25513536, "tomato-village-od.zip", 322581693, "57dfd26971c9034f5e949474b0d69034")


def source(record, spec=SPEC):
    meta = record["metadata"]
    files = record["files"]
    version, name, size, checksum = SPEC
    url = BASE+str(version)+"/files/"+name+"/content"
    if (spec != SPEC or record["id"] != version or str(record["conceptrecid"]) != "25513535"
            or meta["doi"] != "10.5281/zenodo.25513536" or meta["access_right"] != "open"
            or meta["license"]["id"] != "cc-by-nc-4.0" or len(files) != 1
            or "permission of the original authors for non-commercial research and publication purposes only"
            not in meta["description"] or "10.1007/s00530-023-01158-y" not in meta["description"]
            or files[0]["key"] != name or files[0]["size"] != size
            or files[0]["checksum"] != "md5:"+checksum or files[0]["links"]["self"] != url):
        raise ValueError("Changed Tomato-Village-OD terms or inventory")
    return url


def acquire():
    return acquire_reviewed(SPEC, ROOT, source)


def assignments(raw, training_boxes=None):
    """Read anonymous source membership only. Times are weak cues, never plant IDs."""
    reader = csv.DictReader(StringIO(raw.decode("utf-8-sig")))
    if reader.fieldnames != ["filename", "split", "group_id", "n_boxes"]:
        raise ValueError("Unexpected assignment fields")
    names, roles, groups = {}, {}, Counter()
    timestamps = []
    for row in reader:
        name, role, group = row["filename"], row["split"], row["group_id"]
        if (None in row or not name or not group or not group.strip()
                or role not in ("train", "val", "test") or name.casefold() in names
                or not re.fullmatch(r"[^/\\:]+\.(?:jpg|jpeg|png)", name, re.I)
                or re.search(r"_aug\d+\.", name, re.I)):
            raise ValueError("Invalid or repeated source member")
        if roles.setdefault(group, role) != role:
            raise ValueError("Perceptual group crosses partitions")
        if role == "train" and training_boxes is not None:
            if not row["n_boxes"] or not row["n_boxes"].isascii() or not row["n_boxes"].isdigit():
                raise ValueError("Invalid training instance count")
            training_boxes[name.casefold()] = int(row["n_boxes"])
        names[name.casefold()] = role
        groups[group] += 1
        stamp = re.fullmatch(r"IMG(\d{14})\.jpg", name)
        if stamp:
            timestamps.append((datetime.strptime(stamp[1], "%Y%m%d%H%M%S"), role))
    if set(names.values()) != {"train", "val", "test"}:
        raise ValueError("Incomplete source partitions")
    timestamps.sort()
    gaps = {}
    for seconds in (2, 5, 10, 30):
        neighbors = [(a[1], b[1]) for a, b in zip(timestamps, timestamps[1:])
                     if a[0].date() == b[0].date() and (b[0]-a[0]).total_seconds() <= seconds]
        gaps[str(seconds)] = dict(adjacent=len(neighbors), cross_split=sum(a != b for a, b in neighbors))
    return names, dict(count=len(names), splits=Counter(names.values()), groups=len(groups),
                       repeated_groups=sum(n > 1 for n in groups.values()),
                       timestamped=len(timestamps), adjacent_pairs=gaps,
                       metadata_sha256=sha256(raw).hexdigest())


def _metadata(archive, member, limit=4_000_000):
    info = archive.getinfo(member)
    if not 0 < info.file_size <= limit:
        raise ValueError("Unexpected metadata size")
    return archive.read(info)


def training_counts(coco, names):
    """Count distinct training frames and combinations, never turn unboxed frames into healthy."""
    classes, images, labels = {}, {}, {}
    for item in coco["categories"]:
        key = item["id"]
        name = item["name"].strip()
        if type(key) is not int or key in classes or not name or name in classes.values():
            raise ValueError("Invalid category map")
        classes[key] = name
    for item in coco["images"]:
        key = item["id"]
        name = item["file_name"].casefold()
        if type(key) is not int or key in images or names.get(name) != "train":
            raise ValueError("Unexpected training annotation member")
        images[key], labels[key] = name, set()
    expected = {k for k, v in names.items() if v == "train"}
    if len(images) != len(expected) or set(images.values()) != expected:
        raise ValueError("Training membership differs")
    instances, ids = Counter(), set()
    for annotation in coco["annotations"]:
        image_id, category, box = (annotation[k] for k in ("image_id", "category_id", "id"))
        if (any(type(x) is not int for x in (image_id, category, box))
                or image_id not in images or category not in classes or box in ids):
            raise ValueError("Unmapped or repeated annotation")
        ids.add(box)
        labels[image_id].add(classes[category])
        instances[classes[category]] += 1
    any_label, single = Counter(), Counter()
    source_mix = {k: Counter() for k in ("all", "late_blight", "late_blight_only")}
    with_miner = 0
    for key, group in labels.items():
        # These are file conventions, never verified sites, farms, or individual plants.
        name = images[key]
        family = next((p for p in ("jaipur_pots", "jodhpur_land") if name.startswith(p)), "other")
        if re.fullmatch(r"img[0-9]{14}\.jpg", name):
            family = "timestamp"
        source_mix["all"][family] += 1
        any_label.update(group)
        if len(group) == 1:
            single.update(group)
        if "Late blight" in group:
            source_mix["late_blight"][family] += 1
            with_miner += "Leaf miner" in group
            if len(group) == 1:
                source_mix["late_blight_only"][family] += 1
    return dict(no_boxes_by_category=sorted(set(classes.values()) - set(instances)),
                filename_patterns=source_mix, late_blight_with_leaf_miner=with_miner,
                train_frames=len(images), boxes=instances, frames_with_label=any_label,
                frames_with_only_label=single, unboxed=sum(not v for v in labels.values()),
                multi_label=sum(len(v) > 1 for v in labels.values()))


def _verify_train(archive, folder, coco, members):
    """Cross-check per-frame label counts and hash training bytes without extracting any photos."""
    classes = {item["id"]: item["name"] for item in coco["categories"]}
    boxes = {item["id"]: Counter() for item in coco["images"]}
    for item in coco["annotations"]:
        boxes[item["image_id"]][item["category_id"]] += 1
    digests = set()
    for frame in coco["images"]:
        name = frame["file_name"]
        expected = boxes[frame["id"]]
        path = folder + "/train/labels/" + PurePosixPath(name).stem + ".txt"
        label = archive.getinfo(path)
        if label.file_size > 256_000:
            raise ValueError("Oversized training label")
        actual = Counter()
        for row in archive.read(label).decode("utf8").splitlines():
            fields = row.split()
            if len(fields) != 5 or not re.fullmatch(r"[0-9]+(?:\.0+)?", fields[0]):
                raise ValueError("Malformed training label")
            key = int(fields[0].split(".")[0])
            if key not in classes:
                raise ValueError("Missing training category")
            actual[key] += 1
        if actual != expected or expected.total() != members[name.casefold()]:
            raise ValueError("Training annotation counts differ")
        raw = _metadata(archive, folder + "/train/images/" + name)
        digests.add(sha256(raw).digest())
    return len(digests)


def inspect(archive):
    """Check membership for every role. Read labels and image bytes for training only."""
    members = archive.namelist()
    suffix = "split_final/split_assignment_final.csv"
    matches = [p for p in members if p == suffix or p.endswith("/"+suffix)]
    if len(matches) != 1 or len(set(members)) != len(members):
        raise ValueError("Ambiguous archive directory")
    prefix = matches[0][:-len(suffix)]
    counts = {}
    names, report = assignments(_metadata(archive, matches[0]), counts)
    folder = prefix + "final_dataset"
    images = {}
    for p in members:
        if not p.startswith(folder + "/") or p.endswith("/"):
            continue
        parts = p[len(folder)+1:].split("/")
        if len(parts) == 3 and parts[1] == "images":
            key = parts[-1].casefold()
            if key in images or names.get(key) != parts[0]:
                raise ValueError("Image assignment mismatch")
            images[key] = parts[0]
    if images != names:
        raise ValueError("Missing source image")
    coco = json.loads(_metadata(archive, folder + "/train_annotations.json", 20_000_000))
    training = training_counts(coco, names)
    training["distinct_sha256"] = _verify_train(archive, folder, coco, counts)
    report.update(train_only=training, training_authorized=False)
    return report


def review(path):
    if verify(path, SPEC) != ARCHIVE_SHA:
        raise ValueError("Unexpected archive SHA-256")
    with ZipFile(path, allowZip64=True) as archive:
        report = inspect(archive)
    if (report["splits"] != dict(train=1244, val=293, test=259)
            or report["train_only"]["boxes"].total() != 14790):
        raise ValueError("Unexpected training totals")
    return dict(report, archive_sha256=ARCHIVE_SHA)


if __name__ == "__main__":
    print(json.dumps(review(acquire()), sort_keys=True))
