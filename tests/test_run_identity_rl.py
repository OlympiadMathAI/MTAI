import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts import run_identity_rl as run


class IdentityRLRunTests(TestCase):
    def test_requires_paired_wordings_in_each_split(self):
        row = dict(id="one", p=25, q=5, r=10, s=199, alternate=False)
        other = dict(row, id="two", alternate=True)
        run.check([row, other], 2)
        for invalid in (dict(other, answer="injected"), dict(other, alternate=False),
                        dict(other, id="one"), dict(other, s=200)):
            with self.assertRaises(ValueError):
                run.check([row, invalid], 2)

    def test_rejects_other_starting_adapters(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            file = path / "pilot-checkpoint.json"
            manifest = dict(model=run.BASE, revision=run.REV, step=64,
                            config_sha256=run.CONFIG_SHA, adapter_sha256=run.WEIGHT_SHA)
            file.write_text(json.dumps(manifest), encoding="utf-8")
            with patch.object(run, "digest", side_effect=[run.CONFIG_SHA, run.WEIGHT_SHA]):
                run.check_start(path)
            with patch.object(run, "digest", side_effect=[run.CONFIG_SHA, "unexpected"]):
                with self.assertRaises(ValueError):
                    run.check_start(path)
            file.write_text(json.dumps(dict(manifest, step=24)), encoding="utf-8")
            with self.assertRaises(ValueError):
                run.check_start(path)
