"""Compare one generic and one checker-guided revision of the same local Qwen draft."""
from __future__ import annotations

import argparse
from contextlib import nullcontext
from importlib.metadata import version
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mtai import finite_checks
from scripts.evaluate_local import digest, save_json

SYSTEM = (
    "Solve the math problem. Respond with exactly one JSON array of integers or pairs "
    "in the requested format. Output the array alone, without an explanation."
)
GENERIC = "Check your work carefully against the original problem."
REVISION = "Return your final answer in the original JSON format. Keep it if correct."
LIMIT = 80
BATCH = 6


def question(kind, params):
    if kind == "iterate":
        start, steps = params
        return (
            f"Start with {start}. Replace the current number by the sum of its positive "
            f"divisors strictly smaller than itself. Do this exactly {steps} times. "
            f"List the {steps} successive results in order, excluding the starting term. "
            "For example, from 10 after two steps the output is [8,7]."
        )
    if kind == "pairs":
        product, x, y = params
        return (
            f"Find ALL ordered pairs of positive integers (x,y) with xy = {product}, "
            f"x >= {x} and y >= {y}. List each pair once as [x,y] in an outer array. "
            "For example, for xy = 6 with both at least 2, output [[2,3],[3,2]]."
        )
    if kind == "minimum":
        return (
            f"Find the smallest positive integer N with exactly {params[0]} positive divisors. "
            "Output [N, exponent of 2, exponent of 3, exponent of 5, ...] using consecutive "
            "primes up to the largest prime factor of N. Omit trailing zeros. "
            "For example, for 4 divisors the minimum is 6 = 2*3, so output [6,1,1]."
        )
    raise ValueError(f"Unknown task {kind}")


