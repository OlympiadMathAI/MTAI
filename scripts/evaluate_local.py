"""Run a fixed local math suite with LoRA enabled and disabled; retain raw evidence.

This script measures generation, not mathematical correctness. Grade the saved
responses independently against the frozen references after the run.
"""

import argparse
from contextlib import nullcontext
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from solver_prompt import SYSTEM_INSTRUCTION, extract_solution, format_messages


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--adapter", type=Path, default=ROOT / "outputs/math-soup")
    parser.add_argument("--max-new-tokens", type=int, default=1024)
    parser.add_argument("--threads", type=int, default=6)
    args = parser.parse_args()
    if args.max_new_tokens < 1 or args.threads < 1:
        parser.error("Token and thread limits must be positive.")
    suite = json.loads(args.suite.read_text(encoding="utf-8-sig"))
    cases = suite["problems"] if isinstance(suite, dict) else suite
    if not cases or len({case["id"] for case in cases}) != len(cases):
        raise ValueError("The suite must contain uniquely identified cases.")
    for case in cases:
        if not case["problem"].strip():
            raise ValueError("Empty problem statement.")
    adapter = args.adapter.resolve()
    config = json.loads((adapter / "adapter_config.json").read_text(encoding="utf-8"))
    training = json.loads((adapter / "training_manifest.json").read_text(encoding="utf-8"))
    if config.get("bias", "none") != "none" or config.get("modules_to_save"):
        raise ValueError("Disabling this adapter may not recover the original base weights.")
    model_id = training["model"]
    revision = training["model_revision"]
    args.output.mkdir(parents=True, exist_ok=True)
    manifest = {
        "suite_sha256": digest(args.suite),
        "adapter_sha256": digest(adapter / "adapter_model.safetensors"),
        "script_sha256": digest(Path(__file__)),
        "system_prompt_sha256": hashlib.sha256(SYSTEM_INSTRUCTION.encode()).hexdigest(),
        "model": model_id,
        "revision": revision,
        "adapter": str(adapter),
        "device": "cpu",
        "dtype": "float32",
        "threads": args.threads,
        "max_new_tokens": args.max_new_tokens,
        "do_sample": False,
        "seed": 42,
        "offline": True,
        "variants": ["finetuned", "base"],
        "comparison": "Same loaded base and tokenizer; LoRA disabled for base, enabled for finetuned. Identical input tokens. One generation per case and variant.",
        "variant_order": "finetuned then base on even-indexed cases; reverse on odd-indexed cases",
        "case_ids": [case["id"] for case in cases],
        "packages": {name: importlib.metadata.version(name) for name in ("torch", "transformers", "peft", "accelerate")},
    }
    manifest_path = args.output / "run-manifest.json"
    if manifest_path.exists():
        if json.loads(manifest_path.read_text(encoding="utf-8")) != manifest:
            raise ValueError("Existing run settings differ; use a new output directory.")
    else:
        save_json(manifest_path, manifest)
        (args.output / "frozen-suite.json").write_bytes(args.suite.read_bytes())
    results_path = args.output / "generations.jsonl"
    completed = set()
    if results_path.exists():
        for line in results_path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            key = (row["case_id"], row["variant"])
            if key in completed:
                raise ValueError("Duplicate generation record.")
            completed.add(key)
    if len(completed) == 2 * len(cases):
        print("All generations already saved.", flush=True)
        return

    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    os.environ["OMP_NUM_THREADS"] = str(args.threads)
    os.environ["MKL_NUM_THREADS"] = str(args.threads)
    for key in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "HF_TOKEN"):
        os.environ.pop(key, None)

    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteria, StoppingCriteriaList

    torch.set_num_threads(args.threads)
    torch.manual_seed(42)
    start = time.monotonic()
    print("Loading pinned base weights and trained adapter offline on CPU...", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(str(adapter), local_files_only=True, trust_remote_code=False)
    base = AutoModelForCausalLM.from_pretrained(
        model_id, revision=revision, dtype=torch.float32,
        local_files_only=True, trust_remote_code=False,
    )
    model = PeftModel.from_pretrained(base, str(adapter), local_files_only=True)
    model.eval()
    status = model.get_model_status()
    if status.enabled is not True or status.merged_adapters:
        raise ValueError("Expected enabled, unmerged LoRA for comparison.")
    print(f"Model loaded in {time.monotonic() - start:.1f}s.", flush=True)

    class Progress(StoppingCriteria):
        def __init__(self, label, prompt_length):
            self.label, self.prompt_length = label, prompt_length
            self.last = time.monotonic()

        def __call__(self, input_ids, scores, **kwargs):
            now = time.monotonic()
            if now - self.last >= 30:
                print(f"{self.label}: {input_ids.shape[-1] - self.prompt_length} tokens generated", flush=True)
                self.last = now
            return False

    for index, case in enumerate(cases):
        # Only the problem enters the model; references and rubrics never do.
        inputs = tokenizer.apply_chat_template(
            format_messages(case["problem"]), tokenize=True,
            add_generation_prompt=True, return_tensors="pt", return_dict=True,
        )
        prompt_length = inputs["input_ids"].shape[-1]
        if prompt_length + args.max_new_tokens > model.config.max_position_embeddings:
            raise ValueError(f"Case {case['id']} exceeds the context limit.")
        input_hash = hashlib.sha256(inputs["input_ids"].numpy().tobytes()).hexdigest()
        variants = ("finetuned", "base") if index % 2 == 0 else ("base", "finetuned")
        for variant in variants:
            if (case["id"], variant) in completed:
                continue
            label = f"[{len(completed)+1}/{2*len(cases)}] {case['id']} {variant}"
            print(f"START {label}", flush=True)
            started = time.monotonic()
            with (model.disable_adapter() if variant == "base" else nullcontext()):
                enabled = model.get_model_status().enabled
                if enabled is not (variant == "finetuned"):
                    raise ValueError("Adapter state differs from requested variant.")
                with torch.inference_mode():
                    output = model.generate(
                        **inputs, max_new_tokens=args.max_new_tokens,
                        do_sample=False, eos_token_id=tokenizer.eos_token_id,
                        pad_token_id=tokenizer.pad_token_id if tokenizer.pad_token_id is not None else tokenizer.eos_token_id,
                        stopping_criteria=StoppingCriteriaList([Progress(label, prompt_length)]),
                    )
            seconds = time.monotonic() - started
            generated_ids = output[0, prompt_length:].tolist()
            raw = tokenizer.decode(generated_ids, skip_special_tokens=True)
            try:
                extract_solution(raw)
                markers_ok, marker_error = True, None
            except ValueError as error:
                markers_ok, marker_error = False, str(error)
            eos = bool(generated_ids and generated_ids[-1] == tokenizer.eos_token_id)
            record = {
                "case_id": case["id"], "variant": variant,
                "input_token_sha256": input_hash, "prompt_tokens": prompt_length,
                "generated_tokens": len(generated_ids), "generation_seconds": round(seconds, 3),
                "end_condition": "eos" if eos else "token_limit" if len(generated_ids) >= args.max_new_tokens else "other",
                "strict_markers_passed": markers_ok, "marker_error": marker_error,
                "response": raw,
            }
            with results_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
            completed.add((case["id"], variant))
            print(f"DONE {label}: {len(generated_ids)} tokens, {seconds:.1f}s, {record['end_condition']}, markers={markers_ok}", flush=True)
            del output
    save_json(args.output / "generation-complete.json", {
        "completed_generations": len(completed), "expected_generations": 2 * len(cases),
        "elapsed_seconds_including_load": round(time.monotonic() - start, 3),
        "mathematical_grading": "pending independent review",
    })
    print("All generations saved; mathematical grading is still required.", flush=True)


if __name__ == "__main__":
    main()
