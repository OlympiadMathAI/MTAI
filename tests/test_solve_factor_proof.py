import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from mtai.factor_proof import solution
from scripts import solve_factor_proof as cli
from scripts.run_factor_proof import check

CASE = dict(id="demo", p=6, q=4, r=3, s=33, L=1, M=1, alternate=False)


class FactorProofCLITests(TestCase):
    def test_render_all_pairs(self):
        raw = solution(CASE)
        result = cli.explain(CASE, raw, True)
        self.assertIn("(2x - 1)(3y - 2) = 35", result)
        self.assertIn("(1, 35), (5, 7), (7, 5), (35, 1)", result)
        self.assertIn("The solutions are (3, 3), (18, 1).", result)
        empty = dict(CASE, L=4, M=2)
        self.assertIn("No ordered pair", cli.explain(empty, solution(empty), True))
        for raw, eos in [(raw, False), (raw.splitlines()[0], True), (solution(empty), True)]:
            with self.assertRaises(ValueError):
                cli.explain(CASE, raw, eos)

    def test_rows_have_no_extra_fields(self):
        check([CASE], 1)
        for rows in ([dict(CASE, answer=solution(CASE))], [CASE, CASE], [dict(CASE, alternate=0)]):
            with self.assertRaises(ValueError):
                check(rows, len(rows))

    def test_abstains_on_incorrect_certificate_and_refuses_overwrite(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            adapter = folder / "adapter"
            output = folder / "out"
            with patch.object(cli, "verify", return_value={"step": 32}), \
                    patch.object(cli, "load_checkpoint", return_value=(None, None)), \
                    patch.object(cli, "batch", return_value=[dict(raw="F 1 1 1 1 1", eos=True)]):
                result = cli.solve(CASE, adapter, output, 1)
                self.assertIsNone(result["rendered_proof"])
                self.assertFalse(result["checks"]["valid"])
                self.assertEqual(json.loads((output/"result.json").read_bytes()), result)
                with self.assertRaises(ValueError):
                    cli.solve(CASE, adapter, output, 1)
                with self.assertRaises(ValueError):
                    cli.solve(dict(CASE, M=5), adapter, folder / "second", 1)
