"""Exercise absolute ZIP offsets even on Python versions with permissive ZIP64 readers."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from struct import unpack
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZipFile

from training import field_sources as sources


class ArchiveIndex(TestCase):
    def check_archive(self, limit):
        buf = BytesIO()
        with patch("zipfile.ZIP64_LIMIT", limit), ZipFile(buf, "w") as archive:
            archive.writestr("first.jpg", b"p" * 512)
            archive.writestr("second.jpg", b"leaf")
            start = archive.start_dir
        raw = buf.getvalue()
        tail = raw[start:]
        self.assertEqual(b"PK\x06\x07" in tail, limit < start)
        target = ("unused", len(raw), len(tail), sha256(tail).hexdigest())

        def strict_reader(stream):
            # New Python readers follow the absolute ZIP64 locator before reading members.
            size = stream.seek(0, 2)
            self.assertEqual(size, len(raw))
            self.assertEqual(stream.tell(), len(raw))
            if limit < start:
                stream.seek(-42, 2)
                magic, _, offset, _ = unpack("<4sLQL", stream.read(20))
                self.assertEqual(magic, b"PK\x06\x07")
                self.assertLess(offset, size - 42)
                self.assertEqual(stream.seek(offset), offset)
                self.assertEqual(stream.read(4), b"PK\x06\x06")
            return ZipFile(stream)

        with TemporaryDirectory() as tmp, patch.object(sources, "ROOT", Path(tmp)), \
                patch.dict(sources.ARCHIVES, {"test": target}), \
                patch("training.sources.fetch", side_effect=AssertionError("network")), \
                patch.object(sources, "ZipFile", side_effect=strict_reader):
            path = Path(tmp)/"test"/"central.idx"
            path.parent.mkdir()
            path.write_bytes(tail)
            entries = sources.directory("test")
            self.assertEqual([i.header_offset for i in entries],
                             [i.header_offset for i in archive.infolist()])
            self.assertEqual(sources.member(raw, entries[1].header_offset, entries[1]), b"leaf")
            path.write_bytes(tail[:-1] + b"X")
            with self.assertRaisesRegex(ValueError, "Changed or incomplete source"):
                sources.directory("test")

    def test_zip64(self):
        self.check_archive(100)

    def test_classic_zip(self):
        self.check_archive(2**31 - 1)
