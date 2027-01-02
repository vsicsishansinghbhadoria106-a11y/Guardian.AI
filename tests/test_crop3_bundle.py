from pathlib import Path
from tempfile import TemporaryDirectory
import importlib.util
import json
import unittest
from zipfile import ZipFile

import numpy as np

from training import crop3_bundle as b
from training.crop3_aux import LABELS
from training.crop3_field import PINS


class BundleChecks(unittest.TestCase):
    def test_reject_unexpected_path(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"bad.zip"
            with ZipFile(path,"w") as z:
                z.writestr("../name",b"unsafe")
            with self.assertRaises(ValueError):
                b.install(path,Path(tmp)/"store")
            self.assertFalse((Path(tmp)/"name").exists())

    def test_reject_contracts(self):
        self.assertEqual(list(b.LABELS),LABELS)
        pins=[pin for values in PINS.values() for pin in values.values()]
        self.assertEqual(len(set(pins)),13)
        self.assertTrue(all(len(p)==64 for p in pins))
        for key,value in [("crop_labels.json",LABELS[::-1]),("crop_preprocessing.json",{}),
                          ("crop_calibration.json",{"temperature":0,"threshold":.7,"margin":.1})]:
            with self.subTest(key=key),self.assertRaises(ValueError):
                b.validate(package(overrides={key:b.encode(value)}))

    @unittest.skipUnless(importlib.util.find_spec("onnx"),"requires training environment")
    def test_install_recovery_and_dimensions(self):
        from onnx import helper as h, TensorProto as t
        def graph(dim):
            nodes=[h.make_node("ReduceMean",["x"],["p"],axes=[1,2],keepdims=0),
                   h.make_node("MatMul",["p","w"],["out"])]
            g=h.make_graph(nodes,"fixture",[h.make_tensor_value_info("x",t.FLOAT,[1,160,160,3])],
                            [h.make_tensor_value_info("out",t.FLOAT,[1,dim])],
                            [h.make_tensor("w",t.FLOAT,[3,dim],np.zeros(3*dim))])
            model=h.make_model(g,opset_imports=[h.make_opsetid("",17)],ir_version=9)
            h.set_model_props(model,{"guardian.labels":b.digest(b.encode(LABELS))})
            return model.SerializeToString()
        with self.assertRaisesRegex(ValueError,"dimensions"):
            b.load_graph(graph(3))
        files=package(graph(4))
        with TemporaryDirectory() as tmp:
            def archive(name,parts):
                path=Path(tmp)/name
                with ZipFile(path,"w") as z:
                    for key,value in parts.items():
                        z.writestr(key,value)
                return path
            root=Path(tmp)/"store"
            a=b.install(archive("a.zip",files),root)
            with self.assertRaises(ValueError):
                b.install(None,root)
            other=package(graph(4),{"model_card.md":b"test2"})
            second=b.install(archive("b.zip",other),root)
            self.assertNotEqual(a,second)
            other["crop_model.onnx"]=b"bad"
            with self.assertRaises(ValueError):
                b.install(archive("c.zip",other),root)
            self.assertEqual(json.loads((root/"selection.json").read_bytes())["active"],second)
            self.assertEqual(b.install(None,root),a)
            model=b.Imported(root)
            from PIL import Image
            self.assertEqual(model(Image.new("RGB",(160,160)))[0],[.25]*4)
            (root/second/"crop_labels.json").write_bytes(b"[]")
            with self.assertRaises(ValueError):
                b.install(None,root)


def package(blob=b"placeholder",overrides=None):
    files={k:b"test" for k in b.PAYLOAD}
    files.update({"crop_model.onnx":blob,"crop_labels.json":b.encode(LABELS),
                  "crop_calibration.json":b.encode(dict(temperature=1,threshold=.5,margin=.1)),
                  "crop_preprocessing.json":b.encode(b.image_contract(160)),
                  "parity.json":b.encode([[0]*4]*3),
                  "training_history.json":b.encode([{"epoch":1}]),
                  "evaluation_results.json":b.encode({"labels":LABELS})})
    files.update(overrides or {})
    files[b.META]=b.encode(dict(schema=b.SCHEMA,crop="potato",architecture="MobileNetV3Small",
        output="logits",status="experimental",split_sha256="0"*64,hashes={k:b.digest(v) for k,v in files.items()}))
    return files
