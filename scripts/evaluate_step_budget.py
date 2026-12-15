"""Compare a short prefix with the full answer from one local greedy decoding."""
from __future__ import annotations

import argparse
from importlib.metadata import version
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mtai.evaluation import object_hash
from scripts.evaluate_local import digest, save_json
from scripts.run_kaggle_steps import OUTPUT_TOKENS, proof, validate_pairs

SHORT, LONG = OUTPUT_TOKENS, 768


def snapshot(prompts, input_ids, completions, tokenizer, limit):
    """Exclude batch padding and measure the text actually available at the cutoff."""
    records = []
    eos = tokenizer.eos_token_id
    for prompt, tokens, generated in zip(prompts, input_ids, completions, strict=True):
        ids = generated[:limit]
        if eos in ids:
            stop = ids.index(eos) + 1
            if any(t != tokenizer.pad_token_id for t in ids[stop:]):
                raise ValueError("Non-padding tokens after EOS")
            ids = ids[:stop]
        elif len(ids) != limit:
            raise ValueError("Generation stopped early without EOS")
        record = {"case_id": prompt["id"], "input_ids": tokens, "generated_ids": ids,
                  "generated_tokens": len(ids), "limit": limit,
                  "end_condition": "eos" if ids[-1] == eos else "token_limit",
                  "prompt_sha256": object_hash(prompt["messages"]),
                  "response": tokenizer.decode(ids, skip_special_tokens=True)}
        record["record_sha256"] = object_hash(record)
        records.append(record)
    return records


def prepare(prompts_path, adapter, request):
    if digest(prompts_path) != request["suite_manifest_sha256"]:
        raise ValueError("Expected the original frozen prompts")
    prompts = proof.read_jsonl(prompts_path)
    validate_pairs(prompts)
    receipt = json.loads((adapter / "pilot-checkpoint.json").read_bytes())
    if (receipt != request["selection"]["checkpoint_identity"] or
            (receipt["model"], receipt["revision"]) != (proof.MODEL, proof.REVISION) or
            digest(adapter / "adapter_model.safetensors") != receipt["adapter_sha256"] or
            digest(adapter / "adapter_config.json") != receipt["config_sha256"]):
        raise ValueError("Checkpoint differs from the original run")
    return prompts, receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompts", type=Path, required=True)
    parser.add_argument("--request", type=Path, required=True, help="Original step evaluation request JSON")
    parser.add_argument("--adapter", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=5)
    args = parser.parse_args()
    if args.threads < 1:
        parser.error("Threads must be positive")
    if args.output.exists() and any(args.output.iterdir()):
        raise FileExistsError("Choose a new output directory")
    request = json.loads(args.request.read_bytes())
    prompts, receipt = prepare(args.prompts, args.adapter, request)
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig, StoppingCriteria

    torch.set_num_threads(args.threads)
    torch.manual_seed(42)
    options = {"revision": receipt["revision"], "local_files_only": True, "trust_remote_code": False}
    tokenizer = AutoTokenizer.from_pretrained(receipt["model"], **options)
    tokenizer.padding_side = "left"
    tokens = [tokenizer.apply_chat_template(p["messages"], tokenize=True, add_generation_prompt=True,
                                            return_dict=False) for p in prompts]
    for row, ids, frozen in zip(prompts, tokens, request["cases"], strict=True):
        if (row["id"] != frozen["id"] or object_hash(row["messages"]) != frozen["prompt_sha256"]
                or object_hash(ids) != frozen["input_token_sha256"]):
            raise ValueError("Prompt tokens differ from the original run")
        proof.check_token_budget(ids, output_tokens=LONG)
    inputs = tokenizer.pad({"input_ids": tokens}, padding=True, return_tensors="pt",
                           return_attention_mask=True)
    width = inputs.input_ids.shape[1]
    settings = dict(max_new_tokens=LONG, do_sample=False, num_beams=1, eos_token_id=tokenizer.eos_token_id,
                    pad_token_id=tokenizer.pad_token_id, use_cache=True)
    manifest = dict(checkpoint=receipt, model_mode="offline CPU FP32 greedy", seed=42, threads=args.threads,
                    settings=settings, limits=[SHORT, LONG], batch=len(tokens),
                    request_sha256=digest(args.request), prompts_sha256=digest(args.prompts),
                    runner_sha256=digest(Path(__file__)),
                    packages={p: version(p) for p in ("torch", "transformers", "peft")})
    args.output.mkdir(parents=True, exist_ok=True)
    save_json(args.output / "manifest.json", manifest)
    print("Loading local checkpoint for", len(prompts), "matched prompts", flush=True)
    model = AutoModelForCausalLM.from_pretrained(receipt["model"], dtype=torch.float32, **options)
    model = PeftModel.from_pretrained(model, str(args.adapter), local_files_only=True).eval()
    if model.get_model_status().enabled is not True:
        raise RuntimeError("Adapter disabled")
    start = time.monotonic()
    short_path = args.output / f"snapshot-{SHORT}.json"

    class Observer(StoppingCriteria):
        """Retain the shorter view early without changing when generation stops."""
        def __call__(self, input_ids, scores, **kwargs):
            length = input_ids.shape[1] - width
            if length % 64 == 0 or length == 1:
                print(f"Generated {length} tokens in {time.monotonic() - start:.1f}s", flush=True)
            if length == SHORT:
                save_json(short_path, snapshot(prompts, tokens, input_ids[:, width:].tolist(), tokenizer, SHORT))
            return input_ids.new_zeros((input_ids.shape[0],), dtype=torch.bool)

    with torch.inference_mode():
        results = model.generate(**inputs, generation_config=GenerationConfig(**settings),
                                 stopping_criteria=[Observer()])
    completions = results[:, width:].tolist()
    short = snapshot(prompts, tokens, completions, tokenizer, SHORT)
    if short_path.exists() and json.loads(short_path.read_bytes()) != short:
        raise ValueError("Saved prefix differs from completed generations")
    if not short_path.exists():
        save_json(short_path, short)
    long = snapshot(prompts, tokens, completions, tokenizer, LONG)
    save_json(args.output / f"snapshot-{LONG}.json", long)
    for limit, rows in ((SHORT, short), (LONG, long)):
        print(limit, "tokens, stopped at EOS", sum(r["end_condition"] == "eos" for r in rows))


if __name__ == "__main__":
    main()
