from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageOps

from training import india_policy as policy
from training.data import fingerprint, split_hash


def digest(value):
    return sha256(str(value).encode()).hexdigest()


def fixture(domain="crop", root=None):
    labels = list(policy.LABELS) if domain == "crop" else ["one", "two", "__unknown__"]
    sources, rows = {}, []
    for i, role in enumerate(policy.ROLES):
        state, source, scope = ("KA", "fresh", "locked") if role == "locked" else ("MH", "sample", "development")
        src = sources[source] = dict(country="IN", scope=scope, states=[state], collection=source,
            identifier="https://example.invalid/"+source, originals=True,
            research_permitted=True, license="CC-BY-4.0", **{h: digest(h) for h in policy.HASHES})
        if domain == "crop":
            src.update(setting="field")
        if domain == "oral":
            src.update(task="condition")
        if domain in policy.CLINICAL:
            src.update(consent=digest(1), ethics=digest(2))
        for j, name in enumerate(labels if role != "locked" else [None]):
            n = 10*i+j
            row = dict(split=role, source=source, state=state, sha256=digest(n),
                       pixels=digest(-n-1), dhash=digest(n)[:16], review=digest(2),
                       **{g: digest(g+str(n)) for g in policy.GROUPS[domain]})
            if name:
                row["label"] = name
                if root is not None:
                    img = Image.fromarray(np.random.default_rng(n).integers(256, size=(40, 40, 3), dtype=np.uint8))
                    buf = BytesIO()
                    img.save(buf, format="PNG")
                    row["sha256"] = sha256(buf.getvalue()).hexdigest()
                    (root/row["sha256"]).write_bytes(buf.getvalue())
                    row["pixels"], dh = fingerprint(buf)
                    row["dhash"] = f"{dh:016x}"
            rows.append(row)
    return dict(domain=domain, labels=labels, sources=sources, rows=rows)


def pin(plan):
    digest_plan = split_hash(dict(plan, rows=sorted(plan["rows"], key=lambda r: r["sha256"])))
    return patch.object(policy, "APPROVED", {plan["domain"]: digest_plan})


class IndiaPolicy(unittest.TestCase):
    def test_no_self_approval_and_role_pin(self):
        self.assertFalse(policy.APPROVED)
        for domain in policy.GROUPS:
            plan = fixture(domain)
            with self.assertRaisesRegex(ValueError, "pin"):
                policy.audit(plan)
            with pin(plan):
                plan["rows"].reverse()
                result = policy.audit(plan)
                self.assertEqual(result["groups"]["locked"], 1)
                self.assertNotIn("locked", result["development_counts"])
                plan["sources"]["fresh"]["rights"] = digest(9)
                with self.assertRaisesRegex(ValueError, "pin"):
                    policy.audit(plan)

    def test_missing_or_foreign_location_and_permissions(self):
        for key, value in (("states", []), ("states", ["CA"]), ("country", "BR"),
                           ("country", None), ("location", ""), ("originals", False),
                           ("license", "public"), ("research_permitted", 1), ("rights", "unknown"),
                           ("ethics", ""), ("consent", None)):
            plan = fixture("skin")
            plan["sources"]["sample"][key] = value
            with self.subTest(key=key), pin(plan), self.assertRaises(ValueError):
                policy.audit(plan)
        plan = fixture("oral")
        del plan["sources"]["fresh"]["consent"]
        with pin(plan), self.assertRaises(ValueError):
            policy.audit(plan)

    def test_quarantine_even_if_pinned(self):
        for value in ("25384150", "23969986", "barak-Valley", "23969985", "25384149"):
            plan = fixture()
            plan["sources"]["sample"]["identifier"] = "https://doi.org/10.5281/zenodo."+value
            with pin(plan), self.assertRaisesRegex(ValueError, "Quarantined"):
                policy.audit(plan)

    def test_identity_boundaries_and_scope(self):
        for domain, keys in policy.GROUPS.items():
            for field in keys:
                plan = fixture(domain)
                rows = plan["rows"]
                rows[-1][field] = rows[0][field]
                with self.subTest(key=field), pin(plan), self.assertRaisesRegex(ValueError, "Cross-partition"):
                    policy.audit(plan)
        plan = fixture("reptile")
        plan["rows"][-1]["creator"] = plan["rows"][0]["observer"]
        with pin(plan), self.assertRaisesRegex(ValueError, "creator"):
            policy.audit(plan)
        plan = fixture()
        plan["sources"]["fresh"]["collection"] = "sample"
        with pin(plan), self.assertRaisesRegex(ValueError, "reused"):
            policy.audit(plan)

    def test_exact_near_and_protected_labels(self):
        for key in ("sha256", "pixels", "dhash", "label", "path", "state", "source"):
            plan = fixture()
            rows = plan["rows"]
            value = rows[0].get(key, "forbidden")
            rows[-1][key] = f"{int(value,16)^15:016x}" if key == "dhash" else value
            with self.subTest(key=key), pin(plan), self.assertRaises(ValueError):
                policy.audit(plan)
        plan = fixture()
        plan["labels"][:2] = reversed(plan["labels"][:2])
        with pin(plan), self.assertRaisesRegex(ValueError, "order"):
            policy.audit(plan)

    @staticmethod
    def put_view(plan, root, index, operation):
        original = plan["rows"][0]
        with Image.open(root/original["sha256"]) as image:
            buf = BytesIO()
            operation(image).save(buf, format="PNG")
        row = plan["rows"][index]
        row["pixels"], dh = fingerprint(buf)
        row["dhash"] = f"{dh:016x}"
        row["sha256"] = sha256(buf.getvalue()).hexdigest()
        if row["split"] != "locked":
            (root/row["sha256"]).write_bytes(buf.getvalue())

    def test_transformed_copy_crosses_partition_despite_new_fingerprints(self):
        for index, op in [(4, ImageOps.mirror), (8, lambda img: img.transpose(Image.Transpose.ROTATE_90)),
                          (-1, ImageOps.flip)]:
            with self.subTest(index=index), TemporaryDirectory() as tmp:
                root = Path(tmp)
                plan = fixture(root=root)
                self.put_view(plan, root, index, op)
                with pin(plan):
                    policy.audit(plan)  # Distinct SHA, pixels and direct dHash.
                    with self.assertRaisesRegex(ValueError, "Cross-partition transformed"):
                        policy.verify_development(plan, root)

    def test_transformed_copy_cannot_inflate_plant_count_or_change_label(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = fixture(root=root)
            first = plan["rows"][0]
            plan["rows"].append(dict(first, plant=digest("other")))
            self.put_view(plan, root, -1, ImageOps.mirror)
            copy = plan["rows"][-1]
            for plant, label in [(digest("other"), first["label"]), (first["plant"], plan["labels"][1])]:
                copy.update(plant=plant, label=label, parent=digest("second"))
                with pin(plan), self.assertRaisesRegex(ValueError, "Conflicting transformed"):
                    policy.verify_development(plan, root)
            copy["label"] = first["label"]
            with pin(plan):
                self.assertEqual(policy.verify_development(plan, root)["groups"]["train"], 4)

    def test_hash_verification_never_opens_locked_files(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = fixture(root=root)
            with pin(plan):
                policy.verify_development(plan, root)
                (root/plan["rows"][0]["sha256"]).write_bytes(b"modified")
                with self.assertRaisesRegex(ValueError, "Changed original"):
                    policy.verify_development(plan, root)
