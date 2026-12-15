import unittest

from mtai.finite_rewards import exact_reward
from scripts.audit_pair_rewards import audit_row
from scripts.evaluate_finite_revision import score
from scripts.replay_pair_repair import replay


class FiniteRewards(unittest.TestCase):
    def test_raw_reward_cannot_be_earned_by_a_repair(self):
        case = {"kind": "pairs", "params": [6, 2, 2]}
        for text, raw, accepted in (
            ("[[3,2],[2,3]]", 1, 1),
            ("[[3,2]]", 0, 1),
            ("[[3,2],[2,3],[2,3]]", 0, 1),
            ("[[2,3],[1,6],[3,3]]", 0, 1),
            ("[[3,3]]", 0, 0),
            ("[]", 0, 0),
            ("not a list", 0, 0),
        ):
            with self.subTest(text=text):
                draft = {"text": text, "eos": True}
                draft["check"] = score(case, draft)
                saved = {"case": case, **replay(case, draft)}
                group, counts = audit_row(case, draft, saved)
                self.assertEqual(group, "nonempty")
                self.assertEqual(counts["raw_reward"], raw)
                self.assertEqual(counts["accepted"], accepted)
                self.assertEqual(counts["extra_credit_if_repaired"], accepted - raw)
                with self.assertRaisesRegex(ValueError, "differs"):
                    audit_row(case, draft, dict(saved, case={"kind": "pairs", "params": [21, 4, 4]}))

    def test_stop_required_and_other_task_families(self):
        for kind, params, text in (
            ("iterate", (10, 2), "[8,7]"),
            ("minimum", (4,), "[6,1,1]"),
            ("pairs", (21, 4, 4), "[]"),
        ):
            self.assertEqual(exact_reward(kind, params, text, eos=True), 1)
            self.assertEqual(exact_reward(kind, params, text, eos=False), 0)
            self.assertEqual(exact_reward(kind, params, "[0]", eos=True), 0)
        with self.assertRaises(TypeError):
            exact_reward("minimum", (4,), "[6,1,1]", eos="False")
