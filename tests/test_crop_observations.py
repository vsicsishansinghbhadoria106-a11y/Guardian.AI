import json
from unittest import TestCase
from unittest.mock import patch

from PIL import Image

from crop_scan import observations, provider


def candidate():
    return dict(cause="early blight", support=["concentric rings"], against=[])


def sample():
    return dict(domain="plant", crop="tomato", part="leaf", stage="unclear",
                damage="localized", appearance="possible disease", uncertainty="limited",
                cues=["leaf shape"], signs=["concentric rings"], need=["leaf underside"],
                candidates=[candidate()])


def parse(row, version=provider.ACTIVE):
    return provider.parse(dict(modelVersion=version, candidates=[
        dict(finishReason="STOP", content=dict(parts=[dict(text=json.dumps(row))]))]),
        provider.ACTIVE)


class ObservationsTests(TestCase):
    def test_bounded_content(self):
        self.assertEqual(parse(sample())["candidates"], [candidate()])
        for update in [dict(treatment="spray"), dict(crop="fake"), dict(need=["90%"]),
                       dict(candidates=[dict(candidate(), confidence=99)]),
                       dict(candidates=[candidate()]*2), dict(domain="unsuitable"),
                       dict(cues=["extra"]), dict(signs=["user text"]),
                       dict(candidates=[dict(candidate(), against=["citation"])]),
                       dict(candidates=[dict(candidate(), cause="invented")])]:
            with self.subTest(update=update), self.assertRaises(ValueError):
                parse(dict(sample(), **update))
        with self.assertRaises(ValueError):
            parse(sample(), provider.MODEL)

    def test_unobserved_support_or_empty_is_dropped(self):
        for signs in [[], ["brown spots on leaves"]]:
            self.assertFalse(parse(dict(sample(), signs=signs))["candidates"])
        self.assertFalse(parse(dict(sample(), candidates=[dict(candidate(),support=[])]))["candidates"])

    @patch("requests.post")
    def test_consent_model_and_metadata(self, post):
        im = Image.new("RGB",(128,128))
        for key, consent, model in [("",True,provider.ACTIVE),("unit",False,provider.ACTIVE),
                                    ("unit",True,"other")]:
            self.assertIsNone(provider.analyze([im],key,consent,model=model)[0])
        post.assert_not_called()
        post.return_value.__enter__.return_value.status_code=429
        result,reason = provider.analyze([im,im],"unit",True,model=provider.ACTIVE)
        self.assertIsNone(result)
        self.assertIn("Quota", reason)
        self.assertIn(provider.ACTIVE, post.call_args.args[0])
        body = post.call_args.kwargs["json"]
        parts = body["contents"][0]["parts"]
        self.assertEqual(parts[0], {"text":observations.INSTRUCTION})
        self.assertEqual(len(parts),3)
        for part in parts[1:]:
            self.assertEqual(set(part["inlineData"]), {"data","mimeType"})
