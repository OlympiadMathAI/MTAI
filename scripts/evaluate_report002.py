"""Generate the frozen Report 002 comparison without grading or API calls.

One pinned base is loaded once. Its two unmerged LoRA adapters are selected by
name; disabling both yields the base comparison. References never enter prompts.
"""

from __future__ import annotations

import argparse
from contextlib import nullcontext
import importlib.metadata
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mtai.evaluation import (VARIANTS, adapter_identity, initialize_run, load_suite,
                             model_messages, object_hash, read_jsonl, save_json,
                             sha256, validate_records)
from solver_prompt import extract_solution

MODEL = "Qwen/Qwen2.5-Math-1.5B-Instruct"
REVISION = "aafeb0fc6f22cbf0eaeed126eff8be45b0360a35"
SOURCE_FILES = ("scripts/evaluate_report002.py", "mtai/evaluation.py", "solver_prompt.py")


def append_record(path: Path, record: dict, previous_hash: str) -> dict:
    record = {**record, "previous_sha256": previous_hash}
    record["record_sha256"] = object_hash(record)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    return record


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--suite", type=Path, required=True)
    result.add_argument("--output", type=Path)
    result.add_argument("--run001", type=Path, default=ROOT / "outputs/math-soup")
    result.add_argument("--run002", type=Path, default=ROOT / "outputs/math-soup-run-002")
    result.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    result.add_argument("--max-new-tokens", type=int, default=1536)
    result.add_argument("--threads", type=int, default=min(6, os.cpu_count() or 1))
    result.add_argument("--allow-download", action="store_true", help="Allow downloading the pinned base weights")
    result.add_argument("--check-only", action="store_true", help="Validate frozen suite and list model readiness; no model load")
    return result


