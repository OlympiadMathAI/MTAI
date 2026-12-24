"""Synthetic fixtures only. No project prompts or model runs."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from mtai.proof_data import TOPICS, conflicts, encode, fingerprints, reviewed, sha
from mtai.proof_trial import blind, decide, once, resolve, select, thirds, unblind


def fixture(phase):
    questions = {}
    for topic in TOPICS:
        extra = int(topic in ("number_theory", "algebra"))
        counts = [2, 3, 4, 3 + extra] if phase == "dev" else [3, 6, 8, 8]
        for level, count in enumerate(counts, 2):
            for _ in range(count):
                key = str(len(questions))
                questions[key] = dict(topic=topic, level=level, problem="Dummy " + key, steps=["s", "t"])
    return questions


def blank(questions):
    return {key: dict(answer=False, complete=False, style=False) for key in questions}


class ProofAdmission(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(fingerprints("X  １"), fingerprints("X 1"))
        self.assertEqual(fingerprints(r"\left(\dfrac{X}{Z}\right)")[1],
                         fingerprints(r"\frac{x}{z}")[1])
        hits = conflicts({"p": "Prove that a counter with 324 objects has a blue piece."},
                         {"old": "Prove that a counter with 777 objects has a blue piece."})
        self.assertIn("masked-near", {h[0] for h in hits["p"]})
        self.assertEqual(set(conflicts({"a": "Show x.", "b": "SHOW X!"}, {})), {"a", "b"})

    def test_requires_both_votes_for_same_bytes(self):
        row = dict(id="x", topic="algebra", problem="Show an example.", level=2, steps=["a", "b"])
        h = sha(encode(row))
        record = dict(id="x", sha256=h, prompt_ok=True, reason="OK", decision="accept",
                      steps=[dict(ok=True, note="a"), dict(ok=True, note="b")])
        a = {"x": (record, "a")}
        b = deepcopy(record)
        b.update(decision="reject")
        b["steps"][1]["ok"] = False
        rows = {"x": (row, h)}
        self.assertEqual(reviewed(rows, a, {"x": (b, "b")}, "algebra")["x"], [True, False])
        for invalid in [a, {}, {"x": (dict(b, sha256="other"), "b")},
                        {"x": (dict(b, steps=b["steps"][:1]), "b")}]:
            with self.assertRaises(ValueError):
                reviewed(rows, a, invalid, "algebra")

    def test_once(self):
        with TemporaryDirectory() as td:
            path = Path(td) / "lock"
            once(path, {"phase": "locked"})
            with self.assertRaises(FileExistsError):
                once(path, {"phase": "locked"})


class ProofDecision(unittest.TestCase):
    def test_disagreement_and_truncation(self):
        q = fixture("locked")
        arms = ["base", "10"]
        predictions = {a: {i: dict(text="candidate", limited=False) for i in q} for a in arms}
        packet, key = blind(q, predictions, arms, "locked")
        self.assertEqual(len(packet), 200)
        a = {}
        for tag, row in packet.items():
            self.assertEqual(set(row), {"id", "problem", "response", "limited", "reference"})
            a[tag] = dict(id=tag, answer=True, complete=False, style=False, reason="gap", digest=sha(encode(row)))
        b = deepcopy(a)
        tag = next(iter(b))
        b[tag]["complete"] = True
        with self.assertRaises(ValueError):
            resolve(packet, a, b, {})
        result = resolve(packet, a, b, {tag: a[tag]})
        self.assertEqual(len(unblind(q, arms, key, packet, result)["base"]), 100)
        packet[tag]["limited"] = True
        for vote in (a, b):
            vote[tag]["digest"] = sha(encode(packet[tag]))
        with self.assertRaises(ValueError):
            resolve(packet, a, b, {tag: a[tag]})

    def test_selection_and_gates(self):
        schedule = thirds(29)
        self.assertEqual(schedule, [10, 20, 29])
        q = fixture("dev")
        scores = {a: blank(q) for a in ["base", "10", "20", "29"]}
        self.assertEqual(select(q, scores, schedule)["step"], 10)
        for a in ["10", "20", "29"]:
            uid = next(k for k, row in q.items() if row["level"] == (2 if a == "10" else 5))
            scores[a][uid].update(answer=True, complete=True)
        self.assertEqual(select(q, scores, schedule)["step"], 20)
        q = fixture("locked")
        before, after = blank(q), blank(q)
        scores = {"base": before, "20": after}
        self.assertFalse(decide(q, scores, 20)["eligible"])
        for i in range(5):
            after[str(i)].update(answer=True, complete=True)
        decision = decide(q, scores, 20)
        self.assertEqual(decision["paired_p"], "1/32")
        self.assertTrue(decision["eligible"])
        before["6"].update(answer=True, complete=True)
        after["7"].update(answer=True, complete=True)
        self.assertFalse(decide(q, scores, 20)["gates"]["paired_one_sided"])
        before["24"].update(answer=True, complete=True)
        after["49"].update(answer=True, complete=True)
        for i in range(8, 13):
            after[str(i)].update(answer=True, complete=True)
        decision = decide(q, scores, 20)
        self.assertTrue(decision["gates"]["level_5"])
        self.assertTrue(decision["gates"]["paired_one_sided"])
        self.assertFalse(decision["gates"]["algebra_level_5"])
        self.assertFalse(decision["eligible"])
        with self.assertRaises(ValueError):
            decide(q, scores, 10)
