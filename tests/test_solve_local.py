import io
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import solve_local


class LocalSolverOutputTests(unittest.TestCase):
    def test_unstructured_output_requires_explicit_raw_mode(self):
        generated = "Let a = 2m and b = 2n.\nThe remaining argument is incomplete."
        for raw_mode in (False, True):
            with self.subTest(raw_mode=raw_mode), tempfile.TemporaryDirectory() as directory:
                output_path = Path(directory) / "response.txt"
                argv = ["solve_local.py", "--problem", "Prove the claim.",
                        "--raw-output", str(output_path)]
                if raw_mode:
                    argv.append("--raw")
                stdout, stderr = io.StringIO(), io.StringIO()
                with patch("sys.argv", argv), patch.object(solve_local, "generate", return_value=generated):
                    with redirect_stdout(stdout), redirect_stderr(stderr):
                        status = solve_local.main()
                self.assertEqual(output_path.read_text(encoding="utf-8"), generated)
                if raw_mode:
                    self.assertEqual(status, 0)
                    self.assertIn("Raw model output (unverified; may be incomplete)", stdout.getvalue())
                    self.assertIn(generated, stdout.getvalue())
                    self.assertEqual(stderr.getvalue(), "")
                else:
                    self.assertEqual(status, 1)
                    self.assertIn("solution start marker", stderr.getvalue())
                    self.assertEqual(stdout.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
