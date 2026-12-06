"""Selection gating, private inputs and notebook bootstrap checks; no model use."""
import ast
import hashlib
import io
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_kaggle_pilot004_test as runtime
import build_pilot004_test_notebook as builder


class LockedTestChecks(unittest.TestCase):
    def setUp(self):
        parent = ROOT / ".cache/tmp/pilot004-test-preflight"
        parent.mkdir(parents=True, exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(dir=parent)
        self.directory = Path(self.temporary.name).resolve()
        assert self.directory.is_relative_to(parent.resolve())
        self.addCleanup(self.temporary.cleanup)

    def selection(self, variant="lr1e-4-step14"):
        return {"experiment":"pilot-004","status":"frozen","selected_variant":variant,
                "checkpoint_identity":{"model":runtime.MODEL,"revision":runtime.REVISION,"step":14,"adapter_sha256":"a"*64,"config_sha256":"b"*64}}

    def test_missing_selection_precedes_test_access(self):
        with self.assertRaisesRegex(FileNotFoundError,"development-selection"):
            builder.build(self.directory/'development-selection.json','x',self.directory/'missing-adapter',self.directory/'do-not-read-suite',self.directory/'result')

    def test_changed_selection_precedes_test_access(self):
        p=self.directory/'development-selection.json'; p.write_text(json.dumps(self.selection()))
        with self.assertRaisesRegex(ValueError,"selection changed"):
            builder.build(p,'0'*64,self.directory/'missing-adapter',self.directory/'do-not-read-suite',self.directory/'result')

    def test_rehashed_new_selection_precedes_test_access(self):
        p=self.directory/'development-selection.json'; p.write_text(json.dumps(self.selection()))
        with self.assertRaisesRegex(ValueError,"Only the frozen Pilot 004"):
            builder.build(p,runtime.sha256(p),self.directory/'missing-adapter',self.directory/'do-not-read-suite',self.directory/'result')

    def test_unfrozen_or_base_selection_rejected(self):
        s=self.selection(); s['status']='draft'
        with self.assertRaisesRegex(ValueError,"frozen"):
            runtime.validate_selection(s)
        with self.assertRaisesRegex(ValueError,"redundant"):
            runtime.validate_selection(self.selection('base'))

    def test_selection_checkpoint_binding(self):
        s=self.selection(); s['checkpoint_identity']['step']=27
        with self.assertRaisesRegex(ValueError,"three original"):
            runtime.validate_selection(s)

    def input_zip(self, corrupt=False, extra=False):
        contents={name:name.encode() for name in runtime.DATA_FILES}
        hashes={name:hashlib.sha256(data).hexdigest() for name,data in contents.items()}
        if corrupt: contents[runtime.RECEIPT]=b'changed'
        if extra: contents['private-development-grades.jsonl']=b'not allowed'
        source=self.directory/'input'; source.mkdir()
        archive=source/'mtai-pilot004-test-data.zip'
        archive.write_bytes(builder.zip_payloads(contents))
        return source,hashes,runtime.sha256(archive)

    def test_exact_bundle_restore_and_no_overwrite(self):
        source,hashes,digest=self.input_zip()
        target=self.directory/'restored'
        runtime.restore_data(source,target,hashes,digest)
        self.assertEqual({p.relative_to(target).as_posix():runtime.sha256(p) for p in target.rglob('*') if p.is_file()},hashes)
        with self.assertRaises(FileExistsError): runtime.restore_data(source,target,hashes,digest)

    def test_extra_grades_rejected_before_write(self):
        source,hashes,digest=self.input_zip(extra=True)
        target=self.directory/'restored'
        with self.assertRaisesRegex(ValueError,"Unexpected"):
            runtime.restore_data(source,target,hashes,digest)
        self.assertFalse(target.exists())

    def test_checksum_failure_precedes_write(self):
        source,hashes,digest=self.input_zip(corrupt=True)
        target=self.directory/'restored'
        with self.assertRaisesRegex(ValueError,"hash"):
            runtime.restore_data(source,target,hashes,digest)
        self.assertFalse(target.exists())

    def test_expanded_kaggle_bundle_restore(self):
        source=self.directory/'input'; source.mkdir()
        payloads={name:name.encode() for name in runtime.DATA_FILES}
        for name,data in payloads.items():
            p=source/name; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(data)
        hashes={name:hashlib.sha256(data).hexdigest() for name,data in payloads.items()}
        target=self.directory/'restored'
        runtime.restore_data(source,target,hashes,'0'*64)
        self.assertEqual({p.relative_to(target).as_posix():runtime.sha256(p) for p in target.rglob('*') if p.is_file()},hashes)

    def test_request_selection_and_decoding_drift_rejected_before_reads(self):
        request={'experiment':'pilot-004','phase':'locked_test','variants':['base','candidate'],
                 'expected_generations':64,'development_selection_sha256':runtime.DEVELOPMENT_SELECTION_SHA256,
                 'model':runtime.MODEL,'revision':runtime.REVISION,'questions':32,
                 'generation':{'dtype':'float16','seed':42,'max_new_tokens':1536,'do_sample':False,'num_beams':1}}
        changed={**request,'development_selection_sha256':'a'*64}
        with self.assertRaisesRegex(ValueError,'Only the frozen Pilot 004'):
            runtime.validate_inputs(self.directory/'no-inputs',changed)
        changed={**request,'generation':{**request['generation'],'do_sample':True}}
        with self.assertRaisesRegex(ValueError,'generation settings'):
            runtime.validate_inputs(self.directory/'no-inputs',changed)
        changed={**request,'experiment':'pilot-003'}
        with self.assertRaisesRegex(ValueError,'Unexpected test request'):
            runtime.validate_inputs(self.directory/'no-inputs',changed)

    def test_unsafe_zip_path(self):
        for name in ('../secret','/absolute','C:/drive','bad\\path','file.','dir /file'):
            self.assertFalse(runtime.safe_member(name))

    def test_bootstrap_restores_jupyter_arguments(self):
        payloads={n:(ROOT/n).read_bytes() for n in runtime.SOURCE_FILES}
        source=builder.zip_payloads(payloads)
        request={'source_files':{n:hashlib.sha256(v).hexdigest() for n,v in payloads.items()},'source_zip_sha256':hashlib.sha256(source).hexdigest()}
        code=builder.bootstrap(source,request)
        project=self.directory/'project'
        code=code.replace('Path("/kaggle/working")',f'Path({str(self.directory)!r})').replace('Path("/kaggle/working/MTAI/math-core-solver")',f'Path({str(project)!r})')
        prior_argv=sys.argv; cwd=Path.cwd()
        def observe(path,run_name):
            self.assertEqual(sys.argv,[str(project/'scripts/run_kaggle_pilot004_test.py')])
            self.assertEqual(run_name,'__main__')
        try:
            sys.argv=['ipykernel_launcher','-f','connection.json']
            expected=sys.argv
            with patch.object(runpy,'run_path',side_effect=observe): exec(compile(code,'bootstrap-test','exec'),{})
            self.assertIs(sys.argv,expected)
            with patch.object(runpy,'run_path',side_effect=RuntimeError('injected worker failure')):
                with self.assertRaisesRegex(RuntimeError,'injected'): exec(compile(code,'bootstrap-test','exec'),{})
            self.assertIs(sys.argv,expected)
        finally:
            os.chdir(cwd); sys.argv=prior_argv

    def test_generation_settings_match_development(self):
        def settings(path):
            tree=ast.parse(path.read_text(encoding='utf-8'))
            worker=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='evaluate_worker')
            node=next(n.value for n in ast.walk(worker) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='settings' for t in n.targets))
            return ast.dump(node,include_attributes=False)
        self.assertEqual(settings(ROOT/'scripts/run_kaggle_pilot004.py'),settings(ROOT/'scripts/run_kaggle_pilot004_test.py'))


if __name__=='__main__':
    unittest.main()
