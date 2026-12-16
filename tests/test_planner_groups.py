"""Synthetic checks for the offline planner rollout audit."""

import unittest

from scripts.audit_planner_groups import EOS, MAX_TOKENS, audit
from scripts.run_planner_rl import training_rows


def fixture(policy="original"):
    train = [
        dict(id=f"train-{i}-{variant}", group=str(i // 16), pair=str(i),
             variant=variant, problem="Add three and six.", op="+", terms=[3, 6],
             answer=9, distractor=None if variant == "plain" else 4)
        for i in range(96) for variant in ("plain", "before", "after")
    ]
    selected = training_rows(train, policy)
    prefix = "Target: total\nUse: add\n" if policy == "planned" else ""
    rows = [
        dict(id=item["id"], slot=i, policy=policy, step=1 + i // 4, tokens=[7, EOS],
             raw=prefix + "calc(3+6)", eos=True, reward=1.0)
        for i, item in enumerate(selected) for _ in range(4)
    ]
    return train, rows


class PlannerGroupTests(unittest.TestCase):
    def test_mixed_groups_and_disjoint_outcomes(self):
        train, rows = fixture()
        rows[1].update(raw="calc(3+6+4)", reward=0)
        rows[2].update(raw="calc(9)", reward=0)
        rows[3].update(raw="SKIP", reward=0)
        rows[4].update(raw="calc(3*6)", reward=0)
        rows[5].update(tokens=[7] * MAX_TOKENS, eos=False, reward=0)
        rows[8].update(raw="bad format", reward=0)
        for row in rows[12:16]:
            row.update(raw="calc(4+3)", reward=0)
        rows[:8] = rows[4:8] + rows[:4]  # Group order can differ from slot order.
        self.assertEqual(audit(train, rows), dict(
            policy="original", steps=24, groups=96, samples=384, capped=1,
            rejected_calculation=1, malformed=1, skipped=1, computed=380,
            successful=374, computed_wrong=6, distractor_negatives=5,
            all_zero_groups=1, all_successful_groups=92, mixed_groups=3,
            mixed_noncomputable_only=1, mixed_with_computable_negative=2,
            mixed_with_distractor_negative=1))

    def test_planned_requires_complete_format(self):
        train, rows = fixture("planned")
        rows[0].update(raw="calc(3+6)", reward=0)
        summary = audit(train, rows)
        self.assertEqual(summary["malformed"], 1)
        self.assertEqual(summary["successful"], 383)

    def test_incomplete_duplicate_and_split_groups(self):
        train, rows = fixture()
        for invalid in (rows[:-1], rows[:4] + rows[:4] + rows[8:],
                        rows[:3] + rows[4:8] + rows[3:4] + rows[8:]):
            with self.assertRaises(ValueError):
                audit(train, invalid)

    def test_reject_tampered_samples(self):
        train, rows = fixture()
        for change in (
            dict(id="wrong"), dict(slot=-1), dict(slot=96), dict(slot=False),
            dict(step=2), dict(step=True), dict(policy="unknown"), dict(raw=None),
            dict(eos=1), dict(eos=False), dict(tokens=[7]), dict(tokens=[EOS, EOS]),
            dict(tokens=[7] * MAX_TOKENS + [EOS]), dict(tokens=[7], eos=False),
            dict(reward=True), dict(reward=0), dict(raw="calc(3-6)"),
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                audit(train, [dict(rows[0], **change)] + rows[1:])
        rows[-1]["reward"] = 0
        with self.assertRaisesRegex(ValueError, "Reward mismatch"):
            audit(train, rows)


if __name__ == "__main__":
    unittest.main()
