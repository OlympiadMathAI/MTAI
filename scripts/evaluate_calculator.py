"""Collect paired local Qwen answers with and without calculator assistance."""

import argparse
from importlib.metadata import version
import json
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mtai.calculator_tool import REQUEST_TOKENS, handle_request, request_messages, with_calculation
from mtai.providers import qwen_messages
from scripts.evaluate_local import digest, save_json
from scripts.sample_finite_rewards import load_checkpoint


BATCH = 8
ANSWER_TOKENS = 192
SOURCES = ("mtai/calculator.py", "mtai/calculator_tool.py", "mtai/providers.py",
           "solver_prompt.py", "scripts/evaluate_calculator.py", "scripts/evaluate_local.py",
           "scripts/sample_finite_rewards.py")


def read_problems(suite, controls):
    """Only IDs and problems can reach the generation loop."""
    rows = []
    seen = set()
    for path in (suite, controls):
        source = json.loads(path.read_bytes())
        if not isinstance(source, list) or not source:
            raise ValueError("Each suite must be a nonempty list")
        group = []
        for row in source:
            if not isinstance(row, dict) or any(not isinstance(row.get(k), str) or not row[k].strip()
                                                for k in ("id", "problem")) or row["id"] in seen:
                raise ValueError("Expected unique IDs and nonempty problems")
            seen.add(row["id"])
            group.append((row["id"], row["problem"]))
        rows.append(group)
    return rows


def prompts(arm, items, requests):
    if arm == "request":
        return [request_messages(problem) for _, problem in items]
    if arm == "direct":
        return [qwen_messages(problem) for _, problem in items]
    if arm == "assisted":
        return [qwen_messages(with_calculation(problem, handle_request(requests[key])))
                for key, problem in items]
    raise ValueError("Unknown arm")


def record(tok, key, chat, ids, tokens, limit):
    eos = tok.eos_token_id
    if (not tokens or len(tokens) > limit or eos in tokens[:-1]
            or (len(tokens) < limit and tokens[-1] != eos)):
        raise ValueError("Invalid completion length or stop token")
    return {"id": key, "messages": chat, "input_ids": ids, "tokens": tokens,
            "raw": tok.decode(tokens, skip_special_tokens=True), "eos": tokens[-1] == eos}


def batch(path, model, tok, items, chats, limit):
    import torch
    inputs = tok.apply_chat_template(chats, tokenize=True, add_generation_prompt=True,
                                     padding=True, return_tensors="pt", return_dict=True)
    width = inputs["input_ids"].shape[1]
    if width + limit > model.config.max_position_embeddings:
        raise ValueError("Prompt and output exceed context")
    saved = json.loads(path.read_bytes()) if path.exists() else None
    if saved is None:
        with torch.inference_mode():
            generated = model.generate(**inputs, max_new_tokens=limit, do_sample=False,
                                       eos_token_id=tok.eos_token_id, pad_token_id=tok.pad_token_id)
        completions = generated[:, width:].tolist()
        for i, tokens in enumerate(completions):
            if tok.eos_token_id in tokens:
                completions[i] = tokens[:tokens.index(tok.eos_token_id) + 1]
    else:
        completions = [row["tokens"] for row in saved]
    rows = []
    for i, ((key, _), chat, tokens) in enumerate(zip(items, chats, completions, strict=True)):
        ids = inputs["input_ids"][i][inputs["attention_mask"][i].bool()].tolist()
        rows.append(record(tok, key, chat, ids, tokens, limit))
    if saved is None:
        save_json(path, rows)
    elif rows != saved:
        raise ValueError("Saved prompts, tokens or decoded answers differ from replay")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("suite", "controls", "adapter", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--threads", type=int, default=5)
    args = parser.parse_args()
    if args.threads < 1:
        parser.error("Use a positive thread count")
    problems, controls = read_problems(args.suite, args.controls)
    receipt = json.loads((args.adapter / "pilot-checkpoint.json").read_bytes())
    config = json.loads((args.adapter / "adapter_config.json").read_bytes())
    if (digest(args.adapter / "adapter_model.safetensors") != receipt["adapter_sha256"]
            or digest(args.adapter / "adapter_config.json") != receipt["config_sha256"]
            or config["base_model_name_or_path"] != receipt["model"]
            or config["revision"] != receipt["revision"]):
        raise ValueError("Unexpected checkpoint")
    manifest = {"suite": digest(args.suite), "controls": digest(args.controls), "checkpoint": receipt,
                "batch": BATCH, "request_tokens": REQUEST_TOKENS, "answer_tokens": ANSWER_TOKENS,
                "generation": "CPU FP32 greedy", "threads": args.threads,
                "source": {p: digest(ROOT / p) for p in SOURCES},
                "packages": {p: version(p) for p in ("torch", "transformers", "peft")}}
    args.output.mkdir(parents=True, exist_ok=True)
    path = args.output / "manifest.json"
    if not any(args.output.iterdir()):
        save_json(path, manifest)
    elif not path.exists() or json.loads(path.read_bytes()) != manifest:
        raise ValueError("Output directory does not match this evaluation")

    model, tok = load_checkpoint(args.adapter, receipt, args.threads)
    requests = {}
    for arm in ("request", "direct", "assisted"):
        suite = problems + controls if arm == "request" else problems
        limit = REQUEST_TOKENS if arm == "request" else ANSWER_TOKENS
        for start in range(0, len(suite), BATCH):
            began = monotonic()
            items = suite[start:start + BATCH]
            chats = prompts(arm, items, requests)
            rows = batch(args.output / f"{arm}-{start:03d}.json", model, tok, items, chats, limit)
            if arm == "request":
                requests.update({row["id"]: row["raw"] for row in rows})
            print(arm, start, len(rows), "responses,", sum(r["eos"] for r in rows),
                  "finished,", round(monotonic() - began, 1), "seconds", flush=True)


if __name__ == "__main__":
    main()
