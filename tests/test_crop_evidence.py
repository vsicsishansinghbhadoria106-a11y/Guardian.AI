from unittest import TestCase
from unittest.mock import patch

from PIL import Image

from crop_scan import advice, assessment, chat, observations, provider, quality, verification as v


def reading(**options):
    row=dict(surface="injured",spot="undifferentiated spots",pest="absent",
             pattern="absent",focus="well resolved")
    row.update(options)
    return dict(observations.detail(row),model=provider.MODEL)


def observed(crop="tomato",cause="early blight",signs=None,against=(),**options):
    signs = signs if signs is not None else ["brown spots on leaves","concentric rings"]
    row=dict(domain="plant",crop=crop,part="leaf",stage="unclear",appearance="possible disease",
             damage="localized",uncertainty="limited",cues=["leaf shape"],signs=signs,
             need=["sharper close-up"],candidates=[dict(cause=cause,support=signs,against=list(against))] if cause else [])
    row.update(options)
    return dict(observations.validate(row),model=provider.ACTIVE)


class ReviewTests(TestCase):
    def evaluate(self, row, detail=None, count=1, spreading=False):
        ph=quality.Photo(Image.new("RGB",(300,400)),"test","")
        local=dict(crop=("tomato",.001),domain=.06,part=("leaf",.03),sign=("holes in leaves",.003))
        with patch("crop_scan.vision.engine",return_value=lambda _:local), patch(
                "crop_scan.provider.analyze",side_effect=[(row,""),(detail,"Cloud timeout" if not detail else "")]) as api:
            result=assessment.assess([ph]*count,"unit",True,spreading)
            self.assertEqual(api.call_count,2)
            self.assertTrue(api.call_args.kwargs["detail"])
            self.assertEqual(len(api.call_args.args[0]), count)
            return result.report

    def test_identity_check_and_service_failure(self):
        ph=quality.Photo(Image.new("RGB",(300,400)),"test","")
        local=dict(crop=("tomato",.001),domain=.06,part=("leaf",.03),sign=("holes in leaves",.003))
        first=observed(uncertainty="substantial")
        old=dict(domain="plant",crop="potato",part="leaf",stage="unclear",damage="localized",
                 signs=["brown spots on leaves"],model=provider.MODEL)
        for responses in [[(first,""),(old,""),(reading(),"")],[(None,"Cloud unavailable"),(old,"")]]:
            with patch("crop_scan.vision.engine",return_value=lambda _:local), patch(
                    "crop_scan.provider.analyze",side_effect=responses) as api:
                result=assessment.assess([ph],"unit",True)
                self.assertEqual(result.report.crop,"potato")
                self.assertEqual(api.call_count,len(responses))
        self.assertFalse(provider.needs_identity(None,"Quota or rate limit reached"))
        self.assertFalse(provider.needs_identity(None,"Invalid credentials"))

    def test_host_sign_and_counterevidence(self):
        self.assertEqual(self.evaluate(observed()).ranked,("early blight",))
        for row in [observed("maize"),observed(signs=["brown spots on leaves"]),
                    observed(against=["no diagnostic rings"]),observed(part="pod"),
                    observed(uncertainty="insufficient"),observed(against=["background only"])]:
            report=self.evaluate(row)
            self.assertFalse(report.ranked)
            self.assertEqual(report.condition,advice.UNSURE)
        self.assertFalse(self.evaluate(observed(),reading(spot="absent")).ranked)
        self.assertEqual(self.evaluate(observed(),spreading=True).risk,"High")

    def test_bounded_second_reading(self):
        for change in [dict(surface="clear"),dict(spot="spray"),dict(extra="claim")]:
            with self.assertRaises(ValueError):
                reading(**change)
        row=observed("brinjal",None,["brown spots on leaves"])
        detail=reading(spot="angular grey centred lesions")
        report=self.evaluate(row,detail,2)
        self.assertEqual(report.ranked,("Cercospora leaf spot",))
        self.assertIn("brinjal",report.sources)
        self.assertIn("grey",report.reasoning)
        self.assertIn(report.reasoning,chat.reply("why?",report))
        self.assertIn(report.requests,chat.reply("Which photo next?",report))
        self.assertFalse(self.evaluate(observed("cotton",None,["brown spots on leaves"]),detail).ranked)
        self.assertFalse(self.evaluate(observed("brinjal",None,["holes in leaves"]),detail).ranked)

    def test_pests_and_nutrients(self):
        for crop,cause,signs in [
            ("tomato","leaf miner",["winding trails on leaves"]),
            ("brinjal","aphids",["clusters of soft-bodied insects","curled leaves"]),
            ("okra","yellow vein mosaic",["mottled leaves","yellow vein network"]),
            ("maize","magnesium deficiency",["interveinal yellowing","older leaves affected","veins remain green"]),
            ("cotton","Alternaria leaf spot",["concentric rings","brown spots on leaves"])]:
            r=self.evaluate(observed(crop,cause,signs))
            self.assertIn(cause,r.ranked)
            self.assertTrue(set(r.sources)<=set(advice.SOURCES))
            self.assertNotIn("%",r.reasoning)
        for cause in ("cutworm","aphids","whitefly","other or unknown"):
            self.assertFalse(self.evaluate(observed("okra",cause,["holes in leaves"])).ranked)
        self.assertFalse(self.evaluate(observed("maize","magnesium deficiency",["interveinal yellowing"])).ranked)

    def test_visible_normal_minor_uncertain(self):
        row=observed("okra",None,["healthy central tissue"],appearance="normal",damage="none obvious")
        self.assertEqual(self.evaluate(row,reading(surface="clear",spot="absent")).health,v.NORMAL)
        self.assertEqual(self.evaluate(row,reading()).health,v.UNCLEAR)
        self.assertEqual(self.evaluate(dict(row,signs=["brown spots on leaves"])).health,v.UNCLEAR)
        self.assertEqual(self.evaluate(observed("okra",None,["isolated small blemish"],
                                                appearance="minor cosmetic")).health,v.MINOR)
        self.assertEqual(self.evaluate(observed(),reading(surface="clear",spot="absent")).severity,advice.UNSURE)

    def test_unknown_does_not_imply_mixed_damage(self):
        row=observed("brinjal","other or unknown",["healthy central tissue"],
                     ["normal tissue"],appearance="normal",damage="none obvious")
        report=self.evaluate(row,reading(surface="clear",spot="absent"))
        self.assertEqual(report.health,v.UNCLEAR)
        self.assertNotIn("More than one",report.differential)
        self.assertIn("No distinctive injury",report.differential)
        row=observed("tomato","leaf miner",["winding trails on leaves"],["no clear mines"])
        report=self.evaluate(row,reading(spot="absent",pest="serpentine tunnels within leaf"))
        self.assertFalse(report.ranked)
        self.assertIn("disagree",report.reasoning)

    def test_bean_identity(self):
        for name,pod in v.BEANS.items():
            row=observed(name,None,["holes in leaves"],cues=["trifoliate leaves"])
            self.assertEqual(self.evaluate(row).crop,advice.UNSURE)
            self.assertIn("pod",self.evaluate(row).requests)
            self.assertEqual(self.evaluate(dict(row,part="whole plant",cues=[pod,"flowers"]),count=2).crop,name)
            self.assertEqual(self.evaluate(dict(row,part="whole plant",cues=[*v.BEANS.values(),"flowers"])).crop,advice.UNSURE)
