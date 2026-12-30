"""Sikkim v3 geometry and input quality audit, without fitting or predicting.

Chettri et al., doi:10.17632/4wz7zbk635.3, CC BY 4.0. In-memory transforms only.
"""
from collections import Counter, defaultdict
from io import BytesIO
import json
from statistics import median

from PIL import Image, ImageOps, ImageStat

from guardian_ml.runtime import preprocess
from .india_mendeley import CACHE, RELEASES, verify_local
from .india_tomato_qc import _sikkim, SIZES


def usable(image):
    light = ImageStat.Stat(image.convert("L"))
    return 45 <= light.mean[0] <= 220 and light.stddev[0] >= 12


def measure(photo, sizes=SIZES):
    """Compare geometry only. Never upgrade an image rejected by the original check."""
    if (photo.width * photo.height > 16_000_000 or getattr(photo, "is_animated", False)
            or min(photo.size) < max(sizes)):
        raise ValueError("Unsupported study input")
    rgb = ImageOps.exif_transpose(photo).convert("RGB")
    short, long = sorted(rgb.size)
    observations = {}
    for size in sizes:
        current = Image.fromarray(preprocess(photo, size)[0].astype("uint8"))
        inner = ImageOps.contain(rgb, (size, size), method=Image.Resampling.BILINEAR)
        pad = Image.new("RGB", (size, size), (128, 128, 128))
        pad.paste(inner, ((size-inner.width)//2, (size-inner.height)//2))
        observations[str(size)] = dict(
            short_side=min(inner.size),
            padding_fraction=1 - inner.width*inner.height/(size*size),
            stretch_pass=usable(current), content_pass=usable(inner), padded_pass=usable(pad))
    return dict(stretch_ratio=long/short, center_crop_loss=1-short/long, sizes=observations)


def _summary(rows):
    if not rows:
        raise ValueError("No tomato frames")
    by_size = {}
    for n in SIZES:
        area = [row["sizes"][str(n)] for row in rows]
        counts = Counter()
        for item in area:
            for k in ("stretch_pass", "content_pass", "padded_pass"):
                counts[k] += int(item[k])
            counts["padding_masks_failure"] += int(item["padded_pass"] and not item["content_pass"])
            counts["padding_causes_failure"] += int(item["content_pass"] and not item["padded_pass"])
        by_size[str(n)] = dict(counts,
                               minimum_content_side=min(r["short_side"] for r in area),
                               median_content_side=median(r["short_side"] for r in area),
                               under_128=sum(r["short_side"] < 128 for r in area),
                               median_padding_fraction=median(r["padding_fraction"] for r in area))
    return dict(photos=len(rows), max_stretch_ratio=max(r["stretch_ratio"] for r in rows),
                median_stretch_ratio=median(r["stretch_ratio"] for r in rows),
                median_center_crop_loss=median(r["center_crop_loss"] for r in rows),
                crop_removes_at_least_quarter=sum(r["stretch_ratio"] >= 4/3 for r in rows),
                crop_removes_at_least_third=sum(r["stretch_ratio"] >= 1.5 for r in rows),
                by_size=by_size)


def audit():
    spec = RELEASES["sikkim"]
    path = CACHE/"sikkim-v3"/spec.name
    verify_local(path, spec)
    folders = defaultdict(list)
    for name, raw in _sikkim(path):
        with Image.open(BytesIO(raw)) as photo:
            folders[name].append(measure(photo))
    return dict(overall=_summary([r for rows in folders.values() for r in rows]),
                by_source_folder={key:_summary(items) for key, items in folders.items()},
                stage="input quality only", training_authorized=False, model_invocations=0)


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, allow_nan=False))
