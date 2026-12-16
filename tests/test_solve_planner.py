from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from scripts import solve_planner as cli


class PlannerSolverTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.writer, self.planner = self.root / "writer", self.root / "planner"
        self.out = self.root / "result"
        self.problem = "A box has 5 red balls and 3 blue balls. How many balls are inside?"
        for path, step in ((self.writer, 14), (self.planner, 24)):
            path.mkdir()
            weights = path / "adapter_model.safetensors"
            weights.write_bytes(path.name.encode())
            config = path / "adapter_config.json"
            cli.save_json(config, dict(base_model_name_or_path=cli.MODEL, revision=cli.REVISION,
                                       peft_type="LORA", task_type="CAUSAL_LM"))
            cli.save_json(path / "pilot-checkpoint.json", dict(
                step=step, model=cli.MODEL, revision=cli.REVISION,
                adapter_sha256=cli.digest(weights), config_sha256=cli.digest(config)))
        self.writer_hash = cli.digest(self.writer / "adapter_model.safetensors")
        self.model, self.tokenizer = Mock(), Mock()
        self.model.set_adapter.side_effect = self.switch
        self.loader = Mock(return_value=(self.model, self.tokenizer))
        self.generate = Mock(side_effect=self.completion)
        self.raw = "Target: total balls\nUse: both colors count\ncalc(5+3)"
        self.ended = True
        self.calls = []
        for name, value in [("WRITER_SHA256", self.writer_hash), ("load_checkpoint", self.loader),
                            ("batch", self.generate)]:
            p = patch.object(cli, name, value)
            p.start()
            self.addCleanup(p.stop)

    def switch(self, name):
        self.model.get_model_status.return_value = SimpleNamespace(
            enabled=True, active_adapters=[name], merged_adapters=[], trainable_params=0)

    def completion(self, path, model, tokenizer, items, chats, limit):
        self.assertIs(model, self.model)
        self.assertIs(tokenizer, self.tokenizer)
        self.calls.append((model.get_model_status().active_adapters, chats[0], limit))
        if len(self.calls) == 1:
            return [dict(raw=self.raw, eos=self.ended)]
        return [dict(raw="There are 8 balls.", eos=True)]

    def solve(self, **changes):
        args = dict(writer=self.writer, planner=self.planner, policy="planned",
                    problem=self.problem, output=self.out)
        return cli.solve(**{**args, **changes})

    def test_switches_from_planner_to_writer_and_only_forwards_calculation(self):
        result = self.solve(threads=3)
        self.loader.assert_called_once_with(self.writer, result["writer"], 3)
        self.model.load_adapter.assert_called_once_with(
            str(self.planner), adapter_name="planner", is_trainable=False, torch_device="cpu",
            local_files_only=True, strict_adapter_check="error")
        self.assertEqual(self.calls, [
            (["planner"], cli.messages(self.problem, "planned"), 96),
            (["default"], cli.qwen_messages(cli.with_calculation(self.problem, result["calculator"])), 768),
        ])
        self.assertEqual(result["calculator"], {"status": "computed", "expression": "5+3", "value": "8"})
        self.assertNotIn("both colors count", str(self.calls[1]))
        self.assertFalse(result["verified"])
        self.assertTrue(result["solution_eos"])
        self.assertEqual((self.out / "solution.txt").read_text(), "There are 8 balls.")
        self.assertEqual(json.loads((self.out / "result.json").read_bytes()), result)

    def test_disagreement_warns_without_changing_or_verifying_the_answer(self):
        self.generate.side_effect = [[dict(raw=self.raw, eos=True)],
                                     [dict(raw=r"Result \boxed{9}", eos=True)]]
        result = self.solve()
        self.assertIn("writer gave 9", result["warning"])
        self.assertIn("calculator returned 8", result["warning"])
        self.assertEqual(result["solution"], r"Result \boxed{9}")
        self.assertFalse(result["verified"])
        self.assertEqual(json.loads((self.out / "result.json").read_bytes()), result)

    def test_warning_is_limited_to_comparable_completed_integers(self):
        tool = dict(status="computed", value="1200")
        for text in (r"\boxed{+1,200}", r"\boxed{01200}", r"\boxed{a}", r"\boxed{1.5}",
                     r"\boxed{2}\boxed{3}", r"\boxed{12,34}", "No final number"):
            self.assertIsNone(cli.answer_warning(tool, text, True))
        self.assertIsNone(cli.answer_warning(tool, r"\boxed{1}", False))
        self.assertIsNone(cli.answer_warning({"status": "skipped"}, r"\boxed{1}", True))
        self.assertIsNone(cli.answer_warning(dict(tool, value="1/2"), r"\boxed{1}", True))
        self.assertIn("-1200", cli.answer_warning(tool, r"\boxed{-1,200}", True))

    def test_original_policy_request_only_cli(self):
        self.raw = "calc(5+3)"
        stream = StringIO()
        with redirect_stdout(stream):
            code = cli.main(["--writer", str(self.writer), "--planner", str(self.planner),
                             "--policy", "original", "--problem", self.problem,
                             "--output", str(self.out), "--request-only"])
        self.assertEqual(code, 0)
        result = json.loads(stream.getvalue())
        self.assertEqual(self.calls, [(["planner"], cli.messages(self.problem, "original"), 96)])
        self.assertEqual(result["calculator"]["value"], "8")
        self.assertIsNone(result["solution"])
        self.assertFalse((self.out / "solution.txt").exists())
        self.assertEqual((self.out / "calculator-request.txt").read_text(), self.raw)

    def test_skip_malformed_or_truncated_request_leaves_problem_unchanged(self):
        for raw, eos, status in (("SKIP", True, "skipped"), ("calc(5+3)", True, "rejected"),
                                 (self.raw + "\nExtra line", True, "rejected"),
                                 (self.raw, False, "rejected")):
            with self.subTest(raw=raw, eos=eos):
                self.calls.clear()
                self.raw, self.ended = raw, eos
                result = self.solve(output=self.root / f"result-{self.generate.call_count}")
                self.assertEqual(result["calculator"]["status"], status)
                self.assertEqual(self.calls[1], (["default"], cli.qwen_messages(self.problem), 768))

    def test_hash_changes_in_either_adapter_fail_before_loading(self):
        for adapter in (self.writer, self.planner):
            for name in ("adapter_model.safetensors", "adapter_config.json"):
                path = adapter / name
                data = path.read_bytes()
                with self.subTest(adapter=adapter, file=name):
                    path.write_bytes(data + b" ")
                    with self.assertRaises(ValueError):
                        self.solve(request_only=True)
                    path.write_bytes(data)
        self.loader.assert_not_called()

    def test_mismatched_revision_and_non_switchable_weights_fail(self):
        f = self.planner / "adapter_config.json"
        original = json.loads(f.read_bytes())
        receipt = self.planner / "pilot-checkpoint.json"
        for change in (dict(revision="other"), dict(bias="all"), dict(modules_to_save=["lm_head"])):
            cli.save_json(f, {**original, **change})
            cli.save_json(receipt, {**json.loads(receipt.read_bytes()), "config_sha256": cli.digest(f)})
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.solve()
        self.loader.assert_not_called()

    def test_rejects_role_reversal_or_invalid_inputs(self):
        for args in ({"writer": self.planner}, {"problem": "  "}, {"threads": 0},
                     {"policy": "unknown"}, {"output": self.writer}):
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.solve(**args)
        self.loader.assert_not_called()

    def test_merged_or_wrong_adapter_cannot_generate(self):
        self.model.set_adapter.side_effect = None
        for active, merged in [(["planner"], ["planner"]), (["default"], []), (["default", "planner"], [])]:
            self.model.get_model_status.return_value = SimpleNamespace(
                enabled=True, active_adapters=active, merged_adapters=merged, trainable_params=0)
            with self.subTest(active=active, merged=merged), self.assertRaises(RuntimeError):
                self.solve(output=self.root / f"attempt-{self.loader.call_count}")
        self.generate.assert_not_called()
