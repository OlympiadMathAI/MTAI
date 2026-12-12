"""Build the private Kaggle notebook from the frozen paired step prompts."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import build_proof_eval_notebook as builder
from scripts import run_kaggle_steps as steps
from scripts import run_kaggle_proof_eval as proof


def build(original_bundle: Path) -> Path:
    prompts = ROOT / "data/evaluation" / steps.SUITE / "prompts.jsonl"
    rows = proof.read_jsonl(prompts)
    steps.validate_pairs(rows)
    snapshot = ROOT / ".cache/huggingface/hub" / ("models--" + proof.MODEL.replace("/", "--")) / "snapshots" / proof.REVISION
    from transformers import AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(str(snapshot), local_files_only=True, trust_remote_code=False)
    checks = []
    for row in rows:
        tokens = tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True, return_dict=False)
        proof.check_token_budget(tokens, output_tokens=steps.OUTPUT_TOKENS)
        checks.append({key: row[key] for key in ("id", "case_id", "condition")} |
                      {"prompt_sha256": proof.object_hash(row["messages"]), "input_tokens": len(tokens),
                       "input_token_sha256": proof.object_hash(tokens)})

    original = proof.read_json(original_bundle / proof.REQUEST_NAME)
    payload = {name: (ROOT / name).read_bytes() for name in steps.SOURCES if name != steps.PROMPTS}
    payload[steps.PROMPTS] = prompts.read_bytes()
    source_zip = builder.zip_payloads(payload)
    request = {key: original[key] for key in ("model", "revision", "baseline_runtime", "selection",
                                              "development_selection_sha256", "data_files", "data_zip_sha256")}
    request.update(suite_id=steps.SUITE, phase=steps.PHASE, variants=["candidate"], cases=checks,
                   generation=steps.GENERATION, assessment=steps.ASSESSMENT, expected_generations=len(rows),
                   suite_manifest_sha256=proof.sha256(prompts), training=False, context_guard=proof.MAX_CONTEXT,
                   source_files={name: hashlib.sha256(content).hexdigest() for name, content in payload.items()},
                   source_zip_sha256=hashlib.sha256(source_zip).hexdigest())
    output = ROOT / "outputs" / (steps.SUITE + "-kaggle")
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as temp:
        stage = Path(temp)
        for name, raw in payload.items():
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        proof.restore_data(original_bundle, stage, request)
        steps.validate_inputs(stage, request)

    code = builder.bootstrap(source_zip, request, steps.ENTRYPOINT)
    overview = (
        "# Pilot 004 single-step Olympiad evaluation\n\n"
        "Eight development problems each receive two independent responses, one unaided and one with a hint. "
        "Attach the same private adapter dataset as the original proof evaluation. "
        "Enable Internet and use the free T4 GPU. "
        f"The result archive is `MTAI/mtai-{steps.SUITE}-result.zip`. Grading takes place locally."
    )
    notebook = {"nbformat": 4, "nbformat_minor": 5,
                "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                             "language_info": {"name": "python"}},
                "cells": [{"cell_type": "markdown", "id": "overview", "metadata": {}, "source": overview.splitlines(True)},
                          {"cell_type": "code", "id": "paired-steps", "metadata": {},
                           "outputs": [], "execution_count": None, "source": code.splitlines(True)}]}
    path = output / "evaluate_steps.ipynb"
    proof.save_json(path, notebook)
    proof.save_json(output / proof.REQUEST_NAME, request)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-bundle", type=Path, required=True,
                        help="Directory with the frozen adapter dataset ZIP and proof-eval-input.json.")
    path = build(parser.parse_args().original_bundle)
    print(f"{path} sha256={proof.sha256(path)}")
