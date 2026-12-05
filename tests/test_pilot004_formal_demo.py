"""Check the replay boundary, proof-free packaging and free-GPU guards."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_pilot004_formal_demo as demo
import run_kaggle_pilot004_formal as hosted
from build_pilot004_formal_notebook import bootstrap, zip_payloads


class FormalDemoTests(unittest.TestCase):
    def setUp(self):
        self.cases = demo.load_cases()
        self.tmp = tempfile.TemporaryDirectory(dir=ROOT / "outputs", prefix="formal-demo-test-")
        self.root = Path(self.tmp.name).resolve()
        self.assertTrue(self.root.is_relative_to((ROOT / "outputs").resolve()))
        self.addCleanup(self.tmp.cleanup)

    def bundle(self):
        return {"schema_version":1,"phase":"pilot004_formal_demo","model":demo.MODEL,
            "revision":demo.REVISION,"adapter":None,"responses":[{"id":c["id"],
            "statement_sha256":c["statement_sha256"],"solution":"Saved model candidate",
            "proof":c["proof"]} for c in self.cases]}

    def write_bundle(self, bundle):
        p=self.root / "responses.json"
        p.write_text(json.dumps(bundle),encoding="utf-8")
        return p

    def test_export_contains_only_reviewed_problems_and_statements(self):
        rows=demo.request_rows(self.cases)
        self.assertEqual(len(rows),6)
        for row in rows:
            self.assertEqual(set(row),{"id","problem","statement","statement_sha256"})
            self.assertEqual(hashlib.sha256(row["statement"].encode()).hexdigest(),row["statement_sha256"])
            self.assertNotIn("deliberately false",row["problem"])

    def test_import_rejects_changed_statement_before_lean(self):
        bundle=self.bundle(); bundle["responses"][0]["statement_sha256"]="0"*64
        with self.assertRaisesRegex(ValueError,"exact reviewed proposition"):
            demo.load_responses(self.write_bundle(bundle),self.cases)

    def test_import_rejects_duplicate_omitted_and_wrong_model(self):
        for modify in (lambda b:b["responses"].pop(),
                       lambda b:b["responses"].__setitem__(1,copy.deepcopy(b["responses"][0])),
                       lambda b:b.__setitem__("revision","changed"),
                       lambda b:b.__setitem__("adapter",{"unexpected":True})):
            bundle=self.bundle(); modify(bundle)
            with self.assertRaises(ValueError):
                demo.load_responses(self.write_bundle(bundle),self.cases)

    def test_saved_response_never_loads_a_model_or_calls_api(self):
        verifier=Mock(return_value={"status":"verified","assumptions":[]})
        with patch("mtai.providers.generate_qwen",side_effect=AssertionError("No model")), \
             patch("mtai.providers.generate_ideas",side_effect=AssertionError("No API")):
            result=demo.run(self.root / "replay",responses=self.write_bundle(self.bundle()),verifier=verifier)
        self.assertEqual(verifier.call_count,6)
        self.assertEqual(result["mode"],"hosted_model_response_replay")
        self.assertFalse(result["model_inference_performed_here"])
        self.assertFalse(result["original_problem_verified"])
        self.assertIsNone(result["all_controls_passed"])
        for call,case in zip(verifier.call_args_list,self.cases):
            self.assertEqual(call.args[0],case["statement"])

    def test_controlled_repair_preserves_statement_and_stops_on_timeout(self):
        statuses=["verified"]*4+["rejected","verified","rejected"]
        verifier=Mock(side_effect=[{"status":s,"assumptions":[]} for s in statuses])
        result=demo.run(self.root / "controlled",verifier=verifier)
        self.assertTrue(result["all_controls_passed"])
        repair=result["cases"][4]
        self.assertEqual([a["status"] for a in repair["attempts"]],["rejected","verified"])
        self.assertEqual(verifier.call_args_list[4].args[0],verifier.call_args_list[5].args[0])
        timed=Mock(return_value={"status":"timeout"})
        result=demo.run(self.root / "timed",verifier=timed)
        self.assertEqual(timed.call_count,6)
        self.assertFalse(result["all_controls_passed"])

    def test_existing_output_is_refused_without_running_lean(self):
        verifier=Mock()
        with self.assertRaises(FileExistsError):
            demo.run(self.root,verifier=verifier)
        verifier.assert_not_called()

    def test_inference_rejects_non_t4_before_model_loading(self):
        fake_torch=types.SimpleNamespace(cuda=types.SimpleNamespace(is_available=lambda:True,get_device_name=lambda n:"CPU"))
        loader=Mock(side_effect=AssertionError("Weights must not load"))
        fake_transformers=types.SimpleNamespace(AutoModelForCausalLM=loader,AutoTokenizer=loader,GenerationConfig=loader,set_seed=loader)
        with patch.dict(sys.modules,{"torch":fake_torch,"transformers":fake_transformers}),patch.object(hosted,"configure_environment"):
            with self.assertRaisesRegex(ValueError,"free T4"):
                hosted.generate_worker(Path(hosted.REVISION))
        loader.assert_not_called()

    def test_input_allowlist_rejects_reference_proof_even_with_rehashed_file(self):
        rows=demo.request_rows(self.cases)
        rows[0]["reference_proof"]="by trivial"
        p=self.root / hosted.INPUT;p.parent.mkdir(parents=True);p.write_text(json.dumps(rows),encoding="utf-8")
        for name in hosted.SOURCE_FILES:
            q=self.root/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_text("fixture",encoding="utf-8")
        request={"phase":"pilot004_formal_demo","model":hosted.MODEL,"revision":hosted.REVISION,"adapter":None,
            "cases":6,"expected_generations":12,"generation":{"dtype":"float16","seed":42,"max_new_tokens":1536,"do_sample":False,"num_beams":1},
            "source_files":{n:hosted.sha(self.root/n) for n in hosted.SOURCE_FILES},"data_files":{hosted.INPUT:hosted.sha(p)}}
        with self.assertRaisesRegex(ValueError,"Only problem"):
            hosted.validate_inputs(self.root,request)

    def test_bootstrap_strips_jupyter_argv_and_restores_it(self):
        name="scripts/run_kaggle_pilot004_formal.py"
        raw=b"# trusted fixture runtime\n"
        zipped=zip_payloads({name:raw})
        request={"source_files":{name:hashlib.sha256(raw).hexdigest()},"data_files":{},"bundle_sha256":hashlib.sha256(zipped).hexdigest()}
        code=bootstrap(zipped,request)
        code=code.replace('Path("/kaggle/working")',f'Path({str(self.root)!r})')
        project=self.root/"project"
        code=code.replace('Path("/kaggle/working/MTAI/math-core-solver")',f'Path({str(project)!r})')
        old=sys.argv
        seen=[]
        with patch("os.chdir"),patch("runpy.run_path",side_effect=lambda path,run_name:seen.append(list(sys.argv))):
            exec(compile(code,"bootstrap","exec"),{})
        self.assertEqual(seen,[[str(project/name)]])
        self.assertIs(sys.argv,old)
        self.assertEqual((project/name).read_bytes(),raw)


if __name__ == "__main__":
    unittest.main()
