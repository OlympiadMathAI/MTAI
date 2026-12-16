import io
import json
import unittest

from mtai.calculator_tool import request_messages
from mtai.planner_policy import choose, extract, messages, reward
from scripts.planner_soup import _make_reward, _summarize
from scripts.run_planner_rl import training_rows


class PlannerTest(unittest.TestCase):
    def setUp(self):
        self.case = dict(op="+", terms=[17, 46], answer=63, distractor=23)
        self.text = "Target: length\nUse: only the two segments\ncalc(46+17)"

    def test_original_is_identical(self):
        for q in ("Add 37 and 19.", "Prove the assertion."):
            self.assertEqual(messages(q, "original"), request_messages(q))
            self.assertEqual(messages(q, "planned")[-1], {"role": "user", "content": q})
        with self.assertRaises(ValueError):
            messages("X", "wrong")

    def test_outer_format_and_end_required(self):
        def score(text, eos=True):
            return reward(self.case, text, eos=eos, policy="planned")["reward"]
        self.assertEqual(score(self.text), 1.0)
        self.assertEqual(score(self.text, False), 0.0)
        for bad in ("calc(46+17)", self.text.replace("Use:", "Extra:"),
                    self.text.replace("length", "calc(17+46)"),
                    self.text + "\ncalc(17+46)", self.text.replace("46+17","46+17+23-23")):
            self.assertEqual(score(bad), 0.0)
        self.assertEqual(extract("SKIP", "planned"), "SKIP")
        self.assertEqual(extract("calc(17+46)", "original"), "calc(17+46)")

    def test_choose_does_not_replace_on_tie(self):
        for a, b, best in ((7, 7, "original"), (9, 8, "original"), (4, 9, "planned")):
            self.assertEqual(choose(dict(original=a, planned=b)), best)

    def test_training_pool(self):
        rows = [dict(id=f"train-{i}-{variant}", pair=str(i), variant=variant,
                     group=str(i % 6), problem=f"Question {i} {variant}", answer="NEVER SEEN")
                for i in range(96) for variant in ("plain","before","after")]
        chosen = training_rows(rows,"planned")
        self.assertEqual(len(set(r["case"]["pair"] for r in chosen)), 96)
        self.assertEqual([sum(r["case"]["variant"] == v for r in chosen)
                          for v in ("plain","before","after")], [24, 24, 48])
        for item in chosen:
            self.assertNotIn("NEVER SEEN", str(item["messages"]))
        with self.assertRaises(ValueError):
            training_rows(rows[3:], "planned")

    def test_reward_callback_eos_and_group_integrity(self):
        rows = [dict(id="x", policy="original", case=self.case)]
        samples = []
        log = io.StringIO()
        fn = _make_reward(rows, 0, log, samples)
        scores = fn(["calc(46+17)", [{"role":"assistant", "content":"calc(46+17)"}],
                     "calc(46+17+23)", "SKIP"], [[5,0],[5,1],[2,0],[3,0]], [0]*4)
        self.assertEqual(scores, [1.0, 0.0, 0.0, 0.0])
        self.assertEqual([json.loads(line) for line in log.getvalue().splitlines()], samples)
        with self.assertRaises(ValueError):
            fn(["calc(46+17)"], [[5,0,6]], [0])
        full = [dict(s, slot=i) for i in range(96) for s in samples]
        self.assertEqual(_summarize(full)["mixed_groups"],96)
        self.assertEqual(_summarize(full)["mean_reward"],0.25)
        full[0],full[4] = full[4],full[0]
        with self.assertRaises(ValueError):
            _summarize(full)
        with self.assertRaises(ValueError):
            _summarize(full[:-1])
