"""Fetch a pinned, small color subset. No remote dataset code, tokens or billing."""
import hashlib
import io
from pathlib import Path, PurePosixPath
import time
from urllib.request import Request, urlopen
import zipfile

REVISION = "9e97599868962bd0079b8db4b7f1efa9185fa1e7"
BASE = f"https://huggingface.co/datasets/mohanty/PlantVillage/resolve/{REVISION}/"
SIZE, DIRECTORY = 2184723441, 0x808DBB2C
INDEX_HASH = "a5616584d8acf1eb9af236fd230a7041bef248afe67018d07406d02244d06db7"
META = {
    "leaf_grouping/leaf-map.json": "3b4b253683c6911744959a3870a92509b1faa1ee34e9f8585e21d0fe6337a25b",
    "splits/color_train.txt": "c43e0205b321d1c929116f5df1842348ac1e5c4861306e081416785d3c439dbd",
    "splits/color_test.txt": "7a7257dcb5f9456feae6ae81248d29c28f45dc4cd41a00c13a5c5c198c5f2f8b",
    "README.md": "9fbe34695a3f05583f47345e5174383226ecee9e7af9e21d979307771b2362fb",
}
CLASSES = {
    "Tomato___Early_blight": "early_blight",
    "Tomato___Late_blight": "late_blight",
    "Tomato___healthy": "healthy",
    "Tomato___Leaf_Mold": "__unknown__",
    "Apple___Apple_scab": "__unknown__",
    "Potato___healthy": "__unknown__",
}
# Inclusive byte ranges from the publisher's immutable archive.
RANGES = {
    "Tomato___Early_blight": (31546903, 46712471, "f300d76730517fc5efb04b54ba9b329bd4f6c933a34bc43b46d29235ca9d55e8"),
    "Tomato___healthy": (308115656, 343231392, "933964262703e7f72ed22ce0908688d79874043441f1ae3a45e99b37bb08bce1"),
    "Tomato___Late_blight": (799275020, 824816120, "9ea9fdfee0fb43229a4ac212c78a24298197b1ae98524637045fa6753f6165e9"),
    "Tomato___Leaf_Mold": (763468214, 778386282, "ccb722013bbbcdea7ae42de0bb1c6d48e174cde7958ac04fa1acd867f061ac26"),
    "Apple___Apple_scab": (506911995, 515665153, "5df70714fd58d704d41236c92ff4c12e0ba64baf78c91053410564e5d01b8f43"),
    "Potato___healthy": (844612818, 847643210, "e2f8fc906075684440457b03b59c11233415dd768063930f3b2b08f2f56c31cb"),
}


def fetch(target, name, sha, span=None):
    if target.exists():
        if hashlib.sha256(target.read_bytes()).hexdigest() == sha:
            return
        raise ValueError(f"Cached checksum mismatch: {target.name}")
    headers = {"Range": "bytes=%d-%d" % span} if span else {}
    limit = span[1] - span[0] + 1 if span else 5_000_000
    for attempt in range(4):
        try:
            with urlopen(Request(BASE + name, headers=headers), timeout=90) as response:
                if span and response.headers.get("Content-Range") != f"bytes {span[0]}-{span[1]}/{SIZE}":
                    raise ValueError("Dataset host did not serve the requested range")
                data = response.read(limit + 1)
            if len(data) > limit or hashlib.sha256(data).hexdigest() != sha:
                raise ValueError(f"Source changed: {target.name}")
            tmp = target.with_suffix(".part")
            tmp.write_bytes(data)
            tmp.replace(target)
            return
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


class Window(io.BytesIO):
    """Expose the original ZIP offsets for one verified contiguous byte range."""
    def __init__(self, data, offset):
        super().__init__(data)
        self.offset = offset

    def tell(self):
        return super().tell() + self.offset

    def seek(self, pos, whence=0):
        return super().seek(pos - self.offset if whence == 0 else pos, whence) + self.offset


def prepare(root):
    root = Path(root)
    root.mkdir(exist_ok=True, parents=True)
    for name, sha in META.items():
        fetch(root / Path(name).name, name, sha)
    fetch(root / "directory", "data.zip", INDEX_HASH, (DIRECTORY, SIZE - 1))
    with zipfile.ZipFile(Window((root / "directory").read_bytes(), DIRECTORY)) as index:
        for category in CLASSES:
            start, end, sha = RANGES[category]
            target = root / (category + ".partzip")
            fetch(target, "data.zip", sha, (start, end))
            # Central index is verified independently. Keep one class in memory.
            index.fp = Window(target.read_bytes(), start)
            for info in index.infolist():
                path = PurePosixPath(info.filename)
                if path.parent != PurePosixPath("raw/color", category) or info.is_dir():
                    continue
                if not start <= info.header_offset <= end or info.file_size > 2_000_000:
                    raise ValueError("Invalid archive member")
                if path.suffix.lower() not in (".jpg", ".jpeg", ".png"):
                    continue
                dest = root / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                data = index.read(info)
                if not dest.exists() or dest.read_bytes() != data:
                    dest.write_bytes(data)
    return root
