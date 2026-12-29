import json
import unittest
from unittest.mock import patch

from training.india_tomato_geometry import LABEL, audit, measure


def fixture():
    boxes = [(1, 0, [0, 0, 8, 8]), (1, 0, [0, 0, 8, 8]), (1, 0, [10, 10, 4, 9]),
             (1, 1, [8, 0, 3, 8]), (2, 0, [2, 1, 3, 6]), (2, 1, [4, 3, 4, 3])]
    return dict(categories=[dict(id=0, name=LABEL), dict(id=1, name="miner")],
                images=[dict(id=i, width=160, height=160, file_name=f"{i}.jpg") for i in (1, 2)],
                annotations=[dict(id=i, image_id=k, category_id=c, bbox=b, area=b[2]*b[3], iscrowd=0)
                             for i, (k, c, b) in enumerate(boxes)])


ROLES = {"1.jpg": "train", "2.jpg": "train", "3.jpg": "test"}


class Geometry(unittest.TestCase):
    def test_overlap_unique_boxes_and_strict_pixel_boundaries(self):
        result = measure(fixture(), ROLES)
        self.assertEqual(result["exact_extra_boxes"], {LABEL: 1})
        self.assertEqual(result["late_blight"]["boxes"], 3)
        self.assertEqual(result["late_blight"]["mixed_without_intersection"], 1)
        self.assertEqual(result["late_blight"]["frames_with_intersection"], 1)
        self.assertEqual(result["overlapping_labels"], {"miner": 1})
        self.assertEqual(result["short_side_pixels"]["160"],
                         dict(under_four=1, under_eight=2, any_under_eight=2, all_under_eight=1))
        self.assertEqual(result["short_side_pixels"]["320"]["under_eight"], 1)
        self.assertFalse(result["training_authorized"])
        self.assertNotIn(".jpg", json.dumps(result))

    def test_malformed_annotations_and_evaluation_frame_are_rejected(self):
        for change in (dict(bbox=[0, 0, 0, 0]), dict(bbox=[-1, 0, 8, 8]), dict(area=12),
                       dict(bbox=[159, 0, 8, 8]), dict(bbox=[True, 0, 8, 8]),
                       dict(bbox=[float("nan"), 0, 8, 8]), dict(iscrowd=1)):
            coco = fixture()
            coco["annotations"][0].update(change)
            with self.assertRaises(ValueError):
                measure(coco, ROLES)
        for change in (dict(width=80), dict(file_name="3.jpg")):
            coco = fixture()
            coco["images"][0].update(change)
            with self.assertRaises(ValueError):
                measure(coco, ROLES)

    def test_no_unpinned_or_evaluation_access(self):
        with patch("training.india_tomato_geometry.verify", return_value="bad"), \
                patch("training.india_tomato_geometry.ZipFile") as archive:
            with self.assertRaises(ValueError):
                audit()
            archive.assert_not_called()
        from training.india_tomato_geometry import ARCHIVE_SHA
        members = {
            "split_final/split_assignment_final.csv":
                b"filename,split,group_id,n_boxes\n1.jpg,train,1,4\n2.jpg,train,2,2\n"
                b"3.jpg,test,3,1\n4.jpg,val,4,5\n",
            "final_dataset/train_annotations.json": json.dumps(fixture()).encode(),
        }
        with patch("training.india_tomato_geometry.verify", return_value=ARCHIVE_SHA), \
                patch("training.india_tomato_geometry.ZipFile") as archive:
            archive.return_value.__enter__.return_value.read.side_effect = members.__getitem__
            self.assertEqual(audit()["late_blight"]["frames"], 2)