def messages(case, draft=None, feedback=None):
    chat = [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": question(case["kind"], case["params"])}]
    if draft is not None:
        chat.append({"role": "assistant", "content": draft})
        chat.append({"role": "user", "content": (feedback or GENERIC) + " " + REVISION})
    return chat


def array_constraint(tokenizer, width, kinds):
    """Restrict Qwen to compact arrays without access to task parameters or answers."""
    digits = list("0123456789")
    symbols = digits + ["[", "]", ",", "[[", "]]", "],[", "[]"]
    vocab = tokenizer.get_vocab()
    ids = {s: vocab[s] for s in symbols}
    token_text = {token_id: s for s, token_id in ids.items()}
    eos = tokenizer.eos_token_id

    def allowed(index, input_ids):
        tokens = input_ids[width:].tolist()
        if eos in tokens:
            return [eos]
        nested = kinds[index] in ("pairs", "steps")
        if not tokens:
            return [ids["[[" if nested else "["], ids["[]"]]
        last = token_text[tokens[-1]]
        if last in ("]", "]]", "[]"):
            return [eos]
        if last not in digits:
            return [ids[d] for d in digits]
        # A leading zero is already a complete integer.
        leading_zero = last == "0" and token_text[tokens[-2]] not in digits
        choices = [] if leading_zero else [ids[d] for d in digits]
        if kinds[index] == "steps":
            # No divisor counts, row lengths or number of steps are supplied.
            choices.extend([ids[","], ids["]]"], ids["],["]])
        elif kinds[index] == "pairs":
            # Between adjacent pairs the only separator token is "],[".
            current = "".join(token_text[t] for t in tokens).rsplit("[", 1)[1]
            choices.extend([ids["]]"], ids["],["]] if "," in current else [ids[","]])
        else:
            choices.extend([ids["]"], ids[","]])
        return choices

    return allowed


def generate_batch(model, tokenizer, chats, kinds, constrained):
    import torch

    prompts = [tokenizer.apply_chat_template(chat, tokenize=False, add_generation_prompt=True)
               for chat in chats]
    inputs = tokenizer(prompts, add_special_tokens=False, padding=True, return_tensors="pt")
    width = inputs.input_ids.shape[1]
    if width + LIMIT > model.config.max_position_embeddings:
        raise ValueError("Prompt exceeds model context")
    eos = tokenizer.eos_token_id
    allowed = array_constraint(tokenizer, width, kinds) if constrained else None
    with torch.inference_mode():
        generated = model.generate(**inputs, do_sample=False, max_new_tokens=LIMIT,
                                   prefix_allowed_tokens_fn=allowed,
                                   eos_token_id=eos, pad_token_id=tokenizer.pad_token_id)
    generations = []
    for chat, ids in zip(chats, generated[:, width:].tolist(), strict=True):
        stopped = eos in ids
        if stopped:
            ids = ids[:ids.index(eos) + 1]
        text = tokenizer.decode(ids[:-1] if stopped else ids, skip_special_tokens=False)
        generations.append({"messages": chat, "text": text, "tokens": ids, "eos": stopped})
    return generations


def score(case, result):
    grade = finite_checks.check(case["kind"], tuple(case["params"]), result["text"])
    if not result["eos"]:
        grade = {"verdict": "unknown", "feedback": "The response reached the token limit.",
                 "parsed": None}
    return grade


def validate_suite(cases, constrained):
    keys = set()
    for case in cases:
        key = (case["kind"], tuple(case["params"]))
        answer = finite_checks.reference(*key)
        keys.add(key)
        if constrained and answer:
            # One token per digit or delimiter plus EOS. For n pairs, the grammar
            # combines the outer brackets and each "],[" to save 2n tokens.
            size = len(json.dumps(answer, separators=(",", ":"))) + 1
            if case["kind"] == "pairs":
                size -= 2 * len(answer)
            if size > LIMIT:
                raise ValueError("A complete answer cannot fit the constrained token budget")
    if not cases or len(keys) != len(cases):
        raise ValueError("Empty or duplicate tasks")


def prepare_output(output, manifest):
    output.mkdir(parents=True, exist_ok=True)
    path = output / "manifest.json"
    if path.exists():
        if json.loads(path.read_bytes()) != manifest:
            raise ValueError("Run settings changed. Supply a new output directory.")
    elif any(output.glob("pilot-*.json")) or any(output.glob("base-*.json")) or (output / "summary.json").exists():
        raise ValueError("Found saved results without a manifest. Supply a new output directory.")
    else:
        save_json(path, manifest)


def arms(drafts_only):
    return ("draft",) if drafts_only else ("draft", "generic", "guided")


def validate_batch(rows, cases, tokenizer, drafts_only=False):
    """Reconstruct the prompts and grades before using a saved batch."""
    if [row["case"] for row in rows] != cases:
        raise ValueError("Saved batch differs from frozen tasks")
    eos = tokenizer.eos_token_id
    for row in rows:
        case, draft = row["case"], row["draft"]
        if set(row) != {"case", *arms(drafts_only)}:
            raise ValueError("Saved batch does not match requested conditions")
        for arm in arms(drafts_only):
            result = row[arm]
            expected = messages(case)
            if arm != "draft":
                feedback = GENERIC if arm == "generic" else draft["check"]["feedback"]
                expected = messages(case, draft["text"], feedback)
            if result["messages"] != expected:
                raise ValueError(f"Saved {arm} prompt differs from the requested conversation")
            ids = result["tokens"]
            if (not ids or len(ids) > LIMIT or eos in ids[:-1]
                    or result["eos"] is not (ids[-1] == eos)
                    or (not result["eos"] and len(ids) != LIMIT)):
                raise ValueError(f"Invalid {arm} token length or stop marker")
            text = tokenizer.decode(ids[:-1] if result["eos"] else ids, skip_special_tokens=False)
            if result["text"] != text or result["check"] != score(case, result):
                raise ValueError(f"Saved {arm} response or grade differs from its tokens")


def run_batch(model, tokenizer, cases, constrained, drafts_only=False):
    kinds = [case["kind"] for case in cases]
    drafts = generate_batch(model, tokenizer, [messages(case) for case in cases], kinds, constrained)
    print("Draft token counts:", [len(row["tokens"]) for row in drafts], flush=True)
    records, requests, destinations = [], [], []
    for index, (case, draft) in enumerate(zip(cases, drafts, strict=True)):
        draft["check"] = score(case, draft)
        records.append({"case": case, "draft": draft})
        if drafts_only:
            continue
        # Alternate arm order. Each revision sees the same initial user and assistant turns.
        order = ("generic", "guided") if index % 2 == 0 else ("guided", "generic")
        for arm in order:
            feedback = draft["check"]["feedback"] if arm == "guided" else GENERIC
            requests.append(messages(case, draft["text"], feedback))
            destinations.append((index, arm))
    if drafts_only:
        return records
    revision_kinds = [kinds[index] for index, _ in destinations]
    revisions = generate_batch(model, tokenizer, requests, revision_kinds, constrained)
    for (index, arm), revision in zip(destinations, revisions, strict=True):
        revision["check"] = score(cases[index], revision)
        records[index][arm] = revision
    return records


def summarize(records, drafts_only=False):
    counts = {"cases": len(records)}
    for arm in arms(drafts_only):
        outcomes = [row[arm]["check"]["verdict"] for row in records]
        counts[arm] = {key: outcomes.count(key) for key in ("pass", "fail", "unknown")}
        if arm != "draft":
            before = [row["draft"]["check"]["verdict"] for row in records]
            counts[arm]["fixed"] = sum(b != "pass" and a == "pass" for b, a in zip(before, outcomes))
            counts[arm]["spoiled"] = sum(b == "pass" and a != "pass" for b, a in zip(before, outcomes))
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", type=Path, required=True, help="JSON list of kind and params records")
    parser.add_argument("--adapter", type=Path, required=True, help="Pilot checkpoint with pilot-checkpoint.json")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--drafts-only", action="store_true",
                        help="Generate first answers only for a separate repair replay")
    parser.add_argument("--constrain-arrays", action="store_true",
                        help="Allow only unsigned decimal integers and array syntax in every arm")
    args = parser.parse_args()
    cases = json.loads(args.suite.read_text(encoding="utf-8"))
    validate_suite(cases, args.constrain_arrays)
    receipt = json.loads((args.adapter / "pilot-checkpoint.json").read_text(encoding="utf-8"))
    config = json.loads((args.adapter / "adapter_config.json").read_text(encoding="utf-8"))
    if (digest(args.adapter / "adapter_model.safetensors") != receipt["adapter_sha256"]
            or digest(args.adapter / "adapter_config.json") != receipt["config_sha256"]
            or config["base_model_name_or_path"] != receipt["model"]
            or config["bias"] != "none" or config.get("modules_to_save")):
        raise ValueError("Expected a matching LoRA checkpoint with an intact base")
    manifest = {"checkpoint": receipt, "cases": cases, "limit": LIMIT, "batch": BATCH,
                "constrain_arrays": args.constrain_arrays,
                "model_mode": "offline CPU FP32 greedy", "threads": args.threads,
                "code_sha256": digest(Path(__file__)), "checker_sha256": digest(Path(finite_checks.__file__)),
                "packages": {p: version(p) for p in ("torch", "transformers", "peft")}}
    manifest["drafts_only"] = args.drafts_only
    prepare_output(args.output, manifest)

    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.set_num_threads(args.threads)
    torch.manual_seed(42)
    print("Loading pinned local Qwen and LoRA", flush=True)
    options = {"revision": receipt["revision"], "local_files_only": True, "trust_remote_code": False}
    tokenizer = AutoTokenizer.from_pretrained(receipt["model"], **options)
    tokenizer.padding_side = "left"
    base = AutoModelForCausalLM.from_pretrained(receipt["model"], dtype=torch.float32, **options)
    model = PeftModel.from_pretrained(base, str(args.adapter), local_files_only=True).eval()
    summary = {}
    for name in ("pilot", "base"):
        all_records = []
        with model.disable_adapter() if name == "base" else nullcontext():
            if model.get_model_status().enabled is not (name == "pilot"):
                raise RuntimeError("Adapter state mismatch")
            for start in range(0, len(cases), BATCH):
                path = args.output / f"{name}-{start:03d}.json"
                batch = cases[start:start+BATCH]
                if path.exists():
                    rows = json.loads(path.read_text(encoding="utf-8"))
                    validate_batch(rows, batch, tokenizer, args.drafts_only)
                else:
                    print(f"Generating {name} batch at {start}", flush=True)
                    rows = run_batch(model, tokenizer, batch, args.constrain_arrays, args.drafts_only)
                    save_json(path, rows)
                print(name, start, summarize(rows, args.drafts_only), flush=True)
                all_records.extend(rows)
        summary[name] = summarize(all_records, args.drafts_only)
    save_json(args.output / "summary.json", summary)


if __name__ == "__main__":
    main()
