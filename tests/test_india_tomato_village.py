from io import BytesIO
import json
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from training.india_tomato_village import BASE, SPEC, assignments, inspect, review, source, training_counts

HEADER = b"filename,split,group_id,n_boxes\n"
CSV = HEADER + (b"IMG20250101120100.jpg,train,1,0\nIMG20250101120102.jpg,val,2,6\n"
                b"other.jpg,test,3,1\n")


def catalogue(swap=False, label=b"", count=0):
    data = BytesIO()
    train = ["IMG20250101120100.jpg", "IMG20250101120102.jpg"]
    val = ["IMG20250101120102.jpg", "other.jpg"]
    with ZipFile(data, "w") as z:
        z.writestr("split_final/split_assignment_final.csv",
                   CSV.replace(b",train,1,0", f",train,1,{count}".encode()))
        z.writestr("final_dataset/train/labels/"+train[0][:-4]+".txt", label)
        z.writestr("final_dataset/train_annotations.json", json.dumps({
            "images": [{"id": 1, "file_name": train[0]}],
            "categories": [{"id": 0, "name": "mock"}], "annotations": []}))
        for role, name in zip(("train", "val", "val" if swap else "test"), train+val[-1:]):
            z.writestr("final_dataset/"+role+"/images/"+name, b"fixture" if role == "train" else b"")
    return ZipFile(data)


class VillageReview(unittest.TestCase):
    def test_box_counts_are_not_frame_counts(self):
        names = {"a.jpg":"train", "b.jpg":"train", "c.jpg":"train", "d.jpg":"test"}
        coco = dict(categories=[dict(id=0, name="a"), dict(id=1, name="b")],
                    images=[dict(id=i, file_name=f) for i, f in enumerate(list(names)[:3])],
                    annotations=[dict(id=i, image_id=j, category_id=k) for i,(j,k)
                                 in enumerate([(0,0),(0,0),(1,0),(1,1)])])
        result = training_counts(coco, names)
        self.assertEqual(result["boxes"], {"a":3, "b":1})
        self.assertEqual(result["frames_with_label"], {"a":2, "b":1})
        self.assertEqual(result["frames_with_only_label"], {"a":1})
        self.assertEqual((result["unboxed"], result["multi_label"]), (1,1))
        for change in (dict(image_id=9), dict(category_id=2), dict(id=1)):
            with self.assertRaises(ValueError):
                training_counts(dict(coco, annotations=coco["annotations"]+
                    [dict(dict(id=8,image_id=0,category_id=0), **change)]), names)
        coco["images"][0]["file_name"] = "d.jpg"
        with self.assertRaises(ValueError):
            training_counts(coco, names)

    def test_digest_before_zip_and_evaluation_members_never_read(self):
        with patch("training.india_tomato_village.verify", return_value="mismatch"):
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                review("untrusted.zip")
        with catalogue() as archive, patch.object(archive, "open", wraps=archive.open) as opened:
            inspect(archive)
            for call in opened.call_args_list:
                name = call.args[0]
                path = getattr(name, "filename", name)
                self.assertTrue(path.startswith(("split_final/", "final_dataset/train")), path)

    def test_capture_patterns_count_distinct_training_frames(self):
        names = {"Jaipur_Pots (1).jpg": "train", "IMG20260101120000.jpg": "train",
                 "Jodhpur_Land (2).jpg": "train"}
        result = training_counts(dict(
            categories=[dict(id=2, name="Late blight"), dict(id=3, name="Leaf miner")],
            images=[dict(id=i, file_name=f) for i, f in enumerate(names)],
            annotations=[dict(id=i, image_id=j, category_id=k)
                         for i, (j, k) in enumerate([(0, 2), (0, 2), (1, 2), (1, 3)])]),
            {f.casefold(): role for f, role in names.items()})
        self.assertEqual(result["late_blight_with_leaf_miner"], 1)
        patterns = result["filename_patterns"]
        self.assertEqual(patterns["all"], {"jaipur_pots": 1, "jodhpur_land": 1, "timestamp": 1})
        self.assertEqual(patterns["late_blight"], {"jaipur_pots": 1, "timestamp": 1})
        self.assertEqual(patterns["late_blight_only"], {"jaipur_pots": 1})

    def test_conditions_apply_to_the_exact_release(self):
        version, name, size, digest = SPEC
        url = BASE+str(version)+"/files/"+name+"/content"
        meta = dict(doi="10.5281/zenodo.25513536", access_right="open",
                    license=dict(id="cc-by-nc-4.0"), description="permission of the original authors "
                    "for non-commercial research and publication purposes only 10.1007/s00530-023-01158-y")
        info = dict(key=name, checksum="md5:"+digest, size=size, links=dict(self=url))
        record = dict(id=version, conceptrecid="25513535", metadata=meta, files=[info])
        self.assertEqual(source(record), url)
        for patch in (dict(license={"id": "cc-by-4.0"}), dict(description=""), dict(access_right="closed")):
            with self.assertRaises(ValueError):
                source(dict(record, metadata={**meta, **patch}))
        with self.assertRaises(ValueError):
            source(dict(record, files=[dict(info, checksum="changed")]))

    def test_membership_and_timestamp_evidence_only(self):
        with catalogue() as archive:
            result = inspect(archive)
        self.assertEqual(result["groups"], 3)
        self.assertEqual(result["train_only"]["distinct_sha256"], 1)
        self.assertEqual(result["train_only"]["no_boxes_by_category"], ["mock"])
        self.assertEqual(result["timestamped"], 2)
        self.assertEqual(result["adjacent_pairs"]["2"], {"adjacent": 1, "cross_split": 1})
        self.assertFalse(result["training_authorized"])
        self.assertNotIn("IMG", json.dumps(result))

    def test_no_split_leaks_repeated_sources_or_corrupt_summaries(self):
        for bad in (CSV.replace(b"val,2", b"val,1"), CSV.replace(b"other.jpg", b"other_aug2.jpg"),
                    CSV + b"OTHER.JPG,test,4,2\n", CSV.replace(b"other.jpg", b"../other.jpg")):
            with self.assertRaises(ValueError):
                assignments(bad)
        for args in (dict(swap=True), dict(count=2), dict(label=b"0.0 1 1 1 1"),
                     dict(label=b"3.0 1 1 1 1"), dict(label=b"0.9 1 1 1 1")):
            with catalogue(**args) as archive, self.assertRaises(ValueError):
                inspect(archive)
