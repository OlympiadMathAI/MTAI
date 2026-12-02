import hashlib
from contextlib import closing
import importlib.util
import io
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
import zipfile


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/run_kaggle_run002.py"
SPEC = importlib.util.spec_from_file_location("run002_runtime", SCRIPT)
runtime = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runtime)


class Run002RuntimeTests(unittest.TestCase):
    def fixture(self):
        content = {name: name.encode() for name in runtime.DATA_NAMES}
        hashes = {name: hashlib.sha256(value).hexdigest() for name, value in content.items()}
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            for name, value in content.items():
                archive.writestr(name, value)
        return content, hashes, buffer.getvalue()

    def test_zip_and_extracted_kaggle_inputs_have_identical_verified_restore(self):
        content, hashes, bundle = self.fixture()
        for zipped in (True, False):
            with self.subTest(zipped=zipped), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                attached = root / "input" / "private-dataset"
                attached.mkdir(parents=True)
                if zipped:
                    (attached / "mtai-run002-data.zip").write_bytes(bundle)
                else:
                    for name, value in content.items():
                        (attached / name).write_bytes(value)
                destination = root / "restored"
                runtime.restore_data(root / "input", destination, hashes, hashlib.sha256(bundle).hexdigest())
                self.assertEqual({name: (destination / name).read_bytes() for name in content}, content)
                with self.assertRaises(FileExistsError):
                    runtime.restore_data(root / "input", destination, hashes, hashlib.sha256(bundle).hexdigest())

    def test_changed_data_is_rejected_without_creating_destination(self):
        content, hashes, bundle = self.fixture()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            attached = root / "input"
            attached.mkdir()
            for name, value in content.items():
                (attached / name).write_bytes(value)
            (attached / "train.jsonl").write_bytes(b"changed")
            with self.assertRaises(ValueError):
                runtime.restore_data(attached, root / "restored", hashes, hashlib.sha256(bundle).hexdigest())
            self.assertFalse((root / "restored").exists())

    def test_only_full_expected_epoch_with_finite_metrics_is_complete(self):
        counts = {"optimizer_train": 10125, "internal_validation": 1125, "expected_optimizer_steps": 1266}
        evidence = {"status": "optimizer_completed", "training_rows": 10125, "validation_rows": 1125,
                    "global_step": 1266, "epoch": 1.0, "metrics": {"train_loss": 1.2}}
        runtime.validate_completion(evidence, counts)
        for changed in ({"status": "failed"}, {"training_rows": 9999}, {"validation_rows": 0},
                        {"global_step": 1200}, {"epoch": 0.95}, {"metrics": {"train_loss": float("nan")}}):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                runtime.validate_completion({**evidence, **changed}, counts)

    def test_native_record_must_match_completed_source_and_steps(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            adapter, prepared = root / "adapter", root / "prepared"
            adapter.mkdir()
            prepared.mkdir()
            (prepared / "train.jsonl").write_bytes(b"prepared training input")
            provenance = {"base_revision": runtime.REVISION, "training_data_sha256": runtime.file_hash(prepared / "train.jsonl"), "run_id": "run002"}
            (adapter / "soup_run.json").write_text(json.dumps(provenance))
            database = root / "soup.db"
            with closing(sqlite3.connect(database)) as connection, connection:
                connection.execute("CREATE TABLE runs (run_id TEXT, status TEXT, total_steps INTEGER, duration_secs REAL, output_dir TEXT)")
                connection.execute("INSERT INTO runs VALUES (?,?,?,?,?)", ("run002", "completed", 1266, 9000, str(adapter)))
            counts = {"expected_optimizer_steps": 1266}
            self.assertEqual(runtime.native_completion(adapter, prepared, database, counts)["status"], "completed")
            with closing(sqlite3.connect(database)) as connection, connection:
                connection.execute("UPDATE runs SET total_steps=1200")
            with self.assertRaises(ValueError):
                runtime.native_completion(adapter, prepared, database, counts)
            (prepared / "train.jsonl").write_bytes(b"changed input")
            with self.assertRaises(ValueError):
                runtime.native_completion(adapter, prepared, database, counts)


if __name__ == "__main__":
    unittest.main()