def run(args) -> None:
    if not 1 <= args.max_new_tokens <= 4096 or not 1 <= args.threads <= 64:
        raise ValueError("Output budget must be 1–4096 tokens and threads 1–64")
    suite, questions, _ = load_suite(args.suite)
    directories = {"run001": args.run001.resolve(), "run002": args.run002.resolve()}
    if args.check_only:
        ready = {}
        for name, path in directories.items():
            try:
                identity = adapter_identity(path, MODEL, REVISION)
            except (OSError, ValueError, KeyError) as error:
                ready[name] = {"ready": False, "reason": type(error).__name__, "path": str(path)}
            else:
                ready[name] = {"ready": True, "weights_sha256": identity["files"]["adapter_model.safetensors"]}
        print(json.dumps({"suite": suite["suite_id"], "suite_sha256": sha256(args.suite / "manifest.json"),
                          "questions": len(questions), "expected_generations": len(questions) * len(VARIANTS),
                          "models": ready, "inference_started": False}, indent=2))
        return
    if args.output is None:
        raise ValueError("--output is required for generation")
    identities = {name: adapter_identity(path, MODEL, REVISION) for name, path in directories.items()}
    if identities["run001"]["files"]["adapter_model.safetensors"] == identities["run002"]["files"]["adapter_model.safetensors"]:
        raise ValueError("Run 001 and Run 002 adapters are identical; this is not a three-model comparison")
    offline = not args.allow_download
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    if offline:
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["TRANSFORMERS_OFFLINE"] = "1"
    else:
        os.environ.pop("HF_HUB_OFFLINE", None)
        os.environ.pop("TRANSFORMERS_OFFLINE", None)
    for key in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        os.environ.pop(key, None)
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.set_num_threads(args.threads)
    torch.manual_seed(42)
    if args.device == "cuda" and not torch.cuda.is_available():
        raise ValueError("CUDA was requested but is unavailable")
    dtype = torch.float32 if args.device == "cpu" else torch.float16
    manifest = {
        "schema_version": 1, "suite_id": suite["suite_id"],
        "suite_manifest_sha256": sha256(args.suite / "manifest.json"),
        "suite_files": {name: suite["files"][name]["sha256"] for name in ("questions.jsonl", "references.jsonl")},
        "model": MODEL, "revision": REVISION, "adapters": identities,
        "source_sha256": {name: sha256(ROOT / name) for name in SOURCE_FILES},
        "variants": list(VARIANTS), "case_ids": [q["id"] for q in questions],
        "prompt_sha256": {q["id"]: object_hash(model_messages(q)) for q in questions},
        "device": args.device, "dtype": str(dtype), "threads": args.threads,
        "hardware": torch.cuda.get_device_name(0) if args.device == "cuda" else "cpu",
        "max_new_tokens": args.max_new_tokens, "do_sample": False, "num_beams": 1,
        "seed": 42, "offline": offline,
        "packages": {name: importlib.metadata.version(name) for name in ("torch", "transformers", "peft", "accelerate")},
        "order": "Rotate base/run001/run002 by case index; one generation per case and variant",
        "failure_policy": "A recorded generation error is a failed pass@1 attempt, not automatically retried",
        "grading": "pending separate answer and complete-solution review",
    }
    initialize_run(args.output, manifest, args.suite)
    path = args.output / "generations.jsonl"
    records = read_jsonl(path) if path.exists() else []
    indexed = validate_records(records, manifest)
    expected = len(questions) * len(VARIANTS)
    if len(indexed) == expected:
        print("All attempts already retained. Grading is a separate step.")
        return
    print("Loading one pinned base and two unmerged adapters...", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, local_files_only=offline,
                                              trust_remote_code=False)
    if not tokenizer.chat_template:
        raise ValueError("The pinned tokenizer needs its chat template")
    base = AutoModelForCausalLM.from_pretrained(MODEL, revision=REVISION, dtype=dtype,
                                               local_files_only=offline, trust_remote_code=False).to(args.device)
    model = PeftModel.from_pretrained(base, str(directories["run001"]), adapter_name="run001",
                                     is_trainable=False, local_files_only=True)
    model.load_adapter(str(directories["run002"]), adapter_name="run002", is_trainable=False,
                       local_files_only=True)
    model.eval()
    if model.get_model_status().merged_adapters:
        raise ValueError("Comparison requires unmerged adapters")
    tokenization = {"chat_template_sha256": object_hash(tokenizer.chat_template),
                    "generation_config_sha256": object_hash(model.generation_config.to_dict()),
                    "tokenizer_class": type(tokenizer).__name__}
    tokenization_path = args.output / "tokenizer-runtime.json"
    if tokenization_path.exists() and json.loads(tokenization_path.read_text()) != tokenization:
        raise ValueError("Tokenizer or generation defaults changed since the prior attempt")
    save_json(tokenization_path, tokenization)
    previous_hash = records[-1]["record_sha256"] if records else object_hash(manifest)
    for index, question in enumerate(questions):
        inputs = tokenizer.apply_chat_template(model_messages(question), tokenize=True,
            add_generation_prompt=True, return_tensors="pt", return_dict=True).to(args.device)
        tokens = inputs["input_ids"][0].tolist()
        token_hash = object_hash(tokens)
        prompt_length = len(tokens)
        if prompt_length + args.max_new_tokens > model.config.max_position_embeddings:
            raise ValueError(f"Question {question['id']} exceeds context budget; use a new run with a smaller output budget")
        order = VARIANTS[index % 3:] + VARIANTS[:index % 3]
        for variant in order:
            key = (question["id"], variant)
            if key in indexed:
                if indexed[key]["status"] == "generated" and indexed[key]["input_token_sha256"] != token_hash:
                    raise ValueError("Resumed tokenization differs from retained input")
                continue
            model.set_adapter("run001" if variant == "base" else variant)
            record = {"case_id": question["id"], "variant": variant,
                      "prompt_sha256": manifest["prompt_sha256"][question["id"]],
                      "input_token_sha256": token_hash, "prompt_tokens": prompt_length}
            print(f"START {len(indexed)+1}/{expected}: {question['id']} {variant}", flush=True)
            started = time.monotonic()
            # State validation is outside the caught generation error path: an
            # adapter selection bug must stop the comparison, not grade a model.
            with (model.disable_adapter() if variant == "base" else nullcontext()):
                state = model.get_model_status()
                if state.enabled is not (variant != "base") or state.merged_adapters:
                    raise ValueError("Adapter enabled/merged state differs from requested variant")
                if variant != "base" and state.active_adapters != [variant]:
                    raise ValueError("Wrong named adapter selected")
                try:
                    with torch.inference_mode():
                        output = model.generate(**inputs, max_new_tokens=args.max_new_tokens,
                            do_sample=False, num_beams=1, eos_token_id=tokenizer.eos_token_id,
                            pad_token_id=tokenizer.pad_token_id if tokenizer.pad_token_id is not None else tokenizer.eos_token_id)
                    generated = output[0, prompt_length:].tolist()
                    raw = tokenizer.decode(generated, skip_special_tokens=True)
                    if not raw.strip():
                        raise ValueError("Empty response")
                    try:
                        extract_solution(raw)
                        markers = True
                    except ValueError:
                        markers = False
                    record.update(status="generated", response=raw, generated_tokens=len(generated),
                        end_condition="eos" if generated and generated[-1] == tokenizer.eos_token_id else
                                      "token_limit" if len(generated) >= args.max_new_tokens else "other",
                        strict_markers_passed=markers)
                    del output
                except Exception as error:
                    # Save a failure without persisting provider internals or
                    # retrying until a favorable response appears.
                    record.update(status="error", error_type=type(error).__name__,
                                  message="Generation failed; inspect local environment before a separate rerun")
                    if args.device == "cuda":
                        torch.cuda.empty_cache()
            record["generation_seconds"] = round(time.monotonic() - started, 3)
            record = append_record(path, record, previous_hash)
            previous_hash = record["record_sha256"]
            indexed[key] = record
            print(f"DONE {variant}: {record['status']}, {record['generation_seconds']}s", flush=True)
            if record["status"] == "error":
                raise RuntimeError("Generation failed and was retained as a failed attempt. Fix the environment before resuming; this attempt will not be retried.")
    validate_records(list(indexed.values()), manifest)
    save_json(args.output / "generation-complete.json", {
        "status": "all_attempts_recorded", "expected": expected, "recorded": len(indexed),
        "generated": sum(r["status"] == "generated" for r in indexed.values()),
        "errors": sum(r["status"] == "error" for r in indexed.values()),
        "generations_sha256": sha256(path), "last_record_sha256": previous_hash,
        "mathematical_grading": "pending; completion is not a correctness result"})


def main() -> None:
    args = parser().parse_args()
    run(args)


if __name__ == "__main__":
    main()
