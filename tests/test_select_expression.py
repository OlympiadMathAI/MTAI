"""Offline CLI tests with real receipt checks and synthetic A/B completions."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import select_expression as cli
from scripts.evaluate_local import digest
from scripts.planner_soup import MODEL, REVISION


class SelectExpressionTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.adapter = self.root / "adapter"
        self.adapter.mkdir()
        self.output = self.root / "results"
        self.weights = self.adapter / "adapter_model.safetensors"
        self.weights.write_bytes(b"fixture")
        self.config = self.adapter / "adapter_config.json"
        cli.save_json(self.config, dict(base_model_name_or_path=MODEL, revision=REVISION,
                                        peft_type="LORA", task_type="CAUSAL_LM"))
        self.receipt = dict(model=MODEL, revision=REVISION, step=96,
                            adapter_sha256=digest(self.weights), config_sha256=digest(self.config))
        self.path = self.adapter / "pilot-checkpoint.json"
        cli.save_json(self.path, self.receipt)
        self.problem = "Divide 7 liters equally between 2 jars. How much per jar?"
        self.args = dict(adapter=self.adapter, output=self.output, problem=self.problem, a="7/2", b="7*2")
        self.loader = self.enterContext(patch.object(cli, "load_checkpoint", return_value=("model", "tok")))
        self.batch = self.enterContext(patch.object(cli, "batch"))

    def respond(self, ab, ba, eos=True):
        self.batch.return_value = [dict(id="AB", raw=ab, eos=True), dict(id="BA", raw=ba, eos=eos)]

    def test_cli_batches_both_orders_and_preserves_roles(self):
        self.respond(" A ", "B\n")
        stream = StringIO()
        with redirect_stdout(stream):
            code = cli.main(["--problem", self.problem, "--a", "7/2", "--b", "7*2",
                             "--adapter", str(self.adapter), "--output", str(self.output)])
        self.assertEqual(code, 0)
        result = json.loads((self.output / "result.json").read_bytes())
        brief = json.loads(stream.getvalue())
        self.assertEqual(brief, dict(status="selected", selection="A", expression="7/2",
                                     value="7/2", reason=None, verified=False, run_dir=str(self.output.resolve())))
        self.assertEqual(brief, {k: result[k] for k in brief})
        self.loader.assert_called_once_with(self.adapter, self.receipt, 5)
        chats = [cli.messages(self.problem, "7/2", "7*2"), cli.messages(self.problem, "7*2", "7/2")]
        self.batch.assert_called_once_with(self.output / "orders.json", "model", "tok",
            [("AB", self.problem), ("BA", self.problem)], chats, 3)
        self.assertEqual([result["orders"][k]["messages"] for k in ("AB", "BA")], chats)
        self.assertEqual(result["orders"]["BA"]["displayed_choice"], "B")
        self.assertEqual(result["orders"]["BA"]["original_choice"], "A")

    def test_pilot_and_second_expression(self):
        cli.save_json(self.path, dict(self.receipt, step=14))
        self.respond("B", "A")
        with patch.multiple(cli, SHA=digest(self.weights), CONFIG=digest(self.config)):
            result = cli.select(**self.args, threads=2)
        self.assertEqual((result["selection"], result["expression"], result["value"]), ("B", "7*2", "14"))
        self.loader.assert_called_once_with(self.adapter, result["selector"], 2)

    def test_same_letter_even_for_equal_values_and_missing_votes_abstain(self):
        for i, (ab, ba, ended, reason) in enumerate((
                ("A", "A", True, "order_disagreement"), ("B", "B", True, "order_disagreement"),
                ("A", "B", False, "invalid_or_incomplete"), ("a", "B", True, "invalid_or_incomplete"),
                ("A", "B.", True, "invalid_or_incomplete"), ("", "", True, "invalid_or_incomplete"))):
            self.respond(ab, ba, ended)
            result = cli.select(**dict(self.args, a="2+2", b="2*2", output=self.root / str(i)))
            self.assertEqual((result["status"], result["reason"]), ("abstained", reason))
            self.assertTrue(all(result[k] is None for k in ("selection", "expression", "value")))
            self.assertFalse(result["verified"])

    def test_bad_inputs_never_load(self):
        for change in (dict(a="7 * 2"), dict(a="4/0"), dict(b="calc(2+2)"), dict(a="8"),
                       dict(problem=" "), dict(threads=0), dict(output=self.adapter)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                cli.select(**dict(self.args, **change))
        self.loader.assert_not_called()

    def test_wrong_checkpoint_or_changed_files_fail_closed(self):
        for step in (14, 24, 96.0):
            cli.save_json(self.path, dict(self.receipt, step=step))
            with self.assertRaises(ValueError):
                cli.select(**self.args)
        cli.save_json(self.path, self.receipt)
        for file in (self.config, self.weights):
            original = file.read_bytes()
            file.write_bytes(original + b" ")
            with self.assertRaises(ValueError):
                cli.select(**self.args)
            file.write_bytes(original)
        self.loader.assert_not_called()

    def test_cli_error_is_not_a_selection(self):
        with redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()) as err:
            code = cli.main(["--problem", self.problem, "--a", "0/0", "--b", "7*2",
                             "--adapter", str(self.adapter), "--output", str(self.output)])
        self.assertEqual((code, out.getvalue()), (1, ""))
        self.assertIn("ERROR", err.getvalue())
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
