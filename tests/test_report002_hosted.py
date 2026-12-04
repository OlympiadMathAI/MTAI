"""Hosted input integrity checks without packages, GPU, or network access."""
import hashlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from run_kaggle_report002 import DATA_FILES, MARKER, restore_data, safe_member


class HostedInputTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=ROOT / ".cache/tmp")
        self.root = Path(self.temporary.name)
        self.inputs, self.output = self.root / "input", self.root / "output"
        self.inputs.mkdir()
        self.payload = {name: ("fixture: " + name).encode() for name in DATA_FILES}
        self.expected = {name: hashlib.sha256(content).hexdigest() for name, content in self.payload.items()}

    def tearDown(self):
        self.temporary.cleanup()

    def archive(self, payload=None):
        path = self.inputs / "mtai-report002-data.zip"
        with zipfile.ZipFile(path, "w") as z:
            for name, content in (payload or self.payload).items():
                z.writestr(name, content)
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def test_preserved_zip_roundtrip_and_repeat_refused(self):
        digest = self.archive()
        restore_data(self.inputs, self.output, self.expected, digest)
        self.assertEqual({p.relative_to(self.output).as_posix(): p.read_bytes()
                          for p in self.output.rglob("*") if p.is_file()}, self.payload)
        with self.assertRaises(FileExistsError):
            restore_data(self.inputs, self.output, self.expected, digest)

    def test_expanded_kaggle_dataset(self):
        expanded = self.inputs / "private-data"
        for name, content in self.payload.items():
            path = expanded / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        restore_data(self.inputs, self.output, self.expected, "unused-no-zip")
        self.assertEqual((self.output / MARKER).read_bytes(), self.payload[MARKER])

    def test_file_tampering_rejected_before_any_write(self):
        payload = dict(self.payload)
        payload[DATA_FILES[-1]] = b"tampered"
        digest = self.archive(payload)
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            restore_data(self.inputs, self.output, self.expected, digest)
        self.assertFalse(self.output.exists())

    def test_unlisted_member_rejected_before_any_write(self):
        payload = {**self.payload, "../escape.txt": b"bad"}
        digest = self.archive(payload)
        with self.assertRaisesRegex(ValueError, "archive member"):
            restore_data(self.inputs, self.output, self.expected, digest)
        self.assertFalse(self.output.exists())

    def test_symlink_archive_rejected(self):
        path = self.inputs / "mtai-report002-data.zip"
        with zipfile.ZipFile(path, "w") as z:
            for name, content in self.payload.items():
                info = zipfile.ZipInfo(name)
                if name == MARKER:
                    info.create_system = 3
                    info.external_attr = (0o120777 << 16)
                z.writestr(info, content)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError, "symlink"):
            restore_data(self.inputs, self.output, self.expected, digest)
        self.assertFalse(self.output.exists())

    def test_unsafe_member_names(self):
        for name in ("/absolute", "../escape", "a/../../escape", "a\\b", "C:/outside", "name. "):
            self.assertFalse(safe_member(name), name)


if __name__ == "__main__":
    unittest.main()
