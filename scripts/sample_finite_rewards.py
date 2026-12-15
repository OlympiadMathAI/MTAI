"""Measure variation in raw, verifiable rewards across sampled answers to one prompt."""
from __future__ import annotations

import argparse
from importlib.metadata import version
import json
import os
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mtai.finite_rewards import exact_reward
from scripts import evaluate_finite_revision as finite
from scripts.evaluate_local import digest, save_json

ATTEMPTS = 8
BATCH = 8
TEMPERATURE = 0.8
SEED = 74201


def score_attempt(case, ids, tokenizer):
    eos = tokenizer.eos_token_id
    if (not 0 < len(ids) <= finite.LIMIT or eos in ids[:-1]
            or (ids[-1] != eos and len(ids) != finite.LIMIT)):
        raise ValueError("Invalid completion length or stopping token")
    stopped = ids[-1] == eos
    text = tokenizer.decode(ids[:-1] if stopped else ids, skip_special_tokens=False)
    reward = exact_reward(case["kind"], tuple(case["params"]), text, eos=stopped)
    return {"tokens": ids, "text": text, "eos": stopped, "reward": reward}


def sample_tokens(model, tokenizer, prompts, kinds, start, *, constraint=None, compact=False):
    """Reuse only the prompt cache. Each continuation has its own random stream."""
    import torch

    inputs = tokenizer.pad({"input_ids": prompts}, padding=True, return_tensors="pt",
                           return_attention_mask=True)
    if inputs.input_ids.shape[1] + finite.LIMIT > model.config.max_position_embeddings:
        raise ValueError("Prompt exceeds model context")
    expanded = [kind for kind in kinds for _ in range(ATTEMPTS)]
    allowed = (constraint or finite.array_constraint)(tokenizer, 0, expanded)
    streams = [torch.Generator().manual_seed(SEED + start * ATTEMPTS + i)
               for i in range(len(expanded))]
    answers = [[] for _ in expanded]
    active = list(range(len(expanded)))
    with torch.inference_mode():
        mask = inputs.attention_mask
        positions = (mask.cumsum(-1) - 1).masked_fill(mask == 0, 0)
        prefill = model(input_ids=inputs.input_ids, attention_mask=mask, position_ids=positions,
                        use_cache=True, logits_to_keep=1)
        cache = prefill.cache
        cache.batch_repeat_interleave(ATTEMPTS)
        logits = prefill.logits[:, -1, :].repeat_interleave(ATTEMPTS, dim=0)
        mask = mask.repeat_interleave(ATTEMPTS, dim=0)
        for step in range(finite.LIMIT):
            next_ids = []
            for row, i in enumerate(active):
                ids = answers[i]
                if ids and ids[-1] == tokenizer.eos_token_id:
                    next_ids.append(tokenizer.pad_token_id)
                    continue
                choices = allowed(i, torch.tensor(ids, dtype=torch.long))
                scores = logits[row, choices] / TEMPERATURE
                index = torch.multinomial(scores.softmax(0), 1, generator=streams[i]).item()
                ids.append(choices[index])
                next_ids.append(ids[-1])
            if step + 1 == finite.LIMIT or all(ids[-1] == tokenizer.eos_token_id for ids in answers):
                break
            if compact:
                # Keep RNG streams and output rows indexed by the original draw.
                keep = [j for j, token in enumerate(next_ids) if token != tokenizer.eos_token_id]
                if len(keep) != len(active):
                    indices = torch.tensor(keep, dtype=torch.long)
                    cache.batch_select_indices(indices)
                    mask = mask.index_select(0, indices)
                    active = [active[j] for j in keep]
                    next_ids = [next_ids[j] for j in keep]
            # The next position is the unpadded prefix length for each row.
            positions = mask.sum(dim=1, keepdim=True)
            mask = torch.cat((mask, torch.ones_like(positions)), dim=1)
            output = model(input_ids=torch.tensor(next_ids)[:, None], attention_mask=mask,
                           position_ids=positions, cache=cache, use_cache=True, logits_to_keep=1)
            logits, cache = output.logits[:, -1, :], output.cache
    return answers


def build_rows(cases, prompts, tokens, tokenizer):
    if len(tokens) != len(cases) * ATTEMPTS:
        raise ValueError("Each prompt requires a full group of attempts")
    rows = []
    for i, (case, prompt) in enumerate(zip(cases, prompts, strict=True)):
        group = tokens[i * ATTEMPTS:(i + 1) * ATTEMPTS]
        rows.append({"case": case, "messages": finite.messages(case), "input_ids": prompt,
                     "attempts": [score_attempt(case, ids, tokenizer) for ids in group]})
    return rows


def validate_saved(rows, cases, prompts, tokenizer):
    if any(len(row["attempts"]) != ATTEMPTS for row in rows):
        raise ValueError("Incomplete group")
    tokens = [attempt["tokens"] for row in rows for attempt in row["attempts"]]
    rebuilt = build_rows(cases, prompts, tokens, tokenizer)
    if rows != rebuilt:
        raise ValueError("Saved prompts, responses or rewards do not match")


