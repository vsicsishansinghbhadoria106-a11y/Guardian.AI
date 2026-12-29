"""Noncommercial, training-only Tomato-Village-OD box geometry review.

Gehlot, Saxena & Gandhi (2023), doi:10.1007/s00530-023-01158-y and
Nzegha Fountsop et al. (2026), doi:10.5281/zenodo.25513536, CC BY-NC 4.0.
No crops are saved. A box dimension is not a lesion measurement or model outcome.
"""
from collections import Counter, defaultdict
import json
from math import isclose, isfinite
from zipfile import ZipFile

from .india_tomato_village import ARCHIVE_SHA, ROOT, SPEC, assignments, training_counts, verify

RESOLUTIONS = (160, 192, 224, 320)
LABEL = "Late blight"


def intersects(a, b):
    """Positive area only. Touching edges do not count."""
    x, y, w, h = a
    u, v, s, t = b
    return x < u+s and u < x+w and y < v+t and v < y+h


def measure(coco, membership):
    # Reject out-of-partition frames, broken references and invalid category maps first.
    counts = training_counts(coco, membership)
    labels = {r["id"]: r["name"].strip() for r in coco["categories"]}
    if LABEL not in counts["boxes"]:
        raise ValueError("Missing late blight training boxes")
    dimensions = {}
    for image in coco["images"]:
        wh = image["width"], image["height"]
        if any(type(value) is not int or value <= 0 for value in wh) or wh[0] != wh[1]:
            raise ValueError("Expected square training images")
        dimensions[image["id"]] = wh[0]

    frames, duplicates = defaultdict(set), Counter()
    for row in coco["annotations"]:
        key, name, rect = row["image_id"], labels[row["category_id"]], row["bbox"]
        if (not isinstance(rect, list) or len(rect) != 4
                or any(type(v) not in (int, float) or not isfinite(v) for v in [*rect, row["area"]])):
            raise ValueError("Invalid box numbers")
        x, y, w, h = rect
        if (min(x, y) < 0 or min(w, h) <= 0 or max(x+w, y+h) > dimensions[key]
                or row["iscrowd"] != 0 or not isclose(row["area"], w*h, abs_tol=1e-5)):
            raise ValueError("Invalid box geometry")
        item = (name, tuple(rect))
        if item in frames[key]:
            duplicates[name] += 1
        frames[key].add(item)

    scales = {str(n): Counter(under_four=0, under_eight=0, all_under_eight=0,
                              any_under_eight=0) for n in RESOLUTIONS}
    totals = Counter(boxes=0, frames=0, mixed_frames=0, boxes_intersecting_another_label=0,
                     frames_with_intersection=0, mixed_without_intersection=0)
    others = Counter()
    for key, boxes in frames.items():
        targets = [rect for label, rect in boxes if label == LABEL]
        if not targets:
            continue
        other = [(label, rect) for label, rect in boxes if label != LABEL]
        totals["frames"] += 1
        totals["boxes"] += len(targets)
        totals["mixed_frames"] += bool(other)
        intersections = [{name for name, rect in other if intersects(target, rect)}
                         for target in targets]
        totals["boxes_intersecting_another_label"] += sum(map(bool, intersections))
        totals["frames_with_intersection"] += any(intersections)
        totals["mixed_without_intersection"] += bool(other) and not any(intersections)
        for overlap in intersections:
            others.update(overlap)
        for n in RESOLUTIONS:
            lengths = [min(w, h)*n/dimensions[key] for _, _, w, h in targets]
            bucket = scales[str(n)]
            bucket["under_four"] += sum(v < 4 for v in lengths)
            bucket["under_eight"] += sum(v < 8 for v in lengths)
            bucket["all_under_eight"] += max(lengths) < 8
            bucket["any_under_eight"] += min(lengths) < 8
    if (totals["boxes"] + duplicates[LABEL] != counts["boxes"][LABEL]
            or totals["frames"] != counts["frames_with_label"][LABEL]):
        raise ValueError("Inconsistent target totals")
    return dict(train_frames=len(dimensions), exact_extra_boxes=duplicates, late_blight=totals,
                overlapping_labels=others, short_side_pixels=scales, training_authorized=False)


def audit():
    path = ROOT / SPEC[1]
    if verify(path, SPEC) != ARCHIVE_SHA:
        raise ValueError("Unverified Rajasthan archive")
    with ZipFile(path) as archive:
        names, _ = assignments(archive.read("split_final/split_assignment_final.csv"))
        return measure(json.loads(archive.read("final_dataset/train_annotations.json")), names)


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True))
