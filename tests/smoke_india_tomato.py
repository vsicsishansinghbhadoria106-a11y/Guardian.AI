"""Optional offline integration check using generated textures and cached ImageNet weights.

Run with unittest discovery and -p smoke_india_tomato.py in the research environment.
No data downloads, real photographs, retained model or disease performance estimate.
"""
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
from PIL import Image

from guardian_ml.runtime import RELEASES
from training.data import fingerprint
from training.fit import Experiment
from training.india_crop import matched_arms
from training.india_crop_pair import _predict, compare, SIZES
from training.india_jobs import unpack, JOBS
from training.india_partition import propose
from training.india_policy import APPROVED
from training.india_runner import train_one
from training.india_size_bench import check_cache, CACHE
from test_india_jobs import pin
from test_india_partition import sparse


def synthetic_archive(path):
    """No reserve pixels or labels. Every development frame is random noise."""
    cfg = sparse()
    rng = np.random.default_rng(2026)
    with ZipFile(path, "x") as z:
        for row in cfg["originals"]:
            image = Image.fromarray(rng.integers(256, size=(240, 272, 3), dtype=np.uint8))
            stream = BytesIO()
            image.save(stream, format="JPEG", quality=90)
            raw = stream.getvalue()
            row["sha256"] = sha256(raw).hexdigest()
            row["pixels"], dhash = fingerprint(BytesIO(raw))
            row["dhash"] = f"{dhash:016x}"
            z.writestr("originals/" + row["sha256"], raw)
        z.writestr("catalogue.json", json.dumps(cfg))
    return propose(**cfg)


class SyntheticTomato(unittest.TestCase):
    def test_offline_comparison(self):
        check_cache(Path(os.environ["KERAS_HOME"]))
        self.assertFalse(APPROVED or JOBS or any(RELEASES.values()))
        with TemporaryDirectory() as directory, patch(
                "socket.socket.connect", side_effect=AssertionError("Offline only")):
            home = Path(directory)
            archive = home / "synthetic.zip"
            plan = synthetic_archive(archive)
            root = home / "originals"
            root.mkdir()
            graphs = set()
            with pin(plan):
                self.assertEqual(unpack(archive, "crop", root), plan)
                selection = matched_arms(plan)["field"]
                self.assertEqual(len(selection), 8)
                for architecture in CACHE:
                    scores, temperatures = {}, {}
                    for size in SIZES:
                        cfg = Experiment("crop", "synthetic noise", "test only",
                                         tuple(plan["labels"]), size=size, flip=True, epochs=2)
                        path = home / architecture / str(size)
                        result, assets = train_one(plan, root, cfg, selection, "field", architecture, path)
                        self.assertEqual(result["parity_count"], 8)
                        self.assertEqual(len(result["history"]), 2)
                        temperatures[size] = result["validation"]["temperature"]
                        scores[size], graph = _predict(plan, root, cfg, selection, assets,
                                                       architecture, temperatures[size])
                        self.assertTrue(all(v is not None for v in scores[size].values()))
                        self.assertNotIn(graph, graphs)
                        graphs.add(graph)
                        print(architecture, size, "FP32 parity", result["parity_count"],
                              "max error", result["parity_max_abs"], flush=True)
                        del assets
                    report = compare(plan, scores, temperatures)
                    self.assertEqual(report["independent_test"], "locked")
                    self.assertEqual(report["paired"]["farms"], 8)
                    json.dumps(report, allow_nan=False)
        self.assertFalse(APPROVED or JOBS or any(RELEASES.values()))
