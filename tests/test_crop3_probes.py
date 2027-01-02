from unittest import TestCase
from unittest.mock import patch
import numpy as np
from PIL import Image

from training.crop3_benchmark import Engine, inputs, labels, probability
from training.crop3_models import asset
from training.crop3_sources import bounded


class ProbeTests(TestCase):
    def test_preprocess(self):
        im=Image.new("RGB",(401,300),(255,0,0))
        a=inputs(im,"dino")
        self.assertEqual(a.shape,(1,3,224,224))
        np.testing.assert_allclose(a[0,:,0,0],[(1-.485)/.229,-.456/.224,-.406/.225],rtol=1e-6)
        self.assertEqual(inputs(im,"mobile").shape,(1,160,160,3))
        self.assertEqual(inputs(im,"maize8").shape,(1,224,224,3))
        np.testing.assert_allclose(inputs(im,"fasal")[0,:,0,0],[1,0,0])
        np.testing.assert_allclose(probability(np.array([1000.,1000.])),[.5,.5])

    def test_invalid_output(self):
        e=object.__new__(Engine)
        e.names=labels("maize")
        e.key="maize"
        e.input="input"
        e.output="dense"
        im=Image.new("RGB",(224,224))
        from unittest.mock import Mock
        e.session=Mock()
        for value in [np.ones((1,4)),np.array([[np.nan]*5]),np.ones((1,5))]:
            e.session.run.return_value=[value]
            with self.assertRaises(ValueError):
                e(im)

    def test_changed_range_and_graph(self):
        with patch("requests.get") as get:
            get.return_value.__enter__.return_value.status_code=200
            with self.assertRaises(ValueError):
                bounded("https://example.org",10,20,30)
        with patch("training.crop3_models.ROOT") as root:
            root.__truediv__.return_value.is_symlink.return_value=True
            with self.assertRaises(ValueError):
                asset("maize")
