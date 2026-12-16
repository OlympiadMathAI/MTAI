"""Exercise the paired wording runner with generated equations and no model dependencies."""

from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from itertools import combinations
import json
from math import gcd
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import call, patch

from scripts import factor_soup, run_identity_format as run, run_planner_rl


def synthetic_splits():
    factors = [(a, b) for a in range(2, 10) for b in range(1, a) if gcd(a, b) == 1]
    pairs = ((a, b, c, d) for (a, b), (c, d) in combinations(factors, 2) if c >= 5)
    splits = {}
    for name, count, flags in (("train", 64, (False, True)), ("probe", 16, (True,)),
                               ("cases", 24, (False,))):
        rows = splits[name] = []
        for i in range(count):
            a, b, c, d = next(pairs)
            for alternate in flags:
                rows.append(dict(id=f"synthetic-{name}-{len(rows)}", p=a*c, q=a*d,
                                 r=b*c, s=120+i, alternate=alternate))
    return splits


class IdentityFormatInputTests(TestCase):
    def setUp(self):
        self.splits = synthetic_splits()

    def test_paired_training_and_separate_single_wording_splits(self):
        run.check_splits(self.splits)
        self.assertEqual({k: len(v) for k, v in self.splits.items()},
                         {"train": 128, "probe": 16, "cases": 24})
        for split, change in (("train", dict(alternate=True)), ("train", dict(s=300)),
                              ("probe", dict(alternate=False)), ("cases", dict(alternate=True)),
                              ("cases", dict(alternate=0)), ("train", dict(answer="leaked")),
                              ("probe", dict(id=self.splits["train"][0]["id"])),
                              ("cases", dict(p=0))):
            invalid = deepcopy(self.splits)
            invalid[split][0].update(change)
            with self.subTest(split=split, change=change), self.assertRaises(ValueError):
                run.check_splits(invalid)

    def test_missing_extra_and_repeated_family(self):
        train = self.splits["train"]
        for invalid in (dict(self.splits, other=[]), dict(self.splits, train=train[:-1]),
                        {k: self.splits[k] for k in ("probe", "train")}):
            with self.assertRaises(ValueError):
                run.check_splits(invalid)
        source = train[0]
        for q, r in ((source["q"], source["r"]), (source["r"], source["q"])):
            invalid = deepcopy(self.splits)
            invalid["cases"][0].update(p=source["p"], q=q, r=r, s=500)
            with self.assertRaisesRegex(ValueError, "family"):
                run.check_splits(invalid)

    def test_evaluation_uses_five_distinct_prompts_per_equation(self):
        cases = self.splits["cases"]
        with patch.object(run.task, "solution", side_effect=AssertionError("Unexpected answer lookup")):
            items = run.evaluation_inputs(cases)
        self.assertEqual(len(items), 120)
        self.assertEqual(len({chat[-1]["content"] for _, chat in items}), 120)
        for i, case in enumerate(cases):
            system, ordinary = run.task.messages(case)
            for form, (uid, chat) in zip(run.FORMATS, items[i*5:i*5+5], strict=True):
                self.assertEqual(uid, case["id"] + "-" + form)
                self.assertEqual(chat, [system, dict(role="user", content=run.render(case, form))])
                self.assertEqual(run.normalize(chat[-1]["content"]), ordinary["content"])
                self.assertNotIn(case["id"], str(chat))
        with self.assertRaises(ValueError):
            run.evaluation_inputs([cases[0], dict(cases[0], id="other")])
        with patch.object(run, "normalize", return_value="different equation"), self.assertRaises(ValueError):
            run.evaluation_inputs(cases)


