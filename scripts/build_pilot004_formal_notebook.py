"""Build a self-contained six-case free-T4 inference demonstration, without proofs."""
from __future__ import annotations

import argparse
import ast
import base64
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

from run_pilot004_formal_demo import load_cases, request_rows
from run_kaggle_pilot004_formal import INPUT, MODEL, REQUEST, REVISION, SOURCE_FILES, safe_member, sha, validate_inputs

ROOT = Path(__file__).resolve().parents[1]


def zip_payloads(payloads):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for name, content in sorted(payloads.items()):
            if not safe_member(name):
                raise ValueError("Unsafe bundle path")
            info = zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info,content)
    return buffer.getvalue()


def bootstrap(bundle, request):
    code = '''from pathlib import Path
import base64, hashlib, io, json, os, runpy, stat, sys, zipfile

if not Path("/kaggle/working").is_dir():
    raise RuntimeError("Select Kaggle's free T4 GPU.")
project = Path("/kaggle/working/MTAI/math-core-solver")
request = json.loads(__REQUEST__)
payload = base64.b64decode(__PAYLOAD__,validate=True)
if hashlib.sha256(payload).hexdigest() != request["bundle_sha256"]:
    raise ValueError("Bundled content checksum differs")
members = {**request["source_files"],**request["data_files"]}
with zipfile.ZipFile(io.BytesIO(payload)) as z:
    if sorted(z.namelist()) != sorted(members) or any(stat.S_ISLNK(i.external_attr >> 16) for i in z.infolist()):
        raise ValueError("Unexpected, duplicate or symlink member")
    checked = {}
    for name, expected in members.items():
        p = (project / name).resolve()
        if not p.is_relative_to(project.resolve()):
            raise ValueError("Bundle path escapes project")
        raw = z.read(name)
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError("Bundle file hash differs")
        if p.exists() and p.read_bytes() != raw:
            raise FileExistsError("Existing different source or requests; preserve this session")
        checked[p] = raw
    for p,raw in checked.items():
        p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists():
            p.write_bytes(raw)
p = project / "pilot004-formal-input.json"
text = json.dumps(request,indent=2) + "\\n"
if p.exists() and p.read_text(encoding="utf-8") != text:
    raise FileExistsError("Existing different request")
p.write_text(text,encoding="utf-8")
os.chdir(project)
notebook_argv = sys.argv
try:
    sys.argv = [str(project / "scripts/run_kaggle_pilot004_formal.py")]
    runpy.run_path(sys.argv[0],run_name="__main__")
finally:
    sys.argv = notebook_argv
'''.replace("__REQUEST__",repr(json.dumps(request,separators=(",",":")))).replace("__PAYLOAD__",repr(base64.b64encode(bundle).decode("ascii")))
    ast.parse(code)
    return code


def build(output_dir: Path):
    if output_dir.exists() or not output_dir.resolve().is_relative_to((ROOT / "outputs").resolve()):
        raise ValueError("Use a new build directory under repository outputs")
    data = (json.dumps(request_rows(load_cases()),indent=2,ensure_ascii=False) + "\n").encode()
    sources = {n:(ROOT / n).read_bytes() for n in SOURCE_FILES}
    payloads = {**sources,INPUT:data}
    bundle = zip_payloads(payloads)
    request = {"phase":"pilot004_formal_demo","model":MODEL,"revision":REVISION,"adapter":None,
        "cases":6,"expected_generations":12,
        "generation":{"dtype":"float16","seed":42,"max_new_tokens":1536,"do_sample":False,"num_beams":1},
        "data_files":{INPUT:hashlib.sha256(data).hexdigest()},
        "source_files":{n:hashlib.sha256(v).hexdigest() for n,v in sources.items()},
        "bundle_sha256":hashlib.sha256(bundle).hexdigest(),
        "source_commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
        "source_identity":"Exact source hashes identify execution; commit is contextual.",
        "policy":"Private notebook, free T4 only. Six demonstration problems, not training/evaluation data. No reference proofs, expected results, adapters, Gemini, Lean cloud execution or training."}
    code = bootstrap(bundle,request)
    overview = """# MTAI — Qwen to Lean demonstration

Generate six informal solutions and six proof proposals using the pinned original
**Qwen2.5-Math-1.5B-Instruct** base. The reviewed formal statements are fixed.
This is a small workflow demonstration, not an accuracy benchmark or training run.

1. Keep this notebook private. Enable Internet and select **free GPU T4 x2**; only device 0 is used.
2. No attached dataset is needed. Only source, English problems and reviewed propositions are embedded.
3. Use **Save Version → Save & Run All** once; preserve any partial output before a retry.
4. Download `MTAI/mtai-pilot004-formal-result.zip` into `D:\\MTAI\\math-core-solver`.
5. The local pinned Lean checker will review saved proof proposals separately.

FP16, greedy decoding, seed 42 and 1,536 output tokens per stage. No reference proofs,
expected answers or fixture repairs are supplied to Qwen. No Gemini call, paid compute,
training, Lean execution in Kaggle or automatic model promotion occurs.
"""
    nb={"cells":[{"cell_type":"markdown","id":"formal-overview","metadata":{},"source":overview.splitlines(keepends=True)},
        {"cell_type":"code","id":"formal-run","metadata":{"jupyter":{"source_hidden":True}},"execution_count":None,"outputs":[],"source":code.splitlines(keepends=True)}],
        "metadata":{"kernelspec":{"display_name":"Python3","language":"python","name":"python3"},"language_info":{"name":"python"}},"nbformat":4,"nbformat_minor":5}
    raw=(json.dumps(nb,indent=2,ensure_ascii=False)+"\n").encode()
    path=ROOT / "notebooks/evaluate_pilot004_formal_kaggle.ipynb"
    if path.exists() and path.read_bytes()!=raw:
        raise FileExistsError("Notebook already differs; preserve original before rebuilding")
    output_dir.mkdir(parents=True,exist_ok=False)
    stage=output_dir / "staged-inputs"
    for name,content in payloads.items():
        dest=stage / name; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(content)
    validate_inputs(stage,request)
    (output_dir / "pilot004-formal-bundle.zip").write_bytes(bundle)
    (output_dir / REQUEST).write_text(json.dumps(request,indent=2)+"\n",encoding="utf-8")
    (output_dir / "pilot004-formal-kaggle.py").write_text(code,encoding="utf-8",newline="\n")
    path.write_bytes(raw); (output_dir / path.name).write_bytes(raw)
    if ROOT.parent.name.casefold()=="mtai":
        shutil.copy2(path,ROOT.parent / path.name)
    summary={"notebook":str(path),"notebook_sha256":sha(path),"bundle_bytes":len(bundle),
        "bundle_sha256":request["bundle_sha256"],"input_sha256":request["data_files"][INPUT],"cases":6,"generations":12}
    (output_dir / "build-summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir",type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(build(args.output_dir),indent=2))
