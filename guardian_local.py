"""Local-only photo properties and educational replies, independent of model weights."""
from PIL import Image, ImageOps, ImageStat

from guardian_assistant import offline_chat_reply as offline_chat_reply

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass


def preview(file):
    file.seek(0)
    with Image.open(file) as raw:
        if raw.width * raw.height > 16_000_000 or getattr(raw, "is_animated", False):
            raise ValueError("Unsupported dimensions or frame count")
        raw_size = raw.size
        raw.thumbnail((960, 960))
        photo = ImageOps.exif_transpose(raw).convert("RGB")
        photo.info.clear()
        size = raw_size[::-1] if (photo.width > photo.height) != (raw_size[0] > raw_size[1]) else raw_size
        return photo, size


def image_check(image, size):
    """Simple retake hints. These heuristics do not indicate domain or model readiness."""
    stats = ImageStat.Stat(image.convert("L"))
    notes = [f"{size[0]} × {size[1]} pixels."]
    if min(size) < 224:
        notes.append("Low resolution. Try a larger photo.")
    if stats.mean[0] < 45:
        notes.append("Very dark. Try more even light.")
    elif stats.mean[0] > 220:
        notes.append("Very bright. Reduce glare or direct light.")
    if stats.stddev[0] < 12:
        notes.append("Low contrast. Check focus and lighting.")
    if len(notes) == 1:
        notes.append("No obvious issues with size, overall brightness or contrast.")
    return " ".join(notes)
