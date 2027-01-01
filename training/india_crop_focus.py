"""Paired focus stress test on the pinned Sikkim tomato catalogue, without inference.

K. Chettri et al., 10.17632/4wz7zbk635.3, CC BY 4.0. All derivatives stay in
memory. Only the unlabelled aggregate checks leave the process.
"""
from collections import Counter
from io import BytesIO
import json

import numpy as np
from PIL import Image, ImageFilter, ImageOps

from .field_eval import quality
from .india_evaluation import crop_validation_input
from .india_mendeley import CACHE, RELEASES, verify_local
from .india_tomato_qc import _sikkim, SIZES


def _horizontal(image, radius):
    """Uniform horizontal smear with replicated edges, no wraparound."""
    pixels = np.asarray(image)
    padded = np.pad(pixels, ((0,0), (radius+1, radius), (0,0)), mode="edge")
    total = padded.cumsum(axis=1, dtype=np.int32)
    width = 2*radius+1
    return Image.fromarray(((total[:, width:]-total[:, :-width]+radius)//width).astype("uint8"))


def _views(raw):
    with Image.open(BytesIO(raw)) as original:
        if (original.format != "JPEG" or original.width*original.height > 16_000_000
                or getattr(original, "is_animated", False) or min(original.size) < max(SIZES)):
            raise ValueError("Expected an eligible single JPEG for this stress check")
        image = ImageOps.exif_transpose(original).convert("RGB")
    image.thumbnail((800,800), Image.Resampling.BILINEAR)
    side = min(image.size)
    if side < max(SIZES):
        raise ValueError("Stress control would confound resolution and focus")
    yield "original", raw
    down = ImageOps.contain(image, (48,48), Image.Resampling.BILINEAR)
    transforms = {
        "jpeg_control": image,
        "defocus": image.filter(ImageFilter.GaussianBlur(side/80)),
        "horizontal": _horizontal(image, max(1,round(side/40))),
        "upsampled": down.resize(image.size, Image.Resampling.BILINEAR),
    }
    for name, view in transforms.items():
        stream = BytesIO()
        view.save(stream, format="JPEG", quality=80)
        yield name, stream.getvalue()


def measure(raw):
    """Count additional focus flags only after existing runtime checks pass."""
    result = {str(size):{} for size in SIZES}
    for name, jpeg in _views(raw):
        for size in SIZES:
            batch, reason = crop_validation_input(BytesIO(jpeg), size)
            result[str(size)][name] = reason or ("focus_flag" if quality(batch) == "blur" else "pass")
    return result


def summarize(photos):
    counts = {str(size):{} for size in SIZES}
    n = 0
    for raw in photos:
        row = measure(raw)
        n += 1
        for key, variants in row.items():
            for name, value in variants.items():
                stats = counts[key].setdefault(name, Counter())
                stats["runtime_pass"] += value in ("pass", "focus_flag")
                stats["additional_focus_flags"] += value == "focus_flag"
                stats["control_pass"] += variants["jpeg_control"] == "pass"
                stats["new_flags_vs_control"] += (variants["jpeg_control"] == "pass"
                                                  and value == "focus_flag")
    if n == 0:
        raise ValueError("No photographs")
    return dict(originals=n, by_size=counts, training_authorized=False, model_invocations=0)


def audit():
    spec = RELEASES["sikkim"]
    path = CACHE / f"sikkim-v{spec.version}" / spec.name
    verify_local(path, spec)
    return summarize(raw for _, raw in _sikkim(path))


if __name__ == "__main__":
    print(json.dumps(audit(), allow_nan=False, sort_keys=True))