class IdentityFormatRunnerTests(TestCase):
    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        self.start, self.out = root / "parent", root / "out"
        self.start.mkdir()
        self.enterContext(redirect_stdout(StringIO()))
        self.enterContext(patch.dict("os.environ", CUDA_VISIBLE_DEVICES="0"))
        self.splits = synthetic_splits()
        manifest = {}
        for key, rows in self.splits.items():
            path = root / (key + ".json")
            path.write_text(json.dumps(rows), encoding="utf-8")
            manifest[path.name] = run.digest(path)
        (root / "inputs.json").write_text(json.dumps(manifest), encoding="utf-8")
        self.receipt = self.start / "pilot-checkpoint.json"
        self.parent = self.adapter(self.start, b"parent", 24)
        self.receipt.write_text(json.dumps(self.parent), encoding="utf-8")
        self.enterContext(patch.multiple(run, ROOT=root, OUT=self.out, START=self.start,
                                        WEIGHTS=self.parent["adapter_sha256"], CONFIG=self.parent["config_sha256"]))
        # record() resolves OUT in the module where it is defined.
        self.enterContext(patch.object(run_planner_rl, "OUT", self.out))
        self.load = self.enterContext(patch.object(run, "load", return_value=("model", "tok")))
        self.generate = self.enterContext(patch.object(run, "generate", return_value={"rows": []}))
        self.sample = self.enterContext(patch.object(run, "sample"))
        self.update = self.enterContext(patch.object(factor_soup, "train"))

    @staticmethod
    def adapter(folder, data, step):
        weights, config = folder / "adapter_model.safetensors", folder / "adapter_config.json"
        weights.write_bytes(data)
        config.write_bytes(b"{}")
        return dict(model=run.BASE, revision=run.REV, step=step,
                    adapter_sha256=run.digest(weights), config_sha256=run.digest(config))

    def stage(self, name):
        with patch.object(run.sys, "argv", ["run_identity_format", name]):
            run.main()

    def test_parent_requires_exact_receipt_and_both_digests(self):
        run.check_start(self.start)
        for key in self.parent:
            self.receipt.write_text(json.dumps(dict(self.parent, **{key: "changed"})), encoding="utf-8")
            with self.subTest(key=key), self.assertRaises(ValueError):
                run.check_start(self.start)
        self.receipt.write_text(json.dumps(self.parent), encoding="utf-8")
        for name in ("adapter_model.safetensors", "adapter_config.json"):
            path = self.start / name
            original = path.read_bytes()
            path.write_bytes(original + b" ")
            with self.assertRaises(ValueError):
                self.stage("train")
            path.write_bytes(original)
        self.load.assert_not_called()
        self.update.assert_not_called()

    def test_invalid_runtime_and_changed_inputs_stop_before_loading(self):
        with patch.dict("os.environ", CUDA_VISIBLE_DEVICES="0,1"), self.assertRaises(RuntimeError):
            self.stage("baseline")
        (run.ROOT / "cases.json").write_bytes(b"[]")
        with self.assertRaisesRegex(ValueError, "Frozen inputs"):
            self.stage("train")
        self.load.assert_not_called()
        self.update.assert_not_called()

    def test_training_only_uses_training_rows_and_saves_the_candidate(self):
        candidate = self.out / "adapter"
        candidate.mkdir(parents=True)
        receipt = self.adapter(candidate, b"trained", 32)
        stats = dict(steps=32, optimizer_steps=32, changed_tensors=2, before_sha256=run.START_TENSORS,
                     adapter_sha256=receipt["adapter_sha256"], config_sha256=receipt["config_sha256"])
        self.update.return_value = stats
        self.stage("train")
        rows = self.splits["train"]
        examples = [dict(prompt=run.task.messages(r), answer=run.task.solution(r)) for r in rows]
        self.load.assert_called_once_with(self.start, training=True)
        self.update.assert_called_once_with("model", "tok", examples, self.out, schedule="certificate")
        self.assertEqual(run.read(self.out / "training-ids.json"), [r["id"] for r in rows])
        self.assertEqual(run.read(candidate / "pilot-checkpoint.json"), receipt)
        self.assertEqual(run.read(self.out / "training.json"), stats)
        self.generate.assert_not_called()
        self.sample.assert_not_called()

    def test_rejects_unverified_updates_before_writing_receipt(self):
        candidate = self.out / "adapter"
        candidate.mkdir(parents=True)
        receipt = self.adapter(candidate, b"trained", 32)
        stats = dict(steps=32, optimizer_steps=32, changed_tensors=2, before_sha256=run.START_TENSORS,
                     adapter_sha256=receipt["adapter_sha256"], config_sha256=receipt["config_sha256"])
        for change in (dict(steps=31), dict(optimizer_steps=31), dict(changed_tensors=0),
                       dict(before_sha256="other"), dict(adapter_sha256="wrong"), dict(config_sha256="wrong")):
            self.update.return_value = dict(stats, **change)
            with patch.object(run, "record") as record, self.subTest(change=change), self.assertRaises(ValueError):
                run.train(self.splits["train"])
            self.assertEqual([c.args[0] for c in record.call_args_list], ["training-ids.json"])

    def test_eval_stages_use_identical_inputs_and_only_candidate_samples(self):
        self.stage("baseline")
        self.sample.assert_not_called()
        self.stage("candidate")
        expected = run.evaluation_inputs(self.splits["cases"])
        self.assertEqual(self.load.call_args_list, [call(self.start), call(self.out / "adapter")])
        self.assertEqual(self.generate.call_args_list, [call("model", "tok", expected, 24)] * 2)
        self.sample.assert_called_once_with("model", "tok", self.splits["probe"], run.identity_study())
        self.update.assert_not_called()
        for arm in ("baseline", "candidate"):
            self.assertEqual(run.read(self.out / f"{arm}-test.json"), {"rows": []})
