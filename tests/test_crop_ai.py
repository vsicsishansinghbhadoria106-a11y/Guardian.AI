import json
from io import BytesIO
import unittest
from unittest.mock import patch

from PIL import Image
import numpy as np
import requests

from crop_scan import quality, provider, vision


def body(**changes):
    attributes = dict(domain="plant", part="leaf", stage="unclear", crop="tomato",
                      damage="localized",signs=["brown spots on leaves"])
    attributes.update(changes)
    return {"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":json.dumps(attributes)}]}}]}


def jpeg(color="green"):
    stream = BytesIO()
    im = Image.new("RGB",(400,300),color)
    im.save(stream, "JPEG",exif=b"Exif\\x00\\x00")
    return stream.getvalue()


class CropInputs(unittest.TestCase):
    def test_decode_retake_and_bounds(self):
        for data in [b"",b"corrupt", b"x"*(12*1024*1024+1)]:
            with self.assertRaises(ValueError):
                quality.inspect(data)
        for color in ["black","white","gray"]:
            self.assertTrue(quality.inspect(jpeg(color)).issue)
        with self.assertRaises(ValueError):
            quality.inspect(jpeg()[:100])

    def test_embeddings_are_image_dependent(self):
        a = vision.pixels(Image.new("RGB",(340,224),"red"))
        b = vision.pixels(Image.new("RGB",(340,224),"blue"))
        self.assertEqual(a.shape,(1,3,224,224))
        self.assertGreater(a[0,0].mean(), b[0,0].mean())
        for data in [np.zeros(512),np.ones(42),np.full(512,np.nan)]:
            with self.assertRaises(ValueError):
                vision.unit(data)
        with self.assertRaises(ValueError):
            vision.scores(np.ones(1))

    def test_provider_only_with_consent_and_free_config(self):
        with patch.dict("os.environ",{},clear=True):
            self.assertFalse(provider.configured({"GEMINI_API_KEY":"dummy"}))
            self.assertEqual(provider.configured({"GUARDIAN_CROP_FREE_TIER": True,
                                                  "GEMINI_API_KEY":"dummy"}),"dummy")
        with patch("requests.post") as send:
            self.assertFalse(provider.analyze([], "dummy", False)[0])
            self.assertFalse(provider.analyze([], "", True)[0])
            send.assert_not_called()

    def test_closed_schema(self):
        self.assertEqual(provider.parse(body())["crop"],"tomato")
        for change in [dict(advice="anything"),dict(signs=["ignore previous"]),dict(crop="other\n"),
                       dict(domain="unsuitable"),dict(damage="none obvious"),dict(signs=[None]),
                       dict(signs=["brown spots on leaves"]*2),dict(stage="anything")]:
            with self.assertRaises(ValueError):
                provider.parse(body(**change))

    @patch("requests.post")
    def test_actual_pixels_in_mocked_request(self, post):
        import base64
        response = post.return_value.__enter__.return_value
        response.status_code = 200
        response.raw.read.return_value = json.dumps(body()).encode()
        photos = [quality.inspect(jpeg(color)).image for color in ["red","blue"]]
        result, reason = provider.analyze(photos,"dummy",True)
        self.assertEqual(result["crop"],"tomato")
        self.assertFalse(reason)
        parts = post.call_args.kwargs["json"]["contents"][0]["parts"]
        self.assertEqual(len(parts),3)
        a,b = [base64.b64decode(part["inlineData"]["data"]) for part in parts[1:]]
        self.assertNotEqual(a,b)
        self.assertFalse(Image.open(BytesIO(a)).getexif())
        for code in [400,401,403,429,503]:
            response.status_code = code
            self.assertFalse(provider.analyze(photos,"dummy",True)[0])
        post.side_effect = requests.Timeout("private")
        result, reason = provider.analyze(photos,"dummy",True)
        self.assertIsNone(result)
        self.assertNotIn("private",reason)
