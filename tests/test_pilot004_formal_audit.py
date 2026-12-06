"""Adversarial integrity checks without loading a tokenizer/model or running Lean."""
import ast
import base64
import copy
import hashlib
import io
import json
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "scripts"))
sys.path.insert(0,str(ROOT))
import audit_pilot004_formal_result as audit
from mtai.providers import qwen_messages
from scripts.run_kaggle_pilot004_formal import FORMAL_CONTEXT


class FakeTokenizer:
    eos_token_id = 0
    pad_token_id = 1
    def __len__(self):
        return 1000
    def apply_chat_template(self,messages,**kwargs):
        return [2,3,10 + len(json.dumps(messages)) % 300]
    def decode(self,tokens,**kwargs):
        return "Saved informal candidate" if tokens[0] == 10 else "by trivial"


def raw_json(obj):
    return (json.dumps(obj,indent=2) + "\n").encode()


class FormalAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(dir=ROOT / "outputs",prefix="formal-audit-test-")
        self.base=Path(self.tmp.name).resolve()
        self.assertTrue(self.base.is_relative_to((ROOT / "outputs").resolve()))
        self.addCleanup(self.tmp.cleanup)
        self.project=self.base / "project"
        (self.project / "outputs").mkdir(parents=True)
        self.launch=self.base / "launch";self.launch.mkdir()
        self.tokenizer=FakeTokenizer()
        self.factory=Mock(return_value=(self.tokenizer,4096,{"fixture":"fake tokenizer, not model data"}))
        notebook_raw=(ROOT / "notebooks" / audit.NOTEBOOK).read_bytes()
        notebook=json.loads(notebook_raw)
        code="".join("".join(c["source"]) for c in notebook["cells"] if c["cell_type"]=="code")
        literals={}
        for n in ast.walk(ast.parse(code)):
            if isinstance(n,ast.Assign) and isinstance(n.value,ast.Call):
                for t in n.targets:
                    if isinstance(t,ast.Name) and t.id in ("request","payload"):
                        literals[t.id]=ast.literal_eval(n.value.args[0])
        self.request=json.loads(literals['request']);bundle=base64.b64decode(literals['payload'])
        (self.launch / audit.NOTEBOOK).write_bytes(notebook_raw)
        (self.launch / audit.BUNDLE).write_bytes(bundle)
        (self.launch / audit.REQUEST).write_bytes(raw_json(self.request))
        (self.launch / "pilot004-formal-kaggle.py").write_bytes(code.encode())
        (self.launch / "build-summary.json").write_bytes(raw_json({"notebook_sha256":hashlib.sha256(notebook_raw).hexdigest(),
            "bundle_sha256":hashlib.sha256(bundle).hexdigest(),"bundle_bytes":len(bundle),
            "input_sha256":self.request['data_files'][audit.INPUT],"cases":6,"generations":12}))
        with zipfile.ZipFile(io.BytesIO(bundle)) as z:self.contents={n:z.read(n) for n in z.namelist()}
        for n,raw in self.contents.items():
            p=self.project/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
        self.questions=json.loads(self.contents[audit.INPUT])
        self.make_records()
        self.root_patch=patch.object(audit,"ROOT",self.project)
        self.root_patch.start();self.addCleanup(self.root_patch.stop)

    def make_records(self):
        runtime={"gpu":"Tesla T4","torch":"2.11.0+cu130","cuda":"13.0"}
        self.manifest={"phase":"pilot004_formal_demo","model":audit.MODEL,"revision":audit.REVISION,"adapter":None,
            "dtype":"float16","seed":42,"settings":{"max_new_tokens":1536,"do_sample":False,"num_beams":1,
            "eos_token_id":0,"pad_token_id":1,"use_cache":True},**runtime,"dependencies":audit.PINS,
            "source_files":self.request['source_files'],"data_files":self.request['data_files'],
            "cases":[q['id'] for q in self.questions],"scope":"Synthetic test fixture, not observed inference."}
        self.contents[audit.REPORTS+'/run-manifest.json']=raw_json(self.manifest)
        self.records=[];self.responses=[]
        for q in self.questions:
            r={"id":q['id'],"statement_sha256":q['statement_sha256']}
            for phase in ('solution','proof'):
                messages=qwen_messages(q['problem']) if phase=='solution' else qwen_messages(q['problem'],statement=q['statement'],solution=r['solution'])
                if phase=='proof':messages[0]['content']+=FORMAL_CONTEXT
                tokens=self.tokenizer.apply_chat_template(messages)
                generated=[10 if phase=='solution' else 11,0]
                response=self.tokenizer.decode(generated)
                self.records.append({"id":q['id'],"phase":phase,"statement_sha256":q['statement_sha256'],"messages":messages,
                    "input_ids":tokens,"generated_ids":generated,"response":response,"prompt_sha256":audit.object_hash(messages),
                    "input_token_sha256":audit.object_hash(tokens),"generated_tokens":2,"end_condition":"eos","seconds":1.0})
                r[phase]=response
            self.responses.append(r)
        self.contents[audit.REQUEST]=raw_json(self.request)
        self.contents[audit.STATUS]=raw_json({"phase":"pilot004_formal_demo","status":"completed_awaiting_local_lean",
            "training":False,"gemini":False,"lean_cloud":False,"expected_generations":12,
            "started_unix":1.0,"completed_unix":100.0,"runtime":runtime,"inference_dependencies":audit.PINS})
        self.contents[audit.CONSTRAINTS]=("\n".join(['torch=='+runtime['torch']]+[f'{k}=={v}' for k,v in audit.PINS.items()])+"\n").encode()
        for name in audit.MEMBERS:
            if name.startswith('logs/'):
                self.contents[name]=b'Synthetic test log; no execution.\n'
        self.rechain()

    def rechain(self):
        previous=audit.object_hash(self.manifest)
        for r in self.records:
            r.pop('record_sha256',None);r['previous_sha256']=previous
            r['record_sha256']=audit.object_hash(r);previous=r['record_sha256']
        self.contents[audit.REPORTS+'/generations.jsonl']=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in self.records).encode()
        self.contents[audit.REPORTS+'/responses.json']=raw_json({"schema_version":1,"phase":"pilot004_formal_demo","model":audit.MODEL,
            "revision":audit.REVISION,"adapter":None,"responses":self.responses})
        self.contents[audit.REPORTS+'/summary.json']=raw_json({"status":"completed_awaiting_local_lean","cases":6,"generations":12,
            "final_record_sha256":previous,"generations_sha256":hashlib.sha256(self.contents[audit.REPORTS+'/generations.jsonl']).hexdigest(),
            "responses_sha256":hashlib.sha256(self.contents[audit.REPORTS+'/responses.json']).hexdigest(),"model_accuracy_benchmark":False})

    def archive(self):
        p=self.base/'result.zip'
        with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED) as z:
            for n,raw in self.contents.items():z.writestr(n,raw)
        return p

    def run_audit(self,**overrides):
        p=self.archive()
        return audit.audit_archive(p,overrides.get('digest',audit.sha(p)),overrides.get('size',p.stat().st_size),
            self.project/'outputs/result',launch=self.launch,tokenizer_factory=self.factory,**overrides.get('extra',{}))

    def test_complete_contract_passes_and_extracts_exact_allowlist(self):
        r=self.run_audit()
        self.assertEqual(r['status'],'PASS',r['error'])
        extracted=self.project/'outputs/result/extracted'
        self.assertEqual({p.relative_to(extracted).as_posix() for p in extracted.rglob('*') if p.is_file()},audit.MEMBERS)
        self.assertTrue((self.project/'outputs/result/audit.json').is_file())
        self.assertEqual(r['details']['generation_records'],12)

    def test_bad_size_stops_before_tokenizer_or_extraction(self):
        r=self.run_audit(size=1)
        self.assertEqual(r['status'],'FAIL');self.factory.assert_not_called()
        self.assertFalse((self.project/'outputs/result/extracted').exists())

    def test_bad_archive_digest_stops_before_tokenizer_or_lean(self):
        with patch('scripts.run_pilot004_formal_demo.run') as lean:
            r=self.run_audit(digest='0'*64,extra={'verify_lean':True})
        self.assertEqual(r['status'],'FAIL');self.factory.assert_not_called();lean.assert_not_called()

    def test_changed_source_fails_even_with_matching_new_archive_digest(self):
        self.contents['mtai/providers.py']+=b'\n# modified\n'
        r=self.run_audit()
        self.assertEqual(r['status'],'FAIL');self.factory.assert_not_called()
        self.assertIn('frozen launch member',r['error']['message'])

    def test_rehashed_prompt_mutation_is_not_accepted(self):
        r=self.records[0];r['messages'][1]['content']='Different problem'
        r['prompt_sha256']=audit.object_hash(r['messages'])
        r['input_ids']=self.tokenizer.apply_chat_template(r['messages'])
        r['input_token_sha256']=audit.object_hash(r['input_ids']);self.rechain()
        result=self.run_audit()
        self.assertEqual(result['status'],'FAIL');self.assertIn('exact problem/proposition prompt',result['error']['message'])

    def test_rehashed_token_mutation_is_not_accepted(self):
        self.records[0]['input_ids'][0]+=1
        self.records[0]['input_token_sha256']=audit.object_hash(self.records[0]['input_ids']);self.rechain()
        result=self.run_audit()
        self.assertEqual(result['status'],'FAIL');self.assertIn('exact input tokenization',result['error']['message'])

    def test_response_bundle_cannot_replace_generated_proof(self):
        self.responses[0]['proof']='by exact True.intro';self.rechain()
        result=self.run_audit()
        self.assertEqual(result['status'],'FAIL');self.assertIn('six saved response bindings',result['error']['message'])

    def test_rehashed_wrong_end_condition_is_rejected(self):
        self.records[0]['end_condition']='token_limit';self.rechain()
        result=self.run_audit()
        self.assertEqual(result['status'],'FAIL');self.assertIn('stopping condition',result['error']['message'])

    def test_traversal_and_symlink_members_are_refused(self):
        for name,mode in [('../escape',0),('safe',stat.S_IFLNK << 16)]:
            with self.subTest(name=name):
                b=io.BytesIO()
                with zipfile.ZipFile(b,'w') as z:
                    info=zipfile.ZipInfo(name);info.external_attr=mode;z.writestr(info,b'target')
                with self.assertRaisesRegex(ValueError,'safe regular member'):
                    audit.checked_zip(b.getvalue(),{name},audit.Audit(),'fixture')

    def test_extra_member_and_duplicate_member_are_refused(self):
        for names in [('safe','extra'),('safe','safe')]:
            with self.subTest(names=names):
                b=io.BytesIO()
                with zipfile.ZipFile(b,'w') as z:
                    for name in names:z.writestr(name,b'test')
                with self.assertRaisesRegex(ValueError,'member allowlist'):
                    audit.checked_zip(b.getvalue(),{'safe'},audit.Audit(),'fixture')

    def test_json_duplicate_keys_and_nonfinite_are_rejected(self):
        for text in ('{"a":1,"a":2}','{"a":NaN}'):
            with self.assertRaises(ValueError):audit.strict_json(text)

    def test_existing_or_outside_destination_preserves_files(self):
        p=self.archive()
        for dest in (self.project/'outputs',self.base/'outside'):
            with self.assertRaisesRegex(ValueError,'new destination'):
                audit.audit_archive(p,audit.sha(p),p.stat().st_size,dest,launch=self.launch,tokenizer_factory=self.factory)
        self.factory.assert_not_called()


if __name__=='__main__':
    unittest.main()