def summarize(rows, limit=ATTEMPTS):
    if not 1 <= limit <= ATTEMPTS or not rows:
        raise ValueError("Expected a nonempty set of complete groups")
    groups = [row["attempts"][:limit] for row in rows]
    if any(len(g) != limit for g in groups):
        raise ValueError("Incomplete group")
    scores = [sum(a["reward"] for a in g) for g in groups]
    return {"prompts": len(rows), "draws_per_prompt": limit, "rewards": sum(scores),
            "any_correct": sum(s > 0 for s in scores), "all_wrong": scores.count(0),
            "all_correct": scores.count(limit), "mixed": sum(0 < s < limit for s in scores),
            "mixed_finished": sum({a["reward"] for a in g if a["eos"]} == {0, 1} for g in groups),
            "capped": sum(not a["eos"] for g in groups for a in g),
            "distinct_texts": sum(len({a["text"] for a in g}) for g in groups)}


def prepare(suite, adapter, output, threads, *, extra_sources=(), study=None):
    cases = json.loads(suite.read_bytes())
    finite.validate_suite(cases, True)
    receipt = json.loads((adapter / "pilot-checkpoint.json").read_bytes())
    config = json.loads((adapter / "adapter_config.json").read_bytes())
    if (digest(adapter / "adapter_model.safetensors") != receipt["adapter_sha256"]
            or digest(adapter / "adapter_config.json") != receipt["config_sha256"]
            or config["base_model_name_or_path"] != receipt["model"]):
        raise ValueError("Checkpoint differs from its receipt")
    sources = ("scripts/sample_finite_rewards.py", "scripts/evaluate_finite_revision.py",
               "mtai/finite_checks.py", "mtai/finite_rewards.py", *extra_sources)
    manifest = dict(cases=cases, cases_sha256=digest(suite), checkpoint=receipt,
                    seed=SEED, batch=BATCH, attempts=ATTEMPTS, limit=finite.LIMIT, threads=threads,
                    temperature=TEMPERATURE, sampling="CPU FP32, categorical over allowed array tokens",
                    seed_rule="seed + zero-based prompt index * attempts + zero-based draw index",
                    training=False, constrain_arrays=True, code={s: digest(ROOT / s) for s in sources},
                    packages={p: version(p) for p in ("torch", "transformers", "peft")})
    if study is not None:
        manifest["study"] = study
    output.mkdir(parents=True, exist_ok=True)
    path = output / "manifest.json"
    if path.exists():
        if json.loads(path.read_bytes()) != manifest:
            raise ValueError("Manifest differs. Use a fresh directory.")
    elif any(output.iterdir()):
        raise ValueError("Refusing to reuse results without a manifest")
    else:
        save_json(path, manifest)
    return cases, receipt


def load_base(receipt, threads):
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.set_num_threads(threads)
    torch.manual_seed(SEED)
    options = dict(revision=receipt["revision"], local_files_only=True, trust_remote_code=False)
    tok = AutoTokenizer.from_pretrained(receipt["model"], **options)
    tok.padding_side = "left"
    base = AutoModelForCausalLM.from_pretrained(receipt["model"], dtype=torch.float32, **options)
    return base.eval(), tok


def attach_checkpoint(base, adapter):
    from peft import PeftModel

    model = PeftModel.from_pretrained(base, str(adapter), local_files_only=True).eval()
    if model.get_model_status().enabled is not True:
        raise RuntimeError("Adapter disabled")
    return model


def load_checkpoint(adapter, receipt, threads):
    base, tok = load_base(receipt, threads)
    return attach_checkpoint(base, adapter), tok


def parse_args(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--suite", required=True, type=Path, help="Training-side finite tasks in JSON")
    parser.add_argument("--adapter", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--threads", default=5, type=int)
    args = parser.parse_args()
    if args.threads < 1:
        parser.error("Use a positive thread count")
    return args


def main():
    args = parse_args(__doc__)
    cases, receipt = prepare(args.suite, args.adapter, args.output, args.threads)
    model, tok = load_checkpoint(args.adapter, receipt, args.threads)
    all_rows = []
    for start in range(0, len(cases), BATCH):
        batch = cases[start:start+BATCH]
        prompts = [tok.apply_chat_template(finite.messages(case), tokenize=True,
                                           add_generation_prompt=True, return_dict=False) for case in batch]
        path = args.output / f"batch-{start:03d}.json"
        before = monotonic()
        if path.exists():
            rows = json.loads(path.read_bytes())
            validate_saved(rows, batch, prompts, tok)
        else:
            print("Sampling from prompt", start + 1, flush=True)
            ids = sample_tokens(model, tok, prompts, [c["kind"] for c in batch], start)
            rows = build_rows(batch, prompts, ids, tok)
            save_json(path, rows)
        all_rows.extend(rows)
        print(start, summarize(rows), f"{monotonic() - before:.1f}s", flush=True)
    results = {}
    for kind in ["all", *sorted({r["case"]["kind"] for r in all_rows})]:
        rows = [r for r in all_rows if kind == "all" or r["case"]["kind"] == kind]
        results[kind] = [summarize(rows, k) for k in (1, 2, 4, ATTEMPTS)]
    save_json(args.output / "summary.json", results)
    print("All prompts", results["all"][-1])


if __name__ == "__main__":
    main()
