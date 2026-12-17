"""Local-only photo properties and educational replies, independent of model weights."""
from PIL import Image, ImageOps, ImageStat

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


def offline_chat_reply(user_text, context=None):
    """Use the prototype's keyword approach with a clear out-of-scope response."""
    text = user_text.casefold()
    if context and any(word in text for word in ("result", "photo", "image", "scan", "check")):
        return context[1] + " This check only describes the photo. Classification is unavailable."
    if any(word in text for word in ("image", "check", "photo", "scan")):
        return ("Choose a scanner and upload a photo or use the camera. Check image measures resolution, "
                "brightness and contrast. The identification models are awaiting validation.")
    if any(word in text for word in ("snake", "reptile", "bite", "venom")):
        return ("Keep your distance. A photo cannot establish that a reptile is safe. "
                "For identification, contact a local wildlife expert. For a suspected snakebite, seek emergency medical care immediately.")
    if any(word in text for word in ("crop", "plant", "leaf", "leaves", "field", "farm")):
        return ("Record which leaves are affected and how the pattern changes over time. "
                "A close-up and a photo of the whole plant can help a local agricultural expert assess the issue.")
    if any(word in text for word in ("itch", "rash", "skin", "bump", "spot")):
        return ("For skin changes, note when they began, their location and any changes in appearance. "
                "A dermatologist can evaluate them. Guardian.AI cannot diagnose a skin condition.")
    if any(word in text for word in ("tooth", "teeth", "gum", "mouth", "oral")):
        return ("A dentist can examine tooth or gum changes that a photo alone may miss. "
                "For your appointment, note when the change began and whether it has changed over time.")
    return ("That’s outside my offline answers. Try asking about photo quality, oral health, "
            "skin, crop observations or reptiles.")
