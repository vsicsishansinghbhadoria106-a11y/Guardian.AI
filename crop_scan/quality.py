"""Bound decoding and flag retake needs before sending anything to a provider."""
from io import BytesIO
from dataclasses import dataclass

import numpy as np
from PIL import Image
from guardian_local import preview, image_check


@dataclass
class Photo:
    image: Image.Image
    check: str
    issue: str


def inspect(raw):
    if not 0 < len(raw) <= 12*1024*1024:
        raise ValueError("Choose a file up to 12 MB.")
    try:
        with Image.open(BytesIO(raw)) as im:
            if (im.format not in {"JPEG","PNG","WEBP","BMP","HEIF","HEIC","TIFF","GIF"}
                    or im.width*im.height>16_000_000 or getattr(im,"n_frames",1)!=1):
                raise ValueError()
            table = getattr(im, "quantization", {}) or {}
            compressed = bool(table and np.median(table.get(0,[0])) > 220)
            im.verify()
        image, size = preview(BytesIO(raw))
    except Exception:
        raise ValueError("Choose one readable photo under 16 megapixels. Export HEIC to JPEG if needed.") from None
    small = image.convert("L")
    small.thumbnail((360,360))
    y = np.asarray(small, dtype=np.float32)
    error = ""
    if min(size)<160 or min(y.shape)<50:
        error = "Move closer and use a larger photo with the plant centered."
    elif y.mean()<25 or (y<10).mean()>.89:
        error = "Too dark. Use even daylight."
    elif y.mean()>241 or (y>249).mean()>.9:
        error = "Overexposed. Avoid glare and harsh sunlight."
    elif y.std()<7:
        error = "Too little detail. Include the affected plant and focus on its surface."
    elif compressed:
        error = "Severe JPEG compression. Use the original camera photo."
    else:
        lap = 4*y[1:-1,1:-1]-y[2:,1:-1]-y[:-2,1:-1]-y[1:-1,2:]-y[1:-1,:-2]
        if lap.var()<6:
            error = "Details appear blurred. Steady the camera and tap the leaf to focus."
    return Photo(image, image_check(image,size), error)
