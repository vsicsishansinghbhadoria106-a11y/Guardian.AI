"""Tiny CPU-only regression for optimizer recovery and frozen normalization. No model downloads."""
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch

import numpy as np
from PIL import Image

from guardian_ml.runtime import digest
from training.cohorts import LABELS, DOMAINS
from training.fit import checkpoint, dump
from training.progressive import tune


@skipUnless(find_spec("tensorflow"), "training environment only")
class ProgressiveTest(TestCase):
    def test_resume(self):
        from tensorflow import keras
        def model(*args):
            i = keras.Input((160, 160, 3))
            x = keras.layers.Rescaling(1/255.)(i)
            x = keras.layers.Conv2D(3, 1, strides=8)(x)
            x = keras.layers.BatchNormalization()(x)
            return keras.Model(i, keras.layers.GlobalAveragePooling2D()(x))

        with TemporaryDirectory() as tmp, patch("training.progressive.encoder", side_effect=model):
            root = Path(tmp)
            data, dest = root/"split", root/"run"
            data.mkdir()
            dest.mkdir()
            dump(dest/"configuration.json", dict(manifest=data.name, backbone="test"))
            rng = np.random.default_rng(12)
            for role in ("train", "validation"):
                rows = []
                for j, label in enumerate(LABELS):
                    file = data / f"{role}{j}.png"
                    Image.fromarray(rng.integers(0,255,(96,96,3), dtype=np.uint8)).save(file)
                    rows.append(dict(path=str(file), sha256=digest(file.read_bytes()), label=label,
                                     domain=DOMAINS[j%3], split=role))
                dump(data/f"{role}.json", rows)
            for head, n in [("mixed",4), ("domain",3)]:
                (dest/head).mkdir()
                checkpoint(dest/head/"weights.npz", kernel=np.zeros((3,n),"float32"), bias=np.zeros(n,"float32"))
            first = tune(data, dest, until=1)
            second = tune(data, dest, until=2)
            self.assertEqual(second[0], first[0])
            self.assertEqual(len(second),2)
            saved = keras.models.load_model(next(dest.glob("progressive-*/epoch-2.keras")))
            self.assertEqual(int(saved.optimizer.iterations.numpy()), 2)
            base = next(l for l in saved.layers if isinstance(l, keras.Model))
            self.assertFalse(next(l for l in base.layers if isinstance(l, keras.layers.BatchNormalization)).trainable)
