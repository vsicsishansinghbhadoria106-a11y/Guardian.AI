import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from test_india_policy import digest, fixture, pin
from training import india_jobs as jobs
from training.india_partition import propose
from training.india_policy import audit, GROUPS
from training.india_runner import package, run


def inputs(plan):
    return dict(domain=plan["domain"], labels=plan["labels"], sources=plan["sources"],
                originals=[{k:v for k,v in r.items() if k!="split"} for r in plan["rows"] if r["split"]!="locked"],
                reserve=[{k:v for k,v in r.items() if k!="split"} for r in plan["rows"] if r["split"]=="locked"])


def groups(domain):
    cfg = inputs(fixture(domain))
    source = cfg["sources"]
    if domain == "crop":
        source["paper"] = dict(source["sample"], collection="paper", setting="controlled")
    labels = cfg["labels"]
    originals = []
    for j in range(20):
        for i, label in enumerate(labels):
            tag = domain+str(j)+"-"+str(i)
            item = dict(cfg["originals"][i], label=label, sha256=digest(tag),
                        pixels=digest(tag+"p"), dhash=digest(tag+"d")[:16])
            for key in GROUPS[domain]:
                item[key] = digest(key+(str(j) if key in ("farm","site","observer") else tag))
            if domain == "crop" and j<4:
                item["source"] = "paper"
            originals.append(item)
    cfg["originals"] = originals
    return cfg


class IndiaJobs(unittest.TestCase):
    def test_no_unreviewed_training_or_clinical_transfer(self):
        with patch("training.india_runner.download") as fetch:
            for domain in GROUPS:
                self.assertFalse(run(domain, None, None, cloud=True)["ready"])
            fetch.assert_not_called()
        for domain in ("skin", "oral"):
            with patch.object(jobs, "JOBS", {domain:dict(colab_permitted=True,reviewed=True)}):
                self.assertFalse(jobs.readiness(domain)["ready"])

    def test_grouped_assignment_all_models(self):
        for domain in GROUPS:
            cfg = groups(domain)
            plan = propose(**cfg)
            with pin(plan):
                summary = audit(plan)
                self.assertEqual(summary["groups"]["locked"], 1)
            cfg["originals"].reverse()
            self.assertEqual(plan, propose(**cfg))
            cfg["reserve"][0]["label"] = "leak"
            with self.assertRaisesRegex(ValueError, "reserve"):
                propose(**cfg)

    def test_cannot_break_groups_or_infer_test(self):
        cfg = groups("skin")
        for r in cfg["originals"]:
            r["site"] = digest(1)
        with self.assertRaisesRegex(ValueError, "independent"):
            propose(**cfg)
        cfg = groups("reptile")
        cfg["reserve"].clear()
        with self.assertRaisesRegex(ValueError, "reserve"):
            propose(**cfg)

    def test_no_hidden_files_or_changed_originals(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = fixture("reptile", root)
            for bad in ("extra", "altered"):
                with ZipFile(root/(bad+".zip"), "w") as out:
                    out.writestr("catalogue.json",json.dumps(inputs(plan)))
                    for r in plan["rows"]:
                        if r["split"] == "locked":
                            continue
                        f = root/r["sha256"]
                        out.writestr("originals/"+f.name, b"bad" if bad=="altered" else f.read_bytes())
                    if bad == "extra":
                        out.writestr("../surprise", b"x")
                target = root/bad
                target.mkdir()
                with patch("training.india_partition.approved_partition", return_value=plan):
                    with self.assertRaisesRegex(ValueError, "Unexpected file|Changed original"):
                        jobs.unpack(root/(bad+".zip"),"reptile",target)
                self.assertFalse(list(target.iterdir()))

    def test_clinical_zip_is_aggregate_only(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp)/"output.zip"
            package("oral", {"n": 33}, None, dest)
            with ZipFile(dest) as z:
                self.assertEqual(z.namelist(), ["aggregate.json"])
            with self.assertRaisesRegex(ValueError, "Clinical"):
                package("skin", {}, None, dest, allow_model=True)
            with self.assertRaises(FileExistsError):
                package("reptile", {}, None, dest)
