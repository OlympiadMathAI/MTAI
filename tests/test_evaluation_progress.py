"""Public chart source selection and fail-closed aggregate validation."""

import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from evaluation_progress_data import EvaluationProgressError, REGISTRY, load_series


class EvaluationProgressTests(unittest.TestCase):
    def setUp(self):
        parent = ROOT / ".cache/tmp/evaluation-progress-tests"
        parent.mkdir(parents=True, exist_ok=True)
        temporary = tempfile.TemporaryDirectory(dir=parent)
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        public = self.root / "docs/evaluations"
        public.mkdir(parents=True)
        self.registry = json.loads((ROOT / REGISTRY).read_text(encoding="utf-8"))
        self.write_json(REGISTRY, self.registry)
        for path in (ROOT / "docs/evaluations").glob("*-results.json"):
            shutil.copyfile(path, public / path.name)
        for row in self.registry["rows"]:
            (self.root / row["report"]).write_text("# Public report fixture\n", encoding="utf-8", newline="\n")

    def write_json(self, relative, value):
        (self.root / relative).write_text(json.dumps(value) + "\n", encoding="utf-8", newline="\n")

    def mutate_document(self, relative, update):
        document = json.loads((self.root / relative).read_text(encoding="utf-8-sig"))
        update(document)
        self.write_json(relative, document)

    def test_all_public_counts_order_and_percentages(self):
        expected = [
            ("report-001-run001", 2, 3, 8),
            ("report-002-run001", 87, 84, 160),
            ("report-002-run002", 87, 61, 160),
            ("report-003-locked", 28, 27, 32),
            ("report-004-locked", 23, 26, 32),
            ("report-005-overall", 122, 135, 173),
            ("report-005-level5", 22, 19, 40),
            ("olympiad-proof-dev-001", 0, 0, 12),
        ]
        rows = load_series(ROOT)
        historical_ids = {item[0] for item in expected}
        self.assertEqual([(r["id"], r["base_correct"], r["candidate_correct"], r["total"])
                          for r in rows if r["id"] in historical_ids], expected)
        keys = {"id", "label", "scope", "candidate_label", "report", "base_correct",
                "candidate_correct", "total", "base_percent", "candidate_percent", "delta_pp"}
        for row in rows:
            self.assertEqual(set(row), keys)
            self.assertAlmostEqual(row["base_percent"], 100 * row["base_correct"] / row["total"])
            self.assertAlmostEqual(row["candidate_percent"], 100 * row["candidate_correct"] / row["total"])
            self.assertAlmostEqual(row["delta_pp"], row["candidate_percent"] - row["base_percent"])
        self.assertLess(next(row["delta_pp"] for row in rows if row["id"] == "report-005-level5"), 0)

    def test_locked_test_rows_ignore_development_scores(self):
        self.mutate_document("docs/evaluations/report-003-results.json", lambda d: d.update(scores={}))
        self.mutate_document("docs/evaluations/report-004-results.json", lambda d: d.update(development={}))
        rows = {r["id"]: r for r in load_series(self.root)}
        self.assertEqual((rows["report-003-locked"]["base_correct"],
                          rows["report-003-locked"]["candidate_correct"]), (28, 27))
        self.assertEqual((rows["report-004-locked"]["base_correct"],
                          rows["report-004-locked"]["candidate_correct"]), (23, 26))

    def test_registered_pointers_supply_live_counts(self):
        self.mutate_document("docs/evaluations/report-001-results.json",
                             lambda d: d["scores"]["run001"].update(solution_correct=4))
        row = load_series(self.root)[0]
        self.assertEqual((row["candidate_correct"], row["candidate_percent"], row["delta_pp"]), (4, 50, 25))

    def test_invalid_counts_are_rejected(self):
        for invalid in (True, False, 3.0, "3", None, -1, 9):
            with self.subTest(invalid=invalid):
                self.mutate_document("docs/evaluations/report-001-results.json",
                                     lambda d: d["scores"]["run001"].update(solution_correct=invalid))
                with self.assertRaises(EvaluationProgressError):
                    load_series(self.root)

    def test_invalid_and_unequal_denominators_are_rejected(self):
        for invalid in (True, 8.0, "8", None, 0, -1, 9):
            with self.subTest(invalid=invalid):
                self.mutate_document("docs/evaluations/report-001-results.json",
                                     lambda d: d["scores"]["run001"].update(total=invalid))
                with self.assertRaises(EvaluationProgressError):
                    load_series(self.root)

    def test_missing_count_path_fails(self):
        self.mutate_document("docs/evaluations/report-001-results.json",
                             lambda d: d["scores"]["run001"].pop("solution_correct"))
        with self.assertRaisesRegex(EvaluationProgressError, "missing JSON Pointer"):
            load_series(self.root)

    def test_pending_top_level_status_fails(self):
        self.mutate_document("docs/evaluations/report-001-results.json", lambda d: d.update(status="pending"))
        with self.assertRaisesRegex(EvaluationProgressError, "only completed results"):
            load_series(self.root)

    def test_pending_locked_test_status_fails(self):
        for report in ("003", "004"):
            relative = f"docs/evaluations/report-{report}-results.json"
            original = json.loads((self.root / relative).read_text(encoding="utf-8-sig"))
            with self.subTest(report=report):
                self.mutate_document(relative, lambda d: d["locked_test"].update(status="pending"))
                with self.assertRaisesRegex(EvaluationProgressError, "/locked_test/status"):
                    load_series(self.root)
            self.write_json(relative, original)

    def test_missing_or_invalid_registry_fails(self):
        path = self.root / REGISTRY
        path.unlink()
        with self.assertRaisesRegex(EvaluationProgressError, "Cannot read public evaluation JSON"):
            load_series(self.root)
        path.write_text("{invalid JSON", encoding="utf-8", newline="\n")
        with self.assertRaises(EvaluationProgressError):
            load_series(self.root)
        for registry in ([], {}, {"schema_version": True, "rows": []},
                         {"schema_version": 2, "rows": []}, {"schema_version": 1, "rows": []},
                         {"schema_version": 1, "rows": [None]}):
            with self.subTest(registry=registry):
                self.write_json(REGISTRY, registry)
                with self.assertRaises(EvaluationProgressError):
                    load_series(self.root)

    def test_duplicate_ids_and_missing_metadata_fail(self):
        duplicate = copy.deepcopy(self.registry)
        duplicate["rows"][1]["id"] = duplicate["rows"][0]["id"]
        self.write_json(REGISTRY, duplicate)
        with self.assertRaisesRegex(EvaluationProgressError, "Duplicate row id"):
            load_series(self.root)
        for field in ("id", "label", "scope", "candidate_label", "report", "source", "base", "candidate"):
            with self.subTest(field=field):
                registry = copy.deepcopy(self.registry)
                del registry["rows"][0][field]
                self.write_json(REGISTRY, registry)
                with self.assertRaises(EvaluationProgressError):
                    load_series(self.root)

    def test_status_declarations_cannot_allow_pending_or_omit_completion(self):
        invalid_conditions = [None, [], [{}], [{"path": "/status", "equals": "pending"}],
                              [{"path": "/status", "equals": True}],
                              [{"path": "/other_status", "equals": "completed_assistant_review"}]]
        self.mutate_document("docs/evaluations/report-001-results.json",
                             lambda d: d.update(other_status="completed_assistant_review"))
        for conditions in invalid_conditions:
            with self.subTest(conditions=conditions):
                registry = copy.deepcopy(self.registry)
                registry["rows"][0]["status"] = conditions
                self.write_json(REGISTRY, registry)
                with self.assertRaises(EvaluationProgressError):
                    load_series(self.root)

    def test_invalid_json_pointers_fail(self):
        for pointer in ("scores/base/solution_correct", "/scores/base/bad~2key", "/missing", None, 2):
            with self.subTest(pointer=pointer):
                registry = copy.deepcopy(self.registry)
                registry["rows"][0]["base"]["correct"] = pointer
                self.write_json(REGISTRY, registry)
                with self.assertRaises(EvaluationProgressError):
                    load_series(self.root)

    def test_sources_must_be_direct_public_result_files(self):
        for source in ("../report-001-results.json", "reports/report-001-results.json",
                       "/docs/evaluations/report-001-results.json",
                       "docs/evaluations/../../report-001-results.json",
                       "docs\\evaluations\\report-001-results.json",
                       "docs/evaluations/report-001.md", "docs/evaluations/nested/report-001-results.json"):
            with self.subTest(source=source):
                registry = copy.deepcopy(self.registry)
                registry["rows"][0]["source"] = source
                self.write_json(REGISTRY, registry)
                with self.assertRaisesRegex(EvaluationProgressError, "Invalid public evaluation path"):
                    load_series(self.root)

    def test_reports_must_be_public_markdown(self):
        registry = copy.deepcopy(self.registry)
        registry["rows"][0]["report"] = "reports/private.md"
        self.write_json(REGISTRY, registry)
        with self.assertRaisesRegex(EvaluationProgressError, "Invalid public evaluation path"):
            load_series(self.root)

    def test_missing_result_and_report_files_fail(self):
        for field in ("source", "report"):
            path = self.root / self.registry["rows"][0][field]
            content = path.read_bytes()
            with self.subTest(field=field):
                path.unlink()
                with self.assertRaisesRegex(EvaluationProgressError, "Missing public evaluation file"):
                    load_series(self.root)
            path.write_bytes(content)

    def test_new_result_requires_explicit_registration(self):
        self.write_json("docs/evaluations/unregistered-chart-fixture-results.json", {"status": "completed_assistant_review"})
        with self.assertRaisesRegex(EvaluationProgressError, "unregistered-chart-fixture-results.json.*Add explicit completed comparison rows"):
            load_series(self.root)

    def test_new_completed_report_with_registration_is_included(self):
        registry = copy.deepcopy(self.registry)
        future = copy.deepcopy(registry["rows"][0])
        future.update(
            id="future-chart-fixture",
            label="Future evaluation",
            scope="10 selected fixture questions",
            candidate_label="Future adapter",
            source="docs/evaluations/future-chart-fixture-results.json",
            report="docs/evaluations/future-chart-fixture.md",
        )
        registry["rows"].append(future)
        self.write_json(REGISTRY, registry)
        self.write_json(future["source"], {
            "status": "completed_assistant_review",
            "scores": {"base": {"solution_correct": 6, "total": 10},
                       "run001": {"solution_correct": 7, "total": 10}},
        })
        (self.root / future["report"]).write_text("# Future public report\n", encoding="utf-8", newline="\n")
        rows = load_series(self.root)
        self.assertEqual(len(rows), len(self.registry["rows"]) + 1)
        self.assertEqual((rows[-1]["id"], rows[-1]["base_correct"], rows[-1]["candidate_correct"],
                          rows[-1]["total"], rows[-1]["delta_pp"]), ("future-chart-fixture", 6, 7, 10, 10))

    def test_removing_a_report_registration_fails(self):
        registry = copy.deepcopy(self.registry)
        registry["rows"] = [row for row in registry["rows"] if row["id"] != "report-003-locked"]
        self.write_json(REGISTRY, registry)
        with self.assertRaisesRegex(EvaluationProgressError, "Unregistered.*report-003-results.json"):
            load_series(self.root)

    def test_symlink_cannot_escape_public_directory(self):
        path = self.root / self.registry["rows"][0]["source"]
        destination = self.root / "outside-public-results.json"
        destination.write_bytes(path.read_bytes())
        path.unlink()
        try:
            path.symlink_to(destination)
        except OSError as exc:
            self.skipTest(f"Symlinks unavailable: {exc}")
        with self.assertRaisesRegex(EvaluationProgressError, "escapes docs/evaluations"):
            load_series(self.root)


if __name__ == "__main__":
    unittest.main()
