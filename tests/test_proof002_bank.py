"""No Numina text is needed for admission contract tests."""
import unittest

from mtai.proof_data import encode, sha
from mtai.proof002_bank import admission


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(id="doc", topic="algebra", problem="Prove the displayed identity.",
                        steps=["First line.", "Second line."], origin={"question_type": "proof"})
        self.digest = sha(encode(self.row)[:-1])
        self.first, self.second = [
            dict(id="doc", reviewer=role, digest=self.digest, level=level, prompt="+valid statement",
                 steps=["+argument " + role, "+conclusion"], accepted=True)
            for role, level in (("a", 3), ("b", 4))]

    def test_dual_pass(self):
        self.assertEqual(admission(self.row, self.digest, self.first, self.second)["level"], 3)

    def test_one_rejection_vetoes_including_extra_exercise(self):
        for vote in (dict(self.first, accepted=False, prompt="-solution leaked"),
                     dict(self.first, accepted=False, steps=["-wrong operation", "+conclusion"]),
                     dict(self.first, accepted=False, steps=["+valid", "-appended second task"]),
                     dict(self.first, level=2)):
            self.assertIsNone(admission(self.row, self.digest, vote, self.second))

    def test_corrupt_receipts(self):
        for vote in (dict(self.first, digest="other"), dict(self.first, reviewer="b"),
                     dict(self.first, steps=["+only one"]), dict(self.first, prompt="-wrong")):
            with self.assertRaises(ValueError):
                admission(self.row, self.digest, vote, self.second)
        with self.assertRaises(ValueError):
            admission(dict(self.row, problem="Different"), self.digest, self.first, self.second)
        self.assertIsNone(admission(self.row, self.digest, self.first, dict(self.first, reviewer="b")))
