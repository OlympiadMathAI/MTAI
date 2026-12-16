"""Synthetic, offline stage and provenance tests for Identity GRPO 007."""

from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from itertools import combinations
from math import gcd
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import call, patch

from mtai.identity_format import FORMATS, normalize
from scripts import identity_soup, run_identity_format, run_identity_grpo as run


def synthetic_splits():
    primitive = [(a, b) for a in range(2, 10) for b in range(1, a) if gcd(a, b) == 1]
    families = ((a, b, c, d) for (a, b), (c, d) in combinations(primitive, 2) if c >= 5)
    splits = {"train": [], "cases": []}
    for i in range(72):
        a, b, c, d = next(families)
        train = i < 48
        for flag in ((False, True) if train else (False,)):
            row = dict(id=f"synthetic-{i}-{int(flag)}", p=a*c, q=a*d, r=b*c, s=200+i, alternate=flag)
            splits["train" if train else "cases"].append(row)
    return splits


class IdentityGRPOTests(TestCase):
    def setUp(self):
        self.splits = synthetic_splits()
        root = Path(self.enterContext(TemporaryDirectory()))
        self.out = root / "out"
        self.start = root / "identity006"
        self.adapter = self.out / "adapter"
        self.parent = dict(model=run.BASE, revision=run.REV, step=32,
                           adapter_sha256=run.WEIGHTS, config_sha256=run.CONFIG)
        self.stats = dict(steps=24, optimizer_steps=24, changed_tensors=224, mixed_groups=8,
                          before_sha256=identity_soup.FORMAT_TENSORS,
                          adapter_sha256="candidate", config_sha256="config")
        self.files = {root / "inputs.json": {"train.json": "train", "cases.json": "cases"},
                      root / "train.json": self.splits["train"], root / "cases.json": self.splits["cases"],
                      self.start / "pilot-checkpoint.json": self.parent}
        self.hashes = {root / "train.json": "train", root / "cases.json": "cases",
                       self.start / "adapter_model.safetensors": run.WEIGHTS,
                       self.start / "adapter_config.json": run.CONFIG,
                       self.adapter / "adapter_model.safetensors": "candidate",
                       self.adapter / "adapter_config.json": "config"}
        self.enterContext(redirect_stdout(StringIO()))
        self.enterContext(patch.dict("os.environ", CUDA_VISIBLE_DEVICES="0"))
        self.enterContext(patch.multiple(run, ROOT=root, OUT=self.out, START=self.start,
                                         read=self.files.__getitem__, digest=self.hashes.__getitem__))
        self.load = self.enterContext(patch.object(run, "load", return_value=("model", "tok")))
        self.generate = self.enterContext(patch.object(run, "generate", side_effect=["before", "after"]))
        self.record = self.enterContext(patch.object(run, "record"))
        self.update = self.enterContext(patch.object(identity_soup, "train", return_value=self.stats))

    def stage(self, name):
        with patch.object(run.sys, "argv", ["run_identity_grpo", name]):
            run.main()

    def test_paired_train_and_disjoint_ordinary_holdout_only(self):
        run.check_splits(self.splits)
        for invalid in (dict(self.splits, probe=[]), {"train": self.splits["train"]},
                        dict(self.splits, train=self.splits["train"][:-2])):
            with self.assertRaises(ValueError):
                run.check_splits(invalid)
        first = self.splits["train"][0]
        for split, change in (("train", dict(alternate=True)), ("train", dict(s=400)),
                              ("cases", dict(id=first["id"])), ("cases", dict(alternate=True)),
                              ("cases", dict(answer="leaked")), ("cases", dict(q=0)),
                              ("cases", dict(p=first["p"], q=first["r"], r=first["q"]))):
            altered = deepcopy(self.splits)
            altered[split][0].update(change)
            with self.subTest(split=split, change=change), self.assertRaises(ValueError):
                run.check_splits(altered)

    def test_stage_guards_run_before_loading(self):
        with patch.dict("os.environ", CUDA_VISIBLE_DEVICES="0,1"), self.assertRaises(RuntimeError):
            self.stage("baseline")
        for key in self.parent:
            receipt = self.start / "pilot-checkpoint.json"
            with patch.dict(self.files, {receipt: dict(self.parent, **{key: "wrong"})}):
                with self.subTest(key=key), self.assertRaises(ValueError):
                    self.stage("train")
        for path in self.hashes:
            if path.parent != self.adapter:
                with patch.dict(self.hashes, {path: "changed"}), self.assertRaises(ValueError):
                    self.stage("candidate")
        self.splits["cases"].pop()
        with self.assertRaises(ValueError):
            self.stage("train")
        self.load.assert_not_called()
        self.update.assert_not_called()
        self.generate.assert_not_called()
        self.record.assert_not_called()

    def test_trains_only_from_format_006_and_records_verified_update(self):
        self.stage("train")
        rows = [dict(id=r["id"], case=r, messages=run.messages(r)) for r in self.splits["train"]]
        self.assertEqual(len(identity_soup._dataset(rows)), 96)
        self.load.assert_called_once_with(self.start, training=True)
        self.update.assert_called_once_with("model", "tok", rows, self.out, parent="identity-format-006")
        self.generate.assert_not_called()
        receipt = dict(model=run.BASE, revision=run.REV, step=24,
                       adapter_sha256="candidate", config_sha256="config")
        self.assertEqual(self.record.call_args_list, [
            call("training-ids.json", [r["id"] for r in rows]),
            call("adapter/pilot-checkpoint.json", receipt), call("training.json", self.stats)])

    def test_rejects_wrong_parent_no_signal_and_incomplete_updates(self):
        for change in (dict(before_sha256=identity_soup.START_TENSORS), dict(mixed_groups=0),
                       dict(changed_tensors=0), dict(steps=23), dict(optimizer_steps=23),
                       dict(adapter_sha256="wrong"), dict(config_sha256="wrong")):
            self.record.reset_mock()
            self.update.return_value = dict(self.stats, **change)
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "Unverified"):
                self.stage("train")
            self.record.assert_called_once_with("training-ids.json", [r["id"] for r in self.splits["train"]])

    def test_both_checkpoints_use_all_five_forms_without_probe(self):
        cases = self.splits["cases"]
        expected = run_identity_format.evaluation_inputs(cases)
        self.assertEqual(len(expected), 120)
        self.assertEqual(len({chat[-1]["content"] for _, chat in expected}), 120)
        self.assertEqual([k for k, _ in expected], [r["id"] + "-" + form for r in cases for form in FORMATS])
        for i, (_, chat) in enumerate(expected):
            self.assertEqual(normalize(chat[-1]["content"]), run.messages(cases[i//5])[-1]["content"])
        with patch.object(run, "sample", create=True) as sample:
            self.stage("baseline")
            self.stage("candidate")
            sample.assert_not_called()
        self.assertEqual(self.load.call_args_list, [call(self.start), call(self.adapter)])
        self.assertEqual(self.generate.call_args_list, [call("model", "tok", expected, 24)] * 2)
        self.assertEqual(self.record.call_args_list, [
            call("baseline-test.json", "before"), call("candidate-test.json", "after")])
        self.update.assert_not_called()
