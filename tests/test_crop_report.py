from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from PIL import Image
import numpy as np
from crop_scan import provider, assessment, chat, quality, advice, pdf
from crop_scan.assets import ROOT


def photo(n=1):
    image = Image.fromarray(np.random.default_rng(n).integers(0,255,(240,400,3),dtype=np.uint8))
    return quality.Photo(image,"400 x 240 pixels","")


def local(domain=.06, name="tomato", margin=.03):
    return dict(domain=domain,crop=(name,margin),part=("leaf",.01),sign=("brown spots on leaves",.012))


def observation():
    return dict(domain="plant",crop="tomato",part="leaf",stage="unclear",damage="localized",
                signs=["brown spots on leaves","concentric rings"],model=provider.MODEL)


class AssessmentTests(TestCase):
    def setUp(self):
        self.engine = self.enterContext(patch("crop_scan.vision.engine"))
        self.infer = self.engine.return_value
        self.infer.return_value = local()
        self.remote = self.enterContext(patch("crop_scan.provider.analyze",return_value=(observation(),"")))
        self.photo = photo()

    def result(self, *photos, **options):
        return assessment.assess(photos or [self.photo], "unit", True, **options)

    def test_images_new_and_multiple(self):
        result = self.result(self.photo,photo(2))
        self.assertEqual(self.infer.call_count,2)
        self.assertEqual(len(self.remote.call_args.args[0]),2)
        self.assertIn("early blight",result.report.condition)
        self.assertIn("early",result.report.sources)
        self.assertEqual(result.report.severity,"Mild")
        self.assertEqual(result.report.risk,"Moderate")
        self.assertEqual(self.result(spreading=True).report.risk,"High")
        self.assertNotEqual(self.result().report.uid,result.report.uid)

    def test_fail_closed(self):
        self.infer.return_value = local(domain=-.01)
        self.assertFalse(self.result().report)
        self.assertFalse(self.result(replace(self.photo,issue="Too dark")).report)
        self.remote.assert_not_called()
        self.engine.side_effect = ValueError("private")
        self.remote.return_value = None, "Quota reached"
        self.assertIsNone(self.result().report)
        self.assertNotIn("private",self.result().message)

    def test_cloud_and_local_fallback(self):
        self.remote.return_value = None, "Cloud timeout"
        self.assertEqual(self.result().mode,"Local AI analysis")
        self.infer.return_value = local(margin=.001)
        result = assessment.assess([self.photo])
        self.assertEqual(result.report.crop,advice.UNSURE)
        self.assertEqual(result.report.condition,advice.UNSURE)
        self.assertEqual(result.report.risk,advice.UNSURE)
        self.assertEqual(self.remote.call_count,1)
        self.engine.side_effect = OSError()
        self.remote.return_value = observation(),""
        self.assertEqual(self.result().mode,"Cloud AI analysis")

    def test_identity_conflict_and_report_grounding(self):
        self.infer.return_value = local(name="maize")
        r = self.result().report
        self.assertEqual(r.crop,advice.UNSURE)
        self.assertEqual(r.condition,advice.UNSURE)
        self.assertNotIn("early",r.sources)
        self.assertNotIn("%",str(r.sections()))
        for crop in ("tomato","maize","okra","cotton","brinjal","castor bean"):
            for sign in provider.OPTIONS:
                data = advice.review(crop,[sign],False,False)
                for ref in data[-1]:
                    self.assertTrue(advice.SOURCES[ref].url.startswith("https://"))
        self.assertEqual(advice.review("tomato",["yellowing leaves"],False,False)[0],advice.UNSURE)

    def test_chat_evidence_only(self):
        r = self.result().report
        self.assertIn(r.condition,chat.reply("What disease is affecting my crop?",r))
        self.assertIn("phailna",chat.reply("Kya ye bimari dusre plants mein fail sakti hai?",r))
        self.assertIn("Google",chat.reply("privacy",r))
        self.assertIn("मिट्टी",chat.reply("खाद कितनी चाहिए?",r))
        self.assertIn(r.action,chat.reply("What should I do immediately?",r))
        self.assertIn(r.prevention,chat.reply("How can I prevent this?",r))
        self.assertIsNone(chat.reply("snake bite what should I do",r))
        self.assertIsNone(chat.reply("What is the capital of Brazil?",r))

    def test_pdf_mismatch_and_validity(self):
        r = self.result().report
        with self.assertRaises(ValueError):
            pdf.render(r,[])
        if not (ROOT/"Noto.ttf").exists():
            with self.assertRaises(OSError):
                pdf.render(r,[self.photo.image])
            return
        raw = pdf.render(r,[self.photo.image])
        self.assertTrue(raw.startswith(b"%PDF"))
        self.assertIn(b"%%EOF",raw)
        self.assertEqual(self.remote.call_count,1)
