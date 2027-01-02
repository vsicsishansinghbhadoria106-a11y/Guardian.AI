"""Run python -m crop_scan.assets once. No on-demand downloads during scans."""
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]/".local"/"crop-clip"
REV = "6b7c523703ae26e39be4b03774966f8571c7f523"
CLIP = f"https://huggingface.co/Xenova/clip-vit-base-patch32/resolve/{REV}/"
NOTO = ("https://raw.githubusercontent.com/google/fonts/"
        "2bc5d431b584d89e646214bf6cfa75494e76ceea/ofl/notosansdevanagari/")
FILES = {
    "vision_model_quantized.onnx": (CLIP+"onnx/vision_model_quantized.onnx", 89117001,
        "583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299"),
    "text_model_quantized.onnx": (CLIP+"onnx/text_model_quantized.onnx", 64504507,
        "73baab855d406190da9faa498cfedf65f15cf309f4cc7385b7b032e6d08e5c3a"),
    "tokenizer.json": (CLIP+"tokenizer.json", 2224119,
        "f7f3b7af117d467b58374797691a6438d3e6b9e9cef800dfd5dced7f697a90cd"),
    "OFL.txt": (NOTO+"OFL.txt", 4386,
        "a216f6f8d85c7228093e0ee5e258d9d377e6671f68acb4db1930b29583d0f331"),
    "Noto.ttf": (NOTO+"NotoSansDevanagari%5Bwdth,wght%5D.ttf", 641944,
        "14ec4af41f27482216d1c2229f417ff9b1425e1babb014e57d1d40d03229853e"),
}


def verified(name, candidate=None):
    _, size, digest = FILES[name]
    path = candidate or ROOT/name
    if ROOT.is_symlink() or path.is_symlink() or path.stat().st_size != size:
        raise ValueError("Invalid crop asset")
    with path.open("rb") as source:
        h = sha256()
        for block in iter(lambda: source.read(1024*1024), b""):
            h.update(block)
        if h.hexdigest() != digest:
            raise ValueError("Crop asset integrity mismatch")
    return path


def prepare():
    ROOT.mkdir(exist_ok=True, parents=True)
    if ROOT.is_symlink():
        raise ValueError("Use a local folder")
    for name, (url, size, _) in FILES.items():
        if not (ROOT/name).exists():
            with NamedTemporaryFile(dir=ROOT, delete=False) as dest:
                path = Path(dest.name)
                try:
                    with urlopen(url, timeout=90) as response:
                        if not response.geturl().startswith("https://"):
                            raise ValueError("Unsafe download")
                        while data := response.read(1024*1024):
                            if dest.tell()+len(data) > size:
                                raise ValueError("Unexpected download length")
                            dest.write(data)
                    dest.close()
                    (ROOT/name).hardlink_to(verified(name, path))
                finally:
                    dest.close()
                    path.unlink(missing_ok=True)
        print("Verified", verified(name).name)


if __name__ == "__main__":
    prepare()
    from .vision import engine
    engine()
    print("CPU model and prompt bank ready")
