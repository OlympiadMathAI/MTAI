"""Package the four frozen Pilot 004 hinted prompts for the existing private Kaggle dataset."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import build_proof_eval_notebook as builder
from scripts import run_kaggle_one_hint as hint
from scripts import run_kaggle_proof_eval as proof


def build(original_bundle: Path, dataset: str) -> Path:
    prepared = ROOT / "data/evaluation" / hint.SUITE
    original_bundle = original_bundle.resolve()
    output = ROOT / "outputs/one-hint-kaggle"
    output.mkdir(parents=True, exist_ok=True)
    original = proof.read_json(original_bundle / proof.REQUEST_NAME)
    comparison = proof.read_json(prepared / "comparison.json")
    if (comparison["model"], comparison["revision"], comparison["generation"], comparison["adapter"],
        comparison["context_guard"], comparison["denominator"]) != (
        proof.MODEL, proof.REVISION, proof.GENERATION, original["selection"]["checkpoint_identity"],
        proof.MAX_CONTEXT, 4
    ):
        raise ValueError("Question packet differs from archived Pilot 004 model or generation settings")
    if proof.sha256(prepared / "prompts.jsonl") != comparison["source_prompts_sha256"]:
        raise ValueError("The prepared prompt file has changed")
    payload = {name: (ROOT / name).read_bytes() for name in hint.SOURCES if name != hint.PROMPTS}
    payload[hint.PROMPTS] = (prepared / "prompts.jsonl").read_bytes()
    source_zip = builder.zip_payloads(payload)
    request = {key: original[key] for key in ("model", "revision", "generation", "baseline_runtime", "selection",
                                              "development_selection_sha256", "data_files", "data_zip_sha256")}
    keys = ("id", "hinted_messages_sha256", "input_tokens", "input_token_sha256")
    request.update(suite_id=hint.SUITE, phase="one_hint_development", variants=["candidate"],
                   cases=[{k: case[k] for k in keys} for case in comparison["cases"]],
                   original_manifest_sha256=original["suite_manifest_sha256"],
                   suite_manifest_sha256=proof.sha256(prepared / "comparison.json"),
                   source_files={k: hashlib.sha256(v).hexdigest() for k, v in payload.items()},
                   source_zip_sha256=hashlib.sha256(source_zip).hexdigest(),
                   training=False, expected_generations=4, context_guard=proof.MAX_CONTEXT)
    code = builder.bootstrap(source_zip, request, hint.ENTRYPOINT)
    with TemporaryDirectory(dir=output) as tempdir:
        stage = Path(tempdir)
        for member, raw in payload.items():
            path = stage / member
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        proof.restore_data(original_bundle, stage, request)
        hint.validate_inputs(stage, request)
    description = (
        "# MTAI one-hint proof evaluation\n\n"
        "Generate four proofs with the frozen Pilot 004 adapter and one hint per problem. "
        f"Attach the existing private dataset `{dataset}`. "
        "Enable Internet and select the free T4 GPU. "
        "Download `MTAI/mtai-olympiad-proof-dev-001-one-hint-result.zip` for local grading."
    )
    notebook = {"nbformat": 4, "nbformat_minor": 5,
                "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                             "language_info": {"name": "python"}},
                "cells": [{"cell_type": "markdown", "id": "overview", "metadata": {}, "source": description.splitlines(True)},
                          {"cell_type": "code", "id": "one-hint", "metadata": {}, "outputs": [], "execution_count": None,
                           "source": code.splitlines(True)}]}
    path = output / "evaluate_one_hint.ipynb"
    proof.save_json(path, notebook)
    proof.save_json(output / proof.REQUEST_NAME, request)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-bundle", type=Path, required=True,
                        help="Directory containing the archived proof-eval-input.json and its private data ZIP.")
    parser.add_argument("--dataset", required=True, metavar="OWNER/SLUG",
                        help="Kaggle dataset containing the private adapter bundle.")
    args = parser.parse_args()
    notebook = build(args.original_bundle, args.dataset)
    print(f"{notebook} sha256={proof.sha256(notebook)}")
